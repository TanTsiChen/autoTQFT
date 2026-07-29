"""Science-first controls for the proposal Stage-I atlas profile registry."""

import copy
import json
import os
import tempfile

import jsonschema

import atlas_profile_registry as ATLAS


def rejects(action, label, error_types=(ValueError, jsonschema.ValidationError)):
    try:
        action()
    except error_types:
        return
    raise AssertionError("invalid atlas registry accepted: " + label)


def _write(path, document):
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(document, handle, indent=2, sort_keys=False)
        handle.write("\n")


def _index(rows):
    return {row["id"]: row for row in rows}


def main():
    registry, raw = ATLAS.load_registry()
    assert registry["activation"] == "proposal-only"
    assert registry["registry_version"] == "autotqft-atlas-profiles@proposal-3"
    assert len(registry["subject_kinds"]) == 10
    assert len(registry["categorical_profiles"]) == 9
    assert len(registry["core_predicates"]) == 6
    assert len(registry["core_data"]) == 17
    assert registry["edge_propositions"] == [{
        "id": "registered_positive_scientific_edge",
        "subject_kind": "scientific_edge_key",
        "value_profile": "role-typed-positive-edge-result@v1",
        "nonpositive_semantics":
            "failed_rejected_unresolved_or_absent_edges_are_not_negative_claims",
    }]
    assert len(ATLAS.registry_sha256()) == 64
    rejects(
        lambda: ATLAS.load_registry(require_released=True),
        "proposal registry acquired product authority")

    profiles = _index(registry["categorical_profiles"])
    umtc = profiles["unitary_modular_tensor_category"]
    assert umtc["subject_kind"] == "ribbon_child"
    assert umtc["composition"] == "same_subject_conjunction"
    assert umtc["display_aliases"] == ["UMTC"]
    assert {
        row["profile"] for row in umtc["parent_requirements"]
    } == {
        "modular_category",
        "compatible_unitary_ribbon_category",
    }
    assert all(
        row["subject_binding"] == "same_exact_subject"
        for row in umtc["parent_requirements"])
    assert "pseudo_unitary" not in json.dumps(umtc, sort_keys=True)
    ribbon = profiles["ribbon_fusion_category"]
    assert ribbon["parent_requirements"] == [
        {
            "profile": "balanced_braided_fusion_category",
            "subject_binding": "exact_parent",
        },
        {
            "profile": "spherical_fusion_category",
            "subject_binding": "exact_parent",
        },
    ]

    predicates = _index(registry["core_predicates"])
    assert predicates["commutative_grothendieck_ring"]["subject_kind"] == (
        "based_ring")
    assert predicates["all_simples_self_dual"]["subject_kind"] == (
        "based_ring")
    for item in ("pointed", "integral", "weakly_integral", "pseudo_unitary"):
        assert predicates[item]["subject_kind"] == "fusion_parent"
        assert predicates[item]["false_semantics"] == (
            "affirmative_exact_negation")
    assert "abelian" not in predicates
    assert "has_condensable_boson" not in predicates

    core_data = _index(registry["core_data"])
    assert core_data[
        "order_two_twist_plus_one_invertible_simple_objects"
    ]["applicabilities"] == [{
        "subject_kind": "ribbon_child",
        "requires_profiles": ["ribbon_fusion_category"],
    }]
    assert core_data["simple_categorical_dimensions"][
        "applicabilities"] == [
            {
                "subject_kind": "ribbon_child",
                "requires_profiles": ["ribbon_fusion_category"],
            },
            {
                "subject_kind": "spherical_child",
                "requires_profiles": ["spherical_fusion_category"],
            },
        ]
    assert core_data["modular_data"]["value_profile"] == (
        "exact-convention-bound-modular-data@v1")
    assert core_data["based_ring_identity"]["value_profile"] == (
        "canonical-based-ring-reference@v1")

    # The eight existing discovery-planning profiles must remain an exact
    # projection of the successor semantics.  The ninth UMTC conjunction is
    # deliberately absent from the old planning registry until its exact
    # same-child admission record is implemented.
    discovery = json.load(open(
        os.path.join(os.path.dirname(__file__),
                     "discovery_claim_registry.json"),
        encoding="utf-8"))
    planning_profiles = _index(discovery["categorical_profiles"])
    assert set(planning_profiles) == set(profiles) - {
        "unitary_modular_tensor_category"}
    for profile_id, planning in planning_profiles.items():
        successor = profiles[profile_id]
        assert planning["parents"] == [
            row["profile"] for row in successor["parent_requirements"]]
        assert planning["data_layers"] == successor["primary_data_layers"]
        assert planning["obligations"] == successor["local_obligations"]

    with tempfile.TemporaryDirectory(
            prefix="autotqft-atlas-profile-registry-") as root:
        def mutated(name, mutate):
            document = copy.deepcopy(registry)
            mutate(document)
            path = os.path.join(root, name)
            _write(path, document)
            return path

        duplicate = mutated(
            "duplicate.json",
            lambda document: document["core_predicates"].append(
                copy.deepcopy(document["core_predicates"][0])))
        rejects(lambda: ATLAS.load_registry(duplicate), "duplicate predicate")

        self_release = mutated(
            "self-release.json",
            lambda document: document.update(activation="released"))
        rejects(
            lambda: ATLAS.load_registry(self_release),
            "proposal registry self-released")

        invented_alias = mutated(
            "invented-alias.json",
            lambda document: document["categorical_profiles"][0][
                "display_aliases"].append("MTC"))
        rejects(
            lambda: ATLAS.load_registry(invented_alias),
            "unreviewed categorical alias")

        weakened_predicate_subject = mutated(
            "predicate-without-profile.json",
            lambda document: next(
                row for row in document["core_predicates"]
                if row["id"] == "pseudo_unitary").update(
                    requires_profiles=[]))
        rejects(
            lambda: ATLAS.load_registry(weakened_predicate_subject),
            "fusion-parent predicate lost its profile requirement")

        subject_cycle = mutated(
            "subject-cycle.json",
            lambda document: document["subject_kinds"][1][
                "parent_kinds"].append("fusion_parent"))
        rejects(lambda: ATLAS.load_registry(subject_cycle), "subject cycle")

        wrong_child = mutated(
            "wrong-child.json",
            lambda document: document["categorical_profiles"][-1][
                "parent_requirements"][0].update(
                    subject_binding="exact_parent"))
        rejects(lambda: ATLAS.load_registry(wrong_child), "cross-child UMTC")

        pseudo_substitute = mutated(
            "pseudo-substitute.json",
            lambda document: document["categorical_profiles"][-1][
                "local_obligations"].append("pseudo_unitary"))
        rejects(
            lambda: ATLAS.load_registry(pseudo_substitute),
            "pseudo-unitarity substituted for UMTC")

        missing_f = mutated(
            "missing-f.json",
            lambda document: document["categorical_profiles"][3][
                "primary_data_layers"].remove("associator_f"))
        rejects(lambda: ATLAS.load_registry(missing_f), "missing exact F")

        wrong_twist_subject = mutated(
            "wrong-twist-subject.json",
            lambda document: next(
                row for row in document["core_data"]
                if row["id"] == "ribbon_twist_by_simple")[
                    "applicabilities"][0].update(
                    subject_kind="fusion_parent"))
        rejects(
            lambda: ATLAS.load_registry(wrong_twist_subject),
            "ribbon data promoted to parent")

        false_by_absence = mutated(
            "false-by-absence.json",
            lambda document: document["open_world_semantics"].update(
                absence="false"))
        rejects(
            lambda: ATLAS.load_registry(false_by_absence),
            "open-world absence became false")

        failed_edge_is_negative = mutated(
            "failed-edge-is-negative.json",
            lambda document: document["edge_propositions"][0].update(
                nonpositive_semantics="failed_edge_is_false"))
        rejects(
            lambda: ATLAS.load_registry(failed_edge_is_negative),
            "failed edge attempt became a negative scientific relation")

        external_family = mutated(
            "external-family.json",
            lambda document: document["categorical_profiles"].append({
                "id": "external_wzw_label",
                "subject_kind": "ribbon_child",
                "parent_requirements": [],
                "composition": "base_profile",
                "display_aliases": [],
                "primary_data_layers": [],
                "local_obligations": [],
            }))
        rejects(
            lambda: ATLAS.load_registry(external_family),
            "external label became a categorical profile")

        duplicate_bytes = os.path.join(root, "duplicate-key.json")
        with open(duplicate_bytes, "wb") as handle:
            handle.write(
                b'{"schema":"atlas-profile-registry@v1",'
                b'"schema":"atlas-profile-registry@v1"}')
        rejects(
            lambda: ATLAS.load_registry(duplicate_bytes),
            "duplicate JSON member")

        float_bytes = os.path.join(root, "float.json")
        with open(float_bytes, "wb") as handle:
            handle.write(raw.replace(
                b'"proposal-only"', b'1.5', 1))
        rejects(
            lambda: ATLAS.load_registry(float_bytes),
            "floating-point registry value")

    print(
        "atlas_profile_registry_test: open-world facets, exact subject DAG, "
        "same-child UMTC join, exact N/F/R requirements, core vocabulary, "
        "planning projection, and authority/mutation controls pass")


if __name__ == "__main__":
    main()
