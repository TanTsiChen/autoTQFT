#!/usr/bin/env python3
"""Focused exact controls for the braided Tambara--Yamagami V4 family."""

import copy
import os
from pathlib import Path
import tempfile

import sympy

import canonical_identity as CI
import db_schema as DBS
import solver_verifier_contract as CONTRACT
import solver_verifier_object_executor as OBJECT
import solver_verifier_product_exact_algebraic as ALGEBRAIC
import solver_verifier_proposal_adapters as PROPOSAL
import symmetry_braided_tambara_yamagami_v4 as TY
import theory_candidate as CANDIDATE


def rejects(action, label):
    try:
        action()
    except (TypeError, ValueError):
        return
    raise AssertionError("braided TY V4 accepted " + label)


def _parameter(code, tau_sign=1, deltas=(1, 1), epsilon_sign=1):
    for parameter in TY.all_parameters():
        body = parameter["body"]
        if (
                body["matrix_code"] == code and
                body["tau_sign"] == tau_sign and
                body["generator_delta_signs"] == list(deltas) and
                body["epsilon_sign"] == epsilon_sign):
            return parameter
    raise AssertionError("requested braided TY V4 parameter is absent")


def _write_candidate(root, name, parameter, producer_kind, producer_ruleset):
    payload_file = name + "-parameter.json"
    (Path(root) / payload_file).write_bytes(CI.canonical_bytes(parameter))
    envelope = CANDIDATE.build_envelope(
        root, payload_file, "structured_ansatz", "application/json",
        TY.PARAMETER_SCHEMA, "symmetry_coordinate", producer_kind,
        producer_ruleset, "scalar@v1", "braided_fusion_category",
        ["object_existence"])
    return envelope, CI.canonical_bytes(envelope)


def _exercise_exact_root_contract():
    for exponent in range(8):
        value = sympy.expand_complex(
            sympy.cos(sympy.pi * exponent / 4) +
            sympy.I * sympy.sin(sympy.pi * exponent / 4))
        assert TY._zeta8(exponent) == ALGEBRAIC.serialize(value)


def _exercise_parameter_and_construction_contracts():
    stratum = TY.stratum_document()
    body = stratum["body"]
    assert body["parameter_count"] == 64
    assert body["symmetric_nondegenerate_bicharacter_count"] == 4
    assert body["tau_sign_count"] == 2
    assert body["generator_delta_tuple_count"] == 4
    assert body["epsilon_sign_count"] == 2
    assert [
        row["ordinal"] for row in body["parameter_points"]
    ] == list(range(1, 65))
    assert sorted({
        row["matrix_code"] for row in body["parameter_points"]
    }) == ["0110", "0111", "1001", "1110"]

    ruleset = TY.ruleset_document()
    assert ruleset["body"]["normal_form_parameter_count"] == 64
    assert len(ruleset["body"]["components"]) == len(
        TY._IMPLEMENTATION_FILES)
    assert {
        row["reference_id"] for row in ruleset["body"]["scientific_sources"]
    } == {
        "Turaev_Vainerman_TY_associator@arxiv_1009_1798v2",
        "Siehler_braided_neargroup_formulas@arxiv_math_0011037v1",
    }

    parameters = TY.all_parameters()
    assert len(parameters) == 64
    assert len({row["parameter_id"] for row in parameters}) == 64
    constructions = []
    for parameter in parameters:
        assert TY.validate_parameter(parameter) == parameter
        construction = TY.construct(parameter)
        assert TY.validate_construction(
            construction, parameter=parameter) == construction
        spec = construction["body"]["spec"]
        DBS.validate_spec_v3(spec)
        assert (len(spec["N"]), len(spec["F"]), len(spec["R"])) == (
            28, 106, 19)
        checks = construction["body"]["structural_checks"]
        assert checks["fusion_associativity_checks"] == 125
        assert checks["left_bicharacter_checks"] == 64
        assert checks["right_bicharacter_checks"] == 64
        assert checks["nonzero_character_rows_checked"] == 3
        assert checks["quadratic_refinement_checks"] == 16
        assert checks["reduced_hexagon_checks"] == 32
        assert checks["quadratic_gauss_sum_magnitude_squared"] == 4
        assert checks["ordinary_category_verifier_invoked"] is False
        assert all(
            value is False
            for value in construction["body"]["authorities"].values())
        constructions.append(construction)
    assert len({row["construction_id"] for row in constructions}) == 64
    assert sorted({
        row["body"]["structural_checks"]["nonrational_coordinate_count"]
        for row in constructions
    }) == [0, 4, 6, 8]

    hyperbolic = _parameter("0110")
    hyperbolic_spec = TY.construct(hyperbolic)["body"]["spec"]
    assert hyperbolic_spec["F"]["m|m|m|m|e1|e2"] == {
        "rat": [-1, 2]}
    assert hyperbolic_spec["F"]["m|e1|m|e2|m|m"] == {
        "rat": [-1, 1]}
    assert all(
        set(value) == {"rat"}
        for value in hyperbolic_spec["R"].values())

    anisotropic = _parameter("1001")
    anisotropic_construction = TY.construct(anisotropic)
    assert anisotropic_construction["body"]["structural_checks"][
        "nonrational_coordinate_count"] > 0
    assert TY._sigma3_exponents(
        anisotropic, TY._sigma1_exponents(anisotropic))["0"] % 2 == 1

    bad_ordinal = copy.deepcopy(parameters[0])
    bad_ordinal["body"]["point_ordinal"] = True
    bad_ordinal["parameter_id"] = TY._content_id(
        TY._PARAMETER_PREFIX, "PARAMETER", bad_ordinal["body"])
    rejects(
        lambda: TY.validate_parameter(bad_ordinal),
        "a Boolean parameter ordinal")

    bad_matrix = copy.deepcopy(parameters[0])
    bad_matrix["body"]["matrix"][0][0] ^= 1
    bad_matrix["parameter_id"] = TY._content_id(
        TY._PARAMETER_PREFIX, "PARAMETER", bad_matrix["body"])
    rejects(
        lambda: TY.validate_parameter(bad_matrix),
        "a self-hashed parameter outside its frozen point")

    bad_construction = copy.deepcopy(constructions[0])
    coordinate = next(iter(bad_construction["body"]["spec"]["R"]))
    bad_construction["body"]["spec"]["R"][coordinate] = {"rat": [7, 1]}
    bad_construction["construction_id"] = TY._content_id(
        TY._CONSTRUCTION_PREFIX, "CONSTRUCTION", bad_construction["body"])
    rejects(
        lambda: TY.validate_construction(
            bad_construction, parameter=parameters[0]),
        "a self-hashed mutated construction")

    bad_ruleset = copy.deepcopy(ruleset)
    bad_ruleset["body"]["normal_form_parameter_count"] = 63
    bad_ruleset["ruleset_id"] = TY._content_id(
        TY._RULESET_PREFIX, "RULESET", bad_ruleset["body"])
    rejects(lambda: TY.validate_ruleset(bad_ruleset), "a mutated ruleset")


def _exercise_adapter_contract():
    parameter = _parameter("0110")
    with tempfile.TemporaryDirectory(
            prefix="autotqft-braided-ty-v4-adapter-test-") as temporary:
        control_envelope, control_raw = _write_candidate(
            temporary, "control", parameter, "deterministic_enumerator",
            "braided-ty-v4-canonical-order@v1")
        guided_envelope, guided_raw = _write_candidate(
            temporary, "guided", parameter, "main_agent",
            "braided-ty-v4-structural-selection@v1")
        control_batch = PROPOSAL.propose_braided_ty_v4_symmetry_category(
            control_raw, root=temporary, source_mode="synthetic_regression")
        guided_batch = PROPOSAL.propose_braided_ty_v4_symmetry_category(
            guided_raw, root=temporary, source_mode="synthetic_regression")

        control_reference, control_spec_raw = control_batch.proposal(
            control_batch.proposal_ids[0])
        guided_reference, guided_spec_raw = guided_batch.proposal(
            guided_batch.proposal_ids[0])
        assert control_spec_raw == guided_spec_raw
        assert control_reference == guided_reference
        assert control_batch.request["body"]["solver_route_profile"] == (
            TY.CONSTRUCTOR_ROUTE)
        assert guided_batch.request["body"]["solver_route_profile"] == (
            TY.CONSTRUCTOR_ROUTE)
        assert control_batch.request["body"]["input_artifacts"][0] != (
            guided_batch.request["body"]["input_artifacts"][0])
        assert control_envelope["body"]["origin"]["producer_kind"] != (
            guided_envelope["body"]["origin"]["producer_kind"])
        assert control_batch.bundle["body"]["materialization_accounting"] == {
            "raw_engine_candidates_seen": 1,
            "complete_presentations_materialized": 1,
            "distinct_complete_presentations": 1,
            "byte_duplicate_materializations": 0,
            "emitted_distinct_proposals": 1,
            "all_materialized_complete_presentations_accounted": True,
            "all_raw_candidate_dispositions_accounted": True,
        }
        assert len(control_batch.request["body"]["input_artifacts"]) == 4
        assert len(control_batch.bundle["body"]["proposals"]) == 1
        assert control_batch.bundle["body"]["scientific_verdict"] == "NONE"
        assert all(
            row["verification_state"] == "NOT_YET_VERIFIED"
            for row in control_batch.bundle["body"]["proposals"])

        rejects(
            lambda: PROPOSAL.propose_braided_ty_v4_symmetry_category(
                control_raw + b"\n", root=temporary,
                source_mode="synthetic_regression"),
            "a noncanonical proposal envelope")
        wrong_lane = CANDIDATE.build_envelope(
            temporary, "control-parameter.json", "structured_ansatz",
            "application/json", TY.PARAMETER_SCHEMA, "category_coordinate",
            "deterministic_enumerator", "braided-ty-v4-wrong-lane@v1",
            "scalar@v1", "braided_fusion_category", ["object_existence"])
        rejects(
            lambda: PROPOSAL.propose_braided_ty_v4_symmetry_category(
                CI.canonical_bytes(wrong_lane), root=temporary,
                source_mode="synthetic_regression"),
            "a category-coordinate TY parameter")


def _subject(spec, artifact_id):
    raw = CI.canonical_bytes(spec)
    return (
        CONTRACT.artifact_reference(
            artifact_id, "complete-exact-nfr-presentation@v1", raw),
        raw,
    )


def _exercise_real_verifier_gate():
    if not (
            os.environ.get("JULIA_BIN") and
            os.environ.get("JULIA_VERIFY_PROJECT")):
        return "structural-only runtime-unavailable control"

    parameter = _parameter("0110")
    with tempfile.TemporaryDirectory(
            prefix="autotqft-braided-ty-v4-real-gate-") as temporary:
        _envelope, candidate_raw = _write_candidate(
            temporary, "positive", parameter, "deterministic_enumerator",
            "braided-ty-v4-focused-real-gate@v1")
        batch = PROPOSAL.propose_braided_ty_v4_symmetry_category(
            candidate_raw, root=temporary,
            source_mode="synthetic_regression")
    proposal_id = batch.proposal_ids[0]
    _reference, raw = batch.proposal(proposal_id)
    spec = CI.loads_exact_json(raw.decode("utf-8"))
    execution = PROPOSAL.verify_one_proposal(batch, proposal_id)
    CONTRACT.validate_verification_receipt(execution.receipt)
    assert execution.receipt["body"]["outcome"] == "PROVED"

    negative = copy.deepcopy(spec)
    negative["R"]["m|m|0"]["rat"][0] *= -1
    negative["cat"] += "-single-r-sign-negative-control"
    DBS.validate_spec_v3(negative)
    negative_reference, negative_raw = _subject(
        negative, "braided-ty-v4-focused-negative-control")
    negative_execution = OBJECT.execute_closed_presentation(
        negative_reference, negative_raw, "braided_fusion_category")
    CONTRACT.validate_verification_receipt(negative_execution.receipt)
    assert negative_execution.receipt["body"]["outcome"] == "DISPROVED"
    return "independent positive and single-R-sign negative exact gates"


def main():
    _exercise_exact_root_contract()
    _exercise_parameter_and_construction_contracts()
    _exercise_adapter_contract()
    exact_status = _exercise_real_verifier_gate()
    print(
        "symmetry_braided_tambara_yamagami_v4_test: exact 64-point "
        "normal-form denominator, complete 28/106/19 N/F/R materialization, "
        "strict source/ruleset/parameter bindings, and " + exact_status +
        " passed")


if __name__ == "__main__":
    main()
