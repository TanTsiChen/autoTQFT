"""Science-first controls for Atlas subject and artifact bindings."""

import copy
import json
import os
import tempfile

import jsonschema

import atlas_subject_artifact_registry as REGISTRY


def rejects(action, label):
    try:
        action()
    except (ValueError, jsonschema.ValidationError):
        return
    raise AssertionError("invalid subject/artifact registry accepted: " + label)


def _write(path, document):
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(document, handle, indent=2)
        handle.write("\n")


def main():
    registry, _raw = REGISTRY.load_registry()
    assert registry["activation"] == "proposal-only"
    assert registry["product_authority"] is False
    assert registry["registry_version"] == (
        "autotqft-atlas-subject-artifacts@proposal-10")
    assert len(registry["subject_bindings"]) == 10
    assert len(registry["artifact_bindings"]) == 7
    assert len(registry["profile_artifact_policies"]) == 9
    assert REGISTRY.registry_semantic_sha256() == (
        REGISTRY.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    rejects(
        lambda: REGISTRY.load_registry(require_released=True),
        "proposal registry acquired product authority")

    subjects = {row["id"]: row for row in registry["subject_bindings"]}
    assert [row["parent_kind"] for row in subjects[
        "ribbon_child"]["parent_extractors"]] == [
            "balanced_child", "spherical_child"]
    assert subjects["ribbon_child"]["identity_profile"] == {
        "object_kind": "ribbon_refinement_child",
        "identity_profile": "ribbon-refinement-child-key@v2",
        "equivalence_ruleset":
            "restricted-balanced-and-induced-spherical-child-equivalence@v2",
    }
    assert "ribbon_subject_identity_coordinate_decision" not in (
        registry["open_requirements"])
    assert subjects["scientific_edge_key"]["identity_profile"] == {
        "object_kind": "scientific_edge_key",
        "identity_profile": "scientific-edge-key-body@v1",
        "equivalence_ruleset":
            "exact-edge-profile-key-endpoints-and-context-equality@v1",
    }
    artifacts = {row["id"]: row for row in registry["artifact_bindings"]}
    assert [row["artifact_profile"] for row in artifacts[
        "balanced_coordinates"]["parent_artifact_roles"]] == [
            "pivotal_coordinates", "r_coordinates"]
    assert artifacts["balanced_coordinates"]["endpoint_join_profiles"] == [
        "r-and-induced-pivotal-share-exact-fusion-parent@v1"]
    assert artifacts["compatible_unitary_metric"][
        "endpoint_join_profiles"] == [
            "metric-and-balanced-parent-bind-same-exact-ribbon-child@v1"]
    assert artifacts["scientific_edge_witness"]["subject_kind"] == (
        "scientific_edge_key")
    assert all(
        row["artifact_subject_binding_profile"] ==
        "artifact-body-binds-exact-subject-envelope@v1"
        for row in artifacts.values())
    policies = {
        row["id"]: row
        for row in registry["profile_artifact_policies"]}
    assert policies["compatible_unitary_ribbon_category"][
        "effective_required_artifact_roles"] == [
            {"role": "subject_coordinates",
             "artifact_profile": "balanced_coordinates",
             "value_applicability": "all_exact_values"},
            {"role": "compatible_unitary_witness",
             "artifact_profile": "compatible_unitary_metric",
             "value_applicability": "proved_true_only"},
        ]
    assert policies["unitary_modular_tensor_category"][
        "local_required_artifact_roles"] == [
            {"role": "subject_coordinates",
             "artifact_profile": "balanced_coordinates",
             "value_applicability": "all_exact_values"},
        ]
    assert policies["unitary_modular_tensor_category"][
        "effective_required_artifact_roles"] == [
            {"role": "subject_coordinates",
             "artifact_profile": "balanced_coordinates",
             "value_applicability": "all_exact_values"},
            {"role": "compatible_unitary_witness",
             "artifact_profile": "compatible_unitary_metric",
             "value_applicability": "proved_true_only"},
        ]
    assert REGISTRY.effective_profile_artifact_roles_for_value(
        registry, "unitary_modular_tensor_category", True) == (
            ("subject_coordinates", "balanced_coordinates"),
            ("compatible_unitary_witness", "compatible_unitary_metric"),
        )
    assert REGISTRY.effective_profile_artifact_roles_for_value(
        registry, "unitary_modular_tensor_category", False) == (
            ("subject_coordinates", "balanced_coordinates"),
        )
    assert registry["policy_semantics"][
        "global_nonempty_primary_artifact_rule"] is False
    assert (
        "content_bound_artifact_relation_validator_registry"
        in registry["open_requirements"])
    assert (
        "compatible_unitary_required_root_coalescence"
        not in registry["open_requirements"])
    assert (
        "compatible_unitary_effective_root_runtime_enforcement"
        in registry["open_requirements"])
    assert registry["policy_semantics"][
        "required_role_instance_cardinality"] == {
            "minimum_validated_instances": 1,
            "maximum_validated_instances": None,
        }
    assert registry["policy_semantics"][
        "witness_parent_does_not_substitute_subject_coordinates"] is True
    assert registry["policy_semantics"]["edge_propositions"] == (
        "exact_edge_key_subject_requires_registered_edge_witness")
    defaults = {
        row["id"]: row["required_artifact_profiles"]
        for row in registry["subject_default_artifacts"]}
    assert defaults["scientific_edge_key"] == ["scientific_edge_witness"]

    with tempfile.TemporaryDirectory(
            prefix="autotqft-subject-artifact-") as root:
        def mutated(name, mutate):
            document = copy.deepcopy(registry)
            mutate(document)
            path = os.path.join(root, name)
            _write(path, document)
            return path

        dropped_ribbon_parent = mutated(
            "dropped-ribbon-parent.json",
            lambda document: document["subject_bindings"][6][
                "parent_extractors"].pop())
        rejects(
            lambda: REGISTRY.load_registry(dropped_ribbon_parent),
            "ribbon subject lost spherical parent")

        incomplete_f = mutated(
            "incomplete-f.json",
            lambda document: document["artifact_bindings"][2][
                "parent_artifact_roles"].clear())
        rejects(
            lambda: REGISTRY.load_registry(incomplete_f),
            "F artifact lost complete N closure")

        type_only_balanced = mutated(
            "type-only-balanced.json",
            lambda document: document["artifact_bindings"][0].update(
                endpoint_join_profiles=[]))
        rejects(
            lambda: REGISTRY.load_registry(type_only_balanced),
            "balanced artifacts lost their exact common-F-parent join")

        detached_metric = mutated(
            "detached-metric.json",
            lambda document: document["artifact_bindings"][1][
                "parent_artifact_roles"][0].update(
                    subject_relation_profile=
                        "arbitrary-same-type-parent@v1"))
        rejects(
            lambda: REGISTRY.load_registry(detached_metric),
            "metric witness became detachable from its exact ribbon child")

        missing_metric = mutated(
            "missing-metric.json",
            lambda document: document["profile_artifact_policies"][2][
                "local_required_artifact_roles"].pop())
        rejects(
            lambda: REGISTRY.load_registry(missing_metric),
            "compatible unitarity lost positive metric witness")

        missing_edge_witness = mutated(
            "missing-edge-witness.json",
            lambda document: next(
                row for row in document["subject_default_artifacts"]
                if row["id"] == "scientific_edge_key")[
                    "required_artifact_profiles"].clear())
        rejects(
            lambda: REGISTRY.load_registry(missing_edge_witness),
            "positive edge lost its exact witness requirement")

        hidden_umtc_metric = mutated(
            "hidden-umtc-metric.json",
            lambda document: document["profile_artifact_policies"][8][
                "effective_required_artifact_roles"].pop())
        rejects(
            lambda: REGISTRY.load_registry(hidden_umtc_metric),
            "UMTC effective closure hid inherited metric witness")

        witness_substitutes_coordinates = mutated(
            "witness-substitutes-coordinates.json",
            lambda document: document["profile_artifact_policies"][2].update(
                effective_required_artifact_roles=[{
                    "role": "compatible_unitary_witness",
                    "artifact_profile": "compatible_unitary_metric",
                    "value_applicability": "proved_true_only",
                }]))
        rejects(
            lambda: REGISTRY.load_registry(witness_substitutes_coordinates),
            "metric witness parent substituted for coordinate anchor")

        global_nonempty = mutated(
            "global-nonempty.json",
            lambda document: document["policy_semantics"].update(
                global_nonempty_primary_artifact_rule=True))
        rejects(
            lambda: REGISTRY.load_registry(global_nonempty),
            "profile-specific artifact policy became a global heuristic")

        bounded_required_role = mutated(
            "bounded-required-role.json",
            lambda document: document["policy_semantics"][
                "required_role_instance_cardinality"].update(
                    maximum_validated_instances=1))
        rejects(
            lambda: REGISTRY.load_registry(bounded_required_role),
            "artifact-instance count imposed an arbitrary upper bound")

        arbitrary_artifact_selection = mutated(
            "arbitrary-artifact-selection.json",
            lambda document: document["policy_semantics"].update(
                distinct_artifact_instances="select_one"))
        rejects(
            lambda: REGISTRY.load_registry(arbitrary_artifact_selection),
            "distinct exact presentations could be discarded")

        disconnected_additional = mutated(
            "disconnected-additional.json",
            lambda document: document["policy_semantics"].update(
                additional_artifacts="retain_without_relation"))
        rejects(
            lambda: REGISTRY.load_registry(disconnected_additional),
            "unconnected additional artifacts entered admitted closure")

        absent_witness_is_negative = mutated(
            "absent-witness-is-negative.json",
            lambda document: document["policy_semantics"].update(
                positive_witness_absence="proved_negative"))
        rejects(
            lambda: REGISTRY.load_registry(absent_witness_is_negative),
            "absence of a positive witness became a negative verdict")

        metric_required_for_false = mutated(
            "metric-required-for-false.json",
            lambda document: document["profile_artifact_policies"][2][
                "local_required_artifact_roles"][1].update(
                    value_applicability="all_exact_values"))
        rejects(
            lambda: REGISTRY.load_registry(metric_required_for_false),
            "positive metric witness became mandatory for a proved negative")

        detached_identity = mutated(
            "detached-identity.json",
            lambda document: document["identity_domain_registry"].update(
                semantic_sha256="0" * 64))
        rejects(
            lambda: REGISTRY.load_registry(detached_identity),
            "artifact contract detached from identity authority")

    print(
        "atlas_subject_artifact_registry_test: exact subject DAG, unique "
        "identity authority, compiled role closure, unbounded retained "
        "artifact instances, declared N/F/R/refinement endpoint joins, metric "
        "same-child binding, and profile-specific policy controls pass")


if __name__ == "__main__":
    main()
