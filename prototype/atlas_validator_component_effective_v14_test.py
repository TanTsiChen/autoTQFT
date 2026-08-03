"""Adversarial controls for effective v13 plus the v14 CR-1 scope."""

import copy

import jsonschema

import atlas_fr_context_subject as CONTEXT
import atlas_validator_component_effective_v14 as EFFECTIVE
import atlas_validator_component_registry_v14 as V14
import canonical_identity as CI
import solver_verifier_cr1_adapter as CR1


def rejects(action, label):
    try:
        action()
    except (ValueError, RuntimeError, jsonschema.ValidationError):
        return
    raise AssertionError("invalid effective v14 contract: " + label)


def main():
    document, raw = EFFECTIVE.load_registry(
        expected_semantic_sha256=EFFECTIVE.REGISTRY_SEMANTIC_SHA256)
    assert raw.rstrip(b"\n") == CI.canonical_bytes(document)
    assert document["product_authority"] is False
    assert document["global_role_completion_claimed"] is False
    assert len(document["source_registry_closure"]) == 14
    assert document["source_registry_closure"][-1] == {
        "schema": V14.SCHEMA,
        "registry_version": V14.REGISTRY_VERSION,
        "semantic_sha256": V14.REGISTRY_SEMANTIC_SHA256,
    }
    pairs = [
        (row["role"], row["scope"]) for row in document["scope_index"]]
    assert len(pairs) == len(set(pairs)) == document["scope_count"]
    assert (V14.ROLE, V14.SCOPE) in pairs
    assert {
        "complete_envelope_a1_runtime_bound_differential",
        "independent_implementation_cr1_exact_byte_replay",
        "matrix_and_additional_symmetry_profile_extensions",
    } <= set(document["open_requirements"])
    assert {
        "closed_artifact_runtime_contract_exact_byte_binding",
        "durable_archive_ordering_idempotence_collision_quarantine",
        "fresh_cr1_unchanged_receipt_differential",
        "guarded_writer_integration_review",
        "receipt_only_state_and_assembly_projection",
    }.isdisjoint(document["open_requirements"])

    compiler = EFFECTIVE.resolve_component(
        V14.ROLE, scope=V14.SCOPE, registry=document)
    assert compiler is CR1.compile_scalar_a1_profile_registry_candidate
    assert compiler().document["registry_id"] == (
        CR1.FIXED_SCALAR_A1_PROFILE_REGISTRY_ID)
    old_resolver = EFFECTIVE.resolve_component(
        "subject_and_parent_validator", scope=CONTEXT.F_SCOPE,
        registry=document)
    assert old_resolver is CONTEXT.resolve_subject

    binding = EFFECTIVE.component_binding(
        V14.ROLE, scope=V14.SCOPE, registry=document)
    EFFECTIVE.validate_component_binding(
        binding, V14.ROLE, scope=V14.SCOPE, registry=document)
    rejects(
        lambda: EFFECTIVE.resolve_component(
            V14.ROLE, scope="closed_artifact_matrix", registry=document),
        "unsupported matrix scope")
    rejects(
        lambda: EFFECTIVE.load_registry(require_released=True),
        "released authority")

    changed = copy.deepcopy(document)
    changed["scope_index"].pop()
    changed["scope_count"] -= 1
    rejects(
        lambda: EFFECTIVE.validate_registry(changed),
        "scope silently removed")
    sources = {
        "base": copy.deepcopy(EFFECTIVE._default_documents()[0]),
        "overlay": copy.deepcopy(EFFECTIVE._default_documents()[1]),
    }
    sources["overlay"]["base_registry"]["semantic_sha256"] = "0" * 64
    rejects(
        lambda: EFFECTIVE.expected_document(source_documents=sources),
        "discontinuous predecessor chain")

    print(
        "atlas_validator_component_effective_v14_test: exact effective-v13 "
        "plus v14 closure, unique CR-1 role/scope, old/new resolution, "
        "collision/chain controls, and no-global/no-authority boundary passed")


if __name__ == "__main__":
    main()
