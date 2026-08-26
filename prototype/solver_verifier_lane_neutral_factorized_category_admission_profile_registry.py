"""Profile successor for admitting one factorized category closure.

The factorized lane-neutral archive already owns the complete category
evidence graph.  This successor preserves each of its 95 profiles byte for
byte and adds only the existing cross-lane-join and lane-neutral-admission
profiles.  A category-only admission has no join occurrences, while the join
profile remains present so the admission profile has one closed, reusable
dependency universe rather than a special-case descriptor.

This module describes artifact traversal only.  It does not reopen an
archive, construct an admission, rerun category algebra, qualify a release,
or grant scientific or lifecycle authority.
"""

from functools import lru_cache

import closed_artifact_closure as CLOSURE
import solver_verifier_lane_neutral_category_admission as ADMISSION
import solver_verifier_lane_neutral_level1_cross_lane_join as CROSS_LANE
import solver_verifier_lane_neutral_factorized_profile_registry as BASE


BASE_PROFILE_COUNT = BASE.COMBINED_PROFILE_COUNT
OVERLAY_PROFILE_COUNT = 2
COMBINED_PROFILE_COUNT = 97
COMBINED_PROFILE_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "90f6da57cee886fd703e3895dde70922a3db4d9b6df2299b8faedd861ecaeb7b")


class LaneNeutralFactorizedCategoryAdmissionProfileRegistryRejected(
        ValueError):
    """The factorized-category admission profile universe changed."""


@lru_cache(maxsize=1)
def _compiled_registry_pair():
    base = BASE.compile_lane_neutral_factorized_profile_registry_candidate()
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
        raise LaneNeutralFactorizedCategoryAdmissionProfileRegistryRejected(
            "factorized admission overlay changed or collided with its base")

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
        raise LaneNeutralFactorizedCategoryAdmissionProfileRegistryRejected(
            "factorized admission registry changed its exact closure")
    return base, registry


def _compile_unchecked():
    return _compiled_registry_pair()[1]


def compile_lane_neutral_factorized_category_admission_profile_registry_candidate():
    registry = _compile_unchecked()
    if registry.document["registry_id"] != COMBINED_PROFILE_REGISTRY_ID:
        raise LaneNeutralFactorizedCategoryAdmissionProfileRegistryRejected(
            "factorized admission registry differs from its binding")
    return registry
