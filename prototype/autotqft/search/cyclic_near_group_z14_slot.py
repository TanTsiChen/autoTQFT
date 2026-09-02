#!/usr/bin/env python3
"""Python-owned execution and local whole-slot resume for bounded Z14 seeds."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import hashlib
import os
from pathlib import Path
import platform
import shutil
import stat
import sys
import tempfile
from typing import Any, Mapping

import canonical_identity as CI
from autotqft.backends import julia_process as BACKEND
from autotqft.evidence import files as FILES
from autotqft.search import cyclic_near_group_z14_trial as TRIAL
from autotqft.verification import environment as SOURCE_BLIND


class Z14SlotRejected(ValueError):
    """The request, progress, outcome, or resume binding changed."""


class Z14SlotUnavailable(RuntimeError):
    """The configured backend or local work root is unavailable."""


_REPO = Path(__file__).resolve().parents[3]
_PROTOTYPE = _REPO / "prototype"
_PROJECT = _PROTOTYPE / "jl"
_DRIVER = _PROJECT / "cyclic_near_group_z14_seed_slot_backend.jl"
_PROGRESS_SOURCE = _PROJECT / "scientific_exact_verifier_progress.jl"
_REQUEST_FILE = "REQUEST.json"
_CHECKPOINT_FILE = "CHECKPOINT.json"
_PROGRESS_FILE = "progress.log"

REQUEST_SCHEMA = "cyclic-near-group-z14-seed-slot-request@v1-candidate"
REQUEST_PREFIX = "cyclic-near-group-z14-seed-slot-request-sha256-"
REQUEST_DOMAIN = b"autoTQFT\0cyclic-near-group-z14-seed-slot-request@v1\0"
OUTCOME_SCHEMA = "cyclic-near-group-z14-seed-slot-outcome@v1-candidate"
OUTCOME_PREFIX = "cyclic-near-group-z14-seed-slot-outcome-sha256-"
OUTCOME_DOMAIN = b"autoTQFT\0cyclic-near-group-z14-seed-slot-outcome@v1\0"
RECEIPT_SCHEMA = (
    "cyclic-near-group-z14-seed-slot-reopen-receipt@v1-candidate")
PROGRESS_PREFIX = b"AUTOTQFT_PROGRESS "
PROGRESS_SCHEMA = "scientific-operational-progress-event@v1-candidate"
_TERMINAL_STATES = {
    "COARSE_NUMERICAL_MISS", "FINE_NUMERICAL_MISS",
    "EXACTIFICATION_REJECTED", "EXACT_INVARIANT_RECONSTRUCTED"}
_OUTCOME_AUTHORITY = (
    "local_completed_seed_to_exact_slot_no_category_or_negative_authority")
_OUTCOME_BODY_FIELDS = {
    "authority", "request_id", "target_artifact_id", "plan_id",
    "proposal_id", "arm", "global_ordinal", "branch_key",
    "slot_ordinal", "seed_key", "terminal_state", "coarse_refinement",
    "fine_refinement", "exactification", "total_residual_evaluations",
    "partial_numerical_state_persisted",
    "complete_f_or_verified_category_used_as_resume_input",
    "published_or_database_artifact_used_as_resume_input", "authorities"}
_FALSE_AUTHORITY_FIELDS = (
    "scientific_authority", "execution_authority", "resume_authority",
    "standalone_authority", "category_validity_authority",
    "category_existence_authority", "category_identity_authority",
    "negative_authority", "equivalence_authority",
    "external_comparison_authority", "novelty_authority",
    "proposal_method_advantage_authority",
    "permanent_proposer_share_authority", "admission_authority",
    "release_authority", "writer_authority", "product_authority")
FIRST_BRANCH_SAMPLE_ORDINALS = tuple(range(1, TRIAL.SLOTS_PER_BRANCH + 1))


@dataclass(frozen=True)
class PreparedSlot:
    request: dict[str, Any]
    request_raw: bytes
    target_path: Path
    environment: dict[str, str]
    process: BACKEND.ResolvedJuliaProcess


def _reject(message: str) -> None:
    raise Z14SlotRejected(message)


def _authorities() -> dict[str, bool]:
    return {field: False for field in _FALSE_AUTHORITY_FIELDS}


def _content_id(prefix: str, domain: bytes, body: Any) -> str:
    return prefix + hashlib.sha256(domain + CI.canonical_bytes(body)).hexdigest()


def _read_file(path: Path | str, label: str) -> bytes:
    selected = Path(path).absolute()
    try:
        before = selected.lstat()
        if selected.is_symlink() or not stat.S_ISREG(before.st_mode):
            _reject(label + " is not a direct regular file")
        raw = selected.read_bytes()
        after = selected.lstat()
    except Z14SlotRejected:
        raise
    except OSError as exc:
        raise Z14SlotUnavailable(label + " is unavailable") from exc
    if ((before.st_dev, before.st_ino, before.st_size,
         before.st_mtime_ns, before.st_ctime_ns) !=
            (after.st_dev, after.st_ino, after.st_size,
             after.st_mtime_ns, after.st_ctime_ns) or
            len(raw) != after.st_size):
        _reject(label + " changed while read")
    return raw


def _read_exact(path: Path | str, label: str) -> tuple[dict[str, Any], bytes]:
    raw = _read_file(path, label)
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeError, ValueError) as exc:
        raise Z14SlotRejected(label + " is not exact JSON") from exc
    if not isinstance(document, dict) or CI.canonical_bytes(document) != raw:
        _reject(label + " is not canonical exact JSON")
    return document, raw


def _file_digest(path: Path | str, label: str) -> str:
    selected = Path(path).absolute()
    digest = hashlib.sha256()
    try:
        before = selected.lstat()
        if selected.is_symlink() or not stat.S_ISREG(before.st_mode):
            _reject(label + " is not a direct regular file")
        with selected.open("rb") as handle:
            for block in iter(lambda: handle.read(1024 * 1024), b""):
                digest.update(block)
        after = selected.lstat()
    except Z14SlotRejected:
        raise
    except OSError as exc:
        raise Z14SlotUnavailable(label + " is unavailable") from exc
    if (before.st_dev, before.st_ino, before.st_size,
            before.st_mtime_ns, before.st_ctime_ns) != (
            after.st_dev, after.st_ino, after.st_size,
            after.st_mtime_ns, after.st_ctime_ns):
        _reject(label + " changed while hashed")
    return digest.hexdigest()


def _backend_binding(process: BACKEND.ResolvedJuliaProcess) -> dict[str, Any]:
    project = Path(process.runtime.project).resolve(strict=True)
    if project != _PROJECT.resolve():
        _reject("configured Julia project differs from this source tree")
    sources = [
        _DRIVER, _PROGRESS_SOURCE,
        *sorted((_PROJECT / "src").glob("*.jl"))]
    rows = [{
        "path": path.relative_to(_REPO).as_posix(),
        "sha256": _file_digest(path, "Julia source"),
    } for path in sources]
    executable = process.runtime.executable
    executable = executable if os.path.isabs(executable) else shutil.which(
        executable)
    if not executable:
        raise Z14SlotUnavailable("configured Julia executable is unavailable")
    return {
        "profile": "julia-z14-seed-exact-kernel-process@v1",
        "source_file_count": len(rows),
        "source_closure_sha256": hashlib.sha256(
            b"autoTQFT\0z14-julia-source-closure@v1\0" +
            CI.canonical_bytes(rows)).hexdigest(),
        "project_sha256": _file_digest(
            project / "Project.toml", "Julia Project.toml"),
        "manifest_sha256": _file_digest(
            project / "Manifest.toml", "Julia Manifest.toml"),
        "executable_sha256": _file_digest(
            Path(executable).resolve(strict=True), "Julia executable"),
        "sysimage_sha256": (
            None if process.sysimage is None else
            _file_digest(process.sysimage, "Julia sysimage")),
        "operating_system": platform.system(),
        "architecture": platform.machine(),
    }


def _reference(identifier: str, raw: bytes) -> dict[str, Any]:
    return {
        "artifact_id": identifier,
        "canonical_sha256": hashlib.sha256(raw).hexdigest(),
        "canonical_byte_count": len(raw),
    }


def build_request(
        trial: TRIAL.Z14TrialBinding, global_ordinal: int,
        backend_binding: dict[str, Any]) -> dict[str, Any]:
    if (type(global_ordinal) is not int or
            not 1 <= global_ordinal <= TRIAL.TOTAL_SLOTS):
        _reject("Z14 global slot ordinal is outside the frozen denominator")
    body = {
        "authority": "python_owned_single_z14_seed_slot_no_scientific_verdict",
        "target": _reference(
            trial.target.document["artifact_id"], trial.target.raw),
        "plan": _reference(trial.plan["plan_id"], trial.plan_raw),
        "proposal": _reference(
            trial.proposal["proposal_id"], trial.proposal_raw),
        "global_ordinal": global_ordinal,
        "backend_binding": backend_binding,
        "interruption_recovery": {
            "scope": "same_complete_seed_to_exact_slot_only",
            "partial_numerical_state_reused": False,
            "complete_f_or_verified_category_used_as_resume_input": False,
            "published_or_database_artifact_used_as_resume_input": False,
            "changed_binding_action": "reject_resume_and_start_fresh",
        },
        "authorities": _authorities(),
    }
    return {
        "schema": REQUEST_SCHEMA,
        "request_id": _content_id(REQUEST_PREFIX, REQUEST_DOMAIN, body),
        "body": body,
    }


def prepare_slot(
        global_ordinal: int, *,
        environment: Mapping[str, str] | None = None) -> PreparedSlot:
    try:
        clean = SOURCE_BLIND.scrub_source_blind(environment)
    except ValueError as exc:
        raise Z14SlotUnavailable(
            "source-blind environment firewall is unavailable") from exc
    trial = TRIAL.reopen_selected_z14_trial()
    try:
        process = BACKEND.resolve_configured_julia_process(
            clean, repo=_REPO)
    except BACKEND.ExactBackendProcessConfigurationError as exc:
        raise Z14SlotUnavailable("Julia backend is unconfigured") from exc
    request = build_request(
        trial, global_ordinal, _backend_binding(process))
    return PreparedSlot(
        request, CI.canonical_bytes(request),
        TRIAL.TARGET.DEFAULT_TARGET.resolve(strict=True), clean, process)


def _validate_outcome(
        document: Any, prepared: PreparedSlot) -> dict[str, Any]:
    if (not isinstance(document, dict) or
            set(document) != {"schema", "outcome_id", "body"} or
            document["schema"] != OUTCOME_SCHEMA):
        _reject("Z14 backend outcome envelope changed")
    body = document["body"]
    if (not isinstance(body, dict) or
            set(body) != _OUTCOME_BODY_FIELDS or
            body.get("authority") != _OUTCOME_AUTHORITY or
            body.get("request_id") != prepared.request["request_id"] or
            body.get("terminal_state") not in _TERMINAL_STATES or
            body.get("partial_numerical_state_persisted") is not False or
            body.get("complete_f_or_verified_category_used_as_resume_input")
                is not False or
            body.get("published_or_database_artifact_used_as_resume_input")
                is not False or
            body.get("authorities") != _authorities()):
        _reject("Z14 backend outcome crossed its binding or resume boundary")
    if document["outcome_id"] != _content_id(
            OUTCOME_PREFIX, OUTCOME_DOMAIN, body):
        _reject("Z14 backend outcome ID changed")
    return document


def _work_root(path: Path | str, *, existing: bool) -> Path:
    requested = Path(path).absolute()
    if requested.is_symlink():
        _reject("Z14 work root cannot be a symlink")
    try:
        if existing:
            selected = requested.resolve(strict=True)
            if not selected.is_dir():
                _reject("Z14 work root is not a directory")
        else:
            selected = requested.parent.resolve(strict=True) / requested.name
            if os.path.lexists(selected):
                _reject("fresh Z14 work root already exists")
    except Z14SlotRejected:
        raise
    except OSError as exc:
        raise Z14SlotUnavailable("Z14 work root is unavailable") from exc
    repo = _REPO.resolve()
    if selected == repo or repo in selected.parents:
        _reject("Z14 work root must remain outside the repository")
    return selected


class _Progress:
    def __init__(self, path: Path, request_id: str, *, create: bool):
        self.path = path
        self.request_id = request_id
        self.events = 0
        self.nonprotocol = 0
        if create:
            FILES.write_bytes_new(path, b"")
        else:
            _read_file(path, "Z14 progress log")

    def _append(self, document: dict[str, Any]) -> None:
        payload = CI.canonical_bytes(document) + b"\n"
        with self.path.open("ab", buffering=0) as handle:
            handle.write(payload)
        sys.stderr.buffer.write(PROGRESS_PREFIX + payload)
        sys.stderr.buffer.flush()
        self.events += 1

    def owner(self, state: str, message: str) -> None:
        self._append({
            "schema": PROGRESS_SCHEMA,
            "lane": "cyclic_near_group_z14_seed_slot",
            "context": self.request_id,
            "phase": "PYTHON_BACKEND_PROCESS",
            "unit_kind": "SEED_SLOT",
            "unit_id": "backend-process",
            "unit_ordinal": 1,
            "unit_count": 1,
            "state": state,
            "elapsed_nanoseconds": 0,
            "message": message,
            "scientific_authority": False,
            "execution_authority": False,
            "resume_authority": False,
            "standalone_authority": False,
        })

    def observe(self, line: bytes) -> None:
        if not line.startswith(PROGRESS_PREFIX):
            sys.stderr.buffer.write(line)
            sys.stderr.buffer.flush()
            self.nonprotocol += 1
            return
        payload = line[len(PROGRESS_PREFIX):]
        if not payload.endswith(b"\n") or payload.endswith(b"\r\n"):
            _reject("backend progress line ending changed")
        document = CI.loads_exact_json(payload[:-1].decode("utf-8"))
        if (CI.canonical_bytes(document) != payload[:-1] or
                document.get("schema") != PROGRESS_SCHEMA or
                document.get("lane") != "cyclic_near_group_z14_seed_slot" or
                document.get("context") != self.request_id or
                any(document.get(field) is not False for field in (
                    "scientific_authority", "execution_authority",
                    "resume_authority", "standalone_authority"))):
            _reject("backend progress contract changed")
        self._append(document)


def _summary(
        prepared: PreparedSlot, progress: _Progress, state: str, detail: str,
        *, outcome: dict[str, Any] | None = None, reused: int = 0,
        fresh: int = 0) -> dict[str, Any]:
    return {
        "request_id": prepared.request["request_id"],
        "outcome_id": None if outcome is None else outcome["outcome_id"],
        "terminal_state": state,
        "detail": detail,
        "completed_slot_reused_count": reused,
        "newly_evaluated_slot_count": fresh,
        "progress_event_count": progress.events,
        "backend_nonprotocol_stderr_line_count": progress.nonprotocol,
        **_authorities(),
    }


def _run(
        prepared: PreparedSlot, progress: _Progress,
        arguments: tuple[str, ...]) -> BACKEND.JuliaProcessExit:
    return BACKEND.stream_resolved_julia_process(
        prepared.process, _DRIVER, *arguments,
        repo=_REPO, environment=prepared.environment,
        observe_stderr_line=progress.observe)


def run_slot(
        mode: str, output_directory: Path | str, global_ordinal: int, *,
        environment: Mapping[str, str] | None = None) -> dict[str, Any]:
    """Run fresh or deeply reopen exactly one complete local slot."""

    if mode not in {"start", "resume"}:
        _reject("Z14 slot mode must be start or resume")
    prepared = prepare_slot(global_ordinal, environment=environment)
    output = _work_root(output_directory, existing=(mode == "resume"))
    if mode == "start":
        output.mkdir(mode=0o700)
        FILES.write_bytes_new(output / _REQUEST_FILE, prepared.request_raw)
        progress = _Progress(
            output / _PROGRESS_FILE,
            prepared.request["request_id"], create=True)
    else:
        request, raw = _read_exact(
            output / _REQUEST_FILE, "Z14 frozen request")
        if request != prepared.request or raw != prepared.request_raw:
            _reject("Z14 resume binding changed; start fresh")
        progress = _Progress(
            output / _PROGRESS_FILE,
            prepared.request["request_id"], create=False)

    request_path = output / _REQUEST_FILE
    checkpoint_path = output / _CHECKPOINT_FILE
    input_paths = (
        os.fspath(request_path), os.fspath(prepared.target_path),
        os.fspath(TRIAL.DEFAULT_PLAN.resolve()),
        os.fspath(TRIAL.DEFAULT_PROPOSAL.resolve()))
    if os.path.lexists(checkpoint_path):
        if mode != "resume":
            _reject("fresh Z14 work unexpectedly contains a checkpoint")
        outcome, _ = _read_exact(checkpoint_path, "Z14 checkpoint")
        outcome = _validate_outcome(outcome, prepared)
        progress.owner("STARTED", "deep whole-slot reopen entered")
        with tempfile.TemporaryDirectory(
                prefix=".z14-reopen-", dir=output) as temporary:
            receipt_path = Path(temporary) / "receipt.json"
            try:
                result = _run(prepared, progress, (
                    "validate", *input_paths, os.fspath(checkpoint_path),
                    os.fspath(receipt_path)))
            except (OSError, BACKEND.ExactBackendProcessConfigurationError):
                result = BACKEND.JuliaProcessExit(127, 0, 0)
            if (result.returncode != 0 or
                    result.observer_failure_count != 0 or
                    not receipt_path.is_file()):
                progress.owner("FAILED", "deep whole-slot reopen failed")
                return _summary(
                    prepared, progress, "BACKEND_REOPEN_FAILURE",
                    "checkpoint was not reused")
            receipt, _ = _read_exact(receipt_path, "Z14 reopen receipt")
        if receipt != {
                "schema": RECEIPT_SCHEMA,
                "request_id": prepared.request["request_id"],
                "outcome_id": outcome["outcome_id"],
                "deep_reopen_passed": True,
                "scientific_authority": False,
                "execution_authority": False,
                "resume_authority": False,
                "standalone_authority": False}:
            _reject("Z14 reopen receipt changed")
        progress.owner("RETURNED", "deep whole-slot reopen passed")
        return _summary(
            prepared, progress, outcome["body"]["terminal_state"],
            "complete slot deeply reopened and reused",
            outcome=outcome, reused=1)

    progress.owner("STARTED", "fresh whole-slot evaluation entered")
    with tempfile.TemporaryDirectory(
            prefix=".z14-evaluate-", dir=output) as temporary:
        outcome_path = Path(temporary) / "outcome.json"
        try:
            result = _run(prepared, progress, (
                "evaluate", *input_paths, os.fspath(outcome_path)))
        except (OSError, BACKEND.ExactBackendProcessConfigurationError):
            result = BACKEND.JuliaProcessExit(127, 0, 0)
        if (result.returncode != 0 or result.observer_failure_count != 0 or
                not outcome_path.is_file()):
            progress.owner("FAILED", "fresh whole-slot evaluation failed")
            return _summary(
                prepared, progress, "BACKEND_PROCESS_FAILURE",
                "no complete checkpoint was published")
        outcome, _ = _read_exact(outcome_path, "Z14 backend outcome")
        outcome = _validate_outcome(outcome, prepared)
        with outcome_path.open("rb") as handle:
            os.fsync(handle.fileno())
        os.replace(outcome_path, checkpoint_path)
        FILES.fsync_directory(output)
    progress.owner("RETURNED", "whole-slot checkpoint published atomically")
    return _summary(
        prepared, progress, outcome["body"]["terminal_state"],
        "one complete slot evaluated and checkpointed",
        outcome=outcome, fresh=1)


def _existing_sample_ordinals(output: Path) -> list[int]:
    names = {f"slot-{ordinal:03d}": ordinal
             for ordinal in FIRST_BRANCH_SAMPLE_ORDINALS}
    observed: list[int] = []
    for path in output.iterdir():
        ordinal = names.get(path.name)
        if ordinal is None or path.is_symlink() or not path.is_dir():
            _reject("Z14 first-branch sample contains an unexpected entry")
        observed.append(ordinal)
    observed.sort()
    if observed and observed != list(range(1, observed[-1] + 1)):
        _reject("Z14 first-branch sample slots are not a contiguous prefix")
    return observed


def run_first_branch_sample(
        mode: str, output_directory: Path | str, *,
        environment: Mapping[str, str] | None = None) -> dict[str, Any]:
    """Run the four mechanical directions of the first exact branch serially.

    A fresh invocation evaluates only ordinal 1. A resumed invocation deeply
    reopens the completed prefix and may evaluate the missing suffix, never
    exceeding the plan's four-new-slot ceiling. Each reused unit remains one
    complete slot under :func:`run_slot`; no partial numerical state is read.
    """

    if mode not in {"start", "resume"}:
        _reject("Z14 first-branch sample mode must be start or resume")
    trial = TRIAL.reopen_selected_z14_trial()
    execution = trial.plan["body"]["trial_execution"]
    if execution != {
            "maximum_concurrent_seed_slots": 1,
            "fresh_invocation_maximum_new_slots": 1,
            "resume_invocation_maximum_new_slots": 4,
            "slot_progress_minimum_interval_seconds": 300}:
        _reject("Z14 first-branch sample execution boundary changed")

    output = _work_root(output_directory, existing=(mode == "resume"))
    if mode == "start":
        output.mkdir(mode=0o700)
    existing = _existing_sample_ordinals(output)
    if mode == "start" and existing:
        _reject("fresh Z14 first-branch sample is not empty")

    invocation_limit = execution[
        "fresh_invocation_maximum_new_slots" if mode == "start" else
        "resume_invocation_maximum_new_slots"]
    selected = (
        FIRST_BRANCH_SAMPLE_ORDINALS[:1]
        if mode == "start" else FIRST_BRANCH_SAMPLE_ORDINALS)
    rows = []
    fresh = 0
    reused = 0
    for ordinal in selected:
        slot_directory = output / f"slot-{ordinal:03d}"
        slot_mode = "resume" if ordinal in existing else "start"
        result = run_slot(
            slot_mode, slot_directory, ordinal, environment=environment)
        fresh += result["newly_evaluated_slot_count"]
        reused += result["completed_slot_reused_count"]
        if fresh > invocation_limit:
            _reject("Z14 first-branch sample exceeded its invocation ceiling")
        rows.append({"global_ordinal": ordinal, "result": result})
        if result["outcome_id"] is None:
            break

    complete = (
        len(rows) == len(FIRST_BRANCH_SAMPLE_ORDINALS) and
        all(row["result"]["outcome_id"] is not None for row in rows))
    first_branch = trial.proposal["body"]["branch_seed_sets"][0]
    return {
        "scope": "first_exact_branch_four_mechanical_directions",
        "branch_key": first_branch["branch_key"],
        "global_ordinals": list(FIRST_BRANCH_SAMPLE_ORDINALS),
        "sample_complete": complete,
        "completed_slot_reused_count": reused,
        "newly_evaluated_slot_count": fresh,
        "slot_results": rows,
        "partial_numerical_state_reused": False,
        **_authorities(),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="run or locally resume bounded exact Z14 seed slots")
    parser.add_argument(
        "mode", choices=("start", "resume", "sample-start", "sample-resume"))
    parser.add_argument("output_directory")
    parser.add_argument("global_ordinal", nargs="?", type=int)
    arguments = parser.parse_args(argv)
    if arguments.mode.startswith("sample-"):
        if arguments.global_ordinal is not None:
            parser.error("sample mode does not accept a global ordinal")
        result = run_first_branch_sample(
            arguments.mode.removeprefix("sample-"),
            arguments.output_directory)
    else:
        if arguments.global_ordinal is None:
            parser.error("single-slot mode requires a global ordinal")
        result = run_slot(
            arguments.mode, arguments.output_directory,
            arguments.global_ordinal)
    print(CI.canonical_json(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
