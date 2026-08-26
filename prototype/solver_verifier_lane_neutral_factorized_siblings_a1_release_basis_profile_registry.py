"""Profile successor for the six-member factorized-siblings/A1 basis.

The 157-profile admission registry remains exact.  This successor adds the
existing generic per-member release-basis assurance profile and the new
six-member root profile.  Compilation describes traversal only and grants no
scientific, qualification, release, current-view, writer, or product
authority.
"""

from functools import lru_cache

import closed_artifact_closure as CLOSURE
import solver_verifier_lane_neutral_factorized_siblings_a1_admission_profile_registry \
    as BASE
import solver_verifier_lane_neutral_factorized_siblings_a1_release_basis \
    as BASIS
import solver_verifier_lane_neutral_release_basis as SHARED


BASE_PROFILE_COUNT = BASE.COMBINED_PROFILE_COUNT
OVERLAY_PROFILE_COUNT = 2
COMBINED_PROFILE_COUNT = 159
COMBINED_PROFILE_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "05ed474785cd2e20df6290be01923e3ec5098a9fe3ac4bc442759d1d4e183bd4")


class FactorizedSiblingsA1ReleaseBasisProfileRegistryRejected(ValueError):
    """The exact six-member release-basis profile universe changed."""


@lru_cache(maxsize=1)
def _compiled_registry_pair():
    base = (
        BASE.
        compile_lane_neutral_factorized_siblings_a1_admission_profile_registry_candidate())
    base_profiles = dict(base._profiles)
    shared = tuple(
        profile for profile in SHARED.artifact_profiles()
        if profile.artifact_schema == SHARED.ASSURANCE_SCHEMA)
    overlay_profiles = (*shared, BASIS.factorized_siblings_a1_release_basis_root_profile())
    overlay = {
        profile.artifact_schema: profile for profile in overlay_profiles}
    if (
            len(base_profiles) != BASE_PROFILE_COUNT or
            len(shared) != 1 or
            len(overlay_profiles) != OVERLAY_PROFILE_COUNT or
            len(overlay) != OVERLAY_PROFILE_COUNT or
            set(overlay) & set(base_profiles)):
        raise FactorizedSiblingsA1ReleaseBasisProfileRegistryRejected(
            "six-member release-basis profile overlay changed")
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
    targets = {
        target
        for profile in overlay_profiles
        for _role, values in profile.dependency_rules
        for target in values}
    if (
            any(rows.get(schema) != row
                for schema, row in base_rows.items()) or
            set(rows) != set(base_rows) | set(overlay) or
            len(rows) != COMBINED_PROFILE_COUNT or
            not targets.issubset(rows)):
        raise FactorizedSiblingsA1ReleaseBasisProfileRegistryRejected(
            "six-member release-basis registry changed closure")
    return base, registry


def compile_factorized_siblings_a1_release_basis_profile_registry_candidate():
    registry = _compiled_registry_pair()[1]
    if registry.document["registry_id"] != COMBINED_PROFILE_REGISTRY_ID:
        raise FactorizedSiblingsA1ReleaseBasisProfileRegistryRejected(
            "six-member release-basis registry differs from exact binding")
    return registry
