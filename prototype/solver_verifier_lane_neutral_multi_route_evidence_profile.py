"""Route-coherent evidence profiles for one common category member.

The original profile remains the frozen single-route candidate.  This
successor admits the existing causal-category route, the selected factorized
category route, the separately assured factorized sibling route, and the A1
symmetry route under the same lane-neutral member schema.
The four route-specific roots must match one declared route exactly; mixing
roots from different producers is rejected before dependency enumeration.
No category algebra or lifecycle operation is performed.
"""

from __future__ import annotations

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_lane_neutral_evidence_profile as BASE
import solver_verifier_lane_neutral_verified_category as COMMON
import solver_verifier_proposal_adapters as PROPOSAL
import solver_verifier_contract as CONTRACT
import solver_verifier_causal_survivor_identity as SURVIVOR
import theory_factorized_braided_independent_c7_archive as FACTORIZED_C7
import theory_factorized_braided_source_reopen as FACTORIZED_SOURCE
import theory_factorized_braided_two_path_c6_archive as FACTORIZED_C6
import theory_factorized_braided_verified_sibling_member as SIBLING_MEMBER
import theory_factorized_braided_verified_sibling_source as SIBLING_SOURCE


IDENTITY_PROFILE = (
    "lane-neutral-verified-category-multi-route-content-address@v1")
DEPENDENCY_PROFILE = (
    "lane-neutral-member-route-coherent-exact-occurrences@v1")
CONSUMER_RETENTION_PROFILE = BASE.CONSUMER_RETENTION_PROFILE
REGISTERED_CONSUMERS = BASE.REGISTERED_CONSUMERS

_SOURCE_FIELDS = (
    "source_execution_root", "local_validity_assurance",
    "identity_assurance", "origin_evidence")
_ROUTES = {
    "category_causal_v1": {
        "source_lane": "category_coordinates",
        "schemas": dict(BASE._LANE_SOURCE_SCHEMAS["category_coordinates"]),
    },
    "category_factorized_v1": {
        "source_lane": "category_coordinates",
        "schemas": {
            "source_execution_root": FACTORIZED_SOURCE.IDENTITY.SCHEMA,
            "local_validity_assurance": FACTORIZED_C6.SCHEMA,
            "identity_assurance": FACTORIZED_C7.SCHEMA,
            "origin_evidence": FACTORIZED_SOURCE.IDENTITY.BRAIDED.SCHEMA,
        },
    },
    "category_factorized_sibling_v1": {
        "source_lane": "category_coordinates",
        "schemas": {
            "source_execution_root": SIBLING_SOURCE.IDENTITY_SET_SCHEMA,
            "local_validity_assurance":
                SIBLING_MEMBER.C6_ASSURANCE_SCHEMA,
            "identity_assurance": SIBLING_MEMBER.C7_ASSURANCE_SCHEMA,
            "origin_evidence": SURVIVOR.RESULT_SCHEMA,
        },
    },
    "symmetry_a1_v1": {
        "source_lane": "symmetry_coordinates",
        "schemas": dict(BASE._LANE_SOURCE_SCHEMAS["symmetry_coordinates"]),
    },
}


class LaneNeutralMultiRouteEvidenceRejected(ValueError):
    """The common member omitted, crossed, or mixed its evidence route."""


def _reject(message):
    raise LaneNeutralMultiRouteEvidenceRejected(message)


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def loads_member(raw):
    if type(raw) is not bytes:
        _reject("multi-route evidence requires exact member bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
        COMMON.validate_member(document)
    except (UnicodeError, KeyError, TypeError, ValueError) as exc:
        raise LaneNeutralMultiRouteEvidenceRejected(
            "multi-route evidence rejected its common member") from exc
    if CI.canonical_bytes(document) != raw:
        _reject("multi-route evidence requires canonical exact JSON")
    route_name(document)
    return document


def route_name(document):
    """Return the unique exact source route of one validated member."""
    try:
        exact = COMMON.validate_member(document)
        body = exact["body"]
        observed = {
            field: body[field]["artifact_schema"]
            for field in _SOURCE_FIELDS}
        matches = [
            name for name, route in _ROUTES.items()
            if route["source_lane"] == body["source_lane"] and
            route["schemas"] == observed]
    except (KeyError, TypeError, ValueError) as exc:
        raise LaneNeutralMultiRouteEvidenceRejected(
            "multi-route member source references are invalid") from exc
    if len(matches) != 1:
        _reject("multi-route member mixed or omitted its exact source route")
    return matches[0]


def _occurrence(role, occurrence, reference, schemas):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise LaneNeutralMultiRouteEvidenceRejected(
            role + " is not an exact artifact reference") from exc
    if reference["artifact_schema"] not in set(schemas):
        _reject(role + " crossed its registered artifact profile")
    return CLOSURE.DependencyOccurrence(
        role=role, occurrence=occurrence, reference=_copy_exact(reference))


def member_occurrences(document, *, allowed_routes=None):
    exact = COMMON.validate_member(document)
    selected = route_name(exact)
    if allowed_routes is not None and selected not in allowed_routes:
        _reject("multi-route member is outside this artifact profile")
    body = exact["body"]
    schemas = _ROUTES[selected]["schemas"]
    rows = [
        _occurrence(
            "lane_" + field, field, body[field], (schemas[field],))
        for field in sorted(_SOURCE_FIELDS)]
    for index, reference in enumerate(body["origin_support"]):
        rows.append(_occurrence(
            "lane_origin_support", "origin-%08d" % index, reference,
            (PROPOSAL.ORIGIN_SCHEMA,)))
    for field in sorted(BASE._FIXED_REFERENCE_SCHEMAS):
        rows.append(_occurrence(
            "member_" + field, field, body[field],
            (BASE._FIXED_REFERENCE_SCHEMAS[field],)))
    return tuple(rows)


def consumer_occurrences(consumer, document):
    if consumer not in REGISTERED_CONSUMERS:
        _reject("multi-route evidence consumer is not registered")
    return member_occurrences(document)


def member_artifact_profile(routes=None):
    """Build one coherent profile for the selected route subset."""
    selected = tuple(sorted(_ROUTES if routes is None else routes))
    if (
            not selected or len(selected) != len(set(selected)) or
            any(name not in _ROUTES for name in selected)):
        _reject("multi-route artifact profile selection is invalid")
    lane_rules = tuple(
        (
            "lane_" + field,
            tuple(sorted({
                _ROUTES[name]["schemas"][field] for name in selected})),
        )
        for field in sorted(_SOURCE_FIELDS))
    fixed_rules = tuple(
        ("member_" + field, (BASE._FIXED_REFERENCE_SCHEMAS[field],))
        for field in sorted(BASE._FIXED_REFERENCE_SCHEMAS))

    def validator(raw):
        document = loads_member(raw)
        if route_name(document) not in selected:
            _reject("multi-route member is outside this validator profile")
        return document

    def extractor(document):
        return member_occurrences(document, allowed_routes=selected)

    return CLOSURE.ArtifactProfile(
        artifact_schema=COMMON.SCHEMA,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=IDENTITY_PROFILE,
        dependency_extraction_profile=DEPENDENCY_PROFILE,
        dependency_rules=(
            *lane_rules,
            ("lane_origin_support", (PROPOSAL.ORIGIN_SCHEMA,)),
            *fixed_rules),
        validator=validator,
        dependency_extractor=extractor)
