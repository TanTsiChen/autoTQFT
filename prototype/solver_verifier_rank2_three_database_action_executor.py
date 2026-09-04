#!/usr/bin/env python3
"""Exact rank/N actions for bounded-rank2 candidates against three DBs.

The executor consumes one already-frozen bounded-rank2 pilot result and one
already-frozen occurrence-preserving three-database reference scope.  It
reopens each input once, reopens each bound reference-invariant artifact once,
and accounts for the complete candidate-occurrence x reference-occurrence
product through factorized groups.

Exact rank mismatch and an empty complete unit-fixing labelled-N fibre are
necessary exclusions against the bound reference coordinates.  A nonempty N
fibre is unresolved, never an exact positive.  Kac-role, unavailable,
rank-only, no-exact-comparison, and noncategory records retain their typed
nonterminal dispositions.  This module performs no candidate C4/C5/Julia-SP2
work and grants no equivalence, database-unmatched, novelty, admission,
release, writer, or product authority.
"""

from __future__ import annotations

from collections import Counter, defaultdict
import hashlib
import os
import tempfile
from typing import Any, Callable

import jsonschema

import canonical_identity as CI
import causal_discovery_bounded_rank2_pilot as PILOT
import solver_verifier_complete_based_ring_isomorphism as FIBRE
import solver_verifier_contract as CONTRACT
import solver_verifier_three_database_reference_scope as SCOPE
import source_universe as SOURCE


SCHEMA = "rank2-three-database-action-dossier@v1-candidate"
DOSSIER_FILE = "rank2_three_database_action_dossier.json"
AUTHORITY = (
    "exact_candidate_reference_occurrence_necessary_exclusions_and_typed_"
    "unresolved_actions_no_exact_positive_no_database_unmatched_no_novelty_"
    "no_admission_no_release_no_writer_no_product")

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "rank2_three_database_action_dossier_v1_candidate.schema.json")
_IMPLEMENTATION_FILES = (
    "prototype/solver_verifier_rank2_three_database_action_executor.py",
    "prototype/schemas/"
    "rank2_three_database_action_dossier_v1_candidate.schema.json",
    "prototype/causal_discovery_bounded_rank2_pilot.py",
    "prototype/solver_verifier_three_database_reference_scope.py",
    "prototype/solver_verifier_complete_based_ring_isomorphism.py",
    "prototype/"
    "solver_verifier_complete_based_ring_isomorphism_independent.py",
    "prototype/source_universe.py",
)
_SOURCE_IDS = tuple(SCOPE._SOURCE_ORDER)
_ACTION_KEYS = (
    "exact_rank_mismatch_terminal_eligible_occurrence_ordinals",
    "complete_unit_fixing_n_fibre_required_occurrence_ordinals",
    "compatible_rank_fibre_unresolved_occurrence_ordinals",
    "reference_exact_rank_unavailable_occurrence_ordinals",
    "no_exact_comparison_unresolved_occurrence_ordinals",
    "kac_reference_role_unresolved_occurrence_ordinals",
    "noncategory_not_applicable_occurrence_ordinals",
)
_UNRESOLVED_STATUS = {
    "compatible_rank_fibre_unresolved_occurrence_ordinals":
        "UNRESOLVED_COMPATIBLE_RANK_NO_COMPLETE_N",
    "reference_exact_rank_unavailable_occurrence_ordinals":
        "UNRESOLVED_REFERENCE_EXACT_DATA_UNAVAILABLE",
    "no_exact_comparison_unresolved_occurrence_ordinals":
        "UNRESOLVED_NO_EXACT_COMPARISON",
    "kac_reference_role_unresolved_occurrence_ordinals":
        "UNRESOLVED_KAC_REFERENCE_ROLE",
    "noncategory_not_applicable_occurrence_ordinals":
        "NOT_APPLICABLE_NONCATEGORY_RECORD",
}
_FALSE_AUTHORITIES = (
    "exact_positive_reference_authority",
    "category_equivalence_authority",
    "three_database_unmatched_verdict_authority",
    "source_authentication_authority",
    "source_universe_completeness_authority",
    "native_profile_reproduction_authority",
    "novelty_authority",
    "external_error_authority",
    "admission_authority",
    "release_authority",
    "current_view_authority",
    "writer_authority",
    "product_authority",
)
_FIBRE_REJECTIONS = (
    FIBRE.CompleteBasedRingIsomorphismRejected,
    FIBRE.INDEPENDENT.CompleteBasedRingIndependentRejected,
)
_GUARDED_REPOSITORY_ROOTS = (
    "kb", "rings", "symmetry", "prototype/fixtures", "tasks")

_PRODUCTION_PILOT_VALIDATE = PILOT.validate_result
_PRODUCTION_SCOPE_REOPEN = SCOPE.reopen_reference_scope
_PRODUCTION_SCOPE_PLAN = (
    SCOPE.FrozenThreeDatabaseReferenceScope.plan_candidate_exact_rank)
_PRODUCTION_SCOPE_PLAN_VALIDATE = SCOPE.validate_rank_n_action_plan
_PRODUCTION_SCOPE_N_KEY = SCOPE._source_coordinate_n_key
_PRODUCTION_INVARIANT_VALIDATE = SOURCE.validate_exact_reference_invariants
_PRODUCTION_FIBRE_ENUMERATE = FIBRE.enumerate_complete_fibre
_PRODUCTION_FIBRE_VALIDATE = FIBRE.validate_result
_PRODUCTION_FIBRE_REPLAY = FIBRE.replay_result
_PRODUCTION_ARTIFACT_REFERENCE = CONTRACT.artifact_reference
_PRODUCTION_EXTERNAL_CALLPOINTS = (
    _PRODUCTION_PILOT_VALIDATE,
    _PRODUCTION_SCOPE_REOPEN,
    _PRODUCTION_SCOPE_PLAN,
    _PRODUCTION_SCOPE_PLAN_VALIDATE,
    _PRODUCTION_SCOPE_N_KEY,
    _PRODUCTION_INVARIANT_VALIDATE,
    _PRODUCTION_FIBRE_ENUMERATE,
    _PRODUCTION_FIBRE_VALIDATE,
    _PRODUCTION_FIBRE_REPLAY,
    _PRODUCTION_ARTIFACT_REFERENCE,
)

_NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN = object()


class Rank2ThreeDatabaseActionRejected(ValueError):
    """An input, receipt, join, or authority boundary is malformed."""


class Rank2ThreeDatabaseActionUnavailable(RuntimeError):
    """A required artifact, validator, or output location is unavailable."""


class Rank2ThreeDatabaseActionDisagreement(RuntimeError):
    """Completed exact components or content-addressed values disagree."""


def _canonical_bytes(value: Any) -> bytes:
    return CI.canonical_bytes(value)


def _copy_exact(value: Any) -> Any:
    try:
        return CI.loads_exact_json(CI.canonical_json(value))
    except (TypeError, ValueError) as exc:
        raise Rank2ThreeDatabaseActionRejected(
            "rank2 three-database action value is not exact JSON") from exc


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _domain_id(prefix: str, domain: bytes, value: Any) -> str:
    return prefix + _sha256(
        b"autoTQFT\0" + domain + b"\0" + _canonical_bytes(value))


def _dossier_id(body: dict[str, Any]) -> str:
    return _domain_id(
        "rank2-three-database-action-dossier-sha256:",
        b"rank2-three-database-action-dossier@v1-candidate", body)


def _group_id(kind: str, body: Any) -> str:
    return _domain_id(
        kind + "-sha256:", (kind + "@v1").encode("ascii"), body)


def _schema_validator() -> jsonschema.Draft202012Validator:
    try:
        with open(SCHEMA_PATH, "rb") as handle:
            schema = CI.loads_exact_json(handle.read().decode("utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, UnicodeError, TypeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise Rank2ThreeDatabaseActionUnavailable(
            "rank2 three-database action schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def _require_repository(repo: str) -> str:
    roots = (
        os.path.realpath(REPO),
        os.path.realpath(PILOT.REPO),
        os.path.realpath(SCOPE.REPO),
        os.path.realpath(SOURCE.REPO),
        os.path.dirname(os.path.dirname(os.path.realpath(FIBRE.__file__))),
    )
    if (
            type(repo) is not str or not repo or
            any(os.path.realpath(repo) != root for root in roots)):
        raise Rank2ThreeDatabaseActionRejected(
            "action executor repository differs from imported production bytes")
    return roots[0]


def _implementation_binding(repo: str) -> dict[str, Any]:
    root = _require_repository(repo)
    rows = []
    for relative in _IMPLEMENTATION_FILES:
        direct = os.path.abspath(os.path.join(root, *relative.split("/")))
        resolved = os.path.realpath(direct)
        if (
                direct != resolved or
                os.path.commonpath([root, resolved]) != root or
                os.path.islink(direct) or not os.path.isfile(direct)):
            raise Rank2ThreeDatabaseActionUnavailable(
                "action executor implementation bytes are unavailable")
        try:
            with open(direct, "rb") as handle:
                raw = handle.read()
        except OSError as exc:
            raise Rank2ThreeDatabaseActionUnavailable(
                "action executor implementation bytes are unavailable") from exc
        rows.append({
            "relative_path": relative,
            "byte_count": len(raw),
            "sha256": _sha256(raw),
        })
    return {
        "profile": "rank2-three-database-action-executor@candidate-v1",
        "files": rows,
        "complete_transitive_component_closure_claimed": False,
    }


def _artifact_reference(artifact_id: str, schema: str, raw: bytes):
    try:
        return _PRODUCTION_ARTIFACT_REFERENCE(artifact_id, schema, raw)
    except (KeyError, TypeError, ValueError) as exc:
        raise Rank2ThreeDatabaseActionRejected(
            "action input artifact reference is malformed") from exc


def _load_exact(path: str, label: str) -> tuple[Any, bytes]:
    if type(path) is not str or not path:
        raise Rank2ThreeDatabaseActionRejected(label + " path is absent")
    direct = os.path.abspath(path)
    if os.path.islink(direct) or (
            os.path.lexists(direct) and not os.path.isfile(direct)):
        raise Rank2ThreeDatabaseActionRejected(
            label + " is not a real regular file")
    if not os.path.exists(direct):
        raise Rank2ThreeDatabaseActionUnavailable(label + " is unavailable")
    try:
        with open(direct, "rb") as handle:
            raw = handle.read()
    except OSError as exc:
        raise Rank2ThreeDatabaseActionUnavailable(
            label + " is unavailable") from exc
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeError, TypeError, ValueError) as exc:
        raise Rank2ThreeDatabaseActionRejected(
            label + " is not strict exact JSON") from exc
    if _canonical_bytes(document) != raw:
        raise Rank2ThreeDatabaseActionRejected(
            label + " is not canonical exact JSON")
    return document, raw


def _cache_exact(
        cache: dict[Any, tuple[bytes, Any]], key: Any, raw: bytes,
        value: Any, label: str) -> Any:
    previous = cache.get(key)
    if previous is None:
        cache[key] = (bytes(raw), value)
        return value
    if previous[0] != raw:
        raise Rank2ThreeDatabaseActionDisagreement(
            label + " content-address collision has unequal exact bytes")
    return previous[1]


def _candidate_subject(logical_n: dict[str, Any]) -> dict[str, Any]:
    try:
        payload = logical_n["payload"]
        labels = payload["basis_labels"]
        rank = len(labels)
        coefficients = payload["coefficients"]
        if (
                logical_n["schema"] != "canonical-identity@v1" or
                payload["schema"] !=
                    "atlas-n-logical-coordinate-presentation@v2" or
                payload["unit_label"] not in labels or
                len(coefficients) != rank ** 3):
            raise Rank2ThreeDatabaseActionRejected(
                "candidate logical N has the wrong complete coordinate shape")
        rows = [
            [labels[a], labels[b], labels[c], value]
            for a in range(rank) for b in range(rank) for c in range(rank)
            if (value := coefficients[(a * rank + b) * rank + c]) > 0
        ]
        if any(type(value) is not int or value < 0 for value in coefficients):
            raise Rank2ThreeDatabaseActionRejected(
                "candidate logical N has a nonintegral coefficient")
        return _copy_exact({
            "labels": labels,
            "unit": payload["unit_label"],
            "N": rows,
            "zero_coefficients_implicit": True,
        })
    except Rank2ThreeDatabaseActionRejected:
        raise
    except (KeyError, TypeError, ValueError) as exc:
        raise Rank2ThreeDatabaseActionRejected(
            "candidate logical N is malformed") from exc


def _reference_subject(fusion: dict[str, Any]) -> dict[str, Any]:
    try:
        return _copy_exact({
            "labels": fusion["labels"],
            "unit": fusion["unit"],
            "N": fusion["coefficients"],
            "zero_coefficients_implicit":
                fusion["zero_coefficients_implicit"],
        })
    except (KeyError, TypeError, ValueError) as exc:
        raise Rank2ThreeDatabaseActionRejected(
            "reference fusion tensor is malformed") from exc


def _prepare_candidate(
        result_path: str, result_root: str, repo: str) -> dict[str, Any]:
    if (
            type(result_path) is not str or not result_path or
            type(result_root) is not str or not result_root):
        raise Rank2ThreeDatabaseActionRejected(
            "candidate result path or root is absent")
    expected = os.path.realpath(os.path.join(
        os.path.realpath(result_root), PILOT.RESULT_FILE))
    if os.path.realpath(result_path) != expected:
        raise Rank2ThreeDatabaseActionRejected(
            "candidate result path differs from its result root")
    document, raw = _load_exact(result_path, "bounded-rank2 candidate result")
    try:
        _PRODUCTION_PILOT_VALIDATE(
            document, result_root=result_root, repo=repo)
    except PILOT.BoundedRank2PilotUnavailable as exc:
        raise Rank2ThreeDatabaseActionUnavailable(str(exc)) from exc
    except PILOT.BoundedRank2PilotDisagreement as exc:
        raise Rank2ThreeDatabaseActionDisagreement(str(exc)) from exc
    except PILOT.BoundedRank2PilotRejected as exc:
        raise Rank2ThreeDatabaseActionRejected(str(exc)) from exc

    logical_id_cache: dict[str, tuple[bytes, Any]] = {}
    subject_cache: dict[str, tuple[bytes, Any]] = {}
    groups_by_subject: dict[str, dict[str, Any]] = {}
    occurrences = document["body"]["identity_occurrences"]
    for ordinal, row in enumerate(occurrences, 1):
        logical_n = row["survivor_identity_result"]["body"]["logical_n"]
        logical_raw = _canonical_bytes(logical_n)
        _cache_exact(
            logical_id_cache, logical_n["id"], logical_raw, logical_n,
            "candidate logical-N identity")
        subject = _candidate_subject(logical_n)
        subject_raw = _canonical_bytes(subject)
        subject_sha = _sha256(subject_raw)
        _cache_exact(
            subject_cache, subject_sha, subject_raw, subject,
            "candidate normalized-N subject")
        group = groups_by_subject.setdefault(subject_sha, {
            "subject": subject,
            "subject_raw": subject_raw,
            "subject_sha256": subject_sha,
            "exact_rank": len(subject["labels"]),
            "logical_n_ids": [],
            "candidate_occurrence_ordinals": [],
        })
        group["logical_n_ids"].append(logical_n["id"])
        group["candidate_occurrence_ordinals"].append(ordinal)
    groups = []
    for group in sorted(
            groups_by_subject.values(),
            key=lambda row: row["candidate_occurrence_ordinals"][0]):
        public = {
            "candidate_subject_sha256": group["subject_sha256"],
            "exact_rank": group["exact_rank"],
            "logical_n_ids": sorted(set(group["logical_n_ids"])),
            "candidate_occurrence_ordinals":
                group["candidate_occurrence_ordinals"],
        }
        group["candidate_group_id"] = _group_id(
            "candidate-labelled-n-group", {
                "candidate_result_id": document["result_id"], **public})
        groups.append(group)
    return {
        "document": document,
        "raw": raw,
        "reference": _artifact_reference(
            document["result_id"], PILOT.RESULT_SCHEMA, raw),
        "result_id": document["result_id"],
        "occurrence_count": len(occurrences),
        "groups": groups,
        "validation_call_count": 1,
    }


def _safe_artifact_path(root: str, binding: dict[str, Any]) -> str:
    if type(root) is not str or not root:
        raise Rank2ThreeDatabaseActionRejected(
            "reference invariant artifact root is absent")
    try:
        relative = binding["file"]
    except (KeyError, TypeError) as exc:
        raise Rank2ThreeDatabaseActionRejected(
            "reference invariant binding is malformed") from exc
    if (
            type(relative) is not str or not relative or
            os.path.isabs(relative) or "\\" in relative or
            any(part in ("", ".", "..") for part in relative.split("/"))):
        raise Rank2ThreeDatabaseActionRejected(
            "reference invariant path is not portable")
    resolved_root = os.path.realpath(root)
    direct = os.path.abspath(os.path.join(
        resolved_root, *relative.split("/")))
    resolved = os.path.realpath(direct)
    if (
            not os.path.isdir(resolved_root) or direct != resolved or
            os.path.commonpath([resolved_root, resolved]) != resolved_root or
            os.path.islink(direct) or not os.path.isfile(direct)):
        raise Rank2ThreeDatabaseActionUnavailable(
            "reference invariant artifact is unavailable")
    return direct


def _read_reference_invariant(
        source_id: str, row: dict[str, Any], artifact_root: str,
        artifact_cache: dict[Any, tuple[bytes, Any]]) -> tuple[Any, Any]:
    evidence = row["exact_invariant_evidence"]
    if evidence["state"] == "UNAVAILABLE":
        return None, None
    binding = evidence["artifact_binding"]
    path = _safe_artifact_path(artifact_root, binding)
    key = (source_id, binding["file"])
    cached = artifact_cache.get(key)
    if cached is None:
        try:
            with open(path, "rb") as handle:
                raw = handle.read()
            document = CI.loads_exact_json(raw.decode("utf-8"))
        except OSError as exc:
            raise Rank2ThreeDatabaseActionUnavailable(
                "reference invariant artifact became unavailable") from exc
        except (UnicodeError, TypeError, ValueError) as exc:
            raise Rank2ThreeDatabaseActionRejected(
                "reference invariant artifact is not exact JSON") from exc
        if (
                len(raw) != binding["byte_length"] or
                _sha256(raw) != binding["sha256"] or
                binding["schema"] != SOURCE.INVARIANT_SCHEMA or
                binding["artifact_layer"] != "validation_derived" or
                binding["source_assertion"] is not False):
            raise Rank2ThreeDatabaseActionDisagreement(
                "reference invariant bytes differ from the frozen scope")
        try:
            _PRODUCTION_INVARIANT_VALIDATE(document)
        except (TypeError, ValueError, jsonschema.ValidationError) as exc:
            raise Rank2ThreeDatabaseActionRejected(
                "reference invariant failed exact validation") from exc
        artifact_cache[key] = (raw, {
            "binding": _copy_exact(binding),
            "document": document,
            "occurrence_ordinals": [],
        })
        cached = artifact_cache[key]
    elif cached[1]["binding"] != binding:
        raise Rank2ThreeDatabaseActionDisagreement(
            "one reference artifact path has unequal frozen bindings")
    document = cached[1]["document"]
    body = document["body"]
    fusion = body["invariants"].get("fusion_tensor")
    expected_key = (
        _PRODUCTION_SCOPE_N_KEY(fusion) if fusion is not None else None)
    if (
            body["source_id"] != source_id or
            body["source_record_id"] != row["record_id"] or
            body["mapping_id"] != evidence["mapping_id"] or
            document["profile_id"] != evidence["profile_id"] or
            body["invariants"]["rank"] != evidence["rank"] or
            (fusion is not None) != (
                evidence["fusion_tensor_state"] ==
                    "COMPLETE_SOURCE_COORDINATE_N") or
            expected_key != evidence["source_coordinate_n_key"]):
        raise Rank2ThreeDatabaseActionDisagreement(
            "reference invariant content differs from its scope occurrence")
    cached[1]["occurrence_ordinals"].append(row["occurrence_ordinal"])
    return document, fusion


def _classify_reference(row: dict[str, Any], candidate_rank: int) -> str:
    if row["reference_role"] == "UNRESOLVED_REFERENCE_ROLE":
        return "kac_reference_role_unresolved_occurrence_ordinals"
    if row["novelty_applicability"] == "NOT_APPLICABLE":
        return "noncategory_not_applicable_occurrence_ordinals"
    if row["comparison_capability"] == "NO_EXACT_COMPARISON":
        return "no_exact_comparison_unresolved_occurrence_ordinals"
    rank = row["exact_rank"]
    if rank is None:
        return "reference_exact_rank_unavailable_occurrence_ordinals"
    if rank != candidate_rank:
        return "exact_rank_mismatch_terminal_eligible_occurrence_ordinals"
    if row["fusion_tensor_state"] == "COMPLETE_SOURCE_COORDINATE_N":
        return "complete_unit_fixing_n_fibre_required_occurrence_ordinals"
    return "compatible_rank_fibre_unresolved_occurrence_ordinals"


def _prepare_reference(
        scope_path: str, artifact_roots: dict[str, str], candidate_ranks,
        repo: str) -> dict[str, Any]:
    if not isinstance(artifact_roots, dict) or set(artifact_roots) != set(
            _SOURCE_IDS):
        raise Rank2ThreeDatabaseActionRejected(
            "reference artifact roots must name exactly three sources")
    try:
        scope = _PRODUCTION_SCOPE_REOPEN(scope_path, repo=repo)
    except SCOPE.ThreeDatabaseReferenceScopeUnavailable as exc:
        raise Rank2ThreeDatabaseActionUnavailable(str(exc)) from exc
    except SCOPE.ThreeDatabaseReferenceScopeDisagreement as exc:
        raise Rank2ThreeDatabaseActionDisagreement(str(exc)) from exc
    except SCOPE.ThreeDatabaseReferenceScopeRejected as exc:
        raise Rank2ThreeDatabaseActionRejected(str(exc)) from exc
    document = scope.document
    raw = scope.raw_bytes
    artifact_cache: dict[Any, tuple[bytes, Any]] = {}
    subject_cache: dict[str, tuple[bytes, Any]] = {}
    rows = []
    for source_row in document["body"]["reference_occurrences"]:
        invariant, fusion = _read_reference_invariant(
            source_row["source_id"], source_row,
            artifact_roots[source_row["source_id"]], artifact_cache)
        subject = _reference_subject(fusion) if fusion is not None else None
        subject_raw = _canonical_bytes(subject) if subject is not None else None
        subject_sha = _sha256(subject_raw) if subject_raw is not None else None
        if subject is not None:
            _cache_exact(
                subject_cache, subject_sha, subject_raw, subject,
                "reference normalized-N subject")
        rows.append({
            "occurrence_ordinal": source_row["occurrence_ordinal"],
            "source_id": source_row["source_id"],
            "record_id": source_row["record_id"],
            "reference_role": source_row["reference_role"],
            "novelty_applicability": source_row["novelty_applicability"],
            "comparison_capability": source_row["comparison_capability"],
            "exact_rank": source_row["exact_invariant_evidence"]["rank"],
            "fusion_tensor_state": source_row[
                "exact_invariant_evidence"]["fusion_tensor_state"],
            "invariant_profile_id": (
                invariant["profile_id"] if invariant is not None else None),
            "reference_subject": subject,
            "reference_subject_raw": subject_raw,
            "reference_subject_sha256": subject_sha,
        })
    if [row["occurrence_ordinal"] for row in rows] != list(range(len(rows))):
        raise Rank2ThreeDatabaseActionRejected(
            "reference occurrence order changed during artifact reopening")

    actions_by_rank = {}
    for rank in sorted(set(candidate_ranks)):
        plan = _PRODUCTION_SCOPE_PLAN(scope, rank)
        try:
            _PRODUCTION_SCOPE_PLAN_VALIDATE(plan, scope)
        except SCOPE.ThreeDatabaseReferenceScopeRejected as exc:
            raise Rank2ThreeDatabaseActionRejected(str(exc)) from exc
        buckets = plan["body"]["occurrence_actions"]
        expected = {key: [] for key in _ACTION_KEYS}
        for row in rows:
            expected[_classify_reference(row, rank)].append(
                row["occurrence_ordinal"])
        if buckets != expected:
            raise Rank2ThreeDatabaseActionDisagreement(
                "scope action plan differs from reopened invariant evidence")
        actions_by_rank[rank] = {
            key: tuple(buckets[key]) for key in _ACTION_KEYS}
    artifact_rows = []
    for (source_id, relative), (_raw, cached) in sorted(
            artifact_cache.items()):
        binding = cached["binding"]
        artifact_rows.append({
            "artifact_binding_id": _group_id(
                "reference-invariant-artifact-binding", {
                    "source_id": source_id,
                    "relative_path": relative,
                    "binding": binding,
                }),
            "source_id": source_id,
            "relative_path": relative,
            "byte_count": binding["byte_length"],
            "sha256": binding["sha256"],
            "profile_id": cached["document"]["profile_id"],
            "occurrence_ordinals": cached["occurrence_ordinals"],
        })
    return {
        "scope": scope,
        "document": document,
        "raw": raw,
        "reference": _artifact_reference(
            document["scope_id"], SCOPE.SCHEMA, raw),
        "scope_id": document["scope_id"],
        "occurrence_count": len(rows),
        "rows": rows,
        "artifact_rows": artifact_rows,
        "artifact_reopen_count": len(artifact_cache),
        "actions_by_rank": actions_by_rank,
        "scope_reopen_count": 1,
    }


def _public_candidate_groups(candidate: dict[str, Any]):
    return [{
        "candidate_group_id": row["candidate_group_id"],
        "candidate_subject_sha256": row["subject_sha256"],
        "exact_rank": row["exact_rank"],
        "logical_n_ids": sorted(set(row["logical_n_ids"])),
        "candidate_occurrence_ordinals":
            row["candidate_occurrence_ordinals"],
    } for row in candidate["groups"]]


def _pair_key(candidate_group, reference_group, implementation):
    body = {
        "profile": FIBRE.PROFILE,
        "candidate_subject_sha256": candidate_group["subject_sha256"],
        "reference_subject_sha256": reference_group[
            "reference_subject_sha256"],
        "fibre_implementation": implementation,
    }
    return _group_id("complete-labelled-n-fibre-pair", body), body


def _rank_receipt(candidate, reference, candidate_group, rank, ordinals):
    body = {
        "authority": (
            "exact_rank_mismatch_necessary_exclusion_against_bound_reference_"
            "coordinates_no_equivalence_or_positive_authority"),
        "candidate_result_id": candidate["result_id"],
        "reference_scope_id": reference["scope_id"],
        "candidate_group_id": candidate_group["candidate_group_id"],
        "candidate_exact_rank": candidate_group["exact_rank"],
        "reference_exact_rank": rank,
        "candidate_occurrence_ordinals": candidate_group[
            "candidate_occurrence_ordinals"],
        "reference_occurrence_ordinals": ordinals,
        "occurrence_pair_count": (
            len(candidate_group["candidate_occurrence_ordinals"]) *
            len(ordinals)),
        "theorem_profile": (
            "category-equivalence-implies-equal-grothendieck-rank@v1"),
        "disposition": "NECESSARY_EXCLUSION_EXACT_RANK_MISMATCH",
        "necessary_exclusion_established": True,
        "exact_positive_allowed": False,
        "standalone_without_bound_inputs_authority": False,
        "category_equivalence_authority": False,
    }
    return {
        "receipt_schema": "exact-rank-mismatch-receipt@v1-candidate",
        "receipt_id": _group_id("exact-rank-mismatch-receipt", body),
        "body": body,
    }


def _unresolved_group(candidate, reference, candidate_group, status, ordinals):
    body = {
        "candidate_result_id": candidate["result_id"],
        "reference_scope_id": reference["scope_id"],
        "candidate_group_id": candidate_group["candidate_group_id"],
        "candidate_occurrence_ordinals": candidate_group[
            "candidate_occurrence_ordinals"],
        "reference_occurrence_ordinals": ordinals,
        "occurrence_pair_count": (
            len(candidate_group["candidate_occurrence_ordinals"]) *
            len(ordinals)),
        "disposition": status,
        "necessary_exclusion_established": False,
        "exact_positive_allowed": False,
    }
    return {
        "group_id": _group_id("typed-reference-action-group", body),
        **body,
    }


def _plan(candidate: dict[str, Any], reference: dict[str, Any], repo: str):
    implementation = _implementation_binding(repo)
    rank_receipts = []
    unresolved = []
    pair_specs = []
    pair_cache: dict[str, tuple[bytes, Any]] = {}
    for candidate_group in candidate["groups"]:
        actions = reference["actions_by_rank"][candidate_group["exact_rank"]]
        mismatch_by_rank = defaultdict(list)
        for ordinal in actions[
                "exact_rank_mismatch_terminal_eligible_occurrence_ordinals"]:
            row = reference["rows"][ordinal]
            if row["exact_rank"] is None:
                raise Rank2ThreeDatabaseActionRejected(
                    "rank mismatch action lacks an exact reference rank")
            mismatch_by_rank[row["exact_rank"]].append(ordinal)
        for rank, ordinals in sorted(mismatch_by_rank.items()):
            rank_receipts.append(_rank_receipt(
                candidate, reference, candidate_group, rank, ordinals))

        fibre_by_subject = defaultdict(list)
        for ordinal in actions[
                "complete_unit_fixing_n_fibre_required_occurrence_ordinals"]:
            row = reference["rows"][ordinal]
            if row["reference_subject"] is None:
                raise Rank2ThreeDatabaseActionRejected(
                    "complete-N action lacks its exact reference subject")
            fibre_by_subject[row["reference_subject_sha256"]].append(ordinal)
        for subject_sha, ordinals in sorted(
                fibre_by_subject.items(), key=lambda item: item[1][0]):
            reference_row = reference["rows"][ordinals[0]]
            reference_group = {
                "reference_subject_sha256": subject_sha,
                "reference_subject": reference_row["reference_subject"],
                "reference_subject_raw": reference_row[
                    "reference_subject_raw"],
                "reference_occurrence_ordinals": ordinals,
            }
            pair_key, pair_key_body = _pair_key(
                candidate_group, reference_group, implementation)
            pair_raw = _canonical_bytes([
                candidate_group["subject"],
                reference_group["reference_subject"],
                pair_key_body,
            ])
            spec = {
                "pair_key": pair_key,
                "pair_key_body": pair_key_body,
                "candidate_group": candidate_group,
                "reference_group": reference_group,
            }
            existing = _cache_exact(
                pair_cache, pair_key, pair_raw, spec,
                "complete labelled-N pair")
            if existing is not spec:
                existing["reference_group"][
                    "reference_occurrence_ordinals"].extend(ordinals)
            else:
                pair_specs.append(spec)

        for action_key, status in _UNRESOLVED_STATUS.items():
            ordinals = list(actions[action_key])
            if ordinals:
                unresolved.append(_unresolved_group(
                    candidate, reference, candidate_group, status, ordinals))
    return {
        "implementation": implementation,
        "rank_receipts": rank_receipts,
        "pair_specs": pair_specs,
        "unresolved_groups": unresolved,
    }


def _execute_pairs(
        plan: dict[str, Any], enumerate_fibre: Callable = None):
    execute = _PRODUCTION_FIBRE_ENUMERATE if enumerate_fibre is None else (
        enumerate_fibre)
    results = {}
    for spec in plan["pair_specs"]:
        try:
            result = execute(
                spec["candidate_group"]["subject"],
                spec["reference_group"]["reference_subject"])
        except _FIBRE_REJECTIONS as exc:
            raise Rank2ThreeDatabaseActionDisagreement(
                "complete unit-fixing N fibre components disagreed") from exc
        if spec["pair_key"] in results:
            raise Rank2ThreeDatabaseActionDisagreement(
                "one exact labelled-N pair executed more than once")
        results[spec["pair_key"]] = result
    return results


def _pair_receipt(candidate, reference, spec, result):
    mapping_count = result["mapping_count"]
    empty = mapping_count == 0
    body = {
        "authority": (
            "complete_unit_fixing_labelled_n_fibre_necessary_exclusion_if_"
            "empty_nonempty_unresolved_no_category_equivalence_authority"),
        "candidate_result_id": candidate["result_id"],
        "reference_scope_id": reference["scope_id"],
        "pair_key": spec["pair_key"],
        "fibre_profile": FIBRE.PROFILE,
        "candidate_group_id": spec["candidate_group"][
            "candidate_group_id"],
        "candidate_subject_sha256": spec["candidate_group"][
            "subject_sha256"],
        "reference_subject_sha256": spec["reference_group"][
            "reference_subject_sha256"],
        "candidate_occurrence_ordinals": spec["candidate_group"][
            "candidate_occurrence_ordinals"],
        "reference_occurrence_ordinals": spec["reference_group"][
            "reference_occurrence_ordinals"],
        "occurrence_pair_count": (
            len(spec["candidate_group"]["candidate_occurrence_ordinals"]) *
            len(spec["reference_group"]["reference_occurrence_ordinals"])),
        "complete_fibre_result": _copy_exact(result),
        "mapping_count": mapping_count,
        "disposition": (
            "NECESSARY_EXCLUSION_EMPTY_UNIT_FIXING_N_FIBRE" if empty else
            "UNRESOLVED_NONEMPTY_UNIT_FIXING_N_FIBRE"),
        "necessary_exclusion_established": empty,
        "nonempty_fibre_interpreted_as_exact_positive": False,
        "exact_positive_allowed": False,
        "standalone_without_bound_inputs_authority": False,
        "category_equivalence_authority": False,
    }
    return {
        "receipt_schema": (
            "complete-unit-fixing-labelled-n-fibre-receipt@v1-candidate"),
        "receipt_id": _group_id(
            "complete-unit-fixing-labelled-n-fibre-receipt", body),
        "body": body,
    }


def _coverage(candidate, reference, rank_receipts, pair_receipts, unresolved):
    counter = Counter()
    for receipt in rank_receipts:
        counter[receipt["body"]["disposition"]] += receipt["body"][
            "occurrence_pair_count"]
    for receipt in pair_receipts:
        counter[receipt["body"]["disposition"]] += receipt["body"][
            "occurrence_pair_count"]
    for group in unresolved:
        counter[group["disposition"]] += group["occurrence_pair_count"]
    expected = candidate["occurrence_count"] * reference["occurrence_count"]
    if sum(counter.values()) != expected:
        raise Rank2ThreeDatabaseActionRejected(
            "factorized actions do not cover the complete occurrence product")
    return {
        "candidate_occurrence_count": candidate["occurrence_count"],
        "reference_occurrence_count": reference["occurrence_count"],
        "cartesian_occurrence_pair_count": expected,
        "factorized_group_count": (
            len(rank_receipts) + len(pair_receipts) + len(unresolved)),
        "disposition_occurrence_pair_counts": dict(sorted(counter.items())),
        "every_candidate_reference_occurrence_accounted_exactly_once": True,
        "occurrence_multiplicity_preserved": True,
        "expanded_occurrence_pairs_materialized": False,
    }


def _document(candidate, reference, plan, pair_results, repo):
    pair_receipts = [
        _pair_receipt(
            candidate, reference, spec, pair_results[spec["pair_key"]])
        for spec in plan["pair_specs"]
    ]
    rank_receipts = plan["rank_receipts"]
    unresolved = plan["unresolved_groups"]
    body = {
        "authority": AUTHORITY,
        "implementation": _implementation_binding(repo),
        "candidate_result": candidate["reference"],
        "reference_scope": reference["reference"],
        "candidate_groups": _public_candidate_groups(candidate),
        "reference_invariant_artifact_bindings": reference["artifact_rows"],
        "rank_mismatch_receipts": rank_receipts,
        "complete_n_fibre_receipts": pair_receipts,
        "typed_unresolved_action_groups": unresolved,
        "coverage": _coverage(
            candidate, reference, rank_receipts, pair_receipts, unresolved),
        "execution_topology": {
            "candidate_result_full_reopen_count":
                candidate["validation_call_count"],
            "reference_scope_reopen_count": reference["scope_reopen_count"],
            "reference_invariant_artifact_reopen_count": reference[
                "artifact_reopen_count"],
            "complete_n_unique_pair_execution_count": len(pair_receipts),
            "complete_n_pair_execution_per_occurrence": False,
            "candidate_c4_execution_count": 0,
            "candidate_c5_execution_count": 0,
            "candidate_julia_sp2_execution_count": 0,
            "reference_scope_or_index_rebuild_count": 0,
            "all_pair_results_completed_before_dossier_construction": True,
            "telemetry_verdict_authority": False,
        },
        "claim_boundaries": {
            "exact_positive_allowed": False,
            "rank_mismatch_is_necessary_exclusion": True,
            "empty_complete_unit_fixing_n_fibre_is_necessary_exclusion": True,
            "nonempty_complete_unit_fixing_n_fibre_is_exact_positive": False,
            "nonempty_complete_unit_fixing_n_fibre_status": "UNRESOLVED",
            "persisted_validator_replays_each_unique_fibre_once": True,
            "different_source_coordinate_n_key_is_exclusion": False,
            "kac_reference_role_is_blocking": True,
            "all_database_unmatched_verdicts_forbidden": True,
        },
        "scoped_exact_necessary_exclusion_authority": True,
        "standalone_without_bound_inputs_authority": False,
        "persistent_artifact_emitted": True,
        **{field: False for field in _FALSE_AUTHORITIES},
    }
    return {
        "schema": SCHEMA,
        "canonicalizer": "autotqft-exact-json@v1",
        "digest_algorithm": "sha256",
        "dossier_id": _dossier_id(body),
        "body": body,
    }


def _validate_prepared_dossier(
        document, candidate, reference, *, repo, replay,
        replay_fibre: Callable = None):
    exact = _copy_exact(document)
    try:
        _schema_validator().validate(exact)
    except jsonschema.ValidationError as exc:
        raise Rank2ThreeDatabaseActionRejected(
            "rank2 three-database dossier schema rejected the document") \
            from exc
    plan = _plan(candidate, reference, repo)
    stored_rows = exact["body"]["complete_n_fibre_receipts"]
    stored_by_key = {}
    for row in stored_rows:
        key = row["body"]["pair_key"]
        if key in stored_by_key:
            raise Rank2ThreeDatabaseActionRejected(
                "dossier repeats a complete-N pair receipt")
        stored_by_key[key] = row["body"]["complete_fibre_result"]
    expected_keys = [row["pair_key"] for row in plan["pair_specs"]]
    if set(stored_by_key) != set(expected_keys):
        raise Rank2ThreeDatabaseActionRejected(
            "dossier complete-N pair set differs from exact routing")
    validated_results = {}
    for spec in plan["pair_specs"]:
        stored = stored_by_key[spec["pair_key"]]
        try:
            if replay:
                operation = (
                    _PRODUCTION_FIBRE_REPLAY if replay_fibre is None else
                    replay_fibre)
                validated = operation(
                    stored, spec["candidate_group"]["subject"],
                    spec["reference_group"]["reference_subject"])
            else:
                validated = _PRODUCTION_FIBRE_VALIDATE(stored)
        except _FIBRE_REJECTIONS as exc:
            raise Rank2ThreeDatabaseActionDisagreement(
                "stored complete-N fibre differs from exact replay") from exc
        validated_results[spec["pair_key"]] = validated
    expected = _document(candidate, reference, plan, validated_results, repo)
    if exact != expected:
        raise Rank2ThreeDatabaseActionRejected(
            "rank2 three-database dossier differs from bound exact actions")
    return exact


def validate_dossier(
        document, *, candidate_result_path, candidate_result_root,
        reference_scope_path, artifact_roots, repo=REPO):
    """Reopen all inputs and replay every unique complete-N pair once."""
    _require_production_callpoints()
    root = _require_repository(repo)
    candidate = _prepare_candidate(
        candidate_result_path, candidate_result_root, root)
    reference = _prepare_reference(
        reference_scope_path, artifact_roots,
        [row["exact_rank"] for row in candidate["groups"]], root)
    return _validate_prepared_dossier(
        document, candidate, reference, repo=root, replay=True)


def _within(base: str, path: str) -> bool:
    try:
        return os.path.commonpath([base, path]) == base
    except ValueError:
        return False


def _guard_output(path: str, repo: str) -> str:
    if type(path) is not str or not path:
        raise Rank2ThreeDatabaseActionRejected("dossier output path is absent")
    direct = os.path.abspath(path)
    parent = os.path.realpath(os.path.dirname(direct))
    resolved = os.path.join(parent, os.path.basename(direct))
    for relative in _GUARDED_REPOSITORY_ROOTS:
        guarded = os.path.realpath(os.path.join(repo, relative))
        if _within(guarded, resolved):
            raise Rank2ThreeDatabaseActionRejected(
                "dossier output cannot enter scientific state")
    if (
            not os.path.isdir(parent) or os.path.lexists(direct) or
            os.path.lexists(resolved)):
        raise Rank2ThreeDatabaseActionRejected(
            "dossier output must be a new file in a real directory")
    return resolved


def _publish_atomic(path: str, document: dict[str, Any]) -> None:
    parent = os.path.dirname(path)
    raw = _canonical_bytes(document)
    descriptor = None
    temporary = None
    try:
        descriptor, temporary = tempfile.mkstemp(
            prefix=".autotqft-rank2-three-db-action-", dir=parent)
        with os.fdopen(descriptor, "wb") as handle:
            descriptor = None
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
        reopened, reopened_raw = _load_exact(
            temporary, "temporary action dossier")
        if reopened != document or reopened_raw != raw:
            raise Rank2ThreeDatabaseActionRejected(
                "temporary dossier changed before publication")
        try:
            os.link(temporary, path)
        except FileExistsError as exc:
            raise Rank2ThreeDatabaseActionRejected(
                "dossier output appeared during atomic publication") from exc
        except OSError as exc:
            raise Rank2ThreeDatabaseActionUnavailable(
                "dossier could not be atomically published") from exc
    except Rank2ThreeDatabaseActionRejected:
        raise
    except Rank2ThreeDatabaseActionUnavailable:
        raise
    except OSError as exc:
        raise Rank2ThreeDatabaseActionUnavailable(
            "temporary dossier could not be written") from exc
    finally:
        if descriptor is not None:
            os.close(descriptor)
        if temporary is not None:
            try:
                os.unlink(temporary)
            except FileNotFoundError:
                pass
            except OSError:
                pass


_PRODUCTION_PREPARE_CANDIDATE = _prepare_candidate
_PRODUCTION_PREPARE_REFERENCE = _prepare_reference
_PRODUCTION_PLAN = _plan
_PRODUCTION_EXECUTE_PAIRS = _execute_pairs
_PRODUCTION_DOCUMENT = _document
_PRODUCTION_VALIDATE_PREPARED = _validate_prepared_dossier
_PRODUCTION_GUARD_OUTPUT = _guard_output
_PRODUCTION_PUBLISH_ATOMIC = _publish_atomic
_PRODUCTION_INTERNAL_CALLPOINTS = (
    _PRODUCTION_PREPARE_CANDIDATE,
    _PRODUCTION_PREPARE_REFERENCE,
    _PRODUCTION_PLAN,
    _PRODUCTION_EXECUTE_PAIRS,
    _PRODUCTION_DOCUMENT,
    _PRODUCTION_VALIDATE_PREPARED,
    _PRODUCTION_GUARD_OUTPUT,
    _PRODUCTION_PUBLISH_ATOMIC,
)


def _require_production_callpoints(
        _external_expected=_PRODUCTION_EXTERNAL_CALLPOINTS,
        _internal_expected=_PRODUCTION_INTERNAL_CALLPOINTS):
    external_current = (
        PILOT.validate_result,
        SCOPE.reopen_reference_scope,
        SCOPE.FrozenThreeDatabaseReferenceScope.plan_candidate_exact_rank,
        SCOPE.validate_rank_n_action_plan,
        SCOPE._source_coordinate_n_key,
        SOURCE.validate_exact_reference_invariants,
        FIBRE.enumerate_complete_fibre,
        FIBRE.validate_result,
        FIBRE.replay_result,
        CONTRACT.artifact_reference,
    )
    external_aliases = (
        _PRODUCTION_PILOT_VALIDATE,
        _PRODUCTION_SCOPE_REOPEN,
        _PRODUCTION_SCOPE_PLAN,
        _PRODUCTION_SCOPE_PLAN_VALIDATE,
        _PRODUCTION_SCOPE_N_KEY,
        _PRODUCTION_INVARIANT_VALIDATE,
        _PRODUCTION_FIBRE_ENUMERATE,
        _PRODUCTION_FIBRE_VALIDATE,
        _PRODUCTION_FIBRE_REPLAY,
        _PRODUCTION_ARTIFACT_REFERENCE,
    )
    internal_current = (
        _prepare_candidate,
        _prepare_reference,
        _plan,
        _execute_pairs,
        _document,
        _validate_prepared_dossier,
        _guard_output,
        _publish_atomic,
    )
    internal_aliases = (
        _PRODUCTION_PREPARE_CANDIDATE,
        _PRODUCTION_PREPARE_REFERENCE,
        _PRODUCTION_PLAN,
        _PRODUCTION_EXECUTE_PAIRS,
        _PRODUCTION_DOCUMENT,
        _PRODUCTION_VALIDATE_PREPARED,
        _PRODUCTION_GUARD_OUTPUT,
        _PRODUCTION_PUBLISH_ATOMIC,
    )
    if (
            external_current != _external_expected or
            external_aliases != _external_expected or
            internal_current != _internal_expected or
            internal_aliases != _internal_expected):
        raise Rank2ThreeDatabaseActionRejected(
            "public action-executor production callpoint binding changed")


def prepare_reference_inputs(
        reference_scope_path, artifact_roots, candidate_ranks, *, repo=REPO):
    """Reopen one scope and its bound invariants for an exact action consumer.

    The returned view is process-local preparation state, not a persistent
    scientific artifact or verdict.
    """
    _require_production_callpoints()
    root = _require_repository(repo)
    return _PRODUCTION_PREPARE_REFERENCE(
        reference_scope_path, artifact_roots, candidate_ranks, root)


def run(
        *, candidate_result_path, candidate_result_root,
        reference_scope_path, artifact_roots, output_path, repo=REPO):
    """Execute every unique rank/N action and atomically publish one dossier."""
    _require_production_callpoints()
    root = _require_repository(repo)
    output = _PRODUCTION_GUARD_OUTPUT(output_path, root)
    candidate = _PRODUCTION_PREPARE_CANDIDATE(
        candidate_result_path, candidate_result_root, root)
    reference = _PRODUCTION_PREPARE_REFERENCE(
        reference_scope_path, artifact_roots,
        [row["exact_rank"] for row in candidate["groups"]], root)
    plan = _PRODUCTION_PLAN(candidate, reference, root)
    pair_results = _PRODUCTION_EXECUTE_PAIRS(plan)
    document = _PRODUCTION_DOCUMENT(
        candidate, reference, plan, pair_results, root)
    _PRODUCTION_VALIDATE_PREPARED(
        document, candidate, reference, repo=root, replay=False)
    _PRODUCTION_PUBLISH_ATOMIC(output, document)
    reopened, raw = _load_exact(output, "published action dossier")
    if reopened != document or raw != _canonical_bytes(document):
        raise Rank2ThreeDatabaseActionRejected(
            "published action dossier changed after atomic publication")
    return reopened


def _nonproduction_execute_prepared(
        candidate, reference, *, repo=REPO, enumerate_fibre=None,
        replay_fibre=None, _token=None):
    if _token is not _NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN:
        raise Rank2ThreeDatabaseActionRejected(
            "injected action execution lacks its private test capability")
    root = _require_repository(repo)
    plan = _plan(candidate, reference, root)
    results = _execute_pairs(plan, enumerate_fibre=enumerate_fibre)
    document = _document(candidate, reference, plan, results, root)
    _validate_prepared_dossier(
        document, candidate, reference, repo=root, replay=True,
        replay_fibre=replay_fibre)
    return document
