"""Compute-origin observations and finite placement checks; no job scheduler.

This standard-library module also runs unchanged on a compute host. The PBS
owner invokes it through the operator's existing transport and at job startup.
Scientific commands cannot supply their own observation or select a collector.
"""

import json
import math
import os
from pathlib import Path
import re
import shlex
import socket
import subprocess
import sys
import time


# A private control invocation, not a workload-name or scientific classifier.
OBSERVER_MARKER = '--autotqft-node-observation-v1'
# A selected custom program declares its control invocation only to that child.
OBSERVER_COMMAND = '_AUTOTQFT_OBSERVER_COMMAND'
# Passed only to the selected startup observer, never to a scientific payload.
STARTUP_CONTEXT = '_AUTOTQFT_OBSERVER_STARTUP'


def host(value):
    if not isinstance(value, str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9.-]*', value):
        raise ValueError('Expected a physical compute hostname.')
    return value.lower().split('.')[0]


def number(value, *, positive=False):
    return (type(value) in (int, float) and math.isfinite(value)
            and (value > 0 if positive else value >= 0))


def policy(settings):
    """Validate operational observation settings without any node I/O."""
    if settings is None:
        return None
    if not isinstance(settings, dict):
        raise ValueError('Observation settings must be an operator-owned mapping.')
    result = dict(sample_seconds=.2, max_age_seconds=30, parallel_probes=8,
                  idle_cpu_cores=.25, cpu_headroom_cores=0, memory_headroom_bytes=0,
                  max_memory_pressure=.01, service_uids=[], service_cgroups=[])
    if set(settings) - set(result):
        raise ValueError('Unknown compute observation setting.')
    result.update(settings)
    for key in ('sample_seconds', 'max_age_seconds'):
        if not number(result[key], positive=True):
            raise ValueError(f'{key} must be finite and positive.')
    if result['sample_seconds'] >= 10 or result['max_age_seconds'] < result['sample_seconds']:
        raise ValueError('Use a short sampling interval within the observation lifetime.')
    for key in ('idle_cpu_cores', 'cpu_headroom_cores', 'max_memory_pressure'):
        if not number(result[key]):
            raise ValueError(f'{key} must be finite and nonnegative.')
    if result['max_memory_pressure'] > 1:
        raise ValueError('Memory pressure is a fraction between zero and one.')
    for key in ('parallel_probes', 'memory_headroom_bytes'):
        if type(result[key]) is not int or result[key] < (1 if key == 'parallel_probes' else 0):
            raise ValueError(f'{key} must be an appropriate integer.')
    if (not isinstance(result['service_uids'], list) or
            any(type(uid) is not int or uid < 0 for uid in result['service_uids'])):
        raise ValueError('service_uids must name qualified system-service users.')
    if (not isinstance(result['service_cgroups'], list) or any(
            not isinstance(path, str) or not path.startswith('/') or path == '/' or '\0' in path
            for path in result['service_cgroups'])):
        raise ValueError('service_cgroups must name exact qualified service groups, not a whole host or user slice.')
    return result


def collector_command(node, settings, python):
    command = node.get('observer')
    if command is not None:
        # One qualified program, not a generic interpreter/shell command. The
        # host can authorize that program without guessing executable operands
        # in arbitrary languages. Site parameters belong to the trusted adapter.
        if (not isinstance(command, (list, tuple)) or len(command) != 1 or
                not isinstance(command[0], str) or not command[0].startswith('/')
                or '\0' in command[0]):
            raise ValueError('Select one absolute operator-owned observer executable, without command operands.')
        return _custom_command(command[0], json.dumps(settings))
    return [python, '-I', '-S', '-', 'collect', json.dumps(settings), OBSERVER_MARKER]


def _custom_command(program, settings):
    command = [program, settings]
    # Literal argv survives '=' in executable paths; the export is child-local.
    return ['/bin/sh', '-c', 'export '+OBSERVER_COMMAND+'="$1"; shift; exec "$@"',
            'autotqft-observer', json.dumps(command), *command]


def _custom_observer(proc):
    """Identify our directly invoked operator program, including its shebang."""
    try:
        selected = json.loads(os.environ.get(OBSERVER_COMMAND, 'null'))
        own = (proc/'self/cmdline').read_bytes().rstrip(b'\0').decode().split('\0')
        if (isinstance(selected, list) and len(selected) == 2
                and all(isinstance(arg, str) for arg in selected)
                and selected[0].startswith('/') and own[-2:] == selected
                and policy(json.loads(selected[1])) is not None):
            return own[:-1]
    except (OSError, ValueError, IndexError):
        pass
    return None


def _cpu(proc):
    rows = {}
    for line in (proc/'stat').read_text().splitlines():
        fields = line.split()
        if not fields or not re.fullmatch(r'cpu[0-9]+', fields[0]):
            continue
        values = [int(value) for value in fields[1:9]]
        if len(values) < 5 or any(value < 0 for value in values):
            raise ValueError('Incomplete CPU counters.')
        rows[int(fields[0][3:])] = (sum(values), values[3] + values[4])
    if not rows:
        raise ValueError('No per-CPU observations.')
    return rows


def _processes(proc):
    rows, incomplete = {}, False
    for entry in proc.iterdir():
        if not entry.name.isdecimal():
            continue
        try:
            text = (entry/'stat').read_text()
            fields = text[text.rindex(')')+2:].split()
            status = dict(line.split(':', 1) for line in (entry/'status').read_text().splitlines()
                          if ':' in line)
            rows[int(entry.name)] = dict(parent=int(fields[1]), start=int(fields[19]),
                ticks=int(fields[11])+int(fields[12]), rss=max(0, int(fields[21])) * os.sysconf('SC_PAGE_SIZE'),
                uid=int(status['Uid'].split()[0]),
                cgroups=[line.split(':', 2)[2] for line in (entry/'cgroup').read_text().splitlines()])
        except (FileNotFoundError, ProcessLookupError):
            # A process which exited during this observation does not leave a
            # resident workspace. Aggregate CPU counters still include its work.
            continue
        except (OSError, ValueError, KeyError, IndexError):
            incomplete = True
    return rows, incomplete


def _observer_process(proc, pid, row, *, custom=None):
    """Recognize concurrent short controls owned by this observing account.

    Observation is not adversarial process attestation. Other users and ordinary
    Python workloads stay visible; an identical control must use this interpreter,
    exact control argv and the same UID, within the control-call lifetime.
    """
    if row['uid'] != os.getuid():
        return False
    try:
        argv = (proc/str(pid)/'cmdline').read_bytes().rstrip(b'\0').split(b'\0')
        standard = (len(argv) == 7 and argv[1:5] == [b'-I', b'-S', b'-', b'collect']
                    and argv[6] == OBSERVER_MARKER.encode())
        configured = (custom is not None and argv[:-1] == [arg.encode() for arg in custom]
                      and policy(json.loads(argv[-1])) is not None)
        if not (standard or configured):
            return False
        current, other = (proc/'self/exe').stat(), (proc/str(pid)/'exe').stat()
        age = float((proc/'uptime').read_text().split()[0]) - row['start']/os.sysconf('SC_CLK_TCK')
        return (current.st_dev, current.st_ino) == (other.st_dev, other.st_ino) and 0 <= age <= 30
    except (OSError, ValueError, IndexError):
        return False


def _observer_transport(proc, pid, child, after, *, startup_script=None, custom=None):
    """Recognize a qualified collector's dedicated transport or startup shell.

    A shell must execute that child's complete argv through the account's login
    shell or /bin/sh. An SSH session must have the exact non-PTY account title
    below its root-owned privilege-separation process. This operational check
    does not attest against deliberate process impersonation by the same user.
    """
    import pwd
    row = after[pid]
    if row['uid'] != os.getuid():
        return False
    try:
        age = float((proc/'uptime').read_text().split()[0]) - row['start']/os.sysconf('SC_CLK_TCK')
        def argv(process):
            return (proc/str(process)/'cmdline').read_bytes().rstrip(b'\0').decode().split('\0')
        command = argv(pid)
        account = pwd.getpwuid(row['uid'])
        child_argv = argv(child)
        invocations = [child_argv]
        if custom is not None and child_argv[:-1] == custom:
            # The shell launches the declared executable; procfs may expose
            # its shebang interpreter. Both are the same selected control.
            invocations.append(_custom_command(custom[-1], child_argv[-1]))
        invocations += [['exec', *value] for value in invocations]
        shell_command = (len(command) == 3 and command[1] == '-c'
                         and shlex.split(command[2]) in invocations)
        # Only startup identifies its immediate generated wrapper, whose PBS
        # spool path is supplied by that shell's $0. Ordinary collection never
        # exempts an arbitrary script parent or further research ancestors.
        startup_command = startup_script is not None and command[1:] == [startup_script]
        # The generated shell can have waited for its original request to
        # become visible before this fresh startup observation. Its exact
        # script, executable, UID and sole control child identify it; its age
        # is not the collector's lifetime. Other transports stay short-lived.
        if not (age >= 0 and (startup_command or age <= 30)):
            return False
        if shell_command or startup_command:
            executable = (proc/str(pid)/'exe').stat()
            for shell in ('/bin/sh', account.pw_shell):
                try:
                    candidate = Path(shell).stat()
                except OSError:
                    continue
                if (executable.st_dev, executable.st_ino) == (candidate.st_dev, candidate.st_ino):
                    return True
            return False
        # Privilege-separated SSH normally denies /proc/PID/exe reads. Use the
        # complete session title, kernel UID/comm and root-owned parent together;
        # a process name, user, cgroup or an arbitrary shell is never sufficient.
        parent = row['parent']
        for server in ('sshd', 'sshd-session'):
            if (command == [f'{server}: {account.pw_name}@notty']
                    and (proc/str(pid)/'comm').read_text().strip() == server
                    and after.get(parent, {}).get('uid') == 0
                    and argv(parent) == [f'{server}: {account.pw_name} [priv]']
                    and (proc/str(parent)/'comm').read_text().strip() == server):
                return True
    except (OSError, ValueError, KeyError, IndexError):
        pass
    return False


def _startup_parent(proc, after, own):
    """Match the exact controller which delegated this one observation.

    This private invocation context identifies our immediate parent; it is not
    a general Python-parent exception or adversarial process attestation.
    """
    try:
        context = json.loads(os.environ.get(STARTUP_CONTEXT, 'null'))
        if not isinstance(context, dict):
            return None
        pid, expected, script = context['pid'], context['argv'], context['script']
        if (type(pid) is not int or after.get(own, {}).get('parent') != pid
                or not isinstance(expected, list) or len(expected) != 9
                or not all(isinstance(arg, str) for arg in expected)
                or expected[1:4] != ['-I', '-S', '-c'] or expected[5] != 'startup'
                or not isinstance(script, str) or not script or expected[8] != script):
            return None
        row = after[pid]
        age = float((proc/'uptime').read_text().split()[0]) - row['start']/os.sysconf('SC_CLK_TCK')
        actual = (proc/str(pid)/'cmdline').read_bytes().rstrip(b'\0').decode().split('\0')
        executable, declared = (proc/str(pid)/'exe').stat(), Path(context['executable']).stat()
        if (row['uid'] == os.getuid() and 0 <= age <= 30 and actual == expected
                and (executable.st_dev, executable.st_ino) == (declared.st_dev, declared.st_ino)):
            return pid, script
    except (OSError, ValueError, TypeError, KeyError, IndexError):
        pass
    return None


def _observer_controls(proc, after, *, startup_script=None):
    """Exclude short collectors and their dedicated, qualified SSH transport.

    Every branch, including our own, stops at an unqualified ancestor. Startup
    additionally identifies its immediate generated shell by its actual script
    operand. Unrelated children keep their transport parent visible. Physical
    CPU and memory totals are never filtered by these process-count exceptions.
    """
    own = os.getpid()
    controller = _startup_parent(proc, after, own) if startup_script is None else None
    custom = _custom_observer(proc)
    peers = {pid for pid, row in after.items() if _observer_process(proc, pid, row, custom=custom)}
    controls = {own} | peers
    children = {}
    for pid, row in after.items():
        children.setdefault(row['parent'], set()).add(pid)
    for peer in {own} | peers:
        child, current, visited = peer, after.get(peer, {}).get('parent', 0), {peer}
        while current in after and current not in controls and current not in visited:
            visited.add(current)
            delegated = controller is not None and child == own and current == controller[0]
            script = startup_script if child == own else (
                controller[1] if controller is not None and peer == own and child == controller[0] else None)
            if (children.get(current) != {child}
                    or not (delegated or _observer_transport(proc, current, child, after,
                                                            startup_script=script, custom=custom))):
                break
            controls.add(current)
            child, current = current, after[current]['parent']
    return controls


def collect(settings, *, proc=Path('/proc'), startup_script=None):
    """Read Linux host facts, including other users and work outside PBS.

    The access route/namespace must be qualified at the site. Visible procfs
    restrictions and failed process reads are reported, never silently ignored.
    Service UID exclusions only affect the resident-process count; their CPU
    and memory consumption remains in the host-wide observations.
    """
    settings = policy(settings)
    if sys.platform != 'linux' or settings is None:
        raise ValueError('This collector requires Linux and qualified observation settings.')
    if os.getuid() in settings['service_uids']:
        raise ValueError('Do not exclude the research/observer user as a system service.')
    started = time.time()
    cpu0 = _cpu(proc)
    before, incomplete0 = _processes(proc)
    time.sleep(settings['sample_seconds'])
    cpu1 = _cpu(proc)
    after, incomplete1 = _processes(proc)
    ended = time.time()
    if set(cpu0) != set(cpu1) or ended <= started:
        raise ValueError('CPU topology or clock changed during observation.')
    busy = {}
    for cpu, (total, idle) in cpu1.items():
        dt, di = total-cpu0[cpu][0], idle-cpu0[cpu][1]
        if dt <= 0 or not 0 <= di <= dt:
            raise ValueError('Invalid CPU sampling interval.')
        busy[cpu] = (dt-di)/dt
    allowed = set(os.sched_getaffinity(0)) if hasattr(os, 'sched_getaffinity') else set(busy)
    if not allowed or not allowed <= set(busy):
        raise ValueError('Unknown effective CPU affinity.')
    memory = {}
    for line in (proc/'meminfo').read_text().splitlines():
        key, value = line.split(':', 1)
        if key in ('MemTotal', 'MemAvailable'):
            amount, unit = value.split()
            if unit != 'kB':
                raise ValueError('Unknown memory unit.')
            memory[key] = int(amount)*1024
    pressure = None
    try:
        for line in (proc/'pressure/memory').read_text().splitlines():
            if line.startswith('some '):
                pressure = float(dict(part.split('=') for part in line.split()[1:])['avg10'])/100
    except (OSError, ValueError, KeyError):
        pass
    mounts = (proc/'mounts').read_text().splitlines()
    restricted = any(fields[2] == 'proc' and any(
        option.startswith('hidepid=') and option not in ('hidepid=0', 'hidepid=off')
        or option == 'subset=pid' for option in fields[3].split(','))
        for fields in (line.split() for line in mounts) if len(fields) >= 4)
    # A nested PID view is insufficient. A site-qualified compute route remains
    # necessary even when the visible namespace reports no nesting.
    own_status = (proc/'self/status').read_text()
    pid_lines = [line for line in own_status.splitlines() if line.startswith('NSpid:')]
    restricted |= bool(pid_lines and len(pid_lines[0].split()[1:]) != 1)
    controls = _observer_controls(proc, after, startup_script=startup_script)
    others = {pid: row for pid, row in after.items()
              if pid not in controls and row['uid'] not in settings['service_uids']
              and row['rss'] > 0 and not set(row['cgroups']) & set(settings['service_cgroups'])
              }
    ticks = sum(max(0, row['ticks']-before[pid]['ticks']) for pid, row in others.items()
                if pid in before and before[pid]['start'] == row['start'])
    return dict(hostname=socket.gethostname(), started_at=started, observed_at=ended,
        coverage=dict(cpu=True, memory=set(memory) == {'MemTotal', 'MemAvailable'},
                      processes=not (restricted or incomplete0 or incomplete1), pressure=pressure is not None),
        cpu_count=len(allowed), busy_cpu_cores=sum(busy[cpu] for cpu in allowed),
        host_cpu_count=len(busy), host_busy_cpu_cores=sum(busy.values()),
        memory_total_bytes=memory.get('MemTotal'), memory_available_bytes=memory.get('MemAvailable'),
        memory_pressure=pressure, other_process_count=len(others),
        other_process_cpu_seconds=ticks/os.sysconf('SC_CLK_TCK'))


def validate_observation(observed, expected_host, settings, *, now=None, acquired_after=None):
    """Check compute facts at receipt and again when their age matters."""
    now = time.time() if now is None else now
    if not isinstance(observed, dict) or host(observed['hostname']) != host(expected_host):
        raise ValueError('Observation belongs to a different physical host.')
    for key in ('started_at', 'observed_at', 'cpu_count', 'busy_cpu_cores',
                'host_busy_cpu_cores', 'memory_total_bytes', 'memory_available_bytes',
                'memory_pressure', 'other_process_count', 'other_process_cpu_seconds'):
        if not number(observed[key]):
            raise ValueError('Incomplete or invalid node observation: '+key)
    start, end = observed['started_at'], observed['observed_at']
    if (end-start < settings['sample_seconds']*.8 or end > now+2
            or now-end > settings['max_age_seconds']
            or acquired_after is not None and start < acquired_after-2):
        raise ValueError('Stale observation or invalid collection clock.')
    if any(observed.get('coverage', {}).get(key) is not True
           for key in ('cpu', 'memory', 'processes', 'pressure')):
        raise ValueError('Actual-node observation has incomplete coverage.')
    if (type(observed['cpu_count']) is not int or observed['cpu_count'] < 1
            or type(observed['other_process_count']) is not int
            or type(observed['memory_total_bytes']) is not int
            or type(observed['memory_available_bytes']) is not int
            or observed['busy_cpu_cores'] > observed['cpu_count']
            or observed['memory_available_bytes'] > observed['memory_total_bytes']
            or observed['memory_pressure'] > 1):
        raise ValueError('Inconsistent actual-node observations.')
    # Legacy zero-headroom observations need no new host-total field. A
    # confined job's affinity cannot stand in for missing host capacity.
    if 'host_cpu_count' in observed or settings.get('cpu_headroom_cores', 0) > 0:
        total = observed.get('host_cpu_count')
        if (type(total) is not int or total < observed['cpu_count']
                or observed['host_busy_cpu_cores'] > total
                or observed['host_busy_cpu_cores'] + 1e-9 < observed['busy_cpu_cores']):
            raise ValueError('Incomplete or inconsistent host-wide CPU observations.')


def physical(observed, expected_host, settings, *, memory_bytes, threads, sharing,
             now=None, acquired_after=None):
    """Return one dated eligibility judgement; unavailable is never idle."""
    try:
        validate_observation(observed, expected_host, settings, now=now, acquired_after=acquired_after)
    except (KeyError, TypeError, ValueError, AttributeError) as error:
        return dict(status='unavailable', reason=str(error))
    reasons = []
    # Old retained startup specifications predate explicit CPU headroom.
    cpu_headroom = settings.get('cpu_headroom_cores', 0)
    if threads > observed['cpu_count']:
        reasons.append('insufficient actual CPUs')
    if observed['memory_available_bytes'] < memory_bytes + settings['memory_headroom_bytes']:
        reasons.append('insufficient actual memory')
    if observed['memory_pressure'] > settings['max_memory_pressure']:
        reasons.append('actual memory pressure')
    if sharing == 'exclusive':
        if observed['other_process_count'] or observed['host_busy_cpu_cores'] > settings['idle_cpu_cores']:
            reasons.append('other physical-node computation or unqualified resident processes')
    elif observed['cpu_count'] - observed['busy_cpu_cores'] + settings['idle_cpu_cores'] < threads:
        reasons.append('insufficient usable CPU capacity')
    if (cpu_headroom > 0 and observed['host_cpu_count'] - observed['host_busy_cpu_cores']
            + settings['idle_cpu_cores'] < threads + cpu_headroom):
        reasons.append('insufficient actual CPU headroom')
    return dict(status='busy' if reasons else 'available', reason='; '.join(reasons),
                observed_at=observed['observed_at'], observation=observed)


def memory(value):
    if type(value) is int and value >= 0:
        return value
    match = re.fullmatch(r'([0-9]+)([kmgt]?b)', str(value).lower())
    if not match:
        raise ValueError('Unknown native memory amount.')
    return int(match[1])*1024**{'b': 0, 'kb': 1, 'mb': 2, 'gb': 3, 'tb': 4}[match[2]]


def cpus(value):
    if type(value) is int and value >= 0:
        return value
    if isinstance(value, str) and value.isascii() and value.isdecimal():
        return int(value)
    raise ValueError('Invalid native CPU amount.')


def chunk_constraints(snapshot, overrides=None):
    return {key: value for key, value in {
        **snapshot['server_attributes'].get('default_chunk', {}),
        **snapshot['queue_attributes'].get('default_chunk', {}), **(overrides or {})}.items()
        if key not in ('host', 'ncpus', 'mpiprocs', 'ompthreads', 'mem')}


def _resource_matches(kind, available, assigned, requested):
    # PBS resource definitions distinguish numeric consumables from labels.
    # Numeric-looking strings are still labels when the native type is string.
    if kind in ('long', 'float', 'size'):
        def amount(value):
            if kind == 'long':
                return cpus(value)
            if kind == 'size':
                return memory(value)
            if isinstance(value, bool) or not isinstance(value, (str, int, float)):
                raise ValueError('Invalid native floating resource.')
            value = float(value)
            if not number(value):
                raise ValueError('Invalid native floating resource.')
            return value
        demand = amount(requested)
        return amount(0 if available is None else available) - amount(assigned) >= demand
    if kind == 'boolean':
        def boolean(value):
            if value is None:
                return False  # PBS treats an unset Boolean resource as false.
            if str(value).lower() not in ('true', 'false', '1', '0'):
                raise ValueError('Invalid native Boolean resource.')
            return str(value).lower() in ('true', '1')
        return boolean(available) == boolean(requested)
    if kind == 'string':
        if available is None:
            return False
        if not isinstance(available, str) or not isinstance(requested, str):
            raise ValueError('Ambiguous native string encoding.')
        return available == requested
    if kind == 'string_array':
        # OpenPBS encodes the available array as comma-separated strings. A
        # chunk asks for one exact, case-sensitive entry. JSON auto-conversion
        # of a label into a number/array cannot establish its original bytes.
        if available is None:
            return False
        if not isinstance(available, str) or not isinstance(requested, str):
            raise ValueError('Unsupported native string-array observation.')
        return requested in available.split(',')
    raise ValueError('Unsupported or missing native resource type.')


def native(snapshot, expected_host, *, memory_bytes, threads, sharing, constraints=None):
    """Check supported single-chunk PBS constraints, retaining shared owners.

    This does not simulate queue ordering or scheduling. Unsupported/incomplete
    site observations cannot qualify admission; ordinary PBS remains the owner.
    """
    try:
        queue = snapshot['queue_attributes']
        if str(queue.get('enabled', '')).lower() != 'true' or str(queue.get('started', '')).lower() != 'true':
            return dict(status='busy', reason='PBS queue is not enabled and started')
        if queue.get('queue_type', 'Execution') != 'Execution':
            raise ValueError('Qualify an existing execution queue for this placement path.')
        # Explicit resource operands override default chunks, as in qsub.
        constraints = chunk_constraints(snapshot, constraints)
        for key, requested, parse in (('ncpus', threads, cpus), ('mem', memory_bytes, memory)):
            maximum = queue.get('resources_max', {}).get(key)
            minimum = queue.get('resources_min', {}).get(key)
            if maximum is not None and requested > parse(maximum) or minimum is not None and requested < parse(minimum):
                return dict(status='ineligible', reason='Request is outside the native queue limits')
        nodes = snapshot['vnodes']
        def resource(name, group, key):
            seen = set()
            while name not in seen:
                seen.add(name)
                value = nodes[name].get(group, {}).get(key, 0 if group == 'resources_assigned' else None)
                if not isinstance(value, str) or not value.startswith('@'):
                    return name, value
                name = value[1:]
            raise ValueError('Cyclic native indirect resource.')
        matching, reasons = [], []
        for name, node in nodes.items():
            available = node.get('resources_available', {})
            if host(available.get('host', 'unknown')) != host(expected_host):
                continue
            if set(re.split(r'[,\s]+', node.get('state', 'unknown'))) - {'free', 'job-busy'}:
                reasons.append('native vnode unavailable'); continue
            if node.get('queue') and node['queue'] != snapshot['queue'].split('@')[0]:
                reasons.append('native vnode belongs to a different queue'); continue
            def matches(key, value):
                owner, available = resource(name, 'resources_available', key)
                _, assigned = resource(owner, 'resources_assigned', key)
                return _resource_matches(snapshot.get('resource_types', {}).get(key), available, assigned, value)
            if not all(matches(key, value) for key, value in constraints.items()):
                reasons.append('native queue/chunk constraint mismatch'); continue
            cpu_owner, capacity = resource(name, 'resources_available', 'ncpus')
            _, assigned = resource(cpu_owner, 'resources_assigned', 'ncpus')
            if cpus(capacity) - cpus(assigned) < threads:
                reasons.append('native CPUs allocated'); continue
            owner, capacity = resource(name, 'resources_available', 'mem')
            if host(nodes[owner].get('resources_available', {}).get('host', 'unknown')) != host(expected_host):
                raise ValueError('Native memory owner belongs to another physical host.')
            _, assigned = resource(owner, 'resources_assigned', 'mem')
            # OpenPBS rounds the advertised vnode memory down to whole MiB
            # before scheduling. Keep assigned/requested amounts unchanged.
            capacity = memory(capacity) // (1024**2) * (1024**2)
            assigned = memory(assigned)
            if sharing == 'exclusive':
                owners = {resource(other, 'resources_available', 'mem')[0]
                          for other, row in nodes.items()
                          if host(row.get('resources_available', {}).get('host', 'unknown')) == host(expected_host)}
                if len(owners) != 1 or memory_bytes < capacity:
                    reasons.append('whole-host native reservation is not qualified'); continue
            if capacity-assigned < memory_bytes:
                reasons.append('native memory allocated'); continue
            matching.append(dict(vnode=name, memory_owner=owner, memory_available_bytes=capacity-assigned,
                                 cpu_available=cpus(resource(cpu_owner, 'resources_available', 'ncpus')[1])-
                                               cpus(resource(cpu_owner, 'resources_assigned', 'ncpus')[1])))
        if matching:
            return dict(status='available', candidates=matching)
        return dict(status='busy', reason='; '.join(sorted(set(reasons))) or 'No eligible native vnode')
    except (KeyError, TypeError, ValueError, AttributeError) as error:
        return dict(status='unavailable', reason=str(error))


def startup(directory, specification, *, startup_script=None):
    """Recheck the actual host before any scientific child starts."""
    actual = host(socket.gethostname())
    try:
        node = specification['nodes'][actual]
        settings = specification['observation']
        began = time.time()
        if node.get('observer'):
            environment = dict(os.environ)
            environment.pop(STARTUP_CONTEXT, None)
            invocation = getattr(sys, 'orig_argv', None)
            if invocation is None:
                # Older bootstrap interpreters on Linux expose the same exact
                # invocation through procfs. An adapter supplying its own facts
                # need not use this optional collector context on other hosts.
                try:
                    invocation = Path('/proc/self/cmdline').read_bytes().rstrip(b'\0').decode().split('\0')
                except OSError:
                    pass
            if startup_script is not None and invocation is not None:
                environment[STARTUP_CONTEXT] = json.dumps(dict(
                    pid=os.getpid(), executable=sys.executable, argv=invocation,
                    script=startup_script))
            response = subprocess.run(collector_command(node, settings, sys.executable), capture_output=True,
                                      text=True, timeout=30, check=True, env=environment)
            observed = json.loads(response.stdout)
        else:
            observed = collect(settings, startup_script=startup_script)
        result = physical(observed, actual, settings, acquired_after=began,
                          **specification['requirements'])
    except (OSError, subprocess.SubprocessError, KeyError, TypeError, ValueError) as error:
        # Control argv can contain private access configuration or embedded
        # source. Never expose it through exception stringification.
        result = dict(status='unavailable', reason=str(error)[-2000:] if isinstance(
            error, (ValueError, KeyError, TypeError)) else type(error).__name__)
        if isinstance(error, subprocess.CalledProcessError):
            result.update(exit_code=error.returncode, stderr=(error.stderr or '')[-2000:])
    result['job_id'] = os.environ.get('PBS_JOBID')
    path = Path(directory)/'startup.json'
    temporary = path.with_suffix('.json.tmp')
    temporary.write_text(json.dumps(result, sort_keys=True))
    temporary.replace(path)
    return 0 if result['status'] == 'available' else 125


if __name__ == '__main__':
    if sys.argv[1] == 'collect':
        print(json.dumps(collect(json.loads(sys.argv[2]))))
    elif sys.argv[1] == 'startup':
        sys.exit(startup(sys.argv[2], json.loads(sys.argv[3]), startup_script=sys.argv[4]))
    else:
        raise ValueError('Unknown node observation operation.')
