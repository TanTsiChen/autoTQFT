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

def command_deadline(allocation, supplied=None):
    from autotqft.execution.grants import submission_deadline, time_allocation
    supplied = submission_deadline(supplied)
    selected = time_allocation(allocation)
    deadlines = ([selected['deadline']] if selected is not None else [])
    if supplied is not None:
        deadlines.append(supplied)
    return min(deadlines) if deadlines else None


def expired_submission(name, error):
    return {'name': name, 'status': 'allocation_expired', 'submit_before': error.deadline,
            'message': str(error)}


class RemoteControlUnavailable(RuntimeError):
    """No complete reply from the file owner; remote effects remain unknown."""


class FileGrants:
    """File access and command confinement, independent of an execution pool.

    Files adds local/PBS job operations. Other host-owned file consumers use
    this same namespace builder without acquiring submission configuration.
    """
    def __init__(self, config):
        self.workspace = Path(config['workspace']).resolve(strict=True)
        # Grants are locations, not lifetime dependencies of every tool call.
        # Reads check the requested original; execution checks its pool/runtime.
        self.reads = [Path(p).resolve() for p in config['read_paths']]
        self.python = Path(config['python']).absolute()
        # Bind the operator's launcher before C or DSH changes cwd. A missing
        # selection stays absent; execution may not discover a workspace copy.
        launcher = config.get('bubblewrap', 'bwrap')
        if launcher is not None and not os.path.dirname(launcher):
            launcher = shutil.which(launcher)
        self.bubblewrap = None if launcher is None else str(Path(launcher).resolve())
        self.runtime = [Path(p).resolve() for p in config['runtime_paths']]
        if any(p == self.workspace or p in self.workspace.parents or self.workspace in p.parents
               for p in [*self.reads, *self.runtime]):
            raise ValueError('Research workspace must be separate from inputs and runtime.')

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

    def read_pages(self, pages):
        """Bounded machine transfer; interactive reads keep their own page limit.

        Return at most one MiB of text (plus a final UTF-8 code point), across
        up to 64 requested files. No archive, persistent cursor or new grant is
        created. The receiver checks the completed files against their original
        delivery bindings; an interrupted call can be repeated as an ordinary
        read without repeating any scientific work.
        """
        if not isinstance(pages, list) or not 1 <= len(pages) <= 64:
            raise ValueError('Request 1..64 text pages per transfer.')
        remaining, result = 1024**2, []
        for request in pages:
            if not isinstance(request, dict) or set(request) != {'path', 'offset'}:
                raise ValueError('A transfer page requires its path and byte offset.')
            offset, parts = request['offset'], []
            while remaining > 0:
                page = self.read(request['path'], offset=offset, length=min(64000, remaining))
                if 'text' not in page:
                    raise ValueError('Transfer selected text files, not directories.')
                parts.append(page['text'])
                remaining -= len(page['text'].encode('utf-8'))
                offset = page['next_offset']
                if offset is None:
                    break
            result.append({**request, 'text': ''.join(parts), 'next_offset': offset})
            if remaining <= 0:
                break
        return {'pages': result}

    def command_reads(self, paths):
        """Return authorized data and the entries needed to traverse its selected names."""
        if paths is None:
            return self.reads, {}, set()
        if not isinstance(paths, (list, tuple)) or any(not isinstance(p, str) for p in paths):
            raise ValueError('Command read_paths must be a list of granted file or directory paths.')
        selected = []
        aliases = {}
        traversed = set()
        for name in paths:
            requested = self.workspace / name
            path = requested.resolve()
            if not any(path == grant or grant in path.parents for grant in self.reads):
                raise PermissionError('Select command inputs within the role read-only grants.')
            selected.append(path)
            # The canonical target supplies the data. Trace pathname entries
            # separately, including link targets: links supplied by a mounted
            # directory/workspace retain their original intermediate names.
            pending = [requested]
            while pending:
                trace = pending.pop()
                for entry in reversed([trace, *trace.parents]):
                    if entry.is_symlink():
                        alias = entry.parent.resolve()/entry.name
                        if alias not in aliases:
                            target = os.readlink(entry)
                            aliases[alias] = target
                            pending.append(entry.parent/target)
                    elif entry.is_dir():
                        # Existing directories before '..' are needed even
                        # when they are not ancestors of the final data path.
                        traversed.add(entry.resolve())
        return list(dict.fromkeys(selected)), aliases, traversed

    def profile(self, reads=None):
        """Read confinement is a host responsibility, independent of C and ED.

        Runtime paths are explicit local grants, not a whole checkout or home.
        Granted runtimes and workspace programs may create children. Every
        descendant inherits the same file and network confinement.
        There is no sampled memory kill or inference-linked process lifetime.
        """
        if sys.platform != 'darwin' or not Path('/usr/bin/sandbox-exec').is_file():
            raise RuntimeError('This host needs a qualified read-confined execution backend.')
        quote = lambda p: json.dumps(str(p), ensure_ascii=False)
        roots = [self.workspace, *(self.reads if reads is None else reads), *self.runtime,
                 Path('/System/Library'), Path('/usr/lib'), Path('/private/var/db/dyld')]
        grants = ' '.join(('(subpath ' if p.is_dir() else '(literal ') + quote(p)+')' for p in roots)
        executables = ' '.join(('(subpath ' if p.is_dir() else '(literal ') + quote(p)+')'
                               for p in [self.workspace, *self.runtime, self.python.resolve()])
        return ('(version 1)\n(deny default)\n'
                '(allow process-fork)\n'
                '(allow signal (target self) (target children))\n'
                '(allow process-exec '+executables+')\n'
                '(allow file-read* (literal "/") '+grants+')\n'
                '(allow file-read-metadata)\n(allow sysctl-read)\n'
                '(allow mach-lookup (global-name "com.apple.system.logger"))\n'
                '(allow file-read* file-write* (literal "/dev/null") (literal "/dev/urandom"))\n'
                '(allow file-write* (subpath '+quote(self.workspace)+'))\n')

    def command(self, source, env, read_paths=None):
        """Confinement belongs to the host, not to either command backend.

        PBS deployments share these exact paths with the controller. Linux
        requires site-qualified bubblewrap/user namespaces; never fall back to
        unconfined execution. Child runtimes remain inside the same file/network
        namespace, allowing a theory script to invoke its granted verifier.
        """
        reads, aliases, traversed = self.command_reads(read_paths)
        if sys.platform == 'linux':
            if getattr(self, 'pbs', None) is None:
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
            roots = [*reads, *self.runtime, self.python, self.python.resolve()]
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
            for directory in sorted(traversed):
                # Bind destinations already supply their ancestors and the
                # contents of selected directories. Other traversal entries
                # are empty namespace directories, never additional mounts.
                if not any(directory == root or directory in root.parents or
                           root.is_dir() and root in directory.parents
                           for root in [self.workspace, *roots]):
                    command += ['--dir', str(directory)]
            for alias, target in aliases.items():
                # Mounted directories and the workspace retain their own
                # links. Otherwise recreate only the captured link entries;
                # their parents' contents acquire no additional read grant.
                if alias in roots or any(parent in alias.parents for parent in [self.workspace, *directories]):
                    continue
                command += ['--symlink', target, str(alias)]
            command += ['--bind', str(self.workspace), str(self.workspace), '--chdir', str(self.workspace)]
            for key, value in env.items():
                if key not in THREAD_ENV:
                    command += ['--setenv', key, value]
            # C sets the current thread request at actual startup. Forward only
            # those named values after clearing the sandbox environment, rather
            # than freezing mutable requirements into the command's identity.
            # Paths and operator values remain literal argv, never shell code.
            forward = ' '.join(f'--setenv {key} "${{{key}}}"' for key in THREAD_ENV)
            return _confinement_command(['/bin/sh', '-c',
                    'confinement=$1; shift; exec "$confinement" --clearenv '+forward+' "$@"',
                    'research-confinement', *command, '--', str(self.python), '-B', str(source)],
                    self.workspace)
        return ['/usr/bin/sandbox-exec', '-p', self.profile(reads), str(self.python), '-B', str(source)]


class Files(FileGrants):
    def __init__(self, config):
        from autotqft.execution.grants import time_allocation
        from autotqft.execution import investment
        self.time_allocation = time_allocation(config.get('time_allocation'))
        super().__init__(config)
        self.pbs = config.get('pbs')
        if self.pbs is not None and 'pool' in config:
            raise ValueError('Select either a local pool or an explicit PBS profile.')
        self.pool = Path(config['pool'] if self.pbs is None else self.pbs['work_root']).resolve()
        # This local canonical path checks grant separation. PBS job identities
        # use the configured owner-side root, including its unresolved aliases.
        # All destinations share this file owner, runtime and PBS control site.
        # C owns observation and placement for direct and hosted callers alike.
        destinations = config.get('pbs_destinations', {})
        if self.pbs is None and (destinations or config.get('pbs_observer')):
            raise ValueError('PBS destinations require a selected PBS profile.')
        if self.pbs is not None:
            if (not isinstance(destinations, dict) or 'default' in destinations or
                    any(not isinstance(k, str) or not re.fullmatch(r'[A-Za-z][A-Za-z0-9_-]*', k)
                        or not isinstance(v, dict)
                        for k, v in destinations.items())):
                raise ValueError('Use named authorized PBS hosts; default is the selected profile.')
            # Read legacy host grants for original-job access. A legacy text
            # probe cannot qualify a fresh submission; the common profile now
            # owns structured, compute-origin observations.
            if destinations:
                if set(destinations) & set(self.pbs.get('destinations', {})):
                    raise ValueError('Declare each destination once in the common PBS profile.')
                self.pbs = dict(self.pbs, destinations={**self.pbs.get('destinations', {}), **destinations})
            cluster = self.pbs_cluster()
            self.pbs_hosts = {key: node['compute_host'].lower().split('.')[0]
                              for key, node in cluster.destinations.items()}
            for node in cluster.destinations.values():
                if node.get('observer'):
                    # C accepts one observer program with no configured operands.
                    # Check every alias/ancestor and pin the canonical program
                    # into both observation and retained startup. Missing retired
                    # observers must not prevent reading or reusing originals.
                    path = operator_path(node['observer'][0], self.workspace, strict=False)
                    node['observer'] = [str(path)]
            self.pbs = dict(self.pbs, destinations=cluster.destinations)
        self.environment = dict(config.get('environment', {}))
        investment.require_private(config.get('investment'), workspace=self.workspace,
                                   reads=self.reads, runtime=self.runtime)
        self.investment = investment.selection(config.get('investment'))
        self.review_seconds = config.get('review_interval_seconds', 300)
        if any(p == self.workspace or p in self.workspace.parents or self.workspace in p.parents
               for p in [self.pool]):
            raise ValueError('Research workspace must be separate from inputs, runtime and execution pool.')

    def _original(self, name, *, submitting=False):
        """Resolve a workspace label or a returned original execution name.

        C's names remain global to one pool. A deterministic workspace/name
        identity needs no registry and survives new invocations and aliases.
        Existing unqualified originals retain their identities and ownership.
        """
        if (not isinstance(name, str) or name in {'', '.', '..'} or '\0' in name
                or Path(name).name != name):
            raise ValueError('Use a single job name.')
        identity = 'r' + hashlib.sha256(json.dumps([str(self.workspace), name]).encode()).hexdigest()[:63]
        if self.pbs is not None:
            from autotqft.execution import pbs
            cluster = self.pbs_cluster()
            directories = [str(PurePosixPath(cluster.work_root) / key) for key in (identity, name)]
            originals = pbs.requests(cluster, directories, allow_missing=True)
        else:
            from autotqft.execution import local
            root = self.pool.resolve(strict=True) / 'jobs'
            directories = [str(root / key) for key in (identity, name)]
            originals = (dict(directory=directory, request=request)
                         if (request := local.request(self.pool, Path(directory).name)) is not None
                         else dict(directory=directory, status='absent')
                         for directory in directories)
        for original in originals:
            if original.get('status') == 'absent':
                continue
            if 'request' not in original:
                return original  # Unknown ownership is not permission to submit.
            if Path(original['request']['cwd']).resolve() == self.workspace:
                return original
            if not submitting or original['directory'] == directories[0]:
                raise ValueError('Job belongs to another research workspace.')
        return dict(directory=directories[0], status='absent')

    def run(self, name, script, memory_bytes, threads, destination=None, eligible_destinations=None,
            sharing=None, walltime_seconds=None, read_paths=None, submit_before=None, original_only=False):
        from autotqft.execution.grants import AdmissionExpired
        from autotqft.execution.investment import admit, InvestmentRequired, InvestmentUnavailable
        if type(original_only) is not bool:
            raise ValueError('Original-only receiving must be a boolean.')
        deadline = command_deadline(self.time_allocation, submit_before)
        admission = {} if deadline is None else {'submit_before': deadline}
        if self.pbs is None and walltime_seconds is not None:
            raise ValueError('walltime_seconds applies to PBS commands; the local executor does not enforce it.')
        source = self.path(script)
        if self.workspace not in source.parents or not source.is_file():
            raise ValueError('Submit a Python script in the research workspace.')
        scratch = self.workspace / '.tmp'
        env = {**self.environment, 'HOME': str(scratch), 'TMPDIR': str(scratch),
               'PYTHONDONTWRITEBYTECODE': '1', 'PYTHONUNBUFFERED': '1'}
        command = self.command(source, env, read_paths)
        scratch.mkdir(exist_ok=True)
        if self.pbs is not None:
            from autotqft.execution import pbs
            cluster = self.pbs_cluster()
            eligible = self.pbs_hosts if eligible_destinations is None else eligible_destinations
            if eligible_destinations is not None and (
                    not isinstance(eligible, (list, tuple)) or not eligible or
                    any(not isinstance(key, str) or key not in self.pbs_hosts for key in eligible)):
                raise ValueError('Use a nonempty list of authorized PBS destinations for this command.')
            # The caller knows where its exact inputs and runtime are available.
            # Narrow the existing original-job authorization, including later
            # qalter and launch checks; do not introduce another placement owner.
            try:
                original = self._original(name, submitting=True)
                if original.get('status') == 'observation_unavailable':
                    # No original identity was established. Retrying this reply
                    # must resolve the caller's label, not hash a derived name again.
                    return dict(self.pbs_job_view(original), name=name)
                execution_name = PurePosixPath(original['directory']).name
                if original_only and 'request' not in original:
                    raise InvestmentRequired()
                with admit(self.investment, self.workspace, original='request' in original):
                    pbs.submit(cluster, execution_name, command, cwd=str(self.workspace),
                               memory_bytes=memory_bytes, threads=threads, env=env,
                               walltime_seconds=walltime_seconds,
                               compute_hosts=[self.pbs_hosts[key] for key in eligible],
                               destination=destination, sharing=sharing, **admission)
            except InvestmentRequired as error:
                return {'name': name, 'status': 'investment_required', 'message': str(error)}
            except InvestmentUnavailable as error:
                return control_unavailable(name, 'investment', error)
            except AdmissionExpired as error:
                return expired_submission(name, error)
            except pbs.PlacementUnavailable as error:
                return dict(name=name, status='not_submitted', placement=error.facts,
                            message='No destination currently qualifies; a new attempt will observe again.')
            except (OSError, subprocess.SubprocessError) as error:
                return control_unavailable(name, 'submit', error)
            return self.pbs_job(execution_name)
        if destination is not None or eligible_destinations is not None or sharing is not None:
            raise ValueError('Destination selection applies to PBS commands.')
        from autotqft.execution import local
        self.pool.resolve(strict=True)
        original = self._original(name, submitting=True)
        try:
            if original_only and 'request' not in original:
                raise InvestmentRequired()
            with admit(self.investment, self.workspace, original='request' in original):
                job = local.submit(self.pool, Path(original['directory']).name,
                    command,
                    cwd=self.workspace, memory_bytes=memory_bytes, threads=threads, env=env, **admission)
        except InvestmentRequired as error:
            return {'name': name, 'status': 'investment_required', 'message': str(error)}
        except InvestmentUnavailable as error:
            return control_unavailable(name, 'investment', error)
        except AdmissionExpired as error:
            return expired_submission(name, error)
        return self._local_job(job.name)

    def job(self, name=None, stop=False, destination=None, details=None, names=None):
        """Fresh observations; discovery is compact, named inspection is detailed."""
        if details is not None and type(details) is not bool:
            raise ValueError('Job details must be a boolean.')
        if details is False and (stop or destination is not None):
            raise ValueError('Use detailed inspection when stopping or adjusting an original job.')
        detailed = name is not None if details is None else details

        def summary(facts):
            # Drop only known descriptive detail, never an allowlist of states
            # or diagnostics. New execution diagnostics remain visible. C owns
            # the fresh observation; no cached status or second registry here.
            row = {key: value for key, value in facts.items() if key not in
                   {'requirements', 'reservation', 'eligible_destinations',
                    'submitted_destination', 'output_tail', 'process_usage'}}
            if row.get('startup', {}).get('status') == 'available':
                row.pop('startup')
            return row

        if names is not None:
            if name is not None or stop or destination is not None:
                raise ValueError('Selected original lists allow read-only observation only.')
            if (not isinstance(names, list) or not names or any(not isinstance(n, str) or
                    n in {'', '.', '..'} or '/' in n or '\0' in n for n in names)):
                raise ValueError('Select a nonempty list of original execution names.')
            names = list(dict.fromkeys(names))
            if self.pbs is not None:
                result = self.pbs_job(None, names=names, include_output=False)
            else:
                result = {'jobs': []}
                for original in names:
                    try:
                        row = self._local_job(original, include_output=False, include_pool=False)
                        if not detailed:
                            row = summary(row)
                    except Exception as error:
                        # A failed read or authorization never exposes a partial
                        # original, and never discards other readable originals.
                        # Include unexpected reader/projection failures; control
                        # exits such as KeyboardInterrupt still propagate.
                        row = control_unavailable(original, 'inspect', error)
                        result['status'] = 'partial'
                    result['jobs'].append(row)
                return result
        else:
            result = self._job(name, stop=stop, destination=destination, include_output=detailed)
        if detailed:
            return result

        if 'jobs' in result:
            return {**result, 'jobs': [summary(row) for row in result['jobs']]}
        return summary(result)

    def _job(self, name=None, stop=False, destination=None, *, include_output=True):
        if destination is not None and (stop or name is None):
            raise ValueError('Select one original job to adjust, separately from stopping it.')
        if name is not None:
            try:
                original = self._original(name)
            except (OSError, subprocess.SubprocessError) as error:
                if self.pbs is None:
                    raise
                return control_unavailable(name, 'inspect', error)
            if original.get('status') == 'observation_unavailable':
                return dict(self.pbs_job_view(original), name=name)
            if original.get('status') == 'absent' and self.pbs is not None:
                # A prospective directory is not an established execution name.
                # Keep the native missing-original diagnostic and the retry label.
                return dict(self.pbs_job(PurePosixPath(original['directory']).name,
                                        stop=stop, destination=destination,
                                        include_output=include_output), name=name)
            name = PurePosixPath(original['directory']).name
        if self.pbs is not None:
            return self.pbs_job(name, stop=stop, destination=destination, include_output=include_output)
        if destination is not None:
            raise ValueError('Destination adjustment applies to PBS commands.')
        self.pool.resolve(strict=True)
        if name is None:
            if stop:
                raise ValueError('Select a job before requesting termination.')
            jobs = []
            for request in sorted((self.pool / 'jobs').glob('*/request.json')):
                value = json.loads(request.read_bytes())
                if Path(value['cwd']).resolve() == self.workspace:
                    jobs.append(self._local_job(request.parent.name, include_output=False))
            return {'jobs': jobs}
        return self._local_job(name, stop=stop, include_output=include_output)

    def _local_job(self, name, *, stop=False, include_output=True, include_pool=True):
        from autotqft.execution import local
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
        facts = local.inspect(job, include_pool=include_pool)
        request = facts.pop('request')
        facts['name'] = name
        facts['requirements'] = {key: request[key] for key in ('memory_bytes', 'threads')}
        facts['script'] = request['command'][-1]
        output = job / 'output.log'
        if include_output and output.exists():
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
            return {'backend': 'pbs', 'destinations': list(self.pbs_hosts)}
        from autotqft.execution import pbs
        if not isinstance(destination, str) or destination not in self.pbs_hosts:
            raise ValueError('Select a destination returned by site(); other hosts are not authorized.')
        observed = pbs.observe(self.pbs_cluster(), destinations=[destination])
        result = {'destination': destination,
                  'physical_occupancy': observed['destinations'][destination]}
        if 'native' in observed:
            result.update(observed['native'])
            physical_host = self.pbs_hosts[destination]
            result['vnodes'] = {key: row for key, row in result['vnodes'].items()
                if row.get('resources_available', {}).get('host', '').lower().split('.')[0] == physical_host}
        else:
            result.update(status='observation_unavailable', control_operation='site',
                          control_error=observed['native_error'])
        return result

    def pbs_cluster(self):
        from autotqft.execution import pbs
        return pbs.Cluster(**self.pbs)

    def pbs_job(self, name, *, stop=False, destination=None, include_output=True, names=None):
        """Use C's original job directory, not a second host job registry.

        The execution owner reads inventory, original requests and observations.
        This host authorizes workspace access using those requests; a stale
        local mount cannot establish absence or authorize a replacement.
        """
        from autotqft.execution import pbs
        cluster = self.pbs_cluster()
        if destination is not None and (not isinstance(destination, str) or destination not in self.pbs_hosts):
            raise ValueError('Select a destination returned by site(); other hosts are not authorized.')
        if name is None:
            if stop:
                raise ValueError('Select a job before requesting termination.')
            try:
                originals = pbs.requests(cluster, None if names is None else
                    [str(PurePosixPath(cluster.work_root) / n) for n in names])
                directories, incomplete, unreadable = [], False, []
                for original in originals:
                    request = original.get('request', {})
                    if not isinstance(request.get('cwd'), str):
                        incomplete = True
                        if names is not None:
                            unreadable.append(self.pbs_job_view(original))
                        continue
                    try:
                        if Path(request['cwd']).resolve() == self.workspace:
                            directories.append(original['directory'])
                        elif names is not None:
                            raise PermissionError('Job belongs to another research workspace.')
                    except (OSError, ValueError):
                        if names is not None:
                            raise
                        incomplete = True
                facts = pbs.inspect_many(cluster, directories, include_output=False)
            except (OSError, subprocess.SubprocessError, ValueError) as error:
                return dict(control_unavailable(None, 'inventory', error), jobs=[])
            result = {'jobs': [self.pbs_job_view(fact) for fact in facts] + unreadable}
            if incomplete:
                # An unreadable request cannot be attributed to this workspace.
                # Expose incompleteness without disclosing another owner's job.
                result.update(status='partial', inventory_complete=False,
                    message='Some original requests could not be authorized; this inventory is incomplete.')
            return result
        if not isinstance(name, str) or name in {'', '.', '..'} or Path(name).name != name:
            raise ValueError('Use the original single job name.')
        job = PurePosixPath(cluster.work_root) / name
        operation = 'inspect'
        try:
            original = pbs.requests(cluster, [str(job)])[0]
            if 'request' not in original:
                return self.pbs_job_view(original)
            request = original['request']
            if Path(request['cwd']).resolve() != self.workspace:
                raise ValueError('Job belongs to another research workspace.')
            if stop:
                operation = 'stop'
                pbs.stop(cluster, str(job))
            if destination is not None:
                operation = 'adjust'
                facts = pbs.retarget(cluster, str(job), destination=destination)
            else:
                operation = 'inspect'
                facts = pbs.inspect(cluster, str(job), include_output=include_output)
        except (OSError, subprocess.SubprocessError) as error:
            return control_unavailable(name, operation, error)
        return self.pbs_job_view(facts)

    def pbs_job_view(self, facts):
        """Expose the authorized original and execution facts without reinterpreting them."""
        job = Path(facts['directory'])
        if 'request' not in facts or facts.get('control_operation') == 'read_records':
            # Unreadable or malformed records have no command to project.
            # Expose the failure and cost without dereferencing invalid fields.
            return {'name': job.name, **{key: facts[key] for key in
                    ('status', 'control_operation', 'control_error', 'cost') if key in facts}}
        request = facts['request']
        if Path(request['cwd']).resolve() != self.workspace:
            raise ValueError('Job belongs to another research workspace.')
        result = {key: facts[key] for key in ('status', 'native_state', 'exit_code', 'stop_requested', 'cost') if key in facts}
        result.update(name=job.name, script=request['command'][-1],
                      requirements={k: request[k] for k in ('memory_bytes', 'threads', 'walltime_seconds')})
        result['reservation'] = {'memory_bytes': request.get('memory_reservation_bytes', request['memory_bytes'])}
        eligible = {host.lower().split('.')[0] for host in
                    request.get('compute_hosts', [request['compute_host']])}
        result['eligible_destinations'] = [key for key, host in self.pbs_hosts.items()
                                           if host.lower().split('.')[0] in eligible]
        result['submitted_destination'] = next((key for key, host in self.pbs_hosts.items()
                                                if host.lower().split('.')[0]
                                                == request['compute_host'].lower().split('.')[0]), None)
        effective = facts.get('requested_host') or facts.get('execution', {}).get('hostname')
        result['destination'] = next((key for key, host in self.pbs_hosts.items()
                                      if effective and host.lower().split('.')[0]
                                      == effective.lower().split('.')[0]), None)
        for key in ('comment', 'queued_at', 'hold_types', 'queue', 'execution_host',
                    'execution_vnode', 'started_at', 'adjustment_error',
                    'control_operation', 'control_error', 'submission_diagnostic', 'message',
                    'output_tail', 'output_error', 'startup', 'process_usage_error'):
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
        return result

    def usage(self):
        """Expose execution-owned costs for all retained jobs in this workspace."""
        from autotqft.execution import usage
        try:
            if self.pbs is None:
                self.pool.resolve(strict=True)
            inventory = self.job(details=True)
        except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
            return {'status': 'unavailable', 'error_type': type(error).__name__,
                    'message': 'Computation use could not be observed; do not treat it as zero.'}
        if inventory.get('status') == 'observation_unavailable':
            return {**inventory, 'status': 'unavailable'}
        result = dict(usage(inventory['jobs']), workspace=str(self.workspace),
                      execution_root=str(self.pool) if self.pbs is None else self.pbs['work_root'])
        if inventory.get('inventory_complete') is False:
            result.update(status='partial', inventory_complete=False, message=inventory['message'])
        return result

    def pause(self, reason, review_after_seconds=None, review_jobs=None):
        """Return control without delivering science or changing any command."""
        return pause(reason, review_after_seconds, review_jobs, default_seconds=self.review_seconds)

    def finish(self, report, files=()):
        def delivery_path(name, *, relative=False):
            if (not isinstance(name, str) or not name or relative and
                    (Path(name).is_absolute() or '..' in Path(name).parts)):
                raise ValueError(f'Cannot deliver {name!r}: select a workspace-relative text filename.')
            try:
                path = self.path(name)
            except (OSError, ValueError) as error:
                raise ValueError(f'Cannot deliver {name!r}: {error}') from error
            if self.workspace not in path.parents or not path.is_file():
                raise ValueError(f'Cannot deliver {name!r}: select a regular file in the research workspace.')
            return path

        def text_reference(path, name):
            # Every delivery route needs valid text, not just matching bytes.
            # Bind and decode the same bounded stream without rewriting it.
            digest = hashlib.sha256()
            decoder = codecs.getincrementaldecoder('utf-8')()
            size = 0
            try:
                with path.open('rb') as stream:
                    while raw := stream.read(64000):
                        decoder.decode(raw)
                        digest.update(raw)
                        size += len(raw)
                decoder.decode(b'', final=True)
            except UnicodeDecodeError as error:
                raise UnicodeDecodeError(error.encoding, error.object, error.start, error.end,
                    f'delivery entry {name!r} must be UTF-8 text: {error.reason}') from error
            return {'file': str(path), 'sha256': digest.hexdigest(), 'byte_count': size}

        source = delivery_path(report)
        report_ref = text_reference(source, report)
        result = {'file': report_ref['file'], 'sha256': report_ref['sha256'], 'bytes': report_ref['byte_count'],
                  'workspace': str(self.workspace)}
        records = {}
        for name in files:
            path = delivery_path(name, relative=True)
            records[name] = report_ref if path == source else text_reference(path, name)
        if records:
            result['files'] = records
        return result


def pause(reason, review_after_seconds=None, review_jobs=None, *, default_seconds=300):
    """A host handoff needs no remote files, scheduler or computation."""
    delay = default_seconds if review_after_seconds is None else review_after_seconds
    if (not isinstance(reason, str) or not reason.strip() or isinstance(delay, bool)
            or not isinstance(delay, (int, float)) or not math.isfinite(delay) or delay <= 0):
        raise ValueError('Supply a reason/next action and a finite positive review interval.')
    result = {'reason': reason, 'review_at': time.time() + delay}
    if review_jobs is not None:
        if (not isinstance(review_jobs, list) or any(not isinstance(name, str) or
                name in {'', '.', '..'} or '/' in name or '\0' in name for name in review_jobs)):
            raise ValueError('Select original execution names for early result review.')
        if review_jobs:
            result['review_jobs'] = list(dict.fromkeys(review_jobs))
    return result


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
    if operation == 'run':
        deadline = command_deadline(config.get('time_allocation'), arguments.get('submit_before'))
        if deadline is not None:
            # Forward the restriction to the actual admission owner. Transport
            # latency cannot turn a pre-deadline RPC into an unlimited new job.
            arguments = {**arguments, 'submit_before': deadline}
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

    if operation == 'run' and config.get('investment') is not None:
        from autotqft.execution.investment import admit, require_private, InvestmentRequired, InvestmentUnavailable
        require_private(config['investment'], workspace=config['workspace'],
                        reads=config.get('read_paths', ()), runtime=config.get('runtime_paths', ()))
        try:
            # This protected proxy is the only research-facing submission route.
            # Serialize dispatch with withdrawal; never copy authority to the
            # remote owner. An admitted call may outlive a lost transport reply,
            # just as C's original submission can. C still owns that original.
            with admit(config['investment'], config['workspace']):
                result = call(operation, {'original_only': False, **arguments})
        except (InvestmentRequired, InvestmentUnavailable) as error:
            # The actual owner must enforce this restriction. It may receive
            # an existing command, but must not create an absent original.
            # Older owners reject the unknown argument before any submission.
            result = call(operation, {**arguments, 'original_only': True})
            if result.get('status') == 'investment_required' and isinstance(error, InvestmentUnavailable):
                result = control_unavailable(arguments.get('name'), 'investment', error)
    else:
        result = call(operation, arguments)
    if operation != 'finish':
        return result
    workspace = Path(config['workspace']).resolve(strict=True)
    # Only the remote owner can resolve its workspace aliases. Its admitted
    # references and root use the same canonical namespace; local path rules
    # must not reinterpret the operator's remote spelling.
    remote_workspace = PurePosixPath(result['workspace'])

    def prepare(reference):
        # Resolve the source identity before deriving a local relative path.
        relative = PurePosixPath(reference['file']).relative_to(remote_workspace)
        if not relative.parts or '..' in relative.parts:
            raise ValueError('Delivered text must belong to the selected remote workspace.')
        target = (workspace / str(relative)).resolve()
        if not target.is_relative_to(workspace):
            raise ValueError('Received text must stay in its local receiving directory.')
        expected_size = reference.get('byte_count', reference.get('bytes'))
        received = {'file': str(target), 'sha256': reference['sha256'], 'byte_count': expected_size}
        return target, received

    def already_received(target, reference):
        # The owner's fresh binding and actual local bytes suffice. Do not
        # transfer an already received prefix again after a later failure.
        try:
            with target.open('rb') as saved:
                current = hashlib.file_digest(saved, 'sha256').hexdigest()
                actual_size = os.fstat(saved.fileno()).st_size
        except FileNotFoundError:
            return False
        if current != reference['sha256'] or actual_size != reference['byte_count']:
            raise ValueError('Preserve the earlier received scientific text; use a new destination.')
        return True

    # Validate destinations and completed local prefixes before transferring
    # anything. Duplicate references to the report remain one original file.
    originals, ready = {}, {}
    for reference in [result, *result.get('files', {}).values()]:
        source = reference['file']
        prepared = prepare(reference)
        if source in originals and originals[source] != prepared:
            raise ValueError('One delivered file has conflicting original bindings.')
        if source not in originals:
            originals[source] = prepared
            if already_received(*prepared):
                ready[source] = prepared[1]
    pending = [source for source in originals if source not in ready]
    positions = {source: index for index, source in enumerate(pending)}
    buffered = {}

    def read_page(source, offset):
        key = (source, offset)
        if key not in buffered:
            selected = pending[positions[source]:positions[source]+64]
            requests = [{'path': path, 'offset': offset if path == source else 0}
                        for path in selected]
            expected = {(page['path'], page['offset']) for page in requests}
            for page in call('read_pages', {'pages': requests})['pages']:
                identity = (page['path'], page['offset'])
                if identity not in expected or identity in buffered:
                    raise ValueError('Remote transfer returned an unexpected text page.')
                buffered[identity] = page
            if key not in buffered:
                raise ValueError('Remote transfer omitted its requested text page.')
        return buffered.pop(key)

    def receive(reference):
        source = reference['file']
        if source in ready:
            return ready[source]
        target, received = originals[source]
        expected_size = received['byte_count']
        target.parent.mkdir(parents=True, exist_ok=True)
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as output:
                temporary = Path(output.name)
                digest = hashlib.sha256()
                offset = 0
                while True:
                    page = read_page(source, offset)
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
                if not already_received(target, received):
                    raise
            ready[source] = received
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


def operator_path(path, workspace, *, strict=True):
    """Resolve operator authority outside mutable research paths and aliases."""
    path = Path(path).absolute()
    resolved = path.resolve(strict=strict)
    # Check both the target and the entries used to find it. A symlink inside
    # research can redirect a later call even if its current target is outside.
    pending, checked = [path, resolved], set()
    for entry in pending:
        if entry in checked:
            continue
        checked.add(entry)
        # Resolve its directory without following the entry itself: both a
        # replaceable link and its target matter, including paths using '..'.
        located = entry.parent.resolve(strict=strict) / entry.name
        if located.is_relative_to(workspace):
            raise ValueError('Operator configuration must be separate from the writable research workspace, '
                             'outside every mutable alias.')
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


def check_execution(config):
    """Operator deployment check through the actual owner and existing verbs.

    No inference, command submission, trust provisioning or capacity admission.
    Reuse this setup qualification until the route changes or contrary evidence
    appears; normal submissions still make their own fresh placement checks.
    """
    files = None if config.get('remote') is not None else Files(config)

    def call(operation, arguments):
        return (remote_call(config, operation, arguments) if files is None
                else getattr(files, operation)(**arguments))

    workspace = call('read', {'path': '.', 'length': 1})
    if not isinstance(workspace.get('entries'), list):
        raise ValueError('File-owner workspace check returned no directory observation.')
    inventory = call('job', {})
    # A complete inventory can contain unavailable per-original observations.
    # Scientific failure is still observable; only access/record failures block.
    if (inventory.get('status') in {'observation_unavailable', 'partial'}
            or not isinstance(inventory.get('jobs'), list)
            or any(job.get('status') == 'observation_unavailable' for job in inventory['jobs'])):
        raise RuntimeError('Execution inventory unavailable at the file owner: '+json.dumps(inventory))
    site = call('site', {})
    observations = {}
    if site.get('backend') == 'pbs':
        if not isinstance(site.get('destinations'), list) or not site['destinations']:
            raise ValueError('No authorized PBS destination was returned by the file owner.')
        for destination in site['destinations']:
            observed = call('site', {'destination': destination})
            if observed.get('status') == 'observation_unavailable':
                raise RuntimeError('PBS control unavailable at the file owner: '+json.dumps(observed))
            physical = observed.get('physical_occupancy', {})
            if not isinstance(physical.get('observation'), dict):
                raise RuntimeError('Compute observation unavailable for '+destination+': '+json.dumps(physical))
            observations[destination] = observed
    elif site.get('backend') != 'local':
        raise ValueError('Unknown execution backend in the file-owner response.')
    return {'status': 'checked', 'backend': site['backend'], 'sites': observations,
            'original_jobs': len(inventory['jobs']),
            'scope': 'Control and observation routes only; no capacity reservation or runtime qualification.'}


def _confinement_command(command, workspace):
    # The bootstrap runs outside the file namespace. Neither its interpreter nor
    # its code may be redirected through the writable scientific workspace.
    python = operator_path(sys.executable, workspace)
    script = operator_path(__file__, workspace)
    return [str(python), '-I', str(script), '--wait-confinement', *command]


def _wait_confinement(command):
    """Join this launcher's namespace cleanup before returning its native status.

    Bubblewrap's monitor returns when the payload exits; its namespace init can
    still be finishing wait/reap. Adopt and wait for that process here, at the
    Files boundary, so C does not mistake it for an unjoined compute child.
    No process-name exception, observation grace period or resource release is
    introduced. Bubblewrap's confinement and parent-death behavior are unchanged.
    """
    if sys.platform != 'linux' or not command:
        raise RuntimeError('Confinement joining requires Linux and a command.')
    import ctypes
    import signal
    library = ctypes.CDLL(None, use_errno=True)
    library.prctl.argtypes = [ctypes.c_int, *([ctypes.c_ulong] * 4)]
    library.prctl.restype = ctypes.c_int
    if library.prctl(36, 1, 0, 0, 0):  # PR_SET_CHILD_SUBREAPER
        raise OSError(ctypes.get_errno(), 'Cannot own confinement cleanup.')
    child = subprocess.Popen(command)
    code = child.wait()
    while True:
        try:
            os.waitpid(-1, 0)
        except ChildProcessError:
            break
    if code < 0:
        signum = -code
        if signum not in (signal.SIGKILL, signal.SIGSTOP):
            signal.signal(signum, signal.SIG_DFL)
        os.kill(os.getpid(), signum)
    return code


def _own_observation(lifetime):
    """Bind this read's group to its caller before reading grants or requests."""
    import signal
    import threading

    if os.getpgrp() != os.getpid():
        raise ValueError('An observation requires its own process group.')
    os.set_inheritable(lifetime, False)
    def caller_closed():
        try:
            while os.read(lifetime, 1):
                pass
        finally:
            # The caller alone owns the writer. OS closure on caller loss
            # still cleans this group when no Python finally can run there.
            os.killpg(os.getpgrp(), signal.SIGKILL)
    threading.Thread(target=caller_closed, daemon=True).start()


def main():
    # The host passes a clean environment. Never inherit its credentials into C.
    options = sys.argv[2:]
    observation = len(options) == 2 and options[0] == '--observe-jobs'
    if observation:
        _own_observation(int(options[1]))
    config = read_config(sys.argv[1])
    if options == ['--check-execution']:
        return check_execution(config)
    if options and not observation:
        raise ValueError('Use a grants file and optional --check-execution.')
    request = json.load(sys.stdin)
    operation = request['operation']
    if operation not in {'read', 'read_pages', 'write', 'run', 'job', 'site', 'usage', 'pause', 'finish'}:
        raise ValueError('Unknown file research operation.')
    arguments = request['arguments']
    if observation and (operation != 'job' or not isinstance(arguments, dict)
            or not arguments.get('names') or set(arguments) - {'names', 'details'}):
        raise ValueError('Observation requires selected read-only job names.')
    if config.get('remote') is not None:
        return remote_call(config, operation, arguments)
    files = Files(config)
    return getattr(files, operation)(**arguments)


if __name__ == '__main__':
    if sys.argv[1:2] == ['--wait-confinement']:
        sys.exit(_wait_confinement(sys.argv[2:]))
    try:
        print(json.dumps({'result': main()}))
    except (ValueError, OSError, RuntimeError, KeyError, subprocess.TimeoutExpired) as error:
        print(json.dumps({'error': str(error),
                          **({'remote_control_unavailable': True}
                             if isinstance(error, RemoteControlUnavailable) else {})}))
        sys.exit(1)
