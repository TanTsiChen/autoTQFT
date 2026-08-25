"""Exact, differential, and non-positive family-independent C6 controls."""

import copy
import hashlib
import os

import canonical_identity as CI
import solver_verifier_causal_family_independent_c6 as C6
import solver_verifier_causal_family_independent_c7 as C7
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_independent_c6 as OLD_C6


_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
_FIXTURE = os.path.join(
    _REPO, "symmetry", "a1_s1_category_crosspath_level_1_release_v1",
    "evidence", "category", "R2_001")


def _load(name):
    with open(os.path.join(_FIXTURE, name), encoding="utf-8") as handle:
        return CI.loads_exact_json(handle.read())


def _reference(artifact_id, schema, document):
    return CONTRACT.artifact_reference(
        artifact_id, schema, CI.canonical_bytes(document))


def _family():
    fusion = []
    for index, name in enumerate((
            "atlas_R2_001_1.json", "atlas_R2_001_2.json"), 1):
        spec = _load(name)
        fusion.append({
            "presentation": _reference(
                "family-c6-fixture-f-%04d" % index,
                "complete-exact-nf-presentation@v1", spec),
            "spec": spec,
        })
    braided = []
    for index, (name, parent_index) in enumerate((
            ("solved_R2_001_1_R1.json", 0),
            ("solved_R2_001_1_R2.json", 0),
            ("solved_R2_001_2_R1.json", 1),
            ("solved_R2_001_2_R2.json", 1)), 1):
        spec = _load(name)
        braided.append({
            "presentation": _reference(
                "family-c6-fixture-r-%04d" % index,
                "complete-exact-nfr-presentation@v1", spec),
            "parent_fusion_presentation": copy.deepcopy(
                fusion[parent_index]["presentation"]),
            "spec": spec,
        })
    return fusion, braided


def _rejects(action, label):
    try:
        action()
    except (TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("family independent C6 accepted " + label)


def _runtime():
    environment = C6._scrubbed_environment(None)
    runtime = C6.RUNTIME.observe(
        environment,
        observation_context=C6.RUNTIME.OBSERVATION_CONTEXT,
        operational_timeout_seconds=None,
        repo=_REPO)
    return environment, runtime


def _input_state(document):
    raw = CI.canonical_bytes(document)
    return {
        "document": document,
        "raw": raw,
        "reference": CONTRACT.artifact_reference(
            "family-c6-fixture-input", C6.INPUT_SCHEMA, raw),
    }


def _transport_differential(fusion, braided):
    scientific = (
        "schema", "indexing", "labels", "unit", "N", "F", "R",
        "unrecognised", "multiplicity_free")
    logical_f = {}
    for row in fusion:
        presentation_id = row["presentation"]["artifact_id"]
        logical_f[presentation_id] = C7._logical_coordinates(
            row["spec"], include_r=False)
        current = C6._matrix_transport(row["spec"], include_r=False)
        old = OLD_C6._f_transport(logical_f[presentation_id]["F"])
        assert {field: current[field] for field in scientific} == {
            field: old[field] for field in scientific}
    for row in braided:
        parent_id = row["parent_fusion_presentation"]["artifact_id"]
        logical = C7._logical_coordinates(row["spec"], include_r=True)
        current = C6._matrix_transport(row["spec"], include_r=True)
        old = OLD_C6._r_transport(logical["R"], logical_f[parent_id]["F"])
        assert {field: current[field] for field in scientific} == {
            field: old[field] for field in scientific}


def main():
    fusion, braided = _family()
    _transport_differential(fusion, braided)
    redundant_f = copy.deepcopy(fusion[0]["spec"])
    redundant_f["F"]["1|2|2|1|2|1"] = {"rat": [1, 1]}
    assert C6._matrix_transport(
        redundant_f, include_r=False) == C6._matrix_transport(
            fusion[0]["spec"], include_r=False)
    contradictory_f = copy.deepcopy(redundant_f)
    contradictory_f["F"]["1|2|2|1|2|1"] = {"rat": [0, 1]}
    _rejects(
        lambda: C6._matrix_transport(contradictory_f, include_r=False),
        "a contradictory redundant strict-unit F coordinate")
    redundant_r = copy.deepcopy(braided[0]["spec"])
    redundant_r["F"]["1|2|2|1|2|1"] = {"rat": [1, 1]}
    redundant_r["R"]["1|2|2"] = {"rat": [1, 1]}
    assert C6._matrix_transport(
        redundant_r, include_r=True) == C6._matrix_transport(
            braided[0]["spec"], include_r=True)
    contradictory_r = copy.deepcopy(redundant_r)
    contradictory_r["R"]["1|2|2"] = {"rat": [0, 1]}
    _rejects(
        lambda: C6._matrix_transport(contradictory_r, include_r=True),
        "a contradictory redundant strict-unit R coordinate")
    state = C6._input_document(
        "causal-scalar-finite-family-package-sha256-" + "0" * 64,
        fusion, braided)
    environment, runtime = _runtime()
    kernel, kernel_raw = C6._run_kernel(state, runtime, environment)
    assert hashlib.sha256(kernel_raw).hexdigest() == (
        "5c49437f4da17bf9a616e98c26825b5b2149dcde63c339eea98bd0fb97c87812")
    assert [row["fusion"]["outcome"] for row in kernel["fusion_results"]] == [
        "PROVED", "PROVED"]
    assert [row["braided"]["outcome"]
            for row in kernel["braided_results"]] == [
        "PROVED", "PROVED", "PROVED", "PROVED"]
    assert kernel["fusion_execution_count"] == 2
    assert kernel["braided_presentation_count"] == 4
    assert kernel["braided_attempt_count"] == 4
    assert kernel["braided_kernel_execution_count"] == 4
    assert all(kernel[field] is True for field in C6._KERNEL_TRUE_FIELDS)
    assert all(kernel[field] is False for field in C6._KERNEL_FALSE_FIELDS)

    changed = copy.deepcopy(state["document"])
    failed_f = changed["fusion_presentations"][0]
    failed_parent_id = failed_f["presentation_id"]
    failed_f["transport"]["F"] = {}
    proved_parent_id = changed["fusion_presentations"][1]["presentation_id"]
    proved_children = [
        row for row in changed["braided_presentations"]
        if row["parent_fusion_presentation_id"] == proved_parent_id]
    changed_r, missing_r = proved_children
    changed_r["transport"]["F"][next(iter(
        changed_r["transport"]["F"]))] = {"rat": [0, 1]}
    missing_r["transport"]["R"] = {}
    nonpositive, _raw = C6._run_kernel(
        _input_state(changed), runtime, environment)
    f_by_id = {
        row["presentation_id"]: row["fusion"]
        for row in nonpositive["fusion_results"]}
    assert f_by_id[failed_parent_id]["outcome"] == "INPUT_INCOMPLETE"
    assert f_by_id[proved_parent_id]["outcome"] == "PROVED"
    for row in nonpositive["braided_results"]:
        if row["parent_fusion_presentation_id"] == failed_parent_id:
            assert row["fusion_parent"] == f_by_id[failed_parent_id]
            assert row["braided"] is None
            assert row["braided_kernel_executed"] is False
    changed_result = next(
        row for row in nonpositive["braided_results"]
        if row["presentation_id"] == changed_r["presentation_id"])
    assert changed_result["fusion_parent"]["outcome"] == "PROVED"
    assert changed_result["braided"]["outcome"] == "INPUT_INVALID"
    assert changed_result["braided_kernel_executed"] is False
    missing_r_result = next(
        row for row in nonpositive["braided_results"]
        if row["presentation_id"] == missing_r["presentation_id"])
    assert missing_r_result["fusion_parent"]["outcome"] == "PROVED"
    assert missing_r_result["braided"]["outcome"] == "INPUT_INCOMPLETE"
    assert missing_r_result["braided_kernel_executed"] is True
    assert nonpositive["braided_attempt_count"] == 2
    assert nonpositive["braided_kernel_execution_count"] == 1

    tampered = copy.deepcopy(kernel)
    tampered["fusion_execution_count"] = 1
    _rejects(
        lambda: C6._validate_kernel(tampered, state["document"]),
        "changed F execution accounting")
    _rejects(
        lambda: C6.CausalFamilyIndependentC6Execution({}, {}),
        "a caller-forged execution capability")

    print(
        "solver_verifier_causal_family_independent_c6_test: independent and "
        "primary transports agree exactly; one fresh process proved 2 F and "
        "4 R presentations with each F computed once; empty F and R maps "
        "against nonempty N-derived required universes failed closed, missing "
        "F stopped its R children, contradictory explicit strict-unit F/R "
        "coordinates and a changed R-to-F projection failed before hexagon, "
        "and execution-accounting/capability controls passed")


if __name__ == "__main__":
    main()
