"""Scientific controls for one scalar balanced/ribbon semantic child.

The local resolver is tested against the independently persisted full Z3
refinement bundle, not merely against its own implementation.  A V4 control
also distinguishes the braided-parent stabilizer from the larger fusion-ring
automorphism group.  Runtime measurements are diagnostics, never acceptance
criteria.
"""

import copy
import os
import subprocess
import time

import jsonschema

import atlas_balanced_primary_artifact as BALANCED
import atlas_balanced_primary_artifact_test as BALANCED_TEST
import atlas_balanced_scalar_subject as SUBJECT
import atlas_f_primary_artifact as F
import atlas_f_primary_artifact_test as F_TEST
import atlas_r_primary_artifact as R
import atlas_refinement_subject_identity as WRAPPERS
import atlas_subject_artifact_registry_v10 as CONTRACT
import atlas_validator_component_current_candidate as COMPONENT_DESCRIPTORS
import atlas_validator_component_current_runtime as COMPONENT_RUNTIME
import canonical_identity as CI
import db_schema as DBS
import scalar_refinement_artifact as REFINEMENT


HERE = os.path.dirname(os.path.abspath(__file__))
Z3_FIXTURE = os.path.join(
    HERE, "fixtures", "scalar_refinement_z3.artifact.proposal.json")


def rejects(action, label):
    try:
        action()
    except (
            ValueError, RuntimeError, jsonschema.ValidationError,
            subprocess.CalledProcessError):
        return
    raise AssertionError(
        "invalid scalar balanced subject behavior accepted: " + label)


def _same(left, right):
    return (
        left["id"] == right["id"] and
        CI.compare_identity_for_write(left, right))


def _complete_parent_from_spec(spec):
    n_parent, n_proposition = F_TEST._n_from_spec(spec)
    f_document = F.blob_document_from_spec_v3(spec, n_parent)
    f_decoding = F.decode_f_blob(CI.canonical_bytes(f_document))
    f_proposition = F.build_validity_proposition(
        f_decoding["logical_presentation"], n_proposition)
    assert f_proposition["payload"]["outcome"] == "PROVED_VALID"
    r_document = R.blob_document_from_spec_v3(
        spec, f_decoding["logical_presentation"])
    r_decoding = R.decode_r_blob(CI.canonical_bytes(r_document))
    r_proposition = R.build_validity_proposition(
        r_decoding["logical_presentation"], f_proposition)
    assert r_proposition["payload"]["outcome"] == "PROVED_VALID"
    return r_decoding["logical_presentation"], r_proposition


def _balanced_proposition(r_parent, r_proposition, coordinates):
    _document, _raw, decoding = BALANCED_TEST._balanced(
        r_parent, coordinates)
    proposition = BALANCED.build_validity_proposition(
        decoding["logical_presentation"], r_proposition)
    assert proposition["payload"]["outcome"] == "PROVED_VALID"
    return proposition


def _semion_proposition():
    positive_i = {
        "coeffs": [1, 0, 1],
        "root_order": "real_imag_lex_exact@v1",
        "root_index": 2,
    }
    parent, parent_proposition = BALANCED_TEST._pointed_r(
        2,
        lambda _a, _b, _c: F_TEST._rat(-1),
        lambda _a, _b: positive_i)
    return _balanced_proposition(
        parent, parent_proposition,
        {"g0": F_TEST._rat(1), "g1": positive_i})


def _v4_bicharacter_spec():
    labels = ["1", "x", "y", "z"]
    bits = {
        "1": (0, 0), "x": (1, 0),
        "y": (0, 1), "z": (1, 1),
    }
    by_bits = {value: label for label, value in bits.items()}

    def add(left, right):
        a = bits[left]
        b = bits[right]
        return by_bits[(a[0] ^ b[0], a[1] ^ b[1])]

    fusion = [
        [a, b, add(a, b), 1]
        for a in labels for b in labels
    ]
    f_table = {}
    for a in labels[1:]:
        for b in labels[1:]:
            for c in labels[1:]:
                e = add(a, b)
                f = add(b, c)
                d = add(e, c)
                f_table["|".join((a, b, c, d, e, f))] = F_TEST._rat(1)
    r_table = {
        "|".join((a, b, add(a, b))): F_TEST._rat(
            -1 if bits[a][0] * bits[b][0] else 1)
        for a in labels[1:] for b in labels[1:]
    }
    spec = DBS.validate_spec_v3({
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "ring": "V4",
        "cat": "V4-exact-braided-parent-stabilizer-control",
        "labels": labels,
        "unit": "1",
        "N": fusion,
        "F": f_table,
        "R": r_table,
        "unrecognised": [],
        "multiplicity_free": True,
    })
    return spec, bits


def _expected_lineage(artifact, balanced_child):
    matches = [
        identity for identity in artifact["lineage_edges"]
        if identity["payload"]["balanced_child"]["id"] ==
            balanced_child["id"]]
    assert len(matches) == 1
    return matches[0]


def _expected_wrapper(wrapper_set, key, parent_field, parent):
    matches = [
        identity for identity in wrapper_set[key]
        if identity["payload"][parent_field]["id"] == parent["id"]]
    assert len(matches) == 1
    return matches[0]


def main():
    started = time.perf_counter()
    registry, _raw = CONTRACT.load_registry(
        expected_semantic_sha256=
            CONTRACT.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    assert CONTRACT.registry_semantic_sha256() == (
        CONTRACT.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    binding = registry["replacement_bindings"][0]
    scalar, matrix = binding["semantic_subject_resolution"]
    assert scalar == {
        "applicability": "multiplicity-free-scalar-presentation",
        "status": "content_bound_candidate_available_not_released",
        "identity_profile": SUBJECT.BALANCED_CHILD_PROFILE,
    }
    assert matrix == {
        "applicability": "genuine-multiplicity-matrix-presentation",
        "status": "unresolved_general_matrix_equivalence_v2",
        "identity_profile": None,
    }
    assert binding["scalar_equivalence_profile"][
        "global_child_set_disposition"] == (
            "not-computed-by-single-child-resolver")
    rejects(
        lambda: CONTRACT.load_registry(require_released=True),
        "candidate contract was treated as released")
    changed_registry = copy.deepcopy(registry)
    changed_registry["replacement_bindings"][0][
        "scalar_equivalence_profile"][
            "pure_vertex_gauge_action_on_simple_coordinates"] = "sampled"
    rejects(
        lambda: CONTRACT.validate_registry(changed_registry),
        "registered scalar equivalence semantics were mutable")

    component_runtime = (
        COMPONENT_RUNTIME.open_default_current_validator_callbacks())
    component_registry = component_runtime.component_registry.document
    assert component_runtime.product_authority is False
    assert component_runtime.release_authority is False
    assert component_registry["product_authority"] is False
    assert component_registry["callbacks_activated"] is False
    assert component_registry["global_role_completion_claimed"] is False
    role = "subject_and_parent_validator"
    scope = "balanced_coordinates_scalar"
    function = component_runtime.resolve_component(role, scope=scope)
    assert function.__module__ == "atlas_balanced_scalar_subject"
    binding_identity = component_runtime.callback_binding(
        role, scope=scope)
    component_runtime.validate_callback_binding(
        binding_identity, role, scope=scope)
    rejects(
        lambda: component_runtime.resolve_component(
            "subject_and_parent_validator",
            scope="balanced_coordinates"),
        "scalar semantic component accepted the local-only scope")
    rejects(
        lambda: component_runtime.resolve_component(
            "additional_artifact_relation_validator",
            scope="balanced_drinfeld_refinement_relations_scalar"),
        "proposition relation bundle was misregistered as the claim-runtime "
        "additional-artifact relation validator")
    changed_component_registry = copy.deepcopy(component_registry)
    changed_component_registry["scoped_component_implementations"][0][
        "component"]["semantic_contract"] = "sampled"
    rejects(
        lambda: COMPONENT_DESCRIPTORS.
            loads_current_validator_component_registry(
                CI.canonical_bytes(changed_component_registry) + b"\n"),
        "balanced scalar component semantics were caller-mutable")

    # Semion carries a nontrivial exact root and the fair-duality sign control
    # from the local layer through both restricted wrapper identities.
    semion = SUBJECT.resolve_scalar_subject(_semion_proposition())
    assert semion["spherical_subject"] is not None
    assert semion["ribbon_subject"] is not None
    assert semion["kernel_receipt"]["classification"] == {
        "balanced": True,
        "ribbon": True,
        "induced_pivotal_spherical": True,
    }
    assert semion["spherical_subject"]["payload"][
        "pivotal_child"]["id"] == semion["induced_pivotal_subject"]["id"]
    assert semion["ribbon_subject"]["payload"][
        "balanced_child"]["id"] == semion["semantic_subject"]["id"]
    assert semion["ribbon_subject"]["payload"][
        "induced_spherical_child"]["id"] == semion[
            "spherical_subject"]["id"]

    # The persisted Z3 bundle was produced by the separate all-child Smith
    # enumeration/quotient lane.  Both a ribbon and a non-ribbon raw child
    # must resolve to byte-identical quotient identities and lineage here.
    artifact = REFINEMENT.load_artifact(Z3_FIXTURE)
    wrapper_set = WRAPPERS.mint_subject_identity_set(artifact)
    z3_parent, z3_parent_proposition = _complete_parent_from_spec(
        artifact["parent_spec"])
    z3_resolutions = {}
    for raw_index in (1, 2):
        row = next(
            item for item in artifact["raw_children"]["balanced"]
            if item["raw_index"] == raw_index)
        coordinates = dict(zip(
            artifact["parent_spec"]["labels"], row["coordinates"]))
        proposition = _balanced_proposition(
            z3_parent, z3_parent_proposition, coordinates)
        resolution = SUBJECT.resolve_scalar_subject(proposition)
        z3_resolutions[raw_index] = (proposition, resolution)
        balanced_child = row["child"]["canonical_identity"]
        pivotal_child = row["induced_pivotal_child"]["canonical_identity"]
        assert _same(resolution["semantic_subject"], balanced_child)
        assert _same(
            resolution["induced_pivotal_subject"], pivotal_child)
        assert _same(
            resolution["lineage_identity"],
            _expected_lineage(artifact, balanced_child))
        assert resolution["global_refinement_enumeration_computed"] is False
        assert resolution["global_refinement_quotient_computed"] is False
        assert resolution["released_authority"] is False
        assert resolution["product_authority"] is False
        if row["ribbon"]:
            spherical = _expected_wrapper(
                wrapper_set, "spherical_children", "pivotal_child",
                pivotal_child)
            ribbon = _expected_wrapper(
                wrapper_set, "ribbon_children", "balanced_child",
                balanced_child)
            assert _same(resolution["spherical_subject"], spherical)
            assert _same(resolution["ribbon_subject"], ribbon)
        else:
            assert row["induced_pivotal_spherical"] is False
            assert resolution["spherical_subject"] is None
            assert resolution["ribbon_subject"] is None

    assert z3_resolutions[1][1]["semantic_subject"]["id"] != (
        z3_resolutions[2][1]["semantic_subject"]["id"])

    # scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1
    # scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1
    # Trivial Vec(V4) associator has all six GL(2,2) fusion stabilizers.  The
    # bicharacter (-1)^(a1 b1) retains only two braided stabilizers.  The
    # second-coordinate character consequently has orbit two, not the orbit
    # three produced by incorrectly quotienting through all Aut(N).
    v4_spec, v4_bits = _v4_bicharacter_spec()
    v4_parent, v4_parent_proposition = _complete_parent_from_spec(v4_spec)
    v4_theta = {
        label: F_TEST._rat(-1 if point[1] else 1)
        for label, point in v4_bits.items()
    }
    v4_proposition = _balanced_proposition(
        v4_parent, v4_parent_proposition, v4_theta)
    v4_resolution = SUBJECT.resolve_scalar_subject(v4_proposition)
    v4_kernel = v4_resolution["kernel_receipt"]
    assert v4_kernel["fusion_parent_stabilizer_action_count"] == 6
    assert v4_kernel["braided_parent_stabilizer_action_count"] == 2
    assert v4_kernel["balanced_child_coordinate_orbit_size"] == 2
    assert v4_kernel["induced_pivotal_coordinate_orbit_size"] == 3
    evidence = v4_kernel["lineage_orbit_evidence"]
    assert len(evidence["forgetful_membership_witnesses"]) == 2
    assert len(evidence["checked_action_witnesses"]) == 2

    tampered = copy.deepcopy(v4_kernel)
    tampered["lineage_orbit_evidence"]["checked_action_witnesses"][0][
        "twist_coordinate_vector"] = [F_TEST._rat(1)]
    rejects(
        lambda: SUBJECT._validate_kernel(tampered, v4_proposition),
        "incomplete stabilizer-action coordinate witness")
    promoted = copy.deepcopy(v4_kernel)
    promoted["global_refinement_enumeration_computed"] = True
    rejects(
        lambda: SUBJECT._validate_kernel(promoted, v4_proposition),
        "one-child resolver claimed global enumeration")

    elapsed = time.perf_counter() - started
    print(
        "atlas_balanced_scalar_subject_test: semion exact-root lineage, "
        "Z3 local-vs-global identity differential, V4 exact braided/fusion "
        "stabilizer separation, no-global-completeness and non-release "
        "controls pass; elapsed_seconds=%.2f (diagnostic only)" % elapsed)


if __name__ == "__main__":
    main()
