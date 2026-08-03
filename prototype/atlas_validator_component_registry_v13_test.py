"""Adversarial controls for the context-bound scalar F/R component."""

import copy

import jsonschema

import atlas_fr_context_subject as SUBJECT
import atlas_validator_component_registry_v13 as COMPONENTS
import canonical_identity as CI


def rejects(action, label):
    try:
        action()
    except (ValueError, RuntimeError, jsonschema.ValidationError):
        return
    raise AssertionError("invalid context-bound component accepted: " + label)


def main():
    registry, raw = COMPONENTS.load_registry(
        expected_semantic_sha256=COMPONENTS.REGISTRY_SEMANTIC_SHA256)
    assert raw.rstrip(b"\n") == CI.canonical_bytes(registry)
    assert COMPONENTS.registry_semantic_sha256() == (
        COMPONENTS.REGISTRY_SEMANTIC_SHA256)
    assert registry["product_authority"] is False
    assert registry["partially_implemented_roles"] == [
        "subject_and_parent_validator"]
    assert len(registry["supplemental_components"]) == 1
    row = registry["supplemental_components"][0]
    assert row["entrypoint"] == {
        "module": "atlas_fr_context_subject",
        "callable": "resolve_subject",
    }
    assert row["supported_scopes"] == [SUBJECT.R_SCOPE, SUBJECT.F_SCOPE]
    assert {
        "prototype/atlas_fr_context_subject.py",
        "prototype/jl/atlas_fr_context_subject_driver.jl",
        "prototype/jl/src/BasedRingCanonicalSpineAdapter.jl",
        "prototype/identity_domain_registry_artifact_v11_candidate.json",
    } <= set(row["dependency_paths"])

    bindings = {}
    for scope in (SUBJECT.F_SCOPE, SUBJECT.R_SCOPE):
        resolver = COMPONENTS.resolve_component(
            "subject_and_parent_validator", scope=scope, registry=registry)
        assert resolver is SUBJECT.resolve_subject
        binding = COMPONENTS.component_binding(
            "subject_and_parent_validator", scope=scope, registry=registry)
        COMPONENTS.validate_component_binding(
            binding, "subject_and_parent_validator",
            scope=scope, registry=registry)
        bindings[scope] = binding
    assert bindings[SUBJECT.F_SCOPE]["id"] != bindings[SUBJECT.R_SCOPE]["id"]

    rejects(
        lambda: COMPONENTS.resolve_component(
            "subject_and_parent_validator",
            scope="fusion_category_matrix_with_based_ring_context",
            registry=registry),
        "matrix scope")
    rejects(
        lambda: COMPONENTS.resolve_component(
            "subject_and_parent_validator",
            scope="global_braiding_census", registry=registry),
        "global census scope")
    rejects(
        lambda: COMPONENTS.load_registry(require_released=True),
        "released authority")

    changed = copy.deepcopy(registry)
    changed["supplemental_components"][0]["semantic_contract"] = (
        "all-solutions-classified")
    rejects(
        lambda: COMPONENTS.validate_registry(changed),
        "single-orbit scope widened to completeness")
    changed = copy.deepcopy(registry)
    changed["supplemental_components"][0]["dependency_paths"].pop()
    rejects(
        lambda: COMPONENTS.validate_registry(changed),
        "dependency closure weakened")
    changed = copy.deepcopy(registry)
    changed["product_authority"] = True
    rejects(
        lambda: COMPONENTS.validate_registry(changed),
        "product authority")

    print(
        "atlas_validator_component_registry_v13_test: exact v12 base, "
        "content-bound F/R context consumer, disjoint scalar scopes, "
        "matrix/global fail-closure, and no-authority controls passed")


if __name__ == "__main__":
    main()
