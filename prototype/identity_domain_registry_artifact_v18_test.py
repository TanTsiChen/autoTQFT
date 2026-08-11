"""Adversarial controls for assurance-qualification identity profiles."""

import copy

import jsonschema

import canonical_identity as CI
import identity_domain_registry_artifact_v18 as REGISTRY


def rejects(document, label, *, base_document):
    try:
        REGISTRY.validate_registry(document, base_document=base_document)
    except (ValueError, jsonschema.ValidationError):
        return
    raise AssertionError(
        "invalid assurance-qualification identity overlay accepted: " +
        label)


def main():
    document, raw = REGISTRY.load_registry(
        expected_semantic_sha256=
            REGISTRY.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    assert REGISTRY.registry_semantic_sha256() == (
        REGISTRY.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    assert raw.rstrip(b"\n") == CI.canonical_bytes(document)
    assert document["product_authority"] is False

    base = REGISTRY._load_base()
    assert document["base_registry"] == REGISTRY.base_registry_binding(base)
    effective = REGISTRY.effective_entries(document)
    assert len(effective) == len(REGISTRY._validated_base_entries()) + 2
    assert {row["namespace"] for row in document["additional_entries"]} == {
        "RPQ", "RSQ"}

    try:
        REGISTRY.validate_registry(document, require_released=True)
    except ValueError:
        pass
    else:
        raise AssertionError(
            "assurance-qualification identities acquired release authority")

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
        lambda value: value["additional_entries"].pop()),
        "missing qualification identity", base_document=base)
    rejects(mutated(
        lambda value: value["additional_entries"][0].__setitem__(
            "domain", "autotqft.category.mathematical-contamination@v1")),
        "qualification domain substitution", base_document=base)
    rejects(mutated(
        lambda value: value["open_requirements"].remove(
            "fresh_released_assurance_for_pair_partition_qualification")),
        "hidden fresh-assurance requirement", base_document=base)

    profiles = [{
        "object_kind": row["object_kind"],
        "identity_profile": row["identity_profile"],
        "equivalence_ruleset": row["equivalence_ruleset"],
    } for row in document["additional_entries"]]
    resolved = REGISTRY.resolve_profiles(
        document, profiles,
        expected_registry_semantic_sha256=
            REGISTRY.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    assert len(resolved) == 2

    print(
        "identity_domain_registry_artifact_v18_test: exact v17 base, "
        "separate pair/partition assurance-qualification domains, explicit "
        "fresh-release blockers, and no released/product authority passed")


if __name__ == "__main__":
    main()
