#!/usr/bin/env python3
"""Claim-neutral exact checkpoint for the interrupted rank-four search.

The interrupted run published forty-four complete normal-return attempt
archives and one dispatched intent for operational request ordinal 45.  This module
does not reinterpret that prefix as a category result.  It deeply reopens the
intent, terminal, and normal-return-batch closures, fixes their exact request
order against the complete released rank-four cohort, and returns a sealed
process-local continuation capability.

The capability records enough transport state to start a *new* worker at the
same exact implementation snapshot and retry the nonterminal request as
operational ordinal 46 under a distinct attempt identity.  That retry maps to
scientific cohort position 45; the already allocated operational ordinal 45
is never reused.  It does not recover the dead process, verifier
receipts, live category objects, validity, SP2 identity, coverage, or any
scientific authority.  A future completed continuation must still rebuild and
verify every scientific receipt, retain the complete ten-record/214-N
denominator, and pass an exact uninterrupted-versus-resumed scientific
projection differential before activation.

This candidate stops at checkpoint/plan validation.  It does not implement a
fresh-output continuation runner or claim that operational request 46 has
executed.
"""

from __future__ import annotations

import hashlib
import os
import re
from typing import Any

import jsonschema

import canonical_identity as CI
import causal_discovery_bounded_rank4_runner as RANK4
import closed_artifact_archive as ARCHIVE
import solver_verifier_causal_category_attempt as ATTEMPT
import solver_verifier_causal_proposal_campaign as PROPOSAL
import solver_verifier_contract as CONTRACT


_PRODUCTION_HASHLIB_SHA256 = hashlib.sha256
_PRODUCTION_CI_CANONICAL_BYTES = CI.canonical_bytes
_PRODUCTION_CI_CANONICAL_JSON = CI.canonical_json
_PRODUCTION_CI_LOADS_EXACT_JSON = CI.loads_exact_json
_PRODUCTION_JSONSCHEMA_VALIDATOR = jsonschema.Draft202012Validator


CHECKPOINT_SCHEMA = (
    "causal-discovery-bounded-rank4-resume-checkpoint@v1-candidate")
CHECKPOINT_AUTHORITY = (
    "exact_interrupted_attempt_prefix_replay_and_continuation_state_only_no_"
    "scientific_verdict_validity_identity_coverage_or_result_authority")
ATTEMPT_COUNT = 45
COMPLETED_REQUEST_COUNT = 44
COMPLETED_FUSION_COUNT = 4
COMPLETED_BRAIDING_COUNT = 40
NONTERMINAL_GLOBAL_REQUEST_ORDINAL = 45
NEXT_GLOBAL_REQUEST_ORDINAL = 46
RESUMED_SCIENTIFIC_REQUEST_ORDINAL = 45
NEXT_RING_ID = "R4_005"

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "causal_discovery_bounded_rank4_resume_v1_candidate.schema.json")
_FROZEN_REPOSITORY_ROOT = os.path.realpath(REPO)
_ATTEMPT_DIRECTORY_PATTERN = re.compile(r"^attempt-[0-9a-f]{64}$")

# This is the exact observed archive-atomic prefix of the interrupted run.
# It freezes an operational recovery proposition, not an outcome-selected
# scientific subset.
_PREFIX_LAYOUT = (
    (1, "R4_001", 8),
    (10, "R4_002", 8),
    (19, "R4_003", 4),
    (24, "R4_004", 20),
    (45, "R4_005", None),
)

_FALSE_AUTHORITIES = (
    "scientific_authority",
    "verdict_authority",
    "object_validity_authority",
    "identity_authority",
    "category_identity_authority",
    "candidate_search_completeness_authority",
    "coverage_authority",
    "solution_family_exhaustion_authority",
    "global_equivalence_quotient_authority",
    "resume_execution_provenance_authority",
    "uninterrupted_equivalence_authority",
    "result_authority",
    "own_canon_reference_authority",
    "three_database_comparison_authority",
    "novelty_authority",
    "admission_authority",
    "release_authority",
    "current_view_authority",
    "writer_authority",
    "product_authority",
    "census_authority",
    "genesis_authority",
)


class BoundedRank4ResumeRejected(ValueError):
    """A checkpoint document, caller, or authority boundary is malformed."""


class BoundedRank4ResumeUnavailable(RuntimeError):
    """The exact interrupted prefix is missing, changed, or unavailable."""


def _sha256(raw: bytes) -> str:
    return _PRODUCTION_HASHLIB_SHA256(raw).hexdigest()


def _copy_exact(value: Any) -> Any:
    try:
        return _PRODUCTION_CI_LOADS_EXACT_JSON(
            _PRODUCTION_CI_CANONICAL_JSON(value))
    except (TypeError, ValueError) as exc:
        raise BoundedRank4ResumeRejected(
            "rank-four resume value is not exact JSON") from exc


def _canonical_bytes(value: Any) -> bytes:
    try:
        return _PRODUCTION_CI_CANONICAL_BYTES(value)
    except (TypeError, ValueError) as exc:
        raise BoundedRank4ResumeRejected(
            "rank-four resume value is not canonicalizable") from exc


def _require_repository(
        repo: str = REPO,
        _expected_root: str = _FROZEN_REPOSITORY_ROOT) -> str:
    try:
        caller = os.path.realpath(os.fspath(repo))
        prototype = os.path.join(_expected_root, "prototype")
        current = (
            os.path.realpath(__file__),
            os.path.realpath(RANK4.__file__),
            os.path.realpath(ATTEMPT.__file__),
            os.path.realpath(PROPOSAL.__file__),
            os.path.realpath(CONTRACT.__file__),
        )
        expected = (
            os.path.join(
                prototype, "causal_discovery_bounded_rank4_resume.py"),
            os.path.join(
                prototype, "causal_discovery_bounded_rank4_runner.py"),
            os.path.join(
                prototype, "solver_verifier_causal_category_attempt.py"),
            os.path.join(
                prototype, "solver_verifier_causal_proposal_campaign.py"),
            os.path.join(prototype, "solver_verifier_contract.py"),
        )
    except (AttributeError, TypeError, ValueError) as exc:
        raise BoundedRank4ResumeRejected(
            "rank-four resume repository binding is malformed") from exc
    if (
            caller != _expected_root or
            os.path.realpath(REPO) != _expected_root or
            os.path.realpath(RANK4.REPO) != _expected_root or
            os.path.realpath(_HERE) != prototype or current != expected or
            os.path.realpath(SCHEMA_PATH) != os.path.join(
                prototype, "schemas",
                "causal_discovery_bounded_rank4_resume_v1_candidate."
                "schema.json")):
        raise BoundedRank4ResumeRejected(
            "rank-four resume modules do not share the caller repository")
    return caller


def _read_regular(path: str, label: str) -> bytes:
    try:
        if os.path.islink(path) or not os.path.isfile(path):
            raise OSError(label + " is not a regular file")
        with open(path, "rb") as handle:
            return handle.read()
    except OSError as exc:
        raise BoundedRank4ResumeUnavailable(label + " is unavailable") \
            from exc


def _exact_directory(path: str, label: str) -> str:
    try:
        direct = os.path.abspath(os.fspath(path))
        resolved = os.path.realpath(direct)
    except (TypeError, ValueError) as exc:
        raise BoundedRank4ResumeRejected(label + " path is malformed") \
            from exc
    if direct != resolved or os.path.islink(direct) or not os.path.isdir(direct):
        raise BoundedRank4ResumeUnavailable(
            label + " is missing or traverses a symlink")
    return resolved


def _interrupted_attempt_root(output_dir: str, repo: str) -> str:
    output = _exact_directory(output_dir, "interrupted rank-four output")
    if os.path.commonpath([repo, output]) == repo:
        raise BoundedRank4ResumeRejected(
            "interrupted rank-four output is inside the repository")
    try:
        entries = set(os.listdir(output))
    except OSError as exc:
        raise BoundedRank4ResumeUnavailable(
            "interrupted rank-four output cannot be listed") from exc
    if entries != {RANK4.ATTEMPT_DIRECTORY}:
        raise BoundedRank4ResumeUnavailable(
            "interrupted rank-four output changed its exact partial layout")
    return _exact_directory(
        os.path.join(output, RANK4.ATTEMPT_DIRECTORY),
        "interrupted rank-four attempt store")


def _archive_manifest_id(directory: str, label: str) -> str:
    root_directory = _exact_directory(
        os.path.join(directory, "roots"), label + " root directory")
    _exact_directory(
        os.path.join(directory, "objects"), label + " object directory")
    try:
        root_names = os.listdir(root_directory)
        directory_entries = set(os.listdir(directory))
    except OSError as exc:
        raise BoundedRank4ResumeUnavailable(
            label + " archive layout is unavailable") from exc
    if directory_entries != {"objects", "roots"} or len(root_names) != 1:
        raise BoundedRank4ResumeUnavailable(
            label + " archive does not contain exactly one closed root")
    root_path = os.path.join(root_directory, root_names[0])
    raw = _read_regular(root_path, label + " manifest root")
    try:
        document = _PRODUCTION_CI_LOADS_EXACT_JSON(raw.decode("utf-8"))
        if _PRODUCTION_CI_CANONICAL_BYTES(document) != raw:
            raise ValueError("noncanonical manifest")
        manifest_id = document["manifest_id"]
        if (
                document["schema"] != ATTEMPT.CLOSURE.MANIFEST_SCHEMA or
                not isinstance(manifest_id, str) or not manifest_id):
            raise ValueError("wrong manifest profile")
        expected_path = _PRODUCTION_ARCHIVE_ROOT_PATH(
            root_directory, manifest_id)
    except (KeyError, TypeError, UnicodeError, ValueError) as exc:
        raise BoundedRank4ResumeUnavailable(
            label + " manifest root changed") from exc
    if expected_path != root_path:
        raise BoundedRank4ResumeUnavailable(
            label + " manifest root address changed")
    return manifest_id


def _load_intent(attempt_directory: str) -> dict[str, Any]:
    intent_directory = _exact_directory(
        os.path.join(attempt_directory, "intent"), "attempt intent")
    intent_manifest_id = _archive_manifest_id(
        intent_directory, "attempt intent")
    try:
        session = _PRODUCTION_ATTEMPT_OPEN_ARCHIVE_SESSION(
            _PRODUCTION_ATTEMPT_INTENT_REGISTRY())
        closure = session.load(intent_directory, intent_manifest_id)
        intent, request = _PRODUCTION_ATTEMPT_VALIDATE_LOADED_INTENT(closure)
        if closure.root_ids != (intent["attempt_id"],):
            raise ValueError("intent root identity changed")
        session_reference = intent["body"]["producer_session_binding"]
        if session_reference is None:
            raise ValueError("persistent session binding is absent")
        snapshot_raw = closure.artifact_bytes(
            session_reference["artifact_id"])
        snapshot = _PRODUCTION_PROPOSAL_LOADS_SNAPSHOT(snapshot_raw)
        if _PRODUCTION_CONTRACT_ARTIFACT_REFERENCE(
                snapshot["session_id"], PROPOSAL.SNAPSHOT_SCHEMA,
                snapshot_raw) != session_reference:
            raise ValueError("session snapshot reference changed")
        receipt = None
        upstream = intent["body"]["upstream_parent_binding"]
        if upstream is not None:
            receipt_reference = upstream["positive_parent_receipt"]
            receipt_raw = closure.artifact_bytes(
                receipt_reference["artifact_id"])
            receipt = _PRODUCTION_CI_LOADS_EXACT_JSON(
                receipt_raw.decode("utf-8"))
            if (
                    _PRODUCTION_CI_CANONICAL_BYTES(receipt) != receipt_raw or
                    _PRODUCTION_CONTRACT_ARTIFACT_REFERENCE(
                        receipt["receipt_id"], CONTRACT.RECEIPT_SCHEMA,
                        receipt_raw) != receipt_reference):
                raise ValueError("positive parent receipt bytes changed")
            _PRODUCTION_CONTRACT_VALIDATE_RECEIPT(receipt)
    except (ATTEMPT.CausalCategoryAttemptRejected,
            PROPOSAL.CausalProposalCampaignRejected, KeyError, OSError,
            TypeError, ValueError) as exc:
        raise BoundedRank4ResumeUnavailable(
            "attempt intent closure is missing or changed") from exc
    return {
        "intent_manifest_id": intent_manifest_id,
        "intent": intent,
        "request": request,
        "snapshot": snapshot,
        "snapshot_raw": snapshot_raw,
        "positive_parent_receipt": receipt,
    }


def _load_attempt(attempt_directory: str) -> dict[str, Any]:
    try:
        entries = set(os.listdir(attempt_directory))
    except OSError as exc:
        raise BoundedRank4ResumeUnavailable(
            "attempt directory cannot be listed") from exc
    if entries not in ({"intent"}, {"intent", "batch", "terminal"}):
        raise BoundedRank4ResumeUnavailable(
            "attempt is neither one intent nor one closed normal return")
    loaded = _load_intent(attempt_directory)
    intent = loaded["intent"]
    expected_name = "attempt-" + _sha256(
        intent["attempt_id"].encode("ascii"))
    if os.path.basename(attempt_directory) != expected_name:
        raise BoundedRank4ResumeUnavailable(
            "attempt directory address differs from its exact intent")
    loaded["completed"] = entries == {"intent", "batch", "terminal"}
    if not loaded["completed"]:
        loaded["terminal_manifest_id"] = None
        loaded["terminal_reference"] = None
        loaded["batch_manifest_id"] = None
        loaded["proposal_ids"] = None
        return loaded
    terminal_directory = _exact_directory(
        os.path.join(attempt_directory, "terminal"), "attempt terminal")
    terminal_manifest_id = _archive_manifest_id(
        terminal_directory, "attempt terminal")
    _archive_manifest_id(
        _exact_directory(
            os.path.join(attempt_directory, "batch"), "attempt batch"),
        "attempt batch")
    try:
        completed = _PRODUCTION_ATTEMPT_LOAD_COMPLETED(
            os.path.dirname(attempt_directory), intent["attempt_id"],
            terminal_manifest_id)
        terminal = completed.terminal
        terminal_raw = _PRODUCTION_CI_CANONICAL_BYTES(terminal)
        terminal_reference = _PRODUCTION_ATTEMPT_TERMINAL_REFERENCE(terminal)
        if (
                terminal["body"]["intent_archive_manifest_id"] !=
                    loaded["intent_manifest_id"] or
                terminal["body"]["attempt_id"] != intent["attempt_id"] or
                terminal["body"]["request_reference"] !=
                    intent["body"]["request_reference"]):
            raise ValueError("completed attempt changed its intent join")
    except (ATTEMPT.CausalCategoryAttemptRejected, KeyError, OSError,
            TypeError, ValueError) as exc:
        raise BoundedRank4ResumeUnavailable(
            "completed attempt closure is missing or changed") from exc
    loaded.update({
        "terminal_manifest_id": terminal_manifest_id,
        "terminal_reference": terminal_reference,
        "batch_manifest_id": terminal["body"]["batch_archive_manifest_id"],
        "proposal_ids": list(completed.proposal_ids),
    })
    return loaded


def _current_snapshot(snapshot: dict[str, Any]) -> bytes:
    try:
        _sources, rows, digest = _PRODUCTION_PROPOSAL_SNAPSHOT_SOURCES()
        expected = {
            "schema": PROPOSAL.SNAPSHOT_SCHEMA,
            "session_profile": PROPOSAL.SESSION_PROFILE,
            "session_nonce": snapshot["session_nonce"],
            "session_id": snapshot["session_id"],
            "implementation_snapshot_sha256": digest,
            "components": [
                {
                    "logical_name": relative,
                    "byte_count": byte_count,
                    "sha256": file_digest,
                }
                for relative, byte_count, file_digest in rows
            ],
            "scientific_authority": False,
            "coverage_authority": False,
            "identity_authority": False,
            "writer_authority": False,
            "product_authority": False,
        }
        _PRODUCTION_PROPOSAL_VALIDATE_SNAPSHOT(expected)
    except (KeyError, OSError, TypeError, ValueError,
            PROPOSAL.CausalProposalCampaignRejected,
            PROPOSAL.CausalProposalCampaignUnavailable) as exc:
        raise BoundedRank4ResumeUnavailable(
            "current proposer snapshot cannot be reconstructed") from exc
    return _PRODUCTION_CI_CANONICAL_BYTES(expected)


def _expected_layout() -> dict[int, tuple[str, str, int | None]]:
    layout: dict[int, tuple[str, str, int | None]] = {}
    for fusion_ordinal, ring_id, child_count in _PREFIX_LAYOUT:
        layout[fusion_ordinal] = (ring_id, "fusion", None)
        if child_count is not None:
            for parent_ordinal in range(1, child_count + 1):
                layout[fusion_ordinal + parent_ordinal] = (
                    ring_id, "braiding", parent_ordinal)
    return layout


def _validate_attempt_sequence(
        attempts: list[dict[str, Any]], cohort: dict[str, Any]) -> None:
    if len(attempts) != ATTEMPT_COUNT:
        raise BoundedRank4ResumeUnavailable(
            "interrupted attempt store no longer has exactly 45 attempts")
    expected_layout = _expected_layout()
    ordinals = [row["intent"]["body"]["invocation_ordinal"]
                for row in attempts]
    if ordinals != list(range(1, ATTEMPT_COUNT + 1)):
        raise BoundedRank4ResumeUnavailable(
            "interrupted attempts changed their global ordinal sequence")
    if set(expected_layout) != set(ordinals):
        raise BoundedRank4ResumeUnavailable(
            "interrupted prefix layout is incomplete")
    session_raw = attempts[0]["snapshot_raw"]
    session_reference = attempts[0]["intent"]["body"][
        "producer_session_binding"]
    if _current_snapshot(attempts[0]["snapshot"]) != session_raw:
        raise BoundedRank4ResumeUnavailable(
            "current proposer implementation differs from the interruption")
    rings = {row["ring_id"]: row for row in cohort["rings"]}
    fusion_by_ring: dict[str, dict[str, Any]] = {}
    for loaded in attempts:
        body = loaded["intent"]["body"]
        ordinal = body["invocation_ordinal"]
        ring_id, role, parent_ordinal = expected_layout[ordinal]
        ring = rings[ring_id]
        nonce_root = ring["input_reference"]["sha256"][:20]
        expected_nonce = (
            "rank4-bounded-%s-f-%s" % (ring_id.lower(), nonce_root)
            if role == "fusion" else
            "rank4-bounded-%s-r-%06d-%s" % (
                ring_id.lower(), parent_ordinal, nonce_root))
        if (
                loaded["snapshot_raw"] != session_raw or
                body["producer_session_binding"] != session_reference or
                body["attempt_nonce"] != expected_nonce or
                body["retry_of_attempt_id"] is not None or
                body["lane"] != "category_coordinates" or
                body["mode"] != role or
                body["source_mode"] != "source_blind_discovery" or
                loaded["request"]["body"]["input_artifacts"] !=
                    body["input_artifacts"] or
                loaded["request"]["body"]["source_mode"] !=
                    "source_blind_discovery"):
            raise BoundedRank4ResumeUnavailable(
                "interrupted request/session/nonce binding changed")
        if role == "fusion":
            if (
                    body["solver_route_profile"] !=
                        "scalar-pentagon-normal-return-batch@v1" or
                    body["input_artifacts"] != [ring["input_reference"]] or
                    body["upstream_parent_binding"] is not None or
                    loaded["request"]["body"]["exact_coordinate_domain"] !=
                        ring["input_reference"]):
                raise BoundedRank4ResumeUnavailable(
                    "interrupted fusion request differs from its cohort N")
            fusion_by_ring[ring_id] = loaded
        else:
            fusion = fusion_by_ring.get(ring_id)
            upstream = body["upstream_parent_binding"]
            if fusion is None or not fusion["completed"] or upstream is None:
                raise BoundedRank4ResumeUnavailable(
                    "interrupted braiding request lacks its closed F parent")
            receipt = loaded["positive_parent_receipt"]
            if (
                    body["solver_route_profile"] !=
                        "scalar-hexagon-normal-return-batch@v1" or
                    upstream["parent_attempt_id"] !=
                        fusion["intent"]["attempt_id"] or
                    upstream["parent_attempt_terminal"] !=
                        fusion["terminal_reference"] or
                    parent_ordinal > len(fusion["proposal_ids"]) or
                    upstream["parent_presentation"]["artifact_id"] !=
                        fusion["proposal_ids"][parent_ordinal - 1] or
                    body["input_artifacts"] != [
                        upstream["parent_presentation"],
                        upstream["positive_parent_receipt"]] or
                    receipt is None or
                    receipt["body"]["outcome"] != "PROVED" or
                    receipt["body"]["subject"] !=
                        upstream["parent_presentation"] or
                    loaded["request"]["body"]["exact_coordinate_domain"] !=
                        upstream["parent_presentation"]):
                raise BoundedRank4ResumeUnavailable(
                    "interrupted braiding request changed its exact F parent")
    for _fusion_ordinal, ring_id, child_count in _PREFIX_LAYOUT[:4]:
        fusion = fusion_by_ring[ring_id]
        if len(fusion["proposal_ids"]) != child_count:
            raise BoundedRank4ResumeUnavailable(
                "closed F batch size differs from its complete R fanout")
    if (
            any(not row["completed"] for row in attempts[:44]) or
            attempts[44]["completed"] or
            attempts[44]["intent"]["body"]["mode"] != "fusion" or
            attempts[44]["intent"]["body"]["input_artifacts"] != [
                rings[NEXT_RING_ID]["input_reference"]]):
        raise BoundedRank4ResumeUnavailable(
            "the unique ordinal-45 R4_005 nonterminal boundary changed")


def _implementation_binding(repo: str) -> dict[str, Any]:
    files = (
        "prototype/causal_discovery_bounded_rank4_resume.py",
        "prototype/schemas/"
        "causal_discovery_bounded_rank4_resume_v1_candidate.schema.json",
    )
    rows = []
    for relative in files:
        raw = _read_regular(os.path.join(repo, *relative.split("/")), relative)
        rows.append({
            "relative_path": relative,
            "byte_count": len(raw),
            "sha256": _sha256(raw),
        })
    return {
        "profile": "causal-discovery-bounded-rank4-resume@candidate-v1",
        "files": rows,
        "complete_transitive_component_closure_claimed": False,
    }


def _checkpoint_id(body: dict[str, Any]) -> str:
    return "causal-discovery-bounded-rank4-resume-sha256-" + _sha256(
        b"autoTQFT\0bounded-rank4-resume@v1\0" + _canonical_bytes(body))


def _checkpoint_document(
        attempts: list[dict[str, Any]], cohort: dict[str, Any], repo: str):
    closed_rows = []
    for loaded in attempts[:COMPLETED_REQUEST_COUNT]:
        body = loaded["intent"]["body"]
        closed_rows.append({
            "global_request_ordinal": body["invocation_ordinal"],
            "mode": body["mode"],
            "attempt_id": loaded["intent"]["attempt_id"],
            "intent_manifest_id": loaded["intent_manifest_id"],
            "terminal_manifest_id": loaded["terminal_manifest_id"],
            "batch_manifest_id": loaded["batch_manifest_id"],
            "proposal_count": len(loaded["proposal_ids"]),
            "request_reference": _copy_exact(body["request_reference"]),
            "terminal_reference": _copy_exact(
                loaded["terminal_reference"]),
        })
    pending = attempts[COMPLETED_REQUEST_COUNT]
    pending_body = pending["intent"]["body"]
    session = attempts[0]["snapshot"]
    body = {
        "authority": CHECKPOINT_AUTHORITY,
        "implementation": _implementation_binding(repo),
        "source_mode": "source_blind_discovery",
        "cohort_profile": cohort["profile"],
        "rank4_manifest_id": cohort["rank4_manifest_id"],
        "declared_complete_record_count": 10,
        "declared_complete_nonzero_n_count": 214,
        "interrupted_prefix": {
            "attempt_count": ATTEMPT_COUNT,
            "completed_request_count": COMPLETED_REQUEST_COUNT,
            "completed_fusion_count": COMPLETED_FUSION_COUNT,
            "completed_braiding_count": COMPLETED_BRAIDING_COUNT,
            "global_request_ordinals": list(
                range(1, COMPLETED_REQUEST_COUNT + 1)),
            "closed_attempts": closed_rows,
            "all_closed_attempts_deeply_reopened": True,
            "all_closed_batches_normal_return_archive_atomic": True,
            "scientific_receipts_recomputed": False,
            "scientific_dispositions_recovered": False,
        },
        "nonterminal_request": {
            "global_request_ordinal": NONTERMINAL_GLOBAL_REQUEST_ORDINAL,
            "ring_id": NEXT_RING_ID,
            "mode": "fusion",
            "attempt_id": pending["intent"]["attempt_id"],
            "attempt_nonce": pending_body["attempt_nonce"],
            "retry_attempt_nonce": (
                pending_body["attempt_nonce"] + "-retry-" +
                _sha256(pending["intent"]["attempt_id"].encode("ascii"))[
                    :12]),
            "intent_manifest_id": pending["intent_manifest_id"],
            "request_reference": _copy_exact(
                pending_body["request_reference"]),
            "input_reference": _copy_exact(
                pending_body["input_artifacts"][0]),
            "status": "NONTERMINAL_NO_BATCH_OR_TERMINAL_ROOT",
            "retry_required": True,
            "retry_of_attempt_id_required": True,
            "distinct_retry_attempt_identity_required": True,
            "failed_prefix_reproduced": False,
            "scientific_disposition": None,
        },
        "continuation_state": {
            "producer_session_reference": _copy_exact(
                pending_body["producer_session_binding"]),
            "session_id": session["session_id"],
            "session_nonce": session["session_nonce"],
            "implementation_snapshot_sha256":
                session["implementation_snapshot_sha256"],
            "completed_global_request_ordinal": COMPLETED_REQUEST_COUNT,
            "nonterminal_global_request_ordinal":
                NONTERMINAL_GLOBAL_REQUEST_ORDINAL,
            "last_allocated_global_request_ordinal":
                NONTERMINAL_GLOBAL_REQUEST_ORDINAL,
            "next_global_request_ordinal": NEXT_GLOBAL_REQUEST_ORDINAL,
            "retry_scientific_request_ordinal":
                RESUMED_SCIENTIFIC_REQUEST_ORDINAL,
            "subsequent_operational_to_scientific_ordinal_offset": -1,
            "next_request_ring_id": NEXT_RING_ID,
            "next_request_mode": "fusion",
            "new_worker_process_required": True,
            "original_worker_process_recovered": False,
            "historical_detailed_telemetry_recovered": False,
            "current_snapshot_exactly_matches_interrupted_session": True,
            "process_local_continuation_capability_required": True,
        },
        "completion_gate": {
            "required": True,
            "profile": (
                "uninterrupted_vs_resumed_rank4_scientific_projection_exact_"
                "differential@v1"),
            "uninterrupted_complete_record_count": 10,
            "resumed_complete_record_count": 10,
            "uninterrupted_complete_nonzero_n_count": 214,
            "resumed_complete_nonzero_n_count": 214,
            "projection_function": (
                "causal_discovery_bounded_scientific_projection."
                "scientific_projection"),
            "validated_projection_capture_function": (
                "causal_discovery_bounded_rank4_resume."
                "capture_validated_rank4_scientific_projection"),
            "comparison": (
                "canonical_exact_bytes_equal_after_removing_only_validity_"
                "execution_topology_observation"),
            "uninterrupted_validated_projection_capability_required": True,
            "resumed_validated_projection_capability_required": True,
            "full_result_validity_and_archive_reopen_per_side_required": True,
            "raw_projection_documents_accepted": False,
            "uninterrupted_topology_retained_and_validated": True,
            "resumed_topology_retained_and_validated": True,
            "topology_equality_required_for_science": False,
            "performance_or_durability_authority": False,
            "gate_executed": False,
            "gate_passed": False,
        },
        "original_attempt_store_modified": False,
        "resume_output_created": False,
        "continuation_executed": False,
        "checkpoint_persisted": False,
        "missing_or_drift_disposition": "TYPED_UNAVAILABLE",
        **{field: False for field in _FALSE_AUTHORITIES},
    }
    return {
        "schema": CHECKPOINT_SCHEMA,
        "canonicalizer": "autotqft-exact-json@v1",
        "digest_algorithm": "sha256",
        "resume_checkpoint_id": _checkpoint_id(body),
        "body": body,
    }


def _schema_validator() -> jsonschema.Draft202012Validator:
    try:
        raw = _read_regular(SCHEMA_PATH, "rank-four resume schema")
        schema = _PRODUCTION_CI_LOADS_EXACT_JSON(raw.decode("utf-8"))
        _PRODUCTION_JSONSCHEMA_VALIDATOR.check_schema(schema)
    except (UnicodeError, TypeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise BoundedRank4ResumeUnavailable(
            "rank-four resume schema is unavailable") from exc
    return _PRODUCTION_JSONSCHEMA_VALIDATOR(schema)


def _validate_document(document: dict[str, Any], repo: str):
    try:
        _canonical_bytes(document)
        _schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise BoundedRank4ResumeRejected(
            "rank-four resume checkpoint schema rejected the document") \
            from exc
    body = document["body"]
    prefix = body["interrupted_prefix"]
    pending = body["nonterminal_request"]
    continuation = body["continuation_state"]
    closed = prefix["closed_attempts"]
    if (
            document["resume_checkpoint_id"] != _checkpoint_id(body) or
            body["authority"] != CHECKPOINT_AUTHORITY or
            body["implementation"] != _implementation_binding(repo) or
            prefix["global_request_ordinals"] != list(
                range(1, COMPLETED_REQUEST_COUNT + 1)) or
            [row["global_request_ordinal"] for row in closed] != list(
                range(1, COMPLETED_REQUEST_COUNT + 1)) or
            sum(row["mode"] == "fusion" for row in closed) !=
                COMPLETED_FUSION_COUNT or
            sum(row["mode"] == "braiding" for row in closed) !=
                COMPLETED_BRAIDING_COUNT or
            pending["global_request_ordinal"] !=
                NONTERMINAL_GLOBAL_REQUEST_ORDINAL or
            pending["retry_attempt_nonce"] == pending["attempt_nonce"] or
            continuation["completed_global_request_ordinal"] !=
                COMPLETED_REQUEST_COUNT or
            continuation["nonterminal_global_request_ordinal"] !=
                NONTERMINAL_GLOBAL_REQUEST_ORDINAL or
            continuation["last_allocated_global_request_ordinal"] !=
                NONTERMINAL_GLOBAL_REQUEST_ORDINAL or
            continuation["next_global_request_ordinal"] !=
                NEXT_GLOBAL_REQUEST_ORDINAL or
            continuation["retry_scientific_request_ordinal"] !=
                RESUMED_SCIENTIFIC_REQUEST_ORDINAL or
            continuation[
                "subsequent_operational_to_scientific_ordinal_offset"] != -1 or
            any(body[field] is not False for field in _FALSE_AUTHORITIES) or
            any(value is not False for name, value in body.items()
                if name.endswith("_authority"))):
        raise BoundedRank4ResumeRejected(
            "rank-four resume checkpoint crossed its authority boundary")
    return document


def _scan_interrupted_prefix(output_dir: str, repo: str):
    attempt_root = _interrupted_attempt_root(output_dir, repo)
    try:
        names = os.listdir(attempt_root)
    except OSError as exc:
        raise BoundedRank4ResumeUnavailable(
            "interrupted attempt store cannot be listed") from exc
    if (
            len(names) != ATTEMPT_COUNT or len(set(names)) != len(names) or
            any(not _ATTEMPT_DIRECTORY_PATTERN.fullmatch(name)
                for name in names)):
        raise BoundedRank4ResumeUnavailable(
            "interrupted attempt store changed its exact 45-directory set")
    attempts = []
    for name in names:
        directory = _exact_directory(
            os.path.join(attempt_root, name), "interrupted attempt")
        attempts.append(_load_attempt(directory))
    try:
        attempts.sort(key=lambda row: row["intent"]["body"][
            "invocation_ordinal"])
        cohort = _PRODUCTION_RANK4_LOAD_COHORT(repo)
    except (KeyError, TypeError, ValueError,
            RANK4.BoundedRank4RunnerRejected,
            RANK4.BoundedRank4RunnerUnavailable) as exc:
        raise BoundedRank4ResumeUnavailable(
            "rank-four cohort or interrupted ordinal is unavailable") from exc
    _validate_attempt_sequence(attempts, cohort)
    return attempts, cohort, attempt_root


class Rank4ResumeCapability:
    """Sealed process-local handle to one fully replayed partial store."""

    __slots__ = ("_checkpoint_raw", "_attempt_root", "_sealed")

    def __init__(self, checkpoint, attempt_root, *, _token=None):
        if _token is not _CAPABILITY_TOKEN:
            raise BoundedRank4ResumeRejected(
                "rank-four resume capability lacks its exact factory")
        object.__setattr__(self, "_checkpoint_raw", _canonical_bytes(checkpoint))
        object.__setattr__(self, "_attempt_root", attempt_root)
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        raise AttributeError("rank-four resume capabilities are immutable")

    def __reduce__(self):
        raise TypeError("rank-four resume capabilities are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("rank-four resume capabilities are process-local")

    @property
    def checkpoint(self):
        return _PRODUCTION_CI_LOADS_EXACT_JSON(
            self._checkpoint_raw.decode("utf-8"))

    @property
    def next_global_request_ordinal(self):
        return self.checkpoint["body"]["continuation_state"][
            "next_global_request_ordinal"]

    @property
    def retry_request_contract(self):
        pending = self.checkpoint["body"]["nonterminal_request"]
        continuation = self.checkpoint["body"]["continuation_state"]
        return _copy_exact({
            "operational_invocation_ordinal": continuation[
                "next_global_request_ordinal"],
            "scientific_request_ordinal": continuation[
                "retry_scientific_request_ordinal"],
            "ring_id": pending["ring_id"],
            "mode": pending["mode"],
            "attempt_nonce": pending["retry_attempt_nonce"],
            "retry_of_attempt_id": pending["attempt_id"],
            "distinct_attempt_identity_required": True,
            "scientific_authority": False,
            "result_authority": False,
        })

    @property
    def scientific_authority(self):
        return False

    @property
    def result_authority(self):
        return False


_CAPABILITY_TOKEN = object()


def _build_checkpoint_impl(output_dir: str, repo: str):
    attempts, cohort, attempt_root = _scan_interrupted_prefix(output_dir, repo)
    checkpoint = _checkpoint_document(attempts, cohort, repo)
    _validate_document(checkpoint, repo)
    capability = Rank4ResumeCapability(
        checkpoint, attempt_root, _token=_CAPABILITY_TOKEN)
    return checkpoint, capability


def _validate_checkpoint_impl(document, *, interrupted_output, repo):
    _validate_document(document, repo)
    expected, _capability = _build_checkpoint_impl(interrupted_output, repo)
    if _canonical_bytes(document) != _canonical_bytes(expected):
        raise BoundedRank4ResumeRejected(
            "rank-four resume checkpoint differs from its exact prefix")
    return document


def _open_continuation_proposer_impl(capability, *, environment, repo):
    if type(capability) is not Rank4ResumeCapability:
        raise BoundedRank4ResumeRejected(
            "rank-four continuation lacks its sealed resume capability")
    checkpoint = capability.checkpoint
    output_dir = os.path.dirname(capability._attempt_root)
    _validate_checkpoint_impl(
        checkpoint, interrupted_output=output_dir, repo=repo)
    state = checkpoint["body"]["continuation_state"]
    session = None
    try:
        session = _PRODUCTION_PROPOSAL_SESSION(
            session_nonce=state["session_nonce"], environment=environment)
        snapshot_raw = session.snapshot_manifest_raw
        snapshot_reference = _PRODUCTION_CONTRACT_ARTIFACT_REFERENCE(
            session.session_id, PROPOSAL.SNAPSHOT_SCHEMA, snapshot_raw)
        telemetry = session.telemetry
        if (
                session.session_id != state["session_id"] or
                snapshot_reference != state["producer_session_reference"] or
                session.next_request_ordinal != 1 or
                telemetry["request_count"] != 0 or
                telemetry["sealed_request_count"] != 0 or
                telemetry["last_sealed_request_ordinal"] != 0 or
                telemetry["fusion_request_count"] != 0 or
                telemetry["braiding_request_count"] != 0 or
                telemetry["worker_process_started_count"] != 1 or
                telemetry["worker_restart_count"] != 0 or
                telemetry["worker_poison_count"] != 0):
            raise BoundedRank4ResumeUnavailable(
                "fresh continuation worker differs from the exact session")
        # The Julia campaign driver owns no cross-request mathematical state;
        # its exact bound source executes each immutable request in full.  We
        # restore only the Python transport ordinal.  Historical telemetry is
        # deliberately not fabricated into this new worker.
        session._request_ordinal = NONTERMINAL_GLOBAL_REQUEST_ORDINAL
        if session.next_request_ordinal != NEXT_GLOBAL_REQUEST_ORDINAL:
            raise BoundedRank4ResumeUnavailable(
                "continuation transport ordinal could not be restored")
        return session
    except (BoundedRank4ResumeRejected, BoundedRank4ResumeUnavailable):
        if session is not None:
            session._abort()
        raise
    except (KeyError, OSError, TypeError, ValueError,
            PROPOSAL.CausalProposalCampaignRejected,
            PROPOSAL.CausalProposalCampaignUnavailable) as exc:
        if session is not None:
            session._abort()
        raise BoundedRank4ResumeUnavailable(
            "continuation proposer session is unavailable") from exc


def _scientific_content_without_topology(projection, repo):
    value = _copy_exact(projection)
    if set(value) != {
            "validity", "outcome", "identity_occurrence_count",
            "identity_occurrences",
            "all_exact_valid_identity_occurrences_retained",
            "first_positive_short_circuit_used",
            "local_category_algebra_recomputed_post_freeze"}:
        raise BoundedRank4ResumeRejected(
            "rank-four differential input is not one complete projection")
    validity = value["validity"]
    if set(validity) != {
            "source_mode", "cohort", "operational_scope", "ring_runs",
            "survivor_locators", "all_proved_f_parents_opened",
            "all_normal_return_batches_locally_verified_in_full",
            "all_proved_r_occurrences_retained", "identity_phase_started",
            "execution_topology_observation"}:
        raise BoundedRank4ResumeRejected(
            "rank-four differential validity projection changed shape")
    cohort = _PRODUCTION_RANK4_LOAD_COHORT(repo)
    try:
        if (
                validity["source_mode"] != "source_blind_discovery" or
                validity["cohort"] != cohort or
                validity["operational_scope"] != {
                    "operational_rank_cap_applied": False,
                    "operational_count_cap_applied": False,
                    "diagnostic_wall_time_stop_seconds": None,
                    "diagnostic_process_tree_memory_stop_bytes": None,
                    "worker_count": 1,
                    "time_for_space_substitution": False,
                } or
                [row["ring_id"] for row in validity["ring_runs"]] !=
                    list(RANK4.COHORT_IDS) or
                validity["all_proved_f_parents_opened"] is not True or
                validity[
                    "all_normal_return_batches_locally_verified_in_full"]
                    is not True or
                validity["all_proved_r_occurrences_retained"] is not True or
                validity["identity_phase_started"] is not False or
                value["identity_occurrence_count"] !=
                    len(value["identity_occurrences"]) or
                validity["survivor_locators"] != [
                    row["survivor_locator"]
                    for row in value["identity_occurrences"]] or
                value["all_exact_valid_identity_occurrences_retained"]
                    is not True or
                value["first_positive_short_circuit_used"] is not False or
                value["local_category_algebra_recomputed_post_freeze"]
                    is not False):
            raise BoundedRank4ResumeRejected(
                "rank-four differential input is not complete 10/214 science")
        topology = validity.pop("execution_topology_observation")
        if type(topology) is not dict or not topology:
            raise BoundedRank4ResumeRejected(
                "rank-four differential topology is absent")
        for name, count in topology.items():
            if (
                    type(name) is not str or not name or
                    isinstance(count, bool) or not isinstance(count, int) or
                    count < 0):
                raise BoundedRank4ResumeRejected(
                    "rank-four differential topology is malformed")
    except (KeyError, TypeError) as exc:
        raise BoundedRank4ResumeRejected(
            "rank-four differential projection is incomplete") from exc
    return value, topology


_VALIDATED_PROJECTION_CAPABILITY_TOKEN = object()


class ValidatedRank4ScientificProjection:
    """Process-local projection backed by a fully reopened rank-four result."""

    __slots__ = (
        "_result_root", "_result_raw", "_projection_raw", "_sealed")

    def __init__(self, state, *, _token=None):
        if _token is not _VALIDATED_PROJECTION_CAPABILITY_TOKEN:
            raise BoundedRank4ResumeRejected(
                "validated rank-four projection lacks its exact factory")
        object.__setattr__(self, "_result_root", state["result_root"])
        object.__setattr__(self, "_result_raw", state["result_raw"])
        object.__setattr__(self, "_projection_raw", state["projection_raw"])
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        raise AttributeError(
            "validated rank-four projection capabilities are immutable")

    def __reduce__(self):
        raise TypeError(
            "validated rank-four projection capabilities are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError(
            "validated rank-four projection capabilities are process-local")

    @property
    def scientific_authority(self):
        return False

    @property
    def result_authority(self):
        return False


def _load_validated_projection_state(result_root, repo):
    root = _exact_directory(result_root, "complete rank-four result root")
    if os.path.commonpath([repo, root]) == repo:
        raise BoundedRank4ResumeRejected(
            "complete rank-four result root is inside the repository")
    try:
        result, result_raw = _PRODUCTION_RANK4_LOAD_EXACT(
            os.path.join(root, RANK4.RESULT_FILE),
            "bounded rank-four result")
        validity, _validity_raw = _PRODUCTION_RANK4_LOAD_EXACT(
            os.path.join(root, RANK4.VALIDITY_FILE),
            "bounded rank-four validity freeze")
        _PRODUCTION_RANK4_VALIDATE_RESULT(
            result, result_root=root, repo=repo)
        projection = _PRODUCTION_RANK4_SCIENTIFIC_PROJECTION(
            result, validity)
        _scientific_content_without_topology(projection, repo)
    except (RANK4.BoundedRank4RunnerRejected,
            RANK4.BoundedRank4RunnerUnavailable, KeyError, OSError,
            TypeError, ValueError) as exc:
        raise BoundedRank4ResumeUnavailable(
            "complete rank-four result projection could not be reopened") \
            from exc
    return {
        "result_root": root,
        "result_raw": bytes(result_raw),
        "projection_raw": _canonical_bytes(projection),
        "projection": projection,
    }


def _capture_validated_projection_impl(result_root, repo):
    state = _load_validated_projection_state(result_root, repo)
    return ValidatedRank4ScientificProjection(
        state, _token=_VALIDATED_PROJECTION_CAPABILITY_TOKEN)


def _revalidate_projection_capability(capability, repo):
    if type(capability) is not ValidatedRank4ScientificProjection:
        raise BoundedRank4ResumeRejected(
            "rank-four differential requires a validated projection "
            "capability")
    state = _load_validated_projection_state(capability._result_root, repo)
    if (
            state["result_raw"] != capability._result_raw or
            state["projection_raw"] != capability._projection_raw):
        raise BoundedRank4ResumeUnavailable(
            "validated rank-four projection changed after capture")
    return state["projection"]


def _scientific_projection_differential_impl(
        uninterrupted_projection, resumed_projection, repo):
    left_value, left_topology = _scientific_content_without_topology(
        uninterrupted_projection, repo)
    right_value, right_topology = _scientific_content_without_topology(
        resumed_projection, repo)
    left = _canonical_bytes(left_value)
    right = _canonical_bytes(right_value)
    if left != right:
        raise BoundedRank4ResumeRejected(
            "resumed rank-four scientific projection differs from the "
            "uninterrupted projection")
    return {
        "profile": (
            "uninterrupted_vs_resumed_rank4_scientific_projection_exact_"
            "differential@v1"),
        "projection_sha256": _sha256(left),
        "canonical_exact_bytes_equal_after_removing_only_validity_"
        "execution_topology_observation": True,
        "uninterrupted_topology_sha256": _sha256(
            _canonical_bytes(left_topology)),
        "resumed_topology_sha256": _sha256(
            _canonical_bytes(right_topology)),
        "topology_equality_required_for_science": False,
        "performance_or_durability_authority": False,
        "scientific_authority": False,
        "result_authority": False,
        "release_authority": False,
        "product_authority": False,
    }


# Production aliases are captured once.  Public entrypoints check both the
# owning definitions and these aliases against immutable closure values before
# any path or archive I/O.
_PRODUCTION_RANK4_LOAD_COHORT = RANK4.load_cohort
_PRODUCTION_RANK4_VALIDATE_RESULT = RANK4.validate_result
_PRODUCTION_RANK4_LOAD_EXACT = RANK4._load_exact
_PRODUCTION_RANK4_SCIENTIFIC_PROJECTION = RANK4.scientific_projection
_PRODUCTION_ATTEMPT_OPEN_ARCHIVE_SESSION = ATTEMPT.ARCHIVE.open_archive_session
_PRODUCTION_ATTEMPT_INTENT_REGISTRY = ATTEMPT._intent_registry
_PRODUCTION_ATTEMPT_VALIDATE_LOADED_INTENT = (
    ATTEMPT._validate_loaded_intent_closure)
_PRODUCTION_ATTEMPT_LOAD_COMPLETED = ATTEMPT.load_completed_attempt
_PRODUCTION_ATTEMPT_TERMINAL_REFERENCE = ATTEMPT.terminal_reference
_PRODUCTION_PROPOSAL_LOADS_SNAPSHOT = PROPOSAL.loads_snapshot_manifest
_PRODUCTION_PROPOSAL_VALIDATE_SNAPSHOT = PROPOSAL.validate_snapshot_manifest
_PRODUCTION_PROPOSAL_SNAPSHOT_SOURCES = PROPOSAL._snapshot_sources
_PRODUCTION_PROPOSAL_SESSION = PROPOSAL.CausalProposalCampaignSession
_PRODUCTION_CONTRACT_ARTIFACT_REFERENCE = CONTRACT.artifact_reference
_PRODUCTION_CONTRACT_VALIDATE_RECEIPT = CONTRACT.validate_verification_receipt
_PRODUCTION_ARCHIVE_ROOT_PATH = ARCHIVE._root_path

_EXTERNAL_EXPECTED = (
    _PRODUCTION_HASHLIB_SHA256,
    _PRODUCTION_CI_CANONICAL_BYTES,
    _PRODUCTION_CI_CANONICAL_JSON,
    _PRODUCTION_CI_LOADS_EXACT_JSON,
    _PRODUCTION_JSONSCHEMA_VALIDATOR,
    _PRODUCTION_RANK4_LOAD_COHORT,
    _PRODUCTION_RANK4_VALIDATE_RESULT,
    _PRODUCTION_RANK4_LOAD_EXACT,
    _PRODUCTION_RANK4_SCIENTIFIC_PROJECTION,
    _PRODUCTION_ATTEMPT_OPEN_ARCHIVE_SESSION,
    _PRODUCTION_ATTEMPT_INTENT_REGISTRY,
    _PRODUCTION_ATTEMPT_VALIDATE_LOADED_INTENT,
    _PRODUCTION_ATTEMPT_LOAD_COMPLETED,
    _PRODUCTION_ATTEMPT_TERMINAL_REFERENCE,
    _PRODUCTION_PROPOSAL_LOADS_SNAPSHOT,
    _PRODUCTION_PROPOSAL_VALIDATE_SNAPSHOT,
    _PRODUCTION_PROPOSAL_SNAPSHOT_SOURCES,
    _PRODUCTION_PROPOSAL_SESSION,
    _PRODUCTION_CONTRACT_ARTIFACT_REFERENCE,
    _PRODUCTION_CONTRACT_VALIDATE_RECEIPT,
    _PRODUCTION_ARCHIVE_ROOT_PATH,
)

_INTERNAL_EXPECTED = (
    _sha256, _copy_exact, _canonical_bytes, _require_repository,
    _read_regular, _exact_directory,
    _interrupted_attempt_root, _archive_manifest_id, _load_intent,
    _load_attempt, _current_snapshot, _expected_layout,
    _validate_attempt_sequence, _implementation_binding, _checkpoint_id,
    _checkpoint_document, _schema_validator, _validate_document,
    _scan_interrupted_prefix, _build_checkpoint_impl,
    _validate_checkpoint_impl, _open_continuation_proposer_impl,
    _scientific_content_without_topology,
    _load_validated_projection_state, _capture_validated_projection_impl,
    _revalidate_projection_capability,
    _scientific_projection_differential_impl,
    Rank4ResumeCapability, ValidatedRank4ScientificProjection,
)

_CONSTANT_EXPECTED = (
    CHECKPOINT_SCHEMA, CHECKPOINT_AUTHORITY, ATTEMPT_COUNT,
    COMPLETED_REQUEST_COUNT, COMPLETED_FUSION_COUNT,
    COMPLETED_BRAIDING_COUNT, NONTERMINAL_GLOBAL_REQUEST_ORDINAL,
    NEXT_GLOBAL_REQUEST_ORDINAL, RESUMED_SCIENTIFIC_REQUEST_ORDINAL,
    NEXT_RING_ID,
    tuple(_PREFIX_LAYOUT), tuple(_FALSE_AUTHORITIES),
    RANK4.ATTEMPT_DIRECTORY, RANK4.REPO, PROPOSAL.SNAPSHOT_SCHEMA,
    PROPOSAL.SESSION_PROFILE, CONTRACT.RECEIPT_SCHEMA,
    ATTEMPT.CLOSURE.MANIFEST_SCHEMA, RANK4.RESULT_FILE,
    RANK4.VALIDITY_FILE, tuple(RANK4.COHORT_IDS),
)


def _make_callpoint_guard(
        external_expected, internal_expected, constant_expected,
        capability_token_expected, projection_token_expected):
    frozen_external = tuple(external_expected)
    frozen_internal = tuple(internal_expected)
    frozen_constants = tuple(constant_expected)
    frozen_capability_token = capability_token_expected
    frozen_projection_token = projection_token_expected

    def guard(_self=None):
        if _self is not guard:
            raise BoundedRank4ResumeRejected(
                "rank-four resume guard is not self-bound")
        direct_external = (
            hashlib.sha256,
            CI.canonical_bytes,
            CI.canonical_json,
            CI.loads_exact_json,
            jsonschema.Draft202012Validator,
            RANK4.load_cohort,
            RANK4.validate_result,
            RANK4._load_exact,
            RANK4.scientific_projection,
            ATTEMPT.ARCHIVE.open_archive_session,
            ATTEMPT._intent_registry,
            ATTEMPT._validate_loaded_intent_closure,
            ATTEMPT.load_completed_attempt,
            ATTEMPT.terminal_reference,
            PROPOSAL.loads_snapshot_manifest,
            PROPOSAL.validate_snapshot_manifest,
            PROPOSAL._snapshot_sources,
            PROPOSAL.CausalProposalCampaignSession,
            CONTRACT.artifact_reference,
            CONTRACT.validate_verification_receipt,
            ARCHIVE._root_path,
        )
        alias_external = (
            _PRODUCTION_HASHLIB_SHA256,
            _PRODUCTION_CI_CANONICAL_BYTES,
            _PRODUCTION_CI_CANONICAL_JSON,
            _PRODUCTION_CI_LOADS_EXACT_JSON,
            _PRODUCTION_JSONSCHEMA_VALIDATOR,
            _PRODUCTION_RANK4_LOAD_COHORT,
            _PRODUCTION_RANK4_VALIDATE_RESULT,
            _PRODUCTION_RANK4_LOAD_EXACT,
            _PRODUCTION_RANK4_SCIENTIFIC_PROJECTION,
            _PRODUCTION_ATTEMPT_OPEN_ARCHIVE_SESSION,
            _PRODUCTION_ATTEMPT_INTENT_REGISTRY,
            _PRODUCTION_ATTEMPT_VALIDATE_LOADED_INTENT,
            _PRODUCTION_ATTEMPT_LOAD_COMPLETED,
            _PRODUCTION_ATTEMPT_TERMINAL_REFERENCE,
            _PRODUCTION_PROPOSAL_LOADS_SNAPSHOT,
            _PRODUCTION_PROPOSAL_VALIDATE_SNAPSHOT,
            _PRODUCTION_PROPOSAL_SNAPSHOT_SOURCES,
            _PRODUCTION_PROPOSAL_SESSION,
            _PRODUCTION_CONTRACT_ARTIFACT_REFERENCE,
            _PRODUCTION_CONTRACT_VALIDATE_RECEIPT,
            _PRODUCTION_ARCHIVE_ROOT_PATH,
        )
        direct_internal = (
            _sha256, _copy_exact, _canonical_bytes, _require_repository,
            _read_regular, _exact_directory,
            _interrupted_attempt_root, _archive_manifest_id, _load_intent,
            _load_attempt, _current_snapshot, _expected_layout,
            _validate_attempt_sequence, _implementation_binding,
            _checkpoint_id, _checkpoint_document, _schema_validator,
            _validate_document, _scan_interrupted_prefix,
            _build_checkpoint_impl, _validate_checkpoint_impl,
            _open_continuation_proposer_impl,
            _scientific_content_without_topology,
            _load_validated_projection_state,
            _capture_validated_projection_impl,
            _revalidate_projection_capability,
            _scientific_projection_differential_impl,
            Rank4ResumeCapability, ValidatedRank4ScientificProjection,
        )
        direct_constants = (
            CHECKPOINT_SCHEMA, CHECKPOINT_AUTHORITY, ATTEMPT_COUNT,
            COMPLETED_REQUEST_COUNT, COMPLETED_FUSION_COUNT,
            COMPLETED_BRAIDING_COUNT,
            NONTERMINAL_GLOBAL_REQUEST_ORDINAL,
            NEXT_GLOBAL_REQUEST_ORDINAL,
            RESUMED_SCIENTIFIC_REQUEST_ORDINAL, NEXT_RING_ID,
            tuple(_PREFIX_LAYOUT), tuple(_FALSE_AUTHORITIES),
            RANK4.ATTEMPT_DIRECTORY, RANK4.REPO,
            PROPOSAL.SNAPSHOT_SCHEMA, PROPOSAL.SESSION_PROFILE,
            CONTRACT.RECEIPT_SCHEMA, ATTEMPT.CLOSURE.MANIFEST_SCHEMA,
            RANK4.RESULT_FILE, RANK4.VALIDITY_FILE,
            tuple(RANK4.COHORT_IDS),
        )
        if (
                len(direct_external) != len(frozen_external) or
                len(alias_external) != len(frozen_external) or
                len(direct_internal) != len(frozen_internal) or
                any(current is not expected for current, expected in zip(
                    direct_external, frozen_external)) or
                any(current is not expected for current, expected in zip(
                    alias_external, frozen_external)) or
                any(current is not expected for current, expected in zip(
                    direct_internal, frozen_internal)) or
                direct_constants != frozen_constants or
                _CAPABILITY_TOKEN is not frozen_capability_token or
                _VALIDATED_PROJECTION_CAPABILITY_TOKEN is not
                    frozen_projection_token):
            raise BoundedRank4ResumeRejected(
                "rank-four resume production callpoint binding changed")

    return guard


_PUBLIC_GUARD = _make_callpoint_guard(
    _EXTERNAL_EXPECTED, _INTERNAL_EXPECTED, _CONSTANT_EXPECTED,
    _CAPABILITY_TOKEN, _VALIDATED_PROJECTION_CAPABILITY_TOKEN)
_PRODUCTION_PUBLIC_GUARD = _PUBLIC_GUARD
_PRODUCTION_BUILD_CHECKPOINT = _build_checkpoint_impl
_PRODUCTION_VALIDATE_CHECKPOINT = _validate_checkpoint_impl
_PRODUCTION_OPEN_CONTINUATION_PROPOSER = _open_continuation_proposer_impl
_PRODUCTION_CAPTURE_VALIDATED_PROJECTION = (
    _capture_validated_projection_impl)
_PRODUCTION_REVALIDATE_PROJECTION = _revalidate_projection_capability
_PRODUCTION_SCIENTIFIC_DIFFERENTIAL = (
    _scientific_projection_differential_impl)


def _require_public_callpoints(
        _guard=_PUBLIC_GUARD,
        _expected_build=_build_checkpoint_impl,
        _expected_validate=_validate_checkpoint_impl,
        _expected_open=_open_continuation_proposer_impl,
        _expected_capture=_capture_validated_projection_impl,
        _expected_revalidate=_revalidate_projection_capability,
        _expected_differential=_scientific_projection_differential_impl):
    if (
            _PUBLIC_GUARD is not _guard or
            _PRODUCTION_PUBLIC_GUARD is not _guard or
            _PRODUCTION_BUILD_CHECKPOINT is not _expected_build or
            _PRODUCTION_VALIDATE_CHECKPOINT is not _expected_validate or
            _PRODUCTION_OPEN_CONTINUATION_PROPOSER is not _expected_open or
            _PRODUCTION_CAPTURE_VALIDATED_PROJECTION is not
                _expected_capture or
            _PRODUCTION_REVALIDATE_PROJECTION is not _expected_revalidate or
            _PRODUCTION_SCIENTIFIC_DIFFERENTIAL is not
                _expected_differential or
            _build_checkpoint_impl is not _expected_build or
            _validate_checkpoint_impl is not _expected_validate or
            _open_continuation_proposer_impl is not _expected_open or
            _capture_validated_projection_impl is not _expected_capture or
            _revalidate_projection_capability is not _expected_revalidate or
            _scientific_projection_differential_impl is not
                _expected_differential):
        raise BoundedRank4ResumeRejected(
            "rank-four resume public route binding changed")
    _guard(_guard)


_PRODUCTION_REQUIRE_PUBLIC_CALLPOINTS = _require_public_callpoints


def build_resume_checkpoint(
        interrupted_output, *, repo=REPO,
        _guard=_require_public_callpoints,
        _build=_build_checkpoint_impl):
    """Deep-replay the exact prefix and return document plus sealed handle."""
    if (
            _guard is not _PRODUCTION_REQUIRE_PUBLIC_CALLPOINTS or
            _build is not _PRODUCTION_BUILD_CHECKPOINT):
        raise BoundedRank4ResumeRejected(
            "rank-four resume public builder was reminted")
    _guard()
    root = _require_repository(repo)
    return _build(interrupted_output, root)


def validate_resume_checkpoint(
        document, *, interrupted_output, repo=REPO,
        _guard=_require_public_callpoints,
        _validate=_validate_checkpoint_impl):
    """Rebuild the exact prefix before accepting a serialized checkpoint."""
    if (
            _guard is not _PRODUCTION_REQUIRE_PUBLIC_CALLPOINTS or
            _validate is not _PRODUCTION_VALIDATE_CHECKPOINT):
        raise BoundedRank4ResumeRejected(
            "rank-four resume public validator was reminted")
    _guard()
    root = _require_repository(repo)
    return _validate(
        document, interrupted_output=interrupted_output, repo=root)


def open_continuation_proposer(
        capability, *, environment=None, repo=REPO,
        _guard=_require_public_callpoints,
        _open=_open_continuation_proposer_impl):
    """Open a new exact worker with only global transport ordinal restored.

    The returned object remains an untrusted proposer session.  Its caller
    must retry operational ordinal 46 with
    ``capability.retry_request_contract``, retain a distinct attempt identity,
    map it to scientific position 45, and close the session normally.
    """
    if (
            _guard is not _PRODUCTION_REQUIRE_PUBLIC_CALLPOINTS or
            _open is not _PRODUCTION_OPEN_CONTINUATION_PROPOSER):
        raise BoundedRank4ResumeRejected(
            "rank-four continuation proposer route was reminted")
    _guard()
    root = _require_repository(repo)
    return _open(capability, environment=environment, repo=root)


def capture_validated_rank4_scientific_projection(
        *, result_root, repo=REPO,
        _guard=_require_public_callpoints,
        _capture=_capture_validated_projection_impl):
    """Fully reopen one persisted result before minting a local projection."""
    if (
            _guard is not _PRODUCTION_REQUIRE_PUBLIC_CALLPOINTS or
            _capture is not _PRODUCTION_CAPTURE_VALIDATED_PROJECTION):
        raise BoundedRank4ResumeRejected(
            "rank-four validated projection route was reminted")
    _guard()
    root = _require_repository(repo)
    return _capture(result_root, root)


def scientific_projection_differential(
        uninterrupted_projection_capability,
        resumed_projection_capability,
        _guard=_require_public_callpoints,
        _revalidate=_revalidate_projection_capability,
        _differential=_scientific_projection_differential_impl):
    """Exact final gate; it grants no authority and accepts no partial input."""
    if (
            _guard is not _PRODUCTION_REQUIRE_PUBLIC_CALLPOINTS or
            _revalidate is not _PRODUCTION_REVALIDATE_PROJECTION or
            _differential is not _PRODUCTION_SCIENTIFIC_DIFFERENTIAL):
        raise BoundedRank4ResumeRejected(
            "rank-four resume differential route was reminted")
    _guard()
    repo = _require_repository(REPO)
    left = _revalidate(uninterrupted_projection_capability, repo)
    right = _revalidate(resumed_projection_capability, repo)
    return _differential(left, right, repo)
