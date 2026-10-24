"""Retained single-operation transport for the existing research Worker.

The launcher uses tmux for computation lifetime. Short control processes admit,
observe or interrupt work independently of the scientific process's GIL and
command stream. There is one writer, no hidden queue and no automatic retry.
These files retain RPC delivery, not a second store of scientific products.
"""
from contextlib import contextmanager
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import signal
import sys
import time

import psutil


class OperationStopped(BaseException):
    """Explicit interruption; never a mathematical rejection."""


class Refused(Exception):
    def __init__(self, reason, classification='unresolved'):
        super().__init__(reason)
        self.classification = classification


def write(path, value):
    temporary = path.with_suffix('.tmp')
    temporary.write_text(json.dumps(value, sort_keys=True) + '\n')
    temporary.replace(path)


def read(path):
    return json.loads(path.read_text())


@contextmanager
def lock(root):
    with (root/'control.lock').open('a') as lease:
        fcntl.flock(lease, fcntl.LOCK_EX)
        yield


def _observe_process(identity):
    """Return the original identity check and the observation that decided it."""
    facts = {}
    try:
        observed = psutil.Process(identity['pid'])
        facts['created_at'] = observed.create_time()
        if facts['created_at'] != identity['created_at']:
            return None, dict(facts, state='identity_changed')
        if not observed.is_running():
            return None, dict(facts, state='not_running')
        facts['status'] = observed.status()
        if facts['status'] == psutil.STATUS_ZOMBIE:
            return None, dict(facts, state='zombie')
        return observed, dict(facts, state='running')
    except psutil.NoSuchProcess:
        return None, dict(facts, state='absent')


def process(identity):
    return _observe_process(identity)[0]


def operation_path(root, identifier):
    if not isinstance(identifier, str) or not re.fullmatch(r'[a-zA-Z0-9_-]+', identifier):
        raise Refused('Invalid operation identifier.', 'invalid_request')
    return root/'operations'/(identifier+'.json')


def owner_status(owner):
    # Cleanup can publish a terminal state before Python finishes exiting.
    # Observe the recorded process identity here, not with a second PID-only
    # check in the host. A failed observation remains an operational failure.
    alive = process(owner) is not None
    state = owner['state'] if alive or owner['state'] in {'closed', 'failed'} else 'failed'
    return {'owner_state': state, 'owner_alive': alive}


def require_connection(root, request, owner):
    connection = read(root/'connection.json')
    if connection['connection'] != request['connection'] or connection['released']:
        raise Refused('Connection released or replaced; no mutation was admitted.')
    if owner['state'] != 'running' or process(owner) is None:
        raise Refused('Worker is closing or exited; retain its results and use a fresh research invocation.')


def record(root, identifier):
    path = operation_path(root, identifier)
    record = read(path) if path.exists() else read(root/'active.json')
    if record['operation'] != identifier:
        raise Refused('Unknown operation.', 'invalid_request')
    return {key: value for key, value in record.items() if key != 'params'}


def request_digest(request):
    return hashlib.sha256(json.dumps([request['method'], request.get('params') or {}], sort_keys=True).encode()).hexdigest()


def bound_record(root, request):
    result = record(root, request['operation'])
    if result['request_sha256'] != request_digest(request):
        raise Refused('Operation identifier already binds a different request.', 'invalid_request')
    return result


def view(result, owner):
    result.update(owner_status(owner))
    if result['state'] != 'completed' and result['owner_state'] in {'closed', 'failed'}:
        result['state'] = 'interrupted'
    return result


def control(run_root, request):
    """A short atomic control action; never import or execute science."""
    root = Path(run_root)/'worker'
    with lock(root):
        owner = read(root/'owner.json')
        action = request['action']
        if action == 'attach':
            old = read(root/'connection.json')
            if (old['connection'] not in {'startup', request['connection']} and not old['released'] and process(old) is not None and process(owner) is not None):
                raise Refused('Worker already has a connection; release it before reconnecting.')
            caller = psutil.Process(request['pid'])
            write(root/'connection.json', dict(pid=caller.pid, created_at=caller.create_time(),
                connection=request['connection'], released=False))
            return owner['hello']
        if action == 'detach':
            connection = read(root/'connection.json')
            if connection['connection'] == request['connection']:
                write(root/'connection.json', dict(connection, released=True))
            return {'ok': True}
        if action == 'status' and not request.get('operation'):
            identifier = read(root/'active.json')['operation'] if (root/'active.json').exists() else owner.get('last_operation')
            return dict(state='idle', **owner_status(owner)) if identifier is None else view(record(root, identifier), owner)
        identifier = request['operation']
        path = operation_path(root, identifier)
        if action == 'status' and 'method' in request:
            # Reconcile a lost acknowledgement against the original request.
            # Process observation cannot undo or obscure durable admission.
            return bound_record(root, request)
        if action in {'status', 'stop'}:
            selected = view(record(root, identifier), owner)
            if action == 'stop' and selected['state'] in {'running', 'stopping'}:
                require_connection(root, request, owner)
                if selected['state'] == 'running':
                    write(root/'active.json', dict(read(root/'active.json'), state='stopping'))
                execution = process(owner)
                if execution is not None:
                    execution.send_signal(signal.SIGINT)
                selected = view(record(root, identifier), owner)
            return selected
        if action != 'submit':
            raise Refused('Unknown transport action.', 'invalid_request')
        method, params = request['method'], request.get('params') or {}
        active = read(root/'active.json') if (root/'active.json').exists() else None
        if path.exists() or (active is not None and active['operation'] == identifier):
            return view(bound_record(root, request), owner)
        require_connection(root, request, owner)
        if (root/'active.json').exists():
            raise Refused('Worker is busy with operation ' + read(root/'active.json')['operation'] + '; no new operation was admitted.')
        accepted = dict(kind='worker_operation', operation=identifier, method=method, params=params, state='running',
                        request_sha256=request_digest(request), started_at=time.time())
        write(root/'active.json', accepted)
        return dict({key: value for key, value in accepted.items() if key != 'params'}, owner_state='running')


def serve(worker_factory, run_root):
    """Run the single original Worker; an observer's exit never stops a call."""
    from autotqft.dshworker import execute, error_reply
    root = Path(run_root)/'worker'
    root.mkdir(parents=True, exist_ok=True)
    with (root/'owner.lock').open('a') as lease:
        fcntl.flock(lease, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if (root/'owner.json').exists():
            raise RuntimeError('This run already has a Worker owner; reconnect or use a fresh run.')
        worker = worker_factory()
        (root/'operations').mkdir(exist_ok=True)
        worker.checkpoint()
        owner = psutil.Process()
        client = psutil.Process(int(os.environ.get('AUTOTQFT_WORKER_CLIENT_PID', os.getppid())))
        write(root/'connection.json', dict(pid=client.pid, created_at=client.create_time(), connection=os.environ.get('AUTOTQFT_WORKER_CONNECTION', 'startup'), released=False))
        write(root/'owner.json', dict(pid=owner.pid, created_at=owner.create_time(), state='running', hello=worker.hello({})))
        current = None
        interruptible = False
        orderly = False
        closure = None

        def interrupt(_signum, _frame):
            nonlocal interruptible
            # Consume an interruption before unwinding. A repeated stop may
            # redeliver SIGINT, but must never interrupt native-child cleanup.
            if interruptible and current is not None and read(current)['state'] == 'stopping':
                interruptible = False
                raise OperationStopped()

        previous = signal.signal(signal.SIGINT, interrupt)
        try:
            while True:
                with lock(root):
                    if (root/'active.json').exists():
                        record = read(root/'active.json')
                        identifier = record['operation']
                        current = root/'active.json'
                    else:
                        if (root/'connection.json').exists():
                            connection = read(root/'connection.json')
                            if connection['released']:
                                closure = dict(reason='connection_released', observed_at=time.time(), connection=connection)
                            else:
                                try:
                                    client, observation = _observe_process(connection)
                                except Exception as error:
                                    closure = dict(reason='client_observation_failed', observed_at=time.time(),
                                                   connection=connection, error=type(error).__name__)
                                    raise
                                if client is None:
                                    closure = dict(reason='client_unavailable', observed_at=time.time(),
                                                   connection=connection, observation=observation)
                            if closure is not None:
                                # Fence admission before releasing the lock: cleanup
                                # can take time, but the dispatch loop is finished.
                                write(root/'owner.json', dict(read(root/'owner.json'), state='closing', closure=closure))
                                orderly = True
                                return 0
                        record = None
                if record is None:
                    time.sleep(.025)
                    continue
                slots_before = worker.proposal_slots()
                try:
                    interruptible = True
                    interrupt(None, None)  # Honor a stop received before dispatch.
                    reply = execute(worker, identifier, record['method'], record['params'])
                except OperationStopped:
                    reason = 'Operation explicitly stopped; no mathematical conclusion follows.'
                    worker.ledger['errors'].append(dict(method=record['method'], **{'class': 'unresolved'}, reason=reason))
                    reply = dict(jsonrpc='2.0', id=identifier, error=error_reply('unresolved', reason, -32002))
                finally:
                    interruptible = False
                worker.checkpoint()
                with lock(root):
                    # Arguments are no longer needed for transport after execution.
                    # Scientific owners retain their own original inputs/evidence.
                    completed = {key: value for key, value in record.items() if key != 'params'}
                    write(operation_path(root, identifier), dict(completed, state='completed', reply=reply,
                        slots_charged=worker.proposal_slots() - slots_before, finished_at=time.time()))
                    write(root/'owner.json', dict(read(root/'owner.json'), last_operation=identifier))
                    (root/'active.json').unlink()
                    current = None
        except BaseException as error:
            if closure is None:
                closure = dict(reason='worker_failed', observed_at=time.time(), error=type(error).__name__)
            raise
        finally:
            interruptible = False
            with lock(root):
                write(root/'owner.json', dict(read(root/'owner.json'), state='closing', closure=closure))
            closed = False
            try:
                worker.close()
                closed = orderly
            except BaseException as error:
                closure = dict(closure, cleanup_error=type(error).__name__)
                raise
            finally:
                with lock(root):
                    write(root/'owner.json', dict(read(root/'owner.json'), state='closed' if closed else 'failed', closure=closure))
                signal.signal(signal.SIGINT, previous)


def main():
    def integer(token):
        try:
            return int(token)
        except ValueError as error:
            raise Refused('JSON integer exceeds the configured Python conversion limit; no method was dispatched.', 'unsupported') from error
    try:
        result = control(Path(sys.argv[1]), json.loads(sys.stdin.read(), parse_int=integer))
        response = {'result': result}
    except Exception as error:
        response = {'error': {'code': -32010, 'data': {
            'class': error.classification if isinstance(error, Refused) else 'implementation_failure',
            'reason': str(error) if isinstance(error, Refused) else type(error).__name__}}}
    print(json.dumps(response))


if __name__ == '__main__':
    main()
