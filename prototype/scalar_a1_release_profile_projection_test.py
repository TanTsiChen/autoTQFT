"""Adversarial controls for the direct component/effective projection."""

import copy

import scalar_a1_release_dependency_gap_audit as GAP
import scalar_a1_release_current_direct_profile_registry as DIRECT
import scalar_a1_release_current_profile_callback_binding as CALLBACKS
import scalar_a1_release_current_profile_registry_snapshot as SNAPSHOT
import scalar_a1_release_profile_component_projection as COMPONENT
import scalar_a1_release_profile_effective_projection as EFFECTIVE
import scalar_a1_release_projection_boundary_audit as BOUNDARY
import scalar_a1_release_repository_byte_envelope as REPOSITORY_ENVELOPE


def _expect_rejected(function, label):
    try:
        function()
    except (TypeError, ValueError):
        return
    raise AssertionError(label)


def main():
    REPOSITORY_ENVELOPE.load_envelope()
    component, _component_raw = COMPONENT.load_component()
    effective, _effective_raw = EFFECTIVE.load_effective()
    resolved = EFFECTIVE.resolve_component(
        COMPONENT.ROLE, scope=COMPONENT.SCOPE, document=effective)
    assert resolved is (
        DIRECT.
        compile_scalar_a1_release_current_profile_registry_direct_candidate)
    compiled = resolved()
    snapshot, _snapshot_raw = SNAPSHOT.load_registry()
    assert compiled.document == snapshot
    assert compiled.reference["artifact_id"] == SNAPSHOT.REGISTRY_ID

    component_body = component["body"]
    gap = GAP.expected_document()["body"]
    envelope, _envelope_raw = REPOSITORY_ENVELOPE.load_envelope_binding()
    assert component_body["profile_registry_snapshot"]["profile_count"] == 88
    assert component_body["callback_definition_binding"][
        "callback_slot_count"] == CALLBACKS.CALLBACK_COUNT == 176
    assert component_body["callback_definition_binding"][
        "definition_source_count"] == 15
    assert component_body["dependency_gap_audit"][
        "registered_file_count"] == gap[
            "registered_dependency_projection"]["file_count"]
    assert component_body["dependency_gap_audit"][
        "unclassified_reference_count"] == gap[
            "mechanical_source_path_projection"][
                "unclassified_reference_count"]
    assert component_body["repository_byte_envelope"][
        "repository_file_count"] == envelope["body"]["file_count"]
    assert component_body["repository_byte_envelope"][
        "repository_total_byte_count"] == envelope["body"][
            "total_byte_count"]
    assert component_body["direct_fixed_entrypoint_selected"] is True
    assert component_body["broad_component_predecessor_inherited"] is False
    assert component_body["dynamic_component_resolution_selected"] is False
    assert component_body["caller_selected_component_or_callback"] is False

    effective_body = effective["body"]
    assert effective_body["exact_role_count"] == 1
    assert effective_body["exact_scope_count"] == 1
    assert effective_body["scope_index"] == [{
        "role": COMPONENT.ROLE,
        "scope": COMPONENT.SCOPE,
        "component_id": component["component_id"],
    }]
    assert effective_body["component_predecessor_inherited"] is False
    assert effective_body["ambient_registry_mutation"] is False
    assert effective_body["automatic_fallback"] is False

    graph = BOUNDARY.derive_execution_influence_graph((
        "scalar_a1_release_profile_effective_projection",))
    modules = {row["module"] for row in graph["modules"]}
    assert not (set(BOUNDARY.FORBIDDEN_BROAD_BOOTSTRAP_MODULES) & modules)
    assert "atlas_validator_component_registry_v23" not in modules
    assert "atlas_validator_component_registry_v24" not in modules
    assert "atlas_validator_component_registry_v25" not in modules
    # The flat-current compiler deliberately reuses the frozen source
    # registry's overlay constructor while recompiling it against the current
    # provenance rows; this is a direct source dependency, not an ambient
    # component-registry fallback.
    assert (
        "solver_verifier_category_v2_release_origin_support_profile_registry"
        in modules)

    for body in (component_body, effective_body):
        assert body["profile_descriptor_coverage_complete"] is True
        assert body["callback_definition_coverage_complete"] is True
        assert body["fixed_repository_envelope_inventory_complete"] is True
        assert body[
            "complete_execution_influencing_repository_byte_universe_"
            "established"] is False
        assert body[
            "repository_byte_inventory_independently_reconstructed"] is True
        assert body["callback_execution_replay_complete"] is False
        assert body["execution_influence_closure_complete"] is False
        assert body["exact_source_byte_closure_complete"] is False
        assert body["artifact_typed_occurrence_closure_complete"] is False
        for field in COMPONENT._FALSE_AUTHORITY_FIELDS:
            assert body[field] is False

    _expect_rejected(
        lambda: EFFECTIVE.resolve_component(
            "proposition_validator", scope=COMPONENT.SCOPE),
        "effective projection accepted another role")
    _expect_rejected(
        lambda: EFFECTIVE.resolve_component(
            COMPONENT.ROLE, scope="closed_artifact_category_v2_matrix"),
        "effective projection accepted another scope")

    changed = copy.deepcopy(component)
    changed["body"]["dynamic_component_resolution_selected"] = True
    _expect_rejected(
        lambda: COMPONENT.validate_document(changed),
        "profile component accepted dynamic resolution")

    changed = copy.deepcopy(effective)
    changed["body"]["source_component"]["component_id"] = "changed"
    _expect_rejected(
        lambda: EFFECTIVE.validate_document(changed),
        "effective projection accepted a substituted component")

    _expect_rejected(
        lambda: COMPONENT.load_component(require_released=True),
        "profile component acquired released authority")
    _expect_rejected(
        lambda: EFFECTIVE.load_effective(require_released=True),
        "effective projection acquired released authority")

    print(
        "scalar_a1_release_profile_projection_test: one direct fixed "
        "role/scope compiled the exact current 88-profile snapshot and all "
        "176 bound "
        "callbacks without the historical compiler, v23-v25, matrix, or "
        "Runtime-v10-v12 inheritance; the independently rebuilt repository "
        "envelope is bound while external/runtime, "
        "execution, occurrence, and all authority closures remain false")


if __name__ == "__main__":
    main()
