"""A small local command runner with declared memory/thread occupancy.

The caller chooses work, dependencies and concurrency. Each named submission is
one ordinary foreground command; it must wait for its own compute children.
C owns no scientific data, estimates, result collection or automatic retries.
Runtime configuration supplies the shared allocation. Detached POSIX processes
outlive the submitting client; there is no automatic recovery after reboot.
"""

from contextlib import contextmanager, nullcontext
import fcntl
import json
import os
from pathlib import Path
import resource
import signal
import subprocess
import sys
import tempfile
import time

import psutil

THREAD_ENV = ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
              'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS',
              'NUMBA_NUM_THREADS')
TERMINAL = {'completed', 'failed', 'stopped'}


def _read(path):
    return json.loads(path.read_text())


def _write(path, value):
    with tempfile.NamedTemporaryFile(mode='w', dir=path.parent, prefix='.'+path.name,
                                     suffix='.tmp', delete=False) as stream:
        temporary = Path(stream.name)
        try:
            stream.write(json.dumps(value, indent=2)+'\n')
            stream.close()
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)


@contextmanager
def _lock(pool):
    with (pool/'lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def _requirements(memory_bytes, threads):
    if any(type(x) is not int or x < 1 for x in (memory_bytes, threads)):
        raise ValueError('Memory bytes and threads must be positive integers.')
    return {'memory_bytes': memory_bytes, 'threads': threads}


def _launcher(job, *mode):
    # Preserve absent/empty LC_CTYPE across Python's control-process startup.
    return [sys.executable, '-B', str(Path(__file__).resolve()),
            json.dumps(os.environ.get('LC_CTYPE')), *mode, str(job)]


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


def _occupied(pool):
    recorded = _read(pool/'active.json')
    # Inspection is read-only. The next admission writes the reconciled list.
    # Completed operational directories may be retired by their owner.
    active = [name for name in recorded if (pool/'jobs'/name).is_dir()
              and _occupation_alive(pool/'jobs'/name)]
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


def _group_alive(identity, *, exclude=None):
    """One job's group; zombies occupy no execution resources.

    A live leader is the normal constant-cost case. After leader loss, or once
    the foreground command returns, inspect group membership rather than a
    parent/child tree: surviving children can have been reparented. Only PID,
    group and process status are read, never arguments or scientific data.
    """
    if identity is None:
        return False
    try:
        if psutil.Process(identity['pid']).create_time() != identity['created_at']:
            return False
    except psutil.NoSuchProcess:
        pass  # The original group can outlive its leader, without a new leader.
    try:
        os.killpg(identity['pid'], 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        # macOS can return EPERM for a group containing only an unreaped
        # zombie. Resolve membership below; permission alone proves neither
        # live computation nor release.
        pass
    leader = _process(identity)
    if leader is not None and leader.pid != exclude:
        return True
    for pid in psutil.pids():
        # macOS lists kernel PID 0; POSIX getpgid(0) means our own group.
        if pid <= 0 or pid == exclude:
            continue
        try:
            if os.getpgid(pid) == identity['pid'] and psutil.Process(pid).status() != psutil.STATUS_ZOMBIE:
                return True
        except (ProcessLookupError, psutil.NoSuchProcess):
            pass
    return False


def _occupation_alive(job):
    return _group_alive(_read(job/'state.json').get('driver'))


def _stop_signal(job):
    # Monotone, atomic intent markers need no lock owned by a running process.
    # Concurrent gentle/force requests cannot downgrade a forced stop.
    if (job/'kill').exists():
        return signal.SIGKILL
    if (job/'stop').exists():
        return signal.SIGTERM
    return None


def _observation(job):
    state = _read(job/'state.json')
    driver_alive = _process(state.get('driver')) is not None
    held = job.name in _read(job.parent.parent/'active.json') and _occupation_alive(job)
    requested = _stop_signal(job)
    if requested and not driver_alive and not held and state['status'] not in TERMINAL:
        state = dict(state, status='stopped')
    elif not driver_alive and (state['status'] not in TERMINAL or held):
        state = dict(state, status='interrupted')
    elif driver_alive and state['status'] in TERMINAL:
        # The final record is written before the driver exits. Do not report
        # complete release while that process is still finalizing the job.
        state = dict(state, status='stopping' if requested else 'running')
    if requested:
        state = dict(state, stop_requested=int(requested))
    try:
        state['stop_error'] = _read(job/'stop-error.json')['error']
    except FileNotFoundError:
        pass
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
    environment before startup, including MKL_NUM_THREADS,
    VECLIB_MAXIMUM_THREADS and NUMBA_NUM_THREADS. These are not a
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
                if _observation(job)['status'] != 'waiting' or _stop_signal(job):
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
                    _launcher(job), os.environ,
                    setsid=True, file_actions=[(os.POSIX_SPAWN_DUP2, input.fileno(), 0),
                        (os.POSIX_SPAWN_DUP2, output.fileno(), 1),
                        (os.POSIX_SPAWN_DUP2, output.fileno(), 2)])
            state['driver'] = _identity(pid)
        except (OSError, psutil.NoSuchProcess) as failure:
            state.update(status='failed', launch_error=str(failure), finished_at=time.time())
        _write(job/'state.json', state)
    return job


def request(directory, name):
    """Read one original under submission's publication lock.

    Only an absent directory returns None. Incomplete, malformed and unreadable
    originals remain errors; they do not authorize a replacement submission.
    This observation does not reserve a name. submit still owns creation and
    unchanged-command reentry after the reader releases the lock.
    """
    if not isinstance(name, str) or name in {'', '.', '..'} or Path(name).name != name:
        raise ValueError('Use a single job name.')
    pool = Path(directory).resolve(strict=True)
    with _lock(pool):
        job = pool/'jobs'/name
        if not os.path.lexists(job):
            return None
        original = _read(job/'request.json')
        if not isinstance(original, dict):
            raise ValueError('Invalid original local request.')
        return original


def inspect(job):
    """Return facts, retained exit costs and paths; never load scientific data."""
    job = Path(job).resolve()
    pool = job.parent.parent
    request = _read(job/'request.json')
    state = _observation(job)
    _, occupied = _occupied(pool)
    allocation = _read(pool/'allocation.json')
    from . import command_cost
    result = dict(state, request=request, allocation=allocation, occupied=occupied,
                  job=str(job), log=str(job/'output.log'), driver_log=str(job/'driver.log'))
    from . import process_usage
    try:
        if observed := process_usage.read(job/'process-usage.json'):
            result['process_usage'] = observed
    except (OSError, ValueError, RecursionError) as error:
        result['process_usage_error'] = str(error)
    result['cost'] = command_cost(result, backend='local')
    return result


def stop(job, *, force=False):
    """Request termination explicitly; no elapsed-time or estimate kill rule."""
    job = Path(job).resolve()
    state = _observation(job)
    if state['status'] not in TERMINAL or state['resources_held']:
        (job/('kill' if force else 'stop')).touch()
        _send_stop(job, state.get('driver'), _stop_signal(job))
    return inspect(job)


def _send_stop(job, identity, requested):
    """Signal the pre-registered job group without taking its pool lock."""
    if _group_alive(identity):
        try:
            os.killpg(identity['pid'], requested)
        except ProcessLookupError:
            pass
        except PermissionError as error:
            _write(job/'stop-error.json', {'signal': int(requested), 'error': str(error)})
        else:
            (job/'stop-error.json').unlink(missing_ok=True)


def _command(job):
    """Check cancellation immediately before exec; no locks or state writes.

    The driver already owns and records this process group. This small bootstrap
    closes the cancellation/driver-loss window between Popen and native exec.
    """
    if _stop_signal(job) or _process(_read(job/'state.json').get('driver')) is None:
        return
    request = _read(job/'request.json')
    # Python ignores these signals during its own startup. Match Popen's
    # restore_signals=True when replacing this short launcher by a native tool.
    for name in ('SIGPIPE', 'SIGXFZ', 'SIGXFSZ'):
        if hasattr(signal, name):
            signal.signal(getattr(signal, name), signal.SIG_DFL)
    environment = os.environ.copy()
    environment.update(request['env'])
    environment.update({key: str(request['threads']) for key in THREAD_ENV})
    environment['PYTHONUNBUFFERED'] = '1'
    os.execvpe(request['command'][0], request['command'], environment)


def _drive(job):
    pool = job.parent.parent
    process = None
    # Catch, rather than ignore, TERM: native exec restores a caught handler to
    # the default. A gentle group stop leaves this driver to collect the child.
    signal.signal(signal.SIGTERM, lambda *_: (job/'stop').touch())
    with _lock(pool):
        state = _read(job/'state.json')
        state['driver'] = _identity(os.getpid())
        _write(job/'state.json', state)
    result = {}
    try:
        while True:
            with _lock(pool):
                if _stop_signal(job):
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
        with (job/'output.log').open('ab', buffering=0) as output:
            started = time.monotonic()
            process = subprocess.Popen(_launcher(job, '--command'), cwd=request['cwd'],
                stdout=output, stderr=subprocess.STDOUT)
            # Same pre-registered group throughout startup, exec and computation.
            # The child never acquires the pool lock or writes this state.
            with _lock(pool):
                state = dict(state, status='running', pid=process.pid, started_at=time.time())
                _write(job/'state.json', state)
            sent = None
            observer = nullcontext()
            if sys.platform == 'linux':
                # This driver is executed directly from its operator-owned
                # source directory; no scientific import path is involved.
                from process_usage import ObserveProcess
                observer = ObserveProcess(process.pid, job/'process-usage.json')
            with observer:
                while process.poll() is None:
                    requested = _stop_signal(job)
                    if requested is not None and sent != requested:
                        _send_stop(job, state['driver'], requested)
                        sent = requested
                    time.sleep(.1)
            status = ('stopped' if _stop_signal(job)
                      else 'completed' if process.returncode == 0 else 'failed')
            usage = resource.getrusage(resource.RUSAGE_CHILDREN)
            result = dict(status=status, returncode=process.returncode, finished_at=time.time(),
                usage={'elapsed_seconds': time.monotonic()-started,
                       'user_cpu_seconds': usage.ru_utime,
                       'system_cpu_seconds': usage.ru_stime,
                       'max_rss_bytes': int(usage.ru_maxrss)*(1 if sys.platform == 'darwin' else 1024),
                       'rss_scope': 'OS child high-water mark; not a sum of concurrent descendants.'})
    except Exception as error:
        result = dict(status='interrupted' if process is not None and process.poll() is None else 'failed',
                      execution_error=str(error), finished_at=time.time())
    finally:
        remaining = _group_alive(state['driver'], exclude=os.getpid())
        with _lock(pool):
            state = dict(state, **result)
            if remaining:
                state.update(status='interrupted', execution_error=state.get('execution_error',
                    'The foreground command exited with processes still in its group.'))
            _write(job/'state.json', state)
        # Do not release on intent or while this driver is alive. Read-only
        # observations and the next admission derive release from group exit.


if __name__ == '__main__':
    locale = json.loads(sys.argv[1])
    if locale is None:
        os.environ.pop('LC_CTYPE', None)
    else:
        os.environ['LC_CTYPE'] = locale
    job = Path(sys.argv[-1]).resolve()
    if sys.argv[2:-1] == ['--command']:
        _command(job)
    else:
        _drive(job)
