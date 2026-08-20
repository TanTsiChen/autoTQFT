"""Exact current 83-profile ancestor projected from the direct 88 registry.

The current direct subregistry contains the reviewed 88-profile
origin-support output and its exact 83-profile release ancestor plus the three
qualification and two origin-support profiles.  This additive module removes
exactly those five schemas, recompiles the ancestor, and checks its complete
profile rows and content address against the reviewed current 83-profile
release registry.

No descriptor, validator, extractor, dependency rule, or identity is changed.
This projection grants no scientific or release authority and does not by
itself establish instance occurrences, execution closure, or source closure.
"""

from functools import lru_cache

import closed_artifact_closure as CLOSURE
import scalar_a1_release_direct_profile_subregistries as DOWNSTREAM
import solver_verifier_category_v2_release_origin_support_candidate as SUPPORT
import solver_verifier_category_v2_release_qualification_candidate as QUAL


RELEASE_PROFILE_COUNT = 83
RELEASE_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "46834b2003000a6b52dd479238a3e5748dad1cddd2bb79e669a816718cd15b49")
AUTHORITY = "exact_profile_projection_only_no_scientific_or_release_authority"

_DOWNSTREAM_ONLY_SCHEMAS = frozenset({
    QUAL.QUALIFICATION_RUNTIME_SCHEMA,
    QUAL.PAIR_QUALIFICATION_SCHEMA,
    QUAL.PARTITION_QUALIFICATION_SCHEMA,
    SUPPORT.ORIGIN_SUPPORT_SCHEMA,
    SUPPORT.PARTITION_ORIGIN_SUPPORT_SCHEMA,
})


class ScalarA1ReleaseDirectReleaseProfileProjectionRejected(ValueError):
    """The direct current 83-profile ancestor projection failed closed."""


def _profile_rows(document):
    return {
        row["artifact_schema"]: row
        for row in document["body"]["profiles"]}


@lru_cache(maxsize=1)
def compile_direct_release_profile_registry_candidate():
    """Return the exact reviewed current 83-profile release registry."""
    full = DOWNSTREAM.compile_direct_origin_support_profile_registry_candidate()
    full_rows = _profile_rows(full.document)
    if (
            len(full_rows) != DOWNSTREAM.ORIGIN_SUPPORT_PROFILE_COUNT or
            full.document["registry_id"] !=
                DOWNSTREAM.ORIGIN_SUPPORT_REGISTRY_ID or
            not _DOWNSTREAM_ONLY_SCHEMAS.issubset(full_rows)):
        raise ScalarA1ReleaseDirectReleaseProfileProjectionRejected(
            "direct current 88-profile registry changed its boundary")

    expected_schemas = set(full_rows) - _DOWNSTREAM_ONLY_SCHEMAS
    if len(expected_schemas) != RELEASE_PROFILE_COUNT:
        raise ScalarA1ReleaseDirectReleaseProfileProjectionRejected(
            "direct release ancestor does not contain exactly 83 profiles")
    release_profiles = tuple(
        full._profiles[schema] for schema in sorted(expected_schemas))
    release = CLOSURE.compile_candidate_profile_registry(release_profiles)
    release_rows = _profile_rows(release.document)
    expected_rows = {
        schema: full_rows[schema] for schema in expected_schemas}
    if (
            release_rows != expected_rows or
            release.document["registry_id"] != RELEASE_REGISTRY_ID):
        raise ScalarA1ReleaseDirectReleaseProfileProjectionRejected(
            "direct current 83-profile projection differs from its ancestor")
    return release
