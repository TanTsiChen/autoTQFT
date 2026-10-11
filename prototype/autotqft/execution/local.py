"""A small local command runner with declared memory/thread occupancy.

The caller chooses work, dependencies and concurrency. Each named submission is
one ordinary foreground command; it must wait for its own compute children.
C owns no scientific data, estimates, result collection or automatic retries.
Runtime configuration supplies the shared allocation. Detached POSIX processes
outlive the submitting client; there is no automatic recovery after reboot.
"""

from contextlib import contextmanager
import fcntl
import json
import os
from pathlib import Path
import resource
import signal
import subprocess
import sys
import time

import psutil

THREAD_ENV = ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
              'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS')
TERMINAL = {'completed', 'failed', 'stopped'}


def _read(path):
    return json.loads(path.read_text())


def _write(path, value):
    temporary = path.with_suffix(path.suffix+'.tmp')
    temporary.write_text(json.dumps(value, indent=2)+'\n')
    temporary.replace(path)


@contextmanager
def _lock(pool):
    with (pool/'lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def _requirements(memory_bytes, threads):
    if any(type(x) is not int or x < 1 for x in (memory_bytes, threads)):
        raise ValueError('Memory bytes and threads must be positive integers.')
    return {'memory_bytes': memory_bytes, 'threads': threads}


def configure(directory, *, memory_bytes, threads):
    """Explicitly set this local pool's allocation; never resize running work.

    Choose it from the host and user authorization, not a repository-wide cap.
    Changing it can unblock pending jobs. Lowering it does not kill any process.
    threads counts declared CPU slots; this accounting is not an OS CPU quota.
    """
    limits = _requirements(memory_bytes, threads)
    pool = Path(directory).resolve()
    pool.mkdir(parents=True, exist_ok=True)
    with _lock(pool):
        (pool/'jobs').mkdir(exist_ok=True)
        _write(pool/'allocation.json', limits)
        if not (pool/'active.json').exists():
            _write(pool/'active.json', [])
    return pool


def _held(job):
    with (job/'lease').open('a') as lease:
        try:
            fcntl.flock(lease, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return True
    return False


def _occupied(pool):
    recorded = _read(pool/'active.json')
    active = [name for name in recorded if _occupation_alive(pool/'jobs'/name)]
    # The lease also belongs to the child command. An interrupted driver cannot
    # release a still-running calculation's declared resources.
    if active != recorded:
        _write(pool/'active.json', active)
    requests = [_read(pool/'jobs'/name/'request.json') for name in active]
    return active, {key: sum(x[key] for x in requests)
                    for key in ('memory_bytes', 'threads')}


def _identity(pid):
    return {'pid': pid, 'created_at': psutil.Process(pid).create_time()}


def _process(identity):
    """Check one recorded process, including PID reuse; never walk its tree."""
    if identity is not None:
        try:
            process = psutil.Process(identity['pid'])
            if process.create_time() == identity['created_at'] and process.is_running():
                if process.status() != psutil.STATUS_ZOMBIE:
                    return process
                # Reap our own detached driver if this is still its submitting
                # client. Other clients do not own its exit status.
                try:
                    os.waitpid(process.pid, os.WNOHANG)
                except ChildProcessError:
                    pass
        except psutil.NoSuchProcess:
            pass
    return None


def _group_alive(identity):
    """The command's own group, including children left after its leader exits."""
    if identity is None:
        return False
    try:
        if psutil.Process(identity['pid']).create_time() != identity['created_at']:
            return False
    except psutil.NoSuchProcess:
        pass  # The original group can outlive its leader, without a new leader.
    try:
        os.killpg(identity['pid'], 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        # Some POSIX kernels also report EPERM while a group is exiting.
        # Existence without signal permission is not evidence of released RAM.
        return True


def _occupation_alive(job):
    # The lease covers launch before the command registers. Group ownership
    # survives programs closing inherited descriptors and failed group leaders.
    return _held(job) or _group_alive(_read(job/'state.json').get('command_process'))


def _observation(job):
    state = _read(job/'state.json')
    driver_alive = _process(state.get('driver')) is not None
    held = job.name in _read(job.parent.parent/'active.json') and _occupation_alive(job)
    if state['status'] == 'stopping':
        if not driver_alive and not held:
            state = dict(state, status='stopped')
    elif not driver_alive and (state['status'] not in TERMINAL or held):
        state = dict(state, status='interrupted')
    if (job/'stop.json').exists():
        stop = _read(job/'stop.json')
        state = dict(state, stop_requested=stop['signal'])
        if 'error' in stop:
            state['stop_error'] = stop['error']
    return dict(state, driver_alive=driver_alive, resources_held=held)


def submit(directory, name, command, *, cwd, memory_bytes, threads, env=None):
    """Submit once and return a job directory; inspect that handle to reconnect.

    Repeating the same named submission never starts a second calculation.
    While waiting, it may correct memory/thread requirements for that command.
    A changed command, directory or environment needs a new name. The runtime
    environment overrides are explicit; C does not archive the caller's shell.
    Scientific files stay at the command's ordinary paths.
    memory_bytes is the caller's complete command requirement, including its
    reviewed process allowance. C accounts that value unchanged; it neither
    calls a numerical estimator nor adds another margin or RSS kill limit.
    threads declares CPU occupation and sets each supported library's thread
    environment before startup, including MKL_NUM_THREADS and
    VECLIB_MAXIMUM_THREADS. These are not a
    process-wide CPU limit; independent native thread pools can overlap.
    """
    requirements = _requirements(memory_bytes, threads)
    if not isinstance(name, str) or name in {'', '.', '..'} or Path(name).name != name:
        raise ValueError('Use a single job name.')
    if (not command or not isinstance(command, (list, tuple))
            or any(not isinstance(x, str) or '\0' in x for x in command)):
        raise ValueError('Command must be an argument list.')
    overrides = {} if env is None else dict(env)
    if any(not isinstance(k, str) or not isinstance(v, str) or '=' in k or not k
           or '\0' in k+v for k, v in overrides.items()):
        raise ValueError('Environment overrides must be string pairs.')
    pool = Path(directory).resolve()
    working = Path(cwd).resolve()
    request = dict(command=list(command), cwd=str(working), env=overrides, **requirements)
    job = pool/'jobs'/name
    with _lock(pool):
        _read(pool/'allocation.json')
        if job.exists():
            old = _read(job/'request.json')
            if any(old[key] != request[key] for key in ('command', 'cwd', 'env')):
                raise ValueError('This job name already denotes a different command.')
            if any(old[key] != request[key] for key in requirements):
                if _observation(job)['status'] != 'waiting' or (job/'stop.json').exists():
                    raise ValueError('Only a waiting command can revise its requirements.')
                _write(job/'request.json', request)
            return job
        if not working.is_dir():
            raise ValueError('Working directory must be a directory.')
        job.mkdir()
        _write(job/'request.json', request)
        state = {'status': 'waiting', 'submitted_at': time.time()}
        _write(job/'state.json', state)
        try:
            with (job/'driver.log').open('ab', buffering=0) as output, open(os.devnull, 'rb') as input:
                pid = os.posix_spawn(sys.executable,
                    [sys.executable, '-B', str(Path(__file__).resolve()), str(job)], os.environ,
                    setsid=True, file_actions=[(os.POSIX_SPAWN_DUP2, input.fileno(), 0),
                        (os.POSIX_SPAWN_DUP2, output.fileno(), 1),
                        (os.POSIX_SPAWN_DUP2, output.fileno(), 2)])
            state['driver'] = _identity(pid)
        except (OSError, psutil.NoSuchProcess) as failure:
            state.update(status='failed', launch_error=str(failure), finished_at=time.time())
        _write(job/'state.json', state)
    return job


def inspect(job):
    """Return facts, retained exit costs and paths; never load scientific data."""
    job = Path(job).resolve()
    pool = job.parent.parent
    with _lock(pool):
        request = _read(job/'request.json')
        state = _observation(job)
        _, occupied = _occupied(pool)
        allocation = _read(pool/'allocation.json')
        return dict(state, request=request, allocation=allocation, occupied=occupied,
                    job=str(job), log=str(job/'output.log'), driver_log=str(job/'driver.log'))


def stop(job, *, force=False):
    """Request termination explicitly; no elapsed-time or estimate kill rule."""
    job = Path(job).resolve()
    if force:
        # The driver may itself be suspended inside the pool lock. Its atomic
        # identity record can be read without that lock; psutil also checks PID
        # reuse before signalling. Children keep their own resource lease.
        driver = _process(_read(job/'state.json').get('driver'))
        if driver is not None:
            try:
                driver.kill()
            except psutil.NoSuchProcess:
                pass
    with _lock(job.parent.parent):
        state = _observation(job)
        if state['status'] not in TERMINAL or state['resources_held']:
            requested = int(signal.SIGKILL if force or state.get('stop_requested') == signal.SIGKILL
                            else signal.SIGTERM)
            _write(job/'stop.json', {'signal': requested})
            _send_stop(job, state.get('command_process'), requested)
            if requested == signal.SIGKILL:
                # The command group may still be exiting or its launcher may
                # not yet have registered. Only actual liveness releases it.
                _write(job/'state.json', dict(_read(job/'state.json'), status='stopping'))
    return inspect(job)


def _send_stop(job, identity, requested):
    """Called under the pool lock; keep signal failure visible to the caller."""
    if _group_alive(identity):
        try:
            os.killpg(identity['pid'], requested)
        except ProcessLookupError:
            pass
        except PermissionError as error:
            _write(job/'stop.json', {'signal': requested, 'error': str(error)})


def _command(job):
    """Publish the command identity before exec, even if the driver just died.

    This short launcher is replaced by the command, not another supervisor.
    It retains the inherited resource lease and owns its POSIX process group.
    """
    with _lock(job.parent.parent):
        state = _read(job/'state.json')
        if (job/'stop.json').exists() or _process(state.get('driver')) is None:
            return
        _write(job/'state.json', dict(state, status='running', pid=os.getpid(),
                                    command_process=_identity(os.getpid()), started_at=time.time()))
        request = _read(job/'request.json')
    # Python ignores these signals during its own startup. Match Popen's
    # restore_signals=True when replacing this short launcher by a native tool.
    for name in ('SIGPIPE', 'SIGXFZ', 'SIGXFSZ'):
        if hasattr(signal, name):
            signal.signal(getattr(signal, name), signal.SIG_DFL)
    os.execvpe(request['command'][0], request['command'], os.environ)


def _drive(job):
    pool = job.parent.parent
    process = None
    with (job/'lease').open('a') as lease:
        fcntl.flock(lease, fcntl.LOCK_EX | fcntl.LOCK_NB)
        with _lock(pool):
            state = _read(job/'state.json')
            state['driver'] = _identity(os.getpid())
            _write(job/'state.json', state)
        result = {}
        try:
            while True:
                with _lock(pool):
                    if (job/'stop.json').exists():
                        result = dict(status='stopped', finished_at=time.time())
                        return
                    request = _read(job/'request.json')
                    limits = _read(pool/'allocation.json')
                    active, occupied = _occupied(pool)
                    fits = all(occupied[key]+request[key] <= limits[key] for key in limits)
                    if fits:
                        _write(pool/'active.json', [*active, job.name])
                        state = dict(state, status='starting')
                        _write(job/'state.json', state)
                        break
                    reason = ('request_exceeds_allocation' if any(request[k] > limits[k] for k in limits)
                              else 'occupied_resources')
                    _write(job/'state.json', dict(state, waiting_for=reason))
                time.sleep(1)
            environment = os.environ.copy()
            environment.update(request['env'])
            environment.update({key: str(request['threads']) for key in THREAD_ENV})
            environment['PYTHONUNBUFFERED'] = '1'
            with (job/'output.log').open('ab', buffering=0) as output:
                started = time.monotonic()
                process = subprocess.Popen([sys.executable, '-B', str(Path(__file__).resolve()),
                                            str(job), '--command'], cwd=request['cwd'], env=environment,
                    stdout=output, stderr=subprocess.STDOUT, start_new_session=True,
                    pass_fds=(lease.fileno(),))
                sent = None
                while process.poll() is None:
                    if (job/'stop.json').exists():
                        with _lock(pool):
                            requested = _read(job/'stop.json')['signal']
                            if sent != requested:
                                _send_stop(job, _read(job/'state.json').get('command_process'), requested)
                                sent = requested
                    time.sleep(.1)
                status = ('stopped' if (job/'stop.json').exists()
                          else 'completed' if process.returncode == 0 else 'failed')
                # One foreground child per driver. OS exit accounting needs no
                # process walk or client permission; it is an observation only.
                usage = resource.getrusage(resource.RUSAGE_CHILDREN)
                result = dict(status=status, returncode=process.returncode, finished_at=time.time(),
                    usage={'elapsed_seconds': time.monotonic()-started,
                           'user_cpu_seconds': usage.ru_utime,
                           'system_cpu_seconds': usage.ru_stime,
                           'max_rss_bytes': int(usage.ru_maxrss)*(1 if sys.platform == 'darwin' else 1024),
                           'rss_scope': 'OS child high-water mark; not a sum of concurrent descendants.'})
        except Exception as error:
            # If the driver failed while its child is alive, keep its lease and
            # resource entry: the child inherited the descriptor. No auto retry.
            result = dict(status='interrupted' if process is not None and process.poll() is None else 'failed',
                          execution_error=str(error), finished_at=time.time())
        finally:
            with _lock(pool):
                state = dict(_read(job/'state.json'), **result)
                remaining = _group_alive(state.get('command_process'))
                if remaining:
                    state.update(status='interrupted', execution_error=state.get('execution_error',
                        'The foreground command exited with processes still in its group.'))
                _write(job/'state.json', state)
                if ((process is None or process.poll() is not None)
                        and not remaining):
                    active = _read(pool/'active.json')
                    _write(pool/'active.json', [x for x in active if x != job.name])


if __name__ == '__main__':
    job = Path(sys.argv[1]).resolve()
    if sys.argv[2:] == ['--command']:
        _command(job)
    else:
        _drive(job)
