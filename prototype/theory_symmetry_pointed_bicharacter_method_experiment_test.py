#!/usr/bin/env python3
"""Focused exact and adversarial V4 symmetry-method calibration controls."""

from __future__ import annotations

import copy
import hashlib
import os
from pathlib import Path
import tempfile

import canonical_identity as CI
import db_schema as DBS
import discovery_campaign as CAMPAIGN
import solver_verifier_proposal_adapters as PROPOSAL
import solver_verifier_scalar_spec_transport as TRANSPORT
import symmetry_pointed_bicharacter as CONSTRUCTOR
import theory_candidate as CANDIDATE
import theory_symmetry_pointed_bicharacter_method_experiment as EXPERIMENT
import theory_symmetry_pointed_bicharacter_first_calibration as FIRST


def rejects(action, label):
    try:
        action()
    except (TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("pointed bicharacter calibration accepted " + label)


def _write_candidate(root, name, parameter, producer_kind, producer_ruleset):
    payload_file = name + "-parameter.json"
    payload_path = Path(root) / payload_file
    payload_path.write_bytes(CI.canonical_bytes(parameter))
    envelope = CANDIDATE.build_envelope(
        root, payload_file, "structured_ansatz", "application/json",
        CONSTRUCTOR.PARAMETER_SCHEMA, "symmetry_coordinate", producer_kind,
        producer_ruleset, "scalar@v1", "braided_fusion_category",
        ["object_existence"])
    return envelope, CI.canonical_bytes(envelope)


def _synthetic_row(ordinal, disposition, identity=None):
    terminal = disposition == EXPERIMENT._TERMINAL_DISPOSITION
    complete = terminal or disposition in {
        "EXACT_VERIFIER_REJECTED", "VERIFIER_NORMAL_RETURN_UNRESOLVED",
        "IDENTITY_DISAGREEMENT_UNRESOLVED"}
    verifier = 1 if complete else 0
    logical = 1 if terminal or disposition == (
        "IDENTITY_DISAGREEMENT_UNRESOLVED") else 0
    identity_invocations = 1 if terminal else 0
    return {
        "ordinal": ordinal,
        "submitted_bytes_sha256": str(ordinal) * 64,
        "candidate_record_id": (
            "candidate-" + str(ordinal) if complete else None),
        "parameter_id": "parameter-" + str(ordinal) if complete else None,
        "matrix_code": "0010" if complete else None,
        "proposal_artifact_id": "proposal-" + str(ordinal) if complete else None,
        "ordinary_verifier_receipt_id": (
            "receipt-" + str(ordinal) if complete else None),
        "ordinary_verifier_outcome": (
            "PROVED" if terminal or disposition ==
                "IDENTITY_DISAGREEMENT_UNRESOLVED" else
            "DISPROVED" if disposition == "EXACT_VERIFIER_REJECTED" else
            "UNRESOLVED" if complete else None),
        "braided_category_identity_id": identity if terminal else None,
        "disposition": disposition,
        "complete_exact_nfr_materialized": complete,
        "terminal_success": terminal,
        "resources": {
            "elapsed_ns": 10 * ordinal,
            "process_tree_cpu_ns": 5 * ordinal,
            "self_peak_rss_platform_units": 100,
            "children_peak_rss_platform_units": 200,
            "peak_rss_unit": "platform-native-getrusage",
            "proposal_constructor_invocations": 1 if complete else 0,
            "ordinary_verifier_invocations": verifier,
            "logical_validity_replay_invocations": logical,
            "identity_kernel_invocations": identity_invocations,
            "solver_invocations": 0,
        },
    }


def main():
    stratum = CONSTRUCTOR.stratum_document()
    parameters = CONSTRUCTOR.all_parameters()
    assert stratum["body"]["parameter_count"] == 8
    assert len(parameters) == 8
    assert [row["body"]["matrix_code"] for row in parameters] == [
        "0010", "0011", "0100", "0101",
        "1010", "1011", "1100", "1101",
    ]
    assert len({row["parameter_id"] for row in parameters}) == 8
    assert not any(stratum["body"]["authorities"].values())

    constructions = [CONSTRUCTOR.construct(row) for row in parameters]
    assert len({
        CI.canonical_bytes(row["body"]["spec"])
        for row in constructions}) == 8
    logicals = []
    exact_runtime_available = bool(
        os.environ.get("JULIA_BIN", "").strip() and
        os.environ.get("JULIA_VERIFY_PROJECT", "").strip())
    for construction in constructions:
        body = construction["body"]
        spec = body["spec"]
        DBS.validate_spec_v3(spec)
        assert (len(spec["N"]), len(spec["F"]), len(spec["R"])) == (
            16, 27, 9)
        assert body["structural_checks"]["left_bicharacter_checks"] == 64
        assert body["structural_checks"]["right_bicharacter_checks"] == 64
        assert body["structural_checks"]["group_product_checks"] == 16
        assert body["structural_checks"]["associativity_checks"] == 64
        assert body["structural_checks"]["symmetrized_rank_over_f2"] == 2
        assert not any(body["authorities"].values())
        logical = TRANSPORT.complete_scalar_logical_coordinates(spec)
        logicals.append(logical)
    rejects(lambda: CONSTRUCTOR.build_parameter([[0, 0], [0, 0]]),
            "an off-stratum singular matrix")
    rejects(lambda: CONSTRUCTOR.build_parameter([[0, 0], [1, True]]),
            "a Boolean matrix entry")
    rejects(lambda: CONSTRUCTOR.build_parameter([[0, 0], [1, 0.0]]),
            "a floating matrix entry")
    changed_parameter = copy.deepcopy(parameters[0])
    changed_parameter["body"]["matrix_code"] = "1111"
    rejects(lambda: CONSTRUCTOR.validate_parameter(changed_parameter),
            "a stale parameter code")
    extra_parameter = copy.deepcopy(parameters[0])
    extra_parameter["body"]["extra"] = False
    rejects(lambda: CONSTRUCTOR.validate_parameter(extra_parameter),
            "an extra parameter field")
    changed_construction = copy.deepcopy(constructions[0])
    first_r = sorted(changed_construction["body"]["spec"]["R"])[0]
    current_r = changed_construction["body"]["spec"]["R"][first_r]
    changed_construction["body"]["spec"]["R"][first_r] = (
        {"rat": [-1, 1]} if current_r == {"rat": [1, 1]} else
        {"rat": [1, 1]})
    rejects(lambda: CONSTRUCTOR.validate_construction(
        changed_construction, parameter=parameters[0]),
        "a changed constructed R coordinate")

    control_plan, guided_plan = EXPERIMENT.build_paired_plans(
        "v4-first-symmetry-calibration",
        deterministic_ruleset="v4-lexicographic-matrix-selection@v1",
        llm_ruleset="bounded-main-agent-v4-matrix-selection@v1",
        proposal_slots=3)
    assert control_plan["body"]["mathematical_task"] == (
        guided_plan["body"]["mathematical_task"])
    assert control_plan["body"]["budget"] == guided_plan["body"]["budget"]
    assert control_plan["body"]["source_firewall"] == (
        guided_plan["body"]["source_firewall"])

    with tempfile.TemporaryDirectory(
            prefix="autotqft-first-v4-input-test-") as temporary:
        frozen_inputs = FIRST.materialize_inputs(temporary)
        assert len(tuple(Path(temporary).iterdir())) == 16
        assert frozen_inputs["selection"] == FIRST.selection_document()
        for field, expected_codes in (
                ("control_raws", FIRST.CONTROL_CODES),
                ("guided_raws", FIRST.GUIDED_CODES)):
            observed_codes = []
            for raw in frozen_inputs[field]:
                envelope = CI.loads_exact_json(raw.decode("utf-8"))
                payload = Path(temporary) / envelope["body"]["payload"]["file"]
                parameter = CI.loads_exact_json(
                    payload.read_text(encoding="utf-8"))
                observed_codes.append(parameter["body"]["matrix_code"])
            assert tuple(observed_codes) == expected_codes
    changed_selection = copy.deepcopy(frozen_inputs["selection"])
    changed_selection["body"]["llm_guided"]["matrix_codes"][0] = "1101"
    rejects(lambda: FIRST.validate_selection(changed_selection),
            "a changed first-calibration selection")

    with tempfile.TemporaryDirectory(
            prefix="autotqft-pointed-bicharacter-test-") as temporary:
        control_envelope, control_raw = _write_candidate(
            temporary, "control", parameters[0],
            "deterministic_enumerator",
            "v4-lexicographic-matrix-selection@v1")
        guided_envelope, guided_raw = _write_candidate(
            temporary, "guided", parameters[0], "main_agent",
            "bounded-main-agent-v4-matrix-selection@v1")
        control_batch = (
            PROPOSAL.propose_pointed_bicharacter_symmetry_category(
                control_raw, root=temporary,
                source_mode="synthetic_regression"))
        guided_batch = (
            PROPOSAL.propose_pointed_bicharacter_symmetry_category(
                guided_raw, root=temporary,
                source_mode="synthetic_regression"))
        control_reference, control_spec_raw = control_batch.proposal(
            control_batch.proposal_ids[0])
        guided_reference, guided_spec_raw = guided_batch.proposal(
            guided_batch.proposal_ids[0])
        assert control_spec_raw == guided_spec_raw
        assert control_reference == guided_reference
        assert control_batch.request["body"]["solver_route_profile"] == (
            CONSTRUCTOR.CONSTRUCTOR_ROUTE)
        assert guided_batch.request["body"]["solver_route_profile"] == (
            CONSTRUCTOR.CONSTRUCTOR_ROUTE)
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
        # Runtime-backed work is intentionally one representative here.  The
        # pure exact constructor/transport checks retain all eight points;
        # exhaustive arm execution belongs in a monitored calibration.
        if exact_runtime_available:
            runtime_plan = EXPERIMENT.build_plan(
                "v4-representative-runtime-control",
                "deterministic_control",
                producer_kind="deterministic_enumerator",
                producer_ruleset="v4-lexicographic-matrix-selection@v1",
                proposal_slots=1)
            runtime_progress = []
            runtime_evaluation = EXPERIMENT.run_arm(
                runtime_plan, [control_raw], root=temporary,
                environment=dict(os.environ),
                progress=runtime_progress.append)
            assert [event["state"] for event in runtime_progress] == [
                "STARTED", "RETURNED"]
            runtime_row = runtime_evaluation["body"]["rows"][0]
            assert runtime_row["disposition"] == (
                EXPERIMENT._TERMINAL_DISPOSITION)
            assert runtime_row["complete_exact_nfr_materialized"] is True
            assert runtime_row["ordinary_verifier_outcome"] == "PROVED"
            assert runtime_row["terminal_success"] is True
            assert runtime_row["resources"][
                "proposal_constructor_invocations"] == 1
            assert runtime_row["resources"][
                "ordinary_verifier_invocations"] == 1
            assert runtime_row["resources"][
                "logical_validity_replay_invocations"] == 1
            assert runtime_row["resources"][
                "identity_kernel_invocations"] == 1
            assert runtime_row["resources"]["solver_invocations"] == 0

        noncanonical = control_raw + b"\n"
        rejects(
            lambda: PROPOSAL.propose_pointed_bicharacter_symmetry_category(
                noncanonical, root=temporary,
                source_mode="synthetic_regression"),
            "a noncanonical theory-candidate envelope")
        wrong_lane = CANDIDATE.build_envelope(
            temporary, "control-parameter.json", "structured_ansatz",
            "application/json", CONSTRUCTOR.PARAMETER_SCHEMA,
            "category_coordinate", "deterministic_enumerator",
            "v4-lexicographic-matrix-selection@v1", "scalar@v1",
            "braided_fusion_category", ["object_existence"])
        rejects(
            lambda: PROPOSAL.propose_pointed_bicharacter_symmetry_category(
                CI.canonical_bytes(wrong_lane), root=temporary,
                source_mode="synthetic_regression"),
            "a category-coordinate parameter envelope")
        rejects(lambda: EXPERIMENT._validate_candidate_for_plan(
            control_plan, guided_envelope, parameters[0]),
            "an LLM producer in the deterministic arm")

        poisoned = dict(os.environ)
        for name in CAMPAIGN.EXTERNAL_SOURCE_ENVIRONMENT:
            poisoned[name] = "must-not-reach-symmetry-science"
        poisoned["KB_DIR"] = "must-not-reach-symmetry-science"
        clean = PROPOSAL._scrubbed_environment(poisoned)
        assert all(
            name not in clean
            for name in set(CAMPAIGN.EXTERNAL_SOURCE_ENVIRONMENT) | {"KB_DIR"})

        invalid_plan = EXPERIMENT.build_plan(
            "invalid-slot-control", "deterministic_control",
            producer_kind="deterministic_enumerator",
            producer_ruleset="v4-invalid-slot@v1", proposal_slots=1)
        progress_events = []
        invalid_evaluation = EXPERIMENT.run_arm(
            invalid_plan, [b"{}"], root=temporary, environment={},
            progress=progress_events.append)
        assert [event["state"] for event in progress_events] == [
            "STARTED", "RETURNED"]
        assert all(
            event["unit_ordinal"] == event["unit_count"] == 1 and
            not any(event[name] for name in (
                "scientific_authority", "execution_authority",
                "resume_authority", "standalone_authority"))
            for event in progress_events)
        original_slot_row = EXPERIMENT._slot_row
        fixed_row = _synthetic_row(1, "PARAMETER_REJECTED")

        def fixed_slot_row(*_args, **_kwargs):
            return copy.deepcopy(fixed_row)

        def broken_progress(_event):
            raise RuntimeError("synthetic broken observation sink")

        try:
            EXPERIMENT._slot_row = fixed_slot_row
            observed = EXPERIMENT.run_arm(
                invalid_plan, [b"{}"], root=temporary, environment={},
                progress=lambda _event: None)
            broken = EXPERIMENT.run_arm(
                invalid_plan, [b"{}"], root=temporary, environment={},
                progress=broken_progress)
            assert observed == broken

            failure_events = []

            def failing_slot_row(*_args, **_kwargs):
                raise RuntimeError("synthetic slot failure")

            EXPERIMENT._slot_row = failing_slot_row
            rejects(lambda: EXPERIMENT.run_arm(
                invalid_plan, [b"{}"], root=temporary, environment={},
                progress=failure_events.append),
                "an uncaught synthetic slot failure")
            assert [event["state"] for event in failure_events] == [
                "STARTED", "FAILED"]
        finally:
            EXPERIMENT._slot_row = original_slot_row
        assert invalid_evaluation["body"]["proposal_accounting"] == {
            "proposal_slot_count": 1,
            "complete_exact_nfr_materialization_count": 0,
            "terminal_complete_verified_slot_count": 0,
            "distinct_terminal_braided_category_identity_count": 0,
            "terminal_identity_duplicate_slot_count": 0,
            "exact_rejection_count": 1,
            "unresolved_count": 0,
            "terminal_distinct_verified_yield": {
                "numerator": 0, "denominator": 1},
        }
        assert invalid_evaluation["body"][
            "verification_resource_accounting"][
                "ordinary_verifier_invocations"] == 0

    identity_a = "SP2-sha256-" + "a" * 64
    identity_b = "SP2-sha256-" + "b" * 64
    control_rows = [
        _synthetic_row(1, EXPERIMENT._TERMINAL_DISPOSITION, identity_a),
        _synthetic_row(2, EXPERIMENT._TERMINAL_DISPOSITION, identity_a),
        _synthetic_row(3, "PARAMETER_REJECTED"),
    ]
    guided_rows = [
        _synthetic_row(1, EXPERIMENT._TERMINAL_DISPOSITION, identity_a),
        _synthetic_row(2, EXPERIMENT._TERMINAL_DISPOSITION, identity_b),
        _synthetic_row(3, "VERIFIER_NORMAL_RETURN_UNRESOLVED"),
    ]
    control_evaluation = EXPERIMENT._evaluation_document(
        control_plan, control_rows)
    guided_evaluation = EXPERIMENT._evaluation_document(
        guided_plan, guided_rows)
    assert control_evaluation["body"]["proposal_accounting"] == {
        "proposal_slot_count": 3,
        "complete_exact_nfr_materialization_count": 2,
        "terminal_complete_verified_slot_count": 2,
        "distinct_terminal_braided_category_identity_count": 1,
        "terminal_identity_duplicate_slot_count": 1,
        "exact_rejection_count": 1,
        "unresolved_count": 0,
        "terminal_distinct_verified_yield": {"numerator": 1, "denominator": 3},
    }
    comparison = EXPERIMENT.compare_evaluations(
        control_evaluation, guided_evaluation,
        control_plan=control_plan, guided_plan=guided_plan)
    assert comparison["body"]["terminal_identity_overlap_count"] == 1
    assert comparison["body"][
        "deterministic_only_terminal_identity_count"] == 0
    assert comparison["body"]["llm_guided_only_terminal_identity_count"] == 1
    assert comparison["body"]["permanent_llm_share_selected"] is False

    first_control_rows = [
        _synthetic_row(ordinal, "EXACT_VERIFIER_REJECTED")
        for ordinal in range(1, 5)]
    first_guided_rows = copy.deepcopy(first_control_rows)
    for rows, codes, raws in (
            (first_control_rows, FIRST.CONTROL_CODES,
             frozen_inputs["control_raws"]),
            (first_guided_rows, FIRST.GUIDED_CODES,
             frozen_inputs["guided_raws"])):
        for row, code, raw in zip(rows, codes, raws):
            row["matrix_code"] = code
            row["submitted_bytes_sha256"] = hashlib.sha256(raw).hexdigest()
    first_control_evaluation = EXPERIMENT._evaluation_document(
        frozen_inputs["control_plan"], first_control_rows)
    first_guided_evaluation = EXPERIMENT._evaluation_document(
        frozen_inputs["guided_plan"], first_guided_rows)
    first_comparison = EXPERIMENT.compare_evaluations(
        first_control_evaluation, first_guided_evaluation,
        control_plan=frozen_inputs["control_plan"],
        guided_plan=frozen_inputs["guided_plan"])
    first_observation = FIRST._observation(
        frozen_inputs, first_control_evaluation,
        first_guided_evaluation, first_comparison)
    assert FIRST.validate_observation(first_observation) == first_observation
    changed_observation = copy.deepcopy(first_observation)
    changed_observation["body"]["scientific_verdict"] = "PROVED"
    changed_observation["observation_id"] = FIRST._content_id(
        "pointed-v4-calibration-observation-sha256-", "OBSERVATION",
        changed_observation["body"])
    rejects(lambda: FIRST.validate_observation(changed_observation),
            "a reminted first calibration with a scientific verdict")
    changed_observation = copy.deepcopy(first_observation)
    changed_observation["body"]["deterministic_evaluation"]["body"][
        "rows"][0]["matrix_code"] = FIRST.CONTROL_CODES[1]
    changed_observation["body"]["deterministic_evaluation"][
        "evaluation_id"] = EXPERIMENT._content_id(
            EXPERIMENT._EVALUATION_PREFIX, "EVALUATION",
            changed_observation["body"]["deterministic_evaluation"]["body"])
    changed_observation["body"]["comparison"]["body"][
        "deterministic_evaluation"] = EXPERIMENT._reference(
            changed_observation["body"]["deterministic_evaluation"],
            "evaluation_id", EXPERIMENT.EVALUATION_SCHEMA)
    changed_observation["body"]["comparison"]["comparison_id"] = (
        EXPERIMENT._content_id(
            EXPERIMENT._COMPARISON_PREFIX, "COMPARISON",
            changed_observation["body"]["comparison"]["body"]))
    changed_observation["observation_id"] = FIRST._content_id(
        "pointed-v4-calibration-observation-sha256-", "OBSERVATION",
        changed_observation["body"])
    rejects(lambda: FIRST.validate_observation(changed_observation),
            "a reminted first calibration with changed matrix order")

    incomplete_as_success = copy.deepcopy(control_rows)
    incomplete_as_success[2]["terminal_success"] = True
    rejects(lambda: EXPERIMENT._evaluation_document(
        control_plan, incomplete_as_success),
        "an incomplete proposal counted as terminal success")
    solver_crossing = copy.deepcopy(control_rows)
    solver_crossing[0]["resources"]["solver_invocations"] = 1
    rejects(lambda: EXPERIMENT._evaluation_document(
        control_plan, solver_crossing),
        "a symmetry calibration row that invoked a solver")
    disagreement = _synthetic_row(
        1, "IDENTITY_DISAGREEMENT_UNRESOLVED")
    assert EXPERIMENT._validate_rows([disagreement])[0]["resources"] == (
        disagreement["resources"])
    assert disagreement["resources"][
        "logical_validity_replay_invocations"] == 1
    assert disagreement["resources"]["identity_kernel_invocations"] == 0
    changed_evaluation = copy.deepcopy(control_evaluation)
    changed_evaluation["body"]["c6_or_c7_assurance_computed"] = True
    changed_evaluation["evaluation_id"] = EXPERIMENT._content_id(
        EXPERIMENT._EVALUATION_PREFIX, "EVALUATION",
        changed_evaluation["body"])
    rejects(lambda: EXPERIMENT.validate_evaluation(changed_evaluation),
            "a reminted evaluation that crossed into C6/C7 assurance")
    changed_comparison = copy.deepcopy(comparison)
    changed_comparison["body"]["permanent_llm_share_selected"] = True
    changed_comparison["comparison_id"] = EXPERIMENT._content_id(
        EXPERIMENT._COMPARISON_PREFIX, "COMPARISON",
        changed_comparison["body"])
    rejects(lambda: EXPERIMENT.validate_comparison(changed_comparison),
            "a reminted comparison selecting a permanent LLM share")

    print(
        "theory_symmetry_pointed_bicharacter_method_experiment_test: PASS "
        "stratum=8 exact_nfr=8 matched_bridge=true method_neutral=true "
        "logical_transport=true representative_terminal_runtime=%s "
        "denominator_retained=true "
        "distinct_identity_accounting=true source_firewall=true "
        "authority=false" % str(exact_runtime_available).lower())


if __name__ == "__main__":
    main()
