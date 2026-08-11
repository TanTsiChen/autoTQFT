"""Closed-artifact profiles for selected-proposal origin support.

The fixed 83-profile assurance-qualification registry is preserved exactly
and extended only by membership-origin support and complete partition support
coverage.  The Runtime-v12 profile is not changed or silently promoted.
"""

from functools import lru_cache

import closed_artifact_closure as CLOSURE
import solver_verifier_category_v2_release_candidate as RELEASE
import solver_verifier_category_v2_release_origin_support_candidate as SUPPORT
import solver_verifier_category_v2_release_qualification_candidate as QUAL
import solver_verifier_category_v2_release_qualification_profile_registry as BASE
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_adapter as CR1
import solver_verifier_proposal_adapters as PROPOSAL


BASE_PROFILE_COUNT = BASE.COMBINED_PROFILE_COUNT
OVERLAY_PROFILE_COUNT = 2
COMBINED_PROFILE_COUNT = 85
COMBINED_PROFILE_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "128fa9e2ad3cbfdb445da27b72a1d46a71806b15cbb7d07ac5926796fceb718f")


class CategoryV2ReleaseOriginSupportProfileRegistryRejected(ValueError):
    """The selected-proposal origin-support profile universe failed closed."""


def _profile(schema, rules, validator, extractor, identity_profile):
    return CLOSURE.ArtifactProfile(
        artifact_schema=schema,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=identity_profile,
        dependency_extraction_profile=(
            "fixed-selected-proposal-origin-support-occurrences@v1"),
        dependency_rules=rules,
        validator=validator,
        dependency_extractor=extractor)


def _overlay_artifact_profiles():
    return (
        _profile(
            SUPPORT.ORIGIN_SUPPORT_SCHEMA, (
                ("origin_supported_membership", (
                    RELEASE.MEMBERSHIP_SCHEMA,)),
                ("matching_release_assurance", (
                    RELEASE.ASSURANCE_SCHEMA,)),
                ("origin_support_route_manifest", (
                    RELEASE.ROUTE_SCHEMA,)),
                ("origin_support_source_manifest", (
                    CLOSURE.MANIFEST_SCHEMA,)),
                ("proposal_route_root", (
                    CR1.CHAIN_SCHEMA, CR1.SYMMETRY_ROOT_SCHEMA)),
                ("candidate_membership_receipt", (
                    SUPPORT.CR1_MEMBERSHIP_RECEIPT_SCHEMA,)),
                ("independent_c7_replay", (
                    SUPPORT.INDEPENDENT_C7_REPLAY_SCHEMA,)),
                ("presentation_evidence", (
                    SUPPORT.PRESENTATION_EVIDENCE_SCHEMA,)),
                ("proposal_bundle", (CONTRACT.BUNDLE_SCHEMA,)),
                ("selected_proposal", (
                    PROPOSAL.FUSION_PRESENTATION_PROFILE,
                    PROPOSAL.BRAIDED_PRESENTATION_PROFILE)),
                ("selected_proposal_origin", (PROPOSAL.ORIGIN_SCHEMA,)),
            ), SUPPORT.loads_membership_origin_support,
            SUPPORT.artifact_occurrences,
            "scalar-a1-release-selected-proposal-origin-support-content-"
            "address@v1"),
        _profile(
            SUPPORT.PARTITION_ORIGIN_SUPPORT_SCHEMA, (
                ("partition_assurance_qualification", (
                    QUAL.PARTITION_QUALIFICATION_SCHEMA,)),
                ("origin_supported_partition_claim", (
                    RELEASE.PARTITION_SCHEMA,)),
                ("origin_supported_selected_scope", (
                    RELEASE.SCOPE_SCHEMA,)),
                ("origin_support_runtime_root", (
                    QUAL.QUALIFICATION_RUNTIME_SCHEMA,)),
                ("origin_supported_membership", (
                    RELEASE.MEMBERSHIP_SCHEMA,)),
                ("matching_release_assurance", (
                    RELEASE.ASSURANCE_SCHEMA,)),
                ("membership_origin_support", (
                    SUPPORT.ORIGIN_SUPPORT_SCHEMA,)),
            ), SUPPORT.loads_partition_origin_support,
            SUPPORT.artifact_occurrences,
            "scalar-a1-release-partition-origin-support-coverage-content-"
            "address@v1"),
    )


@lru_cache(maxsize=1)
def _compiled_registry_pair():
    base = BASE.compile_category_v2_release_qualification_profile_registry_candidate()
    base_profiles = tuple(
        base._profiles[schema] for schema in sorted(base._profiles))
    overlay = _overlay_artifact_profiles()
    if len(overlay) != OVERLAY_PROFILE_COUNT:
        raise CategoryV2ReleaseOriginSupportProfileRegistryRejected(
            "origin-support overlay profile count changed")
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
        raise CategoryV2ReleaseOriginSupportProfileRegistryRejected(
            "origin-support registry changed the 83-profile base")
    expected = set(base_rows) | {
        SUPPORT.ORIGIN_SUPPORT_SCHEMA,
        SUPPORT.PARTITION_ORIGIN_SUPPORT_SCHEMA,
    }
    if (
            len(base_rows) != BASE_PROFILE_COUNT or
            len(combined_rows) != COMBINED_PROFILE_COUNT or
            set(combined_rows) != expected):
        raise CategoryV2ReleaseOriginSupportProfileRegistryRejected(
            "origin-support profile universe changed")
    return base, registry


def _compile_unchecked():
    return _compiled_registry_pair()[1]


def compile_category_v2_release_origin_support_profile_registry_candidate():
    registry = _compile_unchecked()
    if registry.document["registry_id"] != COMBINED_PROFILE_REGISTRY_ID:
        raise CategoryV2ReleaseOriginSupportProfileRegistryRejected(
            "origin-support profile registry differs from binding")
    return registry
