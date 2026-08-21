#!/usr/bin/env python3
"""Inactive registration for the rank-three A1 level-two overlay.

The frozen rank-three result already identifies two occurrence-preserving
presentations of the positive-chiral A1 level-two braided identity.  The
reviewed theorem bridge likewise names the two GHY/Kac reference occurrences.
Those four future joins are recorded here without pretending that the real
rank-three action dossier exists.

Until that dossier is frozen, its ID, bytes, disposition counts, and four
prior-disposition receipts remain absent.  Every scientific public surface is
therefore closed over one hard-bound activation gate and fails typed-
unavailable before opening a dossier, candidate, scope, theorem capability,
or output path.  The registration and every serialized value have no
scientific authority.
"""

from __future__ import annotations

import hashlib
import os
from pathlib import Path
from typing import Any

import jsonschema

import canonical_identity as CI


SCHEMA = (
    "rank3-level2-three-database-exact-positive-overlay-registration@"
    "v1-candidate")
REGISTRATION_STATUS = (
    "UNAVAILABLE_PENDING_EXACT_RANK3_ACTION_DOSSIER")
REGISTRATION_PREFIX = (
    "rank3-level2-three-database-overlay-registration-sha256:")
RESULT_FILE = "rank3_level2_three_database_exact_positive_overlay.json"

_HERE = Path(__file__).resolve().parent
REPO = str(_HERE.parent)
SCHEMA_PATH = _HERE / "schemas" / (
    "rank3_level2_three_database_exact_positive_overlay_registration_"
    "v1_candidate.schema.json")
REGISTRATION_PATH = _HERE / "campaigns" / (
    "rank3_level2_three_database_exact_positive_overlay_registration_v1.json")
_FROZEN_REPOSITORY_ROOT = os.path.realpath(REPO)

_EXPECTED_CANDIDATE_RESULT = {
    "artifact_schema": "causal-discovery-bounded-rank3-result@v1-candidate",
    "artifact_id": (
        "causal-discovery-bounded-rank3-result-sha256-"
        "9a35801f85f331859fe3f24d2c4ce38926b911fac3e4d9ef71685d3878c35d4f"),
    "byte_count": 1763993,
    "sha256": (
        "e126b08103a7c6730cff1e4309a8594849474cde664f378415efb8ba2bfee2fb"),
}
_EXPECTED_REFERENCE_SCOPE = {
    "artifact_schema": "three-database-reference-scope@v1-candidate",
    "artifact_id": (
        "three-database-reference-scope-sha256:"
        "2e30a3ec48a8759501869582bfe82d27440cc1972bd2d778e38b772604a0d085"),
    "byte_count": 6550695,
    "sha256": (
        "91aa05241ee9a1096d2c9bdce603d3d88158ba75c6ab169b0c8cf1abba528fc8"),
}
_TARGET_SP2_R_ID = (
    "SP2-sha256-e02520e26de569f9cc34d66f3ceff1d3e389924ab71f9a78191f6c0f763f468e")
_TARGET_FUSION_SP2_ID = (
    "SP2-sha256-d1ff309e17feb466d9dd15a519bb922cfb6e17c1a113ed2eaacc6499f41881ea")
_TARGET_CRI2_ID = (
    "CRI2-sha256-5389b17c2bc71c3d1727d697cbc800542a21d2eaac3ecabbf4569c6a6e3e10a5")
_COMMON_MODE_GROUP = "kac-derived-a1-level-2"

_CANDIDATE_TARGETS = (
    {
        "candidate_occurrence_ordinal": 3,
        "survivor_locator": {
            "braiding_attempt_ordinal": 1,
            "child_receipt_id": (
                "verification-receipt-sha256-"
                "b706b693de224c56632f1291dede88bdf0b15b2b20eff1489b92fbebfcfa9b07"),
            "child_verification_ordinal": 3,
            "cohort_ordinal": 1,
            "parent_receipt_id": (
                "verification-receipt-sha256-"
                "f7ce4127ab8b3f8084ecc1647729ef4d2bd624151e2f112a35fa496b3030eeef"),
            "parent_verification_ordinal": 1,
            "ring_id": "R3_001",
            "survivor_ordinal": 3,
        },
        "survivor_identity_result_id": (
            "causal-survivor-identity-sha256:"
            "af65256e2639c7b804c1338ad33854b67b13edfde233dfc76e2bdceb52d81349"),
        "logical_n_id": (
            "LP2-sha256-7f05a58eb51054d15abfe66a952da75019dd1879b52bc463814626d448e6bb2f"),
        "logical_f_id": (
            "LP2-sha256-f7ab38732f7757bab148a113fc96703305710d3f34acb22e21108bca4fbe63b9"),
        "logical_r_id": (
            "LP2-sha256-d5d76808b641c9a50f80d49c6962ca65d4169ba4096256ddb16013daf88af159"),
        "fusion_sp2_identity": _TARGET_FUSION_SP2_ID,
        "candidate_sp2_r_identity": _TARGET_SP2_R_ID,
        "target_theorem_braided_identity": _TARGET_CRI2_ID,
    },
    {
        "candidate_occurrence_ordinal": 8,
        "survivor_locator": {
            "braiding_attempt_ordinal": 2,
            "child_receipt_id": (
                "verification-receipt-sha256-"
                "8819a5a2cde2ee57fd08054b60cd48d0e86fd5f6dd52878da92b05b1fa5f3a7f"),
            "child_verification_ordinal": 4,
            "cohort_ordinal": 1,
            "parent_receipt_id": (
                "verification-receipt-sha256-"
                "a2daf800180c701159d36a11a09e3821e86af32bbac4fe195886da379cfc395a"),
            "parent_verification_ordinal": 2,
            "ring_id": "R3_001",
            "survivor_ordinal": 8,
        },
        "survivor_identity_result_id": (
            "causal-survivor-identity-sha256:"
            "8e66815d31e0b3434d40ed964fb4962f01682fcb3fe86f5221d66937e7b40834"),
        "logical_n_id": (
            "LP2-sha256-7f05a58eb51054d15abfe66a952da75019dd1879b52bc463814626d448e6bb2f"),
        "logical_f_id": (
            "LP2-sha256-32730b1a5d33f84f06e830c692689b562e1c7720ef10336aaab767eefe1b40a4"),
        "logical_r_id": (
            "LP2-sha256-e116571e606a603d9fde2d45628c99a4b2ce71d336a4f05a82b5027975d60ca0"),
        "fusion_sp2_identity": _TARGET_FUSION_SP2_ID,
        "candidate_sp2_r_identity": _TARGET_SP2_R_ID,
        "target_theorem_braided_identity": _TARGET_CRI2_ID,
    },
)

_REFERENCE_TARGETS = (
    {
        "source_id": "gannon_hoehn",
        "record_id": "gannon_hoehn:listed-record:kmA1_2",
        "source_locator": "kmA1_2",
        "scope_occurrence_ordinal": 2928,
        "expected_prior_disposition": (
            "UNRESOLVED_COMPATIBLE_RANK_NO_COMPLETE_N"),
    },
    {
        "source_id": "kac",
        "record_id": (
            "KAC:kac-single-factor-wzw-baseline-plus-ghy-v2:A:1:2"),
        "source_locator": "A1_2",
        "scope_occurrence_ordinal": 3458,
        "expected_prior_disposition": "UNRESOLVED_KAC_REFERENCE_ROLE",
    },
)

_DEPENDENCY_FILES = (
    "prototype/causal_discovery_bounded_rank3_runner.py",
    "prototype/schemas/"
    "causal_discovery_bounded_rank3_runner_v1_candidate.schema.json",
    "prototype/solver_verifier_bounded_candidate_batch.py",
    "prototype/solver_verifier_bounded_three_database_action_executor.py",
    "prototype/schemas/"
    "bounded_three_database_action_dossier_v1_candidate.schema.json",
    "prototype/solver_verifier_three_database_reference_scope.py",
    "prototype/schemas/three_database_reference_scope_v1_candidate.schema.json",
    "prototype/external_a1_levels_2_4_exact_presentation_bridge_decision.py",
    "prototype/external_a1_levels_2_4_exact_presentation_theorem_match.py",
    "prototype/schemas/"
    "external_a1_levels_2_4_exact_presentation_theorem_match_"
    "v1_candidate.schema.json",
)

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


class Rank3Level2ExactPositiveOverlayRejected(ValueError):
    """The inactive registration or public request is malformed."""


class Rank3Level2ExactPositiveOverlayUnavailable(RuntimeError):
    """The exact real rank-three action dossier is not registered."""


class Rank3Level2ExactPositiveOverlayDisagreement(RuntimeError):
    """Frozen registration inputs disagree with the reviewed bytes."""


def _copy_exact(value: Any) -> Any:
    try:
        return CI.loads_exact_json(CI.canonical_json(value))
    except (TypeError, ValueError) as exc:
        raise Rank3Level2ExactPositiveOverlayRejected(
            "rank-three level-two overlay value is not exact JSON") from exc


def _canonical_bytes(value: Any) -> bytes:
    try:
        return CI.canonical_bytes(value)
    except (TypeError, ValueError) as exc:
        raise Rank3Level2ExactPositiveOverlayRejected(
            "rank-three level-two overlay is not canonical JSON") from exc


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _registration_id(body: dict[str, Any]) -> str:
    return REGISTRATION_PREFIX + _sha256(
        b"autotqft-rank3-level2-overlay-registration@v1-candidate\0" +
        _canonical_bytes(body))


def _require_repository(repo: str = REPO) -> str:
    try:
        caller = os.path.realpath(os.fspath(repo))
    except (TypeError, ValueError) as exc:
        raise Rank3Level2ExactPositiveOverlayRejected(
            "rank-three level-two overlay repository is malformed") from exc
    if caller != _FROZEN_REPOSITORY_ROOT or not os.path.isdir(caller):
        raise Rank3Level2ExactPositiveOverlayRejected(
            "rank-three level-two overlay requires its imported repository")
    return caller


def _load_exact(path: str | Path, label: str) -> tuple[Any, bytes]:
    try:
        direct = os.path.abspath(os.fspath(path))
        resolved = os.path.realpath(direct)
    except (TypeError, ValueError) as exc:
        raise Rank3Level2ExactPositiveOverlayRejected(
            label + " path is malformed") from exc
    if direct != resolved or os.path.islink(direct) or not os.path.isfile(
            resolved):
        raise Rank3Level2ExactPositiveOverlayUnavailable(
            label + " is unavailable")
    try:
        raw = Path(resolved).read_bytes()
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except OSError as exc:
        raise Rank3Level2ExactPositiveOverlayUnavailable(
            label + " is unavailable") from exc
    except (UnicodeError, TypeError, ValueError) as exc:
        raise Rank3Level2ExactPositiveOverlayRejected(
            label + " is not strict exact JSON") from exc
    if _canonical_bytes(document) + b"\n" != raw:
        raise Rank3Level2ExactPositiveOverlayRejected(
            label + " is not one canonical exact JSON line")
    return document, raw


def _file_binding(repo: str, relative: str) -> dict[str, Any]:
    direct = os.path.abspath(os.path.join(repo, *relative.split("/")))
    resolved = os.path.realpath(direct)
    if (
            direct != resolved or
            os.path.commonpath([repo, resolved]) != repo or
            os.path.islink(direct) or not os.path.isfile(resolved)):
        raise Rank3Level2ExactPositiveOverlayUnavailable(
            "overlay dependency is unavailable: " + relative)
    try:
        raw = Path(resolved).read_bytes()
    except OSError as exc:
        raise Rank3Level2ExactPositiveOverlayUnavailable(
            "overlay dependency is unavailable: " + relative) from exc
    return {
        "relative_path": relative,
        "byte_count": len(raw),
        "sha256": _sha256(raw),
    }


def _schema_validator() -> jsonschema.Draft202012Validator:
    try:
        schema = CI.loads_exact_json(SCHEMA_PATH.read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, UnicodeError, TypeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise Rank3Level2ExactPositiveOverlayUnavailable(
            "rank-three level-two overlay schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def _target_pairs() -> list[dict[str, Any]]:
    rows = []
    pair_ordinal = 0
    for candidate in _CANDIDATE_TARGETS:
        for reference in _REFERENCE_TARGETS:
            rows.append({
                "pair_ordinal": pair_ordinal,
                "candidate_occurrence_ordinal": candidate[
                    "candidate_occurrence_ordinal"],
                "candidate_survivor_identity_result_id": candidate[
                    "survivor_identity_result_id"],
                "candidate_sp2_r_identity": _TARGET_SP2_R_ID,
                "target_theorem_braided_identity": _TARGET_CRI2_ID,
                "source_id": reference["source_id"],
                "record_id": reference["record_id"],
                "source_locator": reference["source_locator"],
                "scope_occurrence_ordinal": reference[
                    "scope_occurrence_ordinal"],
                "common_mode_group": _COMMON_MODE_GROUP,
                "expected_prior_disposition": reference[
                    "expected_prior_disposition"],
                "prior_disposition_receipt_reference": None,
            })
            pair_ordinal += 1
    return rows


def build_registration(*, repo: str = REPO) -> dict[str, Any]:
    root = _require_repository(repo)
    body = {
        "authority": (
            "inactive_rank3_level2_overlay_registration_only_no_dossier_"
            "join_match_fold_or_scientific_authority"),
        "status": REGISTRATION_STATUS,
        "dependency_bindings": [
            _file_binding(root, relative) for relative in _DEPENDENCY_FILES],
        "candidate_result_binding": {
            **_EXPECTED_CANDIDATE_RESULT,
            "candidate_profile": (
                "bounded-rank3-result-action-batch@v1-candidate"),
            "candidate_occurrence_count": 31,
            "candidate_exact_n_group_multiplicities": [16, 6, 6, 3],
            "candidate_result_frozen": True,
        },
        "candidate_targets": _copy_exact(list(_CANDIDATE_TARGETS)),
        "reference_scope_binding": {
            **_EXPECTED_REFERENCE_SCOPE,
            "reference_occurrence_count": 3848,
            "scope_frozen": True,
        },
        "theorem_target_binding": {
            "application_schema": (
                "external-a1-levels-2-4-exact-presentation-theorem-match@"
                "v1-candidate"),
            "theorem_level": 2,
            "candidate_sp2_r_identity": _TARGET_SP2_R_ID,
            "target_braided_category_identity": _TARGET_CRI2_ID,
            "equivalence_notion": (
                "braided fusion category equivalence under "
                "equivalence@v1-joint-fr-gauge@2"),
            "common_mode_group": _COMMON_MODE_GROUP,
            "independent_scientific_corroboration": False,
            "sealed_process_local_execution_required": True,
            "serialized_theorem_control_is_match_authority": False,
        },
        "base_action_dossier_registration": {
            "dossier_schema": (
                "bounded-three-database-action-dossier@v1-candidate"),
            "registered_exact_dossier": False,
            "dossier_id": None,
            "sha256": None,
            "byte_count": None,
            "prior_disposition_receipt_count": 0,
            "required_prior_disposition_receipt_count": 4,
        },
        "target_pairs": _target_pairs(),
        "base_disposition_occurrence_pair_counts": {
            "NECESSARY_EXCLUSION_EXACT_RANK_MISMATCH": 81499,
            "NOT_APPLICABLE_NONCATEGORY_RECORD": 20243,
            "UNRESOLVED_COMPATIBLE_RANK_NO_COMPLETE_N": 1240,
            "UNRESOLVED_KAC_REFERENCE_ROLE": 13206,
            "UNRESOLVED_NO_EXACT_COMPARISON": 682,
            "NECESSARY_EXCLUSION_EMPTY_UNIT_FIXING_N_FIBRE": None,
            "UNRESOLVED_NONEMPTY_UNIT_FIXING_N_FIBRE": None,
            "complete_n_fibre_occurrence_pair_partition": 2418,
            "cartesian_occurrence_pair_count": 119288,
        },
        "projected_overlay_counts_after_future_exact_join": {
            "NECESSARY_EXCLUSION_EXACT_RANK_MISMATCH": 81499,
            "NOT_APPLICABLE_NONCATEGORY_RECORD": 20243,
            "UNRESOLVED_COMPATIBLE_RANK_NO_COMPLETE_N": 1238,
            "UNRESOLVED_KAC_REFERENCE_ROLE": 13204,
            "UNRESOLVED_NO_EXACT_COMPARISON": 682,
            "NECESSARY_EXCLUSION_EMPTY_UNIT_FIXING_N_FIBRE": None,
            "UNRESOLVED_NONEMPTY_UNIT_FIXING_N_FIBRE": None,
            "EXACT_KNOWN_MATCH_BRAIDED_PRESENTATION_THEOREM": 4,
            "complete_n_fibre_occurrence_pair_partition": 2418,
            "cartesian_occurrence_pair_count": 119288,
            "unmodified_occurrence_pair_count": 119284,
        },
        "activation": {
            "status": REGISTRATION_STATUS,
            "production_apply_available": False,
            "production_validate_available": False,
            "production_integration_available": False,
            "exact_rank3_action_dossier_required": True,
            "four_exact_prior_disposition_receipts_required": True,
            "sealed_level2_theorem_execution_required": True,
            "candidate_scope_theorem_or_dossier_open_before_activation": False,
            "output_create_before_activation": False,
            "candidate_occurrence_multiplicity_preserved": True,
            "source_occurrence_multiplicity_preserved": True,
            "common_mode_rows_are_independent_corroboration": False,
        },
        "inactive_execution_topology": {
            "candidate_result_reopen_count": 0,
            "reference_scope_reopen_count": 0,
            "action_dossier_reopen_count": 0,
            "theorem_execution_validation_count": 0,
            "complete_n_fibre_replay_count": 0,
            "candidate_c4_execution_count": 0,
            "candidate_c5_execution_count": 0,
            "candidate_julia_sp2_execution_count": 0,
            "output_artifact_count": 0,
        },
        "authority_boundaries": {
            field: False for field in _FALSE_AUTHORITIES
        },
    }
    return {
        "schema": SCHEMA,
        "canonicalizer": "autotqft-exact-json@v1",
        "digest_algorithm": "sha256",
        "registration_id": _registration_id(body),
        "body": body,
    }


def validate_registration(
        document: Any, *, repo: str = REPO) -> dict[str, Any]:
    exact = _copy_exact(document)
    try:
        _schema_validator().validate(exact)
    except jsonschema.ValidationError as exc:
        raise Rank3Level2ExactPositiveOverlayRejected(
            "rank-three level-two overlay registration schema rejected") \
            from exc
    if exact["registration_id"] != _registration_id(exact["body"]):
        raise Rank3Level2ExactPositiveOverlayRejected(
            "rank-three level-two overlay registration ID changed")
    expected = build_registration(repo=repo)
    if exact != expected:
        raise Rank3Level2ExactPositiveOverlayDisagreement(
            "rank-three level-two overlay registration differs from its "
            "frozen inputs")
    if any(exact["body"]["authority_boundaries"].values()):
        raise Rank3Level2ExactPositiveOverlayRejected(
            "inactive rank-three level-two overlay crossed authority")
    return exact


def load_registration(
        path: str | Path = REGISTRATION_PATH, *,
        repo: str = REPO) -> dict[str, Any]:
    document, _raw = _load_exact(
        path, "rank-three level-two overlay registration")
    return validate_registration(document, repo=repo)


_PRODUCTION_REQUIRE_REPOSITORY = _require_repository
_PRODUCTION_LOAD_REGISTRATION = load_registration
_PRODUCTION_VALIDATE_REGISTRATION = validate_registration
_PRODUCTION_INTERNAL_CALLPOINTS = (
    _PRODUCTION_REQUIRE_REPOSITORY,
    _PRODUCTION_LOAD_REGISTRATION,
    _PRODUCTION_VALIDATE_REGISTRATION,
)


def _require_production_callpoints(
        _expected=_PRODUCTION_INTERNAL_CALLPOINTS) -> None:
    current = (_require_repository, load_registration, validate_registration)
    aliases = (
        _PRODUCTION_REQUIRE_REPOSITORY,
        _PRODUCTION_LOAD_REGISTRATION,
        _PRODUCTION_VALIDATE_REGISTRATION,
    )
    if (
            len(current) != len(_expected) or
            len(aliases) != len(_expected) or
            any(actual is not expected for actual, expected in zip(
                current, _expected)) or
            any(alias is not expected for alias, expected in zip(
                aliases, _expected))):
        raise Rank3Level2ExactPositiveOverlayUnavailable(
            "inactive overlay registration callpoint binding changed")


def require_activated_registration(*, repo: str = REPO) -> dict[str, Any]:
    """Fail before scientific input I/O until the exact dossier is pinned."""
    _require_production_callpoints()
    root = _PRODUCTION_REQUIRE_REPOSITORY(repo)
    registration = _PRODUCTION_LOAD_REGISTRATION(repo=root)
    body = registration["body"]
    dossier = body["base_action_dossier_registration"]
    if (
            body["status"] != REGISTRATION_STATUS or
            body["activation"]["status"] != REGISTRATION_STATUS or
            dossier["registered_exact_dossier"] is not False or
            any(dossier[field] is not None for field in (
                "dossier_id", "sha256", "byte_count")) or
            dossier["prior_disposition_receipt_count"] != 0 or
            any(row["prior_disposition_receipt_reference"] is not None
                for row in body["target_pairs"]) or
            any(body["authority_boundaries"].values())):
        raise Rank3Level2ExactPositiveOverlayDisagreement(
            "inactive rank-three level-two overlay was reminted")
    raise Rank3Level2ExactPositiveOverlayUnavailable(
        "rank-three level-two exact-positive overlay awaits the exact real "
        "rank-three action dossier and four bound prior dispositions")


_PRODUCTION_REQUIRE_ACTIVATED_REGISTRATION = require_activated_registration


def _bind_inactive_public_surfaces(frozen_activation_gate):
    """Close all future scientific entrypoints over the frozen gate."""

    def require_frozen_activation(repo):
        if (
                require_activated_registration is not frozen_activation_gate or
                _PRODUCTION_REQUIRE_ACTIVATED_REGISTRATION is not
                    frozen_activation_gate):
            raise Rank3Level2ExactPositiveOverlayUnavailable(
                "inactive overlay activation gate binding changed")
        return frozen_activation_gate(repo=repo)

    def apply_exact_positive_overlay(
            *, base_action_dossier_path, candidate_result_path,
            reference_scope_path, theorem_execution, output_path,
            repo=REPO):
        """Gate before inspecting any future parent or output path."""
        require_frozen_activation(repo)
        raise AssertionError("inactive overlay registration returned")

    def validate_result(
            document, *, base_action_dossier_path, candidate_result_path,
            reference_scope_path, theorem_execution, repo=REPO):
        """Gate durable validation before replaying any future parent."""
        require_frozen_activation(repo)
        raise AssertionError("inactive overlay registration returned")

    def validate_execution(
            execution, *, base_action_dossier_path, candidate_result_path,
            reference_scope_path, theorem_execution, repo=REPO):
        """Gate sealed validation before inspecting either capability."""
        require_frozen_activation(repo)
        raise AssertionError("inactive overlay registration returned")

    return apply_exact_positive_overlay, validate_result, validate_execution


(
    apply_exact_positive_overlay,
    validate_result,
    validate_execution,
) = _bind_inactive_public_surfaces(
    _PRODUCTION_REQUIRE_ACTIVATED_REGISTRATION)
