"""Profile-registry successor for one factorized common category member.

The frozen category registry is preserved except for one factorized receipt
profile.  Original source receipts remain atomically validated because their
legacy attempt archives did not persist a portable verifier closure; the new
C6 replay/assurance receipts retain their exact internal dependencies.  This
overlay also adds the factorized C6/C7 schemas, a content-addressed braided
identity-to-parent edge, selected proposal-origin edges, and the factorized
route of the common member profile.  It grants no scientific or lifecycle
authority.
"""

from __future__ import annotations

from functools import lru_cache

import jsonschema

import closed_artifact_closure as CLOSURE
import solver_verifier_category_v2_release_origin_support_profile_registry \
    as BASE
import solver_verifier_lane_neutral_multi_route_evidence_profile as EVIDENCE
import solver_verifier_lane_neutral_verified_category as COMMON
import solver_verifier_contract as CONTRACT
import solver_verifier_proposal_adapters as PROPOSAL
import theory_factorized_braided_independent_c7_archive as C7
import theory_factorized_braided_source_reopen as SOURCE
import theory_factorized_braided_two_path_c6_archive as C6


BASE_PROFILE_COUNT = BASE.COMBINED_PROFILE_COUNT
OVERLAY_PROFILE_COUNT = 10
FACTORIZED_RECEIPT_PROFILE_COUNT = 1
COMBINED_PROFILE_COUNT = 95
COMBINED_PROFILE_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "4fc6e9c7275170fbbe23acd49e0764f907a967a0e14b93c59ce92413fb6b2c21")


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


def _extended_receipt_profile(base, c6):
    """Retain new C6 edges while treating legacy source receipts atomically."""
    original = base._profiles[CONTRACT.RECEIPT_SCHEMA]
    c6_schemas = set(c6._profiles)
    additions = {
        "predicate_evidence": {
            C6.CORE.C6.INPUT_SCHEMA, C6.CORE.C6.KERNEL_SCHEMA,
        },
        "runtime_contract": {C6.CORE.RUNTIME.SCHEMA},
        "verifier_implementation": {
            C6.CORE.C6.IMPLEMENTATION_SCHEMA, "python-source@v1"},
    }
    available = c6_schemas | set(base._profiles)
    if any(not targets.issubset(available)
           for targets in additions.values()):
        _reject("factorized receipt extension names an unavailable profile")
    rules = {
        role: set(targets) for role, targets in original.dependency_rules}
    if set(additions) - set(rules):
        _reject("factorized receipt extension changed the receipt roles")
    for role, targets in additions.items():
        rules[role].update(targets)

    def occurrences(document):
        role = document["body"]["verifier_role"]
        if role in {"primary_exact", "dependent_exact"}:
            return ()
        if role not in {
                "independent_exact_replay",
                "assurance_composite_exact_replay"}:
            _reject("factorized receipt has an unsupported verifier role")
        return original.dependency_extractor(document)

    return CLOSURE.ArtifactProfile(
        artifact_schema=original.artifact_schema,
        media_type=original.media_type,
        byte_validation_profile=original.byte_validation_profile,
        identity_validation_profile=(
            "factorized-receipt-content-address-superset@v1"),
        dependency_extraction_profile=(
            "factorized-receipt-exact-occurrences-superset@v1"),
        dependency_rules=tuple(
            (role, tuple(sorted(targets)))
            for role, targets in sorted(rules.items())),
        validator=original.validator,
        dependency_extractor=occurrences)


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
    profiles[CONTRACT.RECEIPT_SCHEMA] = _extended_receipt_profile(base, c6)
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
    changed_base = {
        schema for schema, row in base_rows.items()
        if rows.get(schema) != row}
    if changed_base != {CONTRACT.RECEIPT_SCHEMA}:
        _reject("factorized registry changed an unrelated category profile")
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
            len(changed_base) != FACTORIZED_RECEIPT_PROFILE_COUNT or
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
