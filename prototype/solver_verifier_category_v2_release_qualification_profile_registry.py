"""Closed-artifact profiles for ADR-0042 assurance qualification.

The fixed scalar/A1 80-profile release-basis registry is preserved byte for
byte and extended only by one typed Runtime plus pair-qualification and
partition-qualification profiles.  No mathematical, matrix, current-view,
writer, or product profile is added or promoted.
"""

from functools import lru_cache

import closed_artifact_closure as CLOSURE
import solver_verifier_category_v2_release_candidate as RELEASE
import solver_verifier_category_v2_release_profile_registry as BASE
import solver_verifier_category_v2_release_qualification_candidate as QUAL
import solver_verifier_category_v2_release_qualification_runtime_record as RUNTIME_RECORD


BASE_PROFILE_COUNT = BASE.COMBINED_PROFILE_COUNT
OVERLAY_PROFILE_COUNT = 3
COMBINED_PROFILE_COUNT = 83
COMBINED_PROFILE_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "e010c45b75950516bcf3a5fbcb02670f5668c3f6022e8db4b217fb9553844bc8")


class CategoryV2ReleaseQualificationProfileRegistryRejected(ValueError):
    """The assurance-qualification profile universe failed closed."""


def _profile(schema, rules, validator, extractor, identity_profile):
    return CLOSURE.ArtifactProfile(
        artifact_schema=schema,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=identity_profile,
        dependency_extraction_profile=(
            "fixed-assurance-qualification-occurrences@v1"),
        dependency_rules=rules,
        validator=validator,
        dependency_extractor=extractor)


def _overlay_artifact_profiles():
    return (
        _profile(
            QUAL.QUALIFICATION_RUNTIME_SCHEMA, (
                ("base_runtime_source", ("json-document-source@v1",)),
                ("effective_component_registry", (
                    "json-document-source@v1",)),
                ("qualification_identity_registry", (
                    "json-document-source@v1",)),
                ("runtime_source_artifact", (
                    "implementation-source@v1", "json-document-source@v1",
                    "json-schema-source@v1", "julia-source@v1",
                    "python-source@v1")),
            ), RUNTIME_RECORD.loads_runtime,
            RUNTIME_RECORD.artifact_occurrences,
            "scalar-a1-release-assurance-qualification-runtime-content-"
            "address@v1"),
        _profile(
            QUAL.PAIR_QUALIFICATION_SCHEMA, (
                ("qualified_pair_claim", (RELEASE.PAIR_SCHEMA,)),
                ("qualification_runtime_root", (
                    QUAL.QUALIFICATION_RUNTIME_SCHEMA,)),
                ("qualified_membership", (RELEASE.MEMBERSHIP_SCHEMA,)),
                ("matching_release_assurance", (
                    RELEASE.ASSURANCE_SCHEMA,)),
            ), QUAL.loads_pair_qualification, QUAL.artifact_occurrences,
            "scalar-a1-release-pair-assurance-qualification-content-"
            "address@v1"),
        _profile(
            QUAL.PARTITION_QUALIFICATION_SCHEMA, (
                ("qualified_partition_claim", (
                    RELEASE.PARTITION_SCHEMA,)),
                ("qualified_selected_scope", (RELEASE.SCOPE_SCHEMA,)),
                ("qualification_runtime_root", (
                    QUAL.QUALIFICATION_RUNTIME_SCHEMA,)),
                ("qualified_membership", (RELEASE.MEMBERSHIP_SCHEMA,)),
                ("matching_release_assurance", (
                    RELEASE.ASSURANCE_SCHEMA,)),
                ("qualified_pair_disposition", (RELEASE.PAIR_SCHEMA,)),
                ("pair_assurance_qualification", (
                    QUAL.PAIR_QUALIFICATION_SCHEMA,)),
            ), QUAL.loads_partition_qualification,
            QUAL.artifact_occurrences,
            "scalar-a1-release-partition-assurance-qualification-content-"
            "address@v1"),
    )


@lru_cache(maxsize=1)
def _compiled_registry_pair():
    base = BASE.compile_category_v2_release_profile_registry_candidate()
    base_profiles = tuple(
        base._profiles[schema] for schema in sorted(base._profiles))
    overlay = _overlay_artifact_profiles()
    if len(overlay) != OVERLAY_PROFILE_COUNT:
        raise CategoryV2ReleaseQualificationProfileRegistryRejected(
            "assurance-qualification overlay profile count changed")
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
        raise CategoryV2ReleaseQualificationProfileRegistryRejected(
            "assurance-qualification registry changed the 80-profile base")
    expected = set(base_rows) | {
        QUAL.QUALIFICATION_RUNTIME_SCHEMA,
        QUAL.PAIR_QUALIFICATION_SCHEMA,
        QUAL.PARTITION_QUALIFICATION_SCHEMA,
    }
    if (
            len(base_rows) != BASE_PROFILE_COUNT or
            len(combined_rows) != COMBINED_PROFILE_COUNT or
            set(combined_rows) != expected):
        raise CategoryV2ReleaseQualificationProfileRegistryRejected(
            "assurance-qualification profile universe changed")
    return base, registry


def _compile_unchecked():
    return _compiled_registry_pair()[1]


def compile_category_v2_release_qualification_profile_registry_candidate():
    registry = _compile_unchecked()
    if registry.document["registry_id"] != COMBINED_PROFILE_REGISTRY_ID:
        raise CategoryV2ReleaseQualificationProfileRegistryRejected(
            "assurance-qualification profile registry differs from binding")
    return registry
