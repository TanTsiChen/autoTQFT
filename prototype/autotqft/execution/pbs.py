"""Ordinary single-node commands through OpenPBS/PBS Professional.

PBS owns scheduling and resource release. This adapter has no scientific input,
method selection, data copying, dependency graph or automatic resubmission.
Profiles and the small operational directories are private runtime information.
"""

import base64
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path, PurePosixPath
import re
import secrets
import shlex
import subprocess
import time

from . import command_cost, placement, process_usage


THREAD_ENV = ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
              'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS',
              'NUMBA_NUM_THREADS')

# Startup-only filesystem grace, never a scientific-command retry or deadline.
_DIRECTORY_WAIT_SECONDS = 30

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


def _memory_kib(memory_bytes):
    return (memory_bytes+1023)//1024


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

    def __init__(self, *, work_root, compute_host=None, login_hosts, ssh_hops=(), pbs_bin='', queue=None,
                 account=None, project=None, walltime_seconds=None, launcher_python='python3',
                 memory_reservation_bytes=None, destinations=None, observation=None,
                 sharing_modes=('shared',)):
        self.work_root = _absolute(work_root)
        if not isinstance(login_hosts, (list, tuple)) or not login_hosts:
            raise ValueError('Declare the login hosts separately from the compute host.')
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
        self.observation = placement.policy(observation)
        if (not isinstance(sharing_modes, (list, tuple)) or not sharing_modes
                or set(sharing_modes) - {'exclusive', 'shared'}):
            raise ValueError('Declare the permitted ordinary execution sharing modes.')
        self.sharing_modes = tuple(sharing_modes)
        nodes = {**({'default': dict(compute_host=compute_host)} if compute_host is not None else {}),
                 **(destinations or {})}
        if not nodes:
            raise ValueError('Declare at least one authorized compute destination.')
        if compute_host is not None and _host(nodes['default'].get('compute_host')) != _host(compute_host):
            raise ValueError('The legacy compute_host and explicit default destination must agree.')
        self.destinations = {}
        for name, node in nodes.items():
            if (not isinstance(name, str) or not re.fullmatch(r'[A-Za-z][A-Za-z0-9_-]*', name)
                    or not isinstance(node, dict) or set(node) - {
                        'compute_host', 'ssh_hops', 'observer', 'memory_reservation_bytes',
                        'whole_host_memory_bytes', 'allow_login_compute'}):
                raise ValueError('Use named operator-owned compute destinations.')
            # Keep the configured native selector and default transport intact.
            # Only physical identity comparisons use the short hostname.
            route = node.get('ssh_hops', [node.get('compute_host')])
            node = dict(node)
            if type(node.get('allow_login_compute', False)) is not bool:
                raise ValueError('allow_login_compute must be an explicit Boolean authorization.')
            if _host(node.get('compute_host')) in {_host(value) for value in login_hosts}:
                if not node.get('allow_login_compute', False):
                    raise ValueError('A login host needs explicit allow_login_compute authorization.')
                if (set(self.sharing_modes) != {'shared'} or self.observation is None
                        or self.observation['cpu_headroom_cores'] <= 0
                        or self.observation['memory_headroom_bytes'] <= 0):
                    raise ValueError('A dual-role login host requires shared-only execution and '
                                     'positive observed CPU and memory headroom.')
            if (not isinstance(route, (list, tuple)) or any(
                    not isinstance(h, str) or not h or h.startswith('-') or '\0' in h
                    or any(c.isspace() for c in h) for h in route)):
                raise ValueError('Compute observation routes must contain SSH destinations or aliases.')
            node['ssh_hops'] = list(route)
            for key in ('memory_reservation_bytes', 'whole_host_memory_bytes'):
                if key in node:
                    _positive(node[key], key)
            placement.collector_command(node, self.observation, launcher_python)
            self.destinations[name] = node
        if len({_host(node['compute_host']) for node in self.destinations.values()}) != len(self.destinations):
            raise ValueError('Give each physical compute host one destination name.')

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


def _native_site(cluster, constraints=None, *, queue=None):
    """Read native queue and all vnodes for the selected physical host.

    These are observations, not an admission decision or proof of physical
    idleness. In particular, queue default chunks and indirect vnode resources
    must remain visible; an aggregate host's free state is insufficient.
    """
    queue, _, server = ((cluster.queue if queue is None else queue) or '').partition('@')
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
    snapshot = {'queue': destination, 'queue_attributes': queues[queue],
                'server': server_name, 'server_attributes': attributes}
    extra = placement.chunk_constraints(snapshot, constraints)
    if extra:
        if any(not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*', key) for key in extra):
            raise ValueError('Unsupported native resource name.')
        # Read existing type definitions; this is an ordinary status request,
        # not a site configuration change. Do not infer types from string values.
        response = cluster.run([cluster.pbs_command('qmgr'), '-c',
                                'list resource '+','.join(sorted(extra)), server_name])
        definitions, current = {}, None
        for line in response.stdout.splitlines():
            if not line.strip():
                continue
            match = re.fullmatch(r'Resource ([A-Za-z][A-Za-z0-9_]*)', line.strip())
            if match:
                current = match[1]
            else:
                field = re.fullmatch(r'\s+(type|flag)\s*=\s*(\S+)\s*', line)
                if current is None or field is None:
                    raise ValueError('Incomplete native resource definitions.')
                if field[1] == 'type':
                    definitions[current] = field[2]
        if not extra.keys() <= definitions.keys():
            raise ValueError('Missing native resource definitions.')
        snapshot['resource_types'] = definitions
    snapshot['vnodes'] = json.loads(cluster.run([
        cluster.pbs_command('pbsnodes'), *(['-s', server] if server else []),
        '-av', '-F', 'json']).stdout)['nodes']
    snapshot['observed_at'] = time.time()
    return snapshot


def _probe(cluster, node):
    command = placement.collector_command(node, cluster.observation, cluster.launcher_python)
    for hop in reversed(node['ssh_hops']):
        command = ['ssh', '-T', '-o', 'BatchMode=yes', '-o', 'StrictHostKeyChecking=yes',
                   '-o', 'LogLevel=ERROR', '-o', 'ConnectTimeout=10', hop, shlex.join(command)]
    try:
        began = time.time()
        observed = json.loads(cluster.run(command,
            input=None if node.get('observer') else Path(placement.__file__).read_text()).stdout)
        # Validate at receipt, before another peer can age this response. Only
        # independently valid responders qualify for the one bounded refresh.
        placement.validate_observation(observed, node['compute_host'], cluster.observation,
                                       acquired_after=began)
        return {'observation': observed}
    except (OSError, subprocess.SubprocessError, KeyError, TypeError, ValueError, AttributeError) as error:
        return {'status': 'unavailable', 'control_error': control_error(error)}


def observe(cluster, *, destinations=None, native_constraints=None, queue=None):
    """Parallel compute-origin observations followed by fresh native capacity.

    Site diagnostics and new submissions use this same owner. No observations
    are cached across commands, and a failed node does not hide healthy peers.
    """
    selected = cluster.destinations if destinations is None else {
        key: cluster.destinations[key] for key in destinations}
    result = {'started_at': time.time(), 'destinations': {}}
    if cluster.observation is None:
        result['destinations'] = {key: dict(status='unavailable',
            reason='Configure a qualified compute-origin observation route and policy.') for key in selected}
    elif selected:
        with ThreadPoolExecutor(max_workers=min(len(selected), cluster.observation['parallel_probes'])) as pool:
            rows = pool.map(lambda node: _probe(cluster, node), selected.values())
            result['destinations'] = dict(zip(selected, rows))
    # A successful slow collector must not age the common capacity snapshot
    # before it can be used. Physical freshness is checked independently below.
    try:
        result['native'] = _native_site(cluster, native_constraints, queue=queue)
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError, AttributeError) as error:
        result['native_error'] = control_error(error)
    result['observed_at'] = time.time()
    return result


class PlacementUnavailable(RuntimeError):
    """No new job was submitted; the next explicit attempt must observe again."""

    def __init__(self, facts):
        super().__init__('No destination qualifies for this new command.')
        self.facts = facts


def _reservation(cluster, node, memory_bytes, sharing):
    return max(memory_bytes, cluster.memory_reservation_bytes or 0,
               node.get('memory_reservation_bytes', 0),
               node.get('whole_host_memory_bytes', 0) if sharing == 'exclusive' else 0)


def _new_allocation(intent, host):
    """Check the allocation of one candidate, not every authorized host.

    Retained requests are matched before this check: their original allocation
    is still authoritative for inspection, reconnection and host-only recovery.
    """
    if (intent['sharing'] == 'shared' and
            _memory_kib(intent['reservations'][host]) > _memory_kib(intent['memory_bytes'])):
        raise ValueError('Shared commands reserve their declared memory demand, rounded to KiB. '
                         'Remove the larger memory_reservation_bytes from the operator profile '
                         'or destination before new submission; keep the scientific estimate '
                         'and accepted original jobs unchanged.')


def _select(cluster, intent, *, native_constraints=None, queue=None):
    names = [key for key, node in cluster.destinations.items()
             if _host(node['compute_host']) in intent['compute_hosts']
             and (intent['destination'] is None or key == intent['destination'])]
    rows, qualified = {}, []
    for key in names:
        try:
            if native_constraints is None:  # Accepted originals keep their native allocation.
                _new_allocation(intent, _host(cluster.destinations[key]['compute_host']))
        except ValueError as error:
            rows[key] = {'configuration': {'status': 'unavailable', 'reason': str(error)}}
        else:
            qualified.append(key)
    if not qualified:
        now = time.time()
        raise PlacementUnavailable(dict(started_at=now, observed_at=now, destinations=rows))
    names = qualified
    observed = observe(cluster, destinations=names, native_constraints=native_constraints, queue=queue)
    if cluster.observation is not None:
        now, lifetime = time.time(), cluster.observation['max_age_seconds']
        expired = [key for key, row in observed['destinations'].items()
                   if 'observation' in row and now-row['observation']['observed_at'] > lifetime]
        if expired or ('native' in observed and now-observed['native']['observed_at'] > lifetime):
            # Refresh only expired, previously valid physical observations,
            # then native capacity, once. A slow valid peer is already fresh;
            # repeating it would age the fast peers again. An empty selection
            # refreshes native capacity alone. Never retry malformed/failed peers.
            renewed = observe(cluster, destinations=expired, native_constraints=native_constraints, queue=queue)
            observed = {**renewed, 'started_at': observed['started_at'],
                        'destinations': {**observed['destinations'], **renewed['destinations']}}
        if ('native' in observed and
                time.time()-observed['native']['observed_at'] > cluster.observation['max_age_seconds']):
            observed.pop('native')
            observed['native_error'] = {'message': 'Native capacity observation expired during node collection.'}
    candidates = []
    for key in names:
        node, row = cluster.destinations[key], observed['destinations'][key]
        reserved_memory = intent['reservations'][_host(node['compute_host'])]
        # New submissions use KiB-rounded allocations. A host-only qalter
        # keeps the existing native allocation, including its original units.
        native_memory = (reserved_memory if native_constraints is not None else
                         1024*_memory_kib(reserved_memory))
        physical = (placement.physical(row['observation'], node['compute_host'], cluster.observation,
                    memory_bytes=intent['memory_bytes'], threads=intent['threads'],
                    sharing=intent['sharing'], acquired_after=observed['started_at'])
                    if 'observation' in row else row)
        native = (placement.native(observed['native'], node['compute_host'],
                    memory_bytes=native_memory, threads=intent['threads'],
                    sharing=intent['sharing'], constraints=native_constraints) if 'native' in observed else
                  dict(status='unavailable', control_error=observed['native_error']))
        rows[key] = {'physical': physical, 'native': native}
        if physical['status'] == native['status'] == 'available':
            candidates.append(key)
    facts = dict(started_at=observed['started_at'], observed_at=observed['observed_at'], destinations=rows)
    if not candidates:
        raise PlacementUnavailable(facts)
    # Equal eligible destinations do not inherit a sticky profile/default node.
    # PBS still owns concurrent reservations; this is not a capacity lease.
    selected = secrets.choice(candidates)
    return cluster.destinations[selected], dict(facts, selected=selected)


def _script(directory, command, cwd, env, compute_hosts, launcher_python='python3', startup=None):
    q = shlex.quote
    # Keep the existing literal exec in the child, with the same environment,
    # signals and process group. A parent in the original namespace observes
    # the confined descendants; the scientific process receives no new grants.
    observed_exec = Path(process_usage.__file__).read_text()+'''\nimport signal, sys
if sys.platform == 'linux':
    pid = os.fork()
    if pid:
        for signum in (signal.SIGHUP, signal.SIGINT, signal.SIGTERM):
            signal.signal(signum, lambda *_: None)
        with ObserveProcess(pid, sys.argv[4], job_id=os.environ.get('PBS_JOBID')):
            _, status = os.waitpid(pid, 0)
        if os.WIFSIGNALED(status):
            signum = os.WTERMSIG(status)
            if signum not in (signal.SIGKILL, signal.SIGSTOP):
                signal.signal(signum, signal.SIG_DFL)
            os.kill(os.getpid(), signum)
        os._exit(os.waitstatus_to_exitcode(status))
'''+_EXEC_COMMAND
    launch = shlex.join([launcher_python, '-I', '-S', '-c', observed_exec,
                         json.dumps([list(command), env])])
    # A completion receipt is needed on sites without PBS job history. It says
    # only that the foreground command exited, never that the science converged.
    # SIGKILL/node loss can leave no receipt; absence never means success.
    return '\n'.join([
        '#!/bin/sh', 'umask 077', 'command_started_at=', 'exec 3>&2',
        'finish() {', '  code=$?', '  trap - 0',
        '  receipt=$(printf \'{"job_id":"%s","exit_code":%d,"started_at":%s,"finished_at":%s}\\n\' '
        '"${PBS_JOBID:-}" "$code" "${command_started_at:-null}" "$(date +%s)")',
        '  if ! { printf \'%s\\n\' "$receipt" > '+q(directory+'/exit.json.tmp')+
        ' && mv -- '+q(directory+'/exit.json.tmp')+' '+q(directory+'/exit.json')+'; }; then',
        '    printf \'autoTQFT PBS receipt unavailable: %s\\n\' "$receipt" >&3',
        '  fi',
        '  exit "$code"', '}', 'trap finish 0',
        "trap 'exit 129' HUP", "trap 'exit 130' INT", "trap 'exit 143' TERM",
        # The submission owner has published the request before qsub, but a
        # compute-side shared mount can still cache its absence. Wait only for
        # that original; never create a shadow directory or start the payload
        # without its control records. PBS retains diagnostics if it stays absent.
        f'directory_wait={_DIRECTORY_WAIT_SECONDS}',
        'until test -s '+q(directory+'/request.json')+' && test -r '+q(directory+'/request.json')+'; do',
        '  if test "$directory_wait" -le 0; then',
        '    echo "PBS operational directory unavailable; command not started" >&3',
        '    exit 125',
        '  fi',
        '  sleep 1 || exit 125',
        '  directory_wait=$((directory_wait-1))',
        'done',
        'exec > '+q(directory+'/output.log')+' 2>&1',
        'test -n "${PBS_JOBID:-}" || { echo "PBS allocation required" >&2; exit 125; }',
        'actual_host=$(hostname -s) || exit',
        'case "$(printf %s "$actual_host" | tr \'[:upper:]\' \'[:lower:]\')" in',
        '  '+'|'.join(q(_host(host)) for host in compute_hosts)+') ;;',
        '  *) echo "Unexpected execution host; command not started" >&2; exit 125 ;;',
        'esac',
        'printf \'{"hostname":"%s"}\\n\' "$actual_host" > '+q(directory+'/execution.json'),
        *([shlex.join([launcher_python, '-I', '-S', '-c', Path(placement.__file__).read_text(),
                       'startup', directory, json.dumps(startup)])+' "$0" || exit $?'] if startup is not None else []),
        'cd -- '+q(cwd)+' || exit',
        # Dated foreground-command timing survives sites without job history.
        # This is second-resolution elapsed time, not CPU use or a deadline.
        'command_started_at=$(date +%s) || exit',
        # Observe one foreground command; no queue or retry is introduced.
        # The shell retains receipt writing in its original control environment.
        '(exec 3>&-; exec '+launch+' "${LC_CTYPE+x}" "${LC_CTYPE-}" '+q(directory+'/process-usage.json')+')', '',
    ])


def _command_request(cluster, command, *, cwd, memory_bytes, threads, env=None,
                    walltime_seconds=None, compute_hosts=None, destination=None, sharing=None):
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
    authorized = {_host(node['compute_host']) for node in cluster.destinations.values()}
    hosts = sorted(authorized)
    if compute_hosts is not None:
        if not isinstance(compute_hosts, (list, tuple)) or not compute_hosts:
            raise ValueError('Declare a nonempty list of authorized compute hosts.')
        hosts = sorted({_host(host) for host in compute_hosts})
        # Cluster validates each destination's dual-role grant and policy.
        # Explicit callers (including Files.run and original re-entry) use
        # that same authorization as implicit callers.
        if not set(hosts) <= authorized:
            raise ValueError('Command destinations must be among the authorized compute hosts.')
    if destination is not None and (not isinstance(destination, str) or destination not in cluster.destinations
            or _host(cluster.destinations[destination]['compute_host']) not in hosts):
        raise ValueError('The selected destination must be among this command\'s authorized compute hosts.')
    sharing = cluster.sharing_modes[0] if sharing is None else sharing
    if sharing not in cluster.sharing_modes:
        raise ValueError('This sharing mode is not permitted by the execution policy.')
    return dict(command=list(command), cwd=cwd, memory_bytes=memory_bytes,
                threads=threads, env=overrides, walltime_seconds=seconds,
                compute_hosts=hosts, destination=destination, sharing=sharing,
                reservations={_host(node['compute_host']): _reservation(cluster, node, memory_bytes, sharing)
                              for node in cluster.destinations.values() if _host(node['compute_host']) in hosts})


def _matches(cluster, retained, intent, *, legacy_sharing=None):
    if 'placement_intent' in retained:
        chosen = _host(retained['compute_host'])
        if retained['placement_intent'] != intent or chosen not in intent['reservations']:
            return False
        expected = {key: value for key, value in intent.items()
                    if key not in ('destination', 'sharing', 'reservations')}
        expected.update(compute_host=chosen, memory_reservation_bytes=intent['reservations'][chosen],
                        placement_intent=intent)
        return _effective_request(retained) == _effective_request(expected)
    # Legacy originals can be read/reused without acquiring new observations.
    # Their records cannot establish a newly explicit sharing policy.
    if legacy_sharing is not None:
        return False
    expected = {key: value for key, value in intent.items()
                if key not in ('destination', 'sharing', 'reservations')}
    chosen = _host(retained['compute_host'])
    if (intent['destination'] is not None and
            _host(cluster.destinations[intent['destination']]['compute_host']) != chosen):
        return False
    if chosen not in intent['reservations']:
        return False
    expected.update(compute_host=chosen, memory_reservation_bytes=intent['reservations'][chosen])
    return _effective_request(retained) == _effective_request(expected)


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
           walltime_seconds=None, compute_hosts=None, destination=None, sharing=None,
           submit_before=None):
    """Submit a named foreground command or return its unchanged original.

    Inputs/runtime must already be available on eligible compute nodes. Reuse a
    job directory through inspect(). Repeating the same named request returns
    that directory without submitting again. A different request needs a new
    name; an incomplete submission is never overwritten or resubmitted.
    Scientific outputs belong outside this small operational directory.
    memory_bytes is the caller's complete requirement/allowance. The selected
    profile may reserve more memory for explicitly selected admission isolation;
    a new shared command refuses an inflating profile minimum. The retained request
    keeps those amounts separate. This is a native PBS reservation, not an
    estimate of consumption or proof of OS enforcement. No role is inferred.
    compute_hosts narrows the profile's authorized destinations to those with
    these exact inputs/runtime, including later queued placement changes.
    Every genuinely new command observes and chooses within that set. An
    explicit destination narrows selection but never bypasses observation.
    threads requests ncpus/ompthreads and sets supported library thread variables,
    including MKL_NUM_THREADS, VECLIB_MAXIMUM_THREADS and NUMBA_NUM_THREADS. Aggregate CPU
    enforcement is site-dependent;
    library settings alone do not enforce a process-wide quota.
    Optional submit_before is checked at new-command admission, including at
    the actual control endpoint. It is separate from accepted-job walltime.
    """
    from autotqft.execution.grants import AdmissionExpired, require_submission_time, submission_deadline
    submit_before = submission_deadline(submit_before)
    if not re.fullmatch(r'[A-Za-z][A-Za-z0-9_-]{0,63}', name):
        raise ValueError('Use an ordinary PBS name of at most 64 characters.')
    intent = _command_request(cluster, command, cwd=cwd, memory_bytes=memory_bytes,
                              threads=threads, env=env, walltime_seconds=walltime_seconds,
                              compute_hosts=compute_hosts, destination=destination, sharing=sharing)
    directory = str(PurePosixPath(cluster.work_root)/name)
    retained = _read(cluster, directory, 'request.json')
    if retained:
        if not _matches(cluster, json.loads(retained), intent, legacy_sharing=sharing):
            raise ValueError('Use a new name for a changed PBS command or requirement.')
        return directory
    try:
        require_submission_time(submit_before)
        node, observation = _select(cluster, intent)
    except (PlacementUnavailable, ValueError):
        # A concurrent same-name caller may have claimed the original while
        # we observed capacity. Absence must be re-established before refusal;
        # an unreadable/incomplete original remains a control uncertainty.
        retained = _read(cluster, directory, 'request.json')
        if retained:
            if not _matches(cluster, json.loads(retained), intent, legacy_sharing=sharing):
                raise ValueError('Use a new name for a changed PBS command or requirement.')
            return directory
        raise
    selected_host = _host(node['compute_host'])
    reserved_memory = intent['reservations'][selected_host]
    request = {key: value for key, value in intent.items()
               if key not in ('destination', 'sharing', 'reservations')}
    request.update(compute_host=selected_host, memory_reservation_bytes=reserved_memory,
                   placement_intent=intent)
    cwd, overrides = request['cwd'], request['env']
    duration = _duration(request['walltime_seconds'])
    startup = dict(nodes={_host(item['compute_host']): {'observer': item.get('observer')}
                          for item in cluster.destinations.values()
                          if _host(item['compute_host']) in intent['compute_hosts']},
                   observation=cluster.observation,
                   requirements={key: intent[key] for key in ('memory_bytes', 'threads', 'sharing')})
    args = [cluster.pbs_command('qsub'), '-f', '-N', name, '-S', '/bin/sh',
            '-C', '', '-m', 'n', '-r', 'n', '-j', 'oe', '-k', 'oe',
            '-l', f'select=1:ncpus={threads}:mpiprocs=1:ompthreads={threads}:'
                  f'mem={_memory_kib(reserved_memory)}kb:host={node["compute_host"]}',
            '-l', 'walltime='+duration]
    for flag, value in (('-q', cluster.queue), ('-A', cluster.account),
                        ('-P', cluster.project)):
        if value is not None:
            args.extend([flag, value])
    args.append(directory+'/run.sh')
    q = shlex.quote
    expired_message = 'Time allocation expired before command admission.'
    # launcher_python belongs to compute startup and need not exist on the
    # control host. Use its ordinary shell tools, conservatively to seconds.
    admission = [] if submit_before is None else [
        'admission_now=$(date +%s)',
        'awk -v observed="$admission_now" -v deadline='+q(str(int(submit_before)))+
        " 'BEGIN { exit (observed < deadline ? 0 : 74) }' || { code=$?; "
        '[ "$code" -ne 74 ] || printf "%s\\n" '+q(expired_message)+' >&2; exit "$code"; }']
    prepare = '\n'.join([
        'set -eu', 'umask 077', 'mkdir -p -- '+q(cluster.work_root),
        *admission,
        'mkdir -- '+q(directory)+' || exit 73',
        'printf %s '+q(json.dumps(request, sort_keys=True))+' > '+q(directory+'/request.json.tmp'),
        'mv -- '+q(directory+'/request.json.tmp')+' '+q(directory+'/request.json'),
        'printf %s '+q(json.dumps(observation, sort_keys=True))+' > '+q(directory+'/placement.json'),
        'printf %s '+q(_script(directory, command, cwd, overrides,
                              request['compute_hosts'], cluster.launcher_python, startup))+' > '+q(directory+'/run.sh'),
        shlex.join(args)+' > '+q(directory+'/job_id.tmp')+' 2> '+q(directory+'/submission.err')+
        ' || { code=$?; cat -- '+q(directory+'/submission.err')+' >&2; exit "$code"; }',
        'mv -- '+q(directory+'/job_id.tmp')+' '+q(directory+'/job_id'),
        'cat -- '+q(directory+'/job_id'),
    ])
    try:
        result = cluster.run(['sh', '-c', 'exec sh'], input=prepare)
    except subprocess.CalledProcessError as error:
        # Atomic mkdir owns same-name concurrency. If the winner has published
        # an identical original, return it even when our selection differed.
        # Otherwise preserve the original control failure and never retry qsub.
        expired = (submit_before is not None and error.returncode == 74
                   and (error.stderr or '').strip() == expired_message)
        if error.returncode != 73 and not expired:
            raise
        try:
            retained = _read(cluster, directory, 'request.json')
        except (OSError, subprocess.SubprocessError):
            raise
        if retained and _matches(cluster, json.loads(retained), intent, legacy_sharing=sharing):
            return directory
        if expired:
            if retained:
                raise ValueError('Use a new name for a changed PBS command or requirement.') from error
            raise AdmissionExpired(submit_before) from error
        raise
    _job_id(result.stdout.strip())
    return directory


def _read(cluster, directory, name):
    path = _absolute(directory)+'/'+name
    # An absent receipt is normal while pending/running or after an interruption.
    script = 'if test -f '+shlex.quote(path)+'; then cat -- '+shlex.quote(path)+'; fi'
    if name == 'request.json':
        # An existing but incomplete original is not permission to start again.
        script = ('if test -e '+shlex.quote(directory)+' || test -L '+shlex.quote(directory)+
                  '; then test -s '+shlex.quote(path)+' && cat -- '+shlex.quote(path)+'; fi')
    contents = cluster.run(['sh', '-c', script]).stdout
    # Nonempty malformed requests, including whitespace-only files, must reach
    # JSON validation rather than becoming indistinguishable from absence.
    return contents if name == 'request.json' else contents.strip()


def _record_files(cluster, directories, names, *, allow_missing=False):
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
            if name == 'request.json' and allow_missing:
                # Match submission's original-directory check at the execution
                # owner. An existing incomplete directory is never absence.
                original = shlex.quote(_absolute(directory))
                command = (f'if test -e {original} || test -L {original}; then {command}; '
                           'else printf "\\000absent\\000"; fi')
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
                if code == 'absent' and allow_missing and name == 'request.json' and not value:
                    record[name] = None
                    continue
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


def requests(cluster, directories=None, *, allow_missing=False):
    """Read original requests at their execution owner for caller authorization.

    Omitted directories enumerate the configured operational root. Inventory
    failure is an error, never an empty successful listing. Each request remains
    independent; unreadable requests have no inferred workspace or native job.
    With explicit directories, allow_missing reports an absent directory for
    name resolution. Incomplete originals and control failures remain errors.
    """
    if allow_missing and directories is None:
        raise ValueError('Absence checks require explicit original directories.')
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
            records = _record_files(cluster, selected, ('request.json',), allow_missing=allow_missing)
        except (OSError, subprocess.SubprocessError, ValueError) as error:
            observations.extend(_observation_error(directory, error) for directory in selected)
            continue
        for directory, (files, errors) in zip(selected, records):
            try:
                if errors:
                    raise next(iter(errors.values()))
                if files['request.json'] is None:
                    observations.append(dict(directory=directory, status='absent'))
                    continue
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
             'startup.json', 'process-usage.json',
             'submission.err') + (('output.log',) if include_output else ())
    records = []
    for directory, (record, errors) in zip(directories, _record_files(cluster, directories, names)):
        output_error = errors.pop('output.log', None)
        usage_error = errors.pop('process-usage.json', None)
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
        try:
            if usage_error:
                raise usage_error
            if record.get('process-usage.json'):
                row['process_usage'] = process_usage.decode(
                    record['process-usage.json'], job_id=row.get('job_id'))
        except (OSError, ValueError, RecursionError, subprocess.SubprocessError) as error:
            row['process_usage_error'] = control_error(error)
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
    if files.get('startup.json'):
        startup = json.loads(files['startup.json'])
        if (not isinstance(startup, dict) or startup.get('job_id') != identifier
                or startup.get('status') not in ('available', 'busy', 'unavailable')):
            raise ValueError('Invalid actual-node startup observation for this original job.')
        result['startup'] = startup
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
                      exit_code=record.get('Exit_status'), queue=record.get('queue'), server=record.get('server'),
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


def retarget(cluster, directory, *, destination=None):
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
    if destination is not None and (not isinstance(destination, str) or destination not in cluster.destinations):
        raise ValueError('Select one authorized destination for queued adjustment.')
    selector = cluster.compute_host if destination is None else cluster.destinations[destination]['compute_host']
    if selector is None:
        raise ValueError('Select one authorized destination for queued adjustment.')
    target = _host(selector)
    key = next((key for key, node in cluster.destinations.items() if _host(node['compute_host']) == target), None)
    authorized = request.get('compute_hosts', [request['compute_host']])
    if key is None or target not in {_host(host) for host in authorized}:
        raise ValueError('This job did not authorize that compute host at submission.')
    selector = cluster.destinations[key]['compute_host']
    if facts.get('requested_host') == selector:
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
    operands = dict(part.split('=', 1) for part in parts[1:])
    if (placement.cpus(operands['ncpus']) < request['threads']
            or placement.memory(operands['mem']) < request['memory_bytes']):
        raise ValueError('Native resources no longer cover the original command requirements.')
    retained = request.get('placement_intent')
    minimum = (retained['reservations'][target] if retained is not None else
               _reservation(cluster, cluster.destinations[key], request['memory_bytes'],
                            cluster.sharing_modes[0]))
    if placement.memory(operands['mem']) < minimum:
        raise ValueError('Native reservation does not cover the original target requirement; '
                         'queued placement preserves the allocation unchanged.')
    intent = dict(request.get('placement_intent', {'sharing': cluster.sharing_modes[0]}),
                  destination=key, compute_hosts=[target],
                  memory_bytes=request['memory_bytes'], threads=int(operands['ncpus']),
                  reservations={target: placement.memory(operands['mem'])})
    # qalter keeps the original queue and current server, even if a profile or
    # submission default changed. A routed job's server need not match its ID.
    queue, server = facts.get('queue'), facts.get('server')
    if (not isinstance(queue, str) or not re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_.-]*', queue)
            or not isinstance(server, str)
            or not re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_.-]*(?::[0-9]+)?', server)):
        facts['adjustment_error'] = {'message': 'Original native queue/server is unavailable; '
                                    'inspect before changing placement.'}
        return facts
    try:
        _, observation = _select(cluster, intent, native_constraints=operands, queue=queue+'@'+server)
    except PlacementUnavailable as error:
        facts['adjustment_error'] = {'message': str(error), 'placement': error.facts}
        return facts
    updated = ':'.join('host='+selector if part.startswith('host=') else part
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
