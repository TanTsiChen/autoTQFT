"""Adversarial controls for the CR-1 presentation-evidence identity."""

import copy

import jsonschema

import canonical_identity as CI
import identity_domain_registry_artifact_v14 as REGISTRY


def rejects(document, label, *, base_document):
    try:
        REGISTRY.validate_registry(document, base_document=base_document)
    except (ValueError, jsonschema.ValidationError):
        return
    raise AssertionError(
        "invalid CR-1 receipt-adapter identity overlay accepted: " + label)


def main():
    document, raw = REGISTRY.load_registry(
        expected_semantic_sha256=REGISTRY.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    assert REGISTRY.registry_semantic_sha256() == (
        REGISTRY.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    assert raw.rstrip(b"\n") == CI.canonical_bytes(document)
    assert document["product_authority"] is False

    base = REGISTRY._load_base()
    assert document["base_registry"] == REGISTRY.base_registry_binding(base)
    base_entries = REGISTRY._validated_base_entries()
    effective = REGISTRY.effective_entries(document)
    assert all(entry in effective for entry in base_entries)
    assert len(effective) == len(base_entries) + 1

    resolved = REGISTRY.resolve_profiles(
        document, document["additional_entries"],
        expected_registry_semantic_sha256=
            REGISTRY.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    assert set(resolved) == {
        "scientific-verification-receipt-adapter-record-body@v1"}
    entry = document["additional_entries"][0]
    assert entry["object_kind"] == (
        "scientific_verification_receipt_adapter_record")
    assert entry["namespace"] == "VRA"
    assert all(
        forbidden not in entry["object_kind"]
        for forbidden in (
            "claim", "admission", "state", "assembly", "writer",
            "release", "product"))

    try:
        REGISTRY.validate_registry(document, require_released=True)
    except ValueError:
        pass
    else:
        raise AssertionError(
            "CR-1 receipt-adapter identity acquired released authority")

    def mutated(change):
        value = copy.deepcopy(document)
        change(value)
        return value

    rejects(mutated(
        lambda value: value.__setitem__("product_authority", True)),
        "product authority", base_document=base)
    rejects(mutated(
        lambda value: value["base_registry"].__setitem__(
            "semantic_sha256", "0" * 64)),
        "base drift", base_document=base)
    rejects(mutated(
        lambda value: value["additional_entries"][0].__setitem__(
            "object_kind", "scientific_successor_claim")),
        "scientific-claim identity", base_document=base)
    rejects(mutated(
        lambda value: value["additional_entries"][0].__setitem__(
            "namespace", "CL")),
        "claim namespace", base_document=base)
    rejects(mutated(
        lambda value: value["open_requirements"].remove(
            "successor_claim_consumes_receipt_adapter")),
        "hidden downstream claim blocker", base_document=base)
    rejects(mutated(
        lambda value: value["open_requirements"].remove(
            "successor_receipt_adapter_assurance_and_admission")),
        "hidden assurance/admission blocker", base_document=base)

    print(
        "identity_domain_registry_artifact_v14_test: immutable v13 base, "
        "one disjoint presentation-evidence identity, exact canonical "
        "binding, explicit downstream blockers, and no scientific-claim/"
        "admission/writer/release/product authority controls passed")


if __name__ == "__main__":
    main()
