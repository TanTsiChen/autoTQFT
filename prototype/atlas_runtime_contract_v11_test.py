"""Adversarial controls for the scalar/A1 release RuntimeContract."""

import copy
import hashlib
import pickle

import atlas_runtime_contract_v11 as RUNTIME
import canonical_identity as CI
import solver_verifier_category_v2_release_profile_registry as PROFILES


def rejects(action, label):
    try:
        action()
    except (AttributeError, TypeError, ValueError, RuntimeError):
        return
    raise AssertionError(
        "invalid scalar/A1 category release RuntimeContract accepted: " +
        label)


def main():
    document, raw = RUNTIME.load_registry(
        expected_semantic_sha256=RUNTIME.REGISTRY_SEMANTIC_SHA256)
    assert RUNTIME.registry_semantic_sha256() == (
        RUNTIME.REGISTRY_SEMANTIC_SHA256)
    assert raw == CI.canonical_bytes(document) + b"\n"
    body = document["body"]
    assert body["profile_registry"]["artifact_id"] == (
        PROFILES.COMBINED_PROFILE_REGISTRY_ID)
    assert body["scalar_a1_release_adapter_selected"] is True
    assert body["production_spec_v3_remint_selected"] is True
    assert body["complete_n_multiplicity_free_guard_selected"] is True
    assert body["mathematical_identity_membership_separation_selected"] is True
    assert body["pair_uses_only_mathematical_identity_selected"] is True
    assert body["candidate_route_role_inventory_complete"] is True
    assert body["released_roots_established"] is False
    assert body["fresh_release_assurance_established"] is False
    assert body["assurance_qualified_pair_partition_established"] is False
    assert body["identical_presentation_multiple_origin_qualified"] is False
    assert body["current_scope_closure_established"] is False
    assert body["general_matrix_category_identity_established"] is False
    assert body["normalized_state_assembly_runtime_unified"] is False
    assert body["activation_blockers"] == list(RUNTIME._ACTIVATION_BLOCKERS)
    assert body["deferred_requirements"] == list(
        RUNTIME._DEFERRED_REQUIREMENTS)
    assert "general_matrix_category_identity_and_pair_authority" not in (
        body["activation_blockers"])
    assert "current_scope_closure_and_guarded_writer_integration" not in (
        body["activation_blockers"])
    assert set(body["open_requirements"]) == set(RUNTIME._OPEN_REQUIREMENTS)
    assert all(body[field] is False
               for field in RUNTIME._FALSE_AUTHORITY_FIELDS)

    source_names = {
        row["logical_name"] for row in body["components"]}
    for required in (
        "prototype/atlas_validator_component_registry_v24.py",
        "prototype/atlas_validator_component_effective_v24_candidate.json",
        "prototype/identity_domain_registry_artifact_v17_candidate.json",
        "prototype/solver_verifier_category_v2_release_candidate.py",
        "prototype/solver_verifier_category_v2_release_profile_registry.py",
        "prototype/solver_verifier_category_v2_release_scalar_a1_adapter.py",
    ):
        assert required in source_names

    capability = RUNTIME.open_category_release_runtime()
    rejects(lambda: copy.copy(capability), "copied runtime capability")
    rejects(lambda: copy.deepcopy(capability), "deep-copied capability")
    rejects(lambda: pickle.dumps(capability), "serialized runtime capability")
    rejects(
        lambda: RUNTIME.ValidatedCategoryReleaseRuntime(document),
        "direct runtime capability construction")

    roots = RUNTIME.root_role_assignments(capability)
    assert set(roots) == {
        "component_registry_root",
        "identity_registry_root",
        "runtime_contract_root",
    }
    assert roots["runtime_contract_root"][1] == CI.canonical_bytes(document)
    rejects(
        lambda: RUNTIME.root_role_assignments(object()),
        "caller-selected root capability")

    assignments = RUNTIME.artifact_assignments(document)
    by_id = {reference["artifact_id"]: (reference, exact)
             for reference, exact in assignments}
    assert len(by_id) == len(assignments)
    runtime_reference = RUNTIME.runtime_reference(document)
    assert by_id[runtime_reference["artifact_id"]] == (
        runtime_reference, CI.canonical_bytes(document))
    profile_reference = body["profile_registry"]
    assert profile_reference["artifact_id"] in by_id
    assert by_id[profile_reference["artifact_id"]][0] == profile_reference
    assert hashlib.sha256(
        by_id[profile_reference["artifact_id"]][1]
    ).hexdigest() == profile_reference["sha256"]

    rejects(
        lambda: RUNTIME.load_registry(require_released=True),
        "released runtime authority")
    changed = copy.deepcopy(document)
    changed["body"]["released_roots_established"] = True
    changed["runtime_id"] = RUNTIME._content_id(changed["body"])
    rejects(
        lambda: RUNTIME.validate_registry(changed),
        "unproved released roots")
    changed = copy.deepcopy(document)
    changed["body"]["fresh_release_assurance_established"] = True
    changed["runtime_id"] = RUNTIME._content_id(changed["body"])
    rejects(
        lambda: RUNTIME.validate_registry(changed),
        "unproved fresh release assurance")
    changed = copy.deepcopy(document)
    changed["body"][
        "assurance_qualified_pair_partition_established"] = True
    changed["runtime_id"] = RUNTIME._content_id(changed["body"])
    rejects(
        lambda: RUNTIME.validate_registry(changed),
        "unproved assurance-qualified pair/partition")
    changed = copy.deepcopy(document)
    changed["body"]["open_requirements"].remove(
        "identical_presentation_multiple_origin_qualification")
    changed["runtime_id"] = RUNTIME._content_id(changed["body"])
    rejects(
        lambda: RUNTIME.validate_registry(changed),
        "hidden multiple-origin blocker")
    changed = copy.deepcopy(document)
    changed["body"]["writer_authority"] = True
    changed["runtime_id"] = RUNTIME._content_id(changed["body"])
    rejects(
        lambda: RUNTIME.validate_registry(changed),
        "writer authority")

    print(
        "atlas_runtime_contract_v11_test: exact v10/v24/v17/80-profile "
        "source closure, fixed scalar/A1 release adapter, runtime-issued "
        "portable roots, explicit blockers, noncopyable capability, and no "
        "release/current/writer/product authority passed")


if __name__ == "__main__":
    main()
