"""Claim-neutral bridge from a complete N fibre to exact scalar F/R C7.

The bridge closes only the routing proposition.  It validates two complete
``spec@v3`` multiplicity-free scalar braided presentations, freshly replays
the complete unit/dual-preserving based-ring-isomorphism fibre, and records
whether exact C7 is unnecessary because the fibre is empty or remains
required for every nonempty fibre.  It never interprets a nonempty N fibre as
category equivalence and does not execute the Julia C7 kernel.

scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1
scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1
"""

from __future__ import annotations

import functools
import hashlib
import os
from typing import Any

import jsonschema

import atlas_fr_independent_c7 as C7
import canonical_identity as CI
import db_schema as DBS
import solver_verifier_complete_based_ring_isomorphism as FIBRE


SCHEMA = "multiplicity-free-fr-equivalence-handoff@v1-candidate"
AUTHORITY = (
    "claim_neutral_complete_n_fibre_to_scalar_fr_c7_handoff_"
    "no_equivalence_no_external_disposition_no_novelty_no_writer")
PROFILE = "braided_fusion_category"
RULESET = "equivalence@v1-joint-fr-gauge@2"
MAPPING_DIRECTION = "candidate_labels_to_reference_labels"

_HERE = os.path.dirname(os.path.abspath(__file__))
_SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "multiplicity_free_fr_equivalence_handoff_v1_candidate.schema.json")
_FALSE_AUTHORITIES = (
    "category_equivalence_authority",
    "external_record_disposition_authority",
    "three_database_unmatched_authority",
    "own_canon_partition_authority",
    "novelty_authority",
    "admission_authority",
    "release_authority",
    "writer_authority",
    "product_authority",
)


class MultiplicityFreeFRHandoffRejected(ValueError):
    """An exact presentation, N fibre, or handoff artifact is malformed."""


def _reject(message: str) -> None:
    raise MultiplicityFreeFRHandoffRejected(message)


def _copy_exact(
        value: Any,
        _loads=CI.loads_exact_json,
        _canonical_json=CI.canonical_json) -> Any:
    try:
        return _loads(_canonical_json(value))
    except (TypeError, ValueError) as exc:
        raise MultiplicityFreeFRHandoffRejected(
            "F/R handoff input is not exact JSON") from exc


def _canonical_bytes(value: Any, _canonical=CI.canonical_bytes) -> bytes:
    try:
        return _canonical(value)
    except (TypeError, ValueError) as exc:
        raise MultiplicityFreeFRHandoffRejected(
            "F/R handoff input has no canonical exact encoding") from exc


def _sha256(raw: bytes, _hasher=hashlib.sha256) -> str:
    return _hasher(raw).hexdigest()


@functools.lru_cache(maxsize=1)
def _schema_validator(
        _loads=CI.loads_exact_json,
        _validator_class=jsonschema.Draft202012Validator,
        _schema_error=jsonschema.SchemaError,
        _open=open,
        _schema_path=_SCHEMA_PATH) -> jsonschema.Draft202012Validator:
    try:
        with _open(_schema_path, "rb") as handle:
            schema = _loads(handle.read().decode("utf-8"))
        _validator_class.check_schema(schema)
        return _validator_class(schema)
    except (OSError, UnicodeDecodeError, ValueError,
            _schema_error) as exc:
        raise MultiplicityFreeFRHandoffRejected(
            "F/R handoff schema is unavailable") from exc


def _handoff_id(
        body: dict[str, Any],
        _sha=_sha256,
        _canonical=_canonical_bytes) -> str:
    return "multiplicity-free-fr-handoff-sha256-" + _sha(
        _canonical([
            "autotqft-multiplicity-free-fr-equivalence-handoff@v1",
            SCHEMA,
            body,
        ]))


def _based_ring_subject(spec: dict[str, Any]) -> dict[str, Any]:
    labels = spec["labels"]
    positions = {label: index for index, label in enumerate(labels)}
    rows = sorted(
        ([a, b, c, value] for a, b, c, value in spec["N"] if value),
        key=lambda row: (
            positions[row[0]], positions[row[1]], positions[row[2]]))
    return {
        "labels": list(labels),
        "unit": spec["unit"],
        "N": rows,
        "zero_coefficients_implicit": True,
    }


def _validate_complete_scalar_braided_presentation(
        value: Any, label: str,
        _copy=_copy_exact,
        _validate_spec=DBS.validate_spec_v3,
        _coordinate_data=C7._coordinate_data,
        _subject=_based_ring_subject,
        _validation_error=jsonschema.ValidationError
        ) -> tuple[dict[str, Any], dict[str, Any]]:
    spec = _copy(value)
    try:
        _validate_spec(spec)
    except (TypeError, KeyError, _validation_error) as exc:
        raise MultiplicityFreeFRHandoffRejected(
            label + " is not an exact spec@v3 presentation") from exc
    if spec["indexing"] != "scalar@v1" or spec["multiplicity_free"] is not True:
        _reject(label + " is outside the multiplicity-free scalar profile")
    if spec["unrecognised"]:
        _reject(label + " retains unrecognised exact coordinates")

    tensor = {
        (a, b, c): value for a, b, c, value in spec["N"]
    }
    if any(value not in (0, 1) for value in tensor.values()):
        _reject(label + " is not multiplicity-free by its complete N tensor")
    labels = spec["labels"]
    fkeys, rkeys, _vertices, _f_matrix, _joint_matrix = _coordinate_data(
        labels, spec["unit"], tensor)
    expected_f = {"|".join(key) for key in fkeys}
    expected_r = {"|".join(key) for key in rkeys}
    if set(spec["F"]) != expected_f:
        _reject(label + " F keys are not the complete N-derived scalar universe")
    if set(spec["R"]) != expected_r:
        _reject(label + " R keys are not the complete N-derived scalar universe")
    return spec, _subject(spec)


def _presentation_envelope(
        spec: dict[str, Any],
        _canonical=_canonical_bytes,
        _sha=_sha256) -> dict[str, Any]:
    raw = _canonical(spec)
    return {
        "schema": spec["schema"],
        "indexing": spec["indexing"],
        "byte_count": len(raw),
        "sha256": _sha(raw),
        "document": spec,
    }


def _body(
        candidate_value: Any, reference_value: Any,
        complete_n_fibre: Any,
        _validate_presentation=_validate_complete_scalar_braided_presentation,
        _replay_fibre=FIBRE.replay_result,
        _envelope=_presentation_envelope,
        _fibre_rejections=(
            FIBRE.CompleteBasedRingIsomorphismRejected,
            FIBRE.INDEPENDENT.CompleteBasedRingIndependentRejected,
            TypeError,
            KeyError)) -> dict[str, Any]:
    candidate, candidate_subject = (
        _validate_presentation(
            candidate_value, "candidate presentation"))
    reference, reference_subject = (
        _validate_presentation(
            reference_value, "reference presentation"))
    try:
        fibre = _replay_fibre(
            complete_n_fibre, candidate_subject, reference_subject)
    except _fibre_rejections as exc:
        raise MultiplicityFreeFRHandoffRejected(
            "complete N fibre does not replay against the two presentations") \
            from exc

    mapping_count = fibre["mapping_count"]
    routing_status = (
        "EMPTY_COMPLETE_N_FIBRE_NO_C7_PAIR_EXECUTION" if mapping_count == 0
        else "NONEMPTY_COMPLETE_N_FIBRE_EXACT_C7_REQUIRED")
    body = {
        "authority": AUTHORITY,
        "categorical_profile": PROFILE,
        "equivalence_ruleset": RULESET,
        "candidate_presentation": _envelope(candidate),
        "reference_presentation": _envelope(reference),
        "complete_n_fibre": fibre,
        "mapping_direction": MAPPING_DIRECTION,
        "mapping_count": mapping_count,
        "routing_status": routing_status,
        "exact_c7_successor": {
            "executor": "solver_verifier_equivalence_executor.py",
            "proposition": (
                "exact-braided-fusion-category-presentation-equivalence@v1"),
            "invoked_by_this_handoff": False,
            "all_fibre_maps_must_be_accounted": True,
        },
        "completeness_certificate": {
            "candidate_and_reference_complete_scalar_nfr_contract_checked":
                True,
            "complete_n_fibre_fresh_two_path_replay": True,
            "complete_n_fibre_mapping_count": mapping_count,
            "nonempty_fibre_interpreted_as_equivalence": False,
            "f_or_r_gauge_equations_executed": False,
        },
        "semantic_limits": {
            "empty_fibre": (
                "exact_necessary_invariant_exclusion_available_to_a_"
                "separately_authorized_consumer"),
            "nonempty_fibre": "unresolved_until_exact_c7",
            "local_validity": "must_arrive_through_positive_parent_receipts",
            "same_rank_or_n": "never_category_equivalence",
            "sp2_identity": "not_computed_or_compared_here",
        },
    }
    for field in _FALSE_AUTHORITIES:
        body[field] = False
    return body


def _build_handoff_core(
        candidate_presentation: Any, reference_presentation: Any,
        complete_n_fibre: Any, frozen_validate,
        _body_builder=_body,
        _id=_handoff_id) -> dict[str, Any]:
    body = _body_builder(
        candidate_presentation, reference_presentation, complete_n_fibre)
    document = {
        "schema": SCHEMA,
        "handoff_id": _id(body),
        "body": body,
    }
    return frozen_validate(document)


def _validate_handoff_core(
        value: Any,
        _copy=_copy_exact,
        _validator=_schema_validator,
        _id=_handoff_id,
        _body_builder=_body,
        _canonical=_canonical_bytes,
        _validation_error=jsonschema.ValidationError) -> dict[str, Any]:
    document = _copy(value)
    try:
        _validator().validate(document)
    except _validation_error as exc:
        raise MultiplicityFreeFRHandoffRejected(
            "F/R handoff schema rejected the document") from exc
    body = document["body"]
    if body["authority"] != AUTHORITY:
        _reject("F/R handoff authority changed")
    if document["handoff_id"] != _id(body):
        _reject("F/R handoff identity does not bind its body")
    expected = _body_builder(
        body["candidate_presentation"]["document"],
        body["reference_presentation"]["document"],
        body["complete_n_fibre"],
    )
    if _canonical(body) != _canonical(expected):
        _reject("F/R handoff differs from its exact replay")
    return document


_PRODUCTION_CI_LOADS_EXACT_JSON = CI.loads_exact_json
_PRODUCTION_CI_CANONICAL_JSON = CI.canonical_json
_PRODUCTION_CI_CANONICAL_BYTES = CI.canonical_bytes
_PRODUCTION_JSONSCHEMA_VALIDATOR_CLASS = jsonschema.Draft202012Validator
_PRODUCTION_HASHLIB_SHA256 = hashlib.sha256
_PRODUCTION_DBS_VALIDATE_SPEC_V3 = DBS.validate_spec_v3
_PRODUCTION_C7_COORDINATE_DATA = C7._coordinate_data
_PRODUCTION_FIBRE_REPLAY_RESULT = FIBRE.replay_result
_PRODUCTION_REJECT = _reject
_PRODUCTION_COPY_EXACT = _copy_exact
_PRODUCTION_CANONICAL_BYTES = _canonical_bytes
_PRODUCTION_SHA256 = _sha256
_PRODUCTION_SCHEMA_VALIDATOR = _schema_validator
_PRODUCTION_HANDOFF_ID = _handoff_id
_PRODUCTION_BASED_RING_SUBJECT = _based_ring_subject
_PRODUCTION_VALIDATE_PRESENTATION = (
    _validate_complete_scalar_braided_presentation)
_PRODUCTION_PRESENTATION_ENVELOPE = _presentation_envelope
_PRODUCTION_BODY = _body
_PRODUCTION_BUILD_HANDOFF_CORE = _build_handoff_core
_PRODUCTION_VALIDATE_HANDOFF_CORE = _validate_handoff_core
_PRODUCTION_CALLPOINTS = (
    _PRODUCTION_CI_LOADS_EXACT_JSON,
    _PRODUCTION_CI_CANONICAL_JSON,
    _PRODUCTION_CI_CANONICAL_BYTES,
    _PRODUCTION_JSONSCHEMA_VALIDATOR_CLASS,
    _PRODUCTION_HASHLIB_SHA256,
    _PRODUCTION_DBS_VALIDATE_SPEC_V3,
    _PRODUCTION_C7_COORDINATE_DATA,
    _PRODUCTION_FIBRE_REPLAY_RESULT,
    _PRODUCTION_REJECT,
    _PRODUCTION_COPY_EXACT,
    _PRODUCTION_CANONICAL_BYTES,
    _PRODUCTION_SHA256,
    _PRODUCTION_SCHEMA_VALIDATOR,
    _PRODUCTION_HANDOFF_ID,
    _PRODUCTION_BASED_RING_SUBJECT,
    _PRODUCTION_VALIDATE_PRESENTATION,
    _PRODUCTION_PRESENTATION_ENVELOPE,
    _PRODUCTION_BODY,
    _PRODUCTION_BUILD_HANDOFF_CORE,
    _PRODUCTION_VALIDATE_HANDOFF_CORE,
)


def _require_production_callpoints(
        _expected=_PRODUCTION_CALLPOINTS,
        _fail=_PRODUCTION_REJECT) -> None:
    current = (
        CI.loads_exact_json,
        CI.canonical_json,
        CI.canonical_bytes,
        jsonschema.Draft202012Validator,
        hashlib.sha256,
        DBS.validate_spec_v3,
        C7._coordinate_data,
        FIBRE.replay_result,
        _reject,
        _copy_exact,
        _canonical_bytes,
        _sha256,
        _schema_validator,
        _handoff_id,
        _based_ring_subject,
        _validate_complete_scalar_braided_presentation,
        _presentation_envelope,
        _body,
        _build_handoff_core,
        _validate_handoff_core,
    )
    aliases = (
        _PRODUCTION_CI_LOADS_EXACT_JSON,
        _PRODUCTION_CI_CANONICAL_JSON,
        _PRODUCTION_CI_CANONICAL_BYTES,
        _PRODUCTION_JSONSCHEMA_VALIDATOR_CLASS,
        _PRODUCTION_HASHLIB_SHA256,
        _PRODUCTION_DBS_VALIDATE_SPEC_V3,
        _PRODUCTION_C7_COORDINATE_DATA,
        _PRODUCTION_FIBRE_REPLAY_RESULT,
        _PRODUCTION_REJECT,
        _PRODUCTION_COPY_EXACT,
        _PRODUCTION_CANONICAL_BYTES,
        _PRODUCTION_SHA256,
        _PRODUCTION_SCHEMA_VALIDATOR,
        _PRODUCTION_HANDOFF_ID,
        _PRODUCTION_BASED_RING_SUBJECT,
        _PRODUCTION_VALIDATE_PRESENTATION,
        _PRODUCTION_PRESENTATION_ENVELOPE,
        _PRODUCTION_BODY,
        _PRODUCTION_BUILD_HANDOFF_CORE,
        _PRODUCTION_VALIDATE_HANDOFF_CORE,
    )
    if (
            len(current) != len(_expected) or
            len(aliases) != len(_expected) or
            any(actual is not expected for actual, expected in zip(
                current, _expected)) or
            any(alias is not expected for alias, expected in zip(
                aliases, _expected))):
        _fail("F/R handoff production callpoint binding changed")


_PRODUCTION_REQUIRE_PRODUCTION_CALLPOINTS = _require_production_callpoints


def _bind_public_routes(
        frozen_factory, frozen_guard, frozen_reject,
        frozen_build_core, frozen_validate_core):
    def require_frozen_public_routes() -> None:
        if (
                _bind_public_routes is not frozen_factory or
                _PRODUCTION_BIND_PUBLIC_ROUTES is not frozen_factory or
                _require_production_callpoints is not frozen_guard or
                _PRODUCTION_REQUIRE_PRODUCTION_CALLPOINTS is not frozen_guard or
                build_handoff is not build_route or
                _PRODUCTION_BUILD_HANDOFF is not build_route or
                validate_handoff is not validate_route or
                _PRODUCTION_VALIDATE_HANDOFF is not validate_route):
            frozen_reject("F/R handoff public route binding changed")
        frozen_guard()

    def validate_route(value: Any) -> dict[str, Any]:
        """Freshly replay both complete N-fibre implementations and all joins."""
        require_frozen_public_routes()
        return frozen_validate_core(value)

    def build_route(
            candidate_presentation: Any, reference_presentation: Any,
            complete_n_fibre: Any) -> dict[str, Any]:
        """Build and validate one self-contained, authority-false C7 handoff."""
        require_frozen_public_routes()
        return frozen_build_core(
            candidate_presentation,
            reference_presentation,
            complete_n_fibre,
            validate_route,
        )

    return build_route, validate_route


_PRODUCTION_BIND_PUBLIC_ROUTES = _bind_public_routes
build_handoff, validate_handoff = _bind_public_routes(
    _PRODUCTION_BIND_PUBLIC_ROUTES,
    _PRODUCTION_REQUIRE_PRODUCTION_CALLPOINTS,
    _PRODUCTION_REJECT,
    _PRODUCTION_BUILD_HANDOFF_CORE,
    _PRODUCTION_VALIDATE_HANDOFF_CORE,
)
_PRODUCTION_BUILD_HANDOFF = build_handoff
_PRODUCTION_VALIDATE_HANDOFF = validate_handoff
