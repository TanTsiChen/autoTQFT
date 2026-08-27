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
import theory_symmetry_braided_ty_v4_first_calibration as FIRST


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


def _exercise_frozen_first_calibration_inputs():
    selection = FIRST.selection_document()
    assert FIRST.validate_selection(selection) == selection
    assert selection["selection_id"] == FIRST.FROZEN_SELECTION_ID
    body = selection["body"]
    control = body["deterministic_control"]
    guided = body["main_agent_structural"]
    assert control["point_ordinals"] == [1, 2, 3, 4]
    assert guided["point_ordinals"] == [8, 29, 35, 58]
    assert FIRST.KNOWN_PROBE_ORDINAL not in (
        control["point_ordinals"] + guided["point_ordinals"])
    assert [
        row["matrix_code"] for row in guided["selected_points"]
    ] == ["0110", "0111", "1001", "1110"]
    for field in (
            "tau_sign", "epsilon_sign"):
        assert sorted(
            row[field] for row in guided["selected_points"]) == [
                -1, -1, 1, 1]
    for index in (0, 1):
        assert sorted(
            row["generator_delta_signs"][index]
            for row in guided["selected_points"]) == [-1, -1, 1, 1]
    boundary = body["pre_verification_information_boundary"]
    assert boundary["selected_point_ordinary_verifier_outcomes_available"] \
        is False
    assert boundary["selected_point_atlas_replay_outcomes_available"] is False
    assert boundary["selected_point_sp2_identities_available"] is False
    assert boundary[
        "known_representative_point_excluded_from_both_arms"] is True
    assert not any(body["authorities"].values())

    with tempfile.TemporaryDirectory(
            prefix="autotqft-braided-ty-v4-first-inputs-") as temporary:
        frozen = FIRST.materialize_inputs(temporary)
        assert len(tuple(Path(temporary).iterdir())) == 16
        assert frozen["selection"] == selection
        for arm, expected_kind, expected_ruleset in (
                ("deterministic_control", "deterministic_enumerator",
                 FIRST.CONTROL_RULESET),
                ("main_agent_structural", "main_agent",
                 FIRST.GUIDED_RULESET)):
            rows = frozen[arm]
            assert len(rows) == 4
            assert tuple(
                row["candidate_record_id"] for row in rows
            ) == FIRST.FROZEN_CANDIDATE_IDS[arm]
            for row in rows:
                envelope = CI.loads_exact_json(
                    row["candidate_raw"].decode("utf-8"))
                CANDIDATE.validate_envelope(envelope, root=temporary)
                assert envelope["body"]["origin"] == {
                    "coordinate_lane": "symmetry_coordinate",
                    "producer_kind": expected_kind,
                    "producer_ruleset": expected_ruleset,
                }
                payload = Path(temporary) / envelope["body"]["payload"][
                    "file"]
                parameter = TY.validate_parameter(CI.loads_exact_json(
                    payload.read_text(encoding="utf-8")))
                assert parameter["parameter_id"] == row["parameter_id"]
                batch = PROPOSAL.propose_braided_ty_v4_symmetry_category(
                    row["candidate_raw"], root=temporary,
                    source_mode="synthetic_regression")
                _reference, spec_raw = batch.proposal(batch.proposal_ids[0])
                DBS.validate_spec_v3(CI.loads_exact_json(
                    spec_raw.decode("utf-8")))
        rejects(
            lambda: FIRST.materialize_inputs(temporary),
            "a nonempty first-calibration input root")

    changed = copy.deepcopy(selection)
    changed["body"]["main_agent_structural"]["point_ordinals"][0] = 16
    rejects(
        lambda: FIRST.validate_selection(changed),
        "a post-freeze first-calibration selection change")


def _exercise_first_calibration_executor_without_runtime():
    progress = []
    observation = FIRST.run(environment={}, progress=progress.append)
    assert FIRST.validate_observation(observation) == observation
    assert len(progress) == 16
    assert [event["state"] for event in progress] == [
        state for _slot in range(8) for state in ("STARTED", "RETURNED")]
    assert all(
        event["lane"] == "symmetry_braided_ty_v4_first_calibration" and
        event["scientific_authority"] is False and
        event["execution_authority"] is False and
        event["resume_authority"] is False
        for event in progress)
    body = observation["body"]
    assert body["terminal_categories"] == []
    assert body["execution_scope"] == {
        "all_sixteen_input_files_materialized_before_verification": True,
        "complete_nfr_embedded_only_for_terminal_verified_slots": True,
        "ephemeral_non_resumable_execution": True,
        "sequential_slot_execution": True,
        "unverified_materializations_emitted_as_categories": False,
    }
    for arm in ("deterministic_control", "main_agent_structural"):
        evaluation = body["evaluations"][arm]
        accounting = evaluation["proposal_accounting"]
        assert accounting["proposal_slot_count"] == 4
        assert accounting["complete_exact_nfr_materialization_count"] == 4
        assert accounting["terminal_complete_verified_slot_count"] == 0
        assert accounting[
            "distinct_terminal_braided_category_identity_count"] == 0
        assert accounting["unresolved_count"] == 4
        assert all(
            row["disposition"] == "OPERATIONAL_UNRESOLVED" and
            row["complete_exact_nfr_materialized"] is True and
            row["ordinary_verifier_receipt_id"] is None and
            row["terminal_success"] is False
            for row in evaluation["rows"])
    assert not any(body["authorities"].values())

    changed = copy.deepcopy(observation)
    changed["body"]["comparison"][
        "main_agent_structural_distinct_identity_count"] = 1
    changed["observation_id"] = FIRST._content_id(
        FIRST._OBSERVATION_PREFIX, "OBSERVATION", changed["body"])
    rejects(
        lambda: FIRST.validate_observation(changed),
        "a self-hashed calibration observation with false accounting")


def _exercise_first_calibration_terminal_embedding_contract():
    with tempfile.TemporaryDirectory(
            prefix="autotqft-braided-ty-v4-terminal-output-") as temporary:
        frozen = FIRST.materialize_inputs(temporary)
        input_row = frozen["deterministic_control"][0]
        original_verify = PROPOSAL.verify_one_proposal
        original_identity = FIRST.METHOD._exact_identity

        class FakeExecution:
            receipt = {
                "receipt_id": "synthetic-terminal-receipt-control",
                "body": {"outcome": "PROVED"},
            }

        def fake_verify(*_args, **_kwargs):
            return FakeExecution()

        def fake_identity(_spec_raw, _environment, *, stage_observer=None):
            if stage_observer is not None:
                stage_observer("IDENTITY_KERNEL_INVOKED")
            return {"id": "SP2-sha256-" + "a" * 64}

        try:
            PROPOSAL.verify_one_proposal = fake_verify
            FIRST.METHOD._exact_identity = fake_identity
            row, category = FIRST._slot_row(
                "deterministic_control", input_row, temporary, {})
        finally:
            PROPOSAL.verify_one_proposal = original_verify
            FIRST.METHOD._exact_identity = original_identity

        assert row["terminal_success"] is True
        assert row["ordinary_verifier_outcome"] == "PROVED"
        assert category["coordinate_counts"] == {"N": 28, "F": 106, "R": 19}
        binding = FIRST._input_bindings(frozen)["deterministic_control"][0]
        assert FIRST._terminal_category(
            "deterministic_control", row, binding, category) == category

        changed = copy.deepcopy(category)
        coordinate = next(iter(
            changed["complete_exact_nfr_presentation"]["R"]))
        changed["complete_exact_nfr_presentation"]["R"][coordinate] = {
            "rat": [7, 1]}
        changed_raw = CI.canonical_bytes(
            changed["complete_exact_nfr_presentation"])
        changed["proposal_artifact"] = CONTRACT.artifact_reference(
            row["proposal_artifact_id"],
            PROPOSAL.BRAIDED_PRESENTATION_PROFILE, changed_raw)
        rejects(
            lambda: FIRST._terminal_category(
                "deterministic_control", row, binding, changed),
            "self-consistent mutated bytes as a terminal category")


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
    _exercise_frozen_first_calibration_inputs()
    _exercise_first_calibration_terminal_embedding_contract()
    _exercise_first_calibration_executor_without_runtime()
    exact_status = _exercise_real_verifier_gate()
    print(
        "symmetry_braided_tambara_yamagami_v4_test: exact 64-point "
        "normal-form denominator, complete 28/106/19 N/F/R materialization, "
        "strict source/ruleset/parameter bindings, and " + exact_status +
        " passed")


if __name__ == "__main__":
    main()
