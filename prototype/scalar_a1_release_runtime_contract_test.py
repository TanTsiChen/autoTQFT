"""Adversarial controls for the direct scalar/A1 Runtime candidate."""

import copy
import hashlib
import json
import os
import pickle
import subprocess
import sys

import scalar_a1_release_profile_component_projection as COMPONENT
import scalar_a1_release_dependency_gap_audit as GAP
import scalar_a1_release_projection_boundary_audit as BOUNDARY
import scalar_a1_release_repository_byte_envelope as REPOSITORY_ENVELOPE
import scalar_a1_release_repository_byte_envelope_independent as INDEPENDENT
import scalar_a1_release_runtime_contract as RUNTIME
import scalar_a1_release_semantic_seed_manifest as SEMANTIC_SEED


def _expect_rejected(function, label):
    try:
        function()
    except (TypeError, ValueError, AttributeError):
        return
    raise AssertionError(label)


def main():
    cold_script = """
import json
import os
import sys
prototype = os.path.realpath(sys.argv[1])
sys.path.insert(0, prototype)
import scalar_a1_release_runtime_contract as runtime
print(json.dumps({
    'runtime_source': os.path.realpath(runtime.__file__),
    'forbidden_modules': sorted(name for name in sys.modules if (
        name.startswith('atlas_runtime_contract_v') or
        name.startswith('identity_domain_registry_artifact_v') or
        name == 'scalar_a1_release_direct_profile_registry' or
        name == 'solver_verifier_category_v2_matrix_pair_adapter' or
        name == 'solver_verifier_category_v2_release_origin_support_profile_registry'
    )),
}, sort_keys=True))
"""
    prototype = os.path.join(RUNTIME.REPO, "prototype")
    cold = subprocess.run(
        [sys.executable, "-I", "-B", "-c", cold_script, prototype],
        check=True,
        cwd=RUNTIME.REPO, capture_output=True, text=True)
    cold_result = json.loads(cold.stdout)
    assert cold_result == {
        "runtime_source": os.path.realpath(os.path.join(
            prototype, "scalar_a1_release_runtime_contract.py")),
        "forbidden_modules": [],
    }

    _envelope, envelope_raw = REPOSITORY_ENVELOPE.load_envelope()
    INDEPENDENT.replay(envelope_raw, repo=RUNTIME.REPO)
    document, _raw = RUNTIME.load_runtime()
    body = document["body"]
    assert body["selected_stable_profile_graph"] == {
        "root_artifact_schemas": [
            "scientific-category-release-partition-origin-support-"
            "qualification@v1-candidate"],
        "reachable_profile_count": 88,
        "typed_dependency_edge_count": 693,
        "all_registered_profiles_reachable": True,
        "selected_component_role": COMPONENT.ROLE,
        "selected_component_scope": COMPONENT.SCOPE,
        "exact_role_count": 1,
        "exact_scope_count": 1,
        "instance_occurrence_closure_established": False,
    }
    semantic_seed, semantic_seed_raw = SEMANTIC_SEED.load_manifest()
    assert body["semantic_seed_manifest_root"]["artifact_id"] == (
        semantic_seed["manifest_id"])
    assert body["qualification_runtime_profile_bridge"] == {
        "qualification_runtime_artifact_schema": (
            "atlas-category-release-qualification-runtime@v1-candidate"),
        "direct_bootstrap_contract_artifact_schema": RUNTIME.SCHEMA,
        "profile_validator_module": (
            "solver_verifier_category_v2_release_qualification_"
            "runtime_record"),
        "profile_validator_callable": "loads_runtime",
        "profile_dependency_extractor_callable": "artifact_occurrences",
        "dependent_scientific_artifact_schemas": [
            "scientific-category-release-pair-assurance-qualification@"
            "v1-candidate",
            "scientific-category-release-partition-assurance-qualification@"
            "v1-candidate",
            "scientific-category-release-partition-origin-support-"
            "qualification@v1-candidate",
        ],
        "additive_profile_successor_count_required": 0,
        "stable_profile_reinterpreted_in_place": False,
        "direct_qualification_runtime_record_minted": False,
    }
    assert body["repository_byte_envelope"]["file_count"] == 222
    assert body["repository_byte_envelope"]["total_byte_count"] == 5111919
    assert body["known_repository_surface"] == {
        "static_module_count": 85,
        "static_import_edge_count": 430,
        "data_driven_dynamic_import_site_count": 1,
        "mechanical_existing_path_count": 187,
        "all_static_module_sources_bound": True,
        "all_mechanical_existing_paths_bound": True,
        "dynamic_execution_influence_closure_complete": False,
    }
    assert body["direct_fixed_component_selected"] is True
    assert body["selected_profile_descriptor_coverage_complete"] is True
    assert body["selected_callback_definition_coverage_complete"] is True
    assert body["direct_qualification_runtime_record_minted"] is False
    assert body["direct_successor_adapter_integration_complete"] is False
    identity_raw = open(
        RUNTIME._repo_file(RUNTIME.REPO, RUNTIME._IDENTITY_REGISTRY_PATH),
        "rb").read()
    identity_canonical = identity_raw[:-1] if identity_raw.endswith(b"\n") \
        else identity_raw
    assert hashlib.sha256(identity_canonical).hexdigest() == (
        RUNTIME._IDENTITY_REGISTRY_SEMANTIC_SHA256)
    assert body["broad_runtime_predecessor_selected"] is False
    assert body["runtime_v10_v12_capability_selected"] is False
    assert body["matrix_capability_selected"] is False
    assert body["ambient_registry_mutation"] is False
    assert body["caller_selected_callbacks"] is False
    assert body["automatic_fallback"] is False
    assert body["fixed_repository_envelope_inventory_complete"] is True
    assert body[
        "complete_execution_influencing_repository_byte_universe_"
        "established"] is False
    assert body["authority_acceptance_graph_complete"] is False
    assert body["execution_influence_closure_complete"] is False
    assert body["exact_source_byte_closure_complete"] is False
    assert body["artifact_typed_occurrence_closure_complete"] is False
    for field in RUNTIME._FALSE_AUTHORITY_FIELDS:
        assert body[field] is False

    graph = BOUNDARY.derive_execution_influence_graph((
        "scalar_a1_release_runtime_contract",
        RUNTIME._DIRECT_ROUTE_ADAPTER_MODULE))
    modules = {row["module"] for row in graph["modules"]}
    assert not (set(BOUNDARY.FORBIDDEN_BROAD_BOOTSTRAP_MODULES) & modules)
    assert "solver_verifier_category_v2_matrix_pair_adapter" not in modules
    envelope, _envelope_raw = REPOSITORY_ENVELOPE.load_envelope_binding()
    bound_paths = (
        {row["logical_path"] for row in envelope["body"]["files"]} |
        set(RUNTIME._BOOTSTRAP_SOURCE_PATHS) |
        set(RUNTIME._ROOT_INPUT_PATHS))
    assert {row["logical_path"] for row in graph["modules"]} <= bound_paths
    mechanical_paths = set(GAP._source_path_references(RUNTIME.REPO, graph))
    mechanical_paths.discard(RUNTIME._SELF_OUTPUT_PATH)
    assert mechanical_paths <= bound_paths

    capability = RUNTIME.open_runtime()
    compiler = RUNTIME.resolve_selected_profile_compiler(capability)
    assert compiler.__module__ == (
        "scalar_a1_release_current_direct_profile_registry")
    assert compiler.__name__ == (
        "compile_scalar_a1_release_current_profile_registry_direct_candidate")
    assert (
        "solver_verifier_category_v2_release_origin_support_profile_registry"
        not in sys.modules)
    compiled = compiler()
    assert compiled.document["registry_id"] == (
        "closed-artifact-profile-registry-sha256-"
        "1bf070c0684082a4232e29f7f4299920a2a11925bb6e4cb3d78b78cf3a7adde6")
    assert len(compiled.document["body"]["profiles"]) == 88
    roots = RUNTIME.root_role_assignments(capability)
    assert set(roots) == {
        "component_registry_root", "identity_registry_root",
        "profile_registry_root", "callback_binding_root",
        "repository_byte_envelope_root", "component_root",
        "effective_component_root", "runtime_contract_root",
        "runtime_contract_semantic_root",
        "semantic_seed_manifest_root",
    }
    for reference, raw in roots.values():
        assert reference["byte_count"] == len(raw)
    assert roots["identity_registry_root"][1] == identity_raw
    assert roots["semantic_seed_manifest_root"][1] == semantic_seed_raw
    for role in (
            "component_registry_root", "identity_registry_root",
            "runtime_contract_root"):
        assert roots[role][0]["artifact_schema"] == "json-document-source@v1"
    assignments = RUNTIME.artifact_assignments(document)
    ids = [reference["artifact_id"] for reference, _raw in assignments]
    assert ids == sorted(set(ids))
    assert len(assignments) >= 222

    original_inputs = RUNTIME._inputs
    original_validate = RUNTIME.validate_document

    def forbidden_post_open_rebuild(*_args, **_kwargs):
        raise AssertionError(
            "validated Runtime root retrieval rebuilt bootstrap audits")

    try:
        RUNTIME._inputs = forbidden_post_open_rebuild
        RUNTIME.validate_document = forbidden_post_open_rebuild
        assert RUNTIME.root_role_assignments(capability) == roots
    finally:
        RUNTIME._inputs = original_inputs
        RUNTIME.validate_document = original_validate

    _expect_rejected(
        lambda: RUNTIME.ValidatedScalarA1ReleaseRuntime(document),
        "Runtime capability was caller-constructible")
    _expect_rejected(
        lambda: copy.copy(capability),
        "Runtime capability was copyable")
    _expect_rejected(
        lambda: pickle.dumps(capability),
        "Runtime capability was serializable")
    _expect_rejected(
        lambda: RUNTIME.resolve_selected_profile_compiler(
            capability, role="matrix_pair_validator"),
        "Runtime accepted an unselected role")
    _expect_rejected(
        lambda: RUNTIME.resolve_selected_profile_compiler(
            capability, scope="closed_artifact_category_v2_matrix"),
        "Runtime accepted an unselected scope")

    changed = copy.deepcopy(document)
    changed["body"]["matrix_capability_selected"] = True
    _expect_rejected(
        lambda: RUNTIME.validate_document(changed),
        "Runtime accepted matrix capability")
    changed = copy.deepcopy(document)
    changed["body"]["effective_component_root"] = copy.deepcopy(
        changed["body"]["component_root"])
    _expect_rejected(
        lambda: RUNTIME.validate_document(changed),
        "Runtime accepted a crossed effective root")
    _expect_rejected(
        lambda: RUNTIME.load_runtime(require_released=True),
        "Runtime acquired released authority")

    print(
        "scalar_a1_release_runtime_contract_test: one process-local direct "
        "Runtime binds the current 88-profile/693-edge graph and fixed one-role "
        "component, independently rebuilt 222-file repository envelope, and "
        "the direct route adapter's 85-module/430-edge/187-path known "
        "repository surface without "
        "Runtime-v10-v12 or matrix bootstrap; capability root retrieval uses "
        "only the already validated immutable snapshot. The generic direct "
        "qualification Runtime record and its downstream adapters, external "
        "execution/source closure, occurrences, replay, package trust, and "
        "all authority remain false")


if __name__ == "__main__":
    main()
