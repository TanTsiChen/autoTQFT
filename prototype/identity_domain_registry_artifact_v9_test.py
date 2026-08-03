"""Adversarial controls for the ADR 0038 runtime/support identity overlay."""

import copy

import jsonschema

import canonical_identity as CI
import identity_domain_registry_artifact_v8 as BASE
import identity_domain_registry_artifact_v9 as REGISTRY


def rejects(document, label, *, base_document):
    try:
        REGISTRY.validate_registry(document, base_document=base_document)
    except (ValueError, jsonschema.ValidationError):
        return
    raise AssertionError("invalid runtime/support identity registry accepted: " + label)


def main():
    document, raw = REGISTRY.load_registry(
        expected_semantic_sha256=REGISTRY.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    assert REGISTRY.registry_semantic_sha256() == (
        REGISTRY.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    assert raw.rstrip(b"\n") == CI.canonical_bytes(document)
    assert document["activation"] == "release-candidate"
    assert document["product_authority"] is False

    base = REGISTRY._load_base()
    assert document["base_registry"] == REGISTRY.base_registry_binding(base)
    base_entries = BASE._effective_entries_without_validation(base)
    effective = REGISTRY.effective_entries(document)
    for entry in base_entries:
        assert entry in effective
    assert len(effective) == len(base_entries) + 3

    profiles = document["additional_entries"]
    resolved = REGISTRY.resolve_profiles(
        document, profiles,
        expected_registry_semantic_sha256=(
            REGISTRY.PROPOSAL_REGISTRY_SEMANTIC_SHA256))
    assert set(resolved) == {
        "scientific-artifact-relation-record-body@v1",
        "scientific-runtime-contract-body@v1",
        "scientific-subject-resolution-record-body@v1",
    }
    assert {row["object_kind"] for row in profiles} == {
        "scientific_artifact_relation_record",
        "scientific_runtime_contract",
        "scientific_subject_resolution_record",
    }
    assert not any(
        forbidden in row["object_kind"]
        for row in profiles
        for forbidden in ("claim", "admission", "writer", "product"))

    try:
        REGISTRY.validate_registry(document, require_released=True)
    except ValueError:
        pass
    else:
        raise AssertionError("release-candidate identities acquired authority")

    def mutated(change):
        value = copy.deepcopy(document)
        change(value)
        return value

    rejects(mutated(
        lambda value: value.__setitem__("product_authority", True)),
        "product authority", base_document=base)
    rejects(mutated(
        lambda value: value["base_registry"].__setitem__(
            "semantic_sha256", "0" * 64)), "base drift",
        base_document=base)
    rejects(mutated(
        lambda value: value["additional_entries"][0].__setitem__(
            "domain", "autotqft.atlas.claim@candidate-v1")),
        "artifact relation changed into claim", base_document=base)
    rejects(mutated(
        lambda value: value["additional_entries"].reverse()),
        "profile order changed", base_document=base)
    rejects(mutated(
        lambda value: value["open_requirements"].pop()),
        "release blocker hidden", base_document=base)

    print(
        "identity_domain_registry_artifact_v9_test: immutable v8 base, three "
        "disjoint support/runtime identities, exact binding, and no-authority "
        "controls passed")


if __name__ == "__main__":
    main()
