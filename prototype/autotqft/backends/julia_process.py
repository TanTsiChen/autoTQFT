"""Small Python boundary for configured Julia exact-process commands.

This module owns executable/project/sysimage resolution, the fixed Julia
command shape and transient materialization of frozen bytes. Callers retain environment scrubbing, input/output
contracts, progress, failure semantics, persistence, resume, and every
scientific decision.
"""

from __future__ import annotations

from dataclasses import dataclass
from contextlib import contextmanager
import os
from pathlib import PurePosixPath
import subprocess
import tempfile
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
