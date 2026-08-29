#!/usr/bin/env python3
"""Focused controls for the real-response V4 calibration bridge."""

from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path
import tempfile

import canonical_identity as CI
import theory_agent_run_manifest as AGENT_RUN
import theory_candidate as CANDIDATE
import theory_symmetry_pointed_bicharacter_generated_calibration as CALIBRATION
import theory_symmetry_pointed_bicharacter_method_experiment as EXPERIMENT
import theory_symmetry_pointed_bicharacter_proposal_response as RESPONSE
import solver_verifier_proposal_adapters as PROPOSAL


def _rejects(action, label):
    try:
        action()
    except (TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("generated V4 calibration accepted " + label)


def _manifest(response_raw, *, backend="openai-compat", update=None):
    document = {
        "schema": "agent-run@v1",
        "run": "RUN-v4-generated",
        "task": "TASK-v4-generated",
        "kind": "experimental-propose-symmetry-parameter",
        "profile": "theory-proposer-experiment",
        "backend": backend,
        "model": "bounded-v4-test-model",
        "started": 1,
        "seconds": 1.25,
        "verdict": "ACCEPTED",
        "adjudicator": (
            "theory_symmetry_pointed_bicharacter_proposal_response.validate"),
        "artifact": "proposals/theory/TASK-v4-generated__llm_guided.json",
        "prompt_sha256": "a" * 64,
        "output_sha256": "b" * 64,
        "artifact_sha256": hashlib.sha256(response_raw).hexdigest(),
        "generation": {
            "protocol": "bounded-agent-generation-observation@v1-candidate",
            "configured_wall_time_budget_seconds": 1800,
            "configured_max_output_tokens": 4096,
            "configured_tools": [],
            "configured_tool_count": 0,
            "feedback_round_count": 0,
            "reported_usage": {
                "input_tokens": 600,
                "output_tokens": 80,
                "total_tokens": 680,
            },
            "reported_usage_complete": True,
            "actual_hidden_compute_equality_attested": False,
            "scientific_authority": False,
            "execution_authority": False,
            "permanent_proposer_role_authority": False,
        },
    }
    if update is not None:
        update(document)
    return AGENT_RUN.artifact_bytes(document)


def _terminal_row(ordinal, candidate_raw, root):
    candidate, parameter = EXPERIMENT._parameter_metadata(candidate_raw, root)
    batch = PROPOSAL.propose_pointed_bicharacter_symmetry_category(
        candidate_raw, root=root, source_mode="source_blind_discovery")
    reference, spec_raw = batch.proposal(batch.proposal_ids[0])
    identity = "SP2-sha256-" + hashlib.sha256(spec_raw).hexdigest()
    row = {
        "ordinal": ordinal,
        "submitted_bytes_sha256": hashlib.sha256(candidate_raw).hexdigest(),
        "candidate_record_id": candidate["candidate_record_id"],
        "parameter_id": parameter["parameter_id"],
        "matrix_code": parameter["body"]["matrix_code"],
        "proposal_artifact_id": reference["artifact_id"],
        "ordinary_verifier_receipt_id": "synthetic-receipt-%02d" % ordinal,
        "ordinary_verifier_outcome": "PROVED",
        "braided_category_identity_id": identity,
        "disposition": EXPERIMENT._TERMINAL_DISPOSITION,
        "complete_exact_nfr_materialized": True,
        "terminal_success": True,
        "resources": {
            "elapsed_ns": 10 * ordinal,
            "process_tree_cpu_ns": 5 * ordinal,
            "self_peak_rss_platform_units": 100,
            "children_peak_rss_platform_units": 200,
            "peak_rss_unit": "platform-native-getrusage",
            "proposal_constructor_invocations": 1,
            "ordinary_verifier_invocations": 1,
            "logical_validity_replay_invocations": 1,
            "identity_kernel_invocations": 1,
            "solver_invocations": 0,
        },
    }
    terminal = {
        "ordinal": ordinal,
        "proposal_artifact": reference,
        "spec_raw": spec_raw,
    }
    return row, terminal


def _arm(inputs, plan_key, raws_key):
    rows = []
    terminals = []
    for ordinal, raw in enumerate(inputs[raws_key], 1):
        row, terminal = _terminal_row(ordinal, raw, inputs["root"])
        rows.append(row)
        terminals.append(terminal)
    return (
        EXPERIMENT._evaluation_document(inputs[plan_key], rows),
        tuple(terminals),
    )


def _remint_observation(document):
    document["observation_id"] = CALIBRATION._content_id(document["body"])
    return document


def main():
    response = RESPONSE.build(["1101", "1011", "1101", "0010"])
    response_raw = AGENT_RUN.artifact_bytes(response)
    manifest_raw = _manifest(response_raw)

    with tempfile.TemporaryDirectory(
            prefix="autotqft-v4-generated-test-") as temporary:
        root = Path(temporary) / "inputs"
        root.mkdir()
        inputs = CALIBRATION.materialize_inputs(
            root, response_raw, manifest_raw)
        assert len(tuple(root.iterdir())) == 18
        assert inputs["control_codes"] == (
            "0010", "0011", "0100", "0101")
        assert inputs["guided_codes"] == (
            "1101", "1011", "1101", "0010")
        assert inputs["guided_codes"].count("1101") == 2
        for raws_key, producer_kind, ruleset in (
                ("control_raws", "deterministic_enumerator",
                 inputs["control_plan"]["body"]["proposal_method"][
                     "producer_ruleset"]),
                ("guided_raws", "untrusted_worker", RESPONSE.PRODUCER_RULESET)):
            for raw in inputs[raws_key]:
                envelope = CI.loads_exact_json(raw.decode("utf-8"))
                CANDIDATE.validate_envelope(envelope, root=str(root))
                assert envelope["body"]["origin"]["producer_kind"] == (
                    producer_kind)
                assert envelope["body"]["origin"]["producer_ruleset"] == (
                    ruleset)

        control, control_terminals = _arm(
            inputs, "control_plan", "control_raws")
        guided, guided_terminals = _arm(
            inputs, "guided_plan", "guided_raws")
        comparison = EXPERIMENT.compare_evaluations(
            control, guided,
            control_plan=inputs["control_plan"],
            guided_plan=inputs["guided_plan"])
        observation = CALIBRATION._observation(
            inputs, control, guided, comparison,
            control_terminals, guided_terminals)
        assert CALIBRATION.validate_observation(observation) == observation
        assert observation["body"]["response"]["matrix_codes"] == (
            response["matrix_codes"])
        terminals = observation["body"]["terminal_complete_presentations"]
        assert len(terminals["deterministic_control"]) == 4
        assert len(terminals["llm_guided"]) == 4
        for terminal in (
                terminals["deterministic_control"] +
                terminals["llm_guided"]):
            spec = terminal["presentation"]
            assert (len(spec["N"]), len(spec["F"]), len(spec["R"])) == (
                16, 27, 9)

        changed = copy.deepcopy(observation)
        presentation = changed["body"]["terminal_complete_presentations"][
            "llm_guided"][0]["presentation"]
        r_key = sorted(presentation["R"])[0]
        presentation["R"][r_key] = (
            {"rat": [-1, 1]}
            if presentation["R"][r_key] == {"rat": [1, 1]} else
            {"rat": [1, 1]})
        _remint_observation(changed)
        _rejects(
            lambda: CALIBRATION.validate_observation(changed),
            "a reminted complete presentation with a stale artifact binding")

        changed = copy.deepcopy(observation)
        changed["body"]["authorities"]["scientific_authority"] = True
        _remint_observation(changed)
        _rejects(
            lambda: CALIBRATION.validate_observation(changed),
            "a reminted scientific authority")

        changed = copy.deepcopy(observation)
        fake_id = "solver-proposal-sha256-" + "0" * 64
        changed_terminal = changed["body"][
            "terminal_complete_presentations"]["deterministic_control"][0]
        changed_terminal["proposal_artifact"]["artifact_id"] = fake_id
        changed_evaluation = changed["body"]["deterministic_evaluation"]
        changed_evaluation["body"]["rows"][0][
            "proposal_artifact_id"] = fake_id
        changed_evaluation["evaluation_id"] = EXPERIMENT._content_id(
            EXPERIMENT._EVALUATION_PREFIX, "EVALUATION",
            changed_evaluation["body"])
        changed_comparison = changed["body"]["comparison"]
        changed_comparison["body"]["deterministic_evaluation"] = (
            EXPERIMENT._reference(
                changed_evaluation, "evaluation_id",
                EXPERIMENT.EVALUATION_SCHEMA))
        changed_comparison["comparison_id"] = EXPERIMENT._content_id(
            EXPERIMENT._COMPARISON_PREFIX, "COMPARISON",
            changed_comparison["body"])
        _remint_observation(changed)
        _rejects(
            lambda: CALIBRATION.validate_observation(changed),
            "a reminted non-content-derived proposal identity")

        original_slot_result = EXPERIMENT._slot_result
        retained_row = copy.deepcopy(control["body"]["rows"][0])
        retained_terminal = copy.deepcopy(control_terminals[0])

        def fixed_slot_result(*_args, **_kwargs):
            return copy.deepcopy(retained_row), copy.deepcopy(retained_terminal)

        one_slot_plan = EXPERIMENT.build_plan(
            "v4-terminal-retention-test", "deterministic_control",
            producer_kind="deterministic_enumerator",
            producer_ruleset="v4-terminal-retention-test@v1",
            proposal_slots=1)
        try:
            EXPERIMENT._slot_result = fixed_slot_result
            retained_evaluation, retained = (
                EXPERIMENT.run_arm_with_terminal_presentations(
                    one_slot_plan, [inputs["control_raws"][0]],
                    root=str(root), environment={}))
        finally:
            EXPERIMENT._slot_result = original_slot_result
        assert retained_evaluation["body"]["rows"] == [retained_row]
        assert retained == ({"ordinal": 1, **retained_terminal},)

        extra = root / "unexpected"
        extra.write_text("unexpected", encoding="utf-8")
        _rejects(
            lambda: CALIBRATION._validate_root_topology(root),
            "an expanded frozen-input topology")

    for changed_response_raw, changed_manifest_raw, label in (
            (response_raw + b"\n", manifest_raw,
             "noncanonical response bytes"),
            (response_raw, _manifest(response_raw, backend="fake"),
             "a fake backend manifest at the real bridge"),
            (response_raw, _manifest(
                response_raw,
                update=lambda document: document.update({
                    "artifact_sha256": "0" * 64})),
             "a stale response digest"),
            (response_raw, _manifest(
                response_raw,
                update=lambda document: document["generation"].update({
                    "configured_tool_count": 1})),
             "a tool-enabled generation manifest")):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "inputs"
            root.mkdir()
            _rejects(
                lambda: CALIBRATION.materialize_inputs(
                    root, changed_response_raw, changed_manifest_raw),
                label)
            assert not any(root.iterdir())

    _rejects(
        lambda: CALIBRATION.run(
            response_raw, manifest_raw, environment={}),
        "a run without the exact Julia verifier runtime")

    print(
        "theory_symmetry_pointed_bicharacter_generated_calibration_test: "
        "PASS slots=4+4 duplicate_slots=2 complete_nfr=8 "
        "terminal_presentations=8 openai_manifest_required=true "
        "runtime_execution=UNRUN authority=false")


if __name__ == "__main__":
    main()
