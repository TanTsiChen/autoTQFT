"""Direct exact compiler for the reviewed scalar/A1 85-profile registry.

The descriptor graph comes only from the persisted exact snapshot.  Each of
its 170 callback slots is materialized from one of fifteen fixed repository
modules and must reproduce the persisted callback-definition row exactly.
The only non-top-level callbacks are obtained from the two factories named by
that binding; the historical origin-support profile-registry compiler is not
invoked or imported.

This removes a historical compiler-composition path without changing a
descriptor, dependency rule, validator, or extractor.  It proves exact
definition binding and compiler-output equality, not independent callback
execution, transitive execution closure, artifact-occurrence closure, or any
scientific/release authority.
"""

from types import MappingProxyType

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import complete_envelope_cr1_bridge as ENVELOPE_BRIDGE
import scalar_a1_release_profile_callback_binding as CALLBACKS
import scalar_a1_release_profile_registry_snapshot as SNAPSHOT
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
AUTHORITY = "direct_exact_profile_compiler_no_scientific_or_release_authority"

_CR1_FACTORY_MODULE = "solver_verifier_cr1_adapter"
_CR1_FACTORY_QUALNAME = "compile_scalar_a1_profile_registry_candidate"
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


class ScalarA1ReleaseDirectProfileRegistryRejected(ValueError):
    """The direct 85-profile compiler failed closed."""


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
        raise ScalarA1ReleaseDirectProfileRegistryRejected(
            "factory-local callback universe changed")
    base = CR1.compile_scalar_a1_profile_registry_candidate()
    local = {}
    for schema, profile in base._profiles.items():
        for role in ("validator", "dependency_extractor"):
            key = (schema, role)
            if key in local_keys:
                local[key] = getattr(profile, role)
    if set(local) != local_keys:
        raise ScalarA1ReleaseDirectProfileRegistryRejected(
            "CR-1 factory did not materialize every bound local callback")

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
        raise ScalarA1ReleaseDirectProfileRegistryRejected(
            "factory-lambda callback universe changed")
    # Only the three closure-free lambda objects are consumed.  No descriptor
    # returned by this historical overlay helper participates in the direct
    # registry; every descriptor below comes from the exact snapshot.
    overlay = RELEASE_PROFILE._overlay_artifact_profiles(())
    overlay_by_schema = {}
    for profile in overlay:
        if profile.artifact_schema in overlay_by_schema:
            raise ScalarA1ReleaseDirectProfileRegistryRejected(
                "overlay callback factory repeated an artifact schema")
        overlay_by_schema[profile.artifact_schema] = profile
    lambdas = {}
    for key in lambda_keys:
        profile = overlay_by_schema.get(key[0])
        if profile is not None:
            lambdas[key] = profile.dependency_extractor
    if set(lambdas) != lambda_keys:
        raise ScalarA1ReleaseDirectProfileRegistryRejected(
            "overlay factory did not materialize every bound lambda")
    return {**local, **lambdas}


def _materialize_callbacks(binding_document):
    rows = binding_document["body"]["callbacks"]
    expected = {_callback_key(row): row for row in rows}
    if len(expected) != CALLBACK_COUNT:
        raise ScalarA1ReleaseDirectProfileRegistryRejected(
            "callback binding does not contain 170 unique slots")
    if {row["module"] for row in rows} != set(_CALLBACK_MODULES):
        raise ScalarA1ReleaseDirectProfileRegistryRejected(
            "callback definition module universe changed")
    factory = _factory_callbacks(expected)
    callbacks = {}
    source_rows = {}
    for key, row in sorted(expected.items()):
        if row["callable_kind"] == "top-level":
            if (
                    row["factory_qualname"] is not None or
                    row["name"] != row["qualname"]):
                raise ScalarA1ReleaseDirectProfileRegistryRejected(
                    "top-level callback binding is not directly addressable")
            function = getattr(
                _CALLBACK_MODULES[row["module"]], row["name"], None)
        else:
            function = factory.get(key)
        try:
            actual = CALLBACKS.callback_definition_row(
                key[0], key[1], function, source_rows)
        except (AttributeError, TypeError, ValueError) as exc:
            raise ScalarA1ReleaseDirectProfileRegistryRejected(
                "live callback could not be measured exactly") from exc
        if actual != row:
            raise ScalarA1ReleaseDirectProfileRegistryRejected(
                "live callback differs from its exact definition binding")
        callbacks[key] = function

    expected_sources = {
        row["logical_path"]: row
        for row in binding_document["body"]["callback_definition_sources"]}
    if source_rows != expected_sources:
        raise ScalarA1ReleaseDirectProfileRegistryRejected(
            "live callback source universe differs from its exact binding")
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


def compile_scalar_a1_release_profile_registry_direct_candidate():
    """Compile the exact 85-profile candidate without the legacy chain."""
    try:
        snapshot, _snapshot_raw = SNAPSHOT.load_registry()
        binding, _binding_raw = CALLBACKS.load_binding()
        if (
                binding["body"]["profile_registry_snapshot"]["registry_id"]
                != snapshot["registry_id"]):
            raise ScalarA1ReleaseDirectProfileRegistryRejected(
                "callback binding and descriptor snapshot disagree")
        callbacks = _materialize_callbacks(binding)
        profiles = tuple(
            _profile_from_snapshot(row, callbacks)
            for row in snapshot["body"]["profiles"])
        if len(profiles) != PROFILE_COUNT:
            raise ScalarA1ReleaseDirectProfileRegistryRejected(
                "descriptor snapshot changed its profile count")
        compiled = CLOSURE.compile_candidate_profile_registry(profiles)
    except ScalarA1ReleaseDirectProfileRegistryRejected:
        raise
    except (AttributeError, KeyError, TypeError, ValueError) as exc:
        raise ScalarA1ReleaseDirectProfileRegistryRejected(
            "direct profile compiler failed a fixed prerequisite") from exc
    if (
            compiled.document != snapshot or
            compiled.raw != CI.canonical_bytes(snapshot) or
            compiled.reference["artifact_id"] != REGISTRY_ID):
        raise ScalarA1ReleaseDirectProfileRegistryRejected(
            "direct compiler output differs from the exact snapshot")
    return compiled

