"""Small Python boundary for configured Julia exact-process commands.

This module owns executable/project/sysimage resolution, the fixed Julia
command shape and transient materialization of frozen bytes. Callers retain environment scrubbing, input/output
contracts, progress, failure semantics, persistence, resume, and every
scientific decision.
"""

from __future__ import annotations

from dataclasses import dataclass
from contextlib import contextmanager
import json
import os
from pathlib import Path, PurePosixPath
import selectors
import signal
import subprocess
import sys
import tempfile
import time
import tomllib
from typing import Callable, Mapping


class ExactBackendProcessConfigurationError(ValueError):
    """The configured Julia process boundary is incomplete."""


@contextmanager
def staged_julia_inputs(files: Mapping[str, bytes], *, prefix: str):
    """Materialize frozen input/source bytes for one call, then remove them.

    Relative POSIX names are caller-owned input contracts. This transient
    tree is neither retained evidence nor a resumable computation. Empty
    semantic directories and output/result interpretation stay with callers.
    """
    for name, raw in files.items():
        if (not isinstance(name, str) or not name or "\\" in name or
                PurePosixPath(name).is_absolute() or
                ".." in PurePosixPath(name).parts or
                PurePosixPath(name).as_posix() != name or name == "."):
            raise ValueError("Julia input name must be a normalized relative path")
        if not isinstance(raw, bytes):
            raise TypeError("Julia input must be frozen bytes")
    with tempfile.TemporaryDirectory(prefix=prefix) as root:
        for name, raw in files.items():
            path = os.path.join(root, *name.split("/"))
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "xb") as handle:
                handle.write(raw)
        yield root


@dataclass(frozen=True)
class JuliaProcessExit:
    """Operational process return with no scientific interpretation."""

    returncode: int
    stderr_line_count: int
    observer_failure_count: int


def process_failure_detail(returncode: int | None, stderr: bytes | bytearray | str | None = None) -> str:
    """Preserve observed process facts, without inferring a scientific verdict.

    Negative return codes retain Python's POSIX signal convention; they do not
    establish why a signal was sent. Pipe EOF alone is not an exit observation.
    Do not expose the command/environment or invent a status after cleanup.
    """
    status = "exit status unavailable" if returncode is None else f"returncode={returncode}"
    if isinstance(stderr, (bytes, bytearray)):
        stderr = stderr.decode("utf-8", errors="replace")
    return status + (": " + stderr if stderr else "")


def _configured_string(
        environment: Mapping[str, str], name: str) -> str:
    value = environment.get(name, "")
    if not isinstance(value, str):
        raise ExactBackendProcessConfigurationError(
            name + " must be a string")
    return value.strip()


@dataclass(frozen=True)
class JuliaProcessRuntime:
    executable: str
    project: str

    def __post_init__(self) -> None:
        if (
                not isinstance(self.executable, str) or
                not self.executable.strip() or
                not isinstance(self.project, str) or
                not self.project.strip()):
            raise ExactBackendProcessConfigurationError(
                "Julia executable and project must be nonempty strings")

    @classmethod
    def from_environment(
            cls, environment: Mapping[str, str]) -> "JuliaProcessRuntime":
        if not isinstance(environment, Mapping):
            raise ExactBackendProcessConfigurationError(
                "exact-backend environment must be a mapping")
        executable = _configured_string(environment, "JULIA_BIN")
        project = _configured_string(environment, "JULIA_VERIFY_PROJECT")
        if not executable or not project:
            raise ExactBackendProcessConfigurationError(
                "JULIA_BIN and JULIA_VERIFY_PROJECT are required")
        return cls(executable=executable, project=project)

    def command(
            self, *arguments: os.PathLike[str] | str,
            sysimage: os.PathLike[str] | str | None = None) -> list[str]:
        command = [
            self.executable,
            "--startup-file=no",
            "--history-file=no",
        ]
        if sysimage is not None:
            selected = os.fspath(sysimage)
            if not selected:
                raise ExactBackendProcessConfigurationError(
                    "selected Julia sysimage path is empty")
            command += ["-J", selected]
        command.append("--project=" + self.project)
        command.extend(os.fspath(argument) for argument in arguments)
        return command


@dataclass(frozen=True)
class ResolvedJuliaProcess:
    """One runtime/sysimage selection reused for binding and launch."""

    runtime: JuliaProcessRuntime
    sysimage: str | None

    def command(
            self, *arguments: os.PathLike[str] | str) -> list[str]:
        return self.runtime.command(*arguments, sysimage=self.sysimage)


def remaining_seconds(deadline: float | None) -> float | None:
    """Consume an absolute monotonic deadline without restarting its budget."""
    if deadline is None:
        return None
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        raise TimeoutError("exact process wall budget exhausted; no scientific verdict")
    return remaining


def stop_process(child, *, new_session):
    """Join cleanup before returning; never signal the caller's shared group.

    The caller owns this process directly. No Python signal handler must run
    before termination, including when the child is inside C-backed algebra.
    Closing abandoned pipes avoids blocking cleanup on unread output.
    """
    descendants = []
    if not new_session and child.poll() is None:
        # The runner owns our shared group, so never signal that entire group
        # here. A cooperative resolver may itself be waiting for a native child.
        import psutil
        try:
            descendants = psutil.Process(child.pid).children(recursive=True)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    try:
        if os.name == "posix" and new_session:
            # A dead immediate owner can still have children in its group.
            os.killpg(child.pid, signal.SIGKILL)
        else:
            child.kill()
    except ProcessLookupError:
        pass
    try:
        for stream in (child.stdin, child.stdout, child.stderr):
            if stream is not None:
                stream.close()
    finally:
        for descendant in reversed(descendants):
            try:
                descendant.kill()
            except psutil.NoSuchProcess:
                pass
        child.wait()
        if descendants:
            psutil.wait_procs(descendants, timeout=1)


def capture_process(command, *, repo, environment, deadline=None, text=False,
                    stderr=subprocess.PIPE, observe_stderr_line=None,
                    new_session=True):
    """Capture one process under one deadline, optionally observing stderr live.

    Observation receives original byte lines and is verdict-inert. Both pipes
    are drained together; a silent child and a child writing large output obey
    the same deadline. The returned stdout/stderr remain complete. A nested
    process may remain in its owning runner's group so that runner's deadline
    kills the whole calculation. Retained verification owns its Python and
    native workers directly; it never relies on a computing child to clean up
    another process. No timeout result precedes child cleanup.
    """
    if observe_stderr_line is not None and (not callable(observe_stderr_line) or stderr != subprocess.PIPE):
        raise ValueError("live observation needs a callable and captured stderr")
    remaining_seconds(deadline)
    child = None
    try:
        child = subprocess.Popen(command, cwd=repo, env=environment, stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=stderr, text=text,
            start_new_session=(os.name == "posix" and new_session))
        if observe_stderr_line is None:
            stdout, stderr = child.communicate(timeout=remaining_seconds(deadline))
        else:
            chunks = {child.stdout: [], child.stderr: []}
            pending = b""

            def observe(line):
                try:
                    observe_stderr_line(line)
                except Exception:
                    pass

            with selectors.DefaultSelector() as selected:
                for stream in chunks:
                    selected.register(stream, selectors.EVENT_READ)
                while selected.get_map():
                    for key, _ in selected.select(remaining_seconds(deadline)):
                        stream = key.fileobj
                        raw = os.read(stream.fileno(), 65536)
                        if not raw:
                            selected.unregister(stream)
                            continue
                        chunks[stream].append(raw)
                        if stream is child.stderr:
                            lines = (pending + raw).split(b"\n")
                            pending = lines.pop()
                            for line in lines:
                                observe(line + b"\n")
                if pending:
                    observe(pending)
            child.wait(timeout=remaining_seconds(deadline))
            stdout, stderr = (b"".join(chunks[stream]) for stream in (child.stdout, child.stderr))
            if text:
                stdout = stdout.decode(child.stdout.encoding, child.stdout.errors).replace('\r\n', '\n').replace('\r', '\n')
                stderr = stderr.decode(child.stderr.encoding, child.stderr.errors).replace('\r\n', '\n').replace('\r', '\n')
        return subprocess.CompletedProcess(command, child.returncode, stdout, stderr)
    except BaseException:
        if child is not None:
            stop_process(child, new_session=new_session)
        raise
    finally:
        if child is not None:
            for stream in (child.stdin, child.stdout, child.stderr):
                if stream is not None:
                    stream.close()


def resolve_package_sysimage(
        environment: Mapping[str, str], runtime: JuliaProcessRuntime, *,
        repo: os.PathLike[str] | str, deadline: float | None = None,
        new_session: bool = True) -> str | None:
    """Return the configured package image only when its resolver agrees.

    Missing, stale, malformed, or unavailable images fall back to plain Julia.
    This is process routing and never a scientific outcome.
    """

    configured = _configured_string(environment, "JULIA_SYSIMAGE")
    if (
            not configured or
            not os.path.isabs(configured) or
            not os.path.isfile(configured)):
        return None
    resolver = os.path.join(runtime.project, "latest_sysimage.sh")
    if not os.path.isfile(resolver):
        return None
    try:
        completed = capture_process(
            [
                "sh",
                resolver,
                runtime.project,
                os.path.dirname(configured),
            ],
            repo=repo, environment=environment, deadline=deadline, new_session=new_session,
        )
    except TimeoutError:
        raise  # an exhausted budget is not permission to start plain Julia
    except OSError:
        return None
    if completed.returncode != 0 or not isinstance(completed.stdout, bytes):
        return None
    try:
        selected = completed.stdout.decode("utf-8").strip()
    except UnicodeDecodeError:
        return None
    if (
            not selected or
            os.path.realpath(selected) != os.path.realpath(configured)):
        return None
    return configured


def configured_julia_command(
        environment: Mapping[str, str],
        *arguments: os.PathLike[str] | str,
        repo: os.PathLike[str] | str, deadline: float | None = None,
        new_session: bool = True) -> list[str]:
    """Build the one configured Julia command used at process boundaries."""

    resolved = resolve_configured_julia_process(environment, repo=repo, deadline=deadline,
                                               new_session=new_session)
    return resolved.command(*arguments)


def resolve_configured_julia_process(
        environment: Mapping[str, str], *,
        repo: os.PathLike[str] | str, deadline: float | None = None,
        new_session: bool = True) -> ResolvedJuliaProcess:
    """Resolve exactly one configured command prefix before a backend call."""

    runtime = JuliaProcessRuntime.from_environment(environment)
    return ResolvedJuliaProcess(
        runtime=runtime,
        sysimage=resolve_package_sysimage(environment, runtime, repo=repo, deadline=deadline,
                                         new_session=new_session))


def stream_resolved_julia_process(
        resolved: ResolvedJuliaProcess,
        *arguments: os.PathLike[str] | str,
        repo: os.PathLike[str] | str,
        environment: Mapping[str, str],
        observe_stderr_line: Callable[[bytes], None]) -> JuliaProcessExit:
    """Run one resolved process and expose each raw stderr line live.

    The adapter deliberately does not parse lines, infer an outcome, retain
    stdout, or write state. Observer failures are counted and remain inert to
    the child computation.
    """

    if not isinstance(resolved, ResolvedJuliaProcess):
        raise ExactBackendProcessConfigurationError(
            "resolved Julia process binding is required")
    if not isinstance(environment, Mapping):
        raise ExactBackendProcessConfigurationError(
            "exact-backend environment must be a mapping")
    if not callable(observe_stderr_line):
        raise ExactBackendProcessConfigurationError(
            "stderr observer must be callable")
    line_count = 0
    observer_failures = 0
    with subprocess.Popen(
            resolved.command(*arguments),
            cwd=os.fspath(repo),
            env=dict(environment),
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE) as process:
        if process.stderr is None:
            raise ExactBackendProcessConfigurationError(
                "Julia process stderr pipe is unavailable")
        for line in process.stderr:
            line_count += 1
            try:
                observe_stderr_line(line)
            except Exception:
                observer_failures += 1
        returncode = process.wait()
    return JuliaProcessExit(
        returncode=returncode,
        stderr_line_count=line_count,
        observer_failure_count=observer_failures)


def isolated_julia(code: bytes, inputs: Mapping[str, bytes], outputs: list[str], *,
                   environment=None, seconds=60, memory_bytes=2*1024**3,
                   output_bytes=16*1024**2, observer=None):
    """Execute frozen Julia source under macOS Seatbelt with a private project.

    The selected runtime and installed package/artifact trees are read-only.
    Existing caches for the selected manifest's packages may be read, never
    created or updated. Cache misses compile in this process; confinement
    still forbids precompile children and host writes. Runtime absence
    and confinement absence never select an unrestricted execution fallback.
    Returned process output is research data, not a mathematical verdict.
    """
    started = time.monotonic()
    files = {"main.jl": code, **inputs}
    if "main.jl" in inputs or "Project.toml" in inputs or "Manifest.toml" in inputs:
        raise ValueError("Reserved Julia input name.")
    from . import confined
    confined.positive_limits(seconds=seconds, memory_bytes=memory_bytes, output_bytes=output_bytes)
    if len(set(outputs)) != len(outputs) or any(
            not isinstance(name, str) or not name or PurePosixPath(name).name != name or
            name in (".", "..") or "\\" in name for name in outputs):
        raise ValueError("Julia outputs must be distinct flat filenames.")
    selected = os.environ if environment is None else environment
    result = {"status": "unavailable", "backend": "macos-seatbelt-julia",
              "requested_seconds": seconds, "memory_bytes": memory_bytes,
              "output_bytes_per_file": output_bytes, "package_caches": "existing_read_only",
              "memory_limit_scope": "RSS sampled every 0.1 seconds; transient overshoot is possible"}
    if sys.platform != "darwin" or not Path("/usr/bin/sandbox-exec").is_file():
        return {**result, "reason": "No qualified confined Julia backend on this platform."}, files
    def emit(phase, **values):
        confined.observe(observer, phase, **values)
    emit("julia_start", input_bytes=sum(map(len, files.values())), seconds=seconds)
    try:
        configured = JuliaProcessRuntime.from_environment(selected)
        probe = capture_process(configured.command("-e",
            'using TOML; p = Base.active_project(); TOML.print(Dict('
            '"version" => string(VERSION), '
            '"executable" => joinpath(Sys.BINDIR, Base.julia_exename()), '
            '"project" => p, "manifest" => Base.project_file_manifest_path(p)))'),
            repo=Path.cwd(),
            environment={key: selected[key] for key in ("HOME", "PATH", "JULIAUP_DEPOT_PATH", "JULIA_DEPOT_PATH") if key in selected},
            deadline=min(started + seconds, time.monotonic() + 10))
        probe.check_returncode()
        observed = tomllib.loads(probe.stdout.decode())
        if any(not isinstance(observed.get(key), str) or not observed[key]
               for key in ("version", "executable", "project", "manifest")):
            raise ValueError("Incomplete Julia runtime observation.")
        version = observed["version"]
        executable = Path(observed["executable"]).resolve(strict=True)
        # Freeze the selected environment under the private project's ordinary
        # filenames. Unselected host manifests never enter method execution.
        project_files = {name: Path(observed[key]).read_bytes() for name, key in
                         (("Project.toml", "project"), ("Manifest.toml", "manifest"))}
        # A manifest's generating Julia version is provenance, not a runtime
        # lock. Actual load/execution failures remain typed confined nonresults.
        depots = [Path(p).resolve(strict=True) for p in selected.get("JULIA_DEPOT_PATH", "").split(os.pathsep) if p]
        if not depots:
            raise ValueError("Explicit JULIA_DEPOT_PATH is required for confined loading.")
        dependencies = tomllib.loads(project_files["Manifest.toml"].decode()).get("deps", {})
        if not isinstance(dependencies, dict) or any(
               not name or PurePosixPath(name).name != name or name in (".", "..") or "\\" in name
               for name in dependencies):
            raise ValueError("Manifest package names must be single path components.")
        # Julia selects compatible caches itself; this is read authority, not
        # a version lock, cache writer or permission for the whole host depot.
        cache_version = "v" + ".".join(version.split(".")[:2])
    except (TimeoutError, subprocess.TimeoutExpired) as exc:
        status = "resource_limit" if time.monotonic() - started >= seconds else "unavailable"
        emit("julia_failure", status=status, reason=type(exc).__name__)
        return {**result, "status": status, "reason": "Julia runtime probe timed out.",
                "seconds": time.monotonic() - started}, files
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        emit("julia_failure", status="unavailable", reason=type(exc).__name__)
        return {**result, "reason": str(exc)}, files
    result.update(julia_version=version, runtime_probe_seconds=time.monotonic()-started)
    emit("julia_runtime_ready", julia_version=version, elapsed_seconds=result["runtime_probe_seconds"])
    with staged_julia_inputs({**files, **project_files}, prefix="autotqft-julia-input-") as source_name, \
            tempfile.TemporaryDirectory(prefix="autotqft-julia-output-") as output_name:
        source, root = Path(source_name).resolve(), Path(output_name).resolve()
        destination = root / "outputs"
        destination.mkdir()
        scratch = root / "scratch"
        # Julia raises on an unreadable cache directory instead of treating it
        # as a cache miss. Expose a private read-only depot view: installed code
        # plus only selected caches. Other cache names are absent, not EPERM.
        # Symlinks reuse installed files; no package/cache copy or writer exists.
        depot_views, caches = [], []
        for index, depot in enumerate(depots):
            view = root / "depots" / str(index)
            cache_view = view / "compiled" / cache_version
            cache_view.mkdir(parents=True)
            for name in ("packages", "artifacts"):
                (view / name).symlink_to(depot / name, target_is_directory=True)
            for name in dependencies:
                cache = depot / "compiled" / cache_version / name
                if cache.is_dir():
                    (cache_view / name).symlink_to(cache, target_is_directory=True)
                    caches.append(cache)
            depot_views.append(view)
        # The actual binary lives in <runtime>/bin; grant its libraries, not
        # its enclosing home or a source checkout named by JULIA_VERIFY_PROJECT.
        runtime = executable.parent.parent
        env = {"PATH": "/usr/bin:/bin",
               "RESEARCH_OUTPUT": str(destination), "JULIA_DEPOT_PATH": os.pathsep.join(map(str, [scratch, *depot_views])),
               "JULIA_LOAD_PATH": "@:@stdlib", "JULIA_PKG_OFFLINE": "true", "JULIA_PKG_PRECOMPILE_AUTO": "0",
               "JULIA_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "OMP_NUM_THREADS": "1"}
        runtime_command = JuliaProcessRuntime(str(executable), str(source)).command(
            "--compiled-modules=existing", "--pkgimages=existing", str(source / "main.jl"))
        execution, emitted = confined.run_confined(runtime_command,
            source=source, root=root, executables=[executable],
            read_roots=[runtime, *[p / name for p in depots for name in ("packages", "artifacts")],
                        *depot_views, *caches],
            env=env, outputs=outputs, seconds=seconds, memory_bytes=memory_bytes,
            output_bytes=output_bytes, started=started,
            observer=lambda event: emit("julia_" + event["phase"],
                                       **{key: value for key, value in event.items() if key != "phase"}))
        result.update(execution)
        files.update(emitted)
        files.update(project_files)
        emit("julia_return", status=result["status"], elapsed_seconds=result.get("seconds"),
             peak_sampled_rss=result.get("peak_sampled_rss"),
             output_bytes=sum(len(files.get("output-"+p, b"")) for p in outputs))
        return result, files
