"""Versioned profile overlay for closure-resolved independent C6 evidence.

The complete 37-profile receipt-backed successor registry is copied without
descriptor changes.  Ten explicit profiles add runtime-v2, a source-bound
profile RuntimeContract, the independent mathematical implementation and
kernel, complete N/F/R logical coordinates, dedicated matrix transports, and
the embedded-receipt wrapper.  No existing generic receipt profile is
replaced or widened.
"""

import closed_artifact_closure as CLOSURE
import solver_verifier_cr1_independent_c6_records as RECORDS
import solver_verifier_cr1_successor_compact as BASE


BASE_PROFILE_COUNT = BASE.COMBINED_PROFILE_COUNT
C6_OVERLAY_PROFILE_SCHEMAS = RECORDS.PROFILE_SCHEMAS
C6_OVERLAY_PROFILE_COUNT = 10
COMBINED_PROFILE_COUNT = 47
COMBINED_PROFILE_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "40ac6e648681512c3ea5d38ea2ae9e6f7f170d66abe532ab898d2be1607109b9")


class IndependentC6CompactRejected(ValueError):
    """The C6 profile overlay changed its fixed exact universe."""


def _compile_unchecked():
    base = BASE.compile_successor_profile_registry_candidate()
    base_profiles = tuple(
        base._profiles[schema]
        for schema in sorted(base._profiles))
    overlay = RECORDS.artifact_profiles()
    if (len(overlay) != C6_OVERLAY_PROFILE_COUNT or
            tuple(sorted(profile.artifact_schema for profile in overlay)) !=
                C6_OVERLAY_PROFILE_SCHEMAS):
        raise IndependentC6CompactRejected(
            "independent C6 overlay profile universe changed")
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
        raise IndependentC6CompactRejected(
            "independent C6 overlay changed the immutable 37-profile base")
    schemas = tuple(sorted(combined_rows))
    expected = tuple(sorted((
        *base_rows,
        *C6_OVERLAY_PROFILE_SCHEMAS,
    )))
    if (len(base_rows) != BASE_PROFILE_COUNT or
            len(schemas) != COMBINED_PROFILE_COUNT or schemas != expected):
        raise IndependentC6CompactRejected(
            "independent C6 combined profile universe changed")
    return registry


def compile_successor_c6_profile_registry_candidate():
    """Compile the immutable 37-profile base plus fixed C6 overlay."""
    registry = _compile_unchecked()
    if registry.document["registry_id"] != COMBINED_PROFILE_REGISTRY_ID:
        raise IndependentC6CompactRejected(
            "independent C6 profile registry differs from its binding")
    return registry
