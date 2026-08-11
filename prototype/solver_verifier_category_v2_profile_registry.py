"""Closed-artifact profile compiler for the ADR-0041 candidate layer.

The immutable 70-profile independent-C7 registry is extended by exactly the
artifacts needed to close common category-v2 records:

* the prior closure manifest and profile registry embedded as evidence;
* five candidate category-v2 record types; and
* matrix ``spec@v2``/multiplicity-``spec@v3`` inputs, pair results, and
  persisted-replay receipts.

Raw matrix JSON is duplicate-key rejecting and exact-byte addressed, but it is
not projected into the float-free canonical-identity value language.  Its
scientific validity and terminal pair meaning come only from the fixed Julia
verification/replay path, never from this structural closure profile.
"""

from functools import lru_cache

import closed_artifact_closure as CLOSURE
import solver_verifier_category_v2_candidate as CATEGORY_V2
import solver_verifier_category_v2_matrix_pair_adapter as MATRIX_PAIR
import solver_verifier_cr1_independent_c7 as INDEPENDENT_C7


BASE_PROFILE_COUNT = INDEPENDENT_C7.COMBINED_PROFILE_COUNT
OVERLAY_PROFILE_COUNT = 11
COMBINED_PROFILE_COUNT = 81
COMBINED_PROFILE_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "e504aa57fb037df0f3dd8936f7a2547d6fef33e003f649d5602e0e056ed20519")

MATRIX_SPEC_V2_SCHEMA = "spec@v2"
MATRIX_SPEC_V3_SCHEMA = "spec@v3"

_CATEGORY_SCHEMAS = (
    CATEGORY_V2.EVIDENCE_SCHEMA,
    CATEGORY_V2.MEMBERSHIP_SCHEMA,
    CATEGORY_V2.PAIR_SCHEMA,
    CATEGORY_V2.SCOPE_SCHEMA,
    CATEGORY_V2.PARTITION_SCHEMA,
)
_CONTROL_SCHEMAS = (
    CLOSURE.PROFILE_REGISTRY_SCHEMA,
    CLOSURE.MANIFEST_SCHEMA,
)
_MATRIX_SCHEMAS = (
    MATRIX_SPEC_V2_SCHEMA,
    MATRIX_SPEC_V3_SCHEMA,
    MATRIX_PAIR.PAIR_RESULT_SCHEMA,
    MATRIX_PAIR.REPLAY_SCHEMA,
)


class CategoryV2ProfileRegistryRejected(ValueError):
    """The fixed 81-profile candidate universe failed closed."""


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


def _profile(
        schema, rules, validator, extractor, identity_profile, *,
        canonical_json=True):
    return CLOSURE.ArtifactProfile(
        artifact_schema=schema,
        media_type="application/json",
        byte_validation_profile=(
            "autotqft-exact-json@v1" if canonical_json else
            "duplicate-key-rejecting-json-bytes@v1"),
        identity_validation_profile=identity_profile,
        dependency_extraction_profile=(
            "fixed-category-v2-occurrences@v1" if rules else
            "no-dependencies@v1"),
        dependency_rules=rules,
        validator=validator,
        dependency_extractor=extractor)


def _matrix_spec_validator(expected_schema):
    def validate(raw):
        return MATRIX_PAIR.loads_matrix_presentation_artifact(
            raw, expected_schema)
    return validate


def _overlay_artifact_profiles(base_schemas):
    base_schemas = tuple(sorted(base_schemas))
    old_index_schemas = tuple(sorted(set(
        base_schemas + (CLOSURE.PROFILE_REGISTRY_SCHEMA,))))
    presentation_schemas = tuple(sorted(set(
        base_schemas + (MATRIX_SPEC_V2_SCHEMA, MATRIX_SPEC_V3_SCHEMA))))
    local_validity_schemas = tuple(sorted(set(
        base_schemas + (MATRIX_PAIR.REPLAY_SCHEMA,))))
    terminal_evidence_schemas = tuple(sorted(set(
        base_schemas + (
            CATEGORY_V2.MEMBERSHIP_SCHEMA,
            MATRIX_PAIR.PAIR_RESULT_SCHEMA,
            MATRIX_PAIR.REPLAY_SCHEMA,
        ))))
    nonterminal_support_schemas = tuple(sorted(set(
        base_schemas + (
            MATRIX_PAIR.PAIR_RESULT_SCHEMA,
            MATRIX_PAIR.REPLAY_SCHEMA,
        ))))

    return (
        _profile(
            CLOSURE.PROFILE_REGISTRY_SCHEMA, (),
            CLOSURE.loads_exact_profile_registry, lambda _document: (),
            "embedded-closed-artifact-profile-registry-content-address@v1"),
        _profile(
            CLOSURE.MANIFEST_SCHEMA, (
                ("embedded_closure_artifact", old_index_schemas),
                ("embedded_profile_registry", (
                    CLOSURE.PROFILE_REGISTRY_SCHEMA,)),
            ),
            CLOSURE.loads_exact_closure_manifest, _old_closure_occurrences,
            "embedded-closed-artifact-manifest-content-address@v1"),
        _profile(
            CATEGORY_V2.EVIDENCE_SCHEMA, (
                ("source_closure_artifact", old_index_schemas),
                ("source_closure_manifest", (CLOSURE.MANIFEST_SCHEMA,)),
            ),
            CATEGORY_V2.loads_evidence_manifest,
            CATEGORY_V2.artifact_occurrences,
            "category-v2-evidence-manifest-content-address@v1"),
        _profile(
            CATEGORY_V2.MEMBERSHIP_SCHEMA, (
                ("candidate_evidence_manifest", (
                    CATEGORY_V2.EVIDENCE_SCHEMA,)),
                ("candidate_membership_evidence", base_schemas),
                ("fusion_parent_membership", (
                    CATEGORY_V2.MEMBERSHIP_SCHEMA,)),
                ("independent_identity_replay", (
                    INDEPENDENT_C7.REPLAY_SCHEMA,)),
                ("presentation", base_schemas),
            ),
            CATEGORY_V2.loads_membership, CATEGORY_V2.artifact_occurrences,
            "category-v2-membership-content-address@v1"),
        _profile(
            CATEGORY_V2.PAIR_SCHEMA, (
                ("pair_nonterminal_support", nonterminal_support_schemas),
                ("pair_subject_local_validity", local_validity_schemas),
                ("pair_subject_membership", (
                    CATEGORY_V2.MEMBERSHIP_SCHEMA,)),
                ("pair_subject_presentation", presentation_schemas),
                ("pair_terminal_evidence", terminal_evidence_schemas),
            ),
            CATEGORY_V2.loads_pair_disposition,
            CATEGORY_V2.artifact_occurrences,
            "category-v2-pair-disposition-content-address@v1"),
        _profile(
            CATEGORY_V2.SCOPE_SCHEMA, (
                ("scope_member_local_validity", local_validity_schemas),
                ("scope_member_membership", (
                    CATEGORY_V2.MEMBERSHIP_SCHEMA,)),
                ("scope_member_presentation", presentation_schemas),
            ),
            CATEGORY_V2.loads_selected_scope,
            CATEGORY_V2.artifact_occurrences,
            "category-v2-selected-scope-content-address@v1"),
        _profile(
            CATEGORY_V2.PARTITION_SCHEMA, (
                ("pair_disposition", (CATEGORY_V2.PAIR_SCHEMA,)),
                ("selected_scope", (CATEGORY_V2.SCOPE_SCHEMA,)),
            ),
            CATEGORY_V2.loads_partition, CATEGORY_V2.artifact_occurrences,
            "category-v2-selected-partition-content-address@v1"),
        _profile(
            MATRIX_SPEC_V2_SCHEMA, (),
            _matrix_spec_validator(MATRIX_SPEC_V2_SCHEMA),
            lambda _document: (),
            "matrix-spec-v2-exact-byte-content-address@candidate-v1",
            canonical_json=False),
        _profile(
            MATRIX_SPEC_V3_SCHEMA, (),
            _matrix_spec_validator(MATRIX_SPEC_V3_SCHEMA),
            lambda _document: (),
            "matrix-spec-v3-exact-byte-content-address@candidate-v1",
            canonical_json=False),
        _profile(
            MATRIX_PAIR.PAIR_RESULT_SCHEMA, (),
            MATRIX_PAIR.loads_pair_result_artifact, lambda _document: (),
            "matrix-pair-result-exact-byte-content-address@candidate-v1",
            canonical_json=False),
        _profile(
            MATRIX_PAIR.REPLAY_SCHEMA, (),
            MATRIX_PAIR.loads_replay_receipt_artifact, lambda _document: (),
            "matrix-pair-replay-exact-byte-content-address@candidate-v1",
            canonical_json=False),
    )


@lru_cache(maxsize=1)
def _compiled_registry_pair():
    base = INDEPENDENT_C7.compile_independent_c7_profile_registry_candidate()
    base_profiles = tuple(
        base._profiles[schema] for schema in sorted(base._profiles))
    base_schemas = tuple(sorted(base._profiles))
    overlay = _overlay_artifact_profiles(base_schemas)
    if len(overlay) != OVERLAY_PROFILE_COUNT:
        raise CategoryV2ProfileRegistryRejected(
            "category-v2 overlay profile count changed")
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
        raise CategoryV2ProfileRegistryRejected(
            "category-v2 registry changed the immutable 70-profile base")
    expected = set(base_rows) | set(_CATEGORY_SCHEMAS) | set(
        _CONTROL_SCHEMAS) | set(_MATRIX_SCHEMAS)
    if (
            len(base_rows) != BASE_PROFILE_COUNT or
            len(combined_rows) != COMBINED_PROFILE_COUNT or
            set(combined_rows) != expected):
        raise CategoryV2ProfileRegistryRejected(
            "category-v2 combined profile universe changed")
    return base, registry


def _compile_unchecked():
    return _compiled_registry_pair()[1]


def compile_category_v2_profile_registry_candidate():
    registry = _compile_unchecked()
    if registry.document["registry_id"] != COMBINED_PROFILE_REGISTRY_ID:
        raise CategoryV2ProfileRegistryRejected(
            "category-v2 profile registry differs from its binding")
    return registry
