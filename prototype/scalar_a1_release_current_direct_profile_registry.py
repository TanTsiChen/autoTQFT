"""Direct exact compiler for the flat-current scalar/A1 88-profile graph.

Descriptors come only from the persisted current snapshot.  All 176 callback
slots must reproduce the separate current callback-definition binding before
the registry is compiled.  The historical 85-profile snapshot and callback
binding remain independent frozen evidence and are not loaded by this
compiler.
"""

from types import MappingProxyType

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import complete_envelope_cr1_bridge as ENVELOPE_BRIDGE
import scalar_a1_release_current_profile_callback_binding as CALLBACKS
import scalar_a1_release_current_profile_registry_snapshot as SNAPSHOT
import solver_verifier_category_v2_release_candidate as RELEASE
import solver_verifier_category_v2_release_origin_support_candidate as SUPPORT
import solver_verifier_category_v2_release_profile_registry as RELEASE_PROFILE
import solver_verifier_category_v2_release_qualification_candidate as QUAL
import solver_verifier_category_v2_release_qualification_runtime_record \
    as QUAL_RUNTIME
import solver_verifier_cr1_adapter as CR1
import solver_verifier_cr1_c6_assurance as C6_ASSURANCE
import solver_verifier_cr1_candidate_admission as ADMISSION
import solver_verifier_cr1_category_membership as MEMBERSHIP
import solver_verifier_cr1_independent_c6_records as C6_RECORDS
import solver_verifier_cr1_independent_c7 as C7
import solver_verifier_cr1_native_n_context as NATIVE_N
import solver_verifier_cr1_successor_compact as COMPACT


PROFILE_COUNT = SNAPSHOT.PROFILE_COUNT
CALLBACK_COUNT = CALLBACKS.CALLBACK_COUNT
REGISTRY_ID = SNAPSHOT.REGISTRY_ID
AUTHORITY = (
    "direct_exact_flat_current_profile_compiler_no_scientific_or_release_"
    "authority")

_CR1_FACTORY_MODULE = "solver_verifier_cr1_adapter"
_CR1_FACTORY_QUALNAME = "_compile_scalar_a1_profile_registry_candidate"
_OVERLAY_FACTORY_MODULE = (
    "solver_verifier_category_v2_release_profile_registry")
_OVERLAY_FACTORY_QUALNAME = "_overlay_artifact_profiles"

_CALLBACK_MODULES = MappingProxyType({
    "closed_artifact_closure": CLOSURE,
    "complete_envelope_cr1_bridge": ENVELOPE_BRIDGE,
    "solver_verifier_category_v2_release_candidate": RELEASE,
    "solver_verifier_category_v2_release_origin_support_candidate": SUPPORT,
    "solver_verifier_category_v2_release_profile_registry": RELEASE_PROFILE,
    "solver_verifier_category_v2_release_qualification_candidate": QUAL,
    "solver_verifier_category_v2_release_qualification_runtime_record":
        QUAL_RUNTIME,
    "solver_verifier_cr1_adapter": CR1,
    "solver_verifier_cr1_c6_assurance": C6_ASSURANCE,
    "solver_verifier_cr1_candidate_admission": ADMISSION,
    "solver_verifier_cr1_category_membership": MEMBERSHIP,
    "solver_verifier_cr1_independent_c6_records": C6_RECORDS,
    "solver_verifier_cr1_independent_c7": C7,
    "solver_verifier_cr1_native_n_context": NATIVE_N,
    "solver_verifier_cr1_successor_compact": COMPACT,
})

_CURRENT_PROVENANCE_SCHEMAS = frozenset({
    "identity-domain-registry@v1",
    "atlas-subject-artifact-current-registry@v1-candidate",
    "atlas-validator-component-current-registry@v1-candidate",
})
_QUALIFICATION_SCHEMAS = frozenset({
    QUAL.QUALIFICATION_RUNTIME_SCHEMA,
    QUAL.PAIR_QUALIFICATION_SCHEMA,
    QUAL.PARTITION_QUALIFICATION_SCHEMA,
})
_ORIGIN_SUPPORT_SCHEMAS = frozenset({
    SUPPORT.ORIGIN_SUPPORT_SCHEMA,
    SUPPORT.PARTITION_ORIGIN_SUPPORT_SCHEMA,
})
_STAGE_BINDINGS = {
    "successor": (
        40,
        "closed-artifact-profile-registry-sha256-"
        "7b29c848541d65d02e5e2529605f4eb22db3c7184a8521dd0ad2b4146dfcd4e8"),
    "c6": (
        50,
        "closed-artifact-profile-registry-sha256-"
        "5d9fafbb901d7894da5d6f4a6b98f5b086d46151f53fd499594e80397a325c3b"),
    "assurance": (
        52,
        "closed-artifact-profile-registry-sha256-"
        "5696d4f51e9c1979ebb0c8f51ab37aa39e2873a88b127dac4fbb2ac3653ab166"),
    "native": (
        61,
        "closed-artifact-profile-registry-sha256-"
        "09d1815c4ac0660322b6ffa1a74392c465270bbcd9ad708bf3f5305e5d462d7d"),
    "admission": (
        65,
        "closed-artifact-profile-registry-sha256-"
        "b1b222cce3d7114367742a2f307b46cc91914aec0b316077caf12761c33a2c37"),
    "membership": (
        69,
        "closed-artifact-profile-registry-sha256-"
        "f5fd72404977792dd2938f790db9a7870fc390b4302fc5c9f24109a71e9792fb"),
    "independent_c7": (
        73,
        "closed-artifact-profile-registry-sha256-"
        "675ff06abf4fdb5db13b11be09734671c3e5852e9b69427014295d6d793e671e"),
    "release_basis": (
        83,
        "closed-artifact-profile-registry-sha256-"
        "46834b2003000a6b52dd479238a3e5748dad1cddd2bb79e669a816718cd15b49"),
    "qualification": (
        86,
        "closed-artifact-profile-registry-sha256-"
        "862ddd98eee2e5bc3a7883d5ed453775025a606c8acb2080d68d110d47be6c43"),
    "origin_support": (PROFILE_COUNT, REGISTRY_ID),
}


class ScalarA1ReleaseCurrentDirectProfileRegistryRejected(ValueError):
    """The direct current profile compiler failed closed."""


def _callback_key(row):
    return row["artifact_schema"], row["callback_role"]


def _factory_callbacks(expected_rows):
    local_keys = {
        key for key, row in expected_rows.items()
        if row["callable_kind"] == "factory-local"}
    if (
            not local_keys or
            any(
                expected_rows[key]["module"] != _CR1_FACTORY_MODULE or
                expected_rows[key]["factory_qualname"] !=
                    _CR1_FACTORY_QUALNAME
                for key in local_keys)):
        raise ScalarA1ReleaseCurrentDirectProfileRegistryRejected(
            "current factory-local callback universe changed")
    base = CR1.compile_scalar_a1_profile_registry_current_candidate()
    local = {}
    for schema, profile in base._profiles.items():
        for role in ("validator", "dependency_extractor"):
            key = (schema, role)
            if key in local_keys:
                local[key] = getattr(profile, role)
    if set(local) != local_keys:
        raise ScalarA1ReleaseCurrentDirectProfileRegistryRejected(
            "current CR-1 factory omitted a bound local callback")

    lambda_keys = {
        key for key, row in expected_rows.items()
        if row["callable_kind"] == "factory-lambda"}
    if (
            not lambda_keys or
            any(
                expected_rows[key]["module"] != _OVERLAY_FACTORY_MODULE or
                expected_rows[key]["factory_qualname"] !=
                    _OVERLAY_FACTORY_QUALNAME or
                key[1] != "dependency_extractor"
                for key in lambda_keys)):
        raise ScalarA1ReleaseCurrentDirectProfileRegistryRejected(
            "current factory-lambda callback universe changed")
    overlay = RELEASE_PROFILE._overlay_artifact_profiles(())
    overlay_by_schema = {}
    for profile in overlay:
        if profile.artifact_schema in overlay_by_schema:
            raise ScalarA1ReleaseCurrentDirectProfileRegistryRejected(
                "current overlay factory repeated an artifact schema")
        overlay_by_schema[profile.artifact_schema] = profile
    lambdas = {}
    for key in lambda_keys:
        profile = overlay_by_schema.get(key[0])
        if profile is not None:
            lambdas[key] = profile.dependency_extractor
    if set(lambdas) != lambda_keys:
        raise ScalarA1ReleaseCurrentDirectProfileRegistryRejected(
            "current overlay factory omitted a bound lambda")
    return {**local, **lambdas}


def _materialize_callbacks(binding_document):
    rows = binding_document["body"]["callbacks"]
    expected = {_callback_key(row): row for row in rows}
    if len(expected) != CALLBACK_COUNT:
        raise ScalarA1ReleaseCurrentDirectProfileRegistryRejected(
            "current callback binding does not contain 176 unique slots")
    if {row["module"] for row in rows} != set(_CALLBACK_MODULES):
        raise ScalarA1ReleaseCurrentDirectProfileRegistryRejected(
            "current callback definition module universe changed")
    factory = _factory_callbacks(expected)
    callbacks = {}
    source_rows = {}
    for key, row in sorted(expected.items()):
        if row["callable_kind"] == "top-level":
            if (
                    row["factory_qualname"] is not None or
                    row["name"] != row["qualname"]):
                raise ScalarA1ReleaseCurrentDirectProfileRegistryRejected(
                    "current top-level callback is not directly addressable")
            function = getattr(
                _CALLBACK_MODULES[row["module"]], row["name"], None)
        else:
            function = factory.get(key)
        try:
            actual = CALLBACKS.callback_definition_row(
                key[0], key[1], function, source_rows)
        except (AttributeError, TypeError, ValueError) as exc:
            raise ScalarA1ReleaseCurrentDirectProfileRegistryRejected(
                "current live callback could not be measured") from exc
        if actual != row:
            raise ScalarA1ReleaseCurrentDirectProfileRegistryRejected(
                "current live callback differs from its exact binding")
        callbacks[key] = function
    expected_sources = {
        row["logical_path"]: row
        for row in binding_document["body"]["callback_definition_sources"]}
    if source_rows != expected_sources:
        raise ScalarA1ReleaseCurrentDirectProfileRegistryRejected(
            "current live callback source universe differs from its binding")
    return callbacks


def _profile_from_snapshot(row, callbacks):
    schema = row["artifact_schema"]
    return CLOSURE.ArtifactProfile(
        artifact_schema=schema,
        media_type=row["media_type"],
        byte_validation_profile=row["byte_validation_profile"],
        identity_validation_profile=row["identity_validation_profile"],
        dependency_extraction_profile=row["dependency_extraction_profile"],
        dependency_rules=tuple(
            (rule["role"], tuple(rule["target_artifact_schemas"]))
            for rule in row["dependency_rules"]),
        validator=callbacks[(schema, "validator")],
        dependency_extractor=callbacks[(schema, "dependency_extractor")])


def compile_scalar_a1_release_current_profile_registry_direct_candidate():
    """Compile the exact current 88-profile candidate from persisted roots."""
    try:
        snapshot, _snapshot_raw = SNAPSHOT.load_registry()
        binding, _binding_raw = CALLBACKS.load_binding()
        if (
                binding["body"]["profile_registry_snapshot"]["registry_id"]
                != snapshot["registry_id"]):
            raise ScalarA1ReleaseCurrentDirectProfileRegistryRejected(
                "current callback binding and descriptor snapshot disagree")
        callbacks = _materialize_callbacks(binding)
        profiles = tuple(
            _profile_from_snapshot(row, callbacks)
            for row in snapshot["body"]["profiles"])
        if len(profiles) != PROFILE_COUNT:
            raise ScalarA1ReleaseCurrentDirectProfileRegistryRejected(
                "current descriptor snapshot changed its profile count")
        compiled = CLOSURE.compile_candidate_profile_registry(profiles)
    except ScalarA1ReleaseCurrentDirectProfileRegistryRejected:
        raise
    except (AttributeError, KeyError, TypeError, ValueError) as exc:
        raise ScalarA1ReleaseCurrentDirectProfileRegistryRejected(
            "direct current profile compiler failed a prerequisite") from exc
    if (
            compiled.document != snapshot or
            compiled.raw != CI.canonical_bytes(snapshot) or
            compiled.reference["artifact_id"] != REGISTRY_ID):
        raise ScalarA1ReleaseCurrentDirectProfileRegistryRejected(
            "direct current compiler output differs from its snapshot")
    return compiled


def _schema_sets(full):
    cr1 = frozenset(CR1.FIXED_SCALAR_A1_PROFILE_SCHEMAS) | (
        _CURRENT_PROVENANCE_SCHEMAS)
    successor = cr1 | frozenset(COMPACT.OVERLAY_PROFILE_SCHEMAS)
    c6 = successor | frozenset(C6_RECORDS.PROFILE_SCHEMAS)
    assurance = c6 | frozenset(
        profile.artifact_schema
        for profile in C6_ASSURANCE.overlay_artifact_profiles())
    native = assurance | frozenset(
        profile.artifact_schema
        for profile in NATIVE_N.overlay_artifact_profiles())
    admission = native | frozenset(
        profile.artifact_schema
        for profile in ADMISSION.overlay_artifact_profiles())
    membership = admission | frozenset(
        profile.artifact_schema
        for profile in MEMBERSHIP.overlay_artifact_profiles())
    independent = membership | frozenset(
        profile.artifact_schema for profile in C7.overlay_artifact_profiles())
    terminal = frozenset(full._profiles)
    qualification = terminal - _ORIGIN_SUPPORT_SCHEMAS
    release = qualification - _QUALIFICATION_SCHEMAS
    return {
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


def _compile_stage(name):
    full = compile_scalar_a1_release_current_profile_registry_direct_candidate()
    schemas = _schema_sets(full)[name]
    expected_count, expected_id = _STAGE_BINDINGS[name]
    if len(schemas) != expected_count or not schemas.issubset(full._profiles):
        raise ScalarA1ReleaseCurrentDirectProfileRegistryRejected(
            "direct current " + name + " profile universe changed")
    compiled = CLOSURE.compile_candidate_profile_registry(tuple(
        full._profiles[schema] for schema in sorted(schemas)))
    if (
            len(compiled.document["body"]["profiles"]) != expected_count or
            compiled.document["registry_id"] != expected_id):
        raise ScalarA1ReleaseCurrentDirectProfileRegistryRejected(
            "direct current " + name + " projection changed identity")
    return compiled


def compile_current_successor_profile_registry_candidate():
    return _compile_stage("successor")


def compile_current_c6_profile_registry_candidate():
    return _compile_stage("c6")


def compile_current_c6_assurance_profile_registry_candidate():
    return _compile_stage("assurance")


def compile_current_native_profile_registry_candidate():
    return _compile_stage("native")


def compile_current_admission_profile_registry_candidate():
    return _compile_stage("admission")


def compile_current_membership_profile_registry_candidate():
    return _compile_stage("membership")


def compile_current_independent_c7_profile_registry_candidate():
    return _compile_stage("independent_c7")


def compile_current_release_basis_profile_registry_candidate():
    return _compile_stage("release_basis")


def compile_current_qualification_profile_registry_candidate():
    return _compile_stage("qualification")


def compile_current_origin_support_profile_registry_candidate():
    return _compile_stage("origin_support")
