"""Adversarial controls for the compiled successor artifact contract."""

import copy

import jsonschema

import atlas_subject_artifact_effective_v12 as EFFECTIVE


def rejects_document(document, label):
    try:
        EFFECTIVE.validate_registry(document)
    except (ValueError, jsonschema.ValidationError):
        return
    raise AssertionError("invalid effective contract accepted: " + label)


def rejects_compile(documents, label):
    try:
        EFFECTIVE._compile(documents)
    except ValueError:
        return
    raise AssertionError("invalid successor closure compiled: " + label)


def main():
    document, _raw = EFFECTIVE.load_registry(
        expected_semantic_sha256=
            EFFECTIVE.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    assert document["activation"] == "release-candidate"
    assert document["product_authority"] is False
    assert len(document["source_registry_closure"]) == 12
    assert [row["id"] for row in document["artifact_bindings"]] == sorted(
        row["id"] for row in document["artifact_bindings"])
    assert len(document["artifact_bindings"]) == 8
    assert len(document["artifact_record_identity_profiles"]) == 8

    n_binding = EFFECTIVE.artifact_binding(document, "n_coordinates")
    n_profile = EFFECTIVE.artifact_record_identity_profile(
        document, "n_coordinates")
    context = EFFECTIVE.artifact_binding(
        document, "based_ring_equivalence_context")
    assert n_binding["validity_proposition_identity_profile"][
        "identity_profile"] == "n-based-ring-validity-proposition-body@v2"
    assert n_profile["identity_profile"] == (
        "complete-n-logical-coordinate-presentation@v2")
    assert context["required_for_n_subject"] is False
    assert context["additional_artifact_only"] is True
    assert {
        row["id"] for row in document["legacy_compatibility_dispositions"]
    } == {
        "balanced_coordinates", "f_coordinates", "n_coordinates",
        "pivotal_coordinates", "r_coordinates",
    }

    try:
        EFFECTIVE.validate_registry(document, require_released=True)
    except ValueError:
        pass
    else:
        raise AssertionError("compiled candidate acquired release authority")

    def mutated(change):
        value = copy.deepcopy(document)
        change(value)
        return value

    rejects_document(mutated(
        lambda value: value.__setitem__("product_authority", True)),
        "product authority")
    rejects_document(mutated(
        lambda value: value["source_registry_closure"][0].__setitem__(
            "semantic_sha256", "0" * 64)), "source digest drift")
    rejects_document(mutated(
        lambda value: value["artifact_bindings"].pop()),
        "missing effective artifact")
    rejects_document(mutated(
        lambda value: value["artifact_bindings"][1].__setitem__(
            "required_for_n_subject", True)),
        "context made an N-subject premise")
    rejects_document(mutated(
        lambda value: value["artifact_record_identity_profiles"][4][
            "identity_profile"].__setitem__(
                "identity_profile", "complete-n-primary-artifact-body@v1")),
        "legacy artifact reinterpretation")
    rejects_document(mutated(
        lambda value: value["legacy_compatibility_dispositions"].pop()),
        "unaccounted legacy class")
    rejects_document(mutated(
        lambda value: value["open_requirements"].pop()),
        "hidden release blocker")

    sources = EFFECTIVE._default_documents()

    def source_mutation(module, change):
        values = {
            source_module: copy.deepcopy(source_document)
            for source_module, source_document in sources.items()}
        change(values[module])
        return values

    rejects_compile(source_mutation(
        EFFECTIVE.V3,
        lambda value: value["additional_replacement_bindings"][0].__setitem__(
            "id", "unknown_f_artifact")), "replacement without predecessor")
    rejects_compile(source_mutation(
        EFFECTIVE.V12,
        lambda value: value["additional_artifact_bindings"][0].__setitem__(
            "id", "n_coordinates")), "additional id collision")
    rejects_compile(source_mutation(
        EFFECTIVE.V12,
        lambda value: value["additional_artifact_bindings"][0][
            "parent_artifact_roles"][0].__setitem__(
                "artifact_profile", "unknown_parent")),
        "unknown parent artifact")
    rejects_compile(source_mutation(
        EFFECTIVE.V12,
        lambda value: value["base_registry"].__setitem__(
            "semantic_sha256", "0" * 64)), "broken successor chain")

    print(
        "atlas_subject_artifact_effective_v12_test: exact 12-registry "
        "closure, eight effective artifacts, record identities, legacy "
        "dispositions, mutation controls, and no-authority boundary passed")


if __name__ == "__main__":
    main()
