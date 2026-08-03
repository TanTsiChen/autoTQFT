"""Adversarial controls for ADR 0038 assurance/admission identities."""

import copy

import jsonschema

import canonical_identity as CI
import identity_domain_registry_artifact_v9 as BASE
import identity_domain_registry_artifact_v10 as REGISTRY


def rejects(document, label, *, base_document):
    try:
        REGISTRY.validate_registry(document, base_document=base_document)
    except (ValueError, jsonschema.ValidationError):
        return
    raise AssertionError("invalid assurance/admission identity overlay: " + label)


def main():
    document, raw = REGISTRY.load_registry(
        expected_semantic_sha256=REGISTRY.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    assert REGISTRY.registry_semantic_sha256() == (
        REGISTRY.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    assert raw.rstrip(b"\n") == CI.canonical_bytes(document)
    assert document["product_authority"] is False

    base = REGISTRY._load_base()
    assert document["base_registry"] == REGISTRY.base_registry_binding(base)
    base_entries = BASE._effective_entries_without_validation(base)
    effective = REGISTRY.effective_entries(document)
    assert all(entry in effective for entry in base_entries)
    assert len(effective) == len(base_entries) + 3

    resolved = REGISTRY.resolve_profiles(
        document, document["additional_entries"],
        expected_registry_semantic_sha256=
            REGISTRY.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    assert set(resolved) == {
        "scientific-record-admission-manifest-body@v1",
        "scientific-record-admission-receipt-body@v1",
        "scientific-successor-assurance-bundle-body@v1",
    }
    assert not any(
        forbidden in row["object_kind"]
        for row in document["additional_entries"]
        for forbidden in ("state", "writer", "product", "migration"))

    try:
        REGISTRY.validate_registry(document, require_released=True)
    except ValueError:
        pass
    else:
        raise AssertionError("admission identity overlay acquired authority")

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
            "object_kind", "scientific_record_state_fold")),
        "unreviewed state identity", base_document=base)
    rejects(mutated(
        lambda value: value["additional_entries"].reverse()),
        "entry order", base_document=base)
    rejects(mutated(
        lambda value: value["open_requirements"].pop()),
        "hidden blocker", base_document=base)

    print(
        "identity_domain_registry_artifact_v10_test: immutable v9 base, "
        "three disjoint assurance/admission identities, exact binding, and "
        "no-state/writer/authority controls passed")


if __name__ == "__main__":
    main()
