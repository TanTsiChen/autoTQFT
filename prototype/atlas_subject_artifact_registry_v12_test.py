"""Adversarial controls for the ADR 0037 subject/artifact successor."""

import copy

import jsonschema

import atlas_subject_artifact_registry_v12 as REGISTRY


def rejects(document, label):
    try:
        REGISTRY.validate_registry(document)
    except (ValueError, jsonschema.ValidationError):
        return
    raise AssertionError("invalid based-ring support contract accepted: " + label)


def main():
    document, _raw = REGISTRY.load_registry(
        expected_semantic_sha256=REGISTRY.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    assert REGISTRY.registry_semantic_sha256() == (
        REGISTRY.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    assert document["activation"] == "release-candidate"
    assert document["product_authority"] is False

    n_binding = REGISTRY.n_binding(document)
    context_binding = REGISTRY.equivalence_context_binding(document)
    assert n_binding["validity_proposition_identity_profile"][
        "identity_profile"] == "n-based-ring-validity-proposition-body@v2"
    assert n_binding["canonicalization_proposition_identity_profile"][
        "identity_profile"] == (
            "based-ring-canonical-identity-proposition-body@v1")
    assert n_binding["equivalence_context_required_for_subject"] is False
    assert n_binding["subject_remint_required"] is True
    assert context_binding["id"] == "based_ring_equivalence_context"
    assert context_binding["required_for_n_subject"] is False
    assert context_binding["additional_artifact_only"] is True
    assert context_binding["context_is_category_identity"] is False
    assert context_binding["required_consumer_scopes"] == [
        "based_ring_equivalence_context_for_f_or_fr"]
    assert n_binding["id"] != context_binding["id"]

    try:
        REGISTRY.validate_registry(document, require_released=True)
    except ValueError:
        pass
    else:
        raise AssertionError("release-candidate contract acquired authority")

    def mutated(change):
        value = copy.deepcopy(document)
        change(value)
        return value

    rejects(mutated(
        lambda value: value.__setitem__("product_authority", True)),
        "product authority")
    rejects(mutated(
        lambda value: value["base_registry"].__setitem__(
            "semantic_sha256", "0" * 64)), "base drift")
    rejects(mutated(
        lambda value: value["replacement_bindings"][0].__setitem__(
            "equivalence_context_required_for_subject", True)),
        "context made an N-subject premise")
    rejects(mutated(
        lambda value: value["replacement_bindings"][0][
            "validity_proposition_identity_profile"].__setitem__(
                "identity_profile", "n-based-ring-validity-proposition-body@v1")),
        "legacy validity reinterpretation")
    rejects(mutated(
        lambda value: value["replacement_bindings"][0].pop(
            "canonicalization_proposition_identity_profile")),
        "missing canonical proposition")
    rejects(mutated(
        lambda value: value["additional_artifact_bindings"][0].__setitem__(
            "required_for_n_subject", True)),
        "strong context collapsed into N subject")
    rejects(mutated(
        lambda value: value["additional_artifact_bindings"][0].__setitem__(
            "id", "n_coordinates")), "artifact id collision")
    rejects(mutated(
        lambda value: value["open_requirements"].pop()),
        "hidden release blocker")

    print(
        "atlas_subject_artifact_registry_v12_test: separated N validity, "
        "canonicalization, unchanged subject, stronger context, immutable "
        "predecessors, and no-authority controls passed")


if __name__ == "__main__":
    main()
