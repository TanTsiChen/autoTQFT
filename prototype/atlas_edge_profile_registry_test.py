"""Adversarial controls for the proposal-only MC-5 edge registry."""

import copy
import json
import os
import tempfile

import jsonschema

import atlas_edge_profile_registry as EDGES


def rejects(action, label):
    try:
        action()
    except (ValueError, jsonschema.ValidationError):
        return
    raise AssertionError("invalid edge registry accepted: " + label)


def _write(path, document):
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(document, handle, indent=2)
        handle.write("\n")


def main():
    registry, _raw = EDGES.load_registry(
        expected_semantic_sha256=EDGES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    assert registry["activation"] == "proposal-only"
    assert registry["product_authority"] is False
    assert registry["registry_version"] == (
        "autotqft-atlas-edge-profiles@proposal-3")
    assert len(registry["endpoint_profiles"]) == 8
    assert len(registry["edge_profiles"]) == 8
    rejects(
        lambda: EDGES.load_registry(require_released=True),
        "proposal registry acquired product authority")

    profiles = {row["id"]: row for row in registry["edge_profiles"]}
    assert "equivalent_to@v1" not in profiles
    for profile_id in (
            "monoidal_deligne_product_equivalence@v1",
            "braided_deligne_product_equivalence@v1",
            "ribbon_deligne_product_equivalence@v1"):
        factor = profiles[profile_id]["key_roles"][0]
        assert factor["canonicalization"] == "canonical_multiset"
        assert factor["maximum"] is None
        assert factor["distinct_endpoints"] is False
        assert "repeated_factor_multiplicity_preserved" in (
            profiles[profile_id]["operation_laws"])
    for profile_id in (
            "external_record_exact_category_mapping@v1",
            "external_record_invariant_agreement@v1"):
        assert profiles[profile_id]["authority_scope"] == (
            "validation_annex_only")
    assert registry["global_semantics"][
        "exact_equivalence_resolves_identity_not_relation"] is True
    assert registry["global_semantics"][
        "capability_implies_relation_completeness"] is False
    assert registry["global_semantics"][
        "claim_record_is_edge_record_identity"] is True

    with tempfile.TemporaryDirectory(
            prefix="autotqft-edge-profile-registry-") as root:
        def mutated(name, mutate):
            document = copy.deepcopy(registry)
            mutate(document)
            path = os.path.join(root, name)
            _write(path, document)
            return path

        self_release = mutated(
            "self-release.json",
            lambda document: document.update(activation="released"))
        rejects(
            lambda: EDGES.load_registry(self_release),
            "proposal self-release")

        erased_multiplicity = mutated(
            "erased-multiplicity.json",
            lambda document: document["edge_profiles"][0]["key_roles"][0].update(
                distinct_endpoints=True))
        rejects(
            lambda: EDGES.load_registry(erased_multiplicity),
            "Deligne multiplicity erased")

        external_escape = mutated(
            "external-escape.json",
            lambda document: document["edge_profiles"][2].update(
                authority_scope="product_construction_lineage"))
        rejects(
            lambda: EDGES.load_registry(external_escape),
            "external mapping escaped the annex")

        shortcut = mutated(
            "shortcut.json",
            lambda document: document["edge_profiles"][4].update(
                evidence_policy="family_label_match@v1"))
        rejects(
            lambda: EDGES.load_registry(shortcut),
            "construction evidence weakened to a family label")

        invented_equivalence_edge = mutated(
            "equivalent-to.json",
            lambda document: document["edge_profiles"].append({
                **copy.deepcopy(document["edge_profiles"][1]),
                "id": "equivalent_to@v1",
            }))
        invented = json.load(open(invented_equivalence_edge, encoding="utf-8"))
        invented["edge_profiles"].sort(key=lambda row: row["id"])
        _write(invented_equivalence_edge, invented)
        rejects(
            lambda: EDGES.load_registry(invented_equivalence_edge),
            "exact equivalence became a catalogue relation")

    print(
        "atlas_edge_profile_registry_test: exact typed profiles, Deligne "
        "multiplicity, reverse scope, external-annex isolation, identity-not-"
        "relation semantics, and proposal authority controls pass")


if __name__ == "__main__":
    main()
