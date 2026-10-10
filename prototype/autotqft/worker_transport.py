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


def process(identity):
    try:
        observed = psutil.Process(identity['pid'])
        if observed.create_time() == identity['created_at'] and observed.is_running() and observed.status() != psutil.STATUS_ZOMBIE:
            return observed
    except psutil.NoSuchProcess:
        pass
    return None


def operation_path(root, identifier):
    if not isinstance(identifier, str) or not re.fullmatch(r'[a-zA-Z0-9_-]+', identifier):
        raise Refused('Invalid operation identifier.', 'invalid_request')
    return root/'operations'/(identifier+'.json')


def view(root, identifier, owner):
    path = operation_path(root, identifier)
    record = read(path) if path.exists() else read(root/'active.json')
    if record['operation'] != identifier:
        raise Refused('Unknown operation.', 'invalid_request')
    result = {key: value for key, value in record.items() if key != 'params'}
    if result['state'] != 'completed' and process(owner) is None:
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
            return {'state': 'idle'} if identifier is None else view(root, identifier, owner)
        identifier = request['operation']
        path = operation_path(root, identifier)
        if action in {'status', 'stop'}:
            selected = view(root, identifier, owner)
            if action == 'stop' and selected['state'] == 'running':
                write(root/'active.json', dict(read(root/'active.json'), state='stopping'))
                execution = process(owner)
                if execution is not None:
                    execution.send_signal(signal.SIGINT)
                selected = view(root, identifier, owner)
            return selected
        if action != 'submit':
            raise Refused('Unknown transport action.', 'invalid_request')
        method, params = request['method'], request.get('params') or {}
        digest = hashlib.sha256(json.dumps([method, params], sort_keys=True).encode()).hexdigest()
        active = read(root/'active.json') if (root/'active.json').exists() else None
        if path.exists() or (active is not None and active['operation'] == identifier):
            previous = view(root, identifier, owner)
            if previous['request_sha256'] != digest:
                raise Refused('Operation identifier already binds a different request.', 'invalid_request')
            return previous
        connection = read(root/'connection.json')
        if connection['connection'] != request['connection'] or connection['released']:
            raise Refused('Connection released or replaced; no new operation was admitted.')
        if process(owner) is None:
            raise Refused('Worker exited; retain its results and use a fresh research invocation.')
        if (root/'active.json').exists():
            raise Refused('Worker is busy with operation ' + read(root/'active.json')['operation'] + '; no new operation was admitted.')
        record = dict(kind='worker_operation', operation=identifier, method=method, params=params, state='running',
                      request_sha256=digest, started_at=time.time())
        write(root/'active.json', record)
        return view(root, identifier, owner)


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
        write(root/'owner.json', dict(pid=owner.pid, created_at=owner.create_time(), hello=worker.hello({})))
        current = None
        executing = False

        def interrupt(_signum, _frame):
            # Never interrupt checkpoint/result publication or a different call.
            if executing and current is not None and read(current)['state'] == 'stopping':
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
                            if connection['released'] or process(connection) is None:
                                return 0
                        record = None
                if record is None:
                    time.sleep(.025)
                    continue
                slots_before = worker.proposal_slots()
                try:
                    executing = True
                    if read(current)['state'] == 'stopping':
                        raise OperationStopped()
                    reply = execute(worker, identifier, record['method'], record['params'])
                except OperationStopped:
                    reason = 'Operation explicitly stopped; no mathematical conclusion follows.'
                    worker.ledger['errors'].append(dict(method=record['method'], **{'class': 'unresolved'}, reason=reason))
                    reply = dict(jsonrpc='2.0', id=identifier, error=error_reply('unresolved', reason, -32002))
                finally:
                    executing = False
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
        finally:
            signal.signal(signal.SIGINT, previous)
            worker.close()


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
