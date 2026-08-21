#!/usr/bin/env python3
"""Exact-positive level-two overlay for the historical rank-three dossier.

This successor leaves the current-profile inactive registration untouched.  It
binds the exact historical rank-three action dossier, the frozen 31-occurrence
candidate, the frozen 3,848-occurrence reference scope, and one sealed A1
levels-2--4 theorem execution.  Only candidate occurrences 3 and 8 and the
GHY/Kac level-two source occurrences are overridden.

The serialized overlay is always a zero-authority control.  Exact-positive
authority exists only in the immutable process-local execution returned by
``apply_sparse_exact_positive_overlay``.  This module never calls the action
executor, a complete-N fibre, C4, C5, or Julia SP2 computation.
"""

from __future__ import annotations

import hashlib
import os
from pathlib import Path
from typing import Any

import jsonschema

import canonical_identity as CI
import external_a1_levels_2_4_exact_presentation_theorem_match as THEOREM
import rank3_level2_three_database_exact_positive_overlay as DESIGN
import solver_verifier_bounded_rank3_historical_three_database_action_executor \
    as ACTION


SCHEMA = (
    "rank3-level2-historical-three-database-exact-positive-overlay@"
    "v1-candidate")
REGISTRATION_SCHEMA = (
    "rank3-level2-historical-three-database-overlay-registration@"
    "v1-candidate")
SERIALIZED_STATUS = (
    "NONAUTHORITATIVE_HISTORICAL_RANK3_LEVEL2_OVERLAY_CONTROL")
SERIALIZED_AUTHORITY = (
    "four_content_bound_braided_match_control_process_local_execution_"
    "required")
CAPABILITY_AUTHORITY = (
    "four_exact_braided_presentation_matches_for_two_bound_rank3_"
    "occurrences_three_database_unmatched_false_no_novelty_no_admission")
REGISTRATION_STATUS = (
    "EXACT_LEGACY_DOSSIER_REGISTERED_REAL_OVERLAY_UNRUN")
RESULT_PREFIX = "rank3-level2-historical-three-db-overlay-sha256:"
REGISTRATION_PREFIX = (
    "rank3-level2-historical-three-db-overlay-registration-sha256:")

_HERE = Path(__file__).resolve().parent
REPO = str(_HERE.parent)
SCHEMA_PATH = _HERE / "schemas" / (
    "rank3_level2_historical_three_database_exact_positive_overlay_"
    "v1_candidate.schema.json")
REGISTRATION_PATH = _HERE / "campaigns" / (
    "rank3_level2_historical_three_database_exact_positive_overlay_"
    "registration_v1.json")
_FROZEN_REPOSITORY_ROOT = os.path.realpath(REPO)

_EXPECTED_DOSSIER = {
    "schema": (
        "bounded-rank3-historical-three-database-action-dossier@"
        "v1-candidate"),
    "id_field": "dossier_id",
    "artifact_id": (
        "bounded-rank3-historical-three-db-action-sha256-"
        "cd5c589cde16beb9e9da09ff456fdb0d171a3c11c144724b791eed25e5dc5df4"),
    "byte_count": 2775663,
    "sha256": (
        "33fde3bd33e703278a02f9ca64835d80abbbfa750a1b37c198d89b8704bcfb9b"),
}
_EXPECTED_CANDIDATE = {
    "schema": "causal-discovery-bounded-rank3-result@v1-candidate",
    "id_field": "result_id",
    "artifact_id": (
        "causal-discovery-bounded-rank3-result-sha256-"
        "9a35801f85f331859fe3f24d2c4ce38926b911fac3e4d9ef71685d3878c35d4f"),
    "byte_count": 1763993,
    "sha256": (
        "e126b08103a7c6730cff1e4309a8594849474cde664f378415efb8ba2bfee2fb"),
}
_EXPECTED_SCOPE = {
    "schema": "three-database-reference-scope@v1-candidate",
    "id_field": "scope_id",
    "artifact_id": (
        "three-database-reference-scope-sha256:"
        "2e30a3ec48a8759501869582bfe82d27440cc1972bd2d778e38b772604a0d085"),
    "byte_count": 6550695,
    "sha256": (
        "91aa05241ee9a1096d2c9bdce603d3d88158ba75c6ab169b0c8cf1abba528fc8"),
}
_BASE_DESIGN_REGISTRATION = {
    "artifact_id": (
        "rank3-level2-three-database-overlay-registration-sha256:"
        "434c92f35d11086557dd5ea8f8eaa4f71cf8c8a87b0f148678ae1625ab12b54e"),
    "byte_count": 12064,
    "sha256": (
        "32bedb46a8bb4921532604bfed737421b8efdd99f0caf6e1c168a3191e85e0d2"),
}
_TARGET_SP2_ID = DESIGN._TARGET_SP2_R_ID
_TARGET_BRAIDED_ID = DESIGN._TARGET_CRI2_ID
_COMMON_MODE_GROUP = DESIGN._COMMON_MODE_GROUP
_APPROVED_DECISION_ID = (
    "external-a1-levels-2-4-bridge-decision-sha256:"
    "6c7a71ef3cbcf1030c72e7a5a5ed7e3f6f36e113612d9ddd10d3d21950d32310")
_APPROVED_THEOREM_BINDING_SHA256 = (
    "fc8d460f3c6773c6b79ee8678c9be82d69ce8d189570d99dc666beb387d21800")
_TARGET_CANDIDATES = CI.loads_exact_json(CI.canonical_json(
    list(DESIGN._CANDIDATE_TARGETS)))
_TARGET_REFERENCES = CI.loads_exact_json(CI.canonical_json(
    list(DESIGN._REFERENCE_TARGETS)))
_CANDIDATE_OCCURRENCE_HASHES = {
    3: "2b2108b58a5a396a363f37c925b45cd789d38bb95c1e3529dfb12d4157c7d707",
    8: "735e75518d8b325d74b0389f2cc8e8d1ea98f752b68129dad290be45eec9d06b",
}
_REFERENCE_OCCURRENCE_HASHES = {
    2928: "79b1a53ceaff8c57bcb19e679ea79273118f189ce9185c00fc9f00392af44f7e",
    3458: "958f10670c2eecb37ecc10fcd9606cdb7e460c2f9e1bf261c08a0190e58f6901",
}
_PRIOR_GROUPS = {
    "gannon_hoehn": {
        "group_id": (
            "typed-reference-action-group-sha256:"
            "4d3fc5d18cfc056044a314c82d3c2f5b4617877bda1719d3268c62c6e43a7be6"),
        "canonical_sha256": (
            "07ca635fe116f881a31b051607aad05ccda125eb07b2fcc94370f437b422e327"),
        "occurrence_pair_count": 640,
        "candidate_occurrence_count": 16,
        "reference_occurrence_count": 40,
        "disposition": "UNRESOLVED_COMPATIBLE_RANK_NO_COMPLETE_N",
    },
    "kac": {
        "group_id": (
            "typed-reference-action-group-sha256:"
            "5c6010f30c8cfef8dc6b7d7675e518b2bf57875fb8fc6540441b25eb4f09f673"),
        "canonical_sha256": (
            "5272669041dd0f2b7532d6fe93b033058c84b01291d72308930fc7427cea393e"),
        "occurrence_pair_count": 6816,
        "candidate_occurrence_count": 16,
        "reference_occurrence_count": 426,
        "disposition": "UNRESOLVED_KAC_REFERENCE_ROLE",
    },
}
_BASE_COUNTS = {
    "NECESSARY_EXCLUSION_EMPTY_UNIT_FIXING_N_FIBRE": 1683,
    "NECESSARY_EXCLUSION_EXACT_RANK_MISMATCH": 81499,
    "NOT_APPLICABLE_NONCATEGORY_RECORD": 20243,
    "UNRESOLVED_COMPATIBLE_RANK_NO_COMPLETE_N": 1240,
    "UNRESOLVED_KAC_REFERENCE_ROLE": 13206,
    "UNRESOLVED_NONEMPTY_UNIT_FIXING_N_FIBRE": 735,
    "UNRESOLVED_NO_EXACT_COMPARISON": 682,
}
_OVERLAY_COUNTS = {
    **_BASE_COUNTS,
    "UNRESOLVED_COMPATIBLE_RANK_NO_COMPLETE_N": 1238,
    "UNRESOLVED_KAC_REFERENCE_ROLE": 13204,
    "EXACT_KNOWN_MATCH_BRAIDED_PRESENTATION_THEOREM": 4,
}
_TOTAL_PAIR_COUNT = 119288
_CANDIDATE_OCCURRENCE_COUNT = 31
_REFERENCE_OCCURRENCE_COUNT = 3848
_TARGET_CANDIDATE_ORDINALS = (3, 8)
_TARGET_REFERENCE_ORDINALS = (2928, 3458)

_FALSE_AUTHORITIES = (
    "base_action_dossier_authority",
    "prior_disposition_receipt_authority",
    "candidate_occurrence_join_authority",
    "exact_positive_overlay_authority",
    "category_reference_role_change_authority",
    "category_mapping_authority",
    "category_equivalence_authority",
    "external_known_match_authority",
    "three_database_fold_authority",
    "three_database_unmatched_verdict_authority",
    "ribbon_equivalence_authority",
    "umtc_equivalence_authority",
    "source_correctness_authority",
    "source_universe_completeness_authority",
    "external_error_authority",
    "novelty_authority",
    "admission_authority",
    "release_authority",
    "writer_authority",
    "product_authority",
    "scientific_authority",
    "standalone_durable_authority",
)
_IMPLEMENTATION_FILES = (
    "prototype/"
    "rank3_level2_historical_three_database_exact_positive_overlay.py",
    "prototype/schemas/"
    "rank3_level2_historical_three_database_exact_positive_overlay_"
    "v1_candidate.schema.json",
    "prototype/campaigns/"
    "rank3_level2_historical_three_database_exact_positive_overlay_"
    "registration_v1.json",
    "prototype/rank3_level2_three_database_exact_positive_overlay.py",
    "prototype/campaigns/"
    "rank3_level2_three_database_exact_positive_overlay_registration_v1.json",
    "prototype/"
    "solver_verifier_bounded_rank3_historical_three_database_action_executor.py",
    "prototype/"
    "external_a1_levels_2_4_exact_presentation_theorem_match.py",
    "prototype/canonical_identity.py",
)
_NONPRODUCTION_INJECTED_TEST_SEAM = object()


class Rank3Level2HistoricalOverlayRejected(ValueError):
    """An exact pin, occurrence join, count, or authority failed."""


class Rank3Level2HistoricalOverlayUnavailable(RuntimeError):
    """A required exact parent is unavailable."""


class Rank3Level2HistoricalOverlayDisagreement(RuntimeError):
    """Individually valid causal parents disagree."""


_PRODUCTION_THEOREM_TYPE = (
    THEOREM.ExternalA1LevelsTwoThroughFourTheoremMatchExecution)
_PRODUCTION_THEOREM_RESULT = _PRODUCTION_THEOREM_TYPE.result
_PRODUCTION_THEOREM_AUTHORITY = _PRODUCTION_THEOREM_TYPE.authority
_PRODUCTION_THEOREM_STATUS = _PRODUCTION_THEOREM_TYPE.match_status
_PRODUCTION_THEOREM_LEVELS = _PRODUCTION_THEOREM_TYPE.matched_levels
_PRODUCTION_THEOREM_VALIDATE = THEOREM.validate_execution
_PRODUCTION_THEOREM_VALIDATE_RESULT = THEOREM.validate_result
_PRODUCTION_THEOREM_AUTHORITY_VALUE = THEOREM.AUTHORITY
_PRODUCTION_THEOREM_STATUS_VALUE = THEOREM.MATCH_STATUS
_PRODUCTION_THEOREM_SCHEMA = THEOREM.SCHEMA
_PRODUCTION_THEOREM_UNAVAILABLE = (
    THEOREM.ExternalA1LevelsTwoThroughFourTheoremMatchUnavailable)
_PRODUCTION_THEOREM_REJECTED = (
    THEOREM.ExternalA1LevelsTwoThroughFourTheoremMatchRejected)
_PRODUCTION_ACTION_REJECTED = ACTION.HistoricalRank3ActionRejected
_PRODUCTION_ACTION_UNAVAILABLE = ACTION.HistoricalRank3ActionUnavailable
_PRODUCTION_ACTION_DISAGREEMENT = ACTION.HistoricalRank3ActionDisagreement
_PRODUCTION_BASE_REJECTED = ACTION.BASE.BoundedThreeDatabaseActionRejected
_PRODUCTION_BASE_UNAVAILABLE = (
    ACTION.BASE.BoundedThreeDatabaseActionUnavailable)
_PRODUCTION_BASE_DISAGREEMENT = (
    ACTION.BASE.BoundedThreeDatabaseActionDisagreement)
_PRODUCTION_HISTORICAL_REJECTED = (
    ACTION.HISTORICAL.HistoricalRank3ReplayRejected)
_PRODUCTION_HISTORICAL_UNAVAILABLE = (
    ACTION.HISTORICAL.HistoricalRank3ReplayUnavailable)
_PRODUCTION_HISTORICAL_DISAGREEMENT = (
    ACTION.HISTORICAL.HistoricalRank3ReplayDisagreement)
_PRODUCTION_DESIGN_REJECTED = DESIGN.Rank3Level2ExactPositiveOverlayRejected
_PRODUCTION_DESIGN_UNAVAILABLE = (
    DESIGN.Rank3Level2ExactPositiveOverlayUnavailable)
_PRODUCTION_DESIGN_DISAGREEMENT = (
    DESIGN.Rank3Level2ExactPositiveOverlayDisagreement)
_PRODUCTION_ACTION_SCHEMA_VALIDATOR = ACTION._schema_validator
_PRODUCTION_ACTION_GUARD = ACTION._require_production_callpoints
_PRODUCTION_ACTION_DOSSIER_ID = ACTION._dossier_id
_PRODUCTION_ACTION_IMPLEMENTATION = ACTION._implementation_binding
_PRODUCTION_ACTION_BASE_PROJECTION = ACTION._base_action_projection_core
_PRODUCTION_BASE_SCHEMA_VALIDATOR = ACTION.BASE._schema_validator
_PRODUCTION_HISTORICAL_RECEIPT_VALIDATE = (
    ACTION.HISTORICAL.validate_receipt)
_PRODUCTION_DESIGN_LOAD = DESIGN.load_registration
_PRODUCTION_DESIGN_VALIDATE = DESIGN.validate_registration
_PRODUCTION_DESIGN_GUARD = DESIGN._require_production_callpoints
_PRODUCTION_VALIDATE_IDENTITY = CI.validate_identity
_PRODUCTION_DESIGN_REGISTRATION_PATH = DESIGN.REGISTRATION_PATH
_PRODUCTION_DESIGN_REPO = os.path.realpath(DESIGN.REPO)
_PRODUCTION_ACTION_REPO = os.path.realpath(ACTION.REPO)
_PRODUCTION_THEOREM_REPO = os.path.realpath(THEOREM.REPO)
_PRODUCTION_ACTION_LEGACY_PROFILE = ACTION.HISTORICAL.LEGACY_PROFILE
_PRODUCTION_DESIGN_SCHEMA = DESIGN.SCHEMA

_PRODUCTION_EXTERNAL_CALLPOINTS = (
    _PRODUCTION_THEOREM_VALIDATE,
    _PRODUCTION_THEOREM_VALIDATE_RESULT,
    _PRODUCTION_ACTION_SCHEMA_VALIDATOR,
    _PRODUCTION_ACTION_GUARD,
    _PRODUCTION_ACTION_DOSSIER_ID,
    _PRODUCTION_ACTION_IMPLEMENTATION,
    _PRODUCTION_ACTION_BASE_PROJECTION,
    _PRODUCTION_BASE_SCHEMA_VALIDATOR,
    _PRODUCTION_HISTORICAL_RECEIPT_VALIDATE,
    _PRODUCTION_DESIGN_LOAD,
    _PRODUCTION_DESIGN_VALIDATE,
    _PRODUCTION_DESIGN_GUARD,
    _PRODUCTION_VALIDATE_IDENTITY,
)
_PRODUCTION_EXTERNAL_IDENTITY_SURFACE = (
    _PRODUCTION_THEOREM_TYPE,
    _PRODUCTION_THEOREM_RESULT,
    _PRODUCTION_THEOREM_AUTHORITY,
    _PRODUCTION_THEOREM_STATUS,
    _PRODUCTION_THEOREM_LEVELS,
    _PRODUCTION_THEOREM_UNAVAILABLE,
    _PRODUCTION_THEOREM_REJECTED,
    _PRODUCTION_ACTION_REJECTED,
    _PRODUCTION_ACTION_UNAVAILABLE,
    _PRODUCTION_ACTION_DISAGREEMENT,
    _PRODUCTION_BASE_REJECTED,
    _PRODUCTION_BASE_UNAVAILABLE,
    _PRODUCTION_BASE_DISAGREEMENT,
    _PRODUCTION_HISTORICAL_REJECTED,
    _PRODUCTION_HISTORICAL_UNAVAILABLE,
    _PRODUCTION_HISTORICAL_DISAGREEMENT,
    _PRODUCTION_DESIGN_REJECTED,
    _PRODUCTION_DESIGN_UNAVAILABLE,
    _PRODUCTION_DESIGN_DISAGREEMENT,
    _PRODUCTION_DESIGN_REGISTRATION_PATH,
)
_PRODUCTION_EXTERNAL_VALUE_SURFACE = (
    _PRODUCTION_THEOREM_AUTHORITY_VALUE,
    _PRODUCTION_THEOREM_STATUS_VALUE,
    _PRODUCTION_THEOREM_SCHEMA,
    _PRODUCTION_DESIGN_REPO,
    _PRODUCTION_ACTION_REPO,
    _PRODUCTION_THEOREM_REPO,
    _PRODUCTION_ACTION_LEGACY_PROFILE,
    _PRODUCTION_DESIGN_SCHEMA,
)


def _copy_exact(value: Any) -> Any:
    try:
        return CI.loads_exact_json(CI.canonical_json(value))
    except (TypeError, ValueError) as exc:
        raise Rank3Level2HistoricalOverlayRejected(
            "historical overlay value is not exact JSON") from exc


def _canonical_bytes(value: Any) -> bytes:
    try:
        return CI.canonical_bytes(value)
    except (TypeError, ValueError) as exc:
        raise Rank3Level2HistoricalOverlayRejected(
            "historical overlay value is not canonical JSON") from exc


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _result_id(body: dict[str, Any]) -> str:
    return RESULT_PREFIX + _sha256(
        b"autotqft-rank3-level2-historical-overlay@v1\0" +
        _canonical_bytes(body))


def _registration_id(body: dict[str, Any]) -> str:
    return REGISTRATION_PREFIX + _sha256(
        b"autotqft-rank3-level2-historical-overlay-registration@v1\0" +
        _canonical_bytes(body))


def _pair_id(body: dict[str, Any]) -> str:
    return "rank3-level2-exact-positive-pair-sha256:" + _sha256(
        b"autotqft-rank3-level2-exact-positive-pair@v1\0" +
        _canonical_bytes(body))


def _require_repository(repo: str = REPO) -> str:
    try:
        root = os.path.realpath(os.fspath(repo))
    except (TypeError, ValueError) as exc:
        raise Rank3Level2HistoricalOverlayRejected(
            "historical overlay repository is malformed") from exc
    if (
            root != _FROZEN_REPOSITORY_ROOT or
            root != _PRODUCTION_DESIGN_REPO or
            root != _PRODUCTION_ACTION_REPO or
            root != _PRODUCTION_THEOREM_REPO or
            not os.path.isdir(root)):
        raise Rank3Level2HistoricalOverlayRejected(
            "historical overlay requires its imported repository")
    return root


def _load_exact(path: str | Path, label: str) -> tuple[dict[str, Any], bytes]:
    try:
        direct = os.path.abspath(os.fspath(path))
        resolved = os.path.realpath(direct)
    except (TypeError, ValueError) as exc:
        raise Rank3Level2HistoricalOverlayRejected(
            label + " path is malformed") from exc
    if (
            direct != resolved or os.path.islink(direct) or
            not os.path.isfile(resolved)):
        raise Rank3Level2HistoricalOverlayUnavailable(
            label + " is unavailable")
    try:
        raw = Path(resolved).read_bytes()
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except OSError as exc:
        raise Rank3Level2HistoricalOverlayUnavailable(
            label + " is unavailable") from exc
    except (UnicodeError, TypeError, ValueError) as exc:
        raise Rank3Level2HistoricalOverlayRejected(
            label + " is not strict exact JSON") from exc
    if _canonical_bytes(document) != raw:
        raise Rank3Level2HistoricalOverlayRejected(
            label + " is not canonical exact JSON")
    return document, raw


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


def _require_pin(
        document: dict[str, Any], raw: bytes, pin: dict[str, Any],
        label: str) -> None:
    if (
            document.get("schema") != pin["schema"] or
            document.get(pin["id_field"]) != pin["artifact_id"] or
            len(raw) != pin["byte_count"] or
            _sha256(raw) != pin["sha256"]):
        raise Rank3Level2HistoricalOverlayRejected(
            label + " differs from its exact frozen pin")


def _file_binding(repo: str, relative: str) -> dict[str, Any]:
    direct = os.path.abspath(os.path.join(repo, *relative.split("/")))
    resolved = os.path.realpath(direct)
    if (
            direct != resolved or
            os.path.commonpath([repo, resolved]) != repo or
            os.path.islink(direct) or not os.path.isfile(resolved)):
        raise Rank3Level2HistoricalOverlayUnavailable(
            "historical overlay implementation is unavailable: " + relative)
    try:
        raw = Path(resolved).read_bytes()
    except OSError as exc:
        raise Rank3Level2HistoricalOverlayUnavailable(
            "historical overlay implementation is unavailable: " +
            relative) from exc
    return {
        "relative_path": relative,
        "byte_count": len(raw),
        "sha256": _sha256(raw),
    }


def _implementation_binding(repo: str) -> dict[str, Any]:
    return {
        "profile": (
            "rank3-level2-historical-three-database-overlay@candidate-v1"),
        "files": [_file_binding(repo, row) for row in _IMPLEMENTATION_FILES],
        "complete_transitive_component_closure_claimed": False,
    }


def _registration_body() -> dict[str, Any]:
    return {
        "authority": (
            "exact_parent_registration_only_no_serialized_match_authority"),
        "status": REGISTRATION_STATUS,
        "base_design_registration": {
            "schema": _PRODUCTION_DESIGN_SCHEMA,
            **_BASE_DESIGN_REGISTRATION,
        },
        "historical_action_dossier": _copy_exact(_EXPECTED_DOSSIER),
        "candidate_result": _copy_exact(_EXPECTED_CANDIDATE),
        "reference_scope": _copy_exact(_EXPECTED_SCOPE),
        "candidate_occurrence_ordinals": list(_TARGET_CANDIDATE_ORDINALS),
        "reference_occurrence_ordinals": list(_TARGET_REFERENCE_ORDINALS),
        "prior_disposition_groups": _copy_exact(_PRIOR_GROUPS),
        "base_disposition_occurrence_pair_counts": _copy_exact(_BASE_COUNTS),
        "overlay_disposition_occurrence_pair_counts": _copy_exact(
            _OVERLAY_COUNTS),
        "cartesian_occurrence_pair_count": _TOTAL_PAIR_COUNT,
        "exact_positive_pair_count": 4,
        "unmodified_occurrence_pair_count": _TOTAL_PAIR_COUNT - 4,
        "common_mode_group": _COMMON_MODE_GROUP,
        "real_overlay_run_status": "UNRUN",
        "registration_claim_boundaries": {
            "dossier_post_run_audit_status": "ACCEPTED_P0_0_P1_0",
            "dossier_post_run_audit_exact_bytes": True,
            "theorem_execution_present": False,
            "candidate_or_scope_reopened": False,
            "overlay_executed": False,
        },
        "authority_boundaries": {
            field: False for field in _FALSE_AUTHORITIES
        },
    }


def build_registration() -> dict[str, Any]:
    body = _registration_body()
    return {
        "schema": REGISTRATION_SCHEMA,
        "canonicalizer": "autotqft-exact-json@v1",
        "digest_algorithm": "sha256",
        "registration_id": _registration_id(body),
        "body": body,
    }


def validate_registration(document: Any) -> dict[str, Any]:
    exact = _copy_exact(document)
    if (
            exact != build_registration() or
            exact.get("registration_id") !=
                _registration_id(exact.get("body", {})) or
            any(exact["body"]["authority_boundaries"].values())):
        raise Rank3Level2HistoricalOverlayRejected(
            "historical overlay registration differs from frozen inputs")
    return exact


def load_registration(
        path: str | Path = REGISTRATION_PATH) -> dict[str, Any]:
    try:
        raw = Path(path).read_bytes()
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except OSError as exc:
        raise Rank3Level2HistoricalOverlayUnavailable(
            "historical overlay registration is unavailable") from exc
    except (UnicodeError, TypeError, ValueError) as exc:
        raise Rank3Level2HistoricalOverlayRejected(
            "historical overlay registration is malformed") from exc
    if _canonical_bytes(document) + b"\n" != raw:
        raise Rank3Level2HistoricalOverlayRejected(
            "historical overlay registration is not one canonical line")
    return validate_registration(document)


def _schema_validator() -> jsonschema.Draft202012Validator:
    try:
        schema = CI.loads_exact_json(SCHEMA_PATH.read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, UnicodeError, TypeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise Rank3Level2HistoricalOverlayUnavailable(
            "historical overlay schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def _require_external_callpoints_core(
        _expected_callpoints=_PRODUCTION_EXTERNAL_CALLPOINTS,
        _expected_identity=_PRODUCTION_EXTERNAL_IDENTITY_SURFACE,
        _expected_values=_PRODUCTION_EXTERNAL_VALUE_SURFACE) -> None:
    current_callpoints = (
        getattr(THEOREM, "validate_execution", None),
        getattr(THEOREM, "validate_result", None),
        getattr(ACTION, "_schema_validator", None),
        getattr(ACTION, "_require_production_callpoints", None),
        getattr(ACTION, "_dossier_id", None),
        getattr(ACTION, "_implementation_binding", None),
        getattr(ACTION, "_base_action_projection_core", None),
        getattr(ACTION.BASE, "_schema_validator", None),
        getattr(ACTION.HISTORICAL, "validate_receipt", None),
        getattr(DESIGN, "load_registration", None),
        getattr(DESIGN, "validate_registration", None),
        getattr(DESIGN, "_require_production_callpoints", None),
        getattr(CI, "validate_identity", None),
    )
    alias_callpoints = (
        _PRODUCTION_THEOREM_VALIDATE,
        _PRODUCTION_THEOREM_VALIDATE_RESULT,
        _PRODUCTION_ACTION_SCHEMA_VALIDATOR,
        _PRODUCTION_ACTION_GUARD,
        _PRODUCTION_ACTION_DOSSIER_ID,
        _PRODUCTION_ACTION_IMPLEMENTATION,
        _PRODUCTION_ACTION_BASE_PROJECTION,
        _PRODUCTION_BASE_SCHEMA_VALIDATOR,
        _PRODUCTION_HISTORICAL_RECEIPT_VALIDATE,
        _PRODUCTION_DESIGN_LOAD,
        _PRODUCTION_DESIGN_VALIDATE,
        _PRODUCTION_DESIGN_GUARD,
        _PRODUCTION_VALIDATE_IDENTITY,
    )
    execution_type = getattr(
        THEOREM,
        "ExternalA1LevelsTwoThroughFourTheoremMatchExecution", None)
    current_identity = (
        execution_type,
        getattr(execution_type, "result", None),
        getattr(execution_type, "authority", None),
        getattr(execution_type, "match_status", None),
        getattr(execution_type, "matched_levels", None),
        getattr(THEOREM,
                "ExternalA1LevelsTwoThroughFourTheoremMatchUnavailable",
                None),
        getattr(THEOREM,
                "ExternalA1LevelsTwoThroughFourTheoremMatchRejected", None),
        getattr(ACTION, "HistoricalRank3ActionRejected", None),
        getattr(ACTION, "HistoricalRank3ActionUnavailable", None),
        getattr(ACTION, "HistoricalRank3ActionDisagreement", None),
        getattr(ACTION.BASE, "BoundedThreeDatabaseActionRejected", None),
        getattr(ACTION.BASE, "BoundedThreeDatabaseActionUnavailable", None),
        getattr(ACTION.BASE, "BoundedThreeDatabaseActionDisagreement", None),
        getattr(ACTION.HISTORICAL, "HistoricalRank3ReplayRejected", None),
        getattr(ACTION.HISTORICAL, "HistoricalRank3ReplayUnavailable", None),
        getattr(ACTION.HISTORICAL, "HistoricalRank3ReplayDisagreement", None),
        getattr(DESIGN, "Rank3Level2ExactPositiveOverlayRejected", None),
        getattr(DESIGN, "Rank3Level2ExactPositiveOverlayUnavailable", None),
        getattr(DESIGN, "Rank3Level2ExactPositiveOverlayDisagreement", None),
        getattr(DESIGN, "REGISTRATION_PATH", None),
    )
    alias_identity = (
        _PRODUCTION_THEOREM_TYPE,
        _PRODUCTION_THEOREM_RESULT,
        _PRODUCTION_THEOREM_AUTHORITY,
        _PRODUCTION_THEOREM_STATUS,
        _PRODUCTION_THEOREM_LEVELS,
        _PRODUCTION_THEOREM_UNAVAILABLE,
        _PRODUCTION_THEOREM_REJECTED,
        _PRODUCTION_ACTION_REJECTED,
        _PRODUCTION_ACTION_UNAVAILABLE,
        _PRODUCTION_ACTION_DISAGREEMENT,
        _PRODUCTION_BASE_REJECTED,
        _PRODUCTION_BASE_UNAVAILABLE,
        _PRODUCTION_BASE_DISAGREEMENT,
        _PRODUCTION_HISTORICAL_REJECTED,
        _PRODUCTION_HISTORICAL_UNAVAILABLE,
        _PRODUCTION_HISTORICAL_DISAGREEMENT,
        _PRODUCTION_DESIGN_REJECTED,
        _PRODUCTION_DESIGN_UNAVAILABLE,
        _PRODUCTION_DESIGN_DISAGREEMENT,
        _PRODUCTION_DESIGN_REGISTRATION_PATH,
    )
    try:
        current_values = (
            getattr(THEOREM, "AUTHORITY", None),
            getattr(THEOREM, "MATCH_STATUS", None),
            getattr(THEOREM, "SCHEMA", None),
            os.path.realpath(getattr(DESIGN, "REPO", "")),
            os.path.realpath(getattr(ACTION, "REPO", "")),
            os.path.realpath(getattr(THEOREM, "REPO", "")),
            getattr(ACTION.HISTORICAL, "LEGACY_PROFILE", None),
            getattr(DESIGN, "SCHEMA", None),
        )
    except (TypeError, ValueError) as exc:
        raise Rank3Level2HistoricalOverlayRejected(
            "historical overlay external value surface is malformed") from exc
    alias_values = (
        _PRODUCTION_THEOREM_AUTHORITY_VALUE,
        _PRODUCTION_THEOREM_STATUS_VALUE,
        _PRODUCTION_THEOREM_SCHEMA,
        _PRODUCTION_DESIGN_REPO,
        _PRODUCTION_ACTION_REPO,
        _PRODUCTION_THEOREM_REPO,
        _PRODUCTION_ACTION_LEGACY_PROFILE,
        _PRODUCTION_DESIGN_SCHEMA,
    )
    if (
            len(current_callpoints) != len(_expected_callpoints) or
            len(alias_callpoints) != len(_expected_callpoints) or
            len(current_identity) != len(_expected_identity) or
            len(alias_identity) != len(_expected_identity) or
            len(current_values) != len(_expected_values) or
            len(alias_values) != len(_expected_values) or
            any(actual is not expected for actual, expected in zip(
                current_callpoints, _expected_callpoints)) or
            any(alias is not expected for alias, expected in zip(
                alias_callpoints, _expected_callpoints)) or
            any(actual is not expected for actual, expected in zip(
                current_identity, _expected_identity)) or
            any(alias is not expected for alias, expected in zip(
                alias_identity, _expected_identity)) or
            current_values != _expected_values or
            alias_values != _expected_values):
        raise Rank3Level2HistoricalOverlayRejected(
            "historical overlay external dependency surface changed")
    action_guard = _expected_callpoints[3]
    design_guard = _expected_callpoints[11]
    action_unavailable = _expected_identity[8]
    action_disagreement = _expected_identity[9]
    action_rejected = _expected_identity[7]
    design_unavailable = _expected_identity[17]
    design_disagreement = _expected_identity[18]
    design_rejected = _expected_identity[16]
    try:
        action_guard()
        design_guard()
    except (action_unavailable, design_unavailable) as exc:
        raise Rank3Level2HistoricalOverlayUnavailable(
            "historical overlay dependency guard is unavailable") from exc
    except (action_disagreement, design_disagreement) as exc:
        raise Rank3Level2HistoricalOverlayDisagreement(
            "historical overlay dependency guard disagrees") from exc
    except (action_rejected, design_rejected) as exc:
        raise Rank3Level2HistoricalOverlayRejected(
            "historical overlay dependency guard rejected") from exc


def _validate_design_registration() -> dict[str, Any]:
    _PRODUCTION_DESIGN_GUARD()
    try:
        design = _PRODUCTION_DESIGN_LOAD()
        validated = _PRODUCTION_DESIGN_VALIDATE(design)
    except (_PRODUCTION_DESIGN_REJECTED,
            _PRODUCTION_DESIGN_UNAVAILABLE,
            _PRODUCTION_DESIGN_DISAGREEMENT) as exc:
        raise Rank3Level2HistoricalOverlayRejected(
            "frozen level-two overlay design is unavailable") from exc
    try:
        raw = _PRODUCTION_DESIGN_REGISTRATION_PATH.read_bytes()
    except OSError as exc:
        raise Rank3Level2HistoricalOverlayUnavailable(
            "frozen level-two overlay design bytes are unavailable") from exc
    if (
            validated["registration_id"] !=
                _BASE_DESIGN_REGISTRATION["artifact_id"] or
            len(raw) != _BASE_DESIGN_REGISTRATION["byte_count"] or
            _sha256(raw) != _BASE_DESIGN_REGISTRATION["sha256"]):
        raise Rank3Level2HistoricalOverlayRejected(
            "frozen level-two overlay design bytes changed")
    return validated


def _candidate_occurrences(candidate: dict[str, Any]) -> list[dict[str, Any]]:
    try:
        occurrences = candidate["body"]["identity_occurrences"]
    except (KeyError, TypeError) as exc:
        raise Rank3Level2HistoricalOverlayRejected(
            "candidate identity occurrences are absent") from exc
    if len(occurrences) != _CANDIDATE_OCCURRENCE_COUNT:
        raise Rank3Level2HistoricalOverlayRejected(
            "candidate occurrence denominator changed")
    matches = []
    frozen = {row["candidate_occurrence_ordinal"]: row
              for row in _TARGET_CANDIDATES}
    for ordinal, occurrence in enumerate(occurrences, 1):
        try:
            result = occurrence["survivor_identity_result"]
            body = result["body"]
            semantic = body["semantic_subject"]
        except (KeyError, TypeError) as exc:
            raise Rank3Level2HistoricalOverlayRejected(
                "candidate identity occurrence is malformed") from exc
        if semantic.get("id") != _TARGET_SP2_ID:
            continue
        try:
            _PRODUCTION_VALIDATE_IDENTITY(
                semantic,
                expected_domain=(
                    "autotqft.spine.r@equivalence-v1-joint-fr-gauge-2"),
                expected_namespace="SP")
        except (KeyError, TypeError, ValueError) as exc:
            raise Rank3Level2HistoricalOverlayRejected(
                "candidate level-two SP2 identity is invalid") from exc
        target = frozen.get(ordinal)
        if (
                target is None or
                occurrence.get("survivor_locator") !=
                    target["survivor_locator"] or
                result.get("result_id") !=
                    target["survivor_identity_result_id"] or
                body.get("logical_n", {}).get("id") !=
                    target["logical_n_id"] or
                body.get("logical_f", {}).get("id") !=
                    target["logical_f_id"] or
                body.get("logical_r", {}).get("id") !=
                    target["logical_r_id"] or
                body.get("kernel", {}).get("semantic_subject") != semantic or
                body.get("equivalence_ruleset") !=
                    "equivalence@v1-joint-fr-gauge@2" or
                body.get("one_presentation_orbit_identity_established") is
                    not True or
                _sha256(_canonical_bytes(occurrence)) !=
                    _CANDIDATE_OCCURRENCE_HASHES[ordinal]):
            raise Rank3Level2HistoricalOverlayRejected(
                "candidate level-two occurrence lost its exact joins")
        matches.append({
            "candidate_occurrence_ordinal": ordinal,
            "survivor_locator": _copy_exact(occurrence["survivor_locator"]),
            "survivor_identity_result_id": result["result_id"],
            "occurrence_canonical_sha256": _CANDIDATE_OCCURRENCE_HASHES[
                ordinal],
            "semantic_subject": _copy_exact(semantic),
            "semantic_subject_id": semantic["id"],
        })
    if [row["candidate_occurrence_ordinal"] for row in matches] != [3, 8]:
        raise Rank3Level2HistoricalOverlayRejected(
            "candidate level-two occurrence multiplicity changed")
    return matches


def _scope_rows(scope: dict[str, Any]) -> list[dict[str, Any]]:
    try:
        rows = scope["body"]["reference_occurrences"]
    except (KeyError, TypeError) as exc:
        raise Rank3Level2HistoricalOverlayRejected(
            "reference-scope occurrences are absent") from exc
    if (
            len(rows) != _REFERENCE_OCCURRENCE_COUNT or
            any(type(row.get("occurrence_ordinal")) is not int or
                row["occurrence_ordinal"] != ordinal
                for ordinal, row in enumerate(rows))):
        raise Rank3Level2HistoricalOverlayRejected(
            "reference occurrence order changed")
    frozen = {row["scope_occurrence_ordinal"]: row
              for row in _TARGET_REFERENCES}
    for ordinal in _TARGET_REFERENCE_ORDINALS:
        row = rows[ordinal]
        target = frozen[ordinal]
        if (
                row.get("source_id") != target["source_id"] or
                row.get("record_id") != target["record_id"] or
                row.get("source_locator") != target["source_locator"] or
                _sha256(_canonical_bytes(row)) !=
                    _REFERENCE_OCCURRENCE_HASHES[ordinal]):
            raise Rank3Level2HistoricalOverlayRejected(
                "target reference occurrence changed")
    return rows


def _validated_theorem_execution(theorem_execution) -> dict[str, Any]:
    if type(theorem_execution) is not _PRODUCTION_THEOREM_TYPE:
        raise Rank3Level2HistoricalOverlayRejected(
            "overlay requires the exact sealed levels-2--4 theorem execution")
    try:
        validated = _PRODUCTION_THEOREM_VALIDATE(theorem_execution)
    except _PRODUCTION_THEOREM_UNAVAILABLE as exc:
        raise Rank3Level2HistoricalOverlayUnavailable(
            "theorem execution is unavailable") from exc
    except _PRODUCTION_THEOREM_REJECTED as exc:
        raise Rank3Level2HistoricalOverlayRejected(
            "theorem execution is invalid") from exc
    if validated is not theorem_execution:
        raise Rank3Level2HistoricalOverlayRejected(
            "theorem validator replaced its sealed capability")
    theorem_result = _PRODUCTION_THEOREM_RESULT.__get__(
        theorem_execution, _PRODUCTION_THEOREM_TYPE)
    if (
            _PRODUCTION_THEOREM_AUTHORITY.__get__(
                theorem_execution, _PRODUCTION_THEOREM_TYPE) !=
                _PRODUCTION_THEOREM_AUTHORITY_VALUE or
            _PRODUCTION_THEOREM_STATUS.__get__(
                theorem_execution, _PRODUCTION_THEOREM_TYPE) !=
                _PRODUCTION_THEOREM_STATUS_VALUE or
            _PRODUCTION_THEOREM_LEVELS.__get__(
                theorem_execution, _PRODUCTION_THEOREM_TYPE) != (2, 3, 4)):
        raise Rank3Level2HistoricalOverlayRejected(
            "theorem capability lost its exact authority boundary")
    return _copy_exact(theorem_result)


def _theorem_level_two(
        theorem_result: dict[str, Any], scope_rows: list[dict[str, Any]],
        candidates: list[dict[str, Any]]) -> tuple[
            dict[str, Any], list[dict[str, Any]]]:
    body = theorem_result["body"]
    endpoints = body["validated_a1_handoff"]["endpoints"]
    level_two = [row for row in endpoints if row.get("level") == 2]
    if len(level_two) != 1:
        raise Rank3Level2HistoricalOverlayRejected(
            "theorem execution lost its unique level-two endpoint")
    endpoint = level_two[0]
    identity = endpoint["braided_mathematical_category_identity"]
    source_sp2 = endpoint["source_sp2_r_identity"]
    try:
        _PRODUCTION_VALIDATE_IDENTITY(
            source_sp2,
            expected_domain=(
                "autotqft.spine.r@equivalence-v1-joint-fr-gauge-2"),
            expected_namespace="SP")
        _PRODUCTION_VALIDATE_IDENTITY(
            identity,
            expected_domain=(
                "autotqft.category.mathematical-identity.r@candidate-v1"),
            expected_namespace="CRI")
    except (KeyError, TypeError, ValueError) as exc:
        raise Rank3Level2HistoricalOverlayRejected(
            "theorem level-two identity is invalid") from exc
    if (
            source_sp2.get("id") != _TARGET_SP2_ID or
            identity.get("id") != _TARGET_BRAIDED_ID or
            any(row["semantic_subject"] != source_sp2
                for row in candidates)):
        raise Rank3Level2HistoricalOverlayRejected(
            "candidate SP2 and theorem level-two endpoint differ")
    target_receipts = []
    for receipt in body["match_receipts"]:
        source = receipt["source_occurrence"]
        ordinal = source["occurrence_ordinal"]
        if ordinal not in _TARGET_REFERENCE_ORDINALS:
            continue
        if (
                source != scope_rows[ordinal] or
                receipt.get("target_source_sp2_r_identity") != source_sp2 or
                receipt.get("target_braided_mathematical_category_identity") !=
                    identity or
                receipt.get("common_mode_group") != _COMMON_MODE_GROUP or
                receipt.get("independent_scientific_corroboration") is not
                    False):
            raise Rank3Level2HistoricalOverlayRejected(
                "theorem receipt lost its exact level-two source join")
        target_receipts.append(_copy_exact(receipt))
    if (
            len(target_receipts) != 2 or
            [row["source_occurrence"]["occurrence_ordinal"]
             for row in target_receipts] != [2928, 3458]):
        raise Rank3Level2HistoricalOverlayRejected(
            "theorem level-two source multiplicity changed")
    return _copy_exact(identity), target_receipts


def _validate_dossier(dossier: dict[str, Any]) -> dict[str, Any]:
    _PRODUCTION_ACTION_GUARD()
    try:
        _PRODUCTION_ACTION_SCHEMA_VALIDATOR().validate(dossier)
        base = _PRODUCTION_ACTION_BASE_PROJECTION(dossier, repo=REPO)
        _PRODUCTION_BASE_SCHEMA_VALIDATOR().validate(base)
        receipt = _PRODUCTION_HISTORICAL_RECEIPT_VALIDATE(
            dossier["body"]["candidate_historical_replay"])
    except jsonschema.ValidationError as exc:
        raise Rank3Level2HistoricalOverlayRejected(
            "historical action dossier schema rejected") from exc
    except (_PRODUCTION_ACTION_UNAVAILABLE,
            _PRODUCTION_HISTORICAL_UNAVAILABLE,
            _PRODUCTION_BASE_UNAVAILABLE) as exc:
        raise Rank3Level2HistoricalOverlayUnavailable(
            "historical action dossier validator is unavailable") from exc
    except (_PRODUCTION_ACTION_DISAGREEMENT,
            _PRODUCTION_HISTORICAL_DISAGREEMENT,
            _PRODUCTION_BASE_DISAGREEMENT) as exc:
        raise Rank3Level2HistoricalOverlayDisagreement(
            "historical action dossier causal envelope disagrees") from exc
    except (_PRODUCTION_ACTION_REJECTED,
            _PRODUCTION_HISTORICAL_REJECTED,
            _PRODUCTION_BASE_REJECTED,
            KeyError, TypeError, ValueError) as exc:
        raise Rank3Level2HistoricalOverlayRejected(
            "historical action dossier causal envelope rejected") from exc
    body = dossier["body"]
    if (
            dossier["dossier_id"] != _PRODUCTION_ACTION_DOSSIER_ID(body) or
            body["implementation"] !=
                _PRODUCTION_ACTION_IMPLEMENTATION(REPO) or
            receipt != body["candidate_historical_replay"] or
            receipt["body"]["result"] != body["candidate_result"] or
            body["candidate_validation_profile"] !=
                _PRODUCTION_ACTION_LEGACY_PROFILE):
        raise Rank3Level2HistoricalOverlayRejected(
            "historical action dossier lost its durable exact joins")
    return dossier


def _prior_group(
        dossier: dict[str, Any], candidate_ordinal: int,
        reference_ordinal: int, source_id: str) -> dict[str, Any]:
    matches = []
    for collection in (
            "rank_mismatch_receipts", "complete_n_fibre_receipts",
            "typed_unresolved_action_groups"):
        for envelope in dossier["body"][collection]:
            group = envelope.get("body", envelope)
            if (
                    candidate_ordinal in
                        group.get("candidate_occurrence_ordinals", []) and
                    reference_ordinal in
                        group.get("reference_occurrence_ordinals", [])):
                matches.append((collection, envelope, group))
    expected = _PRIOR_GROUPS[source_id]
    if len(matches) != 1:
        raise Rank3Level2HistoricalOverlayRejected(
            "base dossier does not cover target pair exactly once")
    collection, envelope, group = matches[0]
    if (
            collection != "typed_unresolved_action_groups" or
            group.get("group_id") != expected["group_id"] or
            group.get("disposition") != expected["disposition"] or
            group.get("exact_positive_allowed") is not False or
            group.get("necessary_exclusion_established") is not False or
            group.get("occurrence_pair_count") !=
                expected["occurrence_pair_count"] or
            len(group.get("candidate_occurrence_ordinals", [])) !=
                expected["candidate_occurrence_count"] or
            len(group.get("reference_occurrence_ordinals", [])) !=
                expected["reference_occurrence_count"] or
            _sha256(_canonical_bytes(envelope)) !=
                expected["canonical_sha256"]):
        raise Rank3Level2HistoricalOverlayRejected(
            "target pair prior disposition changed")
    return {
        "collection": collection,
        **_copy_exact(expected),
    }


def _coverage(dossier: dict[str, Any]) -> None:
    coverage = dossier["body"]["coverage"]
    base = coverage["disposition_occurrence_pair_counts"]
    if (
            base != _BASE_COUNTS or
            coverage.get("candidate_occurrence_count") != 31 or
            coverage.get("reference_occurrence_count") != 3848 or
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
        raise Rank3Level2HistoricalOverlayRejected(
            "historical action coverage changed")


def _build_body(
        dossier: dict[str, Any], dossier_raw: bytes,
        candidate: dict[str, Any], candidate_raw: bytes,
        scope: dict[str, Any], scope_raw: bytes,
        theorem_result: dict[str, Any], candidates: list[dict[str, Any]],
        scope_rows: list[dict[str, Any]], identity: dict[str, Any],
        receipts: list[dict[str, Any]]) -> dict[str, Any]:
    _PRODUCTION_VALIDATE_DESIGN()
    _PRODUCTION_VALIDATE_DOSSIER(dossier)
    _PRODUCTION_COVERAGE(dossier)
    candidate_ref = _PRODUCTION_ARTIFACT_REFERENCE(
        candidate, candidate_raw, "result_id")
    scope_ref = _PRODUCTION_ARTIFACT_REFERENCE(scope, scope_raw, "scope_id")
    if (
            dossier["body"]["candidate_result"] != candidate_ref or
            dossier["body"]["reference_scope"] != scope_ref):
        raise Rank3Level2HistoricalOverlayRejected(
            "historical dossier differs from candidate or scope bytes")
    receipt_by_ordinal = {
        row["source_occurrence"]["occurrence_ordinal"]: row
        for row in receipts}
    overrides = []
    for candidate_row in candidates:
        for reference_ordinal in _TARGET_REFERENCE_ORDINALS:
            source = scope_rows[reference_ordinal]
            theorem_receipt = receipt_by_ordinal[reference_ordinal]
            prior = _PRODUCTION_PRIOR_GROUP(
                dossier, candidate_row["candidate_occurrence_ordinal"],
                reference_ordinal, source["source_id"])
            pair_core = {
                "candidate_occurrence_ordinal": candidate_row[
                    "candidate_occurrence_ordinal"],
                "candidate_survivor_identity_result_id": candidate_row[
                    "survivor_identity_result_id"],
                "candidate_sp2_r_identity": candidate_row[
                    "semantic_subject_id"],
                "reference_occurrence_ordinal": reference_ordinal,
                "source_id": source["source_id"],
                "record_id": source["record_id"],
                "source_locator": source["source_locator"],
                "prior_disposition": prior["disposition"],
                "overlay_disposition": (
                    "EXACT_KNOWN_MATCH_BRAIDED_PRESENTATION_THEOREM"),
                "common_mode_group": _COMMON_MODE_GROUP,
            }
            overrides.append({
                "pair_id": _pair_id(pair_core),
                **pair_core,
                "candidate_occurrence_canonical_sha256": candidate_row[
                    "occurrence_canonical_sha256"],
                "reference_occurrence_canonical_sha256":
                    _REFERENCE_OCCURRENCE_HASHES[reference_ordinal],
                "prior_disposition_group": prior,
                "theorem_receipt": {
                    "receipt_ordinal": theorem_receipt["receipt_ordinal"],
                    "canonical_sha256": _sha256(
                        _canonical_bytes(theorem_receipt)),
                    "approved_decision_id": theorem_receipt[
                        "approved_decision_id"],
                    "approved_theorem_binding_sha256": theorem_receipt[
                        "approved_theorem_binding_sha256"],
                },
            })
    return {
        "activation": "nonproduction-historical-overlay-control",
        "authority": SERIALIZED_AUTHORITY,
        "status": SERIALIZED_STATUS,
        "implementation": _PRODUCTION_IMPLEMENTATION_BINDING(REPO),
        "registration": {
            "schema": REGISTRATION_SCHEMA,
            "registration_id": _PRODUCTION_BUILD_REGISTRATION()[
                "registration_id"],
            "canonical_sha256": _sha256(
                _canonical_bytes(_PRODUCTION_BUILD_REGISTRATION())),
        },
        "base_action_dossier": _PRODUCTION_ARTIFACT_REFERENCE(
            dossier, dossier_raw, "dossier_id"),
        "candidate_result": candidate_ref,
        "reference_scope": scope_ref,
        "theorem_application_control": {
            "schema": theorem_result["schema"],
            "result_id": theorem_result["result_id"],
            "canonical_sha256": _sha256(_canonical_bytes(theorem_result)),
            "sealed_execution_required_for_match_authority": True,
            "matched_level": 2,
            "source_receipt_count": 2,
        },
        "candidate_occurrences": [{
            key: value for key, value in row.items()
            if key != "semantic_subject"
        } for row in candidates],
        "target_braided_mathematical_category_identity": {
            "id": identity["id"],
            "canonical_sha256": _sha256(_canonical_bytes(identity)),
        },
        "sparse_pair_overrides": overrides,
        "sparse_pair_override_count": 4,
        "common_mode_group": _COMMON_MODE_GROUP,
        "independent_scientific_corroboration_count": 0,
        "base_disposition_occurrence_pair_counts": _copy_exact(_BASE_COUNTS),
        "overlay_disposition_occurrence_pair_counts": _copy_exact(
            _OVERLAY_COUNTS),
        "cartesian_occurrence_pair_count": _TOTAL_PAIR_COUNT,
        "unmodified_occurrence_pair_count": _TOTAL_PAIR_COUNT - 4,
        "candidate_occurrence_three_database_folds": [{
            "candidate_occurrence_ordinal": ordinal,
            "anyonwiki": (
                "UNRESOLVED_NO_EXACT_PRESENTATION_MATCH_IN_THIS_OVERLAY"),
            "gannon_hoehn": (
                "EXACT_KNOWN_MATCH_BRAIDED_PRESENTATION_THEOREM"),
            "kac": "EXACT_KNOWN_MATCH_BRAIDED_PRESENTATION_THEOREM",
            "three_database_unmatched": False,
        } for ordinal in _TARGET_CANDIDATE_ORDINALS],
        "execution_topology": {
            "base_action_dossier_exact_read_count": 1,
            "candidate_result_exact_read_count": 1,
            "reference_scope_overlay_exact_read_count": 1,
            "sealed_theorem_execution_validation_count": 1,
            "sealed_theorem_causal_parent_replay_count": 1,
            "historical_action_dossier_structural_validation_count": 1,
            "historical_action_executor_execution_count": 0,
            "historical_action_full_durable_replay_count": 0,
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
            "three_database_unmatched_for_target_occurrences": False,
            "other_candidate_occurrences_disposed": False,
            "novelty_or_admission_side_effect": False,
            "theorem_validation_replays_its_scope_and_a1_parents": True,
        },
        **{field: False for field in _FALSE_AUTHORITIES},
    }


def _document(body: dict[str, Any]) -> dict[str, Any]:
    return _PRODUCTION_VALIDATE_RESULT_CORE({
        "schema": SCHEMA,
        "canonicalizer": "autotqft-exact-json@v1",
        "digest_algorithm": "sha256",
        "overlay_id": _result_id(body),
        "body": body,
    })


def _validate_result_core(document: Any) -> dict[str, Any]:
    exact = _copy_exact(document)
    try:
        _PRODUCTION_SCHEMA_VALIDATOR().validate(exact)
    except jsonschema.ValidationError as exc:
        raise Rank3Level2HistoricalOverlayRejected(
            "historical overlay schema rejected serialized control") from exc
    body = exact["body"]
    registration = _PRODUCTION_BUILD_REGISTRATION()
    expected_artifacts = []
    for pin in (_EXPECTED_DOSSIER, _EXPECTED_CANDIDATE, _EXPECTED_SCOPE):
        expected_artifacts.append({
            "schema": "scientific-artifact-reference@v1",
            "artifact_id": pin["artifact_id"],
            "artifact_schema": pin["schema"],
            "media_type": "application/json",
            "byte_count": pin["byte_count"],
            "sha256": pin["sha256"],
        })
    topology_expected = {
        "base_action_dossier_exact_read_count": 1,
        "candidate_result_exact_read_count": 1,
        "reference_scope_overlay_exact_read_count": 1,
        "sealed_theorem_execution_validation_count": 1,
        "sealed_theorem_causal_parent_replay_count": 1,
        "historical_action_dossier_structural_validation_count": 1,
        "historical_action_executor_execution_count": 0,
        "historical_action_full_durable_replay_count": 0,
        "complete_n_fibre_replay_count": 0,
        "candidate_c4_execution_count": 0,
        "candidate_c5_execution_count": 0,
        "candidate_julia_sp2_execution_count": 0,
        "candidate_sp2_algebra_execution_count": 0,
        "expanded_cartesian_pairs_materialized": False,
        "telemetry_verdict_authority": False,
    }
    if (
            exact["overlay_id"] != _result_id(body) or
            body["activation"] !=
                "nonproduction-historical-overlay-control" or
            body["authority"] != SERIALIZED_AUTHORITY or
            body["status"] != SERIALIZED_STATUS or
            body["implementation"] !=
                _PRODUCTION_IMPLEMENTATION_BINDING(REPO) or
            body["registration"] != {
                "schema": REGISTRATION_SCHEMA,
                "registration_id": registration["registration_id"],
                "canonical_sha256": _sha256(
                    _canonical_bytes(registration)),
            } or
            [body["base_action_dossier"], body["candidate_result"],
             body["reference_scope"]] != expected_artifacts or
            body["sparse_pair_override_count"] != 4 or
            len(body["sparse_pair_overrides"]) != 4 or
            body["base_disposition_occurrence_pair_counts"] != _BASE_COUNTS or
            body["overlay_disposition_occurrence_pair_counts"] !=
                _OVERLAY_COUNTS or
            body["cartesian_occurrence_pair_count"] != _TOTAL_PAIR_COUNT or
            body["unmodified_occurrence_pair_count"] !=
                _TOTAL_PAIR_COUNT - 4 or
            any(type(value) is not int or value < 0
                for counts in (
                    body["base_disposition_occurrence_pair_counts"],
                    body["overlay_disposition_occurrence_pair_counts"])
                for value in counts.values()) or
            sum(body["overlay_disposition_occurrence_pair_counts"].values()) !=
                _TOTAL_PAIR_COUNT or
            any(body[field] is not False for field in _FALSE_AUTHORITIES)):
        raise Rank3Level2HistoricalOverlayRejected(
            "serialized overlay crossed its authority or count boundary")
    expected_pairs = [
        (candidate, reference)
        for candidate in _TARGET_CANDIDATE_ORDINALS
        for reference in _TARGET_REFERENCE_ORDINALS]
    actual_pairs = [
        (row["candidate_occurrence_ordinal"],
         row["reference_occurrence_ordinal"])
        for row in body["sparse_pair_overrides"]]
    if (
            actual_pairs != expected_pairs or
            [row["candidate_occurrence_ordinal"]
             for row in body["candidate_occurrences"]] != [3, 8] or
            [row["candidate_occurrence_ordinal"]
             for row in body["candidate_occurrence_three_database_folds"]] !=
                [3, 8] or
            any(row["three_database_unmatched"] is not False
                for row in body[
                    "candidate_occurrence_three_database_folds"]) or
            body["common_mode_group"] != _COMMON_MODE_GROUP or
            body["independent_scientific_corroboration_count"] != 0 or
            body["target_braided_mathematical_category_identity"]["id"] !=
                _TARGET_BRAIDED_ID or
            body["execution_topology"] != topology_expected or
            any(type(body["execution_topology"][field]) is not int or
                body["execution_topology"][field] < 0
                for field in topology_expected
                if field not in (
                    "expanded_cartesian_pairs_materialized",
                    "telemetry_verdict_authority")) or
            any(body["execution_topology"][field] is not False
                for field in (
                    "expanded_cartesian_pairs_materialized",
                    "telemetry_verdict_authority"))):
        raise Rank3Level2HistoricalOverlayRejected(
            "serialized overlay changed its exact sparse projection")
    expected_candidate_rows = []
    for target in _TARGET_CANDIDATES:
        ordinal = target["candidate_occurrence_ordinal"]
        expected_candidate_rows.append({
            "candidate_occurrence_ordinal": ordinal,
            "survivor_locator": target["survivor_locator"],
            "survivor_identity_result_id": target[
                "survivor_identity_result_id"],
            "occurrence_canonical_sha256":
                _CANDIDATE_OCCURRENCE_HASHES[ordinal],
            "semantic_subject_id": _TARGET_SP2_ID,
        })
    if body["candidate_occurrences"] != expected_candidate_rows:
        raise Rank3Level2HistoricalOverlayRejected(
            "serialized candidate occurrence joins changed")
    expected_folds = [{
        "candidate_occurrence_ordinal": ordinal,
        "anyonwiki": (
            "UNRESOLVED_NO_EXACT_PRESENTATION_MATCH_IN_THIS_OVERLAY"),
        "gannon_hoehn": (
            "EXACT_KNOWN_MATCH_BRAIDED_PRESENTATION_THEOREM"),
        "kac": "EXACT_KNOWN_MATCH_BRAIDED_PRESENTATION_THEOREM",
        "three_database_unmatched": False,
    } for ordinal in _TARGET_CANDIDATE_ORDINALS]
    if body["candidate_occurrence_three_database_folds"] != expected_folds:
        raise Rank3Level2HistoricalOverlayRejected(
            "serialized three-database folds changed")
    theorem_control = body["theorem_application_control"]
    target_identity = body["target_braided_mathematical_category_identity"]
    claim_boundaries = {
        "match_equivalence_notion": (
            "braided fusion category equivalence under "
            "equivalence@v1-joint-fr-gauge@2"),
        "candidate_selected_by_rank_or_n": False,
        "reference_selected_by_handwritten_ordinal": False,
        "two_source_occurrences_are_common_mode": True,
        "ribbon_or_umtc_match_claimed": False,
        "three_database_unmatched_for_target_occurrences": False,
        "other_candidate_occurrences_disposed": False,
        "novelty_or_admission_side_effect": False,
        "theorem_validation_replays_its_scope_and_a1_parents": True,
    }
    if (
            set(theorem_control) != {
                "schema", "result_id", "canonical_sha256",
                "sealed_execution_required_for_match_authority",
                "matched_level", "source_receipt_count"} or
            theorem_control.get("schema") != _PRODUCTION_THEOREM_SCHEMA or
            type(theorem_control.get("result_id")) is not str or
            not theorem_control["result_id"].startswith(
                "external-a1-levels-2-4-theorem-match-sha256:") or
            type(theorem_control.get("canonical_sha256")) is not str or
            len(theorem_control["canonical_sha256"]) != 64 or
            any(character not in "0123456789abcdef"
                for character in theorem_control["canonical_sha256"]) or
            theorem_control.get(
                "sealed_execution_required_for_match_authority") is not True or
            type(theorem_control.get("matched_level")) is not int or
            theorem_control["matched_level"] != 2 or
            type(theorem_control.get("source_receipt_count")) is not int or
            theorem_control["source_receipt_count"] != 2 or
            set(target_identity) != {"id", "canonical_sha256"} or
            target_identity.get("id") != _TARGET_BRAIDED_ID or
            type(target_identity.get("canonical_sha256")) is not str or
            len(target_identity["canonical_sha256"]) != 64 or
            any(character not in "0123456789abcdef"
                for character in target_identity["canonical_sha256"]) or
            body["claim_boundaries"] != claim_boundaries):
        raise Rank3Level2HistoricalOverlayRejected(
            "serialized theorem control or claim boundary changed")
    reference_by_ordinal = {
        row["scope_occurrence_ordinal"]: row for row in _TARGET_REFERENCES}
    candidate_by_ordinal = {
        row["candidate_occurrence_ordinal"]: row
        for row in _TARGET_CANDIDATES}
    for row in body["sparse_pair_overrides"]:
        candidate = candidate_by_ordinal[
            row["candidate_occurrence_ordinal"]]
        reference = reference_by_ordinal[
            row["reference_occurrence_ordinal"]]
        theorem_receipt = row["theorem_receipt"]
        pair_core = {key: row[key] for key in (
            "candidate_occurrence_ordinal",
            "candidate_survivor_identity_result_id",
            "candidate_sp2_r_identity", "reference_occurrence_ordinal",
            "source_id", "record_id", "source_locator",
            "prior_disposition", "overlay_disposition",
            "common_mode_group")}
        if (
                row["pair_id"] != _pair_id(pair_core) or
                row["candidate_sp2_r_identity"] != _TARGET_SP2_ID or
                row["candidate_survivor_identity_result_id"] !=
                    candidate["survivor_identity_result_id"] or
                row["candidate_occurrence_canonical_sha256"] !=
                    _CANDIDATE_OCCURRENCE_HASHES[
                        row["candidate_occurrence_ordinal"]] or
                row["source_id"] != reference["source_id"] or
                row["record_id"] != reference["record_id"] or
                row["source_locator"] != reference["source_locator"] or
                row["reference_occurrence_canonical_sha256"] !=
                    _REFERENCE_OCCURRENCE_HASHES[
                        row["reference_occurrence_ordinal"]] or
                row["prior_disposition"] !=
                    reference["expected_prior_disposition"] or
                row["overlay_disposition"] !=
                    "EXACT_KNOWN_MATCH_BRAIDED_PRESENTATION_THEOREM" or
                row["common_mode_group"] != _COMMON_MODE_GROUP or
                row["prior_disposition_group"] !=
                    {"collection": "typed_unresolved_action_groups",
                     **_PRIOR_GROUPS[row["source_id"]]} or
                theorem_receipt.get("receipt_ordinal") !=
                    (0 if row["reference_occurrence_ordinal"] == 2928 else 1) or
                theorem_receipt.get("approved_decision_id") !=
                    _APPROVED_DECISION_ID or
                theorem_receipt.get("approved_theorem_binding_sha256") !=
                    _APPROVED_THEOREM_BINDING_SHA256 or
                set(theorem_receipt) != {
                    "receipt_ordinal", "canonical_sha256",
                    "approved_decision_id",
                    "approved_theorem_binding_sha256"} or
                type(theorem_receipt.get("canonical_sha256")) is not str or
                len(theorem_receipt["canonical_sha256"]) != 64 or
                any(character not in "0123456789abcdef"
                    for character in theorem_receipt["canonical_sha256"])):
            raise Rank3Level2HistoricalOverlayRejected(
                "serialized sparse pair changed its exact join")
    return exact


_PRODUCTION_REQUIRE_REPOSITORY = _require_repository
_PRODUCTION_LOAD_EXACT = _load_exact
_PRODUCTION_REQUIRE_PIN = _require_pin
_PRODUCTION_ARTIFACT_REFERENCE = _artifact_reference
_PRODUCTION_IMPLEMENTATION_BINDING = _implementation_binding
_PRODUCTION_BUILD_REGISTRATION = build_registration
_PRODUCTION_VALIDATE_REGISTRATION = validate_registration
_PRODUCTION_LOAD_REGISTRATION = load_registration
_PRODUCTION_SCHEMA_VALIDATOR = _schema_validator
_PRODUCTION_VALIDATE_DESIGN = _validate_design_registration
_PRODUCTION_CANDIDATE_OCCURRENCES = _candidate_occurrences
_PRODUCTION_SCOPE_ROWS = _scope_rows
_PRODUCTION_VALIDATE_THEOREM_EXECUTION = _validated_theorem_execution
_PRODUCTION_THEOREM_LEVEL_TWO = _theorem_level_two
_PRODUCTION_VALIDATE_DOSSIER = _validate_dossier
_PRODUCTION_PRIOR_GROUP = _prior_group
_PRODUCTION_COVERAGE = _coverage
_PRODUCTION_BUILD_BODY = _build_body
_PRODUCTION_DOCUMENT = _document
_PRODUCTION_VALIDATE_RESULT_CORE = _validate_result_core


def _production_projection_core(
        dossier_path, candidate_path, scope_path, theorem_execution,
        repo: str):
    if type(theorem_execution) is not _PRODUCTION_THEOREM_TYPE:
        raise Rank3Level2HistoricalOverlayRejected(
            "historical overlay requires sealed theorem execution")
    theorem_result = _PRODUCTION_VALIDATE_THEOREM_EXECUTION(
        theorem_execution)
    _PRODUCTION_LOAD_REGISTRATION()
    dossier, dossier_raw = _PRODUCTION_LOAD_EXACT(
        dossier_path, "historical rank-three action dossier")
    candidate, candidate_raw = _PRODUCTION_LOAD_EXACT(
        candidate_path, "historical rank-three candidate")
    scope, scope_raw = _PRODUCTION_LOAD_EXACT(
        scope_path, "three-database scope")
    _PRODUCTION_REQUIRE_PIN(
        dossier, dossier_raw, _EXPECTED_DOSSIER, "action dossier")
    _PRODUCTION_REQUIRE_PIN(
        candidate, candidate_raw, _EXPECTED_CANDIDATE, "candidate")
    _PRODUCTION_REQUIRE_PIN(
        scope, scope_raw, _EXPECTED_SCOPE, "reference scope")
    candidates = _PRODUCTION_CANDIDATE_OCCURRENCES(candidate)
    scope_rows = _PRODUCTION_SCOPE_ROWS(scope)
    identity, receipts = _PRODUCTION_THEOREM_LEVEL_TWO(
        theorem_result, scope_rows, candidates)
    result = _PRODUCTION_DOCUMENT(_PRODUCTION_BUILD_BODY(
        dossier, dossier_raw, candidate, candidate_raw, scope, scope_raw,
        theorem_result, candidates, scope_rows, identity, receipts))
    return result, (dossier_raw, candidate_raw, scope_raw)


def _make_execution_authority(project, validate_control):
    construction_token = object()
    execution_seal = object()

    class Rank3Level2HistoricalOverlayExecution:
        __slots__ = (
            "_dossier_path", "_candidate_path", "_scope_path",
            "_theorem_execution", "_input_raws", "_result_raw",
            "_repo", "_seal")

        def __init__(
                self, dossier_path, candidate_path, scope_path,
                theorem_execution, input_raws, result, repo, *, _token=None):
            if _token is not construction_token:
                raise Rank3Level2HistoricalOverlayRejected(
                    "historical overlay execution cannot be minted directly")
            object.__setattr__(
                self, "_dossier_path", os.path.realpath(dossier_path))
            object.__setattr__(
                self, "_candidate_path", os.path.realpath(candidate_path))
            object.__setattr__(
                self, "_scope_path", os.path.realpath(scope_path))
            object.__setattr__(self, "_theorem_execution", theorem_execution)
            object.__setattr__(
                self, "_input_raws", tuple(bytes(raw) for raw in input_raws))
            object.__setattr__(
                self, "_result_raw", _canonical_bytes(result))
            object.__setattr__(self, "_repo", repo)
            object.__setattr__(self, "_seal", execution_seal)

        def __setattr__(self, _name, _value):
            raise AttributeError("historical overlay executions are immutable")

        def __delattr__(self, _name):
            raise AttributeError("historical overlay executions are immutable")

        def __reduce__(self):
            raise TypeError("historical overlay executions are process-local")

        def __reduce_ex__(self, _protocol):
            raise TypeError("historical overlay executions are process-local")

        @property
        def result(self):
            return validate_control(CI.loads_exact_json(
                self._result_raw.decode("utf-8")))

        @property
        def authority(self):
            return CAPABILITY_AUTHORITY

        @property
        def exact_positive_match_count(self):
            return 4

        @property
        def three_database_unmatched(self):
            return False

    def apply_core(
            dossier_path, candidate_path, scope_path, theorem_execution, repo):
        result, input_raws = project(
            dossier_path, candidate_path, scope_path, theorem_execution, repo)
        return Rank3Level2HistoricalOverlayExecution(
            dossier_path, candidate_path, scope_path, theorem_execution,
            input_raws, result, repo, _token=construction_token)

    def require_core(execution, *, replay):
        if (
                type(execution) is not
                    Rank3Level2HistoricalOverlayExecution or
                execution._seal is not execution_seal):
            raise Rank3Level2HistoricalOverlayRejected(
                "historical overlay execution capability is absent")
        if replay:
            expected, input_raws = project(
                execution._dossier_path, execution._candidate_path,
                execution._scope_path, execution._theorem_execution,
                execution._repo)
            if (
                    input_raws != execution._input_raws or
                    _canonical_bytes(expected) != execution._result_raw):
                raise Rank3Level2HistoricalOverlayDisagreement(
                    "historical overlay execution parents changed")
        return execution

    return Rank3Level2HistoricalOverlayExecution, apply_core, require_core


def _nonproduction_control_from_body(body, *, _test_token=None):
    if _test_token is not _NONPRODUCTION_INJECTED_TEST_SEAM:
        raise Rank3Level2HistoricalOverlayRejected(
            "synthetic overlay control lacks its private test seam")
    return _PRODUCTION_DOCUMENT(_copy_exact(body))


_PRODUCTION_EXTERNAL_GUARD_CORE = _require_external_callpoints_core
_PRODUCTION_RESULT_ID = _result_id
_PRODUCTION_REGISTRATION_ID = _registration_id
_PRODUCTION_PAIR_ID = _pair_id
_PRODUCTION_COPY_EXACT = _copy_exact
_PRODUCTION_CANONICAL_BYTES = _canonical_bytes
_PRODUCTION_REGISTRATION_BODY = _registration_body
_PRODUCTION_FILE_BINDING = _file_binding
_PRODUCTION_PROJECTION_CORE = _production_projection_core
_PRODUCTION_INTERNAL_CALLPOINTS = (
    _PRODUCTION_COPY_EXACT,
    _PRODUCTION_CANONICAL_BYTES,
    _PRODUCTION_RESULT_ID,
    _PRODUCTION_REGISTRATION_ID,
    _PRODUCTION_PAIR_ID,
    _PRODUCTION_REQUIRE_REPOSITORY,
    _PRODUCTION_LOAD_EXACT,
    _PRODUCTION_REQUIRE_PIN,
    _PRODUCTION_ARTIFACT_REFERENCE,
    _PRODUCTION_FILE_BINDING,
    _PRODUCTION_IMPLEMENTATION_BINDING,
    _PRODUCTION_REGISTRATION_BODY,
    _PRODUCTION_BUILD_REGISTRATION,
    _PRODUCTION_VALIDATE_REGISTRATION,
    _PRODUCTION_LOAD_REGISTRATION,
    _PRODUCTION_SCHEMA_VALIDATOR,
    _PRODUCTION_VALIDATE_DESIGN,
    _PRODUCTION_CANDIDATE_OCCURRENCES,
    _PRODUCTION_SCOPE_ROWS,
    _PRODUCTION_VALIDATE_THEOREM_EXECUTION,
    _PRODUCTION_THEOREM_LEVEL_TWO,
    _PRODUCTION_VALIDATE_DOSSIER,
    _PRODUCTION_PRIOR_GROUP,
    _PRODUCTION_COVERAGE,
    _PRODUCTION_BUILD_BODY,
    _PRODUCTION_DOCUMENT,
    _PRODUCTION_VALIDATE_RESULT_CORE,
    _PRODUCTION_PROJECTION_CORE,
)


def _require_callpoints_core(
        _expected=_PRODUCTION_INTERNAL_CALLPOINTS,
        _external_guard=_PRODUCTION_EXTERNAL_GUARD_CORE) -> None:
    current = (
        _copy_exact, _canonical_bytes, _result_id, _registration_id,
        _pair_id, _require_repository, _load_exact, _require_pin,
        _artifact_reference, _file_binding, _implementation_binding,
        _registration_body, build_registration, validate_registration,
        load_registration, _schema_validator, _validate_design_registration,
        _candidate_occurrences, _scope_rows, _validated_theorem_execution,
        _theorem_level_two,
        _validate_dossier, _prior_group, _coverage, _build_body, _document,
        _validate_result_core, _production_projection_core,
    )
    aliases = (
        _PRODUCTION_COPY_EXACT, _PRODUCTION_CANONICAL_BYTES,
        _PRODUCTION_RESULT_ID, _PRODUCTION_REGISTRATION_ID,
        _PRODUCTION_PAIR_ID, _PRODUCTION_REQUIRE_REPOSITORY,
        _PRODUCTION_LOAD_EXACT, _PRODUCTION_REQUIRE_PIN,
        _PRODUCTION_ARTIFACT_REFERENCE, _PRODUCTION_FILE_BINDING,
        _PRODUCTION_IMPLEMENTATION_BINDING, _PRODUCTION_REGISTRATION_BODY,
        _PRODUCTION_BUILD_REGISTRATION, _PRODUCTION_VALIDATE_REGISTRATION,
        _PRODUCTION_LOAD_REGISTRATION, _PRODUCTION_SCHEMA_VALIDATOR,
        _PRODUCTION_VALIDATE_DESIGN, _PRODUCTION_CANDIDATE_OCCURRENCES,
        _PRODUCTION_SCOPE_ROWS, _PRODUCTION_VALIDATE_THEOREM_EXECUTION,
        _PRODUCTION_THEOREM_LEVEL_TWO,
        _PRODUCTION_VALIDATE_DOSSIER, _PRODUCTION_PRIOR_GROUP,
        _PRODUCTION_COVERAGE, _PRODUCTION_BUILD_BODY, _PRODUCTION_DOCUMENT,
        _PRODUCTION_VALIDATE_RESULT_CORE, _PRODUCTION_PROJECTION_CORE,
    )
    if (
            _require_external_callpoints_core is not _external_guard or
            len(current) != len(_expected) or
            len(aliases) != len(_expected) or
            any(actual is not expected for actual, expected in zip(
                current, _expected)) or
            any(alias is not expected for alias, expected in zip(
                aliases, _expected))):
        raise Rank3Level2HistoricalOverlayRejected(
            "historical overlay internal callpoint binding changed")
    _external_guard()


def _seal_guard(core):
    def guard():
        if (
                _require_production_callpoints is not guard or
                _PRODUCTION_GUARD is not guard or
                _require_callpoints_core is not core):
            raise Rank3Level2HistoricalOverlayRejected(
                "historical overlay production guard binding changed")
        core()
    return guard


_require_production_callpoints = _seal_guard(_require_callpoints_core)
_PRODUCTION_GUARD = _require_production_callpoints


def _bind_projection(core, guard):
    def project(
            dossier_path, candidate_path, scope_path, theorem_execution,
            repo):
        if (
                _production_projection is not project or
                _PRODUCTION_PROJECTION is not project or
                _production_projection_core is not core or
                _PRODUCTION_PROJECTION_CORE is not core or
                _require_production_callpoints is not guard or
                _PRODUCTION_GUARD is not guard):
            raise Rank3Level2HistoricalOverlayRejected(
                "historical overlay projection binding changed")
        guard()
        return core(
            dossier_path, candidate_path, scope_path, theorem_execution,
            repo)
    return project


_production_projection = _bind_projection(
    _PRODUCTION_PROJECTION_CORE, _PRODUCTION_GUARD)
_PRODUCTION_PROJECTION = _production_projection

(Rank3Level2HistoricalOverlayExecution, _apply_core,
 _require_execution_core) = _make_execution_authority(
     _PRODUCTION_PROJECTION, _PRODUCTION_VALIDATE_RESULT_CORE)
_PRODUCTION_EXECUTION_TYPE = Rank3Level2HistoricalOverlayExecution
_PRODUCTION_APPLY_CORE = _apply_core
_PRODUCTION_REQUIRE_EXECUTION_CORE = _require_execution_core


def _make_public_surfaces(
        apply_core, require_core, require_repo, validate_core, guard,
        execution_type):
    def require_public_bindings():
        if (
                Rank3Level2HistoricalOverlayExecution is not execution_type or
                _PRODUCTION_EXECUTION_TYPE is not execution_type or
                _apply_core is not apply_core or
                _PRODUCTION_APPLY_CORE is not apply_core or
                _require_execution_core is not require_core or
                _PRODUCTION_REQUIRE_EXECUTION_CORE is not require_core or
                _require_repository is not require_repo or
                _PRODUCTION_REQUIRE_REPOSITORY is not require_repo or
                _validate_result_core is not validate_core or
                _PRODUCTION_VALIDATE_RESULT_CORE is not validate_core or
                _require_production_callpoints is not guard or
                _PRODUCTION_GUARD is not guard):
            raise Rank3Level2HistoricalOverlayRejected(
                "historical overlay public binding changed")
        guard()

    def apply_public(
            *, base_action_dossier_path: str, candidate_result_path: str,
            reference_scope_path: str, theorem_execution, repo: str = REPO):
        """Return a process-local four-pair braided match capability."""
        if (
                apply_sparse_exact_positive_overlay is not apply_public or
                _PRODUCTION_PUBLIC_APPLY is not apply_public):
            raise Rank3Level2HistoricalOverlayRejected(
                "historical overlay apply surface changed")
        require_public_bindings()
        root = require_repo(repo)
        return apply_core(
            base_action_dossier_path, candidate_result_path,
            reference_scope_path, theorem_execution, root)

    def validate_execution_public(execution):
        """Reopen exact parents without action, fibre, C4, C5, or SP2."""
        if (
                validate_execution is not validate_execution_public or
                _PRODUCTION_PUBLIC_VALIDATE_EXECUTION is not
                    validate_execution_public):
            raise Rank3Level2HistoricalOverlayRejected(
                "historical overlay execution validator surface changed")
        require_public_bindings()
        return require_core(execution, replay=True)

    def execution_document_public(execution) -> dict[str, Any]:
        """Return a detached zero-authority serialized control."""
        if (
                execution_document is not execution_document_public or
                _PRODUCTION_PUBLIC_EXECUTION_DOCUMENT is not
                    execution_document_public):
            raise Rank3Level2HistoricalOverlayRejected(
                "historical overlay execution accessor surface changed")
        require_public_bindings()
        return require_core(execution, replay=False).result

    def validate_result_public(document: Any) -> dict[str, Any]:
        """Validate only a zero-authority serialized overlay control."""
        if (
                validate_result is not validate_result_public or
                _PRODUCTION_PUBLIC_VALIDATE_RESULT is not
                    validate_result_public):
            raise Rank3Level2HistoricalOverlayRejected(
                "historical overlay result validator surface changed")
        require_public_bindings()
        return validate_core(document)

    return (
        apply_public, validate_execution_public, execution_document_public,
        validate_result_public)


(apply_sparse_exact_positive_overlay, validate_execution,
 execution_document, validate_result) = _make_public_surfaces(
     _PRODUCTION_APPLY_CORE, _PRODUCTION_REQUIRE_EXECUTION_CORE,
     _PRODUCTION_REQUIRE_REPOSITORY, _PRODUCTION_VALIDATE_RESULT_CORE,
     _PRODUCTION_GUARD, _PRODUCTION_EXECUTION_TYPE)
_PRODUCTION_PUBLIC_APPLY = apply_sparse_exact_positive_overlay
_PRODUCTION_PUBLIC_VALIDATE_EXECUTION = validate_execution
_PRODUCTION_PUBLIC_EXECUTION_DOCUMENT = execution_document
_PRODUCTION_PUBLIC_VALIDATE_RESULT = validate_result
