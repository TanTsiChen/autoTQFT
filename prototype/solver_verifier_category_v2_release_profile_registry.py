"""Scalar/A1-only closed-artifact profiles for the ADR-0042 release basis.

The immutable 70-profile independent-C7 registry is extended only by the
control, canonical ``spec@v3``, portable runtime-attestation, and six
release-basis record profiles needed by the complete multiplicity-free
scalar/A1 lane.  The 81-profile category-v2 candidate inventory is not used:
its unresolved matrix profiles are neither removed nor promoted, but they are
not dependencies of this qualified scalar/A1 release unit.
"""

from functools import lru_cache

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import exact_runtime_attestation_v3 as RUNTIME_ATTESTATION
import solver_verifier_category_v2_release_candidate as RELEASE
import solver_verifier_cr1_independent_c7 as INDEPENDENT_C7


BASE_PROFILE_COUNT = INDEPENDENT_C7.COMBINED_PROFILE_COUNT
OVERLAY_PROFILE_COUNT = 10
COMBINED_PROFILE_COUNT = 80
COMBINED_PROFILE_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "5447e7b259dec77d6876ed04ff37633cb33d5a3650e3ff4d5c1187da51e07b81")

_RELEASE_SCHEMAS = (
    RELEASE.ROUTE_SCHEMA,
    RELEASE.ASSURANCE_SCHEMA,
    RELEASE.MEMBERSHIP_SCHEMA,
    RELEASE.PAIR_SCHEMA,
    RELEASE.SCOPE_SCHEMA,
    RELEASE.PARTITION_SCHEMA,
)
_CONTROL_SCHEMAS = (
    CLOSURE.PROFILE_REGISTRY_SCHEMA,
    CLOSURE.MANIFEST_SCHEMA,
)
_TRANSPORT_SCHEMAS = (
    "spec@v3",
    RUNTIME_ATTESTATION.SCHEMA,
)


class CategoryV2ReleaseProfileRegistryRejected(ValueError):
    """The fixed scalar/A1 release-basis profile universe failed closed."""


def _occurrence(role, occurrence, reference):
    return CLOSURE.DependencyOccurrence(
        role=role, occurrence=occurrence, reference=reference)


def _old_closure_occurrences(document):
    body = document["body"]
    rows = [
        _occurrence(
            "embedded_profile_registry", "profile-registry",
            body["profile_registry"]),
    ]
    rows.extend(
        _occurrence(
            "embedded_closure_artifact", "artifact-%08d" % index,
            reference)
        for index, reference in enumerate(body["artifact_index"]))
    return tuple(rows)


def _profile(schema, rules, validator, extractor, identity_profile):
    return CLOSURE.ArtifactProfile(
        artifact_schema=schema,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=identity_profile,
        dependency_extraction_profile=(
            "fixed-scalar-a1-release-occurrences@v1" if rules else
            "no-dependencies@v1"),
        dependency_rules=rules,
        validator=validator,
        dependency_extractor=extractor)


def _loads_runtime_attestation(raw):
    if not isinstance(raw, bytes):
        raise CategoryV2ReleaseProfileRegistryRejected(
            "portable runtime attestation is not exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise CategoryV2ReleaseProfileRegistryRejected(
            "portable runtime attestation is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise CategoryV2ReleaseProfileRegistryRejected(
            "portable runtime attestation bytes are not canonical")
    try:
        return RUNTIME_ATTESTATION.validate_recorded(document)
    except (KeyError, TypeError, ValueError) as exc:
        raise CategoryV2ReleaseProfileRegistryRejected(
            "portable runtime attestation failed recorded validation") from exc


def _overlay_artifact_profiles(base_schemas):
    base_schemas = tuple(sorted(base_schemas))
    all_schemas = tuple(sorted(set(
        base_schemas + _CONTROL_SCHEMAS + _TRANSPORT_SCHEMAS +
        _RELEASE_SCHEMAS)))
    presentation_schemas = (
        "atlas-f-logical-coordinate-presentation@v1",
        "atlas-r-logical-coordinate-presentation@v1",
    )
    return (
        _profile(
            CLOSURE.PROFILE_REGISTRY_SCHEMA, (),
            CLOSURE.loads_exact_profile_registry, lambda _document: (),
            "embedded-closed-artifact-profile-registry-content-address@v1"),
        _profile(
            CLOSURE.MANIFEST_SCHEMA, (
                ("embedded_closure_artifact", all_schemas),
                ("embedded_profile_registry", (
                    CLOSURE.PROFILE_REGISTRY_SCHEMA,)),
            ),
            CLOSURE.loads_exact_closure_manifest, _old_closure_occurrences,
            "embedded-closed-artifact-manifest-content-address@v1"),
        _profile(
            "spec@v3", (), RELEASE._parse_canonical_spec_v3,
            lambda _document: (),
            "canonical-duplicate-rejecting-production-spec-v3@candidate-v1"),
        _profile(
            RUNTIME_ATTESTATION.SCHEMA, (), _loads_runtime_attestation,
            lambda _document: (),
            "portable-recorded-runtime-attestation-v3@candidate-v1"),
        _profile(
            RELEASE.ROUTE_SCHEMA, (
                ("additional_release_artifact", all_schemas),
                ("route_role_artifact", all_schemas),
                ("source_closure_artifact", all_schemas),
                ("source_closure_manifest", (CLOSURE.MANIFEST_SCHEMA,)),
                ("source_profile_registry", (
                    CLOSURE.PROFILE_REGISTRY_SCHEMA,)),
            ), RELEASE.loads_route_manifest, RELEASE.artifact_occurrences,
            "scalar-a1-release-route-manifest-content-address@v1"),
        _profile(
            RELEASE.ASSURANCE_SCHEMA, (
                ("assured_presentation", presentation_schemas),
                ("candidate_membership_receipt", (
                    "scientific-cr1-category-membership-receipt@v1-candidate",)),
                ("fusion_parent_assurance", (RELEASE.ASSURANCE_SCHEMA,)),
                ("independent_c7_replay", (
                    "scientific-cr1-independent-c7-replay@v1-candidate",)),
                ("membership_claim", (RELEASE.MEMBERSHIP_SCHEMA,)),
                ("production_spec_v3", ("spec@v3",)),
                ("release_route_manifest", (RELEASE.ROUTE_SCHEMA,)),
            ), RELEASE.loads_assurance, RELEASE.artifact_occurrences,
            "scalar-a1-release-assurance-content-address@v1"),
        _profile(
            RELEASE.MEMBERSHIP_SCHEMA, (
                ("fusion_parent_membership", (RELEASE.MEMBERSHIP_SCHEMA,)),
                ("membership_presentation", presentation_schemas),
            ), RELEASE.loads_membership, RELEASE.artifact_occurrences,
            "scalar-a1-release-membership-proposition-content-address@v2"),
        _profile(
            RELEASE.PAIR_SCHEMA, (
                ("pair_subject_membership", (RELEASE.MEMBERSHIP_SCHEMA,)),
                ("pair_subject_presentation", presentation_schemas),
            ), RELEASE.loads_pair_disposition, RELEASE.artifact_occurrences,
            "scalar-a1-release-pair-content-address@v2"),
        _profile(
            RELEASE.SCOPE_SCHEMA, (
                ("scope_member_membership", (RELEASE.MEMBERSHIP_SCHEMA,)),
                ("scope_member_presentation", presentation_schemas),
            ), RELEASE.loads_selected_scope, RELEASE.artifact_occurrences,
            "scalar-a1-release-selected-scope-content-address@v2"),
        _profile(
            RELEASE.PARTITION_SCHEMA, (
                ("pair_disposition", (RELEASE.PAIR_SCHEMA,)),
                ("selected_scope", (RELEASE.SCOPE_SCHEMA,)),
            ), RELEASE.loads_partition, RELEASE.artifact_occurrences,
            "scalar-a1-release-scope-partition-content-address@v2"),
    )


@lru_cache(maxsize=1)
def _compiled_registry_pair():
    base = INDEPENDENT_C7.compile_independent_c7_profile_registry_candidate()
    base_profiles = tuple(
        base._profiles[schema] for schema in sorted(base._profiles))
    base_schemas = tuple(sorted(base._profiles))
    overlay = _overlay_artifact_profiles(base_schemas)
    if len(overlay) != OVERLAY_PROFILE_COUNT:
        raise CategoryV2ReleaseProfileRegistryRejected(
            "scalar/A1 release-basis overlay profile count changed")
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
        raise CategoryV2ReleaseProfileRegistryRejected(
            "scalar/A1 release registry changed the immutable 70-profile base")
    expected = set(base_rows) | set(_CONTROL_SCHEMAS) | set(
        _TRANSPORT_SCHEMAS) | set(_RELEASE_SCHEMAS)
    if (
            len(base_rows) != BASE_PROFILE_COUNT or
            len(combined_rows) != COMBINED_PROFILE_COUNT or
            set(combined_rows) != expected):
        raise CategoryV2ReleaseProfileRegistryRejected(
            "scalar/A1 release-basis profile universe changed")
    return base, registry


def _compile_unchecked():
    return _compiled_registry_pair()[1]


def compile_category_v2_release_profile_registry_candidate():
    registry = _compile_unchecked()
    if registry.document["registry_id"] != COMBINED_PROFILE_REGISTRY_ID:
        raise CategoryV2ReleaseProfileRegistryRejected(
            "scalar/A1 release-basis profile registry differs from binding")
    return registry
