#!/usr/bin/env python3
"""Focused structural and negative controls for symmetry A1 independent C6."""

import copy
import os

import canonical_identity as CI
import solver_verifier_causal_symmetry_a1_independent_c6 as C6
import solver_verifier_causal_symmetry_a1_independent_c6_runner as RUNNER
import solver_verifier_causal_symmetry_a1_primary_qualification as PRIMARY


HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
FAMILY_RELEASE = os.path.join(
    REPO, "symmetry", "a1_s1_levels_1_4_release_v1")

# Full outputs captured from the previous dense finite-sum implementation.
# The support-indexed implementation must preserve every declared count, not
# only the final F/R coordinate totals.
_DENSE_REFERENCE_COUNTS = {
    1: {
        "rank": 2, "n_dense_coordinates": 8, "n_positive_rows": 4,
        "f_nonunit_transport_coordinates": 1,
        "f_required_nonunit_matrix_entries": 1,
        "associator_invertibility_blocks": 8,
        "associator_matrix_entries": 8, "pentagon_equations": 16,
        "pentagon_left_contraction_terms": 16,
        "pentagon_right_contraction_terms": 16,
        "r_nonunit_transport_coordinates": 1,
        "r_required_nonunit_matrix_entries": 1,
        "r_invertibility_blocks": 4,
        "r_matrix_entries_including_strict_unit_closure": 4,
        "braided_commutativity_coordinates": 8,
        "hexagon_path_space_blocks": 8,
        "hexagon_matrix_entries_per_orientation": 8,
        "hexagon_equations_both_orientations": 16,
        "hexagon_left_contraction_terms_both_orientations": 16,
        "hexagon_right_contraction_terms_both_orientations": 16,
    },
    2: {
        "rank": 3, "n_dense_coordinates": 27, "n_positive_rows": 10,
        "f_nonunit_transport_coordinates": 14,
        "f_required_nonunit_matrix_entries": 14,
        "associator_invertibility_blocks": 33,
        "associator_matrix_entries": 36, "pentagon_equations": 136,
        "pentagon_left_contraction_terms": 132,
        "pentagon_right_contraction_terms": 144,
        "r_nonunit_transport_coordinates": 5,
        "r_required_nonunit_matrix_entries": 5,
        "r_invertibility_blocks": 10,
        "r_matrix_entries_including_strict_unit_closure": 10,
        "braided_commutativity_coordinates": 27,
        "hexagon_path_space_blocks": 33,
        "hexagon_matrix_entries_per_orientation": 36,
        "hexagon_equations_both_orientations": 72,
        "hexagon_left_contraction_terms_both_orientations": 72,
        "hexagon_right_contraction_terms_both_orientations": 80,
    },
    3: {
        "rank": 4, "n_dense_coordinates": 64, "n_positive_rows": 20,
        "f_nonunit_transport_coordinates": 71,
        "f_required_nonunit_matrix_entries": 71,
        "associator_invertibility_blocks": 96,
        "associator_matrix_entries": 120, "pentagon_equations": 800,
        "pentagon_left_contraction_terms": 752,
        "pentagon_right_contraction_terms": 928,
        "r_nonunit_transport_coordinates": 13,
        "r_required_nonunit_matrix_entries": 13,
        "r_invertibility_blocks": 20,
        "r_matrix_entries_including_strict_unit_closure": 20,
        "braided_commutativity_coordinates": 64,
        "hexagon_path_space_blocks": 96,
        "hexagon_matrix_entries_per_orientation": 120,
        "hexagon_equations_both_orientations": 240,
        "hexagon_left_contraction_terms_both_orientations": 240,
        "hexagon_right_contraction_terms_both_orientations": 304,
    },
    4: {
        "rank": 5, "n_dense_coordinates": 125, "n_positive_rows": 35,
        "f_nonunit_transport_coordinates": 238,
        "f_required_nonunit_matrix_entries": 238,
        "associator_invertibility_blocks": 225,
        "associator_matrix_entries": 329, "pentagon_equations": 3611,
        "pentagon_left_contraction_terms": 3307,
        "pentagon_right_contraction_terms": 4641,
        "r_nonunit_transport_coordinates": 26,
        "r_required_nonunit_matrix_entries": 26,
        "r_invertibility_blocks": 35,
        "r_matrix_entries_including_strict_unit_closure": 35,
        "braided_commutativity_coordinates": 125,
        "hexagon_path_space_blocks": 225,
        "hexagon_matrix_entries_per_orientation": 329,
        "hexagon_equations_both_orientations": 658,
        "hexagon_left_contraction_terms_both_orientations": 658,
        "hexagon_right_contraction_terms_both_orientations": 950,
    },
}


def _exact(path):
    with open(path, "rb") as handle:
        raw = handle.read()
    document = CI.loads_exact_json(raw.decode("utf-8"))
    assert CI.canonical_bytes(document) == raw
    return document


def _spec(level):
    identity = _exact(os.path.join(
        FAMILY_RELEASE, "members", "level-%04d" % level,
        "construction_replay_identity.json"))
    return copy.deepcopy(identity["payload"]["candidate"]["spec"])


def _reject(action, label):
    try:
        action()
    except (KeyError, TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("symmetry independent C6 accepted " + label)


def _members():
    members = []
    for level in (1, 2, 3, 4):
        spec = _spec(level)
        logical = PRIMARY._logical_coordinates(spec)
        n_replay = C6.N_REPLAY.replay(logical["logical_n"]["payload"])
        assert n_replay["outcome"] == "PROVED"
        f_transport = C6._logical_f_transport(logical["logical_f"])
        r_transport = C6._logical_r_transport(
            logical["logical_r"], logical["logical_f"])
        assert f_transport == C6._physical_matrix_transport(
            {**copy.deepcopy(spec), "R": {}}, include_r=False)
        assert r_transport == C6._physical_matrix_transport(
            spec, include_r=True)
        projection = copy.deepcopy(r_transport)
        projection["ring"] = f_transport["ring"]
        projection["cat"] = f_transport["cat"]
        projection["R"] = {}
        assert projection == f_transport
        domain_counts = C6._mathematical_domain_counts(
            f_transport, r_transport)
        assert domain_counts == _DENSE_REFERENCE_COUNTS[level]
        assert set(domain_counts) == C6._DOMAIN_COUNT_FIELDS
        assert domain_counts["rank"] == level + 1
        assert domain_counts["f_required_nonunit_matrix_entries"] == len(
            f_transport["F"])
        assert domain_counts["r_required_nonunit_matrix_entries"] == len(
            r_transport["R"])
        assert domain_counts["pentagon_equations"] > 0
        assert domain_counts["hexagon_equations_both_orientations"] > 0
        members.append({
            "level": level,
            "rank": level + 1,
            "based_ring_identity": {
                "artifact_id": "test-a1-based-ring-level-%d" % level},
            "fusion_projection": {
                "artifact_id": "test-a1-f-level-%d" % level},
            "physical_presentation": {
                "artifact_id": "test-a1-r-level-%d" % level},
            "n_replay": n_replay,
            "f_transport": f_transport,
            "r_transport": r_transport,
        })
    return members


def _positive_kernel(input_document):
    fusion = [{
        "presentation_id": row["presentation_id"],
        "fusion": {"outcome": "PROVED", "detail": "exact F proved"},
    } for row in input_document["fusion_presentations"]]
    stages = {
        row["presentation_id"]: result["fusion"]
        for row, result in zip(
            input_document["fusion_presentations"], fusion)}
    braided = [{
        "presentation_id": row["presentation_id"],
        "parent_fusion_presentation_id":
            row["parent_fusion_presentation_id"],
        "fusion_parent": stages[row["parent_fusion_presentation_id"]],
        "braided_kernel_executed": True,
        "braided": {"outcome": "PROVED", "detail": "exact R proved"},
    } for row in input_document["braided_presentations"]]
    return {
        "schema": RUNNER.KERNEL_OUTPUT_SCHEMA,
        "package_id": input_document["package_id"],
        "fusion_results": fusion,
        "braided_results": braided,
        "fusion_execution_count": len(fusion),
        "braided_presentation_count": len(braided),
        "braided_attempt_count": len(braided),
        "braided_kernel_execution_count": len(braided),
        **{field: True for field in RUNNER._KERNEL_TRUE_FIELDS},
        **{field: False for field in RUNNER._KERNEL_FALSE_FIELDS},
    }


def _pointed_domain(rank):
    """Exact Z_rank support with dummy unit coordinates for count controls."""
    labels = ["o%d" % index for index in range(rank)]
    n_rows = [
        [labels[a], labels[b], labels[(a + b) % rank], 1]
        for a in range(rank) for b in range(rank)]
    f_table = {}
    for a in range(1, rank):
        for b in range(1, rank):
            for c in range(1, rank):
                e = (a + b) % rank
                f = (b + c) % rank
                d = (a + b + c) % rank
                key = "|".join([
                    labels[a], labels[b], labels[c], labels[d],
                    labels[e], labels[f], "1", "1", "1", "1"])
                f_table[key] = {"rat": [1, 1]}
    r_table = {
        "|".join([
            labels[a], labels[b], labels[(a + b) % rank], "1", "1"]):
                {"rat": [1, 1]}
        for a in range(1, rank) for b in range(1, rank)
    }
    fusion = {
        "labels": labels, "unit": labels[0], "N": n_rows,
        "F": f_table, "R": {},
    }
    braided = copy.deepcopy(fusion)
    braided["R"] = r_table
    return fusion, braided


def main():
    members = _members()
    redundant = _spec(1)
    redundant["F"]["0|1|1|0|1|0"] = {"rat": [1, 1]}
    redundant["R"]["0|1|1"] = {"rat": [1, 1]}
    assert C6._physical_matrix_transport(
        redundant, include_r=True) == C6._physical_matrix_transport(
            _spec(1), include_r=True)
    contradictory_f = copy.deepcopy(redundant)
    contradictory_f["F"]["0|1|1|0|1|0"] = {"rat": [0, 1]}
    _reject(
        lambda: C6._physical_matrix_transport(
            contradictory_f, include_r=True),
        "a contradictory explicit physical strict-unit F coordinate")
    contradictory_r = copy.deepcopy(redundant)
    contradictory_r["R"]["0|1|1"] = {"rat": [0, 1]}
    _reject(
        lambda: C6._physical_matrix_transport(
            contradictory_r, include_r=True),
        "a contradictory explicit physical strict-unit R coordinate")
    logical = PRIMARY._logical_coordinates(_spec(1))
    logical_f = copy.deepcopy(logical["logical_f"])
    logical_f["payload"]["coordinates"][0]["value"] = {"rat": [0, 1]}
    logical_f = CI.mint_identity(
        logical_f["domain"], logical_f["namespace"], logical_f["payload"])
    _reject(
        lambda: C6._logical_f_transport(logical_f),
        "a contradictory explicit logical strict-unit F coordinate")
    logical_r = copy.deepcopy(logical["logical_r"])
    logical_r["payload"]["coordinates"][0]["value"] = {"rat": [0, 1]}
    logical_r = CI.mint_identity(
        logical_r["domain"], logical_r["namespace"], logical_r["payload"])
    _reject(
        lambda: C6._logical_r_transport(
            logical_r, logical["logical_f"]),
        "a contradictory explicit logical strict-unit R coordinate")
    state = C6._kernel_input(
        members, "test-symmetry-a1-distinct-subject-batch")
    assert state is not None
    batch = state["document"]
    RUNNER.validate_kernel_input(batch)
    assert len(batch["fusion_presentations"]) == 4
    assert len(batch["braided_presentations"]) == 4
    assert len({
        row["presentation_id"]
        for row in batch["fusion_presentations"]}) == 4
    assert len({
        row["parent_fusion_presentation_id"]
        for row in batch["braided_presentations"]}) == 4
    assert set(batch) == {
        "schema", "package_id", "fusion_presentations",
        "braided_presentations"}
    assert all(
        set(row) == {"presentation_id", "transport"}
        for row in batch["fusion_presentations"])
    assert all(
        set(row) == {
            "presentation_id", "parent_fusion_presentation_id", "transport"}
        for row in batch["braided_presentations"])

    # Cross-member parent swaps are invalid before the expensive R kernel.
    swapped = copy.deepcopy(batch)
    first, second = swapped["braided_presentations"][:2]
    first["parent_fusion_presentation_id"], second[
        "parent_fusion_presentation_id"] = (
            second["parent_fusion_presentation_id"],
            first["parent_fusion_presentation_id"])
    _reject(
        lambda: RUNNER.validate_kernel_input(swapped),
        "a cross-level F-parent swap")

    changed_parent = copy.deepcopy(batch)
    changed_r = changed_parent["braided_presentations"][0]["transport"]
    changed_r["F"][next(iter(changed_r["F"]))] = {"rat": [0, 1]}
    _reject(
        lambda: RUNNER.validate_kernel_input(changed_parent),
        "an R transport whose exact F projection changed")

    duplicate = copy.deepcopy(batch)
    duplicate["fusion_presentations"][1]["presentation_id"] = (
        duplicate["fusion_presentations"][0]["presentation_id"])
    _reject(
        lambda: RUNNER.validate_kernel_input(duplicate),
        "a duplicate F subject")

    physical_changed = _spec(1)
    physical_changed["F"][next(iter(physical_changed["F"]))] = {
        "rat": [0, 1]}
    assert C6._physical_matrix_transport(
        physical_changed, include_r=True) != members[0]["r_transport"]

    # A failed cheap N gate removes only its own F/R pair from the Julia
    # input; the other three complete subjects remain present.
    one_bad_n = copy.deepcopy(members)
    n_payload = PRIMARY._logical_coordinates(
        _spec(1))["logical_n"]["payload"]
    broken_payload = copy.deepcopy(n_payload)
    rank = len(broken_payload["basis_labels"])
    unit = broken_payload["basis_labels"].index(
        broken_payload["unit_label"])
    broken_payload["coefficients"][(unit * rank + 0) * rank + 0] = 0
    failed_n = C6.N_REPLAY.replay(broken_payload)
    assert failed_n["outcome"] == "DISPROVED"
    one_bad_n[0]["n_replay"] = failed_n
    reduced = C6._kernel_input(one_bad_n, "test-one-n-failure")
    assert len(reduced["document"]["fusion_presentations"]) == 3
    assert len(reduced["document"]["braided_presentations"]) == 3
    all_bad_n = copy.deepcopy(members)
    for member in all_bad_n:
        member["n_replay"] = copy.deepcopy(failed_n)
    assert C6._kernel_input(all_bad_n, "test-all-n-failure") is None

    kernel = _positive_kernel(batch)
    RUNNER.validate_kernel_output(kernel, batch)
    changed_count = copy.deepcopy(kernel)
    changed_count["fusion_execution_count"] = 3
    _reject(
        lambda: RUNNER.validate_kernel_output(changed_count, batch),
        "changed per-batch F execution accounting")
    forged_authority = copy.deepcopy(kernel)
    forged_authority["category_identity_computed"] = True
    _reject(
        lambda: RUNNER.validate_kernel_output(forged_authority, batch),
        "forged category-identity authority")

    isolated_failure = copy.deepcopy(kernel)
    failed_f_id = isolated_failure["fusion_results"][0]["presentation_id"]
    failed_stage = {
        "outcome": "INPUT_INCOMPLETE", "detail": "missing F coordinate"}
    isolated_failure["fusion_results"][0]["fusion"] = failed_stage
    failed_child = next(
        row for row in isolated_failure["braided_results"]
        if row["parent_fusion_presentation_id"] == failed_f_id)
    failed_child["fusion_parent"] = failed_stage
    failed_child["braided_kernel_executed"] = False
    failed_child["braided"] = None
    isolated_failure["braided_attempt_count"] = 3
    isolated_failure["braided_kernel_execution_count"] = 3
    RUNNER.validate_kernel_output(isolated_failure, batch)
    assert all(
        row["fusion"]["outcome"] == "PROVED"
        for row in isolated_failure["fusion_results"][1:])

    implementation, _raw, _reference, closure, sources = (
        RUNNER.implementation_snapshot())
    names = [
        row["logical_name"]
        for row in implementation["body"]["components"]]
    assert not any(name.endswith("/Verify.jl") for name in names)
    assert not any(name.endswith("/A1WZW.jl") for name in names)
    assert implementation["body"]["independent_math_kernel_components"] == (
        sorted(RUNNER._INDEPENDENT_MATH_KERNEL_FILES))
    assert implementation["body"][
        "subject_binding_contract_components"] == sorted(
            RUNNER._SUBJECT_BINDING_CONTRACT_FILES)
    assert "prototype/kb_identity_v2.py" in implementation["body"][
        "subject_binding_contract_components"]
    assert (
        "prototype/solver_verifier_causal_symmetry_a1_primary_qualification.py"
        in implementation["body"]["subject_binding_contract_components"])
    assert implementation["body"][
        "julia_matrix_kernel_executed_from_bound_snapshot"] is True
    assert implementation["body"][
        "subject_binding_transitive_python_closure_claimed"] is False
    assert implementation["body"][
        "subject_binding_fresh_python_snapshot_executed"] is False
    poisoned_environment = dict(os.environ)
    poisoned_environment.update({
        name: "/poison/" + name.lower()
        for name in RUNNER._EXTERNAL_SOURCE_ENVIRONMENT})
    scrubbed = RUNNER.scrubbed_environment(poisoned_environment)
    assert all(
        name not in scrubbed
        for name in RUNNER._EXTERNAL_SOURCE_ENVIRONMENT)
    assert "KB_DIR" in RUNNER._EXTERNAL_SOURCE_ENVIRONMENT
    assert implementation["body"]["shared_based_ring_context"] is False
    assert implementation["body"]["shared_fusion_context"] is False
    assert implementation["body"]["cross_member_state_reuse"] is False
    assert implementation["body"]["independent_cas_assurance"] is False
    assert set(sources) == set(names)
    assert len(closure) == len(names)
    implementation_artifacts = {
        row["artifact"]["artifact_id"]: sources[row["logical_name"]]
        for row in implementation["body"]["components"]
    }
    assert C6._validate_independent_implementation(
        implementation, implementation_artifacts) == closure
    forged_implementation = copy.deepcopy(implementation)
    forged_implementation["body"]["category_identity_authority"] = True
    forged_implementation["implementation_id"] = C6._content_id(
        RUNNER.IMPLEMENTATION_PREFIX, RUNNER.IMPLEMENTATION_TAG,
        forged_implementation["body"])
    _reject(
        lambda: C6._validate_independent_implementation(
            forged_implementation, implementation_artifacts),
        "a content-addressed implementation with forged category authority")
    omitted_binding = copy.deepcopy(implementation)
    omitted_binding["body"]["subject_binding_contract_components"].remove(
        "prototype/kb_identity_v2.py")
    omitted_binding["implementation_id"] = C6._content_id(
        RUNNER.IMPLEMENTATION_PREFIX, RUNNER.IMPLEMENTATION_TAG,
        omitted_binding["body"])
    _reject(
        lambda: C6._validate_independent_implementation(
            omitted_binding, implementation_artifacts),
        "an implementation role omitting the directly executed K2 binding")
    _reject(
        lambda: C6.CausalA1IndependentC6Execution({}, {}),
        "a caller-forged execution capability")

    # A valid rank-20 pointed support exercises the exact join topology well
    # beyond the current A1 ranks without introducing a resource threshold.
    # The closed-form counts follow from the unique group-law channel for
    # every composable tuple.
    pointed_rank = 20
    pointed_f, pointed_r = _pointed_domain(pointed_rank)
    pointed = C6._mathematical_domain_counts(pointed_f, pointed_r)
    assert pointed["n_positive_rows"] == pointed_rank ** 2
    assert pointed["f_required_nonunit_matrix_entries"] == (
        pointed_rank - 1) ** 3
    assert pointed["associator_invertibility_blocks"] == pointed_rank ** 3
    assert pointed["associator_matrix_entries"] == pointed_rank ** 3
    assert pointed["pentagon_equations"] == pointed_rank ** 4
    assert pointed["pentagon_left_contraction_terms"] == pointed_rank ** 4
    assert pointed["pentagon_right_contraction_terms"] == pointed_rank ** 4
    assert pointed["r_required_nonunit_matrix_entries"] == (
        pointed_rank - 1) ** 2
    assert pointed["hexagon_path_space_blocks"] == pointed_rank ** 3
    assert pointed["hexagon_matrix_entries_per_orientation"] == (
        pointed_rank ** 3)
    assert pointed["hexagon_equations_both_orientations"] == (
        2 * pointed_rank ** 3)
    assert pointed["hexagon_left_contraction_terms_both_orientations"] == (
        2 * pointed_rank ** 3)
    assert pointed["hexagon_right_contraction_terms_both_orientations"] == (
        2 * pointed_rank ** 3)

    print(
        "solver_verifier_causal_symmetry_a1_independent_c6_test: four "
        "distinct levels had exact physical/logical transports, contradictory "
        "explicit strict-unit F/R coordinates failed closed, and independent "
        "dense-N positives; parent swaps, changed R-to-F projections, duplicate "
        "subjects, count/authority forgery, and caller-forged execution failed "
        "closed; one failed N/F member did not poison the other members; the "
        "independent math role excludes Verify.jl and A1WZW.jl; the "
        "subject-binding role names its direct primary/K2 dependencies without "
        "overclaiming a fresh transitive Python snapshot; an exact rank-20 "
        "pointed support matched its closed-form equation counts")


if __name__ == "__main__":
    main()
