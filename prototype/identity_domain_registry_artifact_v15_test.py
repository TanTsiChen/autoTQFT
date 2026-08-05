"""Adversarial controls for the receipt-backed C7 result identity."""

import copy

import jsonschema

import canonical_identity as CI
import identity_domain_registry_artifact_v15 as REGISTRY


def rejects(document, label, *, base_document):
    try:
        REGISTRY.validate_registry(document, base_document=base_document)
    except (ValueError, jsonschema.ValidationError):
        return
    raise AssertionError(
        "invalid receipt-backed C7 identity overlay accepted: " + label)


def main():
    document, raw = REGISTRY.load_registry(
        expected_semantic_sha256=REGISTRY.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    assert REGISTRY.registry_semantic_sha256() == (
        REGISTRY.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    assert raw.rstrip(b"\n") == CI.canonical_bytes(document)
    assert document["product_authority"] is False

    base = REGISTRY._load_base()
    assert document["base_registry"] == REGISTRY.base_registry_binding(base)
    effective = REGISTRY.effective_entries(document)
    assert len(effective) == len(REGISTRY._validated_base_entries()) + 1
    entry = document["additional_entries"][0]
    assert entry["namespace"] == "XR"
    assert entry["object_kind"] == (
        "scientific_receipt_backed_context_subject_resolution_result")

    try:
        REGISTRY.validate_registry(document, require_released=True)
    except ValueError:
        pass
    else:
        raise AssertionError(
            "receipt-backed C7 identity acquired released authority")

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
        "claim identity substitution", base_document=base)
    rejects(mutated(
        lambda value: value["open_requirements"].remove(
            "independent_receipt_backed_c6_mathematical_executor")),
        "hidden C6 blocker", base_document=base)
    rejects(mutated(
        lambda value: value["open_requirements"].remove(
            "receipt_backed_support_v3")),
        "hidden support blocker", base_document=base)

    print(
        "identity_domain_registry_artifact_v15_test: immutable v14 base, "
        "one receipt-backed C7 result identity, explicit C6/support/claim "
        "blockers, and no admission/writer/release/product authority passed")


if __name__ == "__main__":
    main()
