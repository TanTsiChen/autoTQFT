#!/usr/bin/env python3
"""Run the first frozen 4+4 V4 proposal-method calibration.

The committed selections are the pre-verification freeze boundary.  The
deterministic arm takes the first four stratum points in canonical order.  The
main-agent arm holds one off-diagonal orientation fixed and varies all four
diagonal pairs as a proposal-only quadratic-form diversity hypothesis.  This
is a known/synthetic integration calibration, not discovery and not evidence
for a permanent LLM allocation.

All eight theory-candidate envelopes and payloads are materialized before the
first verifier call.  Execution is deliberately ephemeral and non-resumable;
the caller may retain stdout as one exact observation.  No repository data,
candidate database, writer, or lifecycle state is read or changed.
"""

from __future__ import annotations

import hashlib
import os
from pathlib import Path
import sys
import tempfile
from types import MappingProxyType

import canonical_identity as CI
import symmetry_pointed_bicharacter as CONSTRUCTOR
import theory_candidate as CANDIDATE
import theory_symmetry_pointed_bicharacter_method_experiment as EXPERIMENT


SELECTION_SCHEMA = (
    "symmetry-pointed-bicharacter-first-calibration-selection@v1-candidate")
OBSERVATION_SCHEMA = (
    "symmetry-pointed-bicharacter-first-calibration-observation@v1-candidate")
EXPERIMENT_KEY = "v4-first-symmetry-calibration"
CONTROL_RULESET = "v4-lexicographic-first-four@v1"
GUIDED_RULESET = "main-agent-v4-diagonal-profile-selection@v1"
CONTROL_CODES = ("0010", "0011", "0100", "0101")
GUIDED_CODES = ("0010", "0011", "1010", "1011")
_DOMAIN = b"autoTQFT\0pointed-v4-first-calibration@v1\0"
_PROGRESS_PREFIX = "AUTOTQFT_PROGRESS "
_FALSE_AUTHORITIES = MappingProxyType({
    "scientific_authority": False,
    "execution_authority": False,
    "resume_authority": False,
    "standalone_authority": False,
    "category_validity_authority": False,
    "category_identity_authority": False,
    "global_equivalence_quotient_authority": False,
    "external_comparison_authority": False,
    "novelty_authority": False,
    "admission_authority": False,
    "release_authority": False,
    "writer_authority": False,
    "product_authority": False,
    "permanent_llm_share_authority": False,
    "permanent_proposer_role_authority": False,
})


class FirstPointedBicharacterCalibrationRejected(ValueError):
    """The frozen selection or its exact paired observation changed."""


def _reject(message):
    raise FirstPointedBicharacterCalibrationRejected(message)


def _copy_exact(value):
    try:
        return CI.loads_exact_json(CI.canonical_bytes(value).decode("utf-8"))
    except (TypeError, UnicodeError, ValueError) as exc:
        raise FirstPointedBicharacterCalibrationRejected(
            "first V4 calibration value is not exact JSON") from exc


def _content_id(prefix, kind, body):
    digest = hashlib.sha256(
        _DOMAIN + kind.encode("ascii") + b"\0" +
        CI.canonical_bytes(body)).hexdigest()
    return prefix + digest


def _selection_body():
    stratum_reference, _stratum_raw = CONSTRUCTOR.stratum_reference()
    return {
        "authority": (
            "committed_pre_verification_selection_no_scientific_verdict"),
        "experiment_key": EXPERIMENT_KEY,
        "stratum": stratum_reference,
        "proposal_slots_per_arm": 4,
        "deterministic_control": {
            "producer_kind": "deterministic_enumerator",
            "producer_ruleset": CONTROL_RULESET,
            "selection_rule": "first-four-canonical-stratum-points",
            "matrix_codes": list(CONTROL_CODES),
        },
        "llm_guided": {
            "producer_kind": "main_agent",
            "producer_ruleset": GUIDED_RULESET,
            "selection_rule": (
                "hold-m01=0-m10=1-and-cover-all-four-diagonal-pairs"),
            "matrix_codes": list(GUIDED_CODES),
            "proposal_only_hypothesis": (
                "diagonal quadratic-form profiles may improve identity "
                "diversity per proposal slot"),
        },
        "freeze_boundary": {
            "all_eight_candidate_inputs_materialized_before_verification": True,
            "external_database_rows_available": False,
            "prior_product_catalogue_available": False,
            "paired_verification_receipts_available": False,
            "sp2_partition_result_available": False,
            "representative_route_smoke_test_available": True,
            "equal_hidden_inference_compute_attested": False,
        },
        "known_synthetic_calibration_not_discovery": True,
        "scientific_verdict": "NONE",
        "authorities": dict(_FALSE_AUTHORITIES),
    }


def selection_document():
    body = _selection_body()
    return validate_selection({
        "schema": SELECTION_SCHEMA,
        "selection_id": _content_id(
            "pointed-v4-calibration-selection-sha256-", "SELECTION", body),
        "body": body,
    })


def validate_selection(document):
    exact = _copy_exact(document)
    if (
            type(exact) is not dict or
            set(exact) != {"schema", "selection_id", "body"} or
            exact.get("schema") != SELECTION_SCHEMA or
            exact.get("body") != _selection_body() or
            exact.get("selection_id") != _content_id(
                "pointed-v4-calibration-selection-sha256-", "SELECTION",
                exact.get("body"))):
        _reject("first V4 calibration selection changed")
    return exact


def _write_new(path, document):
    raw = CI.canonical_bytes(document)
    try:
        with open(path, "xb", buffering=0) as handle:
            offset = 0
            while offset < len(raw):
                written = handle.write(raw[offset:])
                if not written:
                    _reject("first V4 calibration input write made no progress")
                offset += written
            os.fsync(handle.fileno())
    except OSError as exc:
        raise FirstPointedBicharacterCalibrationRejected(
            "first V4 calibration input could not be frozen") from exc
    return raw


def _candidate(root, arm, ordinal, parameter, producer_kind, ruleset):
    stem = "%s-%02d" % (arm, ordinal)
    payload_file = stem + "-parameter.json"
    _write_new(root / payload_file, parameter)
    envelope = CANDIDATE.build_envelope(
        os.fspath(root), payload_file, "structured_ansatz",
        "application/json", CONSTRUCTOR.PARAMETER_SCHEMA,
        "symmetry_coordinate", producer_kind, ruleset, "scalar@v1",
        "braided_fusion_category", ["object_existence"])
    raw = _write_new(root / (stem + "-candidate.json"), envelope)
    return raw


def materialize_inputs(root_directory):
    root = Path(root_directory)
    if not root.is_dir() or any(root.iterdir()):
        _reject("first V4 calibration input root must be one empty directory")
    parameters = {
        parameter["body"]["matrix_code"]: parameter
        for parameter in CONSTRUCTOR.all_parameters()}
    if set(parameters) != {
            "0010", "0011", "0100", "0101",
            "1010", "1011", "1100", "1101"}:
        _reject("first V4 calibration stratum changed")
    control_plan, guided_plan = EXPERIMENT.build_paired_plans(
        EXPERIMENT_KEY,
        deterministic_ruleset=CONTROL_RULESET,
        llm_ruleset=GUIDED_RULESET,
        proposal_slots=4)
    control_raws = tuple(
        _candidate(
            root, "deterministic", ordinal, parameters[code],
            "deterministic_enumerator", CONTROL_RULESET)
        for ordinal, code in enumerate(CONTROL_CODES, 1))
    guided_raws = tuple(
        _candidate(
            root, "llm-guided", ordinal, parameters[code],
            "main_agent", GUIDED_RULESET)
        for ordinal, code in enumerate(GUIDED_CODES, 1))
    expected_files = 2 * (len(CONTROL_CODES) + len(GUIDED_CODES))
    if len(tuple(root.iterdir())) != expected_files:
        _reject("first V4 calibration did not freeze every candidate input")
    return {
        "selection": selection_document(),
        "control_plan": control_plan,
        "guided_plan": guided_plan,
        "control_raws": control_raws,
        "guided_raws": guided_raws,
    }


def _progress(event):
    try:
        sys.stderr.write(
            _PROGRESS_PREFIX + CI.canonical_json(event) + "\n")
        sys.stderr.flush()
    except Exception:
        return


def _observation(inputs, control, guided, comparison):
    input_bindings = {
        arm: [
            {
                "ordinal": ordinal,
                "byte_count": len(raw),
                "sha256": hashlib.sha256(raw).hexdigest(),
            }
            for ordinal, raw in enumerate(inputs[field], 1)]
        for arm, field in (
            ("deterministic_control", "control_raws"),
            ("llm_guided", "guided_raws"))
    }
    body = {
        "authority": "ephemeral_exact_paired_calibration_no_verdict",
        "selection": inputs["selection"],
        "control_plan": inputs["control_plan"],
        "guided_plan": inputs["guided_plan"],
        "frozen_candidate_input_bindings": input_bindings,
        "deterministic_evaluation": control,
        "llm_guided_evaluation": guided,
        "comparison": comparison,
        "known_synthetic_calibration_not_discovery": True,
        "scientific_verdict": "NONE",
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    return validate_observation({
        "schema": OBSERVATION_SCHEMA,
        "observation_id": _content_id(
            "pointed-v4-calibration-observation-sha256-", "OBSERVATION", body),
        "body": body,
    })


def validate_observation(document):
    exact = _copy_exact(document)
    body = exact.get("body") if type(exact) is dict else None
    expected_fields = {
        "authority", "selection", "control_plan", "guided_plan",
        "frozen_candidate_input_bindings", "deterministic_evaluation",
        "llm_guided_evaluation", "comparison",
        "known_synthetic_calibration_not_discovery", "scientific_verdict",
        "authorities",
    }
    if (
            type(exact) is not dict or
            set(exact) != {"schema", "observation_id", "body"} or
            exact.get("schema") != OBSERVATION_SCHEMA or
            type(body) is not dict or set(body) != expected_fields or
            exact.get("observation_id") != _content_id(
                "pointed-v4-calibration-observation-sha256-", "OBSERVATION",
                body) or
            body["authority"] !=
                "ephemeral_exact_paired_calibration_no_verdict" or
            body["known_synthetic_calibration_not_discovery"] is not True or
            body["scientific_verdict"] != "NONE" or
            body["authorities"] != dict(_FALSE_AUTHORITIES)):
        _reject("first V4 calibration observation boundary changed")
    selection = validate_selection(body["selection"])
    control_plan, guided_plan = EXPERIMENT.validate_plan_pair(
        body["control_plan"], body["guided_plan"])
    expected_control_plan, expected_guided_plan = EXPERIMENT.build_paired_plans(
        EXPERIMENT_KEY,
        deterministic_ruleset=CONTROL_RULESET,
        llm_ruleset=GUIDED_RULESET,
        proposal_slots=4)
    if (
            control_plan != expected_control_plan or
            guided_plan != expected_guided_plan):
        _reject("first V4 calibration plans crossed the frozen selection")
    control = EXPERIMENT.validate_evaluation(
        body["deterministic_evaluation"])
    guided = EXPERIMENT.validate_evaluation(body["llm_guided_evaluation"])
    comparison = EXPERIMENT.validate_comparison(body["comparison"])
    if (
            control["body"]["plan"] != EXPERIMENT._reference(
                control_plan, "plan_id", EXPERIMENT.PLAN_SCHEMA) or
            guided["body"]["plan"] != EXPERIMENT._reference(
                guided_plan, "plan_id", EXPERIMENT.PLAN_SCHEMA) or
            comparison["body"]["deterministic_evaluation"] !=
                EXPERIMENT._reference(
                    control, "evaluation_id", EXPERIMENT.EVALUATION_SCHEMA) or
            comparison["body"]["llm_guided_evaluation"] !=
                EXPERIMENT._reference(
                    guided, "evaluation_id", EXPERIMENT.EVALUATION_SCHEMA)):
        _reject("first V4 calibration observation crossed its exact parents")
    bindings = body["frozen_candidate_input_bindings"]
    if (
            type(bindings) is not dict or
            set(bindings) != {"deterministic_control", "llm_guided"}):
        _reject("first V4 calibration input binding arms changed")
    selected = selection["body"]
    for arm, evaluation, selected_codes in (
            ("deterministic_control", control,
             selected["deterministic_control"]["matrix_codes"]),
            ("llm_guided", guided,
             selected["llm_guided"]["matrix_codes"])):
        rows = bindings[arm]
        evaluation_rows = evaluation["body"]["rows"]
        expected_digests = [
            row["submitted_bytes_sha256"]
            for row in evaluation_rows]
        if (
                type(rows) is not list or len(rows) != 4 or
                any(
                    type(row) is not dict or
                    set(row) != {"ordinal", "byte_count", "sha256"}
                    for row in rows) or
                [row["ordinal"] for row in rows] != [1, 2, 3, 4] or
                [row["sha256"] for row in rows] != expected_digests or
                [row["matrix_code"] for row in evaluation_rows] !=
                    selected_codes or
                any(
                    type(row["byte_count"]) is not int or
                    row["byte_count"] <= 0 or
                    type(row["sha256"]) is not str or
                    len(row["sha256"]) != 64
                    for row in rows)):
            _reject("first V4 calibration frozen input binding changed")
    if (
            control_plan["body"]["proposal_method"] != {
                "producer_kind": "deterministic_enumerator",
                "producer_ruleset": CONTROL_RULESET} or
            guided_plan["body"]["proposal_method"] != {
                "producer_kind": "main_agent",
                "producer_ruleset": GUIDED_RULESET} or
            selected["proposal_slots_per_arm"] != 4):
        _reject("first V4 calibration plans crossed the frozen selection")
    return exact


def run(environment=None):
    with tempfile.TemporaryDirectory(
            prefix="autotqft-v4-first-calibration-") as temporary:
        inputs = materialize_inputs(temporary)
        control = EXPERIMENT.run_arm(
            inputs["control_plan"], inputs["control_raws"], root=temporary,
            environment=environment, progress=_progress)
        guided = EXPERIMENT.run_arm(
            inputs["guided_plan"], inputs["guided_raws"], root=temporary,
            environment=environment, progress=_progress)
        comparison = EXPERIMENT.compare_evaluations(
            control, guided,
            control_plan=inputs["control_plan"],
            guided_plan=inputs["guided_plan"])
        return _observation(inputs, control, guided, comparison)


def main():
    sys.stdout.write(CI.canonical_json(run(dict(os.environ))) + "\n")


if __name__ == "__main__":
    main()
