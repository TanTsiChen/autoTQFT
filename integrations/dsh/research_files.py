"""Host file grants and ordinary command execution; no scientific session model.

The operator supplies local paths/runtime configuration. The agent reads selected
originals, writes research files, and submits Python scripts through C. Scientific
operations and products neither import this adapter nor require its receipts.
"""

import hashlib
import codecs
import json
import math
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys
import tempfile
import time


class RemoteControlUnavailable(RuntimeError):
    """No complete reply from the file owner; remote effects remain unknown."""


class Files:
    def __init__(self, config):
        self.workspace = Path(config['workspace']).resolve(strict=True)
        # Grants are locations, not lifetime dependencies of every tool call.
        # Reads check the requested original; execution checks its pool/runtime.
        self.reads = [Path(p).resolve() for p in config['read_paths']]
        self.python = Path(config['python']).absolute()
        self.pbs = config.get('pbs')
        if self.pbs is not None and 'pool' in config:
            raise ValueError('Select either a local pool or an explicit PBS profile.')
        self.pool = Path(config['pool'] if self.pbs is None else self.pbs['work_root']).resolve()
        # All destinations share this file owner, runtime and PBS control site.
        # Host selection is an explicit research action within operator grants.
        destinations = config.get('pbs_destinations', {})
        self.pbs_observer = config.get('pbs_observer')
        if self.pbs is None and (destinations or self.pbs_observer):
            raise ValueError('PBS destinations require a selected PBS profile.')
        if self.pbs is not None:
            if (not isinstance(destinations, dict) or 'default' in destinations or
                    any(not isinstance(k, str) or not re.fullmatch(r'[A-Za-z][A-Za-z0-9_-]*', k)
                        or not isinstance(v, dict) or set(v) != {'compute_host'}
                        for k, v in destinations.items())):
                raise ValueError('Use named authorized PBS hosts; default is the selected profile.')
            self.pbs_hosts = {'default': self.pbs['compute_host'],
                              **{k: v['compute_host'] for k, v in destinations.items()}}
            if self.pbs_observer is not None:
                if not isinstance(self.pbs_observer, str) or not Path(self.pbs_observer).is_absolute():
                    raise ValueError('Select an absolute operator-owned host observation executable.')
        # Bind the operator's launcher before C or DSH changes cwd. A missing
        # selection stays absent; execution may not discover a workspace copy.
        launcher = config.get('bubblewrap', 'bwrap')
        if launcher is not None and not os.path.dirname(launcher):
            launcher = shutil.which(launcher)
        self.bubblewrap = None if launcher is None else str(Path(launcher).resolve())
        self.runtime = [Path(p).resolve() for p in config['runtime_paths']]
        self.environment = dict(config.get('environment', {}))
        self.review_seconds = config.get('review_interval_seconds', 300)
        if any(p == self.workspace or p in self.workspace.parents or self.workspace in p.parents
               for p in [*self.reads, *self.runtime, self.pool]):
            raise ValueError('Research workspace must be separate from inputs, runtime and execution pool.')

    def path(self, name, *, write=False):
        path = (self.workspace / name).resolve(strict=not write)
        grants = [self.workspace] if write else [self.workspace, *self.reads]
        if not any(path == root or root.is_dir() and root in path.parents for root in grants):
            raise ValueError('Path is outside the selected file grants.')
        return path

    def read(self, path, offset=0, length=16000):
        """Read a bounded text page or one directory; binary arrays stay on disk."""
        if type(offset) is not int or offset < 0 or type(length) is not int or not 1 <= length <= 64000:
            raise ValueError('Use a nonnegative byte offset and 1..64000 bytes per page.')
        source = self.path(path)
        if source.is_dir():
            names = sorted(p.name for p in source.iterdir())
            return {'entries': names[offset:offset+length],
                    'next_offset': offset+length if len(names) > offset+length else None}
        with source.open('rb') as stream:
            stream.seek(offset)
            raw = stream.read(length)
            decoder = codecs.getincrementaldecoder('utf-8')()
            text = decoder.decode(raw)
            # Finish the current code point rather than replacing or dropping
            # bytes at a page boundary. Binary inputs are not text resources.
            while decoder.getstate()[0]:
                extra = stream.read(1)
                text += decoder.decode(extra, final=not extra)
                raw += extra
            more = bool(stream.read(1))
        return {'text': text,
                'next_offset': offset+len(raw) if more else None}

    def write(self, path, text):
        """Create a research file. Revisions use new names, preserving earlier code."""
        target = self.path(path, write=True)
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open('x', encoding='utf-8') as stream:
            stream.write(text)
        return {'file': str(target), 'bytes': target.stat().st_size}

    def profile(self):
        """Read confinement is a host responsibility, independent of C and ED.

        Runtime paths are explicit local grants, not a whole checkout or home.
        Deny networking and child execution; numerical libraries run in process.
        There is no sampled memory kill or inference-linked process lifetime.
        """
        if sys.platform != 'darwin' or not Path('/usr/bin/sandbox-exec').is_file():
            raise RuntimeError('This host needs a qualified read-confined execution backend.')
        quote = lambda p: json.dumps(str(p), ensure_ascii=False)
        roots = [self.workspace, *self.reads, *self.runtime,
                 Path('/System/Library'), Path('/usr/lib'), Path('/private/var/db/dyld')]
        grants = ' '.join(('(subpath ' if p.is_dir() else '(literal ') + quote(p)+')' for p in roots)
        return ('(version 1)\n(deny default)\n'
                '(allow process-exec (literal '+quote(self.python.resolve())+'))\n'
                '(allow file-read* (literal "/") '+grants+')\n'
                '(allow file-read-metadata)\n(allow sysctl-read)\n'
                '(allow mach-lookup (global-name "com.apple.system.logger"))\n'
                '(allow file-read* file-write* (literal "/dev/null") (literal "/dev/urandom"))\n'
                '(allow file-write* (subpath '+quote(self.workspace)+'))\n')

    def command(self, source, env):
        """Confinement belongs to the host, not to either command backend.

        PBS deployments share these exact paths with the controller. Linux
        requires site-qualified bubblewrap/user namespaces; never fall back to
        unconfined execution. Child runtimes remain inside the same file/network
        namespace, allowing a theory script to invoke its granted verifier.
        """
        if sys.platform == 'linux':
            if self.pbs is None:
                from autotqft.execution.local import THREAD_ENV
            else:
                from autotqft.execution.pbs import THREAD_ENV
            launcher = self.bubblewrap
            if launcher is None or not Path(launcher).is_file() or not os.access(launcher, os.X_OK):
                raise RuntimeError('This host needs a qualified bubblewrap installation.')
            if Path(launcher).resolve().is_relative_to(self.workspace):
                raise ValueError('The confinement launcher must be outside the writable research workspace.')
            command = [launcher, '--unshare-all', '--new-session', '--die-with-parent',
                       '--cap-drop', 'ALL', '--proc', '/proc', '--dev', '/dev']
            roots = [*self.reads, *self.runtime, self.python, self.python.resolve()]
            # Only platform runtime files, not host /etc, /run, /home or /tmp.
            roots += [Path(p) for p in ('/usr/lib', '/usr/lib64', '/lib', '/lib64', '/etc/ld.so.cache') if Path(p).exists()]
            directories = [p for p in roots if p.is_dir()]
            for root in dict.fromkeys(roots):
                # A granted directory already supplies its descendants. Binding
                # a venv's interpreter again can fail at its symlink destination;
                # keep the original launcher path and the granted directory tree.
                if any(parent in root.parents for parent in directories):
                    continue
                command += ['--ro-bind', str(root), str(root)]
            command += ['--bind', str(self.workspace), str(self.workspace), '--chdir', str(self.workspace)]
            for key, value in env.items():
                if key not in THREAD_ENV:
                    command += ['--setenv', key, value]
            # C sets the current thread request at actual startup. Forward only
            # those named values after clearing the sandbox environment, rather
            # than freezing mutable requirements into the command's identity.
            # Paths and operator values remain literal argv, never shell code.
            forward = ' '.join(f'--setenv {key} "${{{key}}}"' for key in THREAD_ENV)
            return ['/bin/sh', '-c',
                    'confinement=$1; shift; exec "$confinement" --clearenv '+forward+' "$@"',
                    'research-confinement', *command, '--', str(self.python), '-B', str(source)]
        return ['/usr/bin/sandbox-exec', '-p', self.profile(), str(self.python), '-B', str(source)]

    def run(self, name, script, memory_bytes, threads, destination=None):
        source = self.path(script)
        if self.workspace not in source.parents or not source.is_file():
            raise ValueError('Submit a Python script in the research workspace.')
        scratch = self.workspace / '.tmp'
        scratch.mkdir(exist_ok=True)
        env = {**self.environment, 'HOME': str(scratch), 'TMPDIR': str(scratch),
               'PYTHONDONTWRITEBYTECODE': '1', 'PYTHONUNBUFFERED': '1'}
        command = self.command(source, env)
        if self.pbs is not None:
            from autotqft.execution import pbs
            cluster = self.pbs_cluster(destination)
            try:
                pbs.submit(cluster, name, command, cwd=str(self.workspace),
                           memory_bytes=memory_bytes, threads=threads, env=env,
                           compute_hosts=list(self.pbs_hosts.values()))
            except (OSError, subprocess.SubprocessError) as error:
                return control_unavailable(name, 'submit', error)
            return self.pbs_job(name)
        if destination is not None:
            raise ValueError('Destination selection applies to PBS commands.')
        from autotqft.execution import local
        self.pool.resolve(strict=True)
        job = local.submit(self.pool, name,
            command,
            cwd=self.workspace, memory_bytes=memory_bytes, threads=threads, env=env)
        return self.job(job.name)

    def job(self, name=None, stop=False, destination=None):
        if destination is not None and (stop or name is None):
            raise ValueError('Select one original job to adjust, separately from stopping it.')
        if self.pbs is not None:
            return self.pbs_job(name, stop=stop, destination=destination)
        if destination is not None:
            raise ValueError('Destination adjustment applies to PBS commands.')
        from autotqft.execution import local
        self.pool.resolve(strict=True)
        if name is None:
            if stop:
                raise ValueError('Select a job before requesting termination.')
            jobs = []
            for request in sorted((self.pool / 'jobs').glob('*/request.json')):
                value = json.loads(request.read_bytes())
                if Path(value['cwd']).resolve() == self.workspace:
                    jobs.append(self.job(request.parent.name))
            return {'jobs': jobs}
        if not isinstance(name, str) or name in {'', '.', '..'} or Path(name).name != name:
            raise ValueError('Use the original single job name.')
        job = self.pool / 'jobs' / name
        # C remains the sole owner of execution state and admission. Only this
        # workspace's jobs may be observed or stopped through this host grant.
        request = json.loads((job / 'request.json').read_text())
        if Path(request['cwd']).resolve() != self.workspace:
            raise ValueError('Job belongs to another research workspace.')
        if stop:
            local.stop(job)
        facts = local.inspect(job)
        request = facts.pop('request')
        facts['requirements'] = {key: request[key] for key in ('memory_bytes', 'threads')}
        facts['script'] = request['command'][-1]
        output = job / 'output.log'
        if output.exists():
            with output.open('rb') as stream:
                stream.seek(max(0, output.stat().st_size-16000))
                facts['output_tail'] = stream.read(16000).decode('utf-8', errors='replace')
        return facts

    def site(self, destination=None):
        """Discover authorized hosts or inspect one; never choose or submit work."""
        if self.pbs is None:
            return {'backend': 'local', 'destinations': [],
                    'message': 'This research uses the local execution pool.'}
        if destination is None:
            return {'backend': 'pbs', 'destinations': list(self.pbs_hosts), 'default': 'default'}
        from autotqft.execution import pbs
        cluster = self.pbs_cluster(destination)
        try:
            facts = pbs.observe(cluster)
        except (OSError, subprocess.SubprocessError) as error:
            facts = {'status': 'observation_unavailable', 'control_operation': 'site',
                     'control_error': pbs.control_error(error)}
        result = {'destination': destination, **facts,
                  'physical_occupancy': {'status': 'unknown',
                     'message': 'PBS observations alone do not show non-PBS computations.'}}
        if cluster.memory_reservation_bytes is not None:
            result['memory_reservation_bytes'] = cluster.memory_reservation_bytes
        if self.pbs_observer is not None:
            # The operator owns this short read-only probe, including any site
            # access restrictions. The agent cannot supply a control command.
            try:
                probe = operator_path(self.pbs_observer, self.workspace)
                observed = subprocess.run([str(probe), cluster.compute_host],
                                          capture_output=True, text=True, timeout=30)
                result['physical_occupancy'] = {
                    'observed_at': time.time(), 'exit_code': observed.returncode,
                    'stdout': observed.stdout[-16000:], 'stderr': observed.stderr[-4000:]}
            except (OSError, subprocess.SubprocessError) as error:
                result['physical_occupancy'] = {'status': 'observation_unavailable',
                                              'control_error': pbs.control_error(error)}
        return result

    def pbs_cluster(self, destination=None):
        from autotqft.execution import pbs
        key = 'default' if destination is None else destination
        if not isinstance(key, str) or key not in self.pbs_hosts:
            raise ValueError('Select a destination returned by site(); other hosts are not authorized.')
        return pbs.Cluster(**dict(self.pbs, compute_host=self.pbs_hosts[key]))

    def pbs_job(self, name, *, stop=False, destination=None):
        """Use C's original job directory, not a second host job registry.

        The controller and compute allocation must see the same shared paths.
        Failed control calls preserve the original name for later inspection;
        they do not authorize a replacement command or a scientific verdict.
        """
        from autotqft.execution import pbs
        cluster = self.pbs_cluster(destination)
        if name is None:
            if stop:
                raise ValueError('Select a job before requesting termination.')
            jobs = []
            for path in sorted(self.pool.glob('*/request.json')):
                request = json.loads(path.read_bytes())
                if Path(request['cwd']).resolve() == self.workspace:
                    jobs.append(self.pbs_job(path.parent.name))
            return {'jobs': jobs}
        if not isinstance(name, str) or name in {'', '.', '..'} or Path(name).name != name:
            raise ValueError('Use the original single job name.')
        job = self.pool / name
        if not job.exists():
            raise FileNotFoundError('No original PBS submission with this name.')
        operation = 'inspect'
        try:
            request_file = job / 'request.json'
            if not request_file.exists():
                return {'name': name, 'status': 'submission_unknown',
                        'message': 'Original submission is incomplete. Inspect it; do not replace it.'}
            request = json.loads(request_file.read_bytes())
            if Path(request['cwd']).resolve() != self.workspace:
                raise ValueError('Job belongs to another research workspace.')
            if stop:
                operation = 'stop'
                pbs.stop(cluster, str(job))
            if destination is not None:
                operation = 'adjust'
                facts = pbs.retarget(cluster, str(job))
            else:
                operation = 'inspect'
                facts = pbs.inspect(cluster, str(job))
        except (OSError, subprocess.SubprocessError) as error:
            return control_unavailable(name, operation, error)
        request = facts['request']
        result = {key: facts[key] for key in ('status', 'native_state', 'exit_code', 'stop_requested') if key in facts}
        result.update(name=name, script=request['command'][-1],
                      requirements={k: request[k] for k in ('memory_bytes', 'threads', 'walltime_seconds')})
        result['reservation'] = {'memory_bytes': request.get('memory_reservation_bytes', request['memory_bytes'])}
        result['submitted_destination'] = next((key for key, host in self.pbs_hosts.items()
                                                if host.lower().split('.')[0]
                                                == request['compute_host'].lower().split('.')[0]), None)
        effective = facts.get('requested_host') or facts.get('execution', {}).get('hostname')
        result['destination'] = next((key for key, host in self.pbs_hosts.items()
                                      if effective and host.lower().split('.')[0]
                                      == effective.lower().split('.')[0]), None)
        for key in ('comment', 'queued_at', 'hold_types', 'queue', 'execution_host',
                    'execution_vnode', 'started_at', 'adjustment_error',
                    'control_operation', 'control_error', 'submission_diagnostic', 'message'):
            if facts.get(key) is not None:
                result[key] = facts[key]
        for key in ('resources', 'usage'):
            if key in facts:
                result[key] = facts[key]
        if 'execution' in facts:
            result['assigned_host_confirmed'] = True
        if 'command_exit' in facts:
            result['command_exit'] = {k: facts['command_exit'][k]
                                      for k in ('exit_code', 'started_at', 'finished_at')
                                      if k in facts['command_exit']}
        # Necessary operational diagnostics are private runtime observations.
        # Authentication, transport configuration and unrelated jobs stay out.
        output = job / 'output.log'
        if output.exists():
            with output.open('rb') as stream:
                stream.seek(max(0, output.stat().st_size - 16000))
                result['output_tail'] = stream.read(16000).decode('utf-8', errors='replace')
        return result

    def usage(self):
        """Observe original command costs; never authorize, stop or judge work.

        Recompute from retained job identities instead of incrementing a second
        ledger. Queue/access time and requested walltime are not running cost.
        Missing or unfinished observations make the total explicitly partial.
        """
        try:
            self.pool.resolve(strict=True)
            facts = self.job()['jobs']
        except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
            return {'status': 'unavailable', 'error_type': type(error).__name__,
                    'message': 'Computation use could not be observed; do not treat it as zero.'}
        records, incomplete = [], []
        for fact in facts:
            measured = fact.get('usage', {})
            exit_record = fact.get('command_exit', {})
            terminal = (bool(exit_record) or fact.get('status') in {'completed', 'failed', 'stopped'})
            elapsed_complete = terminal
            elapsed = nonnegative_number(measured.get('elapsed_seconds'))
            scope = 'Local foreground-command monotonic elapsed time.'
            if self.pbs is not None:
                elapsed = duration_seconds(measured.get('walltime'))
                scope = 'Observed native PBS running walltime; excludes queue time.'
                elapsed_complete = fact.get('native_state') in {'F', 'X'}
                if elapsed is None or not elapsed_complete:
                    # A retained exit does not finalize a live scheduler counter.
                    start = nonnegative_number(exit_record.get('started_at'))
                    end = nonnegative_number(exit_record.get('finished_at'))
                    duration = nonnegative_number(end-start) if start is not None and end is not None else None
                    if duration is not None:
                        elapsed, elapsed_complete = duration, True
                        scope = 'Retained command timestamps, one-second resolution; not measured CPU use.'
            threads = nonnegative_number(fact.get('requirements', {}).get('threads'))
            scheduler_cpu = duration_seconds(measured.get('cput')) if self.pbs is not None else None
            # Native session accounting can omit the confined payload (#246).
            # Keep that report distinct from qualified command CPU measurement.
            cpu = None
            if self.pbs is None:
                parts = [nonnegative_number(measured.get(k)) for k in ('user_cpu_seconds', 'system_cpu_seconds')]
                if all(value is not None for value in parts): cpu = sum(parts)
            records.append({'name': fact.get('name', Path(fact.get('job', '')).name),
                'status': fact.get('status'), 'command_finished': terminal,
                'elapsed_seconds': elapsed, 'elapsed_scope': scope,
                'declared_threads': threads,
                'cpu_slot_seconds': None if elapsed is None or threads is None else elapsed*threads,
                'measured_cpu_seconds': cpu,
                'scheduler_cpu_seconds': scheduler_cpu,
                'cpu_measurement_scope': (
                    'Native PBS accounting is unqualified for whole-command CPU coverage; '
                    'scheduler_cpu_seconds may omit the confined payload and must not calibrate its cost.'
                    if self.pbs is not None else 'Local executor user and system CPU accounting.')})
            if elapsed is None or threads is None or not terminal or not elapsed_complete:
                incomplete.append(records[-1]['name'])
        return {'status': 'partial' if incomplete else 'complete',
                'workspace': str(self.workspace), 'execution_root': str(self.pool),
                'jobs': records, 'incomplete_jobs': incomplete,
                'known_cpu_slot_seconds': sum(row['cpu_slot_seconds'] for row in records
                                             if row['cpu_slot_seconds'] is not None),
                'scope': 'Observation of currently retained workspace jobs, not a lifetime total, scientific outcome or expenditure limit. '
                         'Completeness concerns retained CPU-slot observations, not payload CPU or RSS coverage. '
                         'Retain this observation before retiring job records. '
                         'Repeated observations replace the same job observation; do not add their totals.'}

    def pause(self, reason, review_after_seconds=None):
        """Return control without delivering science or changing any command."""
        return pause(reason, review_after_seconds, default_seconds=self.review_seconds)

    def finish(self, report, files=()):
        def text_reference(path):
            # Every delivery route needs valid text, not just matching bytes.
            # Bind and decode the same bounded stream without rewriting it.
            digest = hashlib.sha256()
            decoder = codecs.getincrementaldecoder('utf-8')()
            size = 0
            with path.open('rb') as stream:
                while raw := stream.read(64000):
                    decoder.decode(raw)
                    digest.update(raw)
                    size += len(raw)
            decoder.decode(b'', final=True)
            return {'file': str(path), 'sha256': digest.hexdigest(), 'byte_count': size}

        source = self.path(report)
        if self.workspace not in source.parents or not source.is_file():
            raise ValueError('Deliver a report in the research workspace.')
        report_ref = text_reference(source)
        result = {'file': report_ref['file'], 'sha256': report_ref['sha256'], 'bytes': report_ref['byte_count'],
                  'workspace': str(self.workspace)}
        records = {}
        for name in files:
            path = self.path(name)
            if (not isinstance(name, str) or Path(name).is_absolute() or '..' in Path(name).parts
                    or self.workspace not in path.parents
                    or path.suffix.lower() not in {'.json', '.md', '.txt', '.csv', '.py'}):
                raise ValueError('Select completed text records in this workspace; state arrays stay with their owner.')
            records[name] = report_ref if path == source else text_reference(path)
        if records:
            result['files'] = records
        return result


def nonnegative_number(value):
    return value if (type(value) in (int, float) and math.isfinite(value) and value >= 0) else None


def duration_seconds(value):
    """Native PBS durations have hours (possibly above 23), minutes, seconds."""
    if not isinstance(value, str) or not re.fullmatch(r'\d+:[0-5]\d:[0-5]\d', value):
        return None
    hours, minutes, seconds = map(int, value.split(':'))
    return hours*3600 + minutes*60 + seconds


def pause(reason, review_after_seconds=None, *, default_seconds=300):
    """A host handoff needs no remote files, scheduler or computation."""
    delay = default_seconds if review_after_seconds is None else review_after_seconds
    if (not isinstance(reason, str) or not reason.strip() or isinstance(delay, bool)
            or not isinstance(delay, (int, float)) or not math.isfinite(delay) or delay <= 0):
        raise ValueError('Supply a reason/next action and a finite positive review interval.')
    return {'reason': reason, 'review_at': time.time() + delay}


def control_unavailable(name, operation, error):
    """A control failure leaves the original execution identity intact."""
    from autotqft.execution import pbs
    return {'name': name, 'status': 'observation_unavailable',
            'control_operation': operation, 'control_error': pbs.control_error(error),
            'message': 'Inspect the native diagnostic and original job; resolve configuration or access '
                       'as needed. An uncertain submission must not be repeated under a new name.'}


def remote_call(config, operation, arguments):
    """Call an operator-selected remote file owner; receive only final text.

    The fixed control command speaks this module's ordinary JSON stdin/stdout
    interface. It may use SSH, but contains no scientific scheduling logic.
    The operator's transport owns connection/liveness limits. PBS queries and
    occupancy probes own their individual deadlines. A whole-owner deadline
    cannot bound their composition without cutting off recovery or job listings.
    Remote grants and confinement remain with that file owner. The local
    workspace holds selected completed text, never a mirrored state workspace.
    """
    if operation == 'pause':
        return pause(**arguments, default_seconds=config.get('review_interval_seconds', 300))
    remote = config['remote']
    command = remote['command']
    if (not isinstance(command, list) or not command
            or any(not isinstance(x, str) or not x or '\0' in x for x in command)
            or not Path(command[0]).is_absolute()):
        raise ValueError('Select an absolute operator control command and literal arguments.')

    def call(verb, args):
        process = subprocess.run(command, input=json.dumps({'operation': verb, 'arguments': args}),
                                 text=True, capture_output=True)
        try:
            value = json.loads(process.stdout)
        except json.JSONDecodeError:
            if not process.returncode:
                raise
            detail = process.stderr[-4000:].strip()
            raise RemoteControlUnavailable(f'Remote file control unavailable (exit {process.returncode}). '
                               + (f'Native diagnostic: {detail}\n' if detail else '')
                               + 'Resolve control access and inspect the original job; '
                               'an uncertain submission must not be repeated.') from None
        if process.returncode or 'error' in value:
            raise RuntimeError(value.get('error', process.stderr or 'Remote file control failed.'))
        return value['result']

    result = call(operation, arguments)
    if operation != 'finish':
        return result
    workspace = Path(config['workspace']).resolve(strict=True)
    # Only the remote owner can resolve its workspace aliases. Its admitted
    # references and root use the same canonical namespace; local path rules
    # must not reinterpret the operator's remote spelling.
    remote_workspace = PurePosixPath(result['workspace'])

    def receive(reference):
        # Resolve the source identity before deriving a local relative path.
        relative = PurePosixPath(reference['file']).relative_to(remote_workspace)
        if not relative.parts or '..' in relative.parts:
            raise ValueError('Delivered text must belong to the selected remote workspace.')
        target = (workspace / str(relative)).resolve()
        if not target.is_relative_to(workspace):
            raise ValueError('Received text must stay in its local receiving directory.')
        target.parent.mkdir(parents=True, exist_ok=True)
        expected_size = reference.get('byte_count', reference.get('bytes'))
        received = {'file': str(target), 'sha256': reference['sha256'], 'byte_count': expected_size}
        def already_received():
            # The owner's fresh binding and actual local bytes suffice. Do not
            # transfer an already received prefix again after a later failure.
            try:
                with target.open('rb') as saved:
                    current = hashlib.file_digest(saved, 'sha256').hexdigest()
                    actual_size = os.fstat(saved.fileno()).st_size
            except FileNotFoundError:
                return False
            if current != reference['sha256'] or actual_size != expected_size:
                raise ValueError('Preserve the earlier received scientific text; use a new destination.')
            return True

        if already_received():
            return received
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as output:
                temporary = Path(output.name)
                digest = hashlib.sha256()
                offset = 0
                while True:
                    page = call('read', {'path': reference['file'], 'offset': offset, 'length': 64000})
                    raw = page['text'].encode('utf-8')
                    output.write(raw); digest.update(raw)
                    offset += len(raw)
                    if page['next_offset'] is None:
                        break
                    if page['next_offset'] != offset or not raw:
                        raise ValueError('Remote text pagination changed its byte positions.')
                if digest.hexdigest() != reference['sha256'] or offset != expected_size:
                    raise ValueError('Remote scientific text changed during receiving.')
            # Exclusive publication cannot replace an earlier record, including
            # one created by another caller during this transfer.
            try:
                os.link(temporary, target)
            except FileExistsError:
                if not already_received():
                    raise
            return received
        finally:
            if temporary is not None:
                try:
                    temporary.unlink(missing_ok=True)
                except OSError as error:
                    # Cleanup cannot revoke checked text or hide a binding error.
                    try:
                        print(f'Received text staging cleanup failed (errno {error.errno}).', file=sys.stderr)
                    except OSError:
                        pass

    report = receive(result)
    records = {name: receive(ref) for name, ref in result.get('files', {}).items()}
    return {'file': report['file'], 'sha256': report['sha256'], 'bytes': report['byte_count'],
            'files': records, 'remote_originals': result}


def operator_path(path, workspace):
    """Resolve operator authority outside mutable research paths and aliases."""
    path = Path(path).absolute()
    resolved = path.resolve(strict=True)
    # Check both the target and the entries used to find it. A symlink inside
    # research can redirect a later call even if its current target is outside.
    pending, checked = [path, resolved], set()
    for entry in pending:
        if entry in checked:
            continue
        checked.add(entry)
        # Resolve its directory without following the entry itself: both a
        # replaceable link and its target matter, including paths using '..'.
        located = entry.parent.resolve(strict=True) / entry.name
        if located.is_relative_to(workspace):
            raise ValueError('Operator configuration must be separate from the writable research workspace.')
        pending.extend(entry.parents)
        if entry.is_symlink():
            pending.append(entry.parent / entry.readlink())
    return resolved


def read_config(path):
    """Operator authority must not be replaceable from the writable workspace."""
    config = json.loads(Path(path).read_text())
    workspace = Path(config['workspace']).resolve(strict=True)
    operator_path(path, workspace)
    return config


def main():
    # The host passes a clean environment. Never inherit its credentials into C.
    request = json.load(sys.stdin)
    config = read_config(sys.argv[1])
    operation = request['operation']
    if operation not in {'read', 'write', 'run', 'job', 'site', 'usage', 'pause', 'finish'}:
        raise ValueError('Unknown file research operation.')
    if config.get('remote') is not None:
        return remote_call(config, operation, request['arguments'])
    files = Files(config)
    return getattr(files, operation)(**request['arguments'])


if __name__ == '__main__':
    try:
        print(json.dumps({'result': main()}))
    except (ValueError, OSError, RuntimeError, KeyError, subprocess.TimeoutExpired) as error:
        print(json.dumps({'error': str(error),
                          **({'remote_control_unavailable': True}
                             if isinstance(error, RemoteControlUnavailable) else {})}))
        sys.exit(1)
