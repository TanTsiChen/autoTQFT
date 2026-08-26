"""Closed profile universe for one factorized-category/A1 admission.

The factorized category registry and the existing A1 evidence profiles use
the same common-member and verification-receipt schemas but have different
claim-specific dependency semantics.  This successor combines those semantics
without weakening either route: historical factorized primary receipts remain
atomic, A1 primary receipts retain their complete portable dependencies, and
the three shared leaf schemas accept only bytes validated by one of their two
existing exact loaders.  The common-member profile admits exactly the
factorized-category and symmetry-A1 routes.  The final two profiles are the
already reviewed level-one cross-lane join and lane-neutral admission.

This registry describes traversal only.  It grants no scientific, admission,
release, current-view, writer, or product authority.
"""

from __future__ import annotations

from functools import lru_cache

import closed_artifact_closure as CLOSURE
import solver_verifier_causal_symmetry_a1_evidence_profile as A1
import solver_verifier_contract as CONTRACT
import solver_verifier_lane_neutral_category_a1_profile_registry as A1_BASE
import solver_verifier_lane_neutral_category_admission as ADMISSION
import solver_verifier_lane_neutral_factorized_profile_registry as BASE
import solver_verifier_lane_neutral_level1_cross_lane_join as CROSS_LANE
import solver_verifier_lane_neutral_multi_route_evidence_profile as EVIDENCE
import solver_verifier_lane_neutral_verified_category as COMMON


BASE_PROFILE_COUNT = BASE.COMBINED_PROFILE_COUNT
A1_PROFILE_COUNT = 55
SHARED_LEAF_PROFILE_COUNT = 3
UNIQUE_A1_PROFILE_COUNT = 52
CHANGED_BASE_PROFILE_COUNT = 5
FINAL_PROFILE_COUNT = 2
COMBINED_PROFILE_COUNT = 149
COMBINED_PROFILE_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "59cf6cea2e88539521786fb717b2def8a65cdb708e12256a5d95aba714b76d93")

_SHARED_LEAF_SCHEMAS = frozenset({
    "scientific-causal-family-independent-c6-input@v1-candidate",
    "scientific-causal-family-independent-c6-kernel@v1-candidate",
    "scientific-cr1-independent-c7-math@v1-candidate",
})
_A1_RECEIPT_MARKERS = frozenset(
    schema
    for _role, schemas in A1.A1_VERIFICATION_RECEIPT_RULE_ADDITIONS
    for schema in schemas)


class LaneNeutralFactorizedCategoryA1AdmissionProfileRegistryRejected(
        ValueError):
    """The exact factorized-category/A1 profile universe changed."""


def _reject(message):
    raise LaneNeutralFactorizedCategoryA1AdmissionProfileRegistryRejected(
        message)


def _shared_leaf_profile(factorized, symmetry):
    fixed = (
        "artifact_schema", "media_type", "byte_validation_profile",
        "dependency_extraction_profile", "dependency_rules",
    )
    if (
            factorized.artifact_schema not in _SHARED_LEAF_SCHEMAS or
            factorized.artifact_schema != symmetry.artifact_schema or
            any(getattr(factorized, name) != getattr(symmetry, name)
                for name in fixed) or
            factorized.dependency_rules or symmetry.dependency_rules):
        _reject("shared factorized/A1 leaf profile changed shape")

    def validator(raw):
        accepted = []
        for loader in (factorized.validator, symmetry.validator):
            try:
                accepted.append(loader(raw))
            except Exception:
                continue
        if not accepted:
            _reject("shared factorized/A1 leaf failed both exact validators")
        return accepted[0]

    return CLOSURE.ArtifactProfile(
        artifact_schema=factorized.artifact_schema,
        media_type=factorized.media_type,
        byte_validation_profile=factorized.byte_validation_profile,
        identity_validation_profile=(
            "factorized-or-a1-validated-" + factorized.artifact_schema +
            "-content-address@v1"),
        dependency_extraction_profile=factorized.dependency_extraction_profile,
        dependency_rules=(),
        validator=validator,
        dependency_extractor=lambda _document: ())


def _combined_receipt_profile(factorized, symmetry):
    fixed = ("artifact_schema", "media_type", "byte_validation_profile")
    if (
            factorized.artifact_schema != CONTRACT.RECEIPT_SCHEMA or
            any(getattr(factorized, name) != getattr(symmetry, name)
                for name in fixed) or
            factorized.validator is not symmetry.validator):
        _reject("factorized/A1 verification receipt profile changed shape")
    factorized_rules = {
        role: set(schemas)
        for role, schemas in factorized.dependency_rules}
    symmetry_rules = {
        role: set(schemas)
        for role, schemas in symmetry.dependency_rules}
    if set(factorized_rules) != set(symmetry_rules):
        _reject("factorized/A1 verification receipt roles changed")
    rules = tuple(
        (role, tuple(sorted(
            factorized_rules[role] | symmetry_rules[role])))
        for role in sorted(factorized_rules))

    def extractor(document):
        try:
            role = document["body"]["verifier_role"]
        except (KeyError, TypeError) as exc:
            raise LaneNeutralFactorizedCategoryA1AdmissionProfileRegistryRejected(
                "verification receipt lost its exact role") from exc
        if role not in {
                "primary_exact", "dependent_exact",
                "independent_exact_replay",
                "assurance_composite_exact_replay"}:
            _reject("verification receipt crossed its combined role domain")
        if role in {"primary_exact", "dependent_exact"}:
            occurrences = symmetry.dependency_extractor(document)
            if any(
                    occurrence.reference["artifact_schema"] in
                        _A1_RECEIPT_MARKERS
                    for occurrence in occurrences):
                return occurrences
        return factorized.dependency_extractor(document)

    return CLOSURE.ArtifactProfile(
        artifact_schema=CONTRACT.RECEIPT_SCHEMA,
        media_type=factorized.media_type,
        byte_validation_profile=factorized.byte_validation_profile,
        identity_validation_profile=(
            "factorized-atomic-or-a1-complete-receipt-content-address@v1"),
        dependency_extraction_profile=(
            "factorized-atomic-or-a1-complete-receipt-occurrences@v1"),
        dependency_rules=rules,
        validator=factorized.validator,
        dependency_extractor=extractor)


@lru_cache(maxsize=1)
def _compiled_registry_pair():
    base = BASE.compile_lane_neutral_factorized_profile_registry_candidate()
    factorized = dict(base._profiles)
    a1_profiles = A1.all_a1_artifact_profiles()
    a1 = {profile.artifact_schema: profile for profile in a1_profiles}
    overlap = set(factorized) & set(a1)
    if (
            len(factorized) != BASE_PROFILE_COUNT or
            len(a1_profiles) != A1_PROFILE_COUNT or
            len(a1) != A1_PROFILE_COUNT or
            overlap != _SHARED_LEAF_SCHEMAS or
            len(overlap) != SHARED_LEAF_PROFILE_COUNT):
        _reject("factorized and A1 profile domains changed")

    profiles = dict(factorized)
    for schema in sorted(set(a1) - overlap):
        profiles[schema] = a1[schema]
    for schema in sorted(overlap):
        profiles[schema] = _shared_leaf_profile(
            factorized[schema], a1[schema])

    a1_base = A1_BASE.compile_lane_neutral_category_a1_profile_registry_candidate()
    profiles[CONTRACT.RECEIPT_SCHEMA] = _combined_receipt_profile(
        factorized[CONTRACT.RECEIPT_SCHEMA],
        a1_base._profiles[CONTRACT.RECEIPT_SCHEMA])
    profiles[COMMON.SCHEMA] = EVIDENCE.member_artifact_profile((
        "category_factorized_v1", "symmetry_a1_v1"))
    final_profiles = (
        CROSS_LANE.join_artifact_profile(),
        ADMISSION.admission_artifact_profile(),
    )
    if (
            len(final_profiles) != FINAL_PROFILE_COUNT or
            len({profile.artifact_schema for profile in final_profiles}) !=
                FINAL_PROFILE_COUNT or
            any(profile.artifact_schema in profiles
                for profile in final_profiles)):
        _reject("cross-lane admission profile overlay changed")
    profiles.update({
        profile.artifact_schema: profile for profile in final_profiles})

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
    expected_changed = set(_SHARED_LEAF_SCHEMAS) | {
        CONTRACT.RECEIPT_SCHEMA, COMMON.SCHEMA}
    dependency_targets = {
        schema
        for profile in profiles.values()
        for _role, schemas in profile.dependency_rules
        for schema in schemas}
    if (
            len(set(a1) - overlap) != UNIQUE_A1_PROFILE_COUNT or
            changed_base != expected_changed or
            len(changed_base) != CHANGED_BASE_PROFILE_COUNT or
            len(rows) != COMBINED_PROFILE_COUNT or
            set(rows) != set(profiles) or
            dependency_targets - set(rows)):
        _reject("combined factorized-category/A1 registry changed closure")
    return base, registry


def _compile_unchecked():
    return _compiled_registry_pair()[1]


def compile_lane_neutral_factorized_category_a1_admission_profile_registry_candidate():
    registry = _compile_unchecked()
    if registry.document["registry_id"] != COMBINED_PROFILE_REGISTRY_ID:
        _reject("combined factorized-category/A1 registry differs from binding")
    return registry
