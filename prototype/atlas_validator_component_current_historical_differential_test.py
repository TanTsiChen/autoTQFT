"""G4 semantic differential against the exact frozen effective-v25 artifact.

The complete predecessor compiler was replayed before the current source
switch and its fixed output bytes were recorded.  Once retained consumers move
to the flat interface, replaying that compiler against changed live sources is
neither a valid historical reconstruction nor a compatibility obligation.
This test instead binds the exact frozen v25 artifact, proves that every
scientific descriptor/scope survives, and independently checks each current
dependency digest against live source bytes.
"""

import hashlib
import os

import atlas_validator_component_current_candidate as CURRENT
import canonical_identity as CI


HISTORICAL_NAME = "atlas_validator_component_effective_v25_candidate.json"
HISTORICAL_RAW_SHA256 = (
    "cd1b9c7140dd439d3ebdc578c2a601d10879ada47eab6607c24657d27aee2125")
EXACT_FIELDS = (
    "required_roles", "scoped_implementation_count", "scope_count",
    "open_roles", "global_role_completion_claimed", "activation_blockers",
    "deferred_requirements", "open_requirements",
)
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CR1_PROFILE_KEY = (
    "atlas_profile_registry_validator", ("closed_artifact_scalar_a1",))
CR1_CURRENT_DEPENDENCIES = {
    "prototype/atlas_subject_artifact_current_candidate.py",
    "prototype/atlas_subject_artifact_current_candidate.json",
    "prototype/identity_domain_registry_current_candidate.py",
    "prototype/identity_domain_registry_current_candidate.json",
    "prototype/jl/scientific_exact_verifier_progress.jl",
}
CURRENT_PROFILE_COMPONENTS = {
    "closed_artifact_scalar_a1_receipt_backed_successor":
        "compile_current_successor_profile_registry_candidate",
    "closed_artifact_scalar_a1_receipt_backed_independent_c6":
        "compile_current_c6_profile_registry_candidate",
    "closed_artifact_scalar_a1_c6_assurance":
        "compile_current_c6_assurance_profile_registry_candidate",
    "closed_artifact_scalar_a1_native_n_context_claim_validation":
        "compile_current_native_profile_registry_candidate",
    "closed_artifact_scalar_a1_candidate_admission":
        "compile_current_admission_profile_registry_candidate",
    "closed_artifact_scalar_a1_category_identity_membership":
        "compile_current_membership_profile_registry_candidate",
    "closed_artifact_scalar_a1_independent_c7_category_identity":
        "compile_current_independent_c7_profile_registry_candidate",
}
CURRENT_PROFILE_REQUIRED_DATA = {
    "prototype/identity_domain_registry_current_candidate.json",
    "prototype/atlas_subject_artifact_current_candidate.json",
    "prototype/scalar_a1_release_current_profile_registry_v1_candidate.json",
    "prototype/scalar_a1_release_current_profile_callback_binding_v1_"
    "candidate.json",
    "prototype/schemas/"
    "scalar_a1_release_current_profile_callback_binding_v1_candidate."
    "schema.json",
}
SCALAR_ORBIT_DRIVERS = {
    "prototype/jl/atlas_f_scalar_subject_driver.jl",
    "prototype/jl/atlas_r_scalar_subject_driver.jl",
    "prototype/jl/atlas_fr_receipt_backed_subject_driver.jl",
}
SCALAR_ORBIT_SHARED = "prototype/jl/src/ScalarOrbitIdentity.jl"
VERIFIER_PROGRESS_INCLUDE = (
    b'include(joinpath(@__DIR__, "scientific_exact_verifier_progress.jl"))')
VERIFIER_PROGRESS_SHARED = (
    "prototype/jl/scientific_exact_verifier_progress.jl")


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _historical_document():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        HISTORICAL_NAME)
    with open(path, "rb") as handle:
        raw = handle.read()
    assert hashlib.sha256(raw).hexdigest() == HISTORICAL_RAW_SHA256
    document = CI.loads_exact_json(raw.decode("utf-8"))
    assert raw == CI.canonical_bytes(document) + b"\n"
    return document


def _component_semantics(component):
    result = _copy_exact(component)
    del result["dependency_sha256"]
    return result


def _implementation_semantic_key(row):
    return CI.canonical_bytes({
        "source_registry": row["source_registry"],
        "component": _component_semantics(row["component"]),
    })


def _implementation_selection_key(row):
    component = row["component"]
    return component["role"], tuple(component["supported_scopes"])


def _assert_current_cr1_extension(old, new):
    assert old["source_registry"] == new["source_registry"]
    old_component = old["component"]
    new_component = new["component"]
    unchanged = {
        "call_signature", "component_profile", "role", "supported_scopes",
        "unsupported_scope_semantics",
    }
    assert {field: old_component[field] for field in unchanged} == {
        field: new_component[field] for field in unchanged}
    assert new_component["entrypoint"] == {
        "module": "solver_verifier_cr1_adapter",
        "callable": "compile_scalar_a1_profile_registry_current_candidate",
    }
    assert old_component["entrypoint"] == {
        "module": "solver_verifier_cr1_adapter",
        "callable": "compile_scalar_a1_profile_registry_candidate",
    }
    assert set(new_component["dependency_paths"]) == (
        set(old_component["dependency_paths"]) | CR1_CURRENT_DEPENDENCIES)
    assert new_component["dependency_paths"] == sorted(
        new_component["dependency_paths"])
    assert new_component["implementation_status"] == (
        "flat_current_scalar_a1_cr1_profile_component_candidate_not_released")
    assert new_component["semantic_contract"] == (
        "fixed-33-schema-scalar-category-a1-complete-envelope-and-typed-flat-"
        "current-provenance-profile-role-target-universe-with-exact-byte-"
        "validation-and-dependency-extraction@v1")


def _assert_current_profile_projection(old, new, callable_name, expected_paths):
    assert old["source_registry"] == new["source_registry"]
    old_component = old["component"]
    new_component = new["component"]
    unchanged = {
        "call_signature", "component_profile", "role", "supported_scopes",
        "unsupported_scope_semantics",
    }
    assert {field: old_component[field] for field in unchanged} == {
        field: new_component[field] for field in unchanged}
    assert new_component["entrypoint"] == {
        "module": "scalar_a1_release_current_direct_profile_registry",
        "callable": callable_name,
    }
    assert new_component["implementation_status"] == (
        "flat_current_scalar_a1_additive_profile_projection_candidate_"
        "not_released")
    assert new_component["semantic_contract"] == (
        "persisted-exact-88-profile-current-snapshot-and-176-callback-"
        "binding-with-frozen-mathematical-record-prefix-plus-three-typed-"
        "provenance-profiles@v1")
    assert new_component["dependency_paths"] == sorted(expected_paths)
    assert CURRENT_PROFILE_REQUIRED_DATA <= expected_paths


def _unscoped_semantic_key(row):
    return CI.canonical_bytes({
        "role": row["role"],
        "source_registry": row["source_registry"],
        "component": _component_semantics(row["component"]),
    })


def _source_digest(paths, cache):
    rows = []
    root = os.path.realpath(REPO)
    for relative in paths:
        path = os.path.realpath(os.path.join(root, relative))
        assert os.path.commonpath((root, path)) == root
        assert os.path.isfile(path) and not os.path.islink(path)
        digest = cache.get(path)
        if digest is None:
            with open(path, "rb") as handle:
                digest = hashlib.sha256(handle.read()).hexdigest()
            cache[path] = digest
        rows.append({"path": relative, "sha256": digest})
    return hashlib.sha256(CI.canonical_bytes(rows)).hexdigest()


def _directly_includes_verifier_progress(relative):
    if not relative.endswith(".jl"):
        return False
    path = os.path.join(REPO, relative)
    with open(path, "rb") as handle:
        return VERIFIER_PROGRESS_INCLUDE in handle.read()


def main():
    current = CURRENT.open_default_current_validator_component_registry()
    historical = _historical_document()

    for field in EXACT_FIELDS:
        assert CI.canonical_bytes(current.document[field]) == (
            CI.canonical_bytes(historical[field]))
    assert "base_effective_registry" not in current.document
    assert "source_registry_closure" not in current.document
    assert current.document[
        "historical_source_chain_required_at_runtime"] is False
    assert current.document["callbacks_activated"] is False

    historical_rows = {
        _implementation_selection_key(row): row
        for row in historical["scoped_component_implementations"]}
    current_rows = {
        _implementation_selection_key(row): row
        for row in current.document["scoped_component_implementations"]}
    assert len(historical_rows) == len(current_rows) == 43
    assert set(historical_rows) == set(current_rows)

    source_cache = {}
    changed_dependency_digests = 0
    historical_id_to_key = {}
    current_id_to_key = {}
    current_profile_paths = None
    observed_current_profile_scopes = set()
    for key in historical_rows:
        old = historical_rows[key]
        new = current_rows[key]
        historical_id_to_key[old["implementation_id"]] = key
        current_id_to_key[new["implementation_id"]] = key
        if key == CR1_PROFILE_KEY:
            _assert_current_cr1_extension(old, new)
        elif (
                key[0] == "atlas_profile_registry_validator" and
                len(key[1]) == 1 and
                key[1][0] in CURRENT_PROFILE_COMPONENTS):
            paths = set(new["component"]["dependency_paths"])
            if current_profile_paths is None:
                current_profile_paths = paths
            assert paths == current_profile_paths
            observed_current_profile_scopes.add(key[1][0])
            _assert_current_profile_projection(
                old, new, CURRENT_PROFILE_COMPONENTS[key[1][0]], paths)
        else:
            assert old["source_registry"] == new["source_registry"]
            old_component = _copy_exact(old["component"])
            new_component = _copy_exact(new["component"])
            old_paths = set(old_component.pop("dependency_paths"))
            new_paths = set(new_component.pop("dependency_paths"))
            del old_component["dependency_sha256"]
            del new_component["dependency_sha256"]
            assert old_component == new_component
            expected_paths = set(old_paths)
            if old_paths & SCALAR_ORBIT_DRIVERS:
                expected_paths.add(SCALAR_ORBIT_SHARED)
            if any(
                    _directly_includes_verifier_progress(relative)
                    for relative in old_paths):
                expected_paths.add(VERIFIER_PROGRESS_SHARED)
            assert new_paths == expected_paths
        if old["component"]["dependency_sha256"] != new["component"][
                "dependency_sha256"]:
            changed_dependency_digests += 1
        assert new["component"]["dependency_sha256"] == _source_digest(
            new["component"]["dependency_paths"], source_cache)
        expected_id = hashlib.sha256(CI.canonical_bytes({
            "source_registry": new["source_registry"],
            "component": new["component"],
        })).hexdigest()
        assert new["implementation_id"] == expected_id
    assert changed_dependency_digests == 43
    assert observed_current_profile_scopes == set(CURRENT_PROFILE_COMPONENTS)

    historical_scopes = {
        (row["role"], row["scope"]):
            historical_id_to_key[row["implementation_id"]]
        for row in historical["scope_index"]}
    current_scopes = {
        (row["role"], row["scope"]):
            current_id_to_key[row["implementation_id"]]
        for row in current.document["scope_index"]}
    assert historical_scopes == current_scopes
    assert tuple(current.scope_keys) == tuple(sorted(historical_scopes))

    for role, scope in current.scope_keys:
        key = current_scopes[(role, scope)]
        selected = current.resolve_scoped_implementation(role, scope=scope)
        assert selected == current_rows[key]
        assert CI.canonical_bytes(
            _component_semantics(
                current.resolve_component_descriptor(role, scope=scope))) == (
                    CI.canonical_bytes(
                        _component_semantics(current_rows[key]["component"])))
        binding = current.component_binding(role, scope=scope)
        payload = binding["payload"]
        assert payload["source_registry"] == current_rows[key][
            "source_registry"]
        assert _component_semantics(payload["component"]) == (
            _component_semantics(current_rows[key]["component"]))
        assert payload["callbacks_activated"] is False
        assert payload["released_authority"] is False
        assert payload["product_authority"] is False

    historical_unscoped = {
        _unscoped_semantic_key(row): row
        for row in historical["unscoped_registry_components"]}
    current_unscoped = {
        _unscoped_semantic_key(row): row
        for row in current.document["unscoped_registry_components"]}
    assert set(historical_unscoped) == set(current_unscoped)
    for key, row in current_unscoped.items():
        component = row["component"]
        assert component["dependency_sha256"] == _source_digest(
            component["dependency_paths"], source_cache)
        selected = current.resolve_unscoped_component(row["role"])
        assert _unscoped_semantic_key(selected) == key

    assert current.scientific_authority is False
    assert current.admission_authority is False
    assert current.release_authority is False
    assert current.writer_authority is False
    assert current.product_authority is False
    assert current.migration_authority is False
    assert current.compatibility_authority is False
    assert historical["product_authority"] is False

    print(
        "atlas_validator_component_current_historical_differential_test: "
        "exact frozen effective-v25 bytes retain all 14 roles, 43 scientific "
        "implementations, 57 scopes, four unscoped components, open roles, "
        "and blockers; non-profile semantics are exact apart from shared "
        "scalar-orbit and direct verifier-progress source closure, the CR-1 "
        "compiler has its typed-"
        "provenance extension, seven additive profile compilers select one "
        "current 88-profile callback/source boundary, "
        "all 43 dependency digests are rebound to live current sources, "
        "callbacks remain inactive, and no downstream authority is granted")


if __name__ == "__main__":
    main()
