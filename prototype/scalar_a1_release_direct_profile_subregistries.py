"""Direct exact 86/88-profile projections for current downstream joins.

The reviewed flat-current scalar/A1 snapshot contains the complete 88-profile
origin-support registry.  Qualification needs its exact 86-profile ancestor,
while origin-support needs all 88 profiles.  Both are selected here from the
one current direct compiler output.  The frozen historical 83/85 projections
remain evidence in their archived milestone package and are not rewritten.

This module changes no descriptor, dependency rule, validator, extractor, or
registry identity.  It grants no scientific or release authority and does
not by itself establish instance occurrences or source closure.
"""

from functools import lru_cache

import closed_artifact_closure as CLOSURE
import scalar_a1_release_current_direct_profile_registry as DIRECT
import solver_verifier_category_v2_release_origin_support_candidate as SUPPORT


QUALIFICATION_PROFILE_COUNT = 86
QUALIFICATION_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "862ddd98eee2e5bc3a7883d5ed453775025a606c8acb2080d68d110d47be6c43")
ORIGIN_SUPPORT_PROFILE_COUNT = 88
ORIGIN_SUPPORT_REGISTRY_ID = DIRECT.REGISTRY_ID
AUTHORITY = "exact_profile_projection_only_no_scientific_or_release_authority"

_ORIGIN_SUPPORT_SCHEMAS = frozenset({
    SUPPORT.ORIGIN_SUPPORT_SCHEMA,
    SUPPORT.PARTITION_ORIGIN_SUPPORT_SCHEMA,
})


class ScalarA1ReleaseDirectProfileProjectionRejected(ValueError):
    """The direct downstream profile projection failed closed."""


def _profile_rows(document):
    return {
        row["artifact_schema"]: row
        for row in document["body"]["profiles"]}


@lru_cache(maxsize=1)
def _compiled_pair():
    full = (
        DIRECT.
        compile_scalar_a1_release_current_profile_registry_direct_candidate())
    full_rows = _profile_rows(full.document)
    if (
            len(full_rows) != ORIGIN_SUPPORT_PROFILE_COUNT or
            full.document["registry_id"] != ORIGIN_SUPPORT_REGISTRY_ID or
            not _ORIGIN_SUPPORT_SCHEMAS.issubset(full_rows)):
        raise ScalarA1ReleaseDirectProfileProjectionRejected(
            "direct current 88-profile registry changed its fixed boundary")

    qualification_profiles = tuple(
        full._profiles[schema]
        for schema in sorted(set(full._profiles) - _ORIGIN_SUPPORT_SCHEMAS))
    qualification = CLOSURE.compile_candidate_profile_registry(
        qualification_profiles)
    qualification_rows = _profile_rows(qualification.document)
    expected_rows = {
        schema: row for schema, row in full_rows.items()
        if schema not in _ORIGIN_SUPPORT_SCHEMAS}
    if (
            len(qualification_rows) != QUALIFICATION_PROFILE_COUNT or
            qualification_rows != expected_rows or
            qualification.document["registry_id"] !=
                QUALIFICATION_REGISTRY_ID):
        raise ScalarA1ReleaseDirectProfileProjectionRejected(
            "direct 86-profile projection differs from the current ancestor")
    return qualification, full


def compile_direct_qualification_profile_registry_candidate():
    """Return the exact current 86-profile qualification registry."""
    return _compiled_pair()[0]


def compile_direct_origin_support_profile_registry_candidate():
    """Return the exact complete current 88-profile origin-support registry."""
    return _compiled_pair()[1]
