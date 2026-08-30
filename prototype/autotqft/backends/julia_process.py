"""Small Python boundary for configured Julia exact-process commands.

This module owns only executable/project/sysimage resolution and the fixed
Julia command shape.  Callers retain environment scrubbing, input/output
contracts, progress, failure semantics, persistence, resume, and every
scientific decision.
"""

from __future__ import annotations

from dataclasses import dataclass
import os
import subprocess
from typing import Mapping


class ExactBackendProcessConfigurationError(ValueError):
    """The configured Julia process boundary is incomplete."""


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

    runtime = JuliaProcessRuntime.from_environment(environment)
    sysimage = resolve_package_sysimage(environment, runtime, repo=repo)
    return runtime.command(*arguments, sysimage=sysimage)
