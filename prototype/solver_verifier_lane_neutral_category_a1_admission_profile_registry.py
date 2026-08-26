"""Profile-registry successor for one category/A1 admission root.

The complete category/A1 member registry is preserved descriptor-for-
descriptor.  This successor adds only the already reviewed level-one
cross-lane join and lane-neutral admission profiles.  It therefore permits a
generic closed-artifact traversal to start at one admission root and retain
both coordinate lanes, both distinct level-one memberships, every origin,
and the complete underlying C6/C7 evidence graph.

This module describes traversal only.  It does not construct an admission,
rerun category algebra, qualify a release, route a package, write a current
view, or grant scientific or lifecycle authority.
"""

from functools import lru_cache

import closed_artifact_closure as CLOSURE
import solver_verifier_lane_neutral_category_a1_profile_registry as BASE
import solver_verifier_lane_neutral_category_admission as ADMISSION
import solver_verifier_lane_neutral_level1_cross_lane_join as CROSS_LANE


BASE_PROFILE_COUNT = BASE.COMBINED_PROFILE_COUNT
OVERLAY_PROFILE_COUNT = 2
COMBINED_PROFILE_COUNT = 143
COMBINED_PROFILE_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "41940b8a3fbeff51c835df2a451d89156c5c4c13b68e1997f44a2afd5636c9b2")


class LaneNeutralCategoryA1AdmissionProfileRegistryRejected(ValueError):
    """The category/A1 admission profile universe changed."""


@lru_cache(maxsize=1)
def _compiled_registry_pair():
    base = BASE.compile_lane_neutral_category_a1_profile_registry_candidate()
    base_profiles = {
        schema: base._profiles[schema] for schema in base._profiles}
    overlay_profiles = (
        CROSS_LANE.join_artifact_profile(),
        ADMISSION.admission_artifact_profile(),
    )
    overlay = {
        profile.artifact_schema: profile for profile in overlay_profiles}
    if (
            len(overlay_profiles) != OVERLAY_PROFILE_COUNT or
            len(overlay) != OVERLAY_PROFILE_COUNT or
            set(overlay) & set(base_profiles)):
        raise LaneNeutralCategoryA1AdmissionProfileRegistryRejected(
            "admission profile overlay changed or collided with its base")

    profiles = dict(base_profiles)
    profiles.update(overlay)
    registry = CLOSURE.compile_candidate_profile_registry(
        tuple(profiles[schema] for schema in sorted(profiles)))

    base_rows = {
        row["artifact_schema"]: row
        for row in base.document["body"]["profiles"]}
    rows = {
        row["artifact_schema"]: row
        for row in registry.document["body"]["profiles"]}
    dependency_targets = {
        target
        for profile in overlay_profiles
        for _role, targets in profile.dependency_rules
        for target in targets}
    if (
            len(base_rows) != BASE_PROFILE_COUNT or
            any(rows.get(schema) != row
                for schema, row in base_rows.items()) or
            set(rows) != set(base_rows) | set(overlay) or
            len(rows) != COMBINED_PROFILE_COUNT or
            not dependency_targets.issubset(rows)):
        raise LaneNeutralCategoryA1AdmissionProfileRegistryRejected(
            "category/A1 admission registry changed its exact closure")
    return base, registry


def _compile_unchecked():
    return _compiled_registry_pair()[1]


def compile_lane_neutral_category_a1_admission_profile_registry_candidate():
    registry = _compile_unchecked()
    if registry.document["registry_id"] != COMBINED_PROFILE_REGISTRY_ID:
        raise LaneNeutralCategoryA1AdmissionProfileRegistryRejected(
            "category/A1 admission registry differs from its binding")
    return registry
