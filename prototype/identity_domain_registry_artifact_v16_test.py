"""Adversarial controls for layered category-v2 identity profiles."""

import copy

import jsonschema

import canonical_identity as CI
import identity_domain_registry_artifact_v16 as REGISTRY


def rejects(document, label, *, base_document):
    try:
        REGISTRY.validate_registry(document, base_document=base_document)
    except (ValueError, jsonschema.ValidationError):
        return
    raise AssertionError(
        "invalid layered category-v2 identity overlay accepted: " + label)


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
    assert len(effective) == len(REGISTRY._validated_base_entries()) + 5
    assert {row["object_kind"] for row in document["additional_entries"]} == {
        "scientific_candidate_evidence_manifest",
        "scientific_category_membership",
        "scientific_category_pair_disposition",
        "scientific_selected_category_scope",
        "scientific_selected_scope_category_partition",
    }
    assert {row["namespace"] for row in document["additional_entries"]} == {
        "CEM", "CM2", "CPD2", "CSS2", "CSP2",
    }

    try:
        REGISTRY.validate_registry(document, require_released=True)
    except ValueError:
        pass
    else:
        raise AssertionError("category-v2 identities acquired release authority")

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
        "missing partition identity", base_document=base)
    rejects(mutated(
        lambda value: value["additional_entries"][0].__setitem__(
            "namespace", "CM2")),
        "namespace substitution", base_document=base)
    rejects(mutated(
        lambda value: value["additional_entries"][0].__setitem__(
            "equivalence_ruleset", "equivalence@v2")),
        "schema/ruleset collapse", base_document=base)
    rejects(mutated(
        lambda value: value["open_requirements"].remove(
            "general_matrix_category_quotient_identity")),
        "hidden matrix blocker", base_document=base)
    rejects(mutated(
        lambda value: value["open_requirements"].remove(
            "released_current_view_and_guarded_writer")),
        "hidden writer blocker", base_document=base)

    profiles = [
        {
            "object_kind": row["object_kind"],
            "identity_profile": row["identity_profile"],
            "equivalence_ruleset": row["equivalence_ruleset"],
        }
        for row in document["additional_entries"]
    ]
    assert set(REGISTRY.resolve_profiles(
        document, profiles,
        expected_registry_semantic_sha256=(
            REGISTRY.PROPOSAL_REGISTRY_SEMANTIC_SHA256))) == {
                row["identity_profile"]
                for row in document["additional_entries"]
            }

    print(
        "identity_domain_registry_artifact_v16_test: immutable v15 base, "
        "five layered category-v2 identities, explicit matrix/current/writer "
        "blockers, schema-ruleset separation, and no authority passed")


if __name__ == "__main__":
    main()
