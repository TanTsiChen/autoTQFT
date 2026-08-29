#!/usr/bin/env python3
"""Bridge one real model V4 parameter response to the existing exact chain.

The accepted response and its ``openai-compat`` AgentSystem manifest are
untrusted proposal provenance.  Four selected matrix codes and four fixed
deterministic controls are materialized before verification, then consumed by
the existing pointed-bicharacter constructor, ordinary verifier, logical
replay, and SP2 identity path.  Every terminal slot retains its complete exact
N/F/R presentation in the returned in-memory observation.

This module creates no database, resume state, admission, novelty claim,
permanent proposer allocation, writer output, or scientific verdict.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import tempfile

import jsonschema

import canonical_identity as CI
import db_schema as DBS
import solver_verifier_proposal_adapters as PROPOSAL
import symmetry_pointed_bicharacter as CONSTRUCTOR
import theory_agent_run_manifest as AGENT_RUN
import theory_candidate as CANDIDATE
import theory_symmetry_pointed_bicharacter_first_calibration as FIRST
import theory_symmetry_pointed_bicharacter_method_experiment as EXPERIMENT
import theory_symmetry_pointed_bicharacter_proposal_response as RESPONSE


OBSERVATION_SCHEMA = (
    "symmetry-pointed-bicharacter-generated-calibration-observation@v1-"
    "candidate")
_OBSERVATION_PREFIX = (
    "symmetry-pointed-bicharacter-generated-calibration-sha256-")
_DOMAIN = b"autoTQFT\0pointed-v4-generated-calibration@v1\0"
_AUTHORITY = "real_model_proposal_calibration_no_scientific_or_lifecycle_authority"
_PROGRESS_PREFIX = "AUTOTQFT_PROGRESS "
_ROOT_FIXED_FILES = frozenset({"response.json", "agent-run.json"})
_FALSE_AUTHORITIES = {
    "scientific_authority": False,
    "execution_authority": False,
    "resume_authority": False,
    "standalone_authority": False,
    "family_exhaustion_authority": False,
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
}


class GeneratedPointedBicharacterCalibrationRejected(ValueError):
    """The generated input, complete output, or authority boundary changed."""


def _reject(message):
    raise GeneratedPointedBicharacterCalibrationRejected(message)


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    try:
        return CI.loads_exact_json(CI.canonical_bytes(value).decode("utf-8"))
    except (TypeError, UnicodeError, ValueError) as exc:
        raise GeneratedPointedBicharacterCalibrationRejected(
            "generated symmetry calibration value is not exact JSON") from exc


def _content_id(body):
    return _OBSERVATION_PREFIX + _sha256(
        _DOMAIN + b"OBSERVATION\0" + CI.canonical_bytes(body))


def _write_new(path, document):
    raw = CI.canonical_bytes(document)
    _write_raw_new(path, raw)
    return raw


def _write_raw_new(path, raw):
    if not isinstance(raw, bytes) or not raw:
        _reject("generated symmetry calibration raw input is absent")
    try:
        with open(path, "xb", buffering=0) as handle:
            offset = 0
            while offset < len(raw):
                written = handle.write(raw[offset:])
                if not written:
                    _reject("generated symmetry calibration write stalled")
                offset += written
            os.fsync(handle.fileno())
    except GeneratedPointedBicharacterCalibrationRejected:
        raise
    except OSError as exc:
        raise GeneratedPointedBicharacterCalibrationRejected(
            "generated symmetry calibration input could not be frozen") from exc


def _fsync_directory(path):
    descriptor = os.open(
        os.fspath(path), os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def _response_from_raw(raw):
    if not isinstance(raw, bytes) or not raw:
        _reject("generated symmetry response bytes are absent")
    try:
        response = json.loads(raw.decode("utf-8"))
        validated = RESPONSE.validate(response)
    except (TypeError, UnicodeError, ValueError) as exc:
        raise GeneratedPointedBicharacterCalibrationRejected(
            "generated symmetry response is invalid") from exc
    if raw != AGENT_RUN.artifact_bytes(validated):
        _reject("generated symmetry response artifact bytes changed")
    return validated


def _manifest_from_raw(raw, response_raw):
    try:
        return AGENT_RUN.validate(
            raw, response_raw,
            kind="experimental-propose-symmetry-parameter",
            profile="theory-proposer-experiment",
            backend="openai-compat",
            adjudicator=(
                "theory_symmetry_pointed_bicharacter_proposal_response."
                "validate"),
            artifact_prefix="proposals/theory/",
            wall_time_budget_seconds=1800,
            max_output_tokens=4096)
    except AGENT_RUN.TheoryAgentRunManifestRejected as exc:
        raise GeneratedPointedBicharacterCalibrationRejected(
            "generated symmetry agent-run manifest changed") from exc


def _candidate(root, stem, parameter, producer_kind, producer_ruleset):
    payload_file = stem + "-parameter.json"
    _write_new(root / payload_file, parameter)
    envelope = CANDIDATE.build_envelope(
        os.fspath(root), payload_file, "structured_ansatz",
        "application/json", CONSTRUCTOR.PARAMETER_SCHEMA,
        "symmetry_coordinate", producer_kind, producer_ruleset,
        "scalar@v1", "braided_fusion_category", ["object_existence"])
    return _write_new(root / (stem + "-candidate.json"), envelope)


def _expected_root_files():
    generated = set(_ROOT_FIXED_FILES)
    for arm in ("deterministic", "llm-guided"):
        for ordinal in range(1, RESPONSE.PROPOSAL_COUNT + 1):
            stem = "%s-%02d" % (arm, ordinal)
            generated.add(stem + "-parameter.json")
            generated.add(stem + "-candidate.json")
    return frozenset(generated)


def _validate_root_topology(root):
    try:
        entries = {path.name: path for path in root.iterdir()}
    except OSError as exc:
        raise GeneratedPointedBicharacterCalibrationRejected(
            "generated symmetry input root could not be inventoried") from exc
    if set(entries) != _expected_root_files():
        _reject("generated symmetry input topology changed")
    for path in entries.values():
        metadata = path.lstat()
        if (
                path.is_symlink() or
                not stat.S_ISREG(metadata.st_mode) or
                metadata.st_nlink != 1):
            _reject("generated symmetry input leaf changed type")


def materialize_inputs(root_directory, response_raw, manifest_raw):
    """Freeze the response, run manifest, and all eight candidate inputs."""
    root = Path(root_directory).absolute()
    response = _response_from_raw(response_raw)
    manifest = _manifest_from_raw(manifest_raw, response_raw)
    if (
            root.is_symlink() or not root.is_dir() or
            any(root.iterdir())):
        _reject("generated symmetry input root must be one empty directory")
    parameters = {
        parameter["body"]["matrix_code"]: parameter
        for parameter in CONSTRUCTOR.all_parameters()}
    if set(parameters) != {
            point["matrix_code"] for point in
            CONSTRUCTOR.stratum_document()["body"]["parameter_points"]}:
        _reject("generated symmetry parameter denominator changed")

    control_plan, guided_plan = EXPERIMENT.build_paired_plans(
        RESPONSE.EXPERIMENT_KEY,
        deterministic_ruleset=FIRST.CONTROL_RULESET,
        llm_ruleset=RESPONSE.PRODUCER_RULESET,
        llm_producer_kind="untrusted_worker",
        proposal_slots=RESPONSE.PROPOSAL_COUNT)
    _write_raw_new(root / "response.json", response_raw)
    _write_raw_new(root / "agent-run.json", manifest_raw)
    control_raws = tuple(
        _candidate(
            root, "deterministic-%02d" % ordinal, parameters[code],
            "deterministic_enumerator", FIRST.CONTROL_RULESET)
        for ordinal, code in enumerate(FIRST.CONTROL_CODES, 1))
    guided_raws = tuple(
        _candidate(
            root, "llm-guided-%02d" % ordinal, parameters[code],
            "untrusted_worker", RESPONSE.PRODUCER_RULESET)
        for ordinal, code in enumerate(response["matrix_codes"], 1))
    _fsync_directory(root)
    _validate_root_topology(root)
    return {
        "root": os.fspath(root),
        "response": response,
        "response_raw": response_raw,
        "manifest": manifest,
        "manifest_raw": manifest_raw,
        "control_plan": control_plan,
        "guided_plan": guided_plan,
        "control_codes": tuple(FIRST.CONTROL_CODES),
        "guided_codes": tuple(response["matrix_codes"]),
        "control_raws": control_raws,
        "guided_raws": guided_raws,
    }


def _candidate_bindings(raws, codes):
    return [
        {
            "ordinal": ordinal,
            "matrix_code": code,
            "byte_count": len(raw),
            "sha256": _sha256(raw),
        }
        for ordinal, (raw, code) in enumerate(zip(raws, codes), 1)]


def _terminal_presentations(terminals):
    rows = []
    for terminal in terminals:
        if (
                type(terminal) is not dict or
                set(terminal) != {"ordinal", "proposal_artifact", "spec_raw"}):
            _reject("terminal generated symmetry presentation fields changed")
        reference = _copy_exact(terminal["proposal_artifact"])
        raw = terminal["spec_raw"]
        try:
            PROPOSAL.CONTRACT._validate_artifact_reference(reference)
            spec = CI.loads_exact_json(raw.decode("utf-8"))
            DBS.validate_spec_v3(spec)
        except (
                KeyError, TypeError, UnicodeError, ValueError,
                jsonschema.ValidationError) as exc:
            raise GeneratedPointedBicharacterCalibrationRejected(
                "terminal generated symmetry presentation is invalid") from exc
        typed_digest = _sha256(CI.canonical_bytes([
            "autotqft-solver-proposal-artifact@v1",
            PROPOSAL.BRAIDED_PRESENTATION_PROFILE,
            len(raw),
            _sha256(raw),
        ]))
        if (
                CI.canonical_bytes(spec) != raw or
                reference["artifact_schema"] !=
                    PROPOSAL.BRAIDED_PRESENTATION_PROFILE or
                reference["artifact_id"] !=
                    "solver-proposal-sha256-" + typed_digest or
                reference["byte_count"] != len(raw) or
                reference["sha256"] != _sha256(raw)):
            _reject("terminal generated symmetry presentation binding changed")
        rows.append({
            "ordinal": terminal["ordinal"],
            "proposal_artifact": reference,
            "presentation": spec,
        })
    return rows


def _observation(inputs, control, guided, comparison,
                 control_terminals, guided_terminals):
    body = {
        "authority": _AUTHORITY,
        "response": inputs["response"],
        # Keep the already validated portable manifest bytes exact.  Its
        # operational ``seconds`` member may be a finite JSON float, which is
        # intentionally outside the exact scientific-identity value domain.
        "agent_run_manifest_raw_json": inputs["manifest_raw"].decode("utf-8"),
        "deterministic_plan": inputs["control_plan"],
        "llm_guided_plan": inputs["guided_plan"],
        "frozen_candidate_inputs": {
            "deterministic_control": _candidate_bindings(
                inputs["control_raws"], inputs["control_codes"]),
            "llm_guided": _candidate_bindings(
                inputs["guided_raws"], inputs["guided_codes"]),
        },
        "deterministic_evaluation": control,
        "llm_guided_evaluation": guided,
        "comparison": comparison,
        "terminal_complete_presentations": {
            "deterministic_control": _terminal_presentations(
                control_terminals),
            "llm_guided": _terminal_presentations(guided_terminals),
        },
        "chain": {
            "model_output_is_parameter_only": True,
            "deterministic_complete_nfr_constructor_used": True,
            "ordinary_exact_verifier_used": True,
            "second_exact_logical_replay_used_for_terminal_slots": True,
            "sp2_identity_used_for_terminal_slots": True,
            "complete_terminal_presentations_retained": True,
            "proposal_origin_consumed_by_science_route": False,
        },
        "source_firewall": {
            "external_database_rows_available_to_model": False,
            "prior_product_catalogue_available_to_model": False,
            "post_freeze_comparison_answers_available_to_model": False,
            "configured_tools": [],
            "feedback_round_count": 0,
        },
        "known_finite_calibration_not_discovery": True,
        "scientific_verdict": "NONE",
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    return validate_observation({
        "schema": OBSERVATION_SCHEMA,
        "observation_id": _content_id(body),
        "body": body,
    })


def _validate_terminal_rows(rows, evaluation):
    if type(rows) is not list:
        _reject("generated symmetry terminal presentations are not a list")
    evaluation_rows = evaluation["body"]["rows"]
    expected_ordinals = [
        row["ordinal"] for row in evaluation_rows if row["terminal_success"]]
    if [row.get("ordinal") for row in rows if type(row) is dict] != (
            expected_ordinals):
        _reject("generated symmetry terminal presentation slots changed")
    for terminal in rows:
        if (
                type(terminal) is not dict or
                set(terminal) != {
                    "ordinal", "proposal_artifact", "presentation"}):
            _reject("generated symmetry terminal presentation fields changed")
        ordinal = terminal["ordinal"]
        evaluation_row = evaluation_rows[ordinal - 1]
        reference = terminal["proposal_artifact"]
        try:
            PROPOSAL.CONTRACT._validate_artifact_reference(reference)
            DBS.validate_spec_v3(terminal["presentation"])
            raw = CI.canonical_bytes(terminal["presentation"])
        except (
                KeyError, TypeError, ValueError,
                jsonschema.ValidationError) as exc:
            raise GeneratedPointedBicharacterCalibrationRejected(
                "generated symmetry complete presentation changed") from exc
        typed_digest = _sha256(CI.canonical_bytes([
            "autotqft-solver-proposal-artifact@v1",
            PROPOSAL.BRAIDED_PRESENTATION_PROFILE,
            len(raw),
            _sha256(raw),
        ]))
        if (
                reference["artifact_schema"] !=
                    PROPOSAL.BRAIDED_PRESENTATION_PROFILE or
                reference["artifact_id"] !=
                    "solver-proposal-sha256-" + typed_digest or
                reference["artifact_id"] !=
                    evaluation_row["proposal_artifact_id"] or
                reference["byte_count"] != len(raw) or
                reference["sha256"] != _sha256(raw)):
            _reject("generated symmetry complete presentation lost its slot")


def validate_observation(document):
    exact = _copy_exact(document)
    body = exact.get("body") if type(exact) is dict else None
    expected_body_fields = {
        "authority", "response", "agent_run_manifest_raw_json",
        "deterministic_plan", "llm_guided_plan", "frozen_candidate_inputs",
        "deterministic_evaluation", "llm_guided_evaluation", "comparison",
        "terminal_complete_presentations", "chain", "source_firewall",
        "known_finite_calibration_not_discovery", "scientific_verdict",
        "authorities",
    }
    if (
            type(exact) is not dict or
            set(exact) != {"schema", "observation_id", "body"} or
            exact.get("schema") != OBSERVATION_SCHEMA or
            type(body) is not dict or set(body) != expected_body_fields or
            exact["observation_id"] != _content_id(body) or
            body["authority"] != _AUTHORITY or
            body["known_finite_calibration_not_discovery"] is not True or
            body["scientific_verdict"] != "NONE" or
            body["authorities"] != dict(_FALSE_AUTHORITIES)):
        _reject("generated symmetry calibration identity or authority changed")
    response = RESPONSE.validate(body["response"])
    response_raw = AGENT_RUN.artifact_bytes(response)
    manifest_text = body["agent_run_manifest_raw_json"]
    if type(manifest_text) is not str or not manifest_text:
        _reject("generated symmetry manifest bytes are absent")
    try:
        manifest_raw = manifest_text.encode("utf-8")
    except UnicodeError as exc:
        raise GeneratedPointedBicharacterCalibrationRejected(
            "generated symmetry manifest bytes changed encoding") from exc
    _manifest_from_raw(manifest_raw, response_raw)

    control_plan, guided_plan = EXPERIMENT.validate_plan_pair(
        body["deterministic_plan"], body["llm_guided_plan"])
    expected_control, expected_guided = EXPERIMENT.build_paired_plans(
        RESPONSE.EXPERIMENT_KEY,
        deterministic_ruleset=FIRST.CONTROL_RULESET,
        llm_ruleset=RESPONSE.PRODUCER_RULESET,
        llm_producer_kind="untrusted_worker",
        proposal_slots=RESPONSE.PROPOSAL_COUNT)
    if control_plan != expected_control or guided_plan != expected_guided:
        _reject("generated symmetry calibration plans changed")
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
        _reject("generated symmetry calibration crossed its exact parents")

    bindings = body["frozen_candidate_inputs"]
    if type(bindings) is not dict or set(bindings) != {
            "deterministic_control", "llm_guided"}:
        _reject("generated symmetry frozen-input arms changed")
    for arm, codes, evaluation in (
            ("deterministic_control", FIRST.CONTROL_CODES, control),
            ("llm_guided", response["matrix_codes"], guided)):
        rows = bindings[arm]
        evaluation_rows = evaluation["body"]["rows"]
        if (
                type(rows) is not list or len(rows) != RESPONSE.PROPOSAL_COUNT or
                any(type(row) is not dict or set(row) != {
                    "ordinal", "matrix_code", "byte_count", "sha256"}
                    for row in rows) or
                [row["ordinal"] for row in rows] != [1, 2, 3, 4] or
                [row["matrix_code"] for row in rows] != list(codes) or
                [row["matrix_code"] for row in evaluation_rows] != list(codes) or
                [row["sha256"] for row in rows] != [
                    row["submitted_bytes_sha256"] for row in evaluation_rows] or
                any(
                    type(row["byte_count"]) is not int or
                    row["byte_count"] <= 0 or
                    type(row["sha256"]) is not str or
                    len(row["sha256"]) != 64
                    for row in rows)):
            _reject("generated symmetry frozen candidate binding changed")

    terminals = body["terminal_complete_presentations"]
    if type(terminals) is not dict or set(terminals) != {
            "deterministic_control", "llm_guided"}:
        _reject("generated symmetry terminal arms changed")
    _validate_terminal_rows(terminals["deterministic_control"], control)
    _validate_terminal_rows(terminals["llm_guided"], guided)
    if body["chain"] != {
            "model_output_is_parameter_only": True,
            "deterministic_complete_nfr_constructor_used": True,
            "ordinary_exact_verifier_used": True,
            "second_exact_logical_replay_used_for_terminal_slots": True,
            "sp2_identity_used_for_terminal_slots": True,
            "complete_terminal_presentations_retained": True,
            "proposal_origin_consumed_by_science_route": False,
    } or body["source_firewall"] != {
            "external_database_rows_available_to_model": False,
            "prior_product_catalogue_available_to_model": False,
            "post_freeze_comparison_answers_available_to_model": False,
            "configured_tools": [],
            "feedback_round_count": 0,
    }:
        _reject("generated symmetry calibration chain boundary changed")
    return exact


def _runtime_environment(environment):
    observed = dict(os.environ if environment is None else environment)
    julia = observed.get("JULIA_BIN", "").strip()
    project = observed.get("JULIA_VERIFY_PROJECT", "").strip()
    if (
            not julia or not os.path.isfile(julia) or
            not os.access(julia, os.X_OK) or
            not project or not os.path.isdir(project)):
        _reject(
            "generated symmetry calibration requires an exact Julia runtime")
    return observed


def _progress(event):
    try:
        sys.stderr.write(_PROGRESS_PREFIX + CI.canonical_json(event) + "\n")
        sys.stderr.flush()
    except Exception:
        return


def run(response_raw, manifest_raw, *, environment=None):
    """Run the fixed 4+4 calibration and return complete terminal categories."""
    runtime = _runtime_environment(environment)
    with tempfile.TemporaryDirectory(
            prefix="autotqft-v4-generated-calibration-") as temporary:
        inputs = materialize_inputs(temporary, response_raw, manifest_raw)
        control, control_terminals = (
            EXPERIMENT.run_arm_with_terminal_presentations(
                inputs["control_plan"], inputs["control_raws"],
                root=temporary, environment=runtime, progress=_progress))
        guided, guided_terminals = (
            EXPERIMENT.run_arm_with_terminal_presentations(
                inputs["guided_plan"], inputs["guided_raws"],
                root=temporary, environment=runtime, progress=_progress))
        comparison = EXPERIMENT.compare_evaluations(
            control, guided,
            control_plan=inputs["control_plan"],
            guided_plan=inputs["guided_plan"])
        return _observation(
            inputs, control, guided, comparison,
            control_terminals, guided_terminals)


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--response", required=True)
    parser.add_argument("--manifest", required=True)
    arguments = parser.parse_args(argv)
    observation = run(
        Path(arguments.response).read_bytes(),
        Path(arguments.manifest).read_bytes(),
        environment=dict(os.environ))
    sys.stdout.write(CI.canonical_json(observation) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
