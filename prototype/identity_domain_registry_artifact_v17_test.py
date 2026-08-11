"""Adversarial controls for scalar/A1 release-basis identity profiles."""

import copy

import jsonschema

import canonical_identity as CI
import identity_domain_registry_artifact_v17 as REGISTRY


def rejects(document, label, *, base_document):
    try:
        REGISTRY.validate_registry(document, base_document=base_document)
    except (ValueError, jsonschema.ValidationError):
        return
    raise AssertionError(
        "invalid scalar/A1 release-basis identity overlay accepted: " + label)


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
    assert len(effective) == len(REGISTRY._validated_base_entries()) + 8
    added = document["additional_entries"]
    assert {row["namespace"] for row in added} == {
        "CFI", "CRI", "RAS", "RCM", "RPD", "RRM", "RSC", "RSP",
    }
    math = {
        row["object_kind"]: row for row in added
        if row["object_kind"] in {
            "scientific_fusion_category_mathematical_identity",
            "scientific_braided_category_mathematical_identity",
        }
    }
    assert math[
        "scientific_fusion_category_mathematical_identity"
    ]["equivalence_ruleset"] == "equivalence@v1"
    assert math[
        "scientific_braided_category_mathematical_identity"
    ]["equivalence_ruleset"] == "equivalence@v1-joint-fr-gauge@2"

    try:
        REGISTRY.validate_registry(document, require_released=True)
    except ValueError:
        pass
    else:
        raise AssertionError(
            "scalar/A1 release-basis identities acquired release authority")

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
        "missing release-basis identity", base_document=base)
    rejects(mutated(
        lambda value: value["additional_entries"][0].__setitem__(
            "domain", "autotqft.category.evidence-contaminated@candidate-v1")),
        "mathematical domain substitution", base_document=base)
    rejects(mutated(
        lambda value: value["open_requirements"].remove(
            "fresh_scalar_a1_release_assurance_execution")),
        "hidden fresh-execution blocker", base_document=base)
    rejects(mutated(
        lambda value: value["open_requirements"].remove(
            "scalar_a1_release_current_scope_and_writer")),
        "hidden current/writer blocker", base_document=base)

    profiles = [{
        "object_kind": row["object_kind"],
        "identity_profile": row["identity_profile"],
        "equivalence_ruleset": row["equivalence_ruleset"],
    } for row in added]
    resolved = REGISTRY.resolve_profiles(
        document, profiles,
        expected_registry_semantic_sha256=
            REGISTRY.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    assert len(resolved) == 8

    print(
        "identity_domain_registry_artifact_v17_test: separate F/R "
        "mathematical identity, manifest, assurance, membership, pair, scope, "
        "and partition domains; exact v16 base; explicit activation blockers; "
        "and no released/current/writer/product authority passed")


if __name__ == "__main__":
    main()
