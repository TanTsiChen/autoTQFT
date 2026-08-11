"""Exact 80-profile ancestor projected from the direct 85-profile registry.

The already evidence-bound direct subregistry module remains byte-for-byte
unchanged.  Its reviewed 85-profile origin-support output contains the exact
80-profile release ancestor plus the three qualification and two
origin-support profiles.  This additive module removes exactly those five
schemas, recompiles the ancestor, and checks its complete profile rows and
content address against the reviewed 80-profile release registry.

No descriptor, validator, extractor, dependency rule, or identity is changed.
This projection grants no scientific or release authority and does not by
itself establish instance occurrences, execution closure, or source closure.
"""

from functools import lru_cache

import closed_artifact_closure as CLOSURE
import scalar_a1_release_direct_profile_subregistries as DOWNSTREAM
import solver_verifier_category_v2_release_origin_support_candidate as SUPPORT
import solver_verifier_category_v2_release_qualification_candidate as QUAL


RELEASE_PROFILE_COUNT = 80
RELEASE_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "5447e7b259dec77d6876ed04ff37633cb33d5a3650e3ff4d5c1187da51e07b81")
AUTHORITY = "exact_profile_projection_only_no_scientific_or_release_authority"

_DOWNSTREAM_ONLY_SCHEMAS = frozenset({
    QUAL.QUALIFICATION_RUNTIME_SCHEMA,
    QUAL.PAIR_QUALIFICATION_SCHEMA,
    QUAL.PARTITION_QUALIFICATION_SCHEMA,
    SUPPORT.ORIGIN_SUPPORT_SCHEMA,
    SUPPORT.PARTITION_ORIGIN_SUPPORT_SCHEMA,
})


class ScalarA1ReleaseDirectReleaseProfileProjectionRejected(ValueError):
    """The direct 80-profile ancestor projection failed closed."""


def _profile_rows(document):
    return {
        row["artifact_schema"]: row
        for row in document["body"]["profiles"]}


@lru_cache(maxsize=1)
def compile_direct_release_profile_registry_candidate():
    """Return the exact reviewed 80-profile release registry."""
    full = DOWNSTREAM.compile_direct_origin_support_profile_registry_candidate()
    full_rows = _profile_rows(full.document)
    if (
            len(full_rows) != DOWNSTREAM.ORIGIN_SUPPORT_PROFILE_COUNT or
            full.document["registry_id"] !=
                DOWNSTREAM.ORIGIN_SUPPORT_REGISTRY_ID or
            not _DOWNSTREAM_ONLY_SCHEMAS.issubset(full_rows)):
        raise ScalarA1ReleaseDirectReleaseProfileProjectionRejected(
            "direct 85-profile registry changed its reviewed boundary")

    expected_schemas = set(full_rows) - _DOWNSTREAM_ONLY_SCHEMAS
    if len(expected_schemas) != RELEASE_PROFILE_COUNT:
        raise ScalarA1ReleaseDirectReleaseProfileProjectionRejected(
            "direct release ancestor does not contain exactly 80 profiles")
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
            "direct 80-profile projection differs from the reviewed ancestor")
    return release
