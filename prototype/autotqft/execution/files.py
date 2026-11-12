"""Shared host file grants and confined command construction.

No execution pool, scientific role, provider or research state is owned here.
The isolated Linux cleanup entry imports only the standard library.
"""
import codecs
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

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


if __name__ == '__main__':
    if sys.argv[1:2] != ['--wait-confinement']:
        raise ValueError('Select the confinement cleanup entry.')
    raise SystemExit(_wait_confinement(sys.argv[2:]))
