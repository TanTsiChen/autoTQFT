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
import math
import os
from pathlib import Path, PurePosixPath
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


def resolve_package_sysimage(
        environment: Mapping[str, str], runtime: JuliaProcessRuntime, *,
        repo: os.PathLike[str] | str) -> str | None:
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
        completed = subprocess.run(
            [
                "sh",
                resolver,
                runtime.project,
                os.path.dirname(configured),
            ],
            cwd=os.fspath(repo),
            env=environment,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            check=False,
        )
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
        repo: os.PathLike[str] | str) -> list[str]:
    """Build the one configured Julia command used at process boundaries."""

    resolved = resolve_configured_julia_process(environment, repo=repo)
    return resolved.command(*arguments)


def resolve_configured_julia_process(
        environment: Mapping[str, str], *,
        repo: os.PathLike[str] | str) -> ResolvedJuliaProcess:
    """Resolve exactly one configured command prefix before a backend call."""

    runtime = JuliaProcessRuntime.from_environment(environment)
    return ResolvedJuliaProcess(
        runtime=runtime,
        sysimage=resolve_package_sysimage(environment, runtime, repo=repo))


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
    Package caches are disabled, so compilation occurs in this process and
    cannot start precompile children or change a host cache. Runtime absence
    and confinement absence never select an unrestricted execution fallback.
    Returned process output is research data, not a mathematical verdict.
    """
    started = time.monotonic()
    files = {"main.jl": code, **inputs}
    if "main.jl" in inputs or "Project.toml" in inputs or "Manifest.toml" in inputs:
        raise ValueError("Reserved Julia input name.")
    for name, value in (("seconds", seconds), ("memory_bytes", memory_bytes), ("output_bytes", output_bytes)):
        if type(value) is not int or value < 1:
            raise ValueError(name + " must be a positive integer.")
    if len(set(outputs)) != len(outputs) or any(
            not isinstance(name, str) or not name or PurePosixPath(name).name != name or
            name in (".", "..") or "\\" in name for name in outputs):
        raise ValueError("Julia outputs must be distinct flat filenames.")
    selected = os.environ if environment is None else environment
    result = {"status": "unavailable", "backend": "macos-seatbelt-julia",
              "requested_seconds": seconds, "memory_bytes": memory_bytes,
              "output_bytes_per_file": output_bytes, "package_caches": "disabled",
              "memory_limit_scope": "RSS sampled every 0.1 seconds; transient overshoot is possible"}
    if sys.platform != "darwin" or not Path("/usr/bin/sandbox-exec").is_file():
        return {**result, "reason": "No qualified confined Julia backend on this platform."}, files
    def emit(phase, **values):
        if observer is not None:
            try:
                observer({"phase": phase, **values})
            except Exception:
                pass
    emit("julia_start", input_bytes=sum(map(len, files.values())), seconds=seconds)
    try:
        configured = JuliaProcessRuntime.from_environment(selected)
        probe = subprocess.run(configured.command("-e", "println(VERSION); print(joinpath(Sys.BINDIR, Base.julia_exename()))"),
            env={key: selected[key] for key in ("HOME", "PATH", "JULIAUP_DEPOT_PATH", "JULIA_DEPOT_PATH") if key in selected},
            stdin=subprocess.DEVNULL, capture_output=True, timeout=10, check=True)
        version, executable_name = os.fsdecode(probe.stdout).split("\n", 1)
        executable = Path(executable_name).resolve(strict=True)
        project = Path(configured.project)
        project_files = {name: (project / name).read_bytes() for name in ("Project.toml", "Manifest.toml")}
        if tomllib.loads(project_files["Manifest.toml"].decode()).get("julia_version") != version:
            raise ValueError("Confined Julia must match the selected manifest's runtime version.")
        depots = [Path(p).resolve(strict=True) for p in selected.get("JULIA_DEPOT_PATH", "").split(os.pathsep) if p]
        if not depots:
            raise ValueError("Explicit JULIA_DEPOT_PATH is required for confined loading.")
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        emit("julia_failure", status="unavailable", reason=type(exc).__name__)
        return {**result, "reason": str(exc)}, files
    import resource
    result.update(julia_version=version, runtime_probe_seconds=time.monotonic()-started)
    emit("julia_runtime_ready", julia_version=version, elapsed_seconds=result["runtime_probe_seconds"])
    with staged_julia_inputs({**files, **project_files}, prefix="autotqft-julia-input-") as source_name, \
            tempfile.TemporaryDirectory(prefix="autotqft-julia-output-") as output_name:
        source, root = Path(source_name).resolve(), Path(output_name).resolve()
        destination = root / "outputs"
        destination.mkdir()
        scratch = root / "scratch"
        scratch.mkdir()
        # The actual binary lives in <runtime>/bin; grant its libraries, not
        # its enclosing home or a source checkout named by JULIA_VERIFY_PROJECT.
        runtime = executable.parent.parent
        read_roots = [runtime, source, destination, scratch, Path("/System/Library"),
                      Path("/usr/lib"), Path("/private/var/db/dyld")]
        read_roots += [p / name for p in depots for name in ("packages", "artifacts")]
        quote = lambda path: json.dumps(str(path), ensure_ascii=False)
        grants = " ".join("(subpath " + quote(p) + ")" for p in read_roots)
        writes = " ".join("(literal " + quote(destination / p) + ")" for p in outputs)
        profile = ('(version 1)\n(deny default)\n'
                   '(allow process-exec (literal ' + quote(executable) + '))\n'
                   '(allow file-read* (literal "/") ' + grants + ')\n'
                   '(allow file-read-metadata)\n(allow sysctl-read)\n'
                   '(allow mach-lookup (global-name "com.apple.system.logger"))\n'
                   '(allow file-read* file-write* (literal "/dev/null"))\n' +
                   ('(allow file-write* ' + writes + ')\n' if writes else ''))
        (root / "profile.sb").write_text(profile)
        env = {"PATH": "/usr/bin:/bin", "HOME": str(scratch), "TMPDIR": str(scratch),
               "RESEARCH_OUTPUT": str(destination), "JULIA_DEPOT_PATH": os.pathsep.join(map(str, [scratch, *depots])),
               "JULIA_LOAD_PATH": "@:@stdlib", "JULIA_PKG_OFFLINE": "true", "JULIA_PKG_PRECOMPILE_AUTO": "0",
               "JULIA_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "OMP_NUM_THREADS": "1"}
        runtime_command = JuliaProcessRuntime(str(executable), str(source)).command(
            "--compiled-modules=no", "--pkgimages=no", str(source / "main.jl"))
        def limits():
            for kind, value in ((resource.RLIMIT_CPU, math.ceil(seconds)),
                                (resource.RLIMIT_FSIZE, output_bytes),
                                (resource.RLIMIT_CORE, 0)):
                resource.setrlimit(kind, (value, value))
        with (root / "stdout").open("wb") as stdout, (root / "stderr").open("wb") as stderr:
            try:
                child = subprocess.Popen(["/usr/bin/sandbox-exec", "-f", str(root / "profile.sb"), *runtime_command],
                    cwd=source, env=env, stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr,
                    close_fds=True, start_new_session=True, preexec_fn=limits)
            except (OSError, subprocess.SubprocessError) as exc:
                emit("julia_failure", reason=type(exc).__name__)
                return {**result, "reason": "Confined Julia launch failed: " + type(exc).__name__}, files
            status, peak_rss, stderr_position = "execution_failed", 0, 0
            try:
                with (root / "stderr").open("rb") as progress:
                    while child.poll() is None:
                        sampled = subprocess.run(["/bin/ps", "-o", "rss=", "-p", str(child.pid)],
                            capture_output=True, text=True, timeout=2, env={"PATH": "/usr/bin:/bin"})
                        if sampled.returncode == 0:
                            peak_rss = max(peak_rss, int(sampled.stdout.strip())*1024)
                        elif child.poll() is None:
                            raise OSError("Unable to sample confined Julia memory.")
                        progress.seek(stderr_position)
                        for line in progress:
                            if not line.endswith(b"\n"):
                                break
                            stderr_position += len(line)
                            try:
                                event = json.loads(line)
                                if isinstance(event, dict):
                                    emit("julia_observation", event=event)
                            except (ValueError, UnicodeError):
                                pass
                        if time.monotonic()-started >= seconds or peak_rss > memory_bytes:
                            status = "resource_limit"
                            break
                        try:
                            child.wait(timeout=0.1)
                        except subprocess.TimeoutExpired:
                            pass
                if status != "resource_limit":
                    status = "completed" if child.returncode == 0 else "execution_failed"
            except (OSError, ValueError, subprocess.SubprocessError) as exc:
                status = "implementation_failure"
                result["reason"] = "Resource monitoring failed: " + type(exc).__name__
            finally:
                if child.poll() is None:
                    try:
                        os.killpg(child.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                exit_code = child.wait()
        for name in ("stdout", "stderr"):
            files[name + ".txt"] = (root / name).read_bytes()
            if len(files[name + ".txt"]) >= output_bytes:
                status = "resource_limit"
        # A short final phase can finish between samples; drain its observations.
        for line in files["stderr.txt"][stderr_position:].splitlines():
            try:
                event = json.loads(line)
                if isinstance(event, dict):
                    emit("julia_observation", event=event)
            except (ValueError, UnicodeError):
                pass
        if exit_code in {-signal.SIGXCPU, -signal.SIGXFSZ}:
            status = "resource_limit"
        missing = []
        for name in outputs:
            path = destination / name
            if path.is_symlink() or (path.exists() and (not path.is_file() or path.stat().st_nlink != 1)):
                status = "invalid_output"
            elif not path.exists():
                missing.append(name)
            elif path.stat().st_size > output_bytes:
                status = "resource_limit"
            else:
                files["output-" + name] = path.read_bytes()
        if missing and status == "completed":
            status = "incomplete_output"
        result.update(status=status, exit_code=exit_code, seconds=time.monotonic()-started,
                      peak_sampled_rss=peak_rss, missing_outputs=missing)
        files.update(project_files)
        emit("julia_return", status=status, elapsed_seconds=result["seconds"],
             peak_sampled_rss=peak_rss, output_bytes=sum(len(files.get("output-"+p, b"")) for p in outputs))
        return result, files
