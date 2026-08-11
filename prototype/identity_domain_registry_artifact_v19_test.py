"""Adversarial controls for selected-proposal origin-support identities."""

import copy

import jsonschema

import canonical_identity as CI
import identity_domain_registry_artifact_v19 as REGISTRY


def rejects(document, label, *, base_document):
    try:
        REGISTRY.validate_registry(document, base_document=base_document)
    except (ValueError, jsonschema.ValidationError):
        return
    raise AssertionError("invalid origin-support identity overlay: " + label)


def main():
    document, raw = REGISTRY.load_registry(
        expected_semantic_sha256=
            REGISTRY.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    assert raw.rstrip(b"\n") == CI.canonical_bytes(document)
    assert document["product_authority"] is False
    base = REGISTRY._load_base()
    assert document["base_registry"] == REGISTRY.base_registry_binding(base)
    assert len(REGISTRY.effective_entries(document)) == (
        len(REGISTRY._validated_base_entries()) + 2)
    assert {row["namespace"] for row in document["additional_entries"]} == {
        "ROS", "ROQ"}

    try:
        REGISTRY.validate_registry(document, require_released=True)
    except ValueError:
        pass
    else:
        raise AssertionError("origin-support identities acquired release authority")

    def mutated(change):
        value = copy.deepcopy(document)
        change(value)
        return value

    rejects(mutated(
        lambda value: value.__setitem__("product_authority", True)),
        "product authority", base_document=base)
    rejects(mutated(
        lambda value: value["additional_entries"].pop()),
        "missing support identity", base_document=base)
    rejects(mutated(
        lambda value: value["additional_entries"][0].__setitem__(
            "object_kind", "scientific_category_identity")),
        "mathematical identity contamination", base_document=base)
    rejects(mutated(
        lambda value: value["open_requirements"].remove(
            "fresh_independent_selected_proposal_origin_projection_replay")),
        "hidden independent replay requirement", base_document=base)

    profiles = [{
        "object_kind": row["object_kind"],
        "identity_profile": row["identity_profile"],
        "equivalence_ruleset": row["equivalence_ruleset"],
    } for row in document["additional_entries"]]
    assert len(REGISTRY.resolve_profiles(
        document, profiles,
        expected_registry_semantic_sha256=
            REGISTRY.PROPOSAL_REGISTRY_SEMANTIC_SHA256)) == 2
    print(
        "identity_domain_registry_artifact_v19_test: immutable v18 base, "
        "separate operational origin-support/coverage identities, explicit "
        "independent-replay blocker, and no release authority passed")


if __name__ == "__main__":
    main()
