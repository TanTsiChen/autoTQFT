"""Registered exact dependencies for one lane-neutral category member.

This module is the small shared boundary used by later admission, release,
package-routing, and writer closures.  It distinguishes category-coordinate
and symmetry-coordinate provenance while exposing the same common member
profile.  It validates and enumerates immutable references only; it performs
no category algebra and grants no scientific or lifecycle authority.
"""

import atlas_f_primary_artifact as F_ARTIFACT
import atlas_n_primary_artifact as N_ARTIFACT
import atlas_r_primary_artifact as R_ARTIFACT
import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import db_schema as DBS
import solver_verifier_category_v2_release_candidate as RELEASE
import solver_verifier_causal_symmetry_a1_c6_assurance as A1_C6
import solver_verifier_causal_symmetry_a1_construction_membership as A1_ORIGIN
import solver_verifier_causal_symmetry_a1_independent_c7 as A1_C7
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_adapter as CR1
import solver_verifier_cr1_c6_assurance as CATEGORY_C6
import solver_verifier_cr1_independent_c7 as CATEGORY_C7
import solver_verifier_lane_neutral_verified_category as COMMON
import solver_verifier_proposal_adapters as PROPOSAL


IDENTITY_PROFILE = (
    "lane-neutral-verified-category-member-content-address@v1")
DEPENDENCY_PROFILE = (
    "lane-neutral-member-lane-specific-exact-occurrences@v1")
CONSUMER_RETENTION_PROFILE = (
    "lane-neutral-member-complete-dependency-retention@v1")

# These are deliberately consumers, not authority states.  Every route must
# retain the same complete member dependency set; a downstream layer may add
# its own dependencies, but it may not project this common evidence away.
REGISTERED_CONSUMERS = (
    "category_admission",
    "symmetry_construction_admission",
    "transitive_release_closure",
    "release_qualification",
    "symmetry_package_routing",
    "common_writer_traversal",
)

_LANE_SOURCE_SCHEMAS = {
    "category_coordinates": {
        "source_execution_root": CATEGORY_C7.MANIFEST_SCHEMA,
        "local_validity_assurance": CATEGORY_C6.ASSURANCE_SCHEMA,
        "identity_assurance": CATEGORY_C7.REPLAY_SCHEMA,
        "origin_evidence": CR1.CHAIN_SCHEMA,
    },
    "symmetry_coordinates": {
        "source_execution_root": A1_C7.SCHEMA,
        "local_validity_assurance": A1_C6.MEMBER_SCHEMA,
        "identity_assurance": A1_C7.MEMBER_SCHEMA,
        "origin_evidence": A1_ORIGIN.MEMBERSHIP_SCHEMA,
    },
}

_FIXED_REFERENCE_SCHEMAS = {
    "physical_fusion_presentation": "complete-exact-nf-presentation@v1",
    "physical_braided_presentation": "complete-exact-nfr-presentation@v1",
    "logical_n": N_ARTIFACT.LOGICAL_SCHEMA,
    "logical_f": F_ARTIFACT.LOGICAL_SCHEMA,
    "logical_r": R_ARTIFACT.LOGICAL_SCHEMA,
    "primary_fusion_validity_receipt": CONTRACT.RECEIPT_SCHEMA,
    "independent_fusion_validity_receipt": CONTRACT.RECEIPT_SCHEMA,
    "fusion_assurance_receipt": CONTRACT.RECEIPT_SCHEMA,
    "primary_braided_validity_receipt": CONTRACT.RECEIPT_SCHEMA,
    "independent_braided_validity_receipt": CONTRACT.RECEIPT_SCHEMA,
    "braided_assurance_receipt": CONTRACT.RECEIPT_SCHEMA,
    "fusion_production_spec_v3": DBS.SPEC_V3,
    "braided_production_spec_v3": DBS.SPEC_V3,
    "fusion_membership": RELEASE.MEMBERSHIP_SCHEMA,
    "braided_membership": RELEASE.MEMBERSHIP_SCHEMA,
}


class LaneNeutralEvidenceProfileRejected(ValueError):
    """A common member crossed or omitted its registered lane evidence."""


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def loads_member(raw):
    """Load one canonical common member without opening dependencies."""
    if not isinstance(raw, bytes):
        raise LaneNeutralEvidenceProfileRejected(
            "lane-neutral member profile requires exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
        COMMON.validate_member(document)
    except (UnicodeError, KeyError, TypeError, ValueError) as exc:
        raise LaneNeutralEvidenceProfileRejected(
            "lane-neutral member profile rejected its exact document") \
            from exc
    if CI.canonical_bytes(document) != raw:
        raise LaneNeutralEvidenceProfileRejected(
            "lane-neutral member profile requires canonical exact JSON")
    return document


def _loads_lane_member(raw, source_lane):
    document = loads_member(raw)
    if document["body"]["source_lane"] != source_lane:
        raise LaneNeutralEvidenceProfileRejected(
            "lane-neutral member crossed its registered source lane")
    return document


def loads_category_member(raw):
    return _loads_lane_member(raw, "category_coordinates")


def loads_symmetry_member(raw):
    return _loads_lane_member(raw, "symmetry_coordinates")


def _occurrence(role, occurrence, reference, allowed_schemas):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise LaneNeutralEvidenceProfileRejected(
            role + " is not an exact artifact reference") from exc
    if reference["artifact_schema"] not in set(allowed_schemas):
        raise LaneNeutralEvidenceProfileRejected(
            role + " crossed its registered artifact profile")
    return CLOSURE.DependencyOccurrence(
        role=role, occurrence=occurrence, reference=_copy_exact(reference))


def member_occurrences(document):
    """Enumerate every exact dependency under one lane-specific profile."""
    try:
        exact = COMMON.validate_member(document)
        body = exact["body"]
        lane_schemas = _LANE_SOURCE_SCHEMAS[body["source_lane"]]
    except (KeyError, TypeError, ValueError) as exc:
        raise LaneNeutralEvidenceProfileRejected(
            "lane-neutral evidence source lane is invalid") from exc
    rows = []
    for field in sorted(lane_schemas):
        rows.append(_occurrence(
            "lane_" + field, field, body[field],
            (lane_schemas[field],)))
    for index, reference in enumerate(body["origin_support"]):
        rows.append(_occurrence(
            "lane_origin_support", "origin-%08d" % index, reference,
            (PROPOSAL.ORIGIN_SCHEMA,)))
    for field in sorted(_FIXED_REFERENCE_SCHEMAS):
        rows.append(_occurrence(
            "member_" + field, field, body[field],
            (_FIXED_REFERENCE_SCHEMAS[field],)))
    return tuple(rows)


def _lane_member_occurrences(document, source_lane):
    exact = COMMON.validate_member(document)
    if exact["body"]["source_lane"] != source_lane:
        raise LaneNeutralEvidenceProfileRejected(
            "lane-neutral occurrence extractor crossed its source lane")
    return member_occurrences(exact)


def category_member_occurrences(document):
    return _lane_member_occurrences(document, "category_coordinates")


def symmetry_member_occurrences(document):
    return _lane_member_occurrences(document, "symmetry_coordinates")


def consumer_occurrences(consumer, document):
    """Return the unfiltered common closure for one registered consumer.

    Consumer selection is only a routing assertion.  It never grants the
    named lifecycle operation and never changes which evidence is retained.
    """
    if (
            not isinstance(consumer, str) or
            consumer not in REGISTERED_CONSUMERS):
        raise LaneNeutralEvidenceProfileRejected(
            "lane-neutral evidence consumer is not registered")
    return member_occurrences(document)


def member_artifact_profile(source_lane=None):
    """Return a common or lane-specific member profile for overlays."""
    if source_lane is None:
        lane_rules = tuple(
            ("lane_" + field, tuple(sorted({
                schemas[field]
                for schemas in _LANE_SOURCE_SCHEMAS.values()})))
            for field in sorted(next(iter(_LANE_SOURCE_SCHEMAS.values()))))
        validator = loads_member
        extractor = member_occurrences
    else:
        try:
            lane_schemas = _LANE_SOURCE_SCHEMAS[source_lane]
        except (KeyError, TypeError) as exc:
            raise LaneNeutralEvidenceProfileRejected(
                "lane-neutral artifact profile source lane is unknown") \
                from exc
        lane_rules = tuple(
            ("lane_" + field, (lane_schemas[field],))
            for field in sorted(lane_schemas))
        if source_lane == "category_coordinates":
            validator = loads_category_member
            extractor = category_member_occurrences
        else:
            validator = loads_symmetry_member
            extractor = symmetry_member_occurrences
    fixed_rules = tuple(
        ("member_" + field, (_FIXED_REFERENCE_SCHEMAS[field],))
        for field in sorted(_FIXED_REFERENCE_SCHEMAS))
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
