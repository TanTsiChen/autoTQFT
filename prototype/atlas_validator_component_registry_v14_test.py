"""Adversarial controls for the fixed scalar/A1 CR-1 component."""

import copy

import jsonschema

import atlas_validator_component_registry_v14 as COMPONENTS
import canonical_identity as CI
import solver_verifier_cr1_adapter as CR1


def rejects(action, label):
    try:
        action()
    except (ValueError, RuntimeError, jsonschema.ValidationError):
        return
    raise AssertionError("invalid CR-1 component accepted: " + label)


def main():
    registry, raw = COMPONENTS.load_registry(
        expected_semantic_sha256=COMPONENTS.REGISTRY_SEMANTIC_SHA256)
    assert raw.rstrip(b"\n") == CI.canonical_bytes(registry)
    assert registry["product_authority"] is False
    assert registry["partially_implemented_roles"] == [COMPONENTS.ROLE]
    row = registry["supplemental_components"][0]
    assert row["entrypoint"] == {
        "module": "solver_verifier_cr1_adapter",
        "callable": "compile_scalar_a1_profile_registry_candidate",
    }
    assert row["supported_scopes"] == [COMPONENTS.SCOPE]
    assert {
        "complete_envelope_a1_runtime_bound_differential",
        "independent_implementation_cr1_exact_byte_replay",
    } <= set(registry["release_blockers"])
    assert {
        "closed_artifact_runtime_contract_exact_byte_binding",
        "durable_archive_ordering_idempotence_collision_quarantine",
        "fresh_process_cr1_unchanged_receipt_differential",
        "guarded_writer_integration_review",
        "matrix_and_additional_symmetry_profile_extensions",
        "receipt_only_state_and_assembly_projection",
    }.isdisjoint(registry["release_blockers"])
    assert {
        "prototype/solver_verifier_cr1_adapter.py",
        "prototype/closed_artifact_closure.py",
        "prototype/complete_envelope_cr1_bridge.py",
        "prototype/schemas/"
        "closed_artifact_profile_registry_v1_candidate.schema.json",
        "prototype/schemas/"
        "complete_envelope_cr1_bridge_v1_candidate.schema.json",
        "prototype/schemas/"
        "scientific_verification_receipt_v1_candidate.schema.json",
        "prototype/jl/Project.toml",
    } <= set(row["dependency_paths"])

    compiler = COMPONENTS.resolve_component(
        COMPONENTS.ROLE, scope=COMPONENTS.SCOPE, registry=registry)
    assert compiler is CR1.compile_scalar_a1_profile_registry_candidate
    compiled = compiler()
    assert compiled.document["registry_id"] == (
        CR1.FIXED_SCALAR_A1_PROFILE_REGISTRY_ID)
    binding = COMPONENTS.component_binding(
        COMPONENTS.ROLE, scope=COMPONENTS.SCOPE, registry=registry)
    COMPONENTS.validate_component_binding(
        binding, COMPONENTS.ROLE, scope=COMPONENTS.SCOPE,
        registry=registry)

    rejects(
        lambda: COMPONENTS.resolve_component(
            COMPONENTS.ROLE, scope="closed_artifact_matrix",
            registry=registry),
        "unregistered matrix scope")
    rejects(
        lambda: COMPONENTS.load_registry(require_released=True),
        "released authority")
    changed = copy.deepcopy(registry)
    changed["supplemental_components"][0]["supported_scopes"].append(
        "closed_artifact_matrix")
    rejects(
        lambda: COMPONENTS.validate_registry(changed),
        "scope widened without a registered profile universe")
    changed = copy.deepcopy(registry)
    changed["supplemental_components"][0]["dependency_paths"].pop()
    rejects(
        lambda: COMPONENTS.validate_registry(changed),
        "source closure weakened")
    changed = copy.deepcopy(registry)
    changed["product_authority"] = True
    rejects(
        lambda: COMPONENTS.validate_registry(changed),
        "product authority")

    print(
        "atlas_validator_component_registry_v14_test: exact v13 base, "
        "fixed scalar/A1 plus complete-envelope differential CR-1 profile "
        "compiler, complete local source "
        "closure, claim-scoped remaining blockers, unsupported-scope failure, "
        "and no-authority controls passed")


if __name__ == "__main__":
    main()
