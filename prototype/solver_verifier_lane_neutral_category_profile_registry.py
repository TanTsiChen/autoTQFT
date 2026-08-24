"""Category-coordinate registry overlay for one lane-neutral member.

The existing 85-profile origin-support registry remains byte-for-byte
unchanged.  This successor adds exactly one lane-neutral member profile whose
lane-specific dependencies are all already owned by that base.  It is a
closure-description candidate only: compiling it grants no admission,
qualification, release, writer, product, or scientific authority.
"""

from functools import lru_cache

import closed_artifact_closure as CLOSURE
import solver_verifier_category_v2_release_origin_support_profile_registry \
    as BASE
import solver_verifier_lane_neutral_evidence_profile as EVIDENCE
import solver_verifier_lane_neutral_verified_category as COMMON


BASE_PROFILE_COUNT = BASE.COMBINED_PROFILE_COUNT
OVERLAY_PROFILE_COUNT = 1
COMBINED_PROFILE_COUNT = 86
COMBINED_PROFILE_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "04a46f619258d7e6f703069d8737bd60085c007ae6a91a9d902f299aafb38cee")


class LaneNeutralCategoryProfileRegistryRejected(ValueError):
    """The category-coordinate common-member registry failed closed."""


@lru_cache(maxsize=1)
def _compiled_registry_pair():
    base = BASE.compile_category_v2_release_origin_support_profile_registry_candidate()
    base_profiles = tuple(
        base._profiles[schema] for schema in sorted(base._profiles))
    overlay = (
        EVIDENCE.member_artifact_profile("category_coordinates"),)
    if len(overlay) != OVERLAY_PROFILE_COUNT:
        raise LaneNeutralCategoryProfileRegistryRejected(
            "lane-neutral category overlay profile count changed")
    registry = CLOSURE.compile_candidate_profile_registry(
        (*base_profiles, *overlay))
    base_rows = {
        row["artifact_schema"]: row
        for row in base.document["body"]["profiles"]}
    combined_rows = {
        row["artifact_schema"]: row
        for row in registry.document["body"]["profiles"]}
    if any(combined_rows.get(schema) != row
           for schema, row in base_rows.items()):
        raise LaneNeutralCategoryProfileRegistryRejected(
            "lane-neutral category overlay changed its immutable base")
    expected = set(base_rows) | {COMMON.SCHEMA}
    if (
            len(base_rows) != BASE_PROFILE_COUNT or
            len(combined_rows) != COMBINED_PROFILE_COUNT or
            set(combined_rows) != expected):
        raise LaneNeutralCategoryProfileRegistryRejected(
            "lane-neutral category profile universe changed")
    targets = {
        schema
        for _role, schemas in overlay[0].dependency_rules
        for schema in schemas}
    if not targets.issubset(combined_rows):
        raise LaneNeutralCategoryProfileRegistryRejected(
            "lane-neutral category member has an unregistered dependency")
    return base, registry


def _compile_unchecked():
    return _compiled_registry_pair()[1]


def compile_lane_neutral_category_profile_registry_candidate():
    registry = _compile_unchecked()
    if registry.document["registry_id"] != COMBINED_PROFILE_REGISTRY_ID:
        raise LaneNeutralCategoryProfileRegistryRejected(
            "lane-neutral category registry differs from its binding")
    return registry
