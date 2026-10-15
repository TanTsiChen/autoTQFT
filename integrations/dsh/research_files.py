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
from pathlib import Path
import shutil
import subprocess
import sys
import time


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

    def run(self, name, script, memory_bytes, threads):
        source = self.path(script)
        if self.workspace not in source.parents or not source.is_file():
            raise ValueError('Submit a Python script in the research workspace.')
        scratch = self.workspace / '.tmp'
        scratch.mkdir(exist_ok=True)
        env = {**self.environment, 'HOME': str(scratch), 'TMPDIR': str(scratch),
               'PYTHONDONTWRITEBYTECODE': '1', 'PYTHONUNBUFFERED': '1'}
        command = self.command(source, env)
        if self.pbs is not None:
            return self.pbs_job(name, command=command, memory_bytes=memory_bytes, threads=threads, env=env)
        from autotqft.execution import local
        self.pool.resolve(strict=True)
        job = local.submit(self.pool, name,
            command,
            cwd=self.workspace, memory_bytes=memory_bytes, threads=threads, env=env)
        return self.job(job.name)

    def job(self, name=None, stop=False):
        if self.pbs is not None:
            return self.pbs_job(name, stop=stop)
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

    def pbs_job(self, name, *, stop=False, command=None, **requirements):
        """Use C's original job directory, not a second host job registry.

        The controller and compute allocation must see the same shared paths.
        Failed control calls preserve the original name for later inspection;
        they do not authorize a replacement command or a scientific verdict.
        """
        from autotqft.execution import pbs
        cluster = pbs.Cluster(**self.pbs)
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
        present = job.exists()
        if not present and command is None:
            raise FileNotFoundError('No original PBS submission with this name.')
        operation = 'inspect'
        try:
            if not present:
                operation = 'submit'
                # C exclusively creates the directory. Losing a concurrent
                # creation is a control nonresult, never permission to reuse
                # the winner without validating its original request.
                pbs.submit(cluster, name, command, cwd=str(self.workspace), **requirements)
            operation = 'inspect'
            request_file = job / 'request.json'
            if not request_file.exists():
                return {'name': name, 'status': 'submission_unknown',
                        'message': 'Original submission is incomplete. Inspect it; do not replace it.'}
            request = json.loads(request_file.read_bytes())
            if Path(request['cwd']).resolve() != self.workspace:
                raise ValueError('Job belongs to another research workspace.')
            if command is not None:
                if not pbs.same_command(cluster, request, command, cwd=str(self.workspace), **requirements):
                    raise ValueError('Use a new name for a changed PBS command or requirement.')
            if stop:
                operation = 'stop'
                pbs.stop(cluster, str(job))
            operation = 'inspect'
            facts = pbs.inspect(cluster, str(job))
        except (OSError, subprocess.SubprocessError) as error:
            # Native command arguments and diagnostics contain private site
            # configuration. Do not expose them as tool errors or phase failures.
            return {'name': name, 'status': 'observation_unavailable',
                    'control_operation': operation, 'error_type': type(error).__name__,
                    'message': 'Inspect this original job again when control access returns; do not resubmit under a new name.'}
        request = facts['request']
        result = {key: facts[key] for key in ('status', 'native_state', 'exit_code', 'stop_requested') if key in facts}
        result.update(name=name, script=request['command'][-1],
                      requirements={k: request[k] for k in ('memory_bytes', 'threads', 'walltime_seconds')})
        for key in ('resources', 'usage'):
            if key in facts:
                result[key] = {k: v for k, v in facts[key].items()
                               if k in {'ncpus', 'ompthreads', 'mem', 'vmem', 'walltime', 'cput', 'cpupercent'}}
        if 'execution' in facts:
            result['assigned_host_confirmed'] = True
        if 'command_exit' in facts:
            result['command_exit'] = {k: facts['command_exit'][k] for k in ('exit_code', 'finished_at')}
        # Logs are scientific command output; raw scheduler metadata stays with C.
        output = job / 'output.log'
        if output.exists():
            with output.open('rb') as stream:
                stream.seek(max(0, output.stat().st_size - 16000))
                result['output_tail'] = stream.read(16000).decode('utf-8', errors='replace')
        return result

    def pause(self, reason, review_after_seconds=None):
        """Return control without delivering science or changing any command."""
        delay = self.review_seconds if review_after_seconds is None else review_after_seconds
        if (not isinstance(reason, str) or not reason.strip() or isinstance(delay, bool)
                or not isinstance(delay, (int, float)) or not math.isfinite(delay) or delay <= 0):
            raise ValueError('Supply a reason/next action and a finite positive review interval.')
        return {'reason': reason, 'review_at': time.time() + delay}

    def finish(self, report, files=()):
        source = self.path(report)
        if self.workspace not in source.parents or not source.is_file():
            raise ValueError('Deliver a report in the research workspace.')
        with source.open('rb') as stream:
            digest = hashlib.file_digest(stream, 'sha256').hexdigest()
        result = {'file': str(source), 'sha256': digest, 'bytes': source.stat().st_size}
        records = {}
        for name in files:
            path = self.path(name)
            if (not isinstance(name, str) or Path(name).is_absolute() or '..' in Path(name).parts
                    or self.workspace not in path.parents
                    or path.suffix.lower() not in {'.json', '.md', '.txt', '.csv', '.py'}):
                raise ValueError('Select completed text records in this workspace; state arrays stay with their owner.')
            raw = path.read_bytes()
            raw.decode('utf-8')
            records[name] = {'file': str(path), 'sha256': hashlib.sha256(raw).hexdigest(),
                             'byte_count': len(raw)}
        if records:
            result['files'] = records
        return result


def main():
    # The host passes a clean environment. Never inherit its credentials into C.
    request = json.load(sys.stdin)
    files = Files(json.loads(Path(sys.argv[1]).read_text()))
    operation = request['operation']
    if operation not in {'read', 'write', 'run', 'job', 'pause', 'finish'}:
        raise ValueError('Unknown file research operation.')
    return getattr(files, operation)(**request['arguments'])


if __name__ == '__main__':
    try:
        print(json.dumps({'result': main()}))
    except (ValueError, OSError, RuntimeError, KeyError) as error:
        print(json.dumps({'error': str(error)}))
        sys.exit(1)
