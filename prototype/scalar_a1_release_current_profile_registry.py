"""Flat-current scalar/A1 profile registries with exact provenance closure.

The frozen descriptor snapshot remains the exact 85-profile description of
the pre-migration scientific and record graph.  Its historical callback
binding stays tied to the source snapshot that created it and is not a
current-runtime prerequisite.  The flat-current CR-1 Runtime adds three typed
provenance artifacts and one corresponding Runtime dependency occurrence.  A
current terminal closure therefore has 88, not 85, profiles.

This module changes no mathematical, admission, membership, equivalence, or
release semantics.  It replaces the historical CR-1 base with the reviewed
33-profile flat-current base and recompiles the release-basis overlay against
the resulting 73-profile source universe.  Recompilation is required because
closure manifests and release routes may embed every source artifact: keeping
their historical 70-profile target sets would reject the three legitimate
flat-current provenance artifacts as mistyped.  Every returned registry
remains a no-authority candidate.
"""

from functools import lru_cache

import closed_artifact_closure as CLOSURE
import scalar_a1_release_profile_registry_snapshot as FROZEN_SNAPSHOT
import solver_verifier_category_v2_release_origin_support_candidate \
    as ORIGIN_SUPPORT
import solver_verifier_category_v2_release_origin_support_profile_registry \
    as FROZEN_SOURCE
import solver_verifier_category_v2_release_profile_registry as RELEASE_PROFILE
import solver_verifier_category_v2_release_qualification_candidate \
    as QUALIFICATION
import solver_verifier_cr1_adapter as CR1
import solver_verifier_cr1_c6_assurance as C6_ASSURANCE
import solver_verifier_cr1_candidate_admission as ADMISSION
import solver_verifier_cr1_category_membership as MEMBERSHIP
import solver_verifier_cr1_independent_c6_records as C6_RECORDS
import solver_verifier_cr1_independent_c7 as INDEPENDENT_C7
import solver_verifier_cr1_native_n_context as NATIVE
import solver_verifier_cr1_successor_compact as SUCCESSOR


CURRENT_CR1_PROFILE_COUNT = 33
CURRENT_SUCCESSOR_PROFILE_COUNT = 40
CURRENT_C6_PROFILE_COUNT = 50
CURRENT_C6_ASSURANCE_PROFILE_COUNT = 52
CURRENT_NATIVE_PROFILE_COUNT = 61
CURRENT_ADMISSION_PROFILE_COUNT = 65
CURRENT_MEMBERSHIP_PROFILE_COUNT = 69
CURRENT_INDEPENDENT_C7_PROFILE_COUNT = 73
CURRENT_RELEASE_BASIS_PROFILE_COUNT = 83
CURRENT_QUALIFICATION_PROFILE_COUNT = 86
CURRENT_ORIGIN_SUPPORT_PROFILE_COUNT = 88

CURRENT_SUCCESSOR_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "7b29c848541d65d02e5e2529605f4eb22db3c7184a8521dd0ad2b4146dfcd4e8")
CURRENT_C6_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "5d9fafbb901d7894da5d6f4a6b98f5b086d46151f53fd499594e80397a325c3b")
CURRENT_C6_ASSURANCE_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "5696d4f51e9c1979ebb0c8f51ab37aa39e2873a88b127dac4fbb2ac3653ab166")
CURRENT_NATIVE_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "09d1815c4ac0660322b6ffa1a74392c465270bbcd9ad708bf3f5305e5d462d7d")
CURRENT_ADMISSION_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "b1b222cce3d7114367742a2f307b46cc91914aec0b316077caf12761c33a2c37")
CURRENT_MEMBERSHIP_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "f5fd72404977792dd2938f790db9a7870fc390b4302fc5c9f24109a71e9792fb")
CURRENT_INDEPENDENT_C7_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "675ff06abf4fdb5db13b11be09734671c3e5852e9b69427014295d6d793e671e")
CURRENT_RELEASE_BASIS_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "46834b2003000a6b52dd479238a3e5748dad1cddd2bb79e669a816718cd15b49")
CURRENT_QUALIFICATION_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "862ddd98eee2e5bc3a7883d5ed453775025a606c8acb2080d68d110d47be6c43")
CURRENT_ORIGIN_SUPPORT_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "1bf070c0684082a4232e29f7f4299920a2a11925bb6e4cb3d78b78cf3a7adde6")

AUTHORITY = (
    "flat_current_profile_projection_no_scientific_or_release_authority")

_QUALIFICATION_SCHEMAS = frozenset({
    QUALIFICATION.QUALIFICATION_RUNTIME_SCHEMA,
    QUALIFICATION.PAIR_QUALIFICATION_SCHEMA,
    QUALIFICATION.PARTITION_QUALIFICATION_SCHEMA,
})
_ORIGIN_SUPPORT_SCHEMAS = frozenset({
    ORIGIN_SUPPORT.ORIGIN_SUPPORT_SCHEMA,
    ORIGIN_SUPPORT.PARTITION_ORIGIN_SUPPORT_SCHEMA,
})
_CURRENT_PROVENANCE_SCHEMAS = frozenset({
    "identity-domain-registry@v1",
    "atlas-subject-artifact-current-registry@v1-candidate",
    "atlas-validator-component-current-registry@v1-candidate",
})
_CURRENT_RELEASE_RETARGETED_SCHEMAS = frozenset({
    CLOSURE.MANIFEST_SCHEMA,
    RELEASE_PROFILE.RELEASE.ROUTE_SCHEMA,
})
_CURRENT_RELEASE_EXPANDED_ROLES = {
    CLOSURE.MANIFEST_SCHEMA: frozenset({"embedded_closure_artifact"}),
    RELEASE_PROFILE.RELEASE.ROUTE_SCHEMA: frozenset({
        "additional_release_artifact",
        "route_role_artifact",
        "source_closure_artifact",
    }),
}


class ScalarA1ReleaseCurrentProfileRegistryRejected(ValueError):
    """The current profile successor differs from its reviewed delta."""


def _rows(registry):
    return {
        row["artifact_schema"]: row
        for row in registry.document["body"]["profiles"]
    }


def _schemas(profiles):
    return frozenset(profile.artifact_schema for profile in profiles)


def _compile_projection(full, schemas, expected_count, label):
    if len(schemas) != expected_count or not schemas.issubset(full._profiles):
        raise ScalarA1ReleaseCurrentProfileRegistryRejected(
            label + " profile universe changed")
    registry = CLOSURE.compile_candidate_profile_registry(tuple(
        full._profiles[schema] for schema in sorted(schemas)))
    if (
            len(registry.document["body"]["profiles"]) != expected_count or
            set(_rows(registry)) != set(schemas)):
        raise ScalarA1ReleaseCurrentProfileRegistryRejected(
            label + " projection was not exact")
    return registry


def _assert_exact_rule_target_extension(old_row, new_row, expanded_roles):
    """Require a descriptor delta to be only the named target extensions."""
    old_without_rules = {
        key: value for key, value in old_row.items()
        if key != "dependency_rules"}
    new_without_rules = {
        key: value for key, value in new_row.items()
        if key != "dependency_rules"}
    if old_without_rules != new_without_rules:
        raise ScalarA1ReleaseCurrentProfileRegistryRejected(
            "current release retargeting changed a non-rule descriptor")
    old_rules = {rule["role"]: rule for rule in old_row["dependency_rules"]}
    new_rules = {rule["role"]: rule for rule in new_row["dependency_rules"]}
    if set(old_rules) != set(new_rules):
        raise ScalarA1ReleaseCurrentProfileRegistryRejected(
            "current release retargeting changed a dependency-role universe")
    for role in old_rules:
        old_targets = set(old_rules[role]["target_artifact_schemas"])
        new_targets = set(new_rules[role]["target_artifact_schemas"])
        expected_targets = (
            old_targets | _CURRENT_PROVENANCE_SCHEMAS
            if role in expanded_roles else old_targets)
        if new_targets != expected_targets:
            raise ScalarA1ReleaseCurrentProfileRegistryRejected(
                "current release retargeting changed more than the exact "
                "provenance target extension")


@lru_cache(maxsize=1)
def _compiled_current_pair():
    frozen = (
        FROZEN_SOURCE.
        compile_category_v2_release_origin_support_profile_registry_candidate())
    frozen_snapshot, _frozen_snapshot_raw = FROZEN_SNAPSHOT.load_registry()
    if frozen.document != frozen_snapshot:
        raise ScalarA1ReleaseCurrentProfileRegistryRejected(
            "live 85-profile descriptor compiler differs from its frozen "
            "snapshot")
    historical_cr1 = CR1.compile_scalar_a1_profile_registry_candidate()
    current_cr1 = CR1.compile_scalar_a1_profile_registry_current_candidate()
    frozen_rows = _rows(frozen)
    historical_rows = _rows(historical_cr1)
    current_rows = _rows(current_cr1)

    historical_schemas = frozenset(historical_rows)
    current_schemas = frozenset(current_rows)
    provenance_schemas = current_schemas - historical_schemas
    if (
            len(frozen_rows) != FROZEN_SOURCE.COMBINED_PROFILE_COUNT or
            historical_schemas !=
                frozenset(CR1.FIXED_SCALAR_A1_PROFILE_SCHEMAS) or
            len(current_rows) != CURRENT_CR1_PROFILE_COUNT or
            provenance_schemas != _CURRENT_PROVENANCE_SCHEMAS or
            historical_schemas - current_schemas or
            not historical_schemas.issubset(frozen_rows)):
        raise ScalarA1ReleaseCurrentProfileRegistryRejected(
            "flat-current CR-1 profile boundary changed")

    changed_common = {
        schema for schema in historical_schemas
        if historical_rows[schema] != current_rows[schema]
    }
    if changed_common != {CR1.CR1_RUNTIME_SCHEMA}:
        raise ScalarA1ReleaseCurrentProfileRegistryRejected(
            "current CR-1 changed a non-Runtime descriptor")
    old_runtime = historical_rows[CR1.CR1_RUNTIME_SCHEMA]
    new_runtime = current_rows[CR1.CR1_RUNTIME_SCHEMA]
    old_rules = old_runtime["dependency_rules"]
    new_rules = new_runtime["dependency_rules"]
    expected_rule = {
        "role": "runtime_component_registry_snapshot",
        "target_artifact_schemas": [
            "atlas-validator-component-current-registry@v1-candidate"],
    }
    if (
            {key: value for key, value in old_runtime.items()
             if key != "dependency_rules"} !=
                {key: value for key, value in new_runtime.items()
                 if key != "dependency_rules"} or
            [rule for rule in new_rules if rule not in old_rules] !=
                [expected_rule] or
            [rule for rule in old_rules if rule not in new_rules]):
        raise ScalarA1ReleaseCurrentProfileRegistryRejected(
            "current CR-1 Runtime descriptor has more than the typed "
            "provenance extension")

    historical_independent = (
        INDEPENDENT_C7.compile_independent_c7_profile_registry_candidate())
    current_independent_schemas = (
        frozenset(historical_independent._profiles) | provenance_schemas)
    current_release_overlay = RELEASE_PROFILE._overlay_artifact_profiles(
        current_independent_schemas)
    current_release_profiles = {
        profile.artifact_schema: profile
        for profile in current_release_overlay}
    if (
            len(current_release_profiles) !=
                RELEASE_PROFILE.OVERLAY_PROFILE_COUNT or
            set(current_release_profiles) != {
                schema for schema in frozen_rows
                if schema in current_release_profiles}):
        raise ScalarA1ReleaseCurrentProfileRegistryRejected(
            "current release-basis overlay changed its profile universe")

    profiles = {
        schema: profile for schema, profile in frozen._profiles.items()
        if schema not in historical_schemas and
        schema not in current_release_profiles
    }
    profiles.update(current_cr1._profiles)
    profiles.update(current_release_profiles)
    if (
            len(profiles) != CURRENT_ORIGIN_SUPPORT_PROFILE_COUNT or
            set(profiles) !=
                (set(frozen_rows) | set(provenance_schemas))):
        raise ScalarA1ReleaseCurrentProfileRegistryRejected(
            "current terminal is not the exact frozen graph plus three "
            "provenance profiles")
    full = CLOSURE.compile_candidate_profile_registry(tuple(
        profiles[schema] for schema in sorted(profiles)))
    full_rows = _rows(full)
    changed_frozen = {
        schema for schema, row in frozen_rows.items()
        if full_rows[schema] != row}
    expected_changed = {
        CR1.CR1_RUNTIME_SCHEMA,
        *_CURRENT_RELEASE_RETARGETED_SCHEMAS,
    }
    if changed_frozen != expected_changed:
        raise ScalarA1ReleaseCurrentProfileRegistryRejected(
            "current terminal changed outside the exact Runtime and release "
            "target-set extensions")
    for schema in _CURRENT_RELEASE_RETARGETED_SCHEMAS:
        _assert_exact_rule_target_extension(
            frozen_rows[schema], full_rows[schema],
            _CURRENT_RELEASE_EXPANDED_ROLES[schema])
    return current_cr1, full


def _stage_schema_sets():
    current_cr1, full = _compiled_current_pair()
    cr1 = frozenset(current_cr1._profiles)
    successor = cr1 | frozenset(SUCCESSOR.OVERLAY_PROFILE_SCHEMAS)
    c6 = successor | frozenset(C6_RECORDS.PROFILE_SCHEMAS)
    assurance = c6 | _schemas(C6_ASSURANCE.overlay_artifact_profiles())
    native = assurance | _schemas(NATIVE.overlay_artifact_profiles())
    admission = native | _schemas(ADMISSION.overlay_artifact_profiles())
    membership = admission | _schemas(MEMBERSHIP.overlay_artifact_profiles())
    independent = membership | _schemas(
        INDEPENDENT_C7.overlay_artifact_profiles())
    terminal = frozenset(full._profiles)
    qualification = terminal - _ORIGIN_SUPPORT_SCHEMAS
    release = qualification - _QUALIFICATION_SCHEMAS
    return {
        "cr1": cr1,
        "successor": successor,
        "c6": c6,
        "assurance": assurance,
        "native": native,
        "admission": admission,
        "membership": membership,
        "independent_c7": independent,
        "release_basis": release,
        "qualification": qualification,
        "origin_support": terminal,
    }


def _projection(name, count, expected_registry_id):
    _current_cr1, full = _compiled_current_pair()
    registry = _compile_projection(
        full, _stage_schema_sets()[name], count,
        "flat-current " + name.replace("_", " "))
    if registry.document["registry_id"] != expected_registry_id:
        raise ScalarA1ReleaseCurrentProfileRegistryRejected(
            "flat-current " + name.replace("_", " ") +
            " registry differs from its exact binding")
    return registry


def compile_current_successor_profile_registry_candidate():
    return _projection(
        "successor", CURRENT_SUCCESSOR_PROFILE_COUNT,
        CURRENT_SUCCESSOR_REGISTRY_ID)


def compile_current_c6_profile_registry_candidate():
    return _projection(
        "c6", CURRENT_C6_PROFILE_COUNT, CURRENT_C6_REGISTRY_ID)


def compile_current_c6_assurance_profile_registry_candidate():
    return _projection(
        "assurance", CURRENT_C6_ASSURANCE_PROFILE_COUNT,
        CURRENT_C6_ASSURANCE_REGISTRY_ID)


def compile_current_native_profile_registry_candidate():
    return _projection(
        "native", CURRENT_NATIVE_PROFILE_COUNT, CURRENT_NATIVE_REGISTRY_ID)


def compile_current_admission_profile_registry_candidate():
    return _projection(
        "admission", CURRENT_ADMISSION_PROFILE_COUNT,
        CURRENT_ADMISSION_REGISTRY_ID)


def compile_current_membership_profile_registry_candidate():
    return _projection(
        "membership", CURRENT_MEMBERSHIP_PROFILE_COUNT,
        CURRENT_MEMBERSHIP_REGISTRY_ID)


def compile_current_independent_c7_profile_registry_candidate():
    return _projection(
        "independent_c7", CURRENT_INDEPENDENT_C7_PROFILE_COUNT,
        CURRENT_INDEPENDENT_C7_REGISTRY_ID)


def compile_current_release_basis_profile_registry_candidate():
    return _projection(
        "release_basis", CURRENT_RELEASE_BASIS_PROFILE_COUNT,
        CURRENT_RELEASE_BASIS_REGISTRY_ID)


def compile_current_qualification_profile_registry_candidate():
    return _projection(
        "qualification", CURRENT_QUALIFICATION_PROFILE_COUNT,
        CURRENT_QUALIFICATION_REGISTRY_ID)


def compile_current_origin_support_profile_registry_candidate():
    return _projection(
        "origin_support", CURRENT_ORIGIN_SUPPORT_PROFILE_COUNT,
        CURRENT_ORIGIN_SUPPORT_REGISTRY_ID)
