"""Adversarial controls for the exact-byte CR-1 RuntimeContract."""

import copy

import jsonschema

import atlas_runtime_contract_v2 as RUNTIME
import atlas_validator_component_effective_v14 as COMPONENTS
import atlas_validator_component_registry_v14 as V14
import canonical_identity as CI
import solver_verifier_cr1_adapter as CR1


def rejects(action, label):
    try:
        action()
    except (ValueError, RuntimeError, jsonschema.ValidationError):
        return
    raise AssertionError("invalid CR-1 RuntimeContract accepted: " + label)


def main():
    document, raw = RUNTIME.load_registry(
        expected_semantic_sha256=RUNTIME.REGISTRY_SEMANTIC_SHA256)
    assert raw.rstrip(b"\n") == CI.canonical_bytes(document)
    body = document["body"]
    assert body["profile_registry"]["registry_id"] == (
        CR1.FIXED_SCALAR_A1_PROFILE_REGISTRY_ID)
    assert body["product_authority"] is False
    assert body["exact_source_bytes_required"] is True
    assert body["caller_selected_callbacks"] is False
    logical_names = [row["logical_name"] for row in body["components"]]
    assert logical_names == sorted(logical_names)
    assert set(CR1._RUNTIME_SELECTION_FILES) <= set(logical_names)
    binding = body["profile_component_binding"]
    component_registry, _component_raw = COMPONENTS.load_registry(
        expected_semantic_sha256=COMPONENTS.REGISTRY_SEMANTIC_SHA256)
    COMPONENTS.validate_component_binding(
        binding, V14.ROLE, scope=V14.SCOPE,
        registry=component_registry)

    assignments = RUNTIME.artifact_assignments(document)
    assignment_ids = [row[0]["artifact_id"] for row in assignments]
    assert len(assignment_ids) == len(set(assignment_ids))
    assert RUNTIME.runtime_reference(document)["artifact_id"] in assignment_ids
    for reference, exact in assignments:
        assert reference["byte_count"] == len(exact)
        assert reference["sha256"] == RUNTIME._sha256(exact)

    rejects(
        lambda: RUNTIME.load_registry(require_released=True),
        "released authority")
    changed = copy.deepcopy(document)
    changed["body"]["profile_registry"]["registry_id"] = (
        "closed-artifact-profile-registry-sha256-" + "0" * 64)
    rejects(lambda: RUNTIME.validate_registry(changed), "profile registry")
    changed = copy.deepcopy(document)
    changed["body"]["profile_component_binding"]["payload"][
        "scope"] = "closed_artifact_matrix"
    rejects(lambda: RUNTIME.validate_registry(changed), "component scope")
    changed = copy.deepcopy(document)
    changed["body"]["components"].pop()
    rejects(lambda: RUNTIME.validate_registry(changed), "source omitted")
    changed = copy.deepcopy(document)
    changed["body"]["components"][0]["artifact"]["sha256"] = "0" * 64
    rejects(lambda: RUNTIME.validate_registry(changed), "source digest")
    changed = copy.deepcopy(document)
    changed["body"]["product_authority"] = True
    rejects(lambda: RUNTIME.validate_registry(changed), "product authority")

    print(
        "atlas_runtime_contract_v2_test: frozen v1 oracle, exact effective-v14 "
        "profile component, fixed 30-profile registry including the exact "
        "complete-envelope differential bridge, complete compact source "
        "assignments, mutation controls, and no-authority boundary passed")


if __name__ == "__main__":
    main()
