"""Adversarial controls for the effective root plus v2--v13 components."""

import copy

import jsonschema

import atlas_fr_context_subject as CONTEXT_SUBJECT
import atlas_validator_component_effective_v13 as EFFECTIVE
import atlas_validator_component_registry_v13 as V13
import based_ring_canonical_release_candidate as BASED_RING
import canonical_identity as CI


def rejects(action, label):
    try:
        action()
    except (ValueError, RuntimeError, jsonschema.ValidationError):
        return
    raise AssertionError("invalid effective component contract: " + label)


def main():
    document, raw = EFFECTIVE.load_registry(
        expected_semantic_sha256=EFFECTIVE.REGISTRY_SEMANTIC_SHA256)
    assert raw.rstrip(b"\n") == CI.canonical_bytes(document)
    assert document["product_authority"] is False
    assert document["global_role_completion_claimed"] is False
    assert len(document["source_registry_closure"]) == 13
    assert document["source_registry_closure"][-1] == {
        "schema": V13.SCHEMA,
        "registry_version": V13.REGISTRY_VERSION,
        "semantic_sha256": V13.REGISTRY_SEMANTIC_SHA256,
    }
    assert document["open_roles"] == [
        "assurance_bundle_validator",
        "claim_admission_validator",
        "claim_record_validator",
    ]
    pairs = [
        (row["role"], row["scope"])
        for row in document["scope_index"]]
    assert len(pairs) == len(set(pairs)) == document["scope_count"]
    assert len(document["scoped_component_implementations"]) == document[
        "scoped_implementation_count"]
    assert document["scoped_implementation_count"] < document["scope_count"]
    assert (
        "subject_and_parent_validator", CONTEXT_SUBJECT.F_SCOPE) in pairs
    assert (
        "subject_and_parent_validator", CONTEXT_SUBJECT.R_SCOPE) in pairs
    assert (
        "additional_artifact_relation_validator",
        "based_ring_equivalence_context_for_f_or_fr") in pairs

    resolver = EFFECTIVE.resolve_component(
        "subject_and_parent_validator", scope=CONTEXT_SUBJECT.F_SCOPE,
        registry=document)
    assert resolver is CONTEXT_SUBJECT.resolve_subject
    relation_validator = EFFECTIVE.resolve_component(
        "additional_artifact_relation_validator",
        scope="based_ring_equivalence_context_for_f_or_fr",
        registry=document)
    assert relation_validator is BASED_RING.validate_additional_artifact_relation

    f_binding = EFFECTIVE.component_binding(
        "subject_and_parent_validator", scope=CONTEXT_SUBJECT.F_SCOPE,
        registry=document)
    r_binding = EFFECTIVE.component_binding(
        "subject_and_parent_validator", scope=CONTEXT_SUBJECT.R_SCOPE,
        registry=document)
    EFFECTIVE.validate_component_binding(
        f_binding, "subject_and_parent_validator",
        scope=CONTEXT_SUBJECT.F_SCOPE, registry=document)
    EFFECTIVE.validate_component_binding(
        r_binding, "subject_and_parent_validator",
        scope=CONTEXT_SUBJECT.R_SCOPE, registry=document)
    assert f_binding["id"] != r_binding["id"]

    rejects(
        lambda: EFFECTIVE.resolve_component(
            "subject_and_parent_validator",
            scope="fusion_category_matrix_with_based_ring_context",
            registry=document),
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
    changed = copy.deepcopy(document)
    changed["global_role_completion_claimed"] = True
    rejects(
        lambda: EFFECTIVE.validate_registry(changed),
        "partial scopes widened to global completion")

    sources = EFFECTIVE._default_documents()
    collision_sources = {
        module: copy.deepcopy(value) for module, value in sources.items()}
    collision_sources[V13]["supplemental_components"].append(
        copy.deepcopy(collision_sources[V13]["supplemental_components"][0]))
    rejects(
        lambda: EFFECTIVE._compile(collision_sources),
        "duplicate role/scope collision")
    broken_sources = {
        module: copy.deepcopy(value) for module, value in sources.items()}
    broken_sources[V13]["base_registry"]["semantic_sha256"] = "0" * 64
    rejects(
        lambda: EFFECTIVE._compile(broken_sources),
        "discontinuous predecessor chain")

    print(
        "atlas_validator_component_effective_v13_test: exact root-v13 "
        "closure, unique role/scope index, old/new scoped resolution, "
        "collision/chain controls, and no-global/no-authority boundary passed")


if __name__ == "__main__":
    main()
