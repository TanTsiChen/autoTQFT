#!/usr/bin/env python3
"""Exact two-arm R4_005 presolve differential with arm-local restart units.

Each arm is one immutable natural work item: one exact profiled producer
session, one ordinary causal ATTEMPT archive, and one fresh complete C4
verification pass over every returned proposal.  The reusable arm runner
accepts either the two fixed presolve profiles or the fixed exact-GB profile
family.  A crash discards only the incomplete arm.  The comparison remains
strictly presolve-off versus presolve-on and consumes two COMPLETE arm roots
with the same commit/input/runtime contract.  It never resumes a worker,
migrates evidence, or consumes a released/final database.

All documents remain candidate observations with every authority false.  A
green comparison is reviewable evidence for a later profile activation; it is
not itself an activation, release, identity, or search-completeness decision.
"""

from __future__ import annotations

import argparse
import functools
import hashlib
import os
from pathlib import Path
import re
import sys
from typing import Any

import jsonschema

import canonical_identity as CI
import causal_discovery_bounded_rank4_manifest as RANK4_MANIFEST
import causal_discovery_rank4_r4_005_profiled_presolve_experiment as DIAGNOSTIC
import solver_verifier_causal_category_attempt as ATTEMPT
import solver_verifier_causal_profiled_proposal_campaign_v2_candidate as SESSION
import solver_verifier_causal_proposal_exact_gb_profile_v4_candidate as EXACT_PROFILE
import solver_verifier_causal_proposal_profile_v3_candidate as PROFILE
import solver_verifier_causal_proposal_toric_profile_v5_candidate as TORIC_PROFILE
import solver_verifier_contract as CONTRACT
import solver_verifier_local_verification_campaign as LOCAL_CAMPAIGN
import solver_verifier_normal_return_batch_archive_candidate as BATCH_ARCHIVE


ARM_PLAN_SCHEMA = "rank4-r4-005-presolve-arm-plan@v1-candidate"
ARM_RESULT_SCHEMA = "rank4-r4-005-presolve-arm-result@v1-candidate"
ARM_COMPLETE_SCHEMA = "rank4-r4-005-presolve-arm-complete@v1-candidate"
STARTUP_FAILURE_SCHEMA = (
    "rank4-r4-005-profiled-worker-startup-failure@v1-candidate")
STARTUP_STDERR_SCHEMA = (
    "rank4-r4-005-profiled-worker-startup-stderr@v1-candidate")
VERIFICATION_SCHEMA = (
    "rank4-r4-005-presolve-verification-closure@v1-candidate")
DIFFERENTIAL_PLAN_SCHEMA = (
    "rank4-r4-005-presolve-differential-plan@v1-candidate")
DIFFERENTIAL_RESULT_SCHEMA = (
    "rank4-r4-005-presolve-differential-result@v1-candidate")
DIFFERENTIAL_COMPLETE_SCHEMA = (
    "rank4-r4-005-presolve-differential-complete@v1-candidate")

SCHEMA_PATH = Path(__file__).resolve().parent / "schemas" / (
    "causal_discovery_rank4_r4_005_presolve_differential_v1_candidate."
    "schema.json")
_HERE = Path(__file__).resolve().parent
_COMMIT = re.compile(r"^[0-9a-f]{40}$")
_OPAQUE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]*$")

_AUTHORITY_FIELDS = (
    "scientific_authority",
    "execution_authority",
    "categorifiability_authority",
    "category_validity_authority",
    "candidate_search_completeness_authority",
    "solution_family_exhaustion_authority",
    "category_equivalence_authority",
    "category_identity_authority",
    "own_canon_authority",
    "novelty_authority",
    "qualification_authority",
    "activation_authority",
    "admission_authority",
    "release_authority",
    "writer_authority",
    "product_authority",
    "resume_authority",
    "standalone_authority",
)

_ARM_VALUES = (
    tuple(PROFILE.ARMS) + tuple(EXACT_PROFILE.ARMS) + tuple(TORIC_PROFILE.ARMS))

_SOURCE_FILES = (
    "requirements.txt",
    "prototype/causal_discovery_rank4_r4_005_presolve_differential_v1_candidate.py",
    "prototype/schemas/causal_discovery_rank4_r4_005_presolve_differential_v1_candidate.schema.json",
    "prototype/solver_verifier_causal_proposal_exact_gb_profile_v4_candidate.py",
    "prototype/solver_verifier_causal_proposal_toric_profile_v5_candidate.py",
    "prototype/solver_verifier_causal_proposal_profile_v3_candidate.py",
    "prototype/solver_verifier_causal_profiled_proposal_campaign_v2_candidate.py",
    "prototype/jl/scientific_scalar_category_profiled_proposal_campaign_driver_v2_candidate.jl",
    "prototype/solver_verifier_causal_category_attempt.py",
    "prototype/schemas/scientific_causal_category_attempt_intent_v1_candidate.schema.json",
    "prototype/schemas/scientific_causal_category_attempt_terminal_v1_candidate.schema.json",
    "prototype/causal_discovery_rank4_r4_005_profiled_presolve_experiment.py",
    "prototype/solver_verifier_causal_proposal_campaign.py",
    "prototype/solver_verifier_causal_proposal_profile_v2_candidate.py",
    "prototype/solver_verifier_proposal_adapters_v2_candidate.py",
    "prototype/autotqft/__init__.py",
    "prototype/autotqft/backends/__init__.py",
    "prototype/autotqft/backends/julia_process.py",
    "prototype/solver_verifier_proposal_adapters.py",
    "prototype/solver_verifier_contract.py",
    "prototype/solver_verifier_local_verification_campaign.py",
    "prototype/solver_verifier_local_verification_batch.py",
    "prototype/solver_verifier_object_executor.py",
    "prototype/solver_verifier_normal_return_batch_archive_candidate.py",
    "prototype/closed_artifact_archive.py",
    "prototype/closed_artifact_closure.py",
    "prototype/canonical_identity.py",
    "prototype/causal_discovery_bounded_rank4_manifest.py",
    "prototype/campaigns/causal_discovery_bounded_rank4_manifest_v1.json",
    "prototype/theory_boundary_registry.json",
    "prototype/production_specs.py",
    "prototype/jl/scientific_scalar_category_profiled_proposal_campaign_driver.jl",
    "prototype/jl/scientific_scalar_category_proposal_campaign_driver.jl",
    "prototype/jl/scientific_scalar_category_proposal_driver.jl",
    "prototype/jl/exact_runtime_probe.jl",
    "prototype/jl/Project.toml",
    "prototype/jl/Manifest.toml",
    "prototype/jl/src/Exact.jl",
    "prototype/jl/src/Verify.jl",
    "prototype/jl/src/SparsePoly.jl",
    "prototype/jl/src/Presolve.jl",
    "prototype/jl/src/MSolveEngine.jl",
    "prototype/jl/src/Toric.jl",
    "prototype/jl/src/Witness.jl",
    "prototype/jl/src/ChildCharts.jl",
    "prototype/jl/src/Solve.jl",
)


class PresolveDifferentialRejected(ValueError):
    """The arm, comparison, artifact, or exact source contract changed."""


class PresolveDifferentialUnavailable(RuntimeError):
    """An explicitly requested producer/verifier process did not complete."""


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value: Any) -> Any:
    try:
        return CI.loads_exact_json(CI.canonical_json(value))
    except (TypeError, ValueError) as exc:
        raise PresolveDifferentialRejected(
            "presolve differential value is not exact JSON") from exc


def _authorities() -> dict[str, bool]:
    return {field: False for field in _AUTHORITY_FIELDS}


def _profile_contract(arm: str):
    if type(arm) is not str:
        raise PresolveDifferentialRejected(
            "profiled R4_005 arm selector is not exact text")
    contract = SESSION._profile_contract(arm)
    if arm in PROFILE.ARMS and contract is PROFILE:
        return PROFILE
    if arm in EXACT_PROFILE.ARMS and contract is EXACT_PROFILE:
        return EXACT_PROFILE
    if arm in TORIC_PROFILE.ARMS and contract is TORIC_PROFILE:
        return TORIC_PROFILE
    raise PresolveDifferentialRejected(
        "profiled R4_005 arm contract routing changed")


def _document_id(prefix: str, tag: str, body: dict[str, Any]) -> str:
    return prefix + _sha256(CI.canonical_bytes([tag, body]))


def _document_reference(document: dict[str, Any], identity_field: str) -> dict:
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(
        document[identity_field], document["schema"], raw)


def _sync_directory(path: Path) -> None:
    descriptor = os.open(path, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def _write_new(path: Path, raw: bytes) -> None:
    if type(raw) is not bytes:
        raise PresolveDifferentialRejected(
            "presolve differential leaf is not exact bytes")
    descriptor = os.open(
        path,
        os.O_WRONLY | os.O_CREAT | os.O_EXCL |
        getattr(os, "O_NOFOLLOW", 0),
        0o600)
    try:
        view = memoryview(raw)
        while view:
            written = os.write(descriptor, view)
            if written <= 0:
                raise OSError("short durable write")
            view = view[written:]
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    _sync_directory(path.parent)


def _write_json(path: Path, document: dict[str, Any]) -> bytes:
    raw = CI.canonical_bytes(document)
    _write_new(path, raw)
    return raw


def _startup_failure_document(
        plan: dict[str, Any], arm: str,
        observation: dict[str, Any]) -> dict[str, Any]:
    required = {
        "wait_status_kind", "process_returncode", "exit_code",
        "signal_number", "stderr_raw",
    }
    if (
            type(observation) is not dict or set(observation) != required or
            observation.get("wait_status_kind") not in (
                "EXIT_CODE", "SIGNAL", "UNKNOWN") or
            type(observation.get("stderr_raw")) is not bytes or
            any(
                value is not None and (
                    isinstance(value, bool) or not isinstance(value, int))
                for value in (
                    observation.get("process_returncode"),
                    observation.get("exit_code"),
                    observation.get("signal_number")))):
        raise PresolveDifferentialRejected(
            "profiled worker startup failure observation changed shape")
    kind = observation["wait_status_kind"]
    returncode = observation["process_returncode"]
    exit_code = observation["exit_code"]
    signal_number = observation["signal_number"]
    if (
            (kind == "EXIT_CODE" and not (
                returncode is not None and returncode >= 0 and
                exit_code == returncode and signal_number is None)) or
            (kind == "SIGNAL" and not (
                returncode is not None and returncode < 0 and
                exit_code is None and signal_number == -returncode)) or
            (kind == "UNKNOWN" and not (
                returncode is None and exit_code is None and
                signal_number is None))):
        raise PresolveDifferentialRejected(
            "profiled worker startup wait status is inconsistent")
    stderr_raw = observation["stderr_raw"]
    stderr_digest = _sha256(stderr_raw)
    stderr_reference = CONTRACT.artifact_reference(
        "r4-005-profiled-worker-startup-stderr-sha256-" + _sha256(
            CI.canonical_bytes([
                "autotqft-r4-005-profiled-worker-startup-stderr@v1",
                len(stderr_raw), stderr_digest,
            ])),
        STARTUP_STDERR_SCHEMA, stderr_raw,
        media_type="application/octet-stream")
    body = {
        "plan": _document_reference(plan, "plan_id"),
        "arm": arm,
        "wait_status_kind": kind,
        "process_returncode": returncode,
        "exit_code": exit_code,
        "signal_number": signal_number,
        "stderr_file": "worker-startup.stderr.log",
        "stderr": stderr_reference,
        **_authorities(),
    }
    document = {
        "schema": STARTUP_FAILURE_SCHEMA,
        "failure_id": _document_id(
            "r4-005-startup-failure-sha256-",
            "autotqft-r4-005-profiled-worker-startup-failure@v1", body),
        "body": body,
    }
    return _validate_schema(document)


def _persist_startup_failure(
        output: Path, plan: dict[str, Any], arm: str,
        observation: dict[str, Any]) -> dict[str, Any]:
    document = _startup_failure_document(plan, arm, observation)
    _write_new(
        output / document["body"]["stderr_file"],
        observation["stderr_raw"])
    _write_json(output / "WORKER_STARTUP_FAILURE.json", document)
    return document


def _load_json(path: Path, label: str) -> tuple[dict[str, Any], bytes]:
    try:
        if path.is_symlink() or not path.is_file():
            raise OSError("not one regular file")
        raw = path.read_bytes()
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (OSError, TypeError, UnicodeError, ValueError) as exc:
        raise PresolveDifferentialRejected(label + " is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise PresolveDifferentialRejected(label + " is not canonical")
    return document, raw


@functools.lru_cache(maxsize=1)
def _schema_validator() -> jsonschema.Draft202012Validator:
    try:
        raw = SCHEMA_PATH.read_bytes()
        schema = CI.loads_exact_json(raw.decode("utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, TypeError, UnicodeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise PresolveDifferentialRejected(
            "presolve differential schema is invalid") from exc
    return jsonschema.Draft202012Validator(schema)


def _validate_schema(document: dict[str, Any]) -> dict[str, Any]:
    try:
        CI.canonical_bytes(document)
        _schema_validator().validate(document)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise PresolveDifferentialRejected(
            "presolve differential document failed strict schema") from exc
    body = document.get("body")
    if type(body) is not dict or any(
            body.get(field) is not False for field in _AUTHORITY_FIELDS):
        raise PresolveDifferentialRejected(
            "presolve differential document crossed an authority boundary")
    return document


def _file_row(repo: Path, relative: str) -> dict[str, Any]:
    path = repo / relative
    try:
        if path.is_symlink() or not path.is_file():
            raise OSError("not one regular source")
        raw = path.read_bytes()
    except OSError as exc:
        raise PresolveDifferentialRejected(
            "presolve differential source is unavailable: " + relative) from exc
    return {"relative_path": relative, "byte_count": len(raw), "sha256": _sha256(raw)}


def _source_rows(repo: Path) -> list[dict[str, Any]]:
    rows = [_file_row(repo, relative) for relative in _SOURCE_FILES]
    if [row["relative_path"] for row in rows] != list(_SOURCE_FILES):
        raise PresolveDifferentialRejected(
            "presolve differential source order changed")
    return rows


def _input_context(repo: Path) -> dict[str, Any]:
    loaded = RANK4_MANIFEST.load_cohort(repo=repo)
    manifest = loaded["manifest"]
    records = loaded["records"]
    if (
            len(records) != 10 or
            [row["cohort_ordinal"] for row in records] != list(range(1, 11)) or
            [row["ring_id"] for row in records] !=
                list(RANK4_MANIFEST.COHORT_IDS) or
            manifest["body"]["cohort"]["totals"]["nonzero_n_row_count"] != 214):
        raise PresolveDifferentialRejected(
            "rank-four differential denominator changed")
    selected = records[4]
    if selected["cohort_ordinal"] != 5 or selected["ring_id"] != "R4_005":
        raise PresolveDifferentialRejected(
            "rank-four differential selected another ring")
    spec = DIAGNOSTIC._ring_spec("R4_005", selected["source_record"])
    raw = CI.canonical_bytes(spec)
    reference = CONTRACT.artifact_reference(
        "bounded-rank4-input-sha256-" + _sha256(raw),
        "complete-exact-n-presentation@v1", raw)
    return {
        "manifest_id": manifest["manifest_id"],
        "manifest_sha256": _sha256(CI.canonical_bytes(manifest)),
        "reference": reference,
        "raw": raw,
    }


def _paths_overlap(left: Path, right: Path) -> bool:
    try:
        left_value = os.path.realpath(os.fspath(left))
        right_value = os.path.realpath(os.fspath(right))
        return os.path.commonpath([left_value, right_value]) in {
            left_value, right_value}
    except (OSError, TypeError, ValueError):
        return True


def _direct_directory(token, label: str) -> Path:
    path = Path(token)
    if not path.is_absolute():
        raise PresolveDifferentialRejected(label + " is not absolute")
    absolute = Path(os.path.abspath(os.fspath(path)))
    try:
        resolved = path.resolve(strict=True)
    except OSError as exc:
        raise PresolveDifferentialRejected(label + " is unavailable") from exc
    if resolved != absolute or path.is_symlink() or not path.is_dir():
        raise PresolveDifferentialRejected(label + " is indirect")
    return absolute


def _fresh_output(
        token: str | os.PathLike[str], repo: Path,
        environment: dict[str, str]) -> Path:
    if type(environment) is not dict or any(
            type(key) is not str or type(value) is not str
            for key, value in environment.items()):
        raise PresolveDifferentialRejected(
            "presolve differential environment is not a string mapping")
    output = Path(token)
    if not output.is_absolute() or output.exists() or output.is_symlink():
        raise PresolveDifferentialRejected(
            "presolve differential output must be a fresh absolute path")
    parent = _direct_directory(
        output.parent, "presolve differential output parent")
    output = parent / output.name
    protected = [repo, repo / "prototype" / "jl"]
    depot = environment.get("JULIA_DEPOT_PATH", "")
    if depot:
        depots = depot.split(os.pathsep)
        if len(depots) != 1 or not Path(depots[0]).is_absolute():
            raise PresolveDifferentialRejected(
                "presolve differential requires one absolute Julia depot")
        protected.append(Path(depots[0]))
    if any(_paths_overlap(output, path) for path in protected):
        raise PresolveDifferentialRejected(
            "presolve differential output overlaps source or runtime")
    output.mkdir(mode=0o700)
    _sync_directory(parent)
    return output


def _artifact_references(value: Any) -> dict[str, dict[str, Any]]:
    references: dict[str, dict[str, Any]] = {}

    def visit(item: Any) -> None:
        if type(item) is dict:
            if item.get("schema") == "scientific-artifact-reference@v1":
                try:
                    CONTRACT._validate_artifact_reference(item)
                except (KeyError, TypeError, ValueError) as exc:
                    raise PresolveDifferentialRejected(
                        "verification closure contains an invalid reference") \
                        from exc
                artifact_id = item["artifact_id"]
                prior = references.get(artifact_id)
                if prior is not None and prior != item:
                    raise PresolveDifferentialRejected(
                        "verification closure has unequal repeated references")
                references[artifact_id] = _copy_exact(item)
                return
            for key in sorted(item):
                visit(item[key])
        elif type(item) is list:
            for child in item:
                visit(child)

    visit(value)
    return references


def _reference_matches(reference: dict, raw: bytes, label: str) -> None:
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise PresolveDifferentialRejected(label + " reference is invalid") from exc
    if (
            reference["byte_count"] != len(raw) or
            reference["sha256"] != _sha256(raw)):
        raise PresolveDifferentialRejected(label + " bytes changed")


def _verification_document(arm: str, verification) -> tuple[dict, dict[str, bytes]]:
    if type(verification) is not ATTEMPT.ArchiveQualifiedProposalVerification:
        raise PresolveDifferentialRejected(
            "presolve arm verifier handoff changed exact type")
    qualification = verification.qualification
    try:
        BATCH_ARCHIVE.loads_selection_qualification(
            CI.canonical_bytes(qualification))
        receipt = verification.receipt
        CONTRACT.validate_verification_receipt(receipt)
    except (KeyError, TypeError, ValueError) as exc:
        raise PresolveDifferentialRejected(
            "presolve arm emitted an invalid verifier closure") from exc
    selected = qualification["body"]["selected_proposal"]
    origins = qualification["body"]["selected_origin_artifacts"]
    if (
            receipt["body"]["subject"] != selected or
            not origins or
            len({row["artifact_id"] for row in origins}) != len(origins)):
        raise PresolveDifferentialRejected(
            "presolve arm proposal ownership changed")
    execution = verification.execution
    receipt_raw = CI.canonical_bytes(receipt)
    receipt_reference = CONTRACT.document_reference(receipt)
    references = _artifact_references(receipt)
    references[receipt_reference["artifact_id"]] = receipt_reference
    artifact_ids = tuple(execution.artifact_ids)
    if set(artifact_ids) != set(references):
        raise PresolveDifferentialRejected(
            "presolve verifier execution is not an exact receipt closure")
    raws = {}
    rows = []
    for ordinal, artifact_id in enumerate(sorted(artifact_ids), 1):
        raw = execution.artifact_bytes(artifact_id)
        reference = references[artifact_id]
        _reference_matches(reference, raw, "presolve verifier artifact")
        filename = "artifact-%06d.bin" % ordinal
        rows.append({"reference": reference, "file": filename})
        raws[filename] = raw
    body = {
        "arm": arm,
        "proposal": _copy_exact(selected),
        "selected_origin_count": len(origins),
        "selection_qualification": _copy_exact(qualification),
        "receipt": _copy_exact(receipt),
        "receipt_reference": receipt_reference,
        "artifacts": rows,
        "complete_receipt_artifact_closure_retained": True,
        **_authorities(),
    }
    document = {
        "schema": VERIFICATION_SCHEMA,
        "verification_id": _document_id(
            "r4-005-verification-sha256-",
            "autotqft-r4-005-presolve-verification@v1", body),
        "body": body,
    }
    return _validate_verification_document(document), raws


def _validate_verification_document(document: dict[str, Any]) -> dict[str, Any]:
    _validate_schema(document)
    body = document["body"]
    expected = _document_id(
        "r4-005-verification-sha256-",
        "autotqft-r4-005-presolve-verification@v1", body)
    if document["verification_id"] != expected:
        raise PresolveDifferentialRejected(
            "presolve verification identity is stale")
    try:
        BATCH_ARCHIVE.loads_selection_qualification(
            CI.canonical_bytes(body["selection_qualification"]))
        CONTRACT.validate_verification_receipt(body["receipt"])
    except (KeyError, TypeError, ValueError) as exc:
        raise PresolveDifferentialRejected(
            "presolve verification payload is invalid") from exc
    origins = body["selection_qualification"]["body"][
        "selected_origin_artifacts"]
    artifacts = body["artifacts"]
    if (
            body["selection_qualification"]["body"]["selected_proposal"] !=
                body["proposal"] or
            body["receipt"]["body"]["subject"] != body["proposal"] or
            CONTRACT.document_reference(body["receipt"]) !=
                body["receipt_reference"] or
            not origins or
            len({row["artifact_id"] for row in origins}) != len(origins) or
            body["selected_origin_count"] != len(origins) or
            [row["file"] for row in artifacts] != [
                "artifact-%06d.bin" % ordinal
                for ordinal in range(1, len(artifacts) + 1)] or
            [row["reference"]["artifact_id"] for row in artifacts] != sorted(
                row["reference"]["artifact_id"] for row in artifacts)):
        raise PresolveDifferentialRejected(
            "presolve verification joins changed")
    return document


def _persist_verification(
        directory: Path, arm: str, verification) -> tuple[dict, dict]:
    document, raws = _verification_document(arm, verification)
    directory.mkdir(mode=0o700)
    _sync_directory(directory.parent)
    for filename in sorted(raws):
        _write_new(directory / filename, raws[filename])
    root_raw = _write_json(directory / "VERIFICATION.json", document)
    reference = CONTRACT.artifact_reference(
        document["verification_id"], VERIFICATION_SCHEMA, root_raw)
    reopened = _reopen_verification(directory)
    if reopened != document:
        raise PresolveDifferentialRejected(
            "presolve verification changed after publication")
    return document, reference


def _reopen_verification(directory: Path) -> dict[str, Any]:
    directory = _direct_directory(
        directory, "presolve verification directory")
    document, _raw = _load_json(
        directory / "VERIFICATION.json", "presolve verification root")
    _validate_verification_document(document)
    body = document["body"]
    expected_files = {"VERIFICATION.json"}
    observed_ids = set()
    for row in body["artifacts"]:
        expected_files.add(row["file"])
        raw_path = directory / row["file"]
        if raw_path.is_symlink() or not raw_path.is_file():
            raise PresolveDifferentialRejected(
                "presolve verification artifact is unavailable")
        raw = raw_path.read_bytes()
        _reference_matches(
            row["reference"], raw, "presolve verification artifact")
        observed_ids.add(row["reference"]["artifact_id"])
    references = _artifact_references(body["receipt"])
    references[body["receipt_reference"]["artifact_id"]] = body[
        "receipt_reference"]
    if observed_ids != set(references):
        raise PresolveDifferentialRejected(
            "presolve verification artifact set changed")
    if {path.name for path in directory.iterdir()} != expected_files:
        raise PresolveDifferentialRejected(
            "presolve verification directory has extra or missing files")
    return document


def _arm_plan(
        commit: str, arm: str, input_context: dict[str, Any],
        source_rows: list[dict[str, Any]],
        controller_runtime: dict[str, Any]) -> dict[str, Any]:
    contract = _profile_contract(arm)
    profile = contract.profile_document(arm)
    body = {
        "commit": commit,
        "arm": arm,
        "rank4_manifest_id": input_context["manifest_id"],
        "rank4_manifest_sha256": input_context["manifest_sha256"],
        "rank4_record_count": 10,
        "rank4_nonzero_n_row_count": 214,
        "ring_ordinal": 5,
        "ring_id": "R4_005",
        "input_artifact": _copy_exact(input_context["reference"]),
        "solver_profile": profile,
        "solver_profile_reference": contract.profile_reference(arm),
        "source_closure": _copy_exact(source_rows),
        "controller_runtime": _copy_exact(controller_runtime),
        "execution_contract": {
            "fresh_profiled_producer_session_count": 1,
            "fusion_attempt_count": 1,
            "fresh_verifier_session_count": 1,
            "all_returned_proposals_verified": True,
            "braiding_attempt_count": 0,
            "sp2_request_count": 0,
            "timeout_or_candidate_cap_applied": False,
            "partial_worker_resume_supported": False,
            "complete_arm_is_the_only_reusable_unit": True,
            "default_unrun": True,
        },
        "complete_transitive_source_closure_claimed": False,
        **_authorities(),
    }
    document = {
        "schema": ARM_PLAN_SCHEMA,
        "plan_id": _document_id(
            "r4-005-arm-plan-sha256-",
            "autotqft-r4-005-presolve-arm-plan@v1", body),
        "body": body,
    }
    return _validate_schema(document)


def _validate_arm_plan(document: dict[str, Any]) -> dict[str, Any]:
    _validate_schema(document)
    body = document["body"]
    expected = _document_id(
        "r4-005-arm-plan-sha256-",
        "autotqft-r4-005-presolve-arm-plan@v1", body)
    if document["plan_id"] != expected:
        raise PresolveDifferentialRejected("presolve arm plan identity is stale")
    contract = _profile_contract(body["arm"])
    contract.validate_profile_document(body["solver_profile"], body["arm"])
    if body["solver_profile_reference"] != contract.profile_reference(
            body["arm"]):
        raise PresolveDifferentialRejected("presolve arm profile reference changed")
    return document


def _arm_result(
        plan: dict[str, Any], snapshot: dict[str, Any], completed,
        verification_rows: list[dict[str, Any]]) -> dict[str, Any]:
    multiset = [
        {
            "proposal": _copy_exact(row["proposal"]),
            "multiplicity": row["selected_origin_count"],
        }
        for row in verification_rows]
    multiset.sort(key=lambda row: row["proposal"]["artifact_id"])
    all_proved = all(
        row["receipt"]["body"]["outcome"] == "PROVED"
        for row in verification_rows)
    body = {
        "plan": _document_reference(plan, "plan_id"),
        "arm": plan["body"]["arm"],
        "profile_reference": _copy_exact(
            plan["body"]["solver_profile_reference"]),
        "session_snapshot": _copy_exact(snapshot),
        "session_snapshot_reference": CONTRACT.artifact_reference(
            snapshot["session_id"], SESSION.SNAPSHOT_SCHEMA,
            CI.canonical_bytes(snapshot)),
        "attempt": {
            "attempt_id": completed.attempt_id,
            "terminal_manifest_id": completed.terminal_manifest_id,
        },
        "proposal_count": len(verification_rows),
        "proposal_multiset": multiset,
        "verifications": [
            {
                "verification": row["reference"],
                "directory": row["directory"],
                "proposal": _copy_exact(row["proposal"]),
                "selected_origin_count": row["selected_origin_count"],
                "receipt_reference": _copy_exact(row["receipt_reference"]),
                "outcome": row["receipt"]["body"]["outcome"],
            }
            for row in verification_rows],
        "nonempty_normal_return_batch": bool(verification_rows),
        "all_returned_proposals_terminally_proved": all_proved,
        "cross_arm_comparison_performed": False,
        **_authorities(),
    }
    document = {
        "schema": ARM_RESULT_SCHEMA,
        "result_id": _document_id(
            "r4-005-arm-result-sha256-",
            "autotqft-r4-005-presolve-arm-result@v1", body),
        "body": body,
    }
    return _validate_arm_result(document)


def _validate_arm_result(document: dict[str, Any]) -> dict[str, Any]:
    _validate_schema(document)
    body = document["body"]
    expected = _document_id(
        "r4-005-arm-result-sha256-",
        "autotqft-r4-005-presolve-arm-result@v1", body)
    if document["result_id"] != expected:
        raise PresolveDifferentialRejected("presolve arm result identity is stale")
    SESSION.validate_snapshot_manifest(body["session_snapshot"])
    verification_rows = body["verifications"]
    expected_multiset = sorted((
        {
            "proposal": _copy_exact(row["proposal"]),
            "multiplicity": row["selected_origin_count"],
        }
        for row in verification_rows),
        key=lambda row: row["proposal"]["artifact_id"])
    if (
            body["session_snapshot"]["body"]["arm"] != body["arm"] or
            body["session_snapshot"]["body"]["solver_profile_reference"] !=
                body["profile_reference"] or
            body["session_snapshot_reference"] != CONTRACT.artifact_reference(
                body["session_snapshot"]["session_id"], SESSION.SNAPSHOT_SCHEMA,
                CI.canonical_bytes(body["session_snapshot"])) or
            body["proposal_count"] != len(body["verifications"]) or
            body["proposal_count"] != len(body["proposal_multiset"]) or
            [row["directory"] for row in verification_rows] != [
                "verification-%06d" % ordinal
                for ordinal in range(1, len(verification_rows) + 1)] or
            len({row["verification"]["artifact_id"]
                 for row in verification_rows}) != len(verification_rows) or
            len({row["proposal"]["artifact_id"]
                 for row in verification_rows}) != len(verification_rows) or
            body["proposal_multiset"] != expected_multiset or
            body["nonempty_normal_return_batch"] is not
                (body["proposal_count"] > 0) or
            body["all_returned_proposals_terminally_proved"] is not all(
                row["outcome"] == "PROVED" for row in body["verifications"])):
        raise PresolveDifferentialRejected("presolve arm result joins changed")
    return document


def _arm_complete(plan: dict, result: dict) -> dict[str, Any]:
    body = {
        "plan": _document_reference(plan, "plan_id"),
        "result": _document_reference(result, "result_id"),
        "arm": plan["body"]["arm"],
        "immutable_complete_arm_only": True,
        "partial_worker_state_reusable": False,
        "public_durable_reopen_required": True,
        **_authorities(),
    }
    document = {
        "schema": ARM_COMPLETE_SCHEMA,
        "complete_id": _document_id(
            "r4-005-arm-complete-sha256-",
            "autotqft-r4-005-presolve-arm-complete@v1", body),
        "body": body,
    }
    return _validate_schema(document)


def _run_arm_core(
        repo_token, expected_commit: str, output_token, arm: str,
        environment: dict[str, str] | None) -> dict[str, Any]:
    if arm not in _ARM_VALUES:
        raise PresolveDifferentialRejected("profiled R4_005 arm is unsupported")
    if environment is None:
        environment = dict(os.environ)
    repo = DIAGNOSTIC._require_repository(repo_token, expected_commit)
    input_context = _input_context(repo)
    controller_runtime = DIAGNOSTIC._runtime_binding(repo, environment)
    plan = _arm_plan(
        expected_commit, arm, input_context, _source_rows(repo),
        controller_runtime)
    output = _fresh_output(output_token, repo, environment)
    _write_json(output / "plan.json", plan)
    attempts = output / "attempts"
    attempts.mkdir(mode=0o700)
    _sync_directory(output)
    verifications = output / "verifications"
    verifications.mkdir(mode=0o700)
    _sync_directory(output)
    nonce = plan["plan_id"].removeprefix("r4-005-arm-plan-sha256-")
    proposal_session = None
    try:
        proposal_session = SESSION.ProfiledCausalProposalCampaignSession(
            session_nonce="r4-005-" + arm + "-" + nonce, arm=arm,
            environment=environment)
        snapshot = proposal_session.snapshot_manifest
        completed = ATTEMPT.supervise_profiled_scalar_fusion(
            input_context["reference"], input_context["raw"],
            base_directory=os.fspath(attempts),
            attempt_nonce="r4-005-" + arm + "-attempt-" + nonce,
            invocation_ordinal=1, proposal_session=proposal_session,
            environment=environment, source_mode="source_blind_discovery")
    except SESSION.ProfiledProposalCampaignUnavailable as exc:
        if exc.startup_failure is not None:
            _persist_startup_failure(
                output, plan, arm, exc.startup_failure)
        raise PresolveDifferentialUnavailable(
            "profiled producer arm did not start one fresh worker") from exc
    except ATTEMPT.CausalCategoryAttemptNonterminal as exc:
        raise PresolveDifferentialUnavailable(
            "profiled producer arm did not complete one normal-return attempt") \
            from exc
    finally:
        if proposal_session is not None:
            proposal_session.close()
    reopened = ATTEMPT.load_completed_attempt(
        os.fspath(attempts), completed.attempt_id,
        completed.terminal_manifest_id)
    verifier = None
    try:
        verifier = LOCAL_CAMPAIGN.LocalVerificationCampaignSession(
            environment=environment)
        verified = reopened.verify_many(verifier_session=verifier)
    except Exception as exc:
        raise PresolveDifferentialUnavailable(
            "profiled producer arm did not complete fresh C4 verification") \
            from exc
    finally:
        if verifier is not None:
            verifier.close()
    if len(verified) != len(reopened.proposal_ids):
        raise PresolveDifferentialRejected(
            "profiled arm verifier lost a returned proposal")
    rows = []
    for ordinal, verification in enumerate(verified, 1):
        directory_name = "verification-%06d" % ordinal
        document, reference = _persist_verification(
            verifications / directory_name, arm, verification)
        rows.append({
            "directory": directory_name,
            "reference": reference,
            "proposal": document["body"]["proposal"],
            "selected_origin_count": document["body"]["selected_origin_count"],
            "receipt": document["body"]["receipt"],
            "receipt_reference": document["body"]["receipt_reference"],
        })
    result = _arm_result(plan, snapshot, reopened, rows)
    _write_json(output / "result.json", result)
    if (
            result["body"]["proposal_count"] == 0 or
            result["body"]["all_returned_proposals_terminally_proved"] is not True):
        raise PresolveDifferentialRejected(
            "profiled arm is nonqualifying; COMPLETE was not published")
    # Reopen every durable scientific and operational closure before COMPLETE.
    _reopen_arm_core(
        output, repo, expected_commit, environment=environment,
        require_complete=False)
    complete = _arm_complete(plan, result)
    _write_json(output / "COMPLETE.json", complete)
    return _reopen_arm_core(
        output, repo, expected_commit, environment=environment,
        require_complete=True)


def _reopen_arm_core(
        root_token, repo: Path, expected_commit: str, *,
        environment: dict[str, str], require_complete: bool) -> dict[str, Any]:
    root = _direct_directory(root_token, "presolve arm root")
    if DIAGNOSTIC._require_repository(repo, expected_commit) != repo:
        raise PresolveDifferentialRejected("presolve arm repository changed")
    plan, plan_raw = _load_json(root / "plan.json", "presolve arm plan")
    result, result_raw = _load_json(root / "result.json", "presolve arm result")
    _validate_arm_plan(plan)
    _validate_arm_result(result)
    if (
            result["body"]["plan"] != CONTRACT.artifact_reference(
                plan["plan_id"], ARM_PLAN_SCHEMA, plan_raw) or
            plan["body"]["commit"] != expected_commit or
            plan["body"]["source_closure"] != _source_rows(repo) or
            plan["body"]["controller_runtime"] !=
                DIAGNOSTIC._runtime_binding(repo, environment)):
        raise PresolveDifferentialRejected(
            "presolve arm plan/result/current-source join changed")
    input_context = _input_context(repo)
    if plan["body"]["input_artifact"] != input_context["reference"]:
        raise PresolveDifferentialRejected("presolve arm input changed")
    source_map = {
        row["relative_path"]: (row["byte_count"], row["sha256"])
        for row in plan["body"]["source_closure"]}
    session_components = result["body"]["session_snapshot"]["body"][
        "components"]
    if any(
            source_map.get(row["logical_name"]) !=
                (row["byte_count"], row["sha256"])
            for row in session_components):
        raise PresolveDifferentialRejected(
            "presolve child snapshot differs from the arm source closure")
    locator = result["body"]["attempt"]
    attempts_root = _direct_directory(
        root / "attempts", "presolve arm attempt root")
    verifications_root = _direct_directory(
        root / "verifications", "presolve arm verification root")
    completed = ATTEMPT.load_completed_attempt(
        os.fspath(attempts_root), locator["attempt_id"],
        locator["terminal_manifest_id"])
    intent = completed.reopen_intent()
    terminal = completed.terminal["body"]
    returned_proposal_ids = tuple(sorted(completed.proposal_ids))
    if (
            terminal["invocation_topology_profile"] !=
                "profiled-single-f-worker-request@v2-candidate" or
            intent["body"]["mode"] != "fusion" or
            intent["body"]["invocation_ordinal"] != 1 or
            intent["body"]["producer_session_binding"] !=
                result["body"]["session_snapshot_reference"] or
            intent["body"]["input_artifacts"] != [
                plan["body"]["input_artifact"]] or
            result["body"]["proposal_count"] !=
                len(returned_proposal_ids) or
            tuple(sorted(
                row["proposal"]["artifact_id"]
                for row in result["body"]["verifications"])) !=
                returned_proposal_ids):
        raise PresolveDifferentialRejected(
            "presolve arm attempt/session/input join changed")
    expected_attempt_directory = "attempt-" + _sha256(
        locator["attempt_id"].encode("ascii"))
    if {path.name for path in attempts_root.iterdir()} != {
            expected_attempt_directory}:
        raise PresolveDifferentialRejected(
            "presolve arm attempt denominator changed")
    verification_rows = []
    expected_directories = set()
    for row in result["body"]["verifications"]:
        expected_directories.add(row["directory"])
        document = _reopen_verification(
            verifications_root / row["directory"])
        raw = CI.canonical_bytes(document)
        if (
                row["verification"] != CONTRACT.artifact_reference(
                    document["verification_id"], VERIFICATION_SCHEMA, raw) or
                row["proposal"] != document["body"]["proposal"] or
                row["selected_origin_count"] !=
                    document["body"]["selected_origin_count"] or
                row["receipt_reference"] !=
                    document["body"]["receipt_reference"] or
                row["outcome"] != document["body"]["receipt"]["body"]["outcome"]):
            raise PresolveDifferentialRejected(
                "presolve arm verification/result join changed")
        verification_rows.append(document)
    if (
            {path.name for path in verifications_root.iterdir()} !=
                expected_directories or
            result["body"]["proposal_count"] != len(verification_rows)):
        raise PresolveDifferentialRejected(
            "presolve arm verification denominator changed")
    complete = None
    complete_path = root / "COMPLETE.json"
    if require_complete:
        complete, _complete_raw = _load_json(
            complete_path, "presolve arm COMPLETE")
        _validate_schema(complete)
        expected_complete = _arm_complete(plan, result)
        if complete != expected_complete:
            raise PresolveDifferentialRejected("presolve arm COMPLETE changed")
    elif complete_path.exists():
        raise PresolveDifferentialRejected(
            "pre-COMPLETE arm reopen observed a COMPLETE root")
    allowed = {"plan.json", "result.json", "attempts", "verifications"}
    if require_complete:
        allowed.add("COMPLETE.json")
    if {path.name for path in root.iterdir()} != allowed:
        raise PresolveDifferentialRejected(
            "presolve arm root has extra or missing entries")
    return {
        "root": root,
        "plan": plan,
        "result": result,
        "complete": complete,
        "verification_documents": tuple(verification_rows),
        "public_durable_reopen_passed": True,
        "scientific_authority": False,
        "qualification_authority": False,
        "activation_authority": False,
    }


def _differential_plan(
        commit: str, off: dict[str, Any], on: dict[str, Any],
        source_rows: list[dict[str, Any]]) -> dict[str, Any]:
    if (
            off["plan"]["body"]["arm"] != "presolve_off" or
            on["plan"]["body"]["arm"] != "presolve_on"):
        raise PresolveDifferentialRejected(
            "presolve comparison received a non-presolve arm")
    body = {
        "commit": commit,
        "ring_id": "R4_005",
        "input_artifact": _copy_exact(off["plan"]["body"]["input_artifact"]),
        "presolve_off_result": _document_reference(
            off["result"], "result_id"),
        "presolve_on_result": _document_reference(on["result"], "result_id"),
        "source_closure": _copy_exact(source_rows),
        "comparison_contract": {
            "proposal_multiset_with_origin_multiplicity_exact": True,
            "full_receipt_bytes_exact_by_subject": True,
            "both_arms_nonempty": True,
            "every_returned_proposal_proved": True,
            "review_required_before_profile_activation": True,
        },
        "complete_transitive_source_closure_claimed": False,
        **_authorities(),
    }
    document = {
        "schema": DIFFERENTIAL_PLAN_SCHEMA,
        "plan_id": _document_id(
            "r4-005-differential-plan-sha256-",
            "autotqft-r4-005-presolve-differential-plan@v1", body),
        "body": body,
    }
    return _validate_schema(document)


def _receipt_map(opened: dict[str, Any]) -> dict[str, bytes]:
    values = {}
    for document in opened["verification_documents"]:
        receipt = document["body"]["receipt"]
        subject_id = receipt["body"]["subject"]["artifact_id"]
        raw = CI.canonical_bytes(receipt)
        if subject_id in values:
            raise PresolveDifferentialRejected(
                "presolve arm repeated one verifier subject")
        values[subject_id] = raw
    return values


def _differential_result(
        plan: dict[str, Any], off: dict[str, Any], on: dict[str, Any]) -> dict:
    if (
            off["plan"]["body"]["arm"] != "presolve_off" or
            on["plan"]["body"]["arm"] != "presolve_on"):
        raise PresolveDifferentialRejected(
            "presolve result received a non-presolve arm")
    off_result = off["result"]["body"]
    on_result = on["result"]["body"]
    proposal_equal = off_result["proposal_multiset"] == on_result[
        "proposal_multiset"]
    receipts_equal = _receipt_map(off) == _receipt_map(on)
    both_nonempty = (
        off_result["proposal_count"] > 0 and on_result["proposal_count"] > 0)
    all_proved = (
        off_result["all_returned_proposals_terminally_proved"] is True and
        on_result["all_returned_proposals_terminally_proved"] is True)
    satisfied = proposal_equal and receipts_equal and both_nonempty and all_proved
    body = {
        "plan": _document_reference(plan, "plan_id"),
        "presolve_off_result": _document_reference(off["result"], "result_id"),
        "presolve_on_result": _document_reference(on["result"], "result_id"),
        "proposal_multiset_exact_equal": proposal_equal,
        "full_verification_receipt_bytes_exact_equal": receipts_equal,
        "both_arms_nonempty": both_nonempty,
        "every_returned_proposal_terminally_proved": all_proved,
        "comparison_satisfied": satisfied,
        "qualification_candidate_for_human_review": satisfied,
        "profile_activation_performed": False,
        **_authorities(),
    }
    document = {
        "schema": DIFFERENTIAL_RESULT_SCHEMA,
        "result_id": _document_id(
            "r4-005-differential-result-sha256-",
            "autotqft-r4-005-presolve-differential-result@v1", body),
        "body": body,
    }
    return _validate_schema(document)


def _differential_complete(plan: dict, result: dict) -> dict:
    body = {
        "plan": _document_reference(plan, "plan_id"),
        "result": _document_reference(result, "result_id"),
        "comparison_satisfied": result["body"]["comparison_satisfied"],
        "public_durable_reopen_required": True,
        "human_review_required_before_activation": True,
        **_authorities(),
    }
    document = {
        "schema": DIFFERENTIAL_COMPLETE_SCHEMA,
        "complete_id": _document_id(
            "r4-005-differential-complete-sha256-",
            "autotqft-r4-005-presolve-differential-complete@v1", body),
        "body": body,
    }
    return _validate_schema(document)


def _compare_core(
        repo_token, expected_commit: str, off_root, on_root, output_token,
        environment: dict[str, str] | None) -> dict[str, Any]:
    if environment is None:
        environment = dict(os.environ)
    repo = DIAGNOSTIC._require_repository(repo_token, expected_commit)
    off = _reopen_arm_core(
        off_root, repo, expected_commit, environment=environment,
        require_complete=True)
    on = _reopen_arm_core(
        on_root, repo, expected_commit, environment=environment,
        require_complete=True)
    if (
            off["plan"]["body"]["arm"] != "presolve_off" or
            on["plan"]["body"]["arm"] != "presolve_on" or
            off["plan"]["body"]["input_artifact"] !=
                on["plan"]["body"]["input_artifact"] or
            off["plan"]["body"]["source_closure"] !=
                on["plan"]["body"]["source_closure"]):
        raise PresolveDifferentialRejected(
            "presolve arm roots are not one exact comparison pair")
    off_snapshot = off["result"]["body"]["session_snapshot"]["body"]
    on_snapshot = on["result"]["body"]["session_snapshot"]["body"]
    if (
            off_snapshot["implementation_snapshot_sha256"] !=
                on_snapshot["implementation_snapshot_sha256"] or
            off_snapshot["components"] != on_snapshot["components"] or
            off_snapshot["runtime_expectation"] !=
                on_snapshot["runtime_expectation"] or
            off_snapshot["startup_attestation"]["runtime"] !=
                on_snapshot["startup_attestation"]["runtime"]):
        raise PresolveDifferentialRejected(
            "presolve arms used different source or runtime closures")
    PROFILE.validate_exact_pair()
    plan = _differential_plan(
        expected_commit, off, on, _source_rows(repo))
    result = _differential_result(plan, off, on)
    output_path = Path(output_token)
    if any(_paths_overlap(output_path, opened["root"])
           for opened in (off, on)):
        raise PresolveDifferentialRejected(
            "presolve differential output overlaps an immutable arm root")
    output = _fresh_output(output_token, repo, environment)
    _write_json(output / "plan.json", plan)
    _write_json(output / "result.json", result)
    if result["body"]["comparison_satisfied"] is not True:
        raise PresolveDifferentialRejected(
            "presolve arms differ; COMPLETE was not published")
    _reopen_differential_core(
        output, repo, expected_commit, off, on, require_complete=False)
    complete = _differential_complete(plan, result)
    _write_json(output / "COMPLETE.json", complete)
    return _reopen_differential_core(
        output, repo, expected_commit, off, on, require_complete=True)


def _reopen_differential_core(
        root_token, repo: Path, expected_commit: str,
        off: dict[str, Any], on: dict[str, Any], *,
        require_complete: bool) -> dict[str, Any]:
    root = _direct_directory(root_token, "presolve differential root")
    plan, plan_raw = _load_json(root / "plan.json", "differential plan")
    result, result_raw = _load_json(root / "result.json", "differential result")
    _validate_schema(plan)
    _validate_schema(result)
    complete_path = root / "COMPLETE.json"
    complete = None
    if require_complete:
        complete, _complete_raw = _load_json(
            complete_path, "differential COMPLETE")
        _validate_schema(complete)
    elif complete_path.exists():
        raise PresolveDifferentialRejected(
            "pre-COMPLETE differential reopen observed a COMPLETE root")
    expected_plan = _differential_plan(
        expected_commit, off, on, _source_rows(repo))
    if (
            plan != expected_plan or
            result["body"]["plan"] != CONTRACT.artifact_reference(
                plan["plan_id"], DIFFERENTIAL_PLAN_SCHEMA, plan_raw) or
            result != _differential_result(plan, off, on)):
        raise PresolveDifferentialRejected(
            "presolve differential durable closure changed")
    expected_names = {"plan.json", "result.json"}
    if require_complete:
        expected_names.add("COMPLETE.json")
        if (
                complete != _differential_complete(plan, result) or
                complete["body"]["result"] != CONTRACT.artifact_reference(
                    result["result_id"], DIFFERENTIAL_RESULT_SCHEMA,
                    result_raw)):
            raise PresolveDifferentialRejected(
                "presolve differential COMPLETE join changed")
    if {path.name for path in root.iterdir()} != expected_names:
        raise PresolveDifferentialRejected(
            "presolve differential root has extra or missing entries")
    return {
        "plan": plan,
        "result": result,
        "complete": complete,
        "public_durable_reopen_passed": True,
        "scientific_authority": False,
        "qualification_authority": False,
        "activation_authority": False,
    }


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-arm", choices=_ARM_VALUES)
    parser.add_argument("--compare", action="store_true")
    parser.add_argument("--repo")
    parser.add_argument("--expected-commit")
    parser.add_argument("--output-dir")
    parser.add_argument("--presolve-off-root")
    parser.add_argument("--presolve-on-root")
    return parser


def _main_core(argv, run_arm_public, compare_public) -> int:
    arguments = _parser().parse_args(argv)
    if arguments.run_arm is None and not arguments.compare:
        print(
            "UNRUN: R4_005 profiled arms/presolve comparison require "
            "explicit opt-in")
        return 0
    if arguments.run_arm is not None and arguments.compare:
        raise PresolveDifferentialRejected(
            "presolve arm and comparison modes are mutually exclusive")
    for value in (
            arguments.repo, arguments.expected_commit, arguments.output_dir):
        if not value:
            raise PresolveDifferentialRejected(
                "presolve differential explicit path/commit argument is absent")
    if arguments.run_arm is not None:
        if arguments.presolve_off_root or arguments.presolve_on_root:
            raise PresolveDifferentialRejected(
                "presolve arm run received comparison roots")
        run_arm_public(
            arguments.repo, arguments.expected_commit,
            arguments.output_dir, arguments.run_arm)
    else:
        if not arguments.presolve_off_root or not arguments.presolve_on_root:
            raise PresolveDifferentialRejected(
                "presolve comparison requires two COMPLETE arm roots")
        compare_public(
            arguments.repo, arguments.expected_commit,
            arguments.presolve_off_root, arguments.presolve_on_root,
            arguments.output_dir)
    return 0


def _make_guard():
    local = (
        _sha256, _copy_exact, _authorities, _profile_contract, _document_id,
        _document_reference, _sync_directory, _write_new, _write_json,
        _startup_failure_document, _persist_startup_failure,
        _load_json, _schema_validator, _validate_schema, _file_row,
        _source_rows, _input_context, _paths_overlap, _direct_directory,
        _fresh_output,
        _artifact_references, _reference_matches, _verification_document,
        _validate_verification_document, _persist_verification,
        _reopen_verification, _arm_plan, _validate_arm_plan, _arm_result,
        _validate_arm_result, _arm_complete, _run_arm_core,
        _reopen_arm_core, _differential_plan, _receipt_map,
        _differential_result, _differential_complete, _compare_core,
        _reopen_differential_core, _parser, _main_core,
    )
    def function_state(function):
        inner = getattr(function, "__wrapped__", function)
        return (
            function.__name__, function, inner, inner.__code__,
            inner.__defaults__, inner.__kwdefaults__)

    def external_bindings():
        profiled_type = SESSION.ProfiledCausalProposalCampaignSession
        completed_type = ATTEMPT.CompletedCausalCategoryAttempt
        verifier_type = LOCAL_CAMPAIGN.LocalVerificationCampaignSession
        return (
            CI.canonical_bytes, CI.canonical_json, CI.loads_exact_json,
            hashlib.sha256,
            RANK4_MANIFEST.load_cohort, DIAGNOSTIC._require_repository,
            DIAGNOSTIC._ring_spec, DIAGNOSTIC._runtime_binding,
            ATTEMPT.supervise_profiled_scalar_fusion,
            ATTEMPT.load_completed_attempt,
            ATTEMPT.reopen_completed_attempt_intent,
            ATTEMPT.ArchiveQualifiedProposalVerification,
            completed_type, completed_type.reopen_intent,
            completed_type.verify_many,
            profiled_type, profiled_type.__init__, profiled_type.execute,
            profiled_type._startup_failure_observation,
            profiled_type.close, profiled_type.session_id.fget,
            profiled_type.snapshot_manifest.fget,
            SESSION._profile_contract, SESSION.validate_snapshot_manifest,
            PROFILE.profile_document, PROFILE.profile_reference,
            PROFILE.validate_profile_document, PROFILE.validate_exact_pair,
            PROFILE.build_profiled_environment,
            PROFILE.validate_profiled_environment,
            EXACT_PROFILE.profile_document, EXACT_PROFILE.profile_reference,
            EXACT_PROFILE.validate_profile_document,
            EXACT_PROFILE.validate_exact_pair,
            EXACT_PROFILE.build_profiled_environment,
            EXACT_PROFILE.validate_profiled_environment,
            TORIC_PROFILE.profile_document, TORIC_PROFILE.profile_reference,
            TORIC_PROFILE.validate_profile_document,
            TORIC_PROFILE.validate_toric_successor,
            TORIC_PROFILE.build_profiled_environment,
            TORIC_PROFILE.validate_profiled_environment,
            verifier_type, verifier_type.__init__,
            verifier_type.execute_primary_batch, verifier_type.close,
            BATCH_ARCHIVE.loads_selection_qualification,
            CONTRACT.artifact_reference, CONTRACT.document_reference,
            CONTRACT.validate_verification_receipt,
            jsonschema.Draft202012Validator,
            jsonschema.Draft202012Validator.check_schema.__func__,
            jsonschema.Draft202012Validator.validate,
            os.open, os.write, os.fsync, os.close, os.fspath,
            os.path.abspath, os.path.realpath, os.path.commonpath,
            Path.read_bytes, Path.mkdir, Path.iterdir, Path.resolve,
            Path.is_absolute, Path.exists, Path.is_symlink, Path.is_file,
            Path.is_dir,
        )

    local_state = tuple(function_state(function) for function in local)
    external_state = external_bindings()
    external_function_state = tuple(
        function_state(function) for function in external_state
        if hasattr(getattr(function, "__wrapped__", function), "__code__"))
    constants = (
        tuple(PROFILE.ARMS), tuple(EXACT_PROFILE.ARMS),
        tuple(TORIC_PROFILE.ARMS),
        tuple(_ARM_VALUES),
        tuple(_SOURCE_FILES), tuple(_AUTHORITY_FIELDS),
        ARM_PLAN_SCHEMA, ARM_RESULT_SCHEMA, ARM_COMPLETE_SCHEMA,
        STARTUP_FAILURE_SCHEMA, STARTUP_STDERR_SCHEMA,
        VERIFICATION_SCHEMA, DIFFERENTIAL_PLAN_SCHEMA,
        DIFFERENTIAL_RESULT_SCHEMA, DIFFERENTIAL_COMPLETE_SCHEMA,
        os.fspath(SCHEMA_PATH),
    )

    def guard() -> None:
        if _require_callpoints is not guard:
            raise PresolveDifferentialRejected(
                "presolve differential guard binding changed")
        for name, function, inner, code, defaults, kwdefaults in local_state:
            current_inner = getattr(function, "__wrapped__", function)
            if (
                    globals().get(name) is not function or
                    current_inner is not inner or
                    current_inner.__code__ is not code or
                    current_inner.__defaults__ != defaults or
                    current_inner.__kwdefaults__ != kwdefaults):
                raise PresolveDifferentialRejected(
                    "presolve differential local callpoint changed: " + name)
        for name, function, inner, code, defaults, kwdefaults in (
                external_function_state):
            current_inner = getattr(function, "__wrapped__", function)
            if (
                    current_inner is not inner or
                    current_inner.__code__ is not code or
                    current_inner.__defaults__ != defaults or
                    current_inner.__kwdefaults__ != kwdefaults):
                raise PresolveDifferentialRejected(
                    "presolve differential external function changed: " +
                    name)
        current_external = external_bindings()
        if current_external != external_state or constants != (
                tuple(PROFILE.ARMS), tuple(EXACT_PROFILE.ARMS),
                tuple(TORIC_PROFILE.ARMS),
                tuple(_ARM_VALUES),
                tuple(_SOURCE_FILES),
                tuple(_AUTHORITY_FIELDS), ARM_PLAN_SCHEMA, ARM_RESULT_SCHEMA,
                ARM_COMPLETE_SCHEMA, STARTUP_FAILURE_SCHEMA,
                STARTUP_STDERR_SCHEMA, VERIFICATION_SCHEMA,
                DIFFERENTIAL_PLAN_SCHEMA, DIFFERENTIAL_RESULT_SCHEMA,
                DIFFERENTIAL_COMPLETE_SCHEMA, os.fspath(SCHEMA_PATH)):
            raise PresolveDifferentialRejected(
                "presolve differential external callpoint or constant changed")

    return guard


_require_callpoints = _make_guard()
del _make_guard


def _make_public(run_core, compare_core, reopen_arm_core,
                 reopen_differential_core, guard):
    public_state = None

    def require_public_bindings():
        for name, function, code, defaults, kwdefaults in public_state:
            if (
                    globals().get(name) is not function or
                    function.__code__ is not code or
                    function.__defaults__ != defaults or
                    tuple(sorted((function.__kwdefaults__ or {}).items())) !=
                        kwdefaults):
                raise PresolveDifferentialRejected(
                    "presolve differential public binding changed: " + name)

    def run_arm(
            repo, expected_commit, output_dir, arm, *, environment=None):
        require_public_bindings()
        guard()
        return run_core(repo, expected_commit, output_dir, arm, environment)

    def compare_arms(
            repo, expected_commit, presolve_off_root, presolve_on_root,
            output_dir, *, environment=None):
        require_public_bindings()
        guard()
        return compare_core(
            repo, expected_commit, presolve_off_root, presolve_on_root,
            output_dir, environment)

    def reopen_arm(root, *, repo, expected_commit, environment=None):
        require_public_bindings()
        guard()
        if environment is None:
            environment = dict(os.environ)
        checked = DIAGNOSTIC._require_repository(repo, expected_commit)
        return reopen_arm_core(
            root, checked, expected_commit, environment=environment,
            require_complete=True)

    def reopen_differential(
            root, *, presolve_off_root, presolve_on_root, repo,
            expected_commit, environment=None):
        require_public_bindings()
        guard()
        if environment is None:
            environment = dict(os.environ)
        checked = DIAGNOSTIC._require_repository(repo, expected_commit)
        off = reopen_arm_core(
            presolve_off_root, checked, expected_commit,
            environment=environment, require_complete=True)
        on = reopen_arm_core(
            presolve_on_root, checked, expected_commit,
            environment=environment, require_complete=True)
        return reopen_differential_core(
            root, checked, expected_commit, off, on,
            require_complete=True)

    public_state = tuple(
        (
            function.__name__, function, function.__code__,
            function.__defaults__,
            tuple(sorted((function.__kwdefaults__ or {}).items())),
        )
        for function in (
            run_arm, compare_arms, reopen_arm, reopen_differential))
    return run_arm, compare_arms, reopen_arm, reopen_differential


(run_arm, compare_arms, reopen_arm, reopen_differential) = _make_public(
    _run_arm_core, _compare_core, _reopen_arm_core,
    _reopen_differential_core, _require_callpoints)
del _make_public


def _make_main(main_core, run_public, compare_public, guard):
    main_state = None

    def main(argv=None) -> int:
        if (
                globals().get("main") is not main or
                (main.__code__, main.__defaults__, main.__kwdefaults__) !=
                    main_state):
            raise PresolveDifferentialRejected(
                "presolve differential main changed")
        guard()
        return main_core(
            argv, run_public, compare_public)
    main_state = (main.__code__, main.__defaults__, main.__kwdefaults__)
    return main


main = _make_main(_main_core, run_arm, compare_arms, _require_callpoints)
del _make_main


if __name__ == "__main__":
    sys.exit(main())
