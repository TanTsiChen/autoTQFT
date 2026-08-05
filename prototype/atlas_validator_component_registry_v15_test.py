"""Adversarial controls for the receipt-backed C7 component overlay."""

import copy

import jsonschema

import atlas_fr_receipt_backed_subject as SUBJECT
import atlas_validator_component_registry_v15 as REGISTRY
import canonical_identity as CI


def rejects(document, label):
    try:
        REGISTRY.validate_registry(document)
    except (ValueError, jsonschema.ValidationError):
        return
    raise AssertionError(
        "invalid receipt-backed C7 component registry accepted: " + label)


def main():
    document, raw = REGISTRY.load_registry(
        expected_semantic_sha256=REGISTRY.REGISTRY_SEMANTIC_SHA256)
    assert REGISTRY.registry_semantic_sha256() == (
        REGISTRY.REGISTRY_SEMANTIC_SHA256)
    assert raw.rstrip(b"\n") == CI.canonical_bytes(document)
    assert document["product_authority"] is False
    row = document["supplemental_components"][0]
    assert row["role"] == REGISTRY.ROLE
    assert row["supported_scopes"] == list(REGISTRY.SCOPES)
    assert row["entrypoint"] == {
        "module": "atlas_fr_receipt_backed_subject",
        "callable": "resolve_subject_from_receipt",
    }
    assert "prototype/jl/atlas_fr_receipt_backed_subject_driver.jl" in (
        row["dependency_paths"])
    assert (
        "prototype/schemas/"
        "scientific_verification_receipt_adapter_record_v1_candidate."
        "schema.json" in row["dependency_paths"])
    assert {
        "combined_receipt_and_successor_runtime_contract",
        "receipt_backed_claim_v2",
        "receipt_backed_support_v3",
    }.isdisjoint(document["release_blockers"])
    assert {
        "human_immutable_rule_release_review",
        "independent_receipt_backed_c6_mathematical_executor",
        "released_receipt_backed_claim_assurance_and_admission",
        "runtime_environment_attestation_for_receipt_backed_c7",
    }.issubset(document["release_blockers"])

    for scope in REGISTRY.SCOPES:
        resolver = REGISTRY.resolve_component(
            REGISTRY.ROLE, scope=scope, registry=document)
        assert resolver is SUBJECT.resolve_subject_from_receipt
        binding = REGISTRY.component_binding(
            REGISTRY.ROLE, scope=scope, registry=document)
        REGISTRY.validate_component_binding(
            binding, REGISTRY.ROLE, scope=scope, registry=document)
        assert binding["payload"]["released_authority"] is False
        assert binding["payload"]["product_authority"] is False

    try:
        REGISTRY.resolve_component(
            REGISTRY.ROLE, scope=REGISTRY.F_SCOPE,
            registry=document, require_released=True)
    except ValueError:
        pass
    else:
        raise AssertionError(
            "receipt-backed C7 component acquired released authority")

    def mutated(change):
        value = copy.deepcopy(document)
        change(value)
        return value

    rejects(mutated(
        lambda value: value.__setitem__("product_authority", True)),
        "product authority")
    rejects(mutated(
        lambda value: value["base_registry"].__setitem__(
            "semantic_sha256", "0" * 64)),
        "base registry drift")
    rejects(mutated(
        lambda value: value["supplemental_components"][0][
            "supported_scopes"].pop()),
        "missing R scope")
    rejects(mutated(
        lambda value: value["release_blockers"].remove(
            "independent_receipt_backed_c6_mathematical_executor")),
        "hidden independent C6 blocker")
    rejects(mutated(
        lambda value: value["supplemental_components"][0].__setitem__(
            "semantic_contract", "receipt-is-admission")),
        "changed scientific contract")

    print(
        "atlas_validator_component_registry_v15_test: immutable v14 base, "
        "separate receipt-backed F/R scopes, complete source closure, exact "
        "entrypoint/binding replay, completed Runtime/support/claim "
        "implementation accounting, explicit C6/release blockers, and no "
        "released/writer/product authority passed")


if __name__ == "__main__":
    main()
