"""Adversarial controls for the source-bound category-v2 RuntimeContract."""

import copy
import hashlib
import pickle

import atlas_runtime_contract_v10 as RUNTIME
import canonical_identity as CI
import solver_verifier_category_v2_profile_registry as PROFILES


def rejects(action, label):
    try:
        action()
    except (AttributeError, TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("invalid category-v2 RuntimeContract accepted: " + label)


def main():
    document, raw = RUNTIME.load_registry(
        expected_semantic_sha256=RUNTIME.REGISTRY_SEMANTIC_SHA256
    )
    assert RUNTIME.registry_semantic_sha256() == (
        RUNTIME.REGISTRY_SEMANTIC_SHA256
    )
    assert raw == CI.canonical_bytes(document) + b"\n"
    body = document["body"]
    assert body["profile_registry"]["artifact_id"] == (
        PROFILES.COMBINED_PROFILE_REGISTRY_ID
    )
    assert body["scalar_a1_membership_adapter_selected"] is True
    assert body["sp2_pair_adapter_selected"] is True
    assert body["matrix_fresh_persisted_replay_adapter_selected"] is True
    assert body["matrix_result_producer_trusted"] is False
    assert body["matrix_replay_implementation_independent"] is False
    assert body["stable_general_matrix_category_identity"] is False
    assert body["category_v2_release_assurance_established"] is False
    assert body["route_role_inventory_complete"] is False
    assert body["normalized_state_assembly_runtime_unified"] is False
    assert set(body["open_requirements"]) == set(RUNTIME._OPEN_REQUIREMENTS)
    assert all(body[field] is False
               for field in RUNTIME._FALSE_AUTHORITY_FIELDS)

    source_names = {
        row["logical_name"] for row in body["components"]
    }
    for required in (
        "prototype/solver_verifier_category_v2_scalar_a1_adapter.py",
        "prototype/solver_verifier_category_v2_sp2_pair_adapter.py",
        "prototype/solver_verifier_category_v2_matrix_pair_adapter.py",
        "prototype/jl/src/MatrixEquivalencePersistedReplay.jl",
    ):
        assert required in source_names

    capability = RUNTIME.open_category_v2_runtime()
    rejects(lambda: copy.copy(capability), "copied runtime capability")
    rejects(lambda: copy.deepcopy(capability), "deep-copied runtime capability")
    rejects(lambda: pickle.dumps(capability), "serialized runtime capability")
    rejects(
        lambda: RUNTIME.ValidatedCategoryV2Runtime(document),
        "direct runtime capability construction",
    )

    assignments = RUNTIME.artifact_assignments(document)
    by_id = {reference["artifact_id"]: (reference, exact)
             for reference, exact in assignments}
    assert len(by_id) == len(assignments)
    runtime_reference = RUNTIME.runtime_reference(document)
    assert by_id[runtime_reference["artifact_id"]] == (
        runtime_reference, CI.canonical_bytes(document)
    )
    profile_reference = body["profile_registry"]
    assert profile_reference["artifact_id"] in by_id
    assert by_id[profile_reference["artifact_id"]][0] == profile_reference
    assert hashlib.sha256(
        by_id[profile_reference["artifact_id"]][1]
    ).hexdigest() == profile_reference["sha256"]

    rejects(
        lambda: RUNTIME.load_registry(require_released=True),
        "released runtime authority",
    )
    changed = copy.deepcopy(document)
    changed["body"]["matrix_replay_implementation_independent"] = True
    changed["runtime_id"] = RUNTIME._content_id(changed["body"])
    rejects(
        lambda: RUNTIME.validate_registry(changed),
        "unproved matrix implementation independence",
    )
    changed = copy.deepcopy(document)
    changed["body"]["stable_general_matrix_category_identity"] = True
    changed["runtime_id"] = RUNTIME._content_id(changed["body"])
    rejects(
        lambda: RUNTIME.validate_registry(changed),
        "unproved stable general matrix identity",
    )
    changed = copy.deepcopy(document)
    changed["body"]["open_requirements"].remove(
        "normalized_state_and_assembly_runtime_unification"
    )
    changed["runtime_id"] = RUNTIME._content_id(changed["body"])
    rejects(
        lambda: RUNTIME.validate_registry(changed),
        "hidden state/assembly runtime blocker",
    )
    changed = copy.deepcopy(document)
    changed["body"]["writer_authority"] = True
    changed["runtime_id"] = RUNTIME._content_id(changed["body"])
    rejects(
        lambda: RUNTIME.validate_registry(changed),
        "writer authority",
    )

    print(
        "atlas_runtime_contract_v10_test: exact v9/v23/v16/81-profile "
        "source closure, fixed scalar/A1-SP2-matrix adapters, portable "
        "assignments, explicit open requirements, noncopyable capability, "
        "and no release/current/writer/product authority passed"
    )


if __name__ == "__main__":
    main()
