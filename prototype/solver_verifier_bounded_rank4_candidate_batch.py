#!/usr/bin/env python3
"""Inactive rank-four registration for the bounded external-action route.

The complete released-L0 rank-four input denominator is frozen, but the real
rank-four discovery result does not yet exist.  Consequently there is no
scientifically legitimate result ID, byte hash, survivor-occurrence count,
exact-N grouping, Cartesian action denominator, or fibre-pair count to
register.  This module preserves that absence as a versioned exact artifact
and exposes the future adapter/action interfaces only as typed-unavailable
production callpoints.

No caller may substitute the already registered rank-three result or invent a
rank-four result pin.  A later reviewed activation must bind the complete real
rank-four result, derive every occurrence and exact-N group from its bytes, and
extend the adapter-aware action executor before changing this status.
"""

from __future__ import annotations

import hashlib
import os
from pathlib import Path
from typing import Any

import jsonschema

import canonical_identity as CI
import causal_discovery_bounded_rank4_manifest as MANIFEST
import causal_discovery_bounded_rank4_runner as RANK4
import solver_verifier_bounded_candidate_batch as GENERIC_BATCH
import solver_verifier_bounded_three_database_action_executor as ACTION
import solver_verifier_contract as CONTRACT


SCHEMA = "bounded-rank4-action-registration@v1-candidate"
PROFILE = "bounded-rank4-result-action-batch@v1-candidate"
REGISTRATION_STATUS = "UNAVAILABLE_PENDING_EXACT_RANK4_RESULT"
REGISTRATION_PREFIX = "bounded-rank4-action-registration-sha256:"

_HERE = Path(__file__).resolve().parent
REPO = str(_HERE.parent)
SCHEMA_PATH = _HERE / "schemas" / (
    "bounded_rank4_action_registration_v1_candidate.schema.json")
REGISTRATION_PATH = _HERE / "campaigns" / (
    "bounded_rank4_action_registration_v1.json")
_FROZEN_REPOSITORY_ROOT = os.path.realpath(REPO)

_DEPENDENCY_FILES = (
    "prototype/causal_discovery_bounded_rank4_manifest.py",
    "prototype/campaigns/causal_discovery_bounded_rank4_manifest_v1.json",
    "prototype/schemas/"
    "causal_discovery_bounded_rank4_manifest_v1_candidate.schema.json",
    "prototype/causal_discovery_bounded_rank4_runner.py",
    "prototype/schemas/"
    "causal_discovery_bounded_rank4_runner_v1_candidate.schema.json",
    "prototype/solver_verifier_bounded_candidate_batch.py",
    "prototype/solver_verifier_bounded_three_database_action_executor.py",
    "prototype/schemas/"
    "bounded_three_database_action_dossier_v1_candidate.schema.json",
)

_FALSE_AUTHORITIES = (
    "candidate_result_registration_authority",
    "candidate_batch_authority",
    "three_database_action_authority",
    "exact_necessary_exclusion_authority",
    "exact_positive_authority",
    "category_equivalence_authority",
    "three_database_unmatched_authority",
    "novelty_authority",
    "admission_authority",
    "release_authority",
    "writer_authority",
    "product_authority",
    "scientific_authority",
)


class BoundedRank4CandidateBatchRejected(ValueError):
    """The inactive registration, repository, or public request is malformed."""


class BoundedRank4CandidateBatchUnavailable(RuntimeError):
    """The real exact rank-four result has not been frozen and registered."""


class BoundedRank4CandidateBatchDisagreement(RuntimeError):
    """Exact completed components disagree with the frozen registration."""


def _copy_exact(value: Any) -> Any:
    try:
        return CI.loads_exact_json(CI.canonical_json(value))
    except (TypeError, ValueError) as exc:
        raise BoundedRank4CandidateBatchRejected(
            "rank-four action registration is not exact JSON") from exc


def _canonical_bytes(value: Any) -> bytes:
    return CI.canonical_bytes(value)


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _registration_id(body: dict[str, Any]) -> str:
    return REGISTRATION_PREFIX + _sha256(
        b"autoTQFT\0bounded-rank4-action-registration@v1-candidate\0" +
        _canonical_bytes(body))


def _require_repository(repo: str = REPO) -> str:
    try:
        caller = os.path.realpath(os.fspath(repo))
        roots = (
            os.path.realpath(REPO),
            os.path.realpath(os.fspath(MANIFEST.REPO)),
            os.path.realpath(RANK4.REPO),
            os.path.realpath(GENERIC_BATCH.REPO),
            os.path.realpath(ACTION.REPO),
            os.path.dirname(os.path.dirname(os.path.realpath(__file__))),
            os.path.dirname(os.path.dirname(os.path.realpath(RANK4.__file__))),
            os.path.dirname(os.path.dirname(
                os.path.realpath(GENERIC_BATCH.__file__))),
            os.path.dirname(os.path.dirname(os.path.realpath(ACTION.__file__))),
        )
    except (AttributeError, TypeError, ValueError) as exc:
        raise BoundedRank4CandidateBatchRejected(
            "rank-four action repository is malformed") from exc
    if caller != _FROZEN_REPOSITORY_ROOT or any(
            root != _FROZEN_REPOSITORY_ROOT for root in roots):
        raise BoundedRank4CandidateBatchRejected(
            "rank-four action modules do not share the caller repository")
    return caller


def _load_exact(path: str | Path, label: str) -> tuple[Any, bytes]:
    try:
        direct = os.path.abspath(os.fspath(path))
        resolved = os.path.realpath(direct)
    except (TypeError, ValueError) as exc:
        raise BoundedRank4CandidateBatchRejected(
            label + " path is malformed") from exc
    if (
            direct != resolved or os.path.islink(direct) or
            not os.path.isfile(resolved)):
        raise BoundedRank4CandidateBatchUnavailable(
            label + " is unavailable")
    try:
        raw = Path(resolved).read_bytes()
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except OSError as exc:
        raise BoundedRank4CandidateBatchUnavailable(
            label + " is unavailable") from exc
    except (UnicodeError, TypeError, ValueError) as exc:
        raise BoundedRank4CandidateBatchRejected(
            label + " is not strict exact JSON") from exc
    return document, raw


def _file_binding(repo: str, relative: str) -> dict[str, Any]:
    direct = os.path.abspath(os.path.join(repo, *relative.split("/")))
    resolved = os.path.realpath(direct)
    if (
            direct != resolved or
            os.path.commonpath([repo, resolved]) != repo or
            os.path.islink(direct) or not os.path.isfile(resolved)):
        raise BoundedRank4CandidateBatchUnavailable(
            "rank-four action dependency is unavailable: " + relative)
    try:
        raw = Path(resolved).read_bytes()
    except OSError as exc:
        raise BoundedRank4CandidateBatchUnavailable(
            "rank-four action dependency is unavailable: " + relative) \
            from exc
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
        raise BoundedRank4CandidateBatchUnavailable(
            "rank-four action registration schema is malformed") from exc
    return jsonschema.Draft202012Validator(schema)


_PRODUCTION_MANIFEST_LOAD = MANIFEST.load_manifest
_PRODUCTION_ARTIFACT_REFERENCE = CONTRACT.artifact_reference
_PRODUCTION_GENERIC_GUARD = GENERIC_BATCH._require_production_callpoints
_PRODUCTION_ACTION_GUARD = ACTION._require_production_callpoints
_PRODUCTION_ACTION_RUN = ACTION.run
_PRODUCTION_ACTION_VALIDATE = ACTION.validate_dossier
_PRODUCTION_EXTERNAL_CALLPOINTS = (
    _PRODUCTION_MANIFEST_LOAD,
    _PRODUCTION_ARTIFACT_REFERENCE,
    _PRODUCTION_GENERIC_GUARD,
    _PRODUCTION_ACTION_GUARD,
    _PRODUCTION_ACTION_RUN,
    _PRODUCTION_ACTION_VALIDATE,
)


def _expected_registration(repo: str = REPO) -> dict[str, Any]:
    root = _require_repository(repo)
    try:
        manifest = _PRODUCTION_MANIFEST_LOAD(repo=root)
        manifest_raw = MANIFEST.MANIFEST_PATH.read_bytes()
        manifest_document = CI.loads_exact_json(manifest_raw.decode("utf-8"))
    except MANIFEST.BoundedRank4ManifestRejected as exc:
        raise BoundedRank4CandidateBatchDisagreement(str(exc)) from exc
    except (OSError, UnicodeError, TypeError, ValueError) as exc:
        raise BoundedRank4CandidateBatchUnavailable(
            "frozen rank-four input manifest is unavailable") from exc
    if manifest_document != manifest:
        raise BoundedRank4CandidateBatchDisagreement(
            "rank-four manifest reopen changed exact bytes")
    try:
        manifest_reference = _PRODUCTION_ARTIFACT_REFERENCE(
            manifest["manifest_id"], MANIFEST.MANIFEST_SCHEMA, manifest_raw)
    except (KeyError, TypeError, ValueError) as exc:
        raise BoundedRank4CandidateBatchRejected(
            "rank-four manifest artifact reference is malformed") from exc
    body = {
        "authority": (
            "inactive_rank4_external_action_registration_only_no_result_"
            "batch_comparison_or_scientific_authority"),
        "candidate_profile": PROFILE,
        "source_manifest": manifest_reference,
        "source_denominator": {
            "categorical_rank": MANIFEST.RANK,
            "cohort_record_count": MANIFEST.RECORD_COUNT,
            "nonzero_n_row_count": MANIFEST.NONZERO_N_ROW_COUNT,
            "cohort_ring_ids": list(MANIFEST.COHORT_IDS),
        },
        "dependency_bindings": [
            _file_binding(root, relative) for relative in _DEPENDENCY_FILES],
        "candidate_result_registration": {
            "result_schema": RANK4.RESULT_SCHEMA,
            "result_file": RANK4.RESULT_FILE,
            "registered_exact_result": False,
            "exact_result_id": None,
            "exact_result_sha256": None,
            "exact_result_byte_count": None,
            "identity_occurrence_count": None,
            "candidate_exact_n_group_count": None,
            "candidate_exact_n_group_multiplicities": None,
        },
        "action_denominator": {
            "reference_scope_occurrence_count":
                ACTION.EXPECTED_REFERENCE_OCCURRENCE_COUNT,
            "cartesian_occurrence_pair_count": None,
            "complete_n_unique_pair_count": None,
            "candidate_occurrence_count_is_derived_not_configured": True,
            "candidate_grouping_uses_complete_logical_n_bytes": True,
            "occurrence_order_and_multiplicity_must_be_preserved": True,
            "zero_occurrences_remain_zero_occurrences": True,
            "survivor_count_cap_applied": False,
            "candidate_result_full_reopen_per_phase": 1,
            "reference_scope_reopen_per_phase": 1,
            "candidate_c4_execution_count": 0,
            "candidate_c5_execution_count": 0,
            "candidate_julia_sp2_execution_count": 0,
        },
        "activation": {
            "status": REGISTRATION_STATUS,
            "production_candidate_batch_available": False,
            "production_action_available": False,
            "real_action_dossier_available": False,
            "exact_rank4_result_freeze_required": True,
            "exact_result_pin_and_occurrence_projection_review_required": True,
            "adapter_aware_action_successor_review_required": True,
            "rank3_result_or_profile_may_substitute": False,
            "existing_generic_adapter_profile": GENERIC_BATCH.PROFILE,
            "existing_action_schema": ACTION.SCHEMA,
            "existing_registered_route_is_rank3_only": True,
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


def validate_registration(document, *, repo: str = REPO) -> dict[str, Any]:
    exact = _copy_exact(document)
    try:
        _schema_validator().validate(exact)
    except jsonschema.ValidationError as exc:
        raise BoundedRank4CandidateBatchRejected(
            "rank-four action registration schema rejected the document") \
            from exc
    if exact["registration_id"] != _registration_id(exact["body"]):
        raise BoundedRank4CandidateBatchRejected(
            "rank-four action registration ID does not bind its body")
    expected = _expected_registration(repo)
    if exact != expected:
        raise BoundedRank4CandidateBatchDisagreement(
            "rank-four action registration differs from exact live inputs")
    if any(exact["body"]["authority_boundaries"].values()):
        raise BoundedRank4CandidateBatchRejected(
            "inactive rank-four registration crossed an authority boundary")
    return exact


def load_registration(
        path: str | Path = REGISTRATION_PATH, *,
        repo: str = REPO) -> dict[str, Any]:
    document, _raw = _load_exact(path, "rank-four action registration")
    return validate_registration(document, repo=repo)


_PRODUCTION_REQUIRE_REPOSITORY = _require_repository
_PRODUCTION_LOAD_REGISTRATION = load_registration
_PRODUCTION_INTERNAL_CALLPOINTS = (
    _PRODUCTION_REQUIRE_REPOSITORY,
    _PRODUCTION_LOAD_REGISTRATION,
)


def _require_production_callpoints(
        _external_expected=_PRODUCTION_EXTERNAL_CALLPOINTS,
        _internal_expected=_PRODUCTION_INTERNAL_CALLPOINTS) -> None:
    external_current = (
        MANIFEST.load_manifest,
        CONTRACT.artifact_reference,
        GENERIC_BATCH._require_production_callpoints,
        ACTION._require_production_callpoints,
        ACTION.run,
        ACTION.validate_dossier,
    )
    external_aliases = (
        _PRODUCTION_MANIFEST_LOAD,
        _PRODUCTION_ARTIFACT_REFERENCE,
        _PRODUCTION_GENERIC_GUARD,
        _PRODUCTION_ACTION_GUARD,
        _PRODUCTION_ACTION_RUN,
        _PRODUCTION_ACTION_VALIDATE,
    )
    internal_current = (_require_repository, load_registration)
    internal_aliases = (
        _PRODUCTION_REQUIRE_REPOSITORY,
        _PRODUCTION_LOAD_REGISTRATION,
    )
    if (
            len(external_current) != len(_external_expected) or
            len(external_aliases) != len(_external_expected) or
            len(internal_current) != len(_internal_expected) or
            len(internal_aliases) != len(_internal_expected) or
            any(actual is not expected for actual, expected in zip(
                external_current, _external_expected)) or
            any(alias is not expected for alias, expected in zip(
                external_aliases, _external_expected)) or
            any(actual is not expected for actual, expected in zip(
                internal_current, _internal_expected)) or
            any(alias is not expected for alias, expected in zip(
                internal_aliases, _internal_expected))):
        raise BoundedRank4CandidateBatchRejected(
            "rank-four action production callpoint binding changed")
    try:
        _PRODUCTION_GENERIC_GUARD()
        _PRODUCTION_ACTION_GUARD()
    except (
            GENERIC_BATCH.BoundedCandidateBatchRejected,
            GENERIC_BATCH.BoundedCandidateBatchUnavailable,
            GENERIC_BATCH.BoundedCandidateBatchDisagreement,
            ACTION.BoundedThreeDatabaseActionRejected,
            ACTION.BoundedThreeDatabaseActionUnavailable,
            ACTION.BoundedThreeDatabaseActionDisagreement) as exc:
        raise BoundedRank4CandidateBatchRejected(str(exc)) from exc


def require_activated_registration(*, repo: str = REPO) -> dict[str, Any]:
    """Fail closed until one exact real rank-four result is registered."""
    _require_production_callpoints()
    root = _PRODUCTION_REQUIRE_REPOSITORY(repo)
    registration = _PRODUCTION_LOAD_REGISTRATION(repo=root)
    result = registration["body"]["candidate_result_registration"]
    activation = registration["body"]["activation"]
    if (
            activation["status"] != REGISTRATION_STATUS or
            activation["production_candidate_batch_available"] is not False or
            activation["production_action_available"] is not False or
            result["registered_exact_result"] is not False or
            any(result[field] is not None for field in (
                "exact_result_id", "exact_result_sha256",
                "exact_result_byte_count", "identity_occurrence_count",
                "candidate_exact_n_group_count",
                "candidate_exact_n_group_multiplicities"))):
        raise BoundedRank4CandidateBatchDisagreement(
            "inactive rank-four result registration was reminted")
    raise BoundedRank4CandidateBatchUnavailable(
        "rank-four external action awaits the frozen exact real rank-four "
        "result and a reviewed adapter-aware executor activation")


_PRODUCTION_REQUIRE_ACTIVATED_REGISTRATION = require_activated_registration


def _bind_inactive_public_surfaces(frozen_activation_gate):
    """Close every public successor over the one reviewed inactive gate."""

    def require_frozen_activation(repo):
        if (
                require_activated_registration is not frozen_activation_gate or
                _PRODUCTION_REQUIRE_ACTIVATED_REGISTRATION is not
                    frozen_activation_gate):
            raise BoundedRank4CandidateBatchUnavailable(
                "rank-four action activation gate binding changed")
        return frozen_activation_gate(repo=repo)

    def reopen_candidate_batch(
            profile: str, *, result_path: str, result_root: str,
            repo: str = REPO):
        """Do not read a result path while the frozen registration is off."""
        del result_path, result_root
        require_frozen_activation(repo)
        if profile != PROFILE:
            raise BoundedRank4CandidateBatchRejected(
                "rank-four candidate profile is not registered")
        raise AssertionError(
            "inactive rank-four registration unexpectedly returned")

    def require_candidate_batch(capability, *, repo: str = REPO):
        """Keep the future sealed capability typed-unavailable."""
        del capability
        require_frozen_activation(repo)
        raise AssertionError(
            "inactive rank-four registration unexpectedly returned")

    def run_registered_action(
            *, candidate_result_path: str, candidate_result_root: str,
            reference_scope_path: str, artifact_roots, output_path: str,
            repo: str = REPO):
        """Gate the future action before output or scientific execution."""
        require_frozen_activation(repo)
        return _PRODUCTION_ACTION_RUN(
            candidate_profile=PROFILE,
            candidate_result_path=candidate_result_path,
            candidate_result_root=candidate_result_root,
            reference_scope_path=reference_scope_path,
            artifact_roots=artifact_roots,
            output_path=output_path,
            repo=repo)

    def validate_registered_dossier(
            document, *, candidate_result_path: str,
            candidate_result_root: str, reference_scope_path: str,
            artifact_roots, repo: str = REPO):
        """Gate future durable replay before any fibre or action replay."""
        require_frozen_activation(repo)
        return _PRODUCTION_ACTION_VALIDATE(
            document,
            candidate_profile=PROFILE,
            candidate_result_path=candidate_result_path,
            candidate_result_root=candidate_result_root,
            reference_scope_path=reference_scope_path,
            artifact_roots=artifact_roots,
            repo=repo)

    return (
        reopen_candidate_batch,
        require_candidate_batch,
        run_registered_action,
        validate_registered_dossier,
    )


(
    reopen_candidate_batch,
    require_candidate_batch,
    run_registered_action,
    validate_registered_dossier,
) = _bind_inactive_public_surfaces(
    _PRODUCTION_REQUIRE_ACTIVATED_REGISTRATION)
