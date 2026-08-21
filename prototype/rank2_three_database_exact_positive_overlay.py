"""Sparse exact-positive overlay for the frozen bounded-rank2 evidence.

The production route consumes three exact-pinned persisted parents and one
sealed process-local A1 theorem application.  It joins the candidate by its
complete joint-F/R SP2 payload and joins each external occurrence through the
theorem receipt's complete frozen-scope row.  Rank/N equality and handwritten
ordinals are never used as positive evidence.

The serialized document is always a nonauthoritative control.  Exact-positive
and three-database-fold authority exists only in the sealed process-local
execution returned by :func:`apply_sparse_exact_positive_overlay` and replayed
by :func:`validate_execution`.
"""

from __future__ import annotations

from functools import lru_cache
import hashlib
import os
from typing import Any

import jsonschema

import canonical_identity as CI
import external_a1_exact_presentation_theorem_match as THEOREM


SCHEMA = "rank2-three-database-exact-positive-overlay@v1-candidate"
SERIALIZED_STATUS = "NONAUTHORITATIVE_SPARSE_EXACT_POSITIVE_OVERLAY_CONTROL"
SERIALIZED_AUTHORITY = (
    "content_bound_sparse_overlay_control_process_local_execution_required")
CAPABILITY_AUTHORITY = (
    "two_exact_braided_presentation_matches_for_one_bound_rank2_candidate_"
    "occurrence_three_database_unmatched_false_no_novelty_no_admission")
RESULT_PREFIX = "rank2-three-database-overlay-sha256:"
RESULT_TAG = b"autotqft-rank2-three-database-overlay@v1-candidate"

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "rank2_three_database_exact_positive_overlay_v1_candidate.schema.json")

_EXPECTED_DOSSIER = {
    "schema": "rank2-three-database-action-dossier@v1-candidate",
    "id_field": "dossier_id",
    "artifact_id": (
        "rank2-three-database-action-dossier-sha256:"
        "1a0850de91f4b9158093b42d815be858cadb133bcb97794766374b5c636f8280"),
    "byte_count": 2524079,
    "sha256": "abacb7e453bd9494ef516d525f5be6b6b8e35e7062140cb2ac5c228b135867cc",
}
_EXPECTED_CANDIDATE = {
    "schema": "causal-discovery-bounded-rank2-pilot-result@v1-candidate",
    "id_field": "result_id",
    "artifact_id": (
        "causal-discovery-bounded-rank2-result-sha256-"
        "803452a3015314d3e2a70e21d108cec0a9bf662190e3915a815f429aeb5ea323"),
    "byte_count": 217120,
    "sha256": "02cf70dda954b695e8d20ed92eddb77397f48df46e346adbdcc333aea5d10262",
}
_EXPECTED_SCOPE = {
    "schema": "three-database-reference-scope@v1-candidate",
    "id_field": "scope_id",
    "artifact_id": (
        "three-database-reference-scope-sha256:"
        "2e30a3ec48a8759501869582bfe82d27440cc1972bd2d778e38b772604a0d085"),
    "byte_count": 6550695,
    "sha256": "91aa05241ee9a1096d2c9bdce603d3d88158ba75c6ab169b0c8cf1abba528fc8",
}

_TARGET_SP2_ID = (
    "SP2-sha256-ba272d075242a452239d9deee0d50479a45d3903a0bf5c193e3f948ff17ab2a6")
_TARGET_BRAIDED_ID = (
    "CRI2-sha256-a4accaf13475d8424b3197ef911073320f7ab1c1e246ce33391605f4f6e37545")
_TARGET_COORDINATES = {
    "gannon_hoehn": {
        "record_id": "gannon_hoehn:listed-record:kmA1_1",
        "source_locator": "kmA1_1",
        "expected_occurrence_ordinal": 2917,
        "prior_disposition": "UNRESOLVED_COMPATIBLE_RANK_NO_COMPLETE_N",
    },
    "kac": {
        "record_id": "KAC:kac-single-factor-wzw-baseline-plus-ghy-v2:A:1:1",
        "source_locator": "A1_1",
        "expected_occurrence_ordinal": 3447,
        "prior_disposition": "UNRESOLVED_KAC_REFERENCE_ROLE",
    },
}
_BASE_COUNTS = {
    "NECESSARY_EXCLUSION_EMPTY_UNIT_FIXING_N_FIBRE": 104,
    "NECESSARY_EXCLUSION_EXACT_RANK_MISMATCH": 24445,
    "NOT_APPLICABLE_NONCATEGORY_RECORD": 5877,
    "UNRESOLVED_COMPATIBLE_RANK_NO_COMPLETE_N": 67,
    "UNRESOLVED_KAC_REFERENCE_ROLE": 3834,
    "UNRESOLVED_NONEMPTY_UNIT_FIXING_N_FIBRE": 107,
    "UNRESOLVED_NO_EXACT_COMPARISON": 198,
}
_OVERLAY_COUNTS = {
    **_BASE_COUNTS,
    "UNRESOLVED_COMPATIBLE_RANK_NO_COMPLETE_N": 66,
    "UNRESOLVED_KAC_REFERENCE_ROLE": 3833,
    "EXACT_KNOWN_MATCH_BRAIDED_PRESENTATION_THEOREM": 2,
}
_TOTAL_PAIR_COUNT = 34632
_CANDIDATE_OCCURRENCE_COUNT = 9
_REFERENCE_OCCURRENCE_COUNT = 3848
_TARGET_CANDIDATE_ORDINAL = 3
_COMMON_MODE_GROUP = "kac-derived-a1-level-1"

_SERIALIZED_FALSE_AUTHORITIES = (
    "exact_positive_overlay_authority",
    "category_mapping_authority",
    "category_equivalence_authority",
    "external_known_match_authority",
    "three_database_fold_authority",
    "three_database_unmatched_verdict_authority",
    "source_correctness_authority",
    "source_universe_completeness_authority",
    "ribbon_equivalence_authority",
    "umtc_equivalence_authority",
    "novelty_authority",
    "external_error_authority",
    "admission_authority",
    "release_authority",
    "writer_authority",
    "product_authority",
    "scientific_authority",
    "standalone_durable_authority",
)

_FACTORY_TOKEN = object()
_NONPRODUCTION_INJECTED_TEST_SEAM = object()


class Rank2ThreeDatabaseExactPositiveOverlayRejected(ValueError):
    """An exact join, count, or authority boundary failed closed."""


class Rank2ThreeDatabaseExactPositiveOverlayUnavailable(RuntimeError):
    """A required exact-pinned parent is unavailable."""


_PRODUCTION_THEOREM_TYPE = (
    THEOREM.ExternalA1ExactPresentationTheoremMatchExecution)
_PRODUCTION_THEOREM_RESULT = (
    THEOREM.ExternalA1ExactPresentationTheoremMatchExecution.result)
_PRODUCTION_THEOREM_AUTHORITY = (
    THEOREM.ExternalA1ExactPresentationTheoremMatchExecution.authority)
_PRODUCTION_THEOREM_STATUS = (
    THEOREM.ExternalA1ExactPresentationTheoremMatchExecution.match_status)
_PRODUCTION_THEOREM_VALIDATE = THEOREM.validate_execution
_PRODUCTION_THEOREM_REJECTED = (
    THEOREM.ExternalA1ExactPresentationTheoremMatchRejected)
_PRODUCTION_THEOREM_UNAVAILABLE = (
    THEOREM.ExternalA1ExactPresentationTheoremMatchUnavailable)
_PRODUCTION_THEOREM_AUTHORITY_VALUE = THEOREM.AUTHORITY
_PRODUCTION_THEOREM_STATUS_VALUE = THEOREM.MATCH_STATUS
_PRODUCTION_VALIDATE_IDENTITY = CI.validate_identity
_PRODUCTION_MINT_IDENTITY = CI.mint_identity
_PRODUCTION_BINDINGS = (
    (THEOREM, "validate_execution", _PRODUCTION_THEOREM_VALIDATE),
    (THEOREM, "ExternalA1ExactPresentationTheoremMatchRejected",
     _PRODUCTION_THEOREM_REJECTED),
    (THEOREM, "ExternalA1ExactPresentationTheoremMatchUnavailable",
     _PRODUCTION_THEOREM_UNAVAILABLE),
    (THEOREM, "AUTHORITY", _PRODUCTION_THEOREM_AUTHORITY_VALUE),
    (THEOREM, "MATCH_STATUS", _PRODUCTION_THEOREM_STATUS_VALUE),
    (CI, "validate_identity", _PRODUCTION_VALIDATE_IDENTITY),
    (CI, "mint_identity", _PRODUCTION_MINT_IDENTITY),
)


def _copy_exact(value: Any) -> Any:
    try:
        return CI.loads_exact_json(CI.canonical_json(value))
    except (TypeError, ValueError) as exc:
        raise Rank2ThreeDatabaseExactPositiveOverlayRejected(
            "overlay value is not exact JSON") from exc


def _canonical_bytes(value: Any) -> bytes:
    try:
        return CI.canonical_bytes(value)
    except (TypeError, ValueError) as exc:
        raise Rank2ThreeDatabaseExactPositiveOverlayRejected(
            "overlay value is not canonical exact JSON") from exc


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _result_id(body: dict[str, Any]) -> str:
    return RESULT_PREFIX + _sha256(
        RESULT_TAG + b"\0" + _canonical_bytes(body))


def _pair_id(body: dict[str, Any]) -> str:
    return "exact-positive-overlay-pair-sha256:" + _sha256(
        b"autotqft-exact-positive-overlay-pair@v1\0" +
        _canonical_bytes(body))


def _require_repository(repo: str) -> str:
    root = os.path.realpath(repo) if isinstance(repo, str) else ""
    if (
            type(repo) is not str or not repo or
            root != os.path.realpath(REPO) or
            root != os.path.realpath(THEOREM.REPO) or
            not os.path.isdir(root)):
        raise Rank2ThreeDatabaseExactPositiveOverlayRejected(
            "overlay repository differs from imported production bytes")
    return root


def _require_production_callpoints() -> None:
    if any(getattr(module, name, None) is not expected
           for module, name, expected in _PRODUCTION_BINDINGS):
        raise Rank2ThreeDatabaseExactPositiveOverlayRejected(
            "overlay production callpoint changed after import")
    if (
            THEOREM.ExternalA1ExactPresentationTheoremMatchExecution is not
                _PRODUCTION_THEOREM_TYPE or
            THEOREM.ExternalA1ExactPresentationTheoremMatchExecution.result is
                not _PRODUCTION_THEOREM_RESULT or
            THEOREM.ExternalA1ExactPresentationTheoremMatchExecution.authority
                is not _PRODUCTION_THEOREM_AUTHORITY or
            THEOREM.ExternalA1ExactPresentationTheoremMatchExecution.
                match_status is not _PRODUCTION_THEOREM_STATUS):
        raise Rank2ThreeDatabaseExactPositiveOverlayRejected(
            "overlay theorem capability surface changed after import")


def _load_exact(path: str, label: str) -> tuple[dict[str, Any], bytes]:
    if type(path) is not str or not path:
        raise Rank2ThreeDatabaseExactPositiveOverlayRejected(
            label + " path is absent")
    direct = os.path.abspath(path)
    if os.path.islink(direct) or (
            os.path.lexists(direct) and not os.path.isfile(direct)):
        raise Rank2ThreeDatabaseExactPositiveOverlayRejected(
            label + " is not a real regular file")
    if not os.path.exists(direct):
        raise Rank2ThreeDatabaseExactPositiveOverlayUnavailable(
            label + " is unavailable")
    try:
        with open(direct, "rb") as handle:
            raw = handle.read()
    except OSError as exc:
        raise Rank2ThreeDatabaseExactPositiveOverlayUnavailable(
            label + " is unavailable") from exc
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeError, TypeError, ValueError) as exc:
        raise Rank2ThreeDatabaseExactPositiveOverlayRejected(
            label + " is not strict exact JSON") from exc
    if _canonical_bytes(document) != raw:
        raise Rank2ThreeDatabaseExactPositiveOverlayRejected(
            label + " is not canonical exact JSON")
    return document, raw


def _require_pin(
        document: dict[str, Any], raw: bytes, pin: dict[str, Any],
        label: str) -> None:
    if (
            document.get("schema") != pin["schema"] or
            document.get(pin["id_field"]) != pin["artifact_id"] or
            len(raw) != pin["byte_count"] or
            _sha256(raw) != pin["sha256"]):
        raise Rank2ThreeDatabaseExactPositiveOverlayRejected(
            label + " differs from its frozen exact-byte pin")


def _artifact_reference(
        document: dict[str, Any], raw: bytes, id_field: str) -> dict[str, Any]:
    return {
        "schema": "scientific-artifact-reference@v1",
        "artifact_id": document[id_field],
        "artifact_schema": document["schema"],
        "media_type": "application/json",
        "byte_count": len(raw),
        "sha256": _sha256(raw),
    }


def _candidate_occurrence(candidate: dict[str, Any]) -> dict[str, Any]:
    try:
        occurrences = candidate["body"]["identity_occurrences"]
    except (KeyError, TypeError) as exc:
        raise Rank2ThreeDatabaseExactPositiveOverlayRejected(
            "candidate identity occurrences are absent") from exc
    matches = []
    for ordinal, occurrence in enumerate(occurrences, 1):
        try:
            result = occurrence["survivor_identity_result"]
            body = result["body"]
            semantic = body["semantic_subject"]
        except (KeyError, TypeError) as exc:
            raise Rank2ThreeDatabaseExactPositiveOverlayRejected(
                "candidate occurrence is malformed") from exc
        if semantic.get("id") == _TARGET_SP2_ID:
            try:
                _PRODUCTION_VALIDATE_IDENTITY(
                    semantic,
                    expected_domain=(
                        "autotqft.spine.r@equivalence-v1-joint-fr-gauge-2"),
                    expected_namespace="SP")
            except (KeyError, TypeError, ValueError) as exc:
                raise Rank2ThreeDatabaseExactPositiveOverlayRejected(
                    "candidate target SP2 identity is invalid") from exc
            if (
                    body.get("semantic_subject") !=
                        body.get("kernel", {}).get("semantic_subject") or
                    body.get("equivalence_ruleset") !=
                        "equivalence@v1-joint-fr-gauge@2" or
                    body.get("one_presentation_orbit_identity_established")
                        is not True):
                raise Rank2ThreeDatabaseExactPositiveOverlayRejected(
                    "candidate target occurrence lost its exact SP2 joins")
            matches.append((ordinal, occurrence, semantic))
    if (
            len(occurrences) != _CANDIDATE_OCCURRENCE_COUNT or
            len(matches) != 1 or matches[0][0] != _TARGET_CANDIDATE_ORDINAL or
            matches[0][1].get("survivor_locator", {}).get(
                "survivor_ordinal") != _TARGET_CANDIDATE_ORDINAL):
        raise Rank2ThreeDatabaseExactPositiveOverlayRejected(
            "target candidate was not uniquely derived at frozen occurrence 3")
    ordinal, occurrence, semantic = matches[0]
    return {
        "candidate_occurrence_ordinal": ordinal,
        "survivor_locator": _copy_exact(occurrence["survivor_locator"]),
        "survivor_identity_result_id": occurrence[
            "survivor_identity_result"]["result_id"],
        "occurrence_canonical_sha256": _sha256(
            _canonical_bytes(occurrence)),
        "semantic_subject": _copy_exact(semantic),
        "semantic_subject_id": semantic["id"],
        "semantic_subject_canonical_sha256": _sha256(
            _canonical_bytes(semantic)),
    }


def _scope_rows(scope: dict[str, Any]) -> list[dict[str, Any]]:
    try:
        rows = scope["body"]["reference_occurrences"]
    except (KeyError, TypeError) as exc:
        raise Rank2ThreeDatabaseExactPositiveOverlayRejected(
            "reference scope occurrences are absent") from exc
    if (
            len(rows) != _REFERENCE_OCCURRENCE_COUNT or
            any(type(row.get("occurrence_ordinal")) is not int or
                row["occurrence_ordinal"] != ordinal
                for ordinal, row in enumerate(rows))):
        raise Rank2ThreeDatabaseExactPositiveOverlayRejected(
            "reference scope occurrence order changed")
    return rows


def _theorem_matches(
        theorem_result: dict[str, Any], scope: dict[str, Any],
        scope_raw: bytes, candidate: dict[str, Any]) -> tuple[
            dict[str, Any], list[dict[str, Any]]]:
    try:
        body = theorem_result["body"]
        endpoint = body["validated_a1_handoff"]["endpoint"]
        identity = endpoint["braided_mathematical_category_identity"]
        receipts = body["match_receipts"]
    except (KeyError, TypeError) as exc:
        raise Rank2ThreeDatabaseExactPositiveOverlayRejected(
            "theorem application control is malformed") from exc
    expected_scope_binding = {
        "schema": scope["schema"],
        "scope_id": scope["scope_id"],
        "canonical_sha256": _sha256(scope_raw),
        "reference_occurrence_count": _REFERENCE_OCCURRENCE_COUNT,
    }
    if body.get("frozen_scope") != expected_scope_binding:
        raise Rank2ThreeDatabaseExactPositiveOverlayRejected(
            "theorem application and overlay scope bytes differ")
    try:
        _PRODUCTION_VALIDATE_IDENTITY(
            identity,
            expected_domain=(
                "autotqft.category.mathematical-identity.r@candidate-v1"),
            expected_namespace="CRI")
        sp2_from_target = _PRODUCTION_MINT_IDENTITY(
            candidate["semantic_subject"]["domain"],
            candidate["semantic_subject"]["namespace"],
            identity["payload"]["complete_scalar_sp2_payload"])
    except (KeyError, TypeError, ValueError) as exc:
        raise Rank2ThreeDatabaseExactPositiveOverlayRejected(
            "theorem target cannot be joined to the candidate SP2 payload") \
            from exc
    if (
            identity.get("id") != _TARGET_BRAIDED_ID or
            sp2_from_target != candidate["semantic_subject"]):
        raise Rank2ThreeDatabaseExactPositiveOverlayRejected(
            "candidate SP2 and theorem target braided identity differ")

    rows = _scope_rows(scope)
    matched = []
    seen_sources = set()
    for receipt in receipts:
        try:
            source = receipt["source_occurrence"]
            source_id = source["source_id"]
            coordinate = _TARGET_COORDINATES[source_id]
            ordinal = source["occurrence_ordinal"]
        except (KeyError, TypeError) as exc:
            raise Rank2ThreeDatabaseExactPositiveOverlayRejected(
                "theorem source receipt is outside the approved coordinates") \
                from exc
        if (
                source_id in seen_sources or
                source.get("record_id") != coordinate["record_id"] or
                source.get("source_locator") != coordinate["source_locator"] or
                ordinal != coordinate["expected_occurrence_ordinal"] or
                ordinal < 0 or ordinal >= len(rows) or
                source != rows[ordinal] or
                receipt.get("target_braided_mathematical_category_identity") !=
                    identity or
                receipt.get("common_mode_group") != _COMMON_MODE_GROUP or
                receipt.get("independent_scientific_corroboration") is not
                    False):
            raise Rank2ThreeDatabaseExactPositiveOverlayRejected(
                "theorem receipt did not exact-join one frozen scope occurrence")
        seen_sources.add(source_id)
        matched.append({
            "theorem_receipt_ordinal": receipt["receipt_ordinal"],
            "theorem_receipt_canonical_sha256": _sha256(
                _canonical_bytes(receipt)),
            "approved_decision_id": receipt["approved_decision_id"],
            "approved_theorem_binding_sha256": receipt[
                "approved_theorem_binding_sha256"],
            "source_occurrence": _copy_exact(source),
            "source_occurrence_canonical_sha256": _sha256(
                _canonical_bytes(source)),
            "prior_disposition": coordinate["prior_disposition"],
        })
    if seen_sources != set(_TARGET_COORDINATES) or len(matched) != 2:
        raise Rank2ThreeDatabaseExactPositiveOverlayRejected(
            "theorem application does not retain both approved occurrences")
    matched.sort(key=lambda row: row["theorem_receipt_ordinal"])
    return identity, matched


def _base_group(
        dossier: dict[str, Any], candidate_ordinal: int,
        reference_ordinal: int, prior_disposition: str) -> dict[str, Any]:
    matches = []
    for collection in (
            "rank_mismatch_receipts", "complete_n_fibre_receipts",
            "typed_unresolved_action_groups"):
        for envelope in dossier["body"].get(collection, []):
            group = envelope.get("body", envelope)
            if (
                    candidate_ordinal in
                        group.get("candidate_occurrence_ordinals", []) and
                    reference_ordinal in
                        group.get("reference_occurrence_ordinals", [])):
                matches.append((collection, envelope, group))
    if len(matches) != 1:
        raise Rank2ThreeDatabaseExactPositiveOverlayRejected(
            "base dossier does not cover the override pair exactly once")
    collection, envelope, group = matches[0]
    group_id = envelope.get("receipt_id") or envelope.get("group_id")
    candidates = group.get("candidate_occurrence_ordinals")
    references = group.get("reference_occurrence_ordinals")
    if (
            collection != "typed_unresolved_action_groups" or
            group.get("disposition") != prior_disposition or
            group.get("exact_positive_allowed") is not False or
            group.get("necessary_exclusion_established") is not False or
            type(group.get("occurrence_pair_count")) is not int or
            group["occurrence_pair_count"] !=
                len(candidates) * len(references) or
            not isinstance(group_id, str)):
        raise Rank2ThreeDatabaseExactPositiveOverlayRejected(
            "base pair is not one exact unresolved action")
    return {
        "collection": collection,
        "group_id": group_id,
        "group_canonical_sha256": _sha256(_canonical_bytes(envelope)),
        "group_occurrence_pair_count": group["occurrence_pair_count"],
        "prior_disposition": prior_disposition,
    }


def _coverage(dossier: dict[str, Any]) -> tuple[dict[str, int], dict[str, int]]:
    try:
        coverage = dossier["body"]["coverage"]
        base = coverage["disposition_occurrence_pair_counts"]
    except (KeyError, TypeError) as exc:
        raise Rank2ThreeDatabaseExactPositiveOverlayRejected(
            "base dossier coverage is absent") from exc
    if (
            base != _BASE_COUNTS or
            coverage.get("candidate_occurrence_count") !=
                _CANDIDATE_OCCURRENCE_COUNT or
            coverage.get("reference_occurrence_count") !=
                _REFERENCE_OCCURRENCE_COUNT or
            coverage.get("cartesian_occurrence_pair_count") !=
                _TOTAL_PAIR_COUNT or
            coverage.get(
                "every_candidate_reference_occurrence_accounted_exactly_once")
                is not True or
            coverage.get("occurrence_multiplicity_preserved") is not True or
            coverage.get("expanded_occurrence_pairs_materialized") is not
                False or
            sum(base.values()) != _TOTAL_PAIR_COUNT or
            sum(_OVERLAY_COUNTS.values()) != _TOTAL_PAIR_COUNT):
        raise Rank2ThreeDatabaseExactPositiveOverlayRejected(
            "base or overlaid occurrence-pair accounting changed")
    return _copy_exact(base), _copy_exact(_OVERLAY_COUNTS)


def _build_body(
        dossier: dict[str, Any], dossier_raw: bytes,
        candidate_document: dict[str, Any], candidate_raw: bytes,
        scope: dict[str, Any], scope_raw: bytes,
        theorem_result: dict[str, Any]) -> dict[str, Any]:
    candidate = _candidate_occurrence(candidate_document)
    identity, matches = _theorem_matches(
        theorem_result, scope, scope_raw, candidate)
    expected_candidate_ref = _artifact_reference(
        candidate_document, candidate_raw, "result_id")
    expected_scope_ref = _artifact_reference(scope, scope_raw, "scope_id")
    if (
            dossier["body"].get("candidate_result") !=
                expected_candidate_ref or
            dossier["body"].get("reference_scope") != expected_scope_ref):
        raise Rank2ThreeDatabaseExactPositiveOverlayRejected(
            "base dossier does not exact-bind the supplied candidate and scope")
    base_counts, overlay_counts = _coverage(dossier)
    overrides = []
    for match in matches:
        source = match["source_occurrence"]
        base_group = _base_group(
            dossier, candidate["candidate_occurrence_ordinal"],
            source["occurrence_ordinal"], match["prior_disposition"])
        pair_core = {
            "candidate_occurrence_ordinal": candidate[
                "candidate_occurrence_ordinal"],
            "candidate_semantic_subject_id": candidate[
                "semantic_subject_id"],
            "reference_occurrence_ordinal": source["occurrence_ordinal"],
            "source_id": source["source_id"],
            "record_id": source["record_id"],
            "source_locator": source["source_locator"],
            "prior_disposition": match["prior_disposition"],
            "overlay_disposition": (
                "EXACT_KNOWN_MATCH_BRAIDED_PRESENTATION_THEOREM"),
            "common_mode_group": _COMMON_MODE_GROUP,
        }
        overrides.append({
            "pair_id": _pair_id(pair_core),
            **pair_core,
            "source_occurrence_canonical_sha256": match[
                "source_occurrence_canonical_sha256"],
            "base_group": base_group,
            "theorem_receipt": {
                key: match[key] for key in (
                    "theorem_receipt_ordinal",
                    "theorem_receipt_canonical_sha256",
                    "approved_decision_id",
                    "approved_theorem_binding_sha256")
            },
        })
    overrides.sort(key=lambda row: row["reference_occurrence_ordinal"])
    if [row["reference_occurrence_ordinal"] for row in overrides] != [
            2917, 3447]:
        raise Rank2ThreeDatabaseExactPositiveOverlayRejected(
            "content-derived sparse override set changed")

    return {
        "activation": "nonproduction-sparse-overlay-control",
        "authority": SERIALIZED_AUTHORITY,
        "status": SERIALIZED_STATUS,
        "base_action_dossier": _artifact_reference(
            dossier, dossier_raw, "dossier_id"),
        "candidate_result": expected_candidate_ref,
        "reference_scope": expected_scope_ref,
        "theorem_application_control": {
            "schema": theorem_result["schema"],
            "result_id": theorem_result["result_id"],
            "canonical_sha256": _sha256(_canonical_bytes(theorem_result)),
            "sealed_execution_required_for_match_authority": True,
            "sealed_execution_authority": _PRODUCTION_THEOREM_AUTHORITY_VALUE,
            "sealed_execution_match_status": _PRODUCTION_THEOREM_STATUS_VALUE,
            "receipt_count": 2,
        },
        "candidate_occurrence": {
            key: value for key, value in candidate.items()
            if key != "semantic_subject"
        },
        "target_braided_mathematical_category_identity": {
            "id": identity["id"],
            "canonical_sha256": _sha256(_canonical_bytes(identity)),
            "complete_scalar_sp2_payload_sha256": _sha256(
                _canonical_bytes(
                    identity["payload"]["complete_scalar_sp2_payload"])),
        },
        "sparse_pair_overrides": overrides,
        "sparse_pair_override_count": 2,
        "common_mode_group": _COMMON_MODE_GROUP,
        "independent_scientific_corroboration_count": 0,
        "base_disposition_occurrence_pair_counts": base_counts,
        "overlay_disposition_occurrence_pair_counts": overlay_counts,
        "cartesian_occurrence_pair_count": _TOTAL_PAIR_COUNT,
        "unmodified_occurrence_pair_count": _TOTAL_PAIR_COUNT - 2,
        "candidate_occurrence_three_database_fold": {
            "candidate_occurrence_ordinal": _TARGET_CANDIDATE_ORDINAL,
            "anyonwiki": "UNRESOLVED_NO_EXACT_PRESENTATION_MATCH_IN_THIS_OVERLAY",
            "gannon_hoehn": "EXACT_KNOWN_MATCH_BRAIDED_PRESENTATION_THEOREM",
            "kac": "EXACT_KNOWN_MATCH_BRAIDED_PRESENTATION_THEOREM",
            "three_database_unmatched": False,
            "scope_is_one_candidate_occurrence_only": True,
        },
        "execution_topology": {
            "base_action_dossier_exact_reopen_count": 1,
            "candidate_result_exact_reopen_count": 1,
            "reference_scope_exact_reopen_count": 1,
            "sealed_theorem_execution_validation_count": 1,
            "complete_n_fibre_replay_count": 0,
            "candidate_c4_execution_count": 0,
            "candidate_c5_execution_count": 0,
            "candidate_julia_sp2_execution_count": 0,
            "candidate_sp2_algebra_execution_count": 0,
            "expanded_cartesian_pairs_materialized": False,
            "telemetry_verdict_authority": False,
        },
        "claim_boundaries": {
            "match_equivalence_notion": (
                "braided fusion category equivalence under "
                "equivalence@v1-joint-fr-gauge@2"),
            "candidate_selected_by_rank_or_n": False,
            "reference_selected_by_handwritten_ordinal": False,
            "two_source_occurrences_are_common_mode": True,
            "ribbon_or_umtc_match_claimed": False,
            "three_database_unmatched_for_candidate_occurrence": False,
            "other_candidate_occurrences_disposed": False,
            "novelty_or_admission_side_effect": False,
        },
        **{field: False for field in _SERIALIZED_FALSE_AUTHORITIES},
    }


@lru_cache(maxsize=1)
def _schema_validator() -> jsonschema.Draft202012Validator:
    try:
        with open(SCHEMA_PATH, "rb") as handle:
            schema = CI.loads_exact_json(handle.read().decode("utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, UnicodeError, TypeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise Rank2ThreeDatabaseExactPositiveOverlayUnavailable(
            "overlay schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def validate_result(document: dict[str, Any]) -> dict[str, Any]:
    exact = _copy_exact(document)
    try:
        _schema_validator().validate(exact)
    except jsonschema.ValidationError as exc:
        raise Rank2ThreeDatabaseExactPositiveOverlayRejected(
            "overlay schema rejected the serialized control") from exc
    body = exact["body"]
    if (
            exact["schema"] != SCHEMA or
            exact["canonicalizer"] != "autotqft-exact-json@v1" or
            exact["digest_algorithm"] != "sha256" or
            exact["overlay_id"] != _result_id(body) or
            body["activation"] != "nonproduction-sparse-overlay-control" or
            body["authority"] != SERIALIZED_AUTHORITY or
            body["status"] != SERIALIZED_STATUS or
            body["sparse_pair_override_count"] != 2 or
            len(body["sparse_pair_overrides"]) != 2 or
            body["cartesian_occurrence_pair_count"] != _TOTAL_PAIR_COUNT or
            body["unmodified_occurrence_pair_count"] !=
                _TOTAL_PAIR_COUNT - 2 or
            body["base_disposition_occurrence_pair_counts"] != _BASE_COUNTS or
            body["overlay_disposition_occurrence_pair_counts"] !=
                _OVERLAY_COUNTS or
            sum(body["overlay_disposition_occurrence_pair_counts"].values()) !=
                _TOTAL_PAIR_COUNT or
            any(body[field] is not False
                for field in _SERIALIZED_FALSE_AUTHORITIES)):
        raise Rank2ThreeDatabaseExactPositiveOverlayRejected(
            "serialized overlay crossed its authority or count boundary")
    overrides = body["sparse_pair_overrides"]
    pair_cores = []
    for row in overrides:
        pair_core = {
            key: row[key] for key in (
                "candidate_occurrence_ordinal",
                "candidate_semantic_subject_id",
                "reference_occurrence_ordinal", "source_id", "record_id",
                "source_locator", "prior_disposition",
                "overlay_disposition", "common_mode_group")
        }
        pair_cores.append(pair_core)
        coordinate = _TARGET_COORDINATES.get(row["source_id"])
        if (
                coordinate is None or
                row["pair_id"] != _pair_id(pair_core) or
                row["candidate_occurrence_ordinal"] !=
                    _TARGET_CANDIDATE_ORDINAL or
                row["candidate_semantic_subject_id"] != _TARGET_SP2_ID or
                row["record_id"] != coordinate["record_id"] or
                row["source_locator"] != coordinate["source_locator"] or
                row["reference_occurrence_ordinal"] !=
                    coordinate["expected_occurrence_ordinal"] or
                row["prior_disposition"] !=
                    coordinate["prior_disposition"] or
                row["overlay_disposition"] !=
                    "EXACT_KNOWN_MATCH_BRAIDED_PRESENTATION_THEOREM" or
                row["common_mode_group"] != _COMMON_MODE_GROUP):
            raise Rank2ThreeDatabaseExactPositiveOverlayRejected(
                "serialized sparse override changed its exact pair")
    if (
            [row["source_id"] for row in overrides] !=
                ["gannon_hoehn", "kac"] or
            body["target_braided_mathematical_category_identity"]["id"] !=
                _TARGET_BRAIDED_ID or
            body["candidate_occurrence"]["candidate_occurrence_ordinal"] !=
                _TARGET_CANDIDATE_ORDINAL or
            body["candidate_occurrence"]["semantic_subject_id"] !=
                _TARGET_SP2_ID or
            body["common_mode_group"] != _COMMON_MODE_GROUP or
            body["independent_scientific_corroboration_count"] != 0 or
            body["candidate_occurrence_three_database_fold"] != {
                "candidate_occurrence_ordinal": 3,
                "anyonwiki": (
                    "UNRESOLVED_NO_EXACT_PRESENTATION_MATCH_IN_THIS_OVERLAY"),
                "gannon_hoehn": (
                    "EXACT_KNOWN_MATCH_BRAIDED_PRESENTATION_THEOREM"),
                "kac": "EXACT_KNOWN_MATCH_BRAIDED_PRESENTATION_THEOREM",
                "three_database_unmatched": False,
                "scope_is_one_candidate_occurrence_only": True,
            } or
            body["execution_topology"] != {
                "base_action_dossier_exact_reopen_count": 1,
                "candidate_result_exact_reopen_count": 1,
                "reference_scope_exact_reopen_count": 1,
                "sealed_theorem_execution_validation_count": 1,
                "complete_n_fibre_replay_count": 0,
                "candidate_c4_execution_count": 0,
                "candidate_c5_execution_count": 0,
                "candidate_julia_sp2_execution_count": 0,
                "candidate_sp2_algebra_execution_count": 0,
                "expanded_cartesian_pairs_materialized": False,
                "telemetry_verdict_authority": False,
            }):
        raise Rank2ThreeDatabaseExactPositiveOverlayRejected(
            "serialized overlay changed its exact fold or topology")
    return exact


def _document(body: dict[str, Any]) -> dict[str, Any]:
    return validate_result({
        "schema": SCHEMA,
        "canonicalizer": "autotqft-exact-json@v1",
        "digest_algorithm": "sha256",
        "overlay_id": _result_id(body),
        "body": body,
    })


def _production_projection(
        dossier_path: str, candidate_result_path: str,
        reference_scope_path: str, theorem_execution, root: str):
    _require_production_callpoints()
    if type(theorem_execution) is not _PRODUCTION_THEOREM_TYPE:
        raise Rank2ThreeDatabaseExactPositiveOverlayRejected(
            "overlay requires the exact sealed theorem execution")
    try:
        validated = _PRODUCTION_THEOREM_VALIDATE(theorem_execution)
    except _PRODUCTION_THEOREM_UNAVAILABLE as exc:
        raise Rank2ThreeDatabaseExactPositiveOverlayUnavailable(
            "sealed theorem execution is unavailable") from exc
    except _PRODUCTION_THEOREM_REJECTED as exc:
        raise Rank2ThreeDatabaseExactPositiveOverlayRejected(
            "sealed theorem execution is invalid") from exc
    if validated is not theorem_execution:
        raise Rank2ThreeDatabaseExactPositiveOverlayRejected(
            "theorem execution validator changed the retained capability")
    theorem_result = _PRODUCTION_THEOREM_RESULT.__get__(
        theorem_execution, _PRODUCTION_THEOREM_TYPE)
    if (
            _PRODUCTION_THEOREM_AUTHORITY.__get__(
                theorem_execution, _PRODUCTION_THEOREM_TYPE) !=
                _PRODUCTION_THEOREM_AUTHORITY_VALUE or
            _PRODUCTION_THEOREM_STATUS.__get__(
                theorem_execution, _PRODUCTION_THEOREM_TYPE) !=
                _PRODUCTION_THEOREM_STATUS_VALUE):
        raise Rank2ThreeDatabaseExactPositiveOverlayRejected(
            "sealed theorem execution lost its exact match authority")
    dossier, dossier_raw = _load_exact(
        dossier_path, "base rank2 action dossier")
    candidate, candidate_raw = _load_exact(
        candidate_result_path, "bounded-rank2 candidate result")
    scope, scope_raw = _load_exact(
        reference_scope_path, "three-database reference scope")
    _require_pin(dossier, dossier_raw, _EXPECTED_DOSSIER, "base dossier")
    _require_pin(candidate, candidate_raw, _EXPECTED_CANDIDATE, "candidate")
    _require_pin(scope, scope_raw, _EXPECTED_SCOPE, "reference scope")
    result = _document(_build_body(
        dossier, dossier_raw, candidate, candidate_raw, scope, scope_raw,
        theorem_result))
    return result, (dossier_raw, candidate_raw, scope_raw)


class Rank2ThreeDatabaseExactPositiveOverlayExecution:
    """Immutable process-local exact-positive overlay capability."""

    __slots__ = (
        "_dossier_path", "_candidate_path", "_scope_path", "_input_raws",
        "_theorem_execution", "_result_raw", "_repo", "_sealed")

    def __init__(
            self, dossier_path, candidate_path, scope_path, input_raws,
            theorem_execution, result, *, repo, _factory_token=None):
        if _factory_token is not _FACTORY_TOKEN:
            raise Rank2ThreeDatabaseExactPositiveOverlayRejected(
                "overlay execution lacks its exact factory")
        root = _require_repository(repo)
        if (
                type(theorem_execution) is not _PRODUCTION_THEOREM_TYPE or
                not isinstance(input_raws, tuple) or len(input_raws) != 3 or
                any(not isinstance(raw, bytes) for raw in input_raws)):
            raise Rank2ThreeDatabaseExactPositiveOverlayRejected(
                "overlay execution lacks its exact causal parents")
        exact = validate_result(result)
        object.__setattr__(self, "_dossier_path", os.path.realpath(dossier_path))
        object.__setattr__(self, "_candidate_path", os.path.realpath(candidate_path))
        object.__setattr__(self, "_scope_path", os.path.realpath(scope_path))
        object.__setattr__(self, "_input_raws", tuple(bytes(r) for r in input_raws))
        object.__setattr__(self, "_theorem_execution", theorem_execution)
        object.__setattr__(self, "_result_raw", _canonical_bytes(exact))
        object.__setattr__(self, "_repo", root)
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        raise AttributeError("exact-positive overlay executions are immutable")

    def __reduce__(self):
        raise TypeError("exact-positive overlay executions are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("exact-positive overlay executions are process-local")

    @property
    def result(self):
        return validate_result(CI.loads_exact_json(
            self._result_raw.decode("utf-8")))

    @property
    def authority(self):
        return CAPABILITY_AUTHORITY

    @property
    def exact_positive_match_count(self):
        return 2

    @property
    def three_database_unmatched(self):
        return False


def apply_sparse_exact_positive_overlay(
        *, base_dossier_path: str, candidate_result_path: str,
        reference_scope_path: str, theorem_execution, repo: str = REPO):
    """Return the sealed overlay capability for the exact frozen parents."""
    root = _require_repository(repo)
    result, input_raws = _production_projection(
        base_dossier_path, candidate_result_path, reference_scope_path,
        theorem_execution, root)
    return Rank2ThreeDatabaseExactPositiveOverlayExecution(
        base_dossier_path, candidate_result_path, reference_scope_path,
        input_raws, theorem_execution, result, repo=root,
        _factory_token=_FACTORY_TOKEN)


def validate_execution(execution):
    """Reopen every exact parent and replay only the theorem causal chain."""
    _require_production_callpoints()
    if (
            type(execution) is not
                Rank2ThreeDatabaseExactPositiveOverlayExecution or
            execution._sealed is not True):
        raise Rank2ThreeDatabaseExactPositiveOverlayRejected(
            "overlay validation requires its sealed process-local capability")
    root = _require_repository(execution._repo)
    expected, input_raws = _production_projection(
        execution._dossier_path, execution._candidate_path,
        execution._scope_path, execution._theorem_execution, root)
    if (
            input_raws != execution._input_raws or
            _canonical_bytes(expected) != execution._result_raw):
        raise Rank2ThreeDatabaseExactPositiveOverlayRejected(
            "overlay execution differs from its exact causal parents")
    return execution


def _nonproduction_overlay_from_documents(
        dossier, candidate, scope, theorem_result, *, _test_token=None):
    """Private focused seam; it can emit only a serialized control."""
    if _test_token is not _NONPRODUCTION_INJECTED_TEST_SEAM:
        raise Rank2ThreeDatabaseExactPositiveOverlayRejected(
            "synthetic overlay lacks its private test capability")
    dossier_raw = _canonical_bytes(dossier)
    candidate_raw = _canonical_bytes(candidate)
    scope_raw = _canonical_bytes(scope)
    return _document(_build_body(
        dossier, dossier_raw, candidate, candidate_raw, scope, scope_raw,
        theorem_result))
