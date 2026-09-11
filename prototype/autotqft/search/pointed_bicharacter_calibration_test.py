#!/usr/bin/env python3
"""Recorded V4 accounting controls and one actual public category consumer.

Accounting fixtures use synthetic receipts; they are not verification evidence.
"""

from __future__ import annotations

import copy
import hashlib
import json
import os
from pathlib import Path
import tempfile

import canonical_identity as CI
from autotqft.completion import finite_symmetry as COMPLETION
from autotqft.evidence import finite_symmetry as BRIDGE
from autotqft.evidence import reference as REFERENCE
from autotqft.search import candidate as CANDIDATE
import theory_agent_run_manifest as AGENT_RUN
from . import pointed_bicharacter_calibration as CALIBRATION
from . import pointed_bicharacter_experiment as EXPERIMENT
from . import pointed_bicharacter_response as RESPONSE
from . import pointed_bicharacter as CONSTRUCTOR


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
        "profile": "finite-symmetry-pointed-v4-s1",
        "backend": backend,
        "model": "bounded-v4-test-model",
        "started": 1,
        "seconds": 1.25,
        "verdict": "ACCEPTED",
        "adjudicator": (
            "autotqft.search.pointed_bicharacter_response.validate"),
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
    (
        candidate, _candidate_reference, _candidate_raw,
        parameter, _parameter_reference, _parameter_raw,
    ) = COMPLETION.load_pointed_bicharacter_candidate(candidate_raw, root)
    batch = COMPLETION.complete_pointed_bicharacter(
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
        EXPERIMENT.build_evaluation(inputs[plan_key], rows),
        tuple(terminals),
    )


def _retained_rows(evaluation, terminals, stem):
    rows = []
    for terminal in terminals:
        ordinal = terminal["ordinal"]
        evaluation_row = evaluation["body"]["rows"][ordinal - 1]
        result_raw = CI.canonical_bytes({
            "test": "retained-v4-calibration", "ordinal": ordinal})
        rows.append({
            "ordinal": ordinal,
            "member_directory": "members/%s-%02d" % (stem, ordinal),
            "result": REFERENCE.build(
                "synthetic-retained-result-%s-%02d" % (stem, ordinal),
                BRIDGE.SCHEMA, result_raw),
            "complete_presentation": terminal["proposal_artifact"],
            "verification_receipt_id": evaluation_row[
                "ordinary_verifier_receipt_id"],
            "braided_category_identity_id": evaluation_row[
                "braided_category_identity_id"],
            "public_reopen_passed": True,
        })
    return rows


def _remint_observation(document):
    document["observation_id"] = CALIBRATION._content_id(document["body"])
    return document


def _fixture_inputs(root, response, manifest_raw):
    """Test-only inputs; no model execution or experiment publication."""
    control_plan, guided_plan = EXPERIMENT.build_paired_plans(
        RESPONSE.EXPERIMENT_KEY, deterministic_ruleset=CALIBRATION.CONTROL_RULESET,
        llm_ruleset=RESPONSE.PRODUCER_RULESET, llm_producer_kind="untrusted_worker",
        proposal_slots=RESPONSE.PROPOSAL_COUNT)
    parameters = {p["body"]["matrix_code"]: p for p in CONSTRUCTOR.all_parameters()}
    inputs = {"root": str(root), "control_plan": control_plan,
              "guided_plan": guided_plan, "response": response,
              "manifest_raw": manifest_raw}
    (root / "response.json").write_bytes(AGENT_RUN.artifact_bytes(response))
    (root / "agent-run.json").write_bytes(manifest_raw)
    for arm, stem, codes, producer, ruleset in (
            ("control", "deterministic", CALIBRATION.CONTROL_CODES,
             "deterministic_enumerator", CALIBRATION.CONTROL_RULESET),
            ("guided", "llm-guided", response["matrix_codes"],
             "untrusted_worker", RESPONSE.PRODUCER_RULESET)):
        raws = []
        for ordinal, code in enumerate(codes, 1):
            prefix = "%s-%02d" % (stem, ordinal)
            payload = prefix + "-parameter.json"
            (root / payload).write_bytes(CI.canonical_bytes(parameters[code]))
            raw = CI.canonical_bytes(CANDIDATE.build_parameter_candidate(
                str(root), payload, CONSTRUCTOR.PARAMETER_SCHEMA,
                "symmetry_coordinate", producer, ruleset))
            (root / (prefix + "-candidate.json")).write_bytes(raw)
            raws.append(raw)
        inputs[arm + "_codes"] = tuple(codes)
        inputs[arm + "_raws"] = tuple(raws)
    return inputs


def _fixture_observation(inputs, control, guided, comparison, retained):
    body = {
        "authority": CALIBRATION._AUTHORITY,
        "response": inputs["response"],
        "agent_run_manifest_raw_json": inputs["manifest_raw"].decode(),
        "deterministic_plan": inputs["control_plan"],
        "llm_guided_plan": inputs["guided_plan"],
        "frozen_candidate_inputs": {
            arm: [{"ordinal": i, "matrix_code": code, "byte_count": len(raw),
                   "sha256": hashlib.sha256(raw).hexdigest()}
                  for i, (raw, code) in enumerate(zip(
                      inputs[key + "_raws"], inputs[key + "_codes"]), 1)]
            for arm, key in (("deterministic_control", "control"),
                             ("llm_guided", "guided"))},
        "deterministic_evaluation": control,
        "llm_guided_evaluation": guided, "comparison": comparison,
        "retained_complete_categories": retained,
        "chain": {
            "model_output_is_parameter_only": True,
            "deterministic_complete_nfr_constructor_used": True,
            "ordinary_exact_verifier_used": True,
            "second_exact_logical_replay_used_for_terminal_slots": True,
            "sp2_identity_used_for_terminal_slots": True,
            "complete_terminal_presentations_retained": True,
            "public_retained_category_bridge_used": True,
            "all_terminal_categories_publicly_reopened": True,
            "proposal_origin_consumed_by_science_route": False},
        "source_firewall": {
            "external_database_rows_available_to_model": False,
            "prior_product_catalogue_available_to_model": False,
            "post_freeze_comparison_answers_available_to_model": False,
            "configured_tools": [], "feedback_round_count": 0},
        "known_finite_calibration_not_discovery": True,
        "scientific_verdict": "NONE",
        "authorities": dict(CALIBRATION._FALSE_AUTHORITIES)}
    return _remint_observation({"schema": CALIBRATION.OBSERVATION_SCHEMA,
                               "body": body})


def main():
    response = RESPONSE.build(["1101", "1011", "1101", "0010"])
    response_raw = AGENT_RUN.artifact_bytes(response)
    manifest_raw = _manifest(response_raw)

    with tempfile.TemporaryDirectory(
            prefix="autotqft-v4-generated-test-") as temporary:
        root = Path(temporary) / "inputs"
        root.mkdir()
        inputs = _fixture_inputs(root, response, manifest_raw)
        CALIBRATION._validate_root_topology(root)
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
                CANDIDATE.validate_parameter_candidate(
                    envelope, root=str(root))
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
        control_retained = _retained_rows(
            control, control_terminals, "deterministic")
        guided_retained = _retained_rows(
            guided, guided_terminals, "llm-guided")
        observation = _fixture_observation(
            inputs, control, guided, comparison,
            {"deterministic_control": control_retained,
             "llm_guided": guided_retained})
        assert CALIBRATION.validate_observation(observation) == observation
        assert observation["body"]["response"]["matrix_codes"] == (
            response["matrix_codes"])
        retained = observation["body"]["retained_complete_categories"]
        assert len(retained["deterministic_control"]) == 4
        assert len(retained["llm_guided"]) == 4
        assert all(
            row["public_reopen_passed"] is True
            for rows in retained.values() for row in rows)

        changed = copy.deepcopy(observation)
        changed["body"]["retained_complete_categories"][
            "llm_guided"][0]["complete_presentation"]["sha256"] = "0" * 64
        _remint_observation(changed)
        _rejects(
            lambda: CALIBRATION.validate_observation(changed),
            "a reminted complete-presentation reference with a stale digest")

        changed = copy.deepcopy(observation)
        changed["body"]["authorities"]["scientific_authority"] = True
        _remint_observation(changed)
        _rejects(
            lambda: CALIBRATION.validate_observation(changed),
            "a reminted scientific authority")

        changed = copy.deepcopy(observation)
        fake_id = "solver-proposal-sha256-" + "0" * 64
        changed_retained = changed["body"][
            "retained_complete_categories"]["deterministic_control"][0]
        changed_retained["complete_presentation"]["artifact_id"] = fake_id
        changed_evaluation = changed["body"]["deterministic_evaluation"]
        changed_evaluation["body"]["rows"][0][
            "proposal_artifact_id"] = fake_id
        changed_evaluation["evaluation_id"] = EXPERIMENT._content_id(
            EXPERIMENT._EVALUATION_PREFIX, "EVALUATION",
            changed_evaluation["body"])
        changed_comparison = changed["body"]["comparison"]
        changed_comparison["body"]["deterministic_evaluation"] = (
            EXPERIMENT.document_reference(
                changed_evaluation, "evaluation_id",
                EXPERIMENT.EVALUATION_SCHEMA))
        changed_comparison["comparison_id"] = EXPERIMENT._content_id(
            EXPERIMENT._COMPARISON_PREFIX, "COMPARISON",
            changed_comparison["body"])
        _remint_observation(changed)
        _rejects(
            lambda: CALIBRATION.validate_observation(changed),
            "a reminted non-content-derived proposal identity")

        exact_runtime_available = bool(
            os.environ.get("JULIA_BIN", "").strip() and
            os.environ.get("JULIA_VERIFY_PROJECT", "").strip())
        if exact_runtime_available:
            member = Path(temporary) / "retained-member"
            summary = BRIDGE.run_real(
                "deterministic-01-candidate.json",
                source_root=str(root), output_directory=str(member),
                repo=str(Path(__file__).resolve().parents[3]),
                environment=dict(os.environ))
            reopened = BRIDGE.reopen(member)
            retained_member = BRIDGE.inspect_retained_result(member, reopened)
            assert summary["disposition"] == (
                EXPERIMENT._TERMINAL_DISPOSITION)
            assert summary["complete_exact_nfr_materialized"] is True
            spec = CI.loads_exact_json(
                retained_member["complete_spec_raw"].decode("utf-8"))
            assert (len(spec["N"]), len(spec["F"]), len(spec["R"])) == (
                16, 27, 9)
            assert reopened["public_durable_reopen_passed"] is True
            assert retained_member["source_candidate_raw"] == inputs["control_raws"][0]
            assert retained_member["source_parameter_raw"] == (
                root / "deterministic-01-parameter.json").read_bytes()

        parameter_path = root / "deterministic-01-parameter.json"
        original_parameter_raw = parameter_path.read_bytes()
        parameter_path.write_bytes(
            (root / "deterministic-02-parameter.json").read_bytes())
        _rejects(
            lambda: CALIBRATION._candidate_metadata(
                inputs["control_raws"][0], root, inputs["control_plan"]),
            "a valid but differently bound frozen parameter")
        parameter_path.write_bytes(original_parameter_raw)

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
        _rejects(
            lambda: (CALIBRATION._response_from_raw(changed_response_raw),
                     CALIBRATION._manifest_from_raw(
                         changed_manifest_raw, changed_response_raw)), label)

    with tempfile.TemporaryDirectory() as temporary:
        output = Path(temporary) / "aggregate"
        output.mkdir()
        (output / "inputs").mkdir()
        (output / "members").mkdir()
        pending = output / ".OBSERVATION.pending.json"
        pending.write_bytes(b"{}")
        _rejects(
            lambda: CALIBRATION._validate_output_topology(output, set()),
            "a pending observation as a final aggregate root")
        pending.replace(output / CALIBRATION.OBSERVATION_FILE)
        CALIBRATION._validate_output_topology(output, set())

    print(
        "theory_symmetry_pointed_bicharacter_generated_calibration_test: "
        "PASS accounting_slots=4+4 synthetic_receipts=true "
        "accepted_manifest_contract=true public_complete_v4_consumer=%s "
        "authority=false" %
        str(exact_runtime_available).lower())


if __name__ == "__main__":
    main()
