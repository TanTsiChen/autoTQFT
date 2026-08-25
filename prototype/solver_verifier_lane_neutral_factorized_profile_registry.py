"""Profile-registry successor for one factorized common category member.

The frozen 85-profile category registry is preserved exactly.  This overlay
adds only the factorized C6/C7 implementation schemas, a content-addressed
braided identity-to-parent edge, selected proposal-origin edges, and the
factorized route of the common member profile.  It compiles closure metadata;
it grants no scientific or lifecycle authority.
"""

from __future__ import annotations

from functools import lru_cache

import jsonschema

import closed_artifact_closure as CLOSURE
import solver_verifier_category_v2_release_origin_support_profile_registry \
    as BASE
import solver_verifier_lane_neutral_multi_route_evidence_profile as EVIDENCE
import solver_verifier_lane_neutral_verified_category as COMMON
import solver_verifier_proposal_adapters as PROPOSAL
import theory_factorized_braided_independent_c7_archive as C7
import theory_factorized_braided_source_reopen as SOURCE
import theory_factorized_braided_two_path_c6_archive as C6


BASE_PROFILE_COUNT = BASE.COMBINED_PROFILE_COUNT
OVERLAY_PROFILE_COUNT = 10
COMBINED_PROFILE_COUNT = 95
COMBINED_PROFILE_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "407db9601b835a6907b786b075668f793e20f99fc5e98c1991e003d81a1f016d")


class LaneNeutralFactorizedProfileRegistryRejected(ValueError):
    """The factorized common-member profile universe changed."""


def _reject(message):
    raise LaneNeutralFactorizedProfileRegistryRejected(message)


def _parse(raw, label):
    try:
        return CLOSURE.parse_canonical_exact_json(raw)
    except (UnicodeError, TypeError, ValueError) as exc:
        raise LaneNeutralFactorizedProfileRegistryRejected(
            label + " is not canonical exact JSON") from exc


def _identity_loader(raw):
    document = _parse(raw, "factorized braided identity")
    try:
        SOURCE.IDENTITY._schema_validator().validate(document)
    except (jsonschema.SchemaError, jsonschema.ValidationError) as exc:
        raise LaneNeutralFactorizedProfileRegistryRejected(
            "factorized braided identity schema changed") from exc
    if (
            document.get("schema") != SOURCE.IDENTITY.SCHEMA or
            document.get("result_id") != SOURCE.IDENTITY._result_id(
                document.get("body"))):
        _reject("factorized braided identity address changed")
    return document


def _identity_occurrences(document):
    try:
        reference = document["body"]["parent_discovery_result"]
    except (KeyError, TypeError) as exc:
        raise LaneNeutralFactorizedProfileRegistryRejected(
            "factorized braided identity lost its parent") from exc
    return (CLOSURE.DependencyOccurrence(
        role="parent_discovery_result", occurrence="parent",
        reference=reference),)


def _parent_loader(raw):
    document = _parse(raw, "factorized braided discovery parent")
    try:
        SOURCE.IDENTITY.BRAIDED._schema_validator().validate(document)
    except (jsonschema.SchemaError, jsonschema.ValidationError) as exc:
        raise LaneNeutralFactorizedProfileRegistryRejected(
            "factorized braided discovery parent schema changed") from exc
    if (
            document.get("schema") != SOURCE.IDENTITY.BRAIDED.SCHEMA or
            document.get("result_id") !=
                SOURCE.IDENTITY.BRAIDED._result_id(document.get("body"))):
        _reject("factorized braided discovery parent address changed")
    return document


def _parent_occurrences(document):
    try:
        selected = document["body"]["selected"]
        fusion = document["body"]["fusion_attempt"]["verification_rows"][
            selected["parent_verification_ordinal"] - 1]
        braided = document["body"]["braiding_attempts"][
            selected["braiding_attempt_ordinal"] - 1]["attempt"][
                "verification_rows"][
                    selected["child_verification_ordinal"] - 1]
        references = sorted({
            reference["artifact_id"]: reference
            for row in (fusion, braided)
            for reference in row["selection_qualification"]["body"][
                "selected_origin_artifacts"]
        }.values(), key=lambda row: row["artifact_id"])
    except (KeyError, IndexError, TypeError) as exc:
        raise LaneNeutralFactorizedProfileRegistryRejected(
            "factorized discovery parent lost selected origins") from exc
    if not references:
        _reject("factorized discovery parent has no selected origins")
    return tuple(CLOSURE.DependencyOccurrence(
        role="selected_proposal_origin",
        occurrence="origin-%08d" % ordinal,
        reference=reference)
        for ordinal, reference in enumerate(references, start=1))


def _identity_profile():
    return CLOSURE.ArtifactProfile(
        artifact_schema=SOURCE.IDENTITY.SCHEMA,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=(
            "factorized-braided-identity-content-address@v1"),
        dependency_extraction_profile=(
            "factorized-identity-parent-occurrence@v1"),
        dependency_rules=((
            "parent_discovery_result",
            (SOURCE.IDENTITY.BRAIDED.SCHEMA,)),),
        validator=_identity_loader,
        dependency_extractor=_identity_occurrences)


def _parent_profile():
    return CLOSURE.ArtifactProfile(
        artifact_schema=SOURCE.IDENTITY.BRAIDED.SCHEMA,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=(
            "factorized-braided-parent-content-address@v1"),
        dependency_extraction_profile=(
            "selected-factorized-proposal-origin-occurrences@v1"),
        dependency_rules=((
            "selected_proposal_origin", (PROPOSAL.ORIGIN_SCHEMA,)),),
        validator=_parent_loader,
        dependency_extractor=_parent_occurrences)


@lru_cache(maxsize=1)
def _compiled_registry_pair():
    base = BASE.compile_category_v2_release_origin_support_profile_registry_candidate()
    profiles = {
        schema: base._profiles[schema] for schema in base._profiles}
    c6 = C6._profile_registry()
    c7 = C7._profile_registry()
    for registry in (c6, c7):
        for schema in sorted(registry._profiles):
            if schema not in profiles and schema != SOURCE.IDENTITY.SCHEMA:
                profiles[schema] = registry._profiles[schema]
    profiles[SOURCE.IDENTITY.SCHEMA] = _identity_profile()
    profiles[SOURCE.IDENTITY.BRAIDED.SCHEMA] = _parent_profile()
    profiles[COMMON.SCHEMA] = EVIDENCE.member_artifact_profile((
        "category_factorized_v1",))
    registry = CLOSURE.compile_candidate_profile_registry(
        tuple(profiles[schema] for schema in sorted(profiles)))
    base_rows = {
        row["artifact_schema"]: row
        for row in base.document["body"]["profiles"]}
    rows = {
        row["artifact_schema"]: row
        for row in registry.document["body"]["profiles"]}
    if any(rows.get(schema) != row for schema, row in base_rows.items()):
        _reject("factorized registry changed its immutable category base")
    expected = (
        set(base_rows) |
        (set(c6._profiles) - set(base_rows)) |
        (set(c7._profiles) - set(base_rows)) |
        {SOURCE.IDENTITY.BRAIDED.SCHEMA, COMMON.SCHEMA})
    targets = {
        schema
        for _role, schemas in profiles[COMMON.SCHEMA].dependency_rules
        for schema in schemas}
    if (
            len(base_rows) != BASE_PROFILE_COUNT or
            len(rows) - len(base_rows) != OVERLAY_PROFILE_COUNT or
            len(rows) != COMBINED_PROFILE_COUNT or
            set(rows) != expected or
            not targets.issubset(rows)):
        _reject("factorized profile universe or dependency closure changed")
    return base, registry


def compile_lane_neutral_factorized_profile_registry_candidate():
    registry = _compiled_registry_pair()[1]
    if registry.document["registry_id"] != COMBINED_PROFILE_REGISTRY_ID:
        _reject("factorized profile registry differs from its binding")
    return registry
