"""Profile-registry successor for the admitted category/A1 release basis.

The 143-profile admission registry remains descriptor-identical.  This
successor adds exactly the lane-neutral per-membership assurance and the final
five-member release-basis root.  Existing membership, selected-scope, pair,
partition, admission, member, and evidence profiles are reused unchanged.

Compiling this registry describes traversal only.  It grants no scientific,
qualification, release, current-view, writer, or product authority.
"""

from functools import lru_cache

import closed_artifact_closure as CLOSURE
import solver_verifier_lane_neutral_category_a1_admission_profile_registry \
    as BASE
import solver_verifier_lane_neutral_release_basis as BASIS


BASE_PROFILE_COUNT = BASE.COMBINED_PROFILE_COUNT
OVERLAY_PROFILE_COUNT = 2
COMBINED_PROFILE_COUNT = 145
COMBINED_PROFILE_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "d3f43672c7fcafcdc2160f3632de970a31ab9567cb21ccdcbe692bd6af540849")


class LaneNeutralReleaseBasisProfileRegistryRejected(ValueError):
    """The lane-neutral release-basis profile universe changed."""


@lru_cache(maxsize=1)
def _compiled_registry_pair():
    base = (
        BASE.
        compile_lane_neutral_category_a1_admission_profile_registry_candidate())
    base_profiles = {
        schema: base._profiles[schema] for schema in base._profiles}
    overlay_profiles = BASIS.artifact_profiles()
    overlay = {
        profile.artifact_schema: profile for profile in overlay_profiles}
    if (
            len(overlay_profiles) != OVERLAY_PROFILE_COUNT or
            len(overlay) != OVERLAY_PROFILE_COUNT or
            set(overlay) & set(base_profiles)):
        raise LaneNeutralReleaseBasisProfileRegistryRejected(
            "release-basis profile overlay changed or collided")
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
        raise LaneNeutralReleaseBasisProfileRegistryRejected(
            "release-basis registry changed its exact base or closure")
    return base, registry


def compile_lane_neutral_release_basis_profile_registry_candidate():
    registry = _compiled_registry_pair()[1]
    if registry.document["registry_id"] != COMBINED_PROFILE_REGISTRY_ID:
        raise LaneNeutralReleaseBasisProfileRegistryRejected(
            "release-basis registry differs from its exact binding")
    return registry
