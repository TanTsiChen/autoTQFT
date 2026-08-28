"""Candidate operational boundary for Python-to-Julia exact processes.

This module only resolves configured process tokens, constructs one fixed
Julia command shape, and delegates one-shot process launch.  It
does not scrub source-sensitive environment variables, attest a runtime,
interpret stdout, map failures, assign a scientific verdict, persist state, or
decide whether a backend is qualified.  Those remain caller-owned contracts.

The boundary is not active merely because this module and its focused controls
exist.  Migrating a source-bound consumer requires a separate dependency audit
and the applicable scientific requalification.
"""

from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path
import subprocess
from typing import Any, Mapping


class ExactBackendProcessConfigurationError(ValueError):
    """The configured operational process boundary is incomplete."""


def _configured_string(
        environment: Mapping[str, str], name: str) -> str:
    value = environment.get(name, "")
    if not isinstance(value, str):
        raise ExactBackendProcessConfigurationError(
            name + " must be a string")
    return value.strip()


@dataclass(frozen=True)
class JuliaProcessRuntime:
    """Process-local Julia executable/project tokens with no authority."""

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

    def run(
            self, *arguments: os.PathLike[str] | str,
            environment: Mapping[str, str],
            cwd: os.PathLike[str] | str,
            sysimage: os.PathLike[str] | str | None = None,
            stdin: Any = None,
            stdout: Any = None,
            stderr: Any = None,
            timeout: float | None = None,
            text: bool = False) -> subprocess.CompletedProcess:
        """Launch once and return the uninterpreted process result."""

        return subprocess.run(
            self.command(*arguments, sysimage=sysimage),
            cwd=os.fspath(cwd),
            env=environment,
            stdin=stdin,
            stdout=stdout,
            stderr=stderr,
            timeout=timeout,
            text=text,
            check=False,
        )

def resolve_package_sysimage(
        environment: Mapping[str, str], runtime: JuliaProcessRuntime, *,
        repo: os.PathLike[str] | str) -> str | None:
    """Return the configured package image only when its resolver agrees.

    Missing, stale, malformed, or operationally unavailable images fall back
    to plain Julia.  This is process routing, never a scientific outcome.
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
    if completed.returncode != 0:
        return None
    raw = completed.stdout
    if not isinstance(raw, bytes):
        return None
    try:
        selected = raw.decode("utf-8").strip()
    except UnicodeDecodeError:
        return None
    if (
            not selected or
            os.path.realpath(selected) != os.path.realpath(configured)):
        return None
    return configured


def candidate_status() -> dict[str, bool | str]:
    """Expose the deliberately authority-free activation boundary."""

    return {
        "schema": "exact-backend-process-adapter-status@v1-candidate",
        "activation": "NOT_ACTIVE",
        "environment_scrubbing_owned": False,
        "runtime_attestation_owned": False,
        "stdout_contract_owned": False,
        "failure_semantics_owned": False,
        "resume_semantics_owned": False,
        "scientific_authority": False,
        "verification_authority": False,
        "migration_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
