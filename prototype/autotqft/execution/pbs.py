"""Ordinary single-node commands through OpenPBS/PBS Professional.

PBS owns scheduling and resource release. This adapter has no scientific input,
method selection, data copying, dependency graph or automatic resubmission.
Profiles and the small operational directories are private runtime information.
"""

import base64
import json
from pathlib import Path, PurePosixPath
import re
import shlex
import subprocess
import time

from . import command_cost


THREAD_ENV = ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
              'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS',
              'NUMBA_NUM_THREADS')

# Use the local runner's exec-failure lookup semantics. Shell file tests
# cannot determine whether exec will succeed (for example, a missing shebang
# interpreter), and shell/env operands reinterpret some literal program names.
# Bootstrap before applying the scientific command's environment; -I -S keeps
# its Python settings and packages out of this standard-library-only process.
_EXEC_COMMAND = """import errno, json, os, signal, sys
command, overrides = json.loads(sys.argv[1])
environment = dict(os.environ)
# Python can coerce LC_CTYPE during startup, even with -I. The shell passes
# the original presence/value separately; explicit command settings win last.
if sys.argv[2]:
    environment['LC_CTYPE'] = sys.argv[3]
else:
    environment.pop('LC_CTYPE', None)
environment.update(overrides)
# Match the local runner and subprocess's native-child signal defaults.
for name in ('SIGPIPE', 'SIGXFZ', 'SIGXFSZ'):
    if hasattr(signal, name):
        signal.signal(getattr(signal, name), signal.SIG_DFL)
paths = ([command[0]] if '/' in command[0] else
         [os.path.join(part or '.', command[0]) for part in os.get_exec_path(environment)])
failure = None
for path in paths:
    try:
        # An explicit path also prevents shebang interpreters from treating a
        # relative script name such as -c as one of their own options.
        os.execve(path if os.path.isabs(path) else './'+path, command, environment)
    except OSError as error:
        if failure is None or failure.errno in (errno.ENOENT, errno.ENOTDIR):
            failure = error
print(str(failure), file=sys.stderr)
sys.exit(127 if failure.errno in (errno.ENOENT, errno.ENOTDIR) else 126)
"""


def _positive(value, name):
    if type(value) is not int or value < 1:
        raise ValueError(f'{name} must be a positive integer.')
    return value


def _absolute(value):
    if not isinstance(value, str) or not value.startswith('/') or '\0' in value:
        raise ValueError('Use an absolute compute-side path.')
    return value


def _duration(seconds):
    _positive(seconds, 'walltime_seconds')
    return f'{seconds//3600:02d}:{seconds//60%60:02d}:{seconds%60:02d}'


def _job_id(value):
    if not re.fullmatch(r'[0-9]+(?:\.[A-Za-z0-9_.-]+)?', value):
        raise ValueError('Expected one ordinary PBS job identifier.')
    return value


def _host(value):
    if not isinstance(value, str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9.-]*', value):
        raise ValueError('Use the configured PBS physical hostname, not an SSH alias or resource expression.')
    return value.lower().split('.')[0]


class Cluster:
    """One private site profile; SSH aliases may own ports and key locations.

    An empty hop list runs PBS commands on the current host. For multiple hops,
    each SSH command runs from the preceding host, using its SSH configuration.
    A single alias may instead use OpenSSH ProxyJump. No credentials are copied.
    """

    def __init__(self, *, work_root, compute_host, login_hosts, ssh_hops=(), pbs_bin='', queue=None,
                 account=None, project=None, walltime_seconds=None, launcher_python='python3',
                 memory_reservation_bytes=None):
        self.work_root = _absolute(work_root)
        if not isinstance(login_hosts, (list, tuple)) or not login_hosts:
            raise ValueError('Declare the login hosts separately from the compute host.')
        if _host(compute_host) in {_host(host) for host in login_hosts}:
            raise ValueError('A login host cannot be a compute destination.')
        self.compute_host = compute_host
        self.login_hosts = tuple(login_hosts)
        if (not isinstance(ssh_hops, (list, tuple)) or
                any(not isinstance(h, str) or not h or h.startswith('-') or
                    any(c.isspace() for c in h) or '\0' in h for h in ssh_hops)):
            raise ValueError('ssh_hops must contain SSH destinations or aliases.')
        self.ssh_hops = tuple(ssh_hops)
        self.pbs_bin = pbs_bin
        self.queue, self.account, self.project = queue, account, project
        if walltime_seconds is not None:
            _positive(walltime_seconds, 'walltime_seconds')
        self.walltime_seconds = walltime_seconds
        # Operator-selected admission allowance, separate from a command's
        # estimated demand. For whole-host use the site must qualify that this
        # consumable covers all CPU pools on every authorized physical host.
        self.memory_reservation_bytes = (None if memory_reservation_bytes is None else
            _positive(memory_reservation_bytes, 'memory_reservation_bytes'))
        if (not isinstance(launcher_python, str) or not launcher_python or
                '\0' in launcher_python or launcher_python.startswith('-')):
            raise ValueError('Select a compute-side Python 3 launcher command or path.')
        self.launcher_python = launcher_python

    def run(self, arguments, *, input=None, check=True):
        """Short control command, also usable for native site inspection/staging.

        The 30-second whole-call timeout also covers response transfer; use
        ordinary binary file-transfer tools for large scientific files.
        This timeout is not the submitted computation's walltime. A lost
        submission response is ambiguous: inspect its directory/queue, never
        automatically submit the same calculation again.
        """
        command = list(arguments)
        for host in reversed(self.ssh_hops):
            command = ['ssh', '-T', '-o', 'BatchMode=yes', '-o',
                       'StrictHostKeyChecking=yes', '-o', 'LogLevel=ERROR',
                       '-o', 'ConnectTimeout=10', host, shlex.join(command)]
        return subprocess.run(command, input=input, capture_output=True,
                              text=True, check=check, timeout=30)

    def pbs_command(self, name):
        return str(PurePosixPath(self.pbs_bin)/name) if self.pbs_bin else name


def load(path, name):
    """Read and validate only the selected private site profile."""
    document = json.loads(Path(path).read_text())
    return Cluster(**document['clusters'][name])


def observe(cluster):
    """Read native queue and all vnodes for the selected physical host.

    These are observations, not an admission decision or proof of physical
    idleness. In particular, queue default chunks and indirect vnode resources
    must remain visible; an aggregate host's free state is insufficient.
    """
    queue, _, server = (cluster.queue or '').partition('@')
    servers = json.loads(cluster.run([
        cluster.pbs_command('qstat'), '-Bf', '-F', 'json',
        *([server] if server else [])]).stdout)['Server']
    if len(servers) != 1:
        raise ValueError('Select one PBS server before observing its queue.')
    server_name, attributes = next(iter(servers.items()))
    queue = queue or attributes.get('default_queue')
    if not queue:
        raise ValueError('The selected server has no default queue; select a queue explicitly.')
    destination = queue + ('@'+server if server else '')
    queues = json.loads(cluster.run([
        cluster.pbs_command('qstat'), '-Qf', '-F', 'json', destination]).stdout)['Queue']
    nodes = json.loads(cluster.run([
        cluster.pbs_command('pbsnodes'), *(['-s', server] if server else []),
        '-av', '-F', 'json']).stdout)['nodes']
    return {'observed_at': time.time(), 'queue': destination, 'queue_attributes': queues[queue],
            'server': server_name, 'server_attributes': attributes,
            'vnodes': {name: node for name, node in nodes.items()
                       if node.get('resources_available', {}).get('host', '').lower().split('.')[0]
                       == _host(cluster.compute_host)}}


def _script(directory, command, cwd, env, compute_hosts, launcher_python='python3'):
    q = shlex.quote
    launch = shlex.join([launcher_python, '-I', '-S', '-c', _EXEC_COMMAND,
                         json.dumps([list(command), env])])
    # A completion receipt is needed on sites without PBS job history. It says
    # only that the foreground command exited, never that the science converged.
    # SIGKILL/node loss can leave no receipt; absence never means success.
    return '\n'.join([
        '#!/bin/sh', 'umask 077', 'command_started_at=',
        'finish() {', '  code=$?', '  trap - 0',
        '  printf \'{"job_id":"%s","exit_code":%d,"started_at":%s,"finished_at":%s}\\n\' '
        '"$PBS_JOBID" "$code" "${command_started_at:-null}" "$(date +%s)" > '+q(directory+'/exit.json.tmp'),
        '  mv -- '+q(directory+'/exit.json.tmp')+' '+q(directory+'/exit.json'),
        '  exit "$code"', '}', 'trap finish 0',
        "trap 'exit 129' HUP", "trap 'exit 130' INT", "trap 'exit 143' TERM",
        'exec > '+q(directory+'/output.log')+' 2>&1',
        'test -n "${PBS_JOBID:-}" || { echo "PBS allocation required" >&2; exit 125; }',
        'actual_host=$(hostname -s) || exit',
        'case "$(printf %s "$actual_host" | tr \'[:upper:]\' \'[:lower:]\')" in',
        '  '+'|'.join(q(_host(host)) for host in compute_hosts)+') ;;',
        '  *) echo "Unexpected execution host; command not started" >&2; exit 125 ;;',
        'esac',
        'printf \'{"hostname":"%s"}\\n\' "$actual_host" > '+q(directory+'/execution.json'),
        'cd -- '+q(cwd)+' || exit',
        # Dated foreground-command timing survives sites without job history.
        # This is second-resolution elapsed time, not CPU use or a deadline.
        'command_started_at=$(date +%s) || exit',
        # The launcher replaces this child; it owns no queue, waiter or retry.
        # The parent retains receipt writing in its original control environment.
        '(exec '+launch+' "${LC_CTYPE+x}" "${LC_CTYPE-}")', '',
    ])


def _command_request(cluster, command, *, cwd, memory_bytes, threads, env=None,
                    walltime_seconds=None, compute_hosts=None):
    """Resolve a command's effective requirements without filesystem or control I/O.

    Submission and callers comparing a retained request use this same value.
    Profile fields that affect the command belong here, not in host adapters.
    """
    _positive(memory_bytes, 'memory_bytes'); _positive(threads, 'threads')
    cwd = _absolute(cwd)
    if (not isinstance(command, (list, tuple)) or not command or
            any(not isinstance(x, str) or '\0' in x for x in command)):
        raise ValueError('Command must be an argument list.')
    overrides = dict(env or {})
    if any(not isinstance(k, str) or not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', k)
           or not isinstance(v, str) or '\0' in v for k, v in overrides.items()):
        raise ValueError('Environment overrides must be shell variable/string pairs.')
    overrides.update({key: str(threads) for key in THREAD_ENV})
    seconds = cluster.walltime_seconds if walltime_seconds is None else walltime_seconds
    if seconds is None:
        raise ValueError('Set walltime_seconds in the site profile or this request; '
                         'do not silently inherit an unknown scheduler deadline.')
    _duration(seconds)
    request = dict(command=list(command), cwd=cwd, memory_bytes=memory_bytes,
                   threads=threads, env=overrides, walltime_seconds=seconds,
                   compute_host=cluster.compute_host)
    if cluster.memory_reservation_bytes is not None:
        request['memory_reservation_bytes'] = max(memory_bytes, cluster.memory_reservation_bytes)
    if compute_hosts is not None:
        if not isinstance(compute_hosts, (list, tuple)) or not compute_hosts:
            raise ValueError('Declare a nonempty list of authorized compute hosts.')
        hosts = sorted({_host(host) for host in compute_hosts})
        if set(hosts) & {_host(host) for host in cluster.login_hosts}:
            raise ValueError('A login host cannot be an authorized compute host.')
        if _host(cluster.compute_host) not in hosts:
            raise ValueError('The selected host must be among the authorized compute hosts.')
        request['compute_hosts'] = hosts
    return request


def _effective_request(request):
    """Compare effective permissions/allocation without rewriting original records."""
    return dict(request, compute_host=_host(request['compute_host']),
                memory_reservation_bytes=request.get('memory_reservation_bytes', request['memory_bytes']),
                compute_hosts=sorted({_host(host) for host in
                    request.get('compute_hosts', [request['compute_host']])}))


def control_error(error):
    """Bounded private diagnostics, never the control argv or its environment.

    A native error explains an unsuccessful observation/action; it does not
    establish whether an uncertain submission or adjustment was accepted.
    """
    result = {'error_type': type(error).__name__}
    if isinstance(error, subprocess.CalledProcessError):
        result['exit_code'] = error.returncode
    detail = getattr(error, 'stderr', None)
    if isinstance(detail, bytes):
        detail = detail.decode('utf-8', errors='replace')
    if detail:
        result['message'] = detail[-4000:]
    elif isinstance(error, subprocess.TimeoutExpired):
        result['message'] = 'Control observation or action timed out; its outcome may be unknown.'
    elif isinstance(error, OSError) and error.strerror:
        result['message'] = error.strerror
    elif isinstance(error, ValueError):
        result['message'] = str(error)[-4000:]
    return result


def submit(cluster, name, command, *, cwd, memory_bytes, threads, env=None,
           walltime_seconds=None, compute_hosts=None):
    """Submit a named foreground command or return its unchanged original.

    Inputs/runtime must already be available on eligible compute nodes. Reuse a
    job directory through inspect(). Repeating the same named request returns
    that directory without submitting again. A different request needs a new
    name; an incomplete submission is never overwritten or resubmitted.
    Scientific outputs belong outside this small operational directory.
    memory_bytes is the caller's complete requirement/allowance. The selected
    profile may reserve more memory for admission isolation; the retained request
    keeps those amounts separate. This is a native PBS reservation, not an
    estimate of consumption or proof of OS enforcement. No role is inferred.
    compute_hosts optionally grants destinations for later native queued-job
    placement changes. The launch script enforces that fixed authorization;
    PBS owns the current selected host. Omission authorizes only compute_host.
    threads requests ncpus/ompthreads and sets supported library thread variables,
    including MKL_NUM_THREADS, VECLIB_MAXIMUM_THREADS and NUMBA_NUM_THREADS. Aggregate CPU
    enforcement is site-dependent;
    library settings alone do not enforce a process-wide quota.
    """
    if not re.fullmatch(r'[A-Za-z][A-Za-z0-9_-]{0,63}', name):
        raise ValueError('Use an ordinary PBS name of at most 64 characters.')
    request = _command_request(cluster, command, cwd=cwd, memory_bytes=memory_bytes,
                              threads=threads, env=env, walltime_seconds=walltime_seconds,
                              compute_hosts=compute_hosts)
    cwd, overrides = request['cwd'], request['env']
    reserved_memory = request.get('memory_reservation_bytes', memory_bytes)
    duration = _duration(request['walltime_seconds'])
    directory = str(PurePosixPath(cluster.work_root)/name)
    retained = _read(cluster, directory, 'request.json')
    if retained:
        if _effective_request(json.loads(retained)) != _effective_request(request):
            raise ValueError('Use a new name for a changed PBS command or requirement.')
        return directory
    args = [cluster.pbs_command('qsub'), '-f', '-N', name, '-S', '/bin/sh',
            '-C', '', '-m', 'n', '-r', 'n', '-j', 'oe', '-k', 'oe',
            '-l', f'select=1:ncpus={threads}:mpiprocs=1:ompthreads={threads}:'
                  f'mem={(reserved_memory+1023)//1024}kb:host={cluster.compute_host}',
            '-l', 'walltime='+duration]
    for flag, value in (('-q', cluster.queue), ('-A', cluster.account),
                        ('-P', cluster.project)):
        if value is not None:
            args.extend([flag, value])
    args.append(directory+'/run.sh')
    q = shlex.quote
    prepare = '\n'.join([
        'set -eu', 'umask 077', 'mkdir -p -- '+q(cluster.work_root),
        'mkdir -- '+q(directory),
        'printf %s '+q(json.dumps(request, sort_keys=True))+' > '+q(directory+'/request.json.tmp'),
        'mv -- '+q(directory+'/request.json.tmp')+' '+q(directory+'/request.json'),
        'printf %s '+q(_script(directory, command, cwd, overrides,
                              request.get('compute_hosts', [cluster.compute_host]),
                              cluster.launcher_python))+' > '+q(directory+'/run.sh'),
        shlex.join(args)+' > '+q(directory+'/job_id.tmp')+' 2> '+q(directory+'/submission.err')+
        ' || { code=$?; cat -- '+q(directory+'/submission.err')+' >&2; exit "$code"; }',
        'mv -- '+q(directory+'/job_id.tmp')+' '+q(directory+'/job_id'),
        'cat -- '+q(directory+'/job_id'),
    ])
    result = cluster.run(['sh', '-c', prepare])
    _job_id(result.stdout.strip())
    return directory


def _read(cluster, directory, name):
    path = _absolute(directory)+'/'+name
    # An absent receipt is normal while pending/running or after an interruption.
    script = 'if test -f '+shlex.quote(path)+'; then cat -- '+shlex.quote(path)+'; fi'
    return cluster.run(['sh', '-c', script]).stdout.strip()


def _record_files(cluster, directories, names):
    """Read small original records in one control call, using only the shell.

    Encode each payload and its read status before NUL framing so arbitrary
    file bytes cannot corrupt other records. The script travels on stdin, not
    a growing argv. Failed reads remain distinct from absent optional files.
    """
    script = []
    for directory in directories:
        for name in names:
            path = shlex.quote(_absolute(directory)+'/'+name)
            reader = f'tail -c 16000 -- {path}' if name == 'output.log' else f'cat -- {path}'
            # Preserve both the read and encoding exit status; pipeline success
            # must not hide an unreadable request, receipt or diagnostic.
            command = (f'{{ {reader}; printf "\\000%d" "$?"; }} | base64; '
                       'printf "\\000%d\\000" "$?"')
            script.append(command if name == 'request.json' else
                          f'if test -f {path}; then {command}; else printf "\\0000\\000"; fi')
    result = cluster.run(['sh'], input='\n'.join(script))
    fields = result.stdout.split('\0')
    if len(fields) != 2*len(names)*len(directories)+1 or fields[-1]:
        raise ValueError('Incomplete or invalid retained PBS record framing.')
    records = []
    for index, directory in enumerate(directories):
        offset = 2*len(names)*index
        record, errors = {}, {}
        for position, name in enumerate(names):
            value, code = fields[offset+2*position:offset+2*position+2]
            try:
                if code == '0' and value:
                    raw, status = base64.b64decode(''.join(value.split()), validate=True).rsplit(b'\0', 1)
                    code = status.decode('ascii')
                    if code == '0':
                        # Only display text accepts replacement decoding.
                        # Requests, identities and machine facts remain strict.
                        value = raw.decode('utf-8', errors='replace' if name in
                                           ('output.log', 'submission.err') else 'strict')
                elif code == '0' and name == 'output.log':
                    continue  # Output has not been created yet.
                if code != '0':
                    raise subprocess.CalledProcessError(int(code), ['read', name], stderr=result.stderr)
                record[name] = value if name == 'output.log' else value.strip()
            except (ValueError, subprocess.SubprocessError) as error:
                errors[name] = error
        records.append((record, errors))
    return records


def requests(cluster, directories=None):
    """Read original requests at their execution owner for caller authorization.

    Omitted directories enumerate the configured operational root. Inventory
    failure is an error, never an empty successful listing. Each request remains
    independent; unreadable requests have no inferred workspace or native job.
    """
    if directories is None:
        # Follow the configured root at its owner, not links below it. Require
        # a directory so a broken link or ordinary file cannot look empty.
        root = cluster.work_root.rstrip('/') + '/'
        raw = cluster.run(['find', '-H', root, '-mindepth', '1', '-maxdepth', '1',
                           '-type', 'd', '-print0']).stdout
        if raw and not raw.endswith('\0'):
            raise ValueError('Incomplete PBS directory inventory.')
        directories = sorted(raw.split('\0')[:-1])
    directories, observations = list(directories), []
    for start in range(0, len(directories), 128):
        selected = directories[start:start+128]
        try:
            records = _record_files(cluster, selected, ('request.json',))
        except (OSError, subprocess.SubprocessError, ValueError) as error:
            observations.extend(_observation_error(directory, error) for directory in selected)
            continue
        for directory, (files, errors) in zip(selected, records):
            try:
                if errors:
                    raise next(iter(errors.values()))
                request = json.loads(files['request.json'])
                if not isinstance(request, dict):
                    raise ValueError('Invalid original PBS request.')
                _absolute(request.get('cwd'))
                observations.append(dict(directory=directory, request=request))
            except (ValueError, subprocess.SubprocessError) as error:
                observations.append(_observation_error(directory, error))
    return observations


def _retained(cluster, directories, *, include_output):
    names = ('request.json', 'job_id', 'exit.json', 'stop.json', 'execution.json',
             'submission.err') + (('output.log',) if include_output else ())
    records = []
    for directory, (record, errors) in zip(directories, _record_files(cluster, directories, names)):
        output_error = errors.pop('output.log', None)
        try:
            if errors:
                raise next(iter(errors.values()))
            row = _retained_observation(directory, record)
        except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError) as error:
            row = _observation_error(directory, error)
            # A readable original request still identifies its owner, even if
            # another record cannot be used. Never retain partially parsed
            # completion/identity evidence after a record failure.
            try:
                request = json.loads(record.get('request.json', ''))
            except ValueError:
                request = None
            if isinstance(request, dict) and isinstance(request.get('cwd'), str):
                row['request'] = {'cwd': request['cwd']}
        if 'output.log' in record:
            row['output_tail'] = record['output.log']
        if output_error is not None:
            row['output_error'] = control_error(output_error)
        records.append(row)
    return records


def _observation_error(directory, error):
    return dict(directory=directory, status='observation_unavailable', native_state=None,
                control_operation='read_records', control_error=control_error(error))


def _retained_observation(directory, files):
    raw_request = files['request.json']
    if not raw_request:
        raise FileNotFoundError('No PBS command request in this directory.')
    result = dict(directory=directory, request=json.loads(raw_request),
                  log=directory+'/output.log', status='unknown', native_state=None,
                  requested_host=None)
    if not isinstance(result['request'], dict):
        raise ValueError('Invalid original PBS request.')
    request = result['request']
    _absolute(request.get('cwd'))
    command = request.get('command')
    if (not isinstance(command, list) or not command or
            any(not isinstance(arg, str) or '\0' in arg for arg in command) or not command[0]):
        raise ValueError('Invalid original PBS command arguments.')
    for key in ('memory_bytes', 'threads', 'walltime_seconds'):
        _positive(request.get(key), key)
    if 'memory_reservation_bytes' in request:
        _positive(request['memory_reservation_bytes'], 'memory_reservation_bytes')
    _host(request.get('compute_host'))
    if 'compute_hosts' in request:
        if not isinstance(request['compute_hosts'], list) or not request['compute_hosts']:
            raise ValueError('Invalid original PBS authorized hosts.')
        for host in request['compute_hosts']:
            _host(host)
    identifier = files['job_id']
    receipt = files['exit.json']
    # A lost qsub response can leave the accepted command without job_id.
    # Its original completion receipt supplies the scheduler identity without
    # another submission, queue-name matching or a second host registry.
    if not identifier and receipt:
        identifier = json.loads(receipt)['job_id']
    if not identifier:
        result.update(status='submission_unknown', job_id=None,
                    message='Inspect the original directory and PBS queue; '
                            'an uncertain submission must not be submitted again.')
        diagnostic = files['submission.err']
        if diagnostic:
            result['submission_diagnostic'] = diagnostic[-4000:]
        return result
    _job_id(identifier)
    result['job_id'] = identifier
    # Retained execution facts remain useful if the scheduler query fails.
    # Check their identities before returning any partial observation.
    if receipt:
        completion = json.loads(receipt)
        if not isinstance(completion, dict) or type(completion.get('exit_code')) is not int:
            raise ValueError('Invalid PBS completion receipt.')
        if completion['job_id'] != identifier:
            raise ValueError('Completion receipt belongs to a different PBS job.')
        result['command_exit'] = completion
    stopped = files['stop.json']
    if stopped:
        if json.loads(stopped)['job_id'] != identifier:
            raise ValueError('Stop record belongs to a different PBS job.')
        result['stop_requested'] = True
    execution = files['execution.json']
    if execution:
        execution = json.loads(execution)
        if not isinstance(execution, dict):
            raise ValueError('Invalid PBS execution record.')
        _host(execution.get('hostname'))
        result['execution'] = execution
    return result


def _native_records(cluster, identifiers):
    records, errors = {}, {}
    pending = list(dict.fromkeys(identifiers))
    # Live first: some sites return empty -x output even for a live job when
    # history is disabled. Only missing identities need a history query.
    for history in ([], ['-x']):
        if not pending:
            break
        native = None
        try:
            native = cluster.run([cluster.pbs_command('qstat'), *history,
                                  '-f', '-F', 'json', *pending], check=False)
            document = json.loads(native.stdout) if native.stdout.strip() else {}
            if not isinstance(document, dict) or not isinstance(document.get('Jobs', {}), dict):
                raise ValueError('Invalid native PBS job document.')
            found = document.get('Jobs', {})
            for key in pending:
                if key not in found:
                    continue
                row = found[key]
                # Validate consumed fields before changing retained facts.
                # One bad native row cannot erase other IDs or a valid receipt.
                if (not isinstance(row, dict) or not isinstance(row.get('job_state'), str) or
                        not isinstance(row.get('Resource_List', {}), dict) or
                        not isinstance(row.get('resources_used', {}), dict) or
                        not isinstance(row.get('Resource_List', {}).get('select', ''), str) or
                        row.get('Exit_status') is not None and type(row['Exit_status']) is not int):
                    errors[key] = dict(control_error(ValueError('Invalid native PBS job record.')),
                                       exit_code=native.returncode)
                    if native.stderr:
                        errors[key]['message'] = native.stderr[-4000:]
                else:
                    records[key] = row
            pending = [key for key in pending if key not in records and key not in errors]
            # qstat can return valid rows and a nonzero exit for other operands.
            # Keep those rows; never let one recognized absence mask a different
            # access/server error for the still-unobserved jobs.
            lines = [line for line in native.stderr.lower().splitlines() if line.strip()]
            absence = lines and all(any(message in line for message in
                ('unknown job', 'job has finished', 'not configured to maintain job history')) for line in lines)
            if native.returncode and not absence:
                native.check_returncode()
        except (OSError, subprocess.SubprocessError, ValueError) as error:
            diagnostic = control_error(error)
            if native is not None and isinstance(error, ValueError):
                # Parsing failure does not erase the native reply that explains
                # why the query failed. Keep bounded stderr, never command argv.
                diagnostic['exit_code'] = native.returncode
                if native.stderr:
                    diagnostic['message'] = native.stderr[-4000:]
            errors.update((key, diagnostic) for key in pending)
            break
    return records, errors


def _native_observation(result, record):
    if record is not None:
        state = record['job_state']
        result.update(native_state=state, status={
            'Q': 'waiting', 'H': 'held', 'W': 'waiting', 'T': 'transit',
            'R': 'running', 'S': 'suspended', 'U': 'suspended', 'E': 'exiting',
            'F': 'finished', 'X': 'finished',
        }.get(state, 'unknown'), resources=record.get('Resource_List', {}),
                      usage=record.get('resources_used', {}), comment=record.get('comment'),
                      queued_at=record.get('qtime'), hold_types=record.get('Hold_Types'),
                      exit_code=record.get('Exit_status'), queue=record.get('queue'),
                      execution_host=record.get('exec_host'),
                      execution_vnode=record.get('exec_vnode'), started_at=record.get('stime'))
        if result['status'] == 'finished' and result['exit_code'] is not None:
            result['status'] = 'completed' if result['exit_code'] == 0 else 'failed'
    if record is None:
        if completion := result.get('command_exit'):
            result.update(status='completed' if completion['exit_code'] == 0 else 'failed',
                          exit_code=completion['exit_code'])
        elif result.get('stop_requested'):
            result['status'] = 'stopped'
    selection = result.get('resources', {}).get('select', '')
    match = re.search(r'(?:^|:)host=([^:+]+)(?=:|$)', selection)
    result['requested_host'] = match.group(1) if match else None
    return result


def inspect_many(cluster, directories, *, include_output=True):
    """Observe every supplied original job with batched records and native IDs.

    Each group of at most 128 jobs needs one retained-record read, one live
    query and, only for absent IDs, one history query. This is a transport batch
    size, not a job limit. No observation cache, scheduler or resubmission is
    introduced. Cost/status callers can omit output reads. Native diagnostics
    and paths remain private runtime facts.
    """
    directories = list(directories)
    observations = []
    for start in range(0, len(directories), 128):
        selected = directories[start:start+128]
        try:
            group = _retained(cluster, selected, include_output=include_output)
        except (OSError, subprocess.SubprocessError, ValueError) as error:
            # A failed transfer invalidates this group, not earlier or later
            # batches. Preserve the supplied denominator without another read.
            group = [_observation_error(directory, error) for directory in selected]
        records, errors = _native_records(cluster, [row['job_id'] for row in group if row.get('job_id')])
        for row in group:
            identifier = row.get('job_id')
            if identifier in errors:
                row.update(status='observation_unavailable', control_operation='inspect',
                           control_error=errors[identifier])
            elif identifier:
                try:
                    _native_observation(row, records.get(identifier))
                except (ValueError, KeyError, TypeError) as error:
                    row.update(status='observation_unavailable', control_operation='inspect',
                               control_error=control_error(error))
            try:
                row['cost'] = command_cost(row, backend='pbs')
            except (ValueError, KeyError, TypeError, OverflowError) as error:
                row.update(status='observation_unavailable', control_operation='cost',
                           control_error=control_error(error))
                row['cost'] = command_cost(_observation_error(row['directory'], error), backend='pbs')
        observations.extend(group)
    return observations


def inspect(cluster, directory, *, include_output=True):
    """Read original job, native status and cost; command exit is not PBS release."""
    return inspect_many(cluster, [directory], include_output=include_output)[0]


def retarget(cluster, directory):
    """Change one unstarted job's host through qalter, retaining its PBS ID.

    The original request and launch authorization stay intact. Native select
    retains its other resources, including site-added constraints. PBS rejects
    a placement edit if the job starts between this observation and qalter.
    A lost reply requires inspecting this same job, never another submission.
    """
    facts = inspect(cluster, directory)
    if facts['status'] == 'observation_unavailable':
        return facts  # No placement mutation without a complete original observation.
    request = facts['request']
    authorized = request.get('compute_hosts', [request['compute_host']])
    if _host(cluster.compute_host) not in {_host(host) for host in authorized}:
        raise ValueError('This job did not authorize that compute host at submission.')
    if facts.get('requested_host') and _host(facts['requested_host']) == _host(cluster.compute_host):
        return facts  # An already-applied adjustment is an observation, even after start.
    used = facts.get('usage', {})
    if (facts.get('native_state') not in ('Q', 'H', 'W') or facts.get('stop_requested')
            or any(facts.get(key) for key in (
                'execution', 'command_exit', 'execution_host', 'execution_vnode', 'started_at'))
            or any(str(used.get(key, '0')).strip('0:.') for key in ('cput', 'walltime'))):
        raise ValueError('Only a confirmed unstarted queued job can change placement; '
                         'inspect original execution evidence before deciding further work.')
    selection = facts.get('resources', {}).get('select', '')
    parts = selection.split(':')
    if (parts[0] != '1' or '+' in selection
            or sum(part.startswith('host=') for part in parts) != 1):
        raise ValueError('Expected the original single-host PBS selection; inspect native resources.')
    updated = ':'.join('host='+cluster.compute_host if part.startswith('host=') else part
                       for part in parts)
    response = cluster.run([cluster.pbs_command('qalter'), '-l', 'select='+updated,
                            facts['job_id']], check=False)
    observed = inspect(cluster, directory)
    if response.returncode:
        observed['adjustment_error'] = {'exit_code': response.returncode,
                                        'message': response.stderr[-4000:]}
    return observed


def tail(cluster, directory, *, lines=80):
    """Read the compute-side command log while running or after completion."""
    _positive(lines, 'lines')
    return cluster.run(['tail', '-n', str(lines), _absolute(directory)+'/output.log']).stdout


def stop(cluster, directory):
    """Request native deletion; inspect again to check scheduler release."""
    identifier = _job_id(_read(cluster, directory, 'job_id'))
    script = (shlex.join([cluster.pbs_command('qdel'), identifier])+' && printf %s '+
              shlex.quote(json.dumps({'job_id': identifier}))+' > '+
              shlex.quote(_absolute(directory)+'/stop.json'))
    cluster.run(['sh', '-c', script])


def set_walltime(cluster, directory, seconds):
    """Explicit native qalter, subject to site permission; no automatic extension."""
    identifier = _job_id(_read(cluster, directory, 'job_id'))
    cluster.run([cluster.pbs_command('qalter'), '-l', 'walltime='+_duration(seconds), identifier])
    return inspect(cluster, directory)
