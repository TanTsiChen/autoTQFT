"""Profile-registry successor for category and A1 common members.

The existing category-coordinate registry remains descriptor-identical except
for two exact overlays: the lane-neutral member is widened to the already
reviewed two-lane dependency shape, and the verification-receipt roles admit
the finite A1 C6 evidence types that are actually present in those receipts.
Fifty-five A1 profiles then cover every direct schema reachable from the
selected levels-one-through-four symmetry route.  This registry only
describes typed traversal.  It grants no scientific, admission, release,
current-view, writer, or product authority.
"""

from functools import lru_cache

import closed_artifact_closure as CLOSURE
import solver_verifier_causal_symmetry_a1_evidence_profile as A1
import solver_verifier_lane_neutral_category_profile_registry as BASE
import solver_verifier_lane_neutral_evidence_profile as EVIDENCE
import solver_verifier_lane_neutral_verified_category as COMMON


BASE_PROFILE_COUNT = BASE.COMBINED_PROFILE_COUNT
A1_PROFILE_COUNT = 55
CHANGED_BASE_PROFILE_COUNT = 2
COMBINED_PROFILE_COUNT = 141
COMBINED_PROFILE_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "37e8027b0d59dc469b6a0eb5ccfceca3a0b71b3f540fa1537bd617d931507dcc")


class LaneNeutralCategoryA1ProfileRegistryRejected(ValueError):
    """The common category/A1 profile universe changed."""


def _reject(message):
    raise LaneNeutralCategoryA1ProfileRegistryRejected(message)


def _overlay_a1_receipt_profile(profile):
    additions = dict(A1.A1_VERIFICATION_RECEIPT_RULE_ADDITIONS)
    base_rules = dict(profile.dependency_rules)
    if (
            set(additions) - set(base_rules) or
            sum(len(targets) for targets in additions.values()) !=
                A1.A1_VERIFICATION_RECEIPT_RULE_ADDITION_COUNT or
            any(set(targets) & set(base_rules[role])
                for role, targets in additions.items())):
        _reject("A1 verification-receipt role additions changed")
    rules = tuple(
        (role, tuple(sorted(set(targets) | set(additions.get(role, ())))))
        for role, targets in profile.dependency_rules)
    return CLOSURE.ArtifactProfile(
        artifact_schema=profile.artifact_schema,
        media_type=profile.media_type,
        byte_validation_profile=profile.byte_validation_profile,
        identity_validation_profile=profile.identity_validation_profile,
        dependency_extraction_profile=profile.dependency_extraction_profile,
        dependency_rules=rules,
        validator=profile.validator,
        dependency_extractor=profile.dependency_extractor)


@lru_cache(maxsize=1)
def _compiled_registry_pair():
    base = BASE.compile_lane_neutral_category_profile_registry_candidate()
    base_profiles = {
        schema: base._profiles[schema] for schema in base._profiles}
    a1_profiles = A1.all_a1_artifact_profiles()
    a1_by_schema = {
        profile.artifact_schema: profile for profile in a1_profiles}
    if (
            len(a1_profiles) != A1_PROFILE_COUNT or
            len(a1_by_schema) != A1_PROFILE_COUNT or
            set(a1_by_schema) & set(base_profiles)):
        _reject("A1 profile overlay changed or collided with its base")

    profiles = dict(base_profiles)
    profiles.update(a1_by_schema)
    receipt_schema = A1.CONTRACT.RECEIPT_SCHEMA
    profiles[receipt_schema] = _overlay_a1_receipt_profile(
        base_profiles[receipt_schema])
    profiles[COMMON.SCHEMA] = EVIDENCE.member_artifact_profile()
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
    expected = set(base_rows) | set(a1_by_schema)
    dependency_targets = {
        target
        for profile in profiles.values()
        for _role, targets in profile.dependency_rules
        for target in targets}
    if (
            len(base_rows) != BASE_PROFILE_COUNT or
            changed_base != {COMMON.SCHEMA, receipt_schema} or
            len(changed_base) != CHANGED_BASE_PROFILE_COUNT or
            set(rows) != expected or
            len(rows) != COMBINED_PROFILE_COUNT or
            dependency_targets - set(rows)):
        _reject("category/A1 registry changed its exact profile closure")
    return base, registry


def _compile_unchecked():
    return _compiled_registry_pair()[1]


def compile_lane_neutral_category_a1_profile_registry_candidate():
    registry = _compile_unchecked()
    if registry.document["registry_id"] != COMBINED_PROFILE_REGISTRY_ID:
        _reject("category/A1 profile registry differs from its binding")
    return registry
