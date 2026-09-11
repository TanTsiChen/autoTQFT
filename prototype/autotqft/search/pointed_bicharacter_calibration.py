#!/usr/bin/env python3
"""Read recorded V4 S1 calibrations and reopen their complete categories.

The fixed experiment producer is retired. Recorded proposal provenance,
four-plus-four slot accounting and exact member bindings remain checked here;
new candidates use the ordinary completion and retained-category bridge.
Historical records lacking constructor attachments still require their
producing source. Reading does not supply missing evidence or imply novelty.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys

import jsonschema

from autotqft.evidence import exact_json as CI
from autotqft.completion import finite_symmetry as COMPLETION
from autotqft.evidence import finite_symmetry as BRIDGE
from autotqft.evidence import reference as REFERENCE
from . import pointed_bicharacter as CONSTRUCTOR
import theory_agent_run_manifest as AGENT_RUN
from . import pointed_bicharacter_experiment as EXPERIMENT
from . import pointed_bicharacter_response as RESPONSE


OBSERVATION_SCHEMA = (
    "symmetry-pointed-bicharacter-generated-calibration-observation@v2-"
    "candidate")
_OBSERVATION_PREFIX = (
    "symmetry-pointed-bicharacter-generated-calibration-sha256-")
_DOMAIN = b"autoTQFT\0pointed-v4-generated-calibration@v2\0"
_AUTHORITY = "real_model_proposal_calibration_no_scientific_or_lifecycle_authority"
_ROOT_FIXED_FILES = frozenset({"response.json", "agent-run.json"})
_INPUTS_DIRECTORY = "inputs"
_MEMBERS_DIRECTORY = "members"
OBSERVATION_FILE = "OBSERVATION.json"
CONTROL_RULESET = "v4-lexicographic-first-four@v1"
CONTROL_CODES = ("0010", "0011", "0100", "0101")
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
_LOCAL_CODEX_BACKEND = re.compile(
    r"^codex-cli-local/[0-9A-Za-z._-]+@"
    r"[0-9]+(?:\.[0-9]+)+(?:[-+][0-9A-Za-z.-]+)?$")
_LOCAL_CODEX_TOOLS = (
    "codex-cli-runtime-tools-not-enumerated-zero-use-required",
)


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


def _read_regular(path, label):
    selected = Path(path)
    try:
        before = selected.lstat()
        if (
                selected.is_symlink() or
                not stat.S_ISREG(before.st_mode) or
                before.st_nlink != 1):
            _reject(label + " is not one regular leaf")
        raw = selected.read_bytes()
        after = selected.lstat()
    except GeneratedPointedBicharacterCalibrationRejected:
        raise
    except OSError as exc:
        raise GeneratedPointedBicharacterCalibrationRejected(
            label + " could not be read") from exc
    if (
            (before.st_dev, before.st_ino, before.st_size) !=
            (after.st_dev, after.st_ino, after.st_size) or
            len(raw) != after.st_size):
        _reject(label + " changed while it was read")
    return raw


def _read_exact(path, label):
    raw = _read_regular(path, label)
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (TypeError, UnicodeError, ValueError) as exc:
        raise GeneratedPointedBicharacterCalibrationRejected(
            label + " is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        _reject(label + " is not canonical exact JSON")
    return document, raw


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
        candidate = json.loads(raw.decode("utf-8"))
    except (TypeError, UnicodeError, ValueError) as exc:
        raise GeneratedPointedBicharacterCalibrationRejected(
            "generated symmetry agent-run manifest changed") from exc
    backend = candidate.get("backend") if type(candidate) is dict else None
    if backend == "openai-compat":
        configured_tools = ()
        max_output_tokens = 4096
    elif type(backend) is str and _LOCAL_CODEX_BACKEND.fullmatch(backend):
        configured_tools = _LOCAL_CODEX_TOOLS
        max_output_tokens = None
    else:
        _reject("generated symmetry agent-run backend changed")
    try:
        return AGENT_RUN.validate(
            raw, response_raw,
            kind="experimental-propose-symmetry-parameter",
            profile="finite-symmetry-pointed-v4-s1",
            backend=backend,
            adjudicator=(
                "autotqft.search.pointed_bicharacter_response.validate"),
            artifact_prefix="proposals/theory/",
            wall_time_budget_seconds=1800,
            max_output_tokens=max_output_tokens,
            configured_tools=configured_tools)
    except AGENT_RUN.TheoryAgentRunManifestRejected as exc:
        raise GeneratedPointedBicharacterCalibrationRejected(
            "generated symmetry agent-run manifest changed") from exc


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


def _validate_retained_rows(rows, evaluation, stem):
    if type(rows) is not list:
        _reject("generated symmetry retained categories are not a list")
    evaluation_rows = evaluation["body"]["rows"]
    expected_ordinals = [
        row["ordinal"] for row in evaluation_rows if row["terminal_success"]]
    if [row.get("ordinal") for row in rows if type(row) is dict] != (
            expected_ordinals):
        _reject("generated symmetry retained category slots changed")
    for retained in rows:
        if (
                type(retained) is not dict or
                set(retained) != {
                    "ordinal", "member_directory", "result",
                    "complete_presentation", "verification_receipt_id",
                    "braided_category_identity_id",
                    "public_reopen_passed"}):
            _reject("generated symmetry retained category fields changed")
        ordinal = retained["ordinal"]
        evaluation_row = evaluation_rows[ordinal - 1]
        expected_directory = "%s/%s-%02d" % (
            _MEMBERS_DIRECTORY, stem, ordinal)
        try:
            REFERENCE.validate(retained["result"])
            REFERENCE.validate(retained["complete_presentation"])
        except (KeyError, TypeError, ValueError) as exc:
            raise GeneratedPointedBicharacterCalibrationRejected(
                "generated symmetry retained reference is invalid") from exc
        presentation = retained["complete_presentation"]
        typed_digest = _sha256(CI.canonical_bytes([
            "autotqft-solver-proposal-artifact@v1",
            COMPLETION.BRAIDED_PRESENTATION_PROFILE,
            presentation["byte_count"], presentation["sha256"],
        ]))
        if (
                retained["member_directory"] != expected_directory or
                retained["result"]["artifact_schema"] not in
                    BRIDGE.SUPPORTED_SCHEMAS or
                presentation["artifact_schema"] !=
                    COMPLETION.BRAIDED_PRESENTATION_PROFILE or
                presentation["artifact_id"] !=
                    "solver-proposal-sha256-" + typed_digest or
                presentation["artifact_id"] !=
                    evaluation_row["proposal_artifact_id"] or
                retained["verification_receipt_id"] !=
                    evaluation_row["ordinary_verifier_receipt_id"] or
                retained["braided_category_identity_id"] !=
                    evaluation_row["braided_category_identity_id"] or
                retained["public_reopen_passed"] is not True):
            _reject("generated symmetry retained category lost its exact slot")


def validate_observation(document):
    exact = _copy_exact(document)
    body = exact.get("body") if type(exact) is dict else None
    expected_body_fields = {
        "authority", "response", "agent_run_manifest_raw_json",
        "deterministic_plan", "llm_guided_plan", "frozen_candidate_inputs",
        "deterministic_evaluation", "llm_guided_evaluation", "comparison",
        "retained_complete_categories", "chain", "source_firewall",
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
        deterministic_ruleset=CONTROL_RULESET,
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
            control["body"]["plan"] != EXPERIMENT.document_reference(
                control_plan, "plan_id", EXPERIMENT.PLAN_SCHEMA) or
            guided["body"]["plan"] != EXPERIMENT.document_reference(
                guided_plan, "plan_id", EXPERIMENT.PLAN_SCHEMA) or
            comparison["body"]["deterministic_evaluation"] !=
                EXPERIMENT.document_reference(
                    control, "evaluation_id", EXPERIMENT.EVALUATION_SCHEMA) or
            comparison["body"]["llm_guided_evaluation"] !=
                EXPERIMENT.document_reference(
                    guided, "evaluation_id", EXPERIMENT.EVALUATION_SCHEMA)):
        _reject("generated symmetry calibration crossed its exact parents")

    bindings = body["frozen_candidate_inputs"]
    if type(bindings) is not dict or set(bindings) != {
            "deterministic_control", "llm_guided"}:
        _reject("generated symmetry frozen-input arms changed")
    for arm, codes, evaluation in (
            ("deterministic_control", CONTROL_CODES, control),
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

    retained = body["retained_complete_categories"]
    if type(retained) is not dict or set(retained) != {
            "deterministic_control", "llm_guided"}:
        _reject("generated symmetry retained category arms changed")
    _validate_retained_rows(
        retained["deterministic_control"], control, "deterministic")
    _validate_retained_rows(
        retained["llm_guided"], guided, "llm-guided")
    if body["chain"] != {
            "model_output_is_parameter_only": True,
            "deterministic_complete_nfr_constructor_used": True,
            "ordinary_exact_verifier_used": True,
            "second_exact_logical_replay_used_for_terminal_slots": True,
            "sp2_identity_used_for_terminal_slots": True,
            "complete_terminal_presentations_retained": True,
            "public_retained_category_bridge_used": True,
            "all_terminal_categories_publicly_reopened": True,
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


def _candidate_metadata(candidate_raw, root, plan):
    try:
        (
            candidate, _candidate_reference, _candidate_raw,
            parameter, parameter_reference, _parameter_raw,
        ) = COMPLETION.load_pointed_bicharacter_candidate(candidate_raw, root)
    except (KeyError, OSError, TypeError, UnicodeError, ValueError,
            jsonschema.ValidationError) as exc:
        raise GeneratedPointedBicharacterCalibrationRejected(
            "generated symmetry candidate is invalid") from exc
    method = plan["body"]["proposal_method"]
    origin = candidate["body"]["origin"]
    if (
            origin["producer_kind"] != method["producer_kind"] or
            origin["producer_ruleset"] != method["producer_ruleset"] or
            parameter["body"]["stratum_id"] !=
                CONSTRUCTOR.stratum_document()["stratum_id"]):
        _reject("generated symmetry candidate differs from its matched plan")
    return candidate, parameter, parameter_reference


def _validate_output_topology(
        output, expected_members, observation_file=OBSERVATION_FILE):
    try:
        if output.is_symlink() or not output.is_dir():
            _reject("generated symmetry output root is unavailable")
        entries = {path.name: path for path in output.iterdir()}
        if set(entries) != {
                _INPUTS_DIRECTORY, _MEMBERS_DIRECTORY, observation_file}:
            _reject("generated symmetry output topology changed")
        for directory in (_INPUTS_DIRECTORY, _MEMBERS_DIRECTORY):
            path = entries[directory]
            if path.is_symlink() or not path.is_dir():
                _reject("generated symmetry output directory changed type")
        observation = entries[observation_file]
        info = observation.lstat()
        if (
                observation.is_symlink() or
                not stat.S_ISREG(info.st_mode) or info.st_nlink != 1):
            _reject("generated symmetry observation changed type")
        members = entries[_MEMBERS_DIRECTORY]
        member_entries = {path.name: path for path in members.iterdir()}
        if set(member_entries) != expected_members:
            _reject("generated symmetry retained member denominator changed")
        if any(path.is_symlink() or not path.is_dir()
               for path in member_entries.values()):
            _reject("generated symmetry retained member changed type")
    except GeneratedPointedBicharacterCalibrationRejected:
        raise
    except OSError as exc:
        raise GeneratedPointedBicharacterCalibrationRejected(
            "generated symmetry output could not be inventoried") from exc


def _reopen_exact(output, observation_file, repo):
    observation, _raw = _read_exact(
        output / observation_file, "generated symmetry observation")
    observation = validate_observation(observation)
    body = observation["body"]
    retained_by_arm = body["retained_complete_categories"]
    expected_members = {
        Path(row["member_directory"]).name
        for rows in retained_by_arm.values() for row in rows}
    _validate_output_topology(
        output, expected_members, observation_file=observation_file)
    inputs = output / _INPUTS_DIRECTORY
    _validate_root_topology(inputs)
    response_raw = _read_regular(
        inputs / "response.json", "generated symmetry response")
    manifest_raw = _read_regular(
        inputs / "agent-run.json", "generated symmetry agent-run manifest")
    if (
            response_raw != AGENT_RUN.artifact_bytes(body["response"]) or
            manifest_raw.decode("utf-8") !=
                body["agent_run_manifest_raw_json"]):
        _reject("generated symmetry frozen provenance changed")
    bindings = body["frozen_candidate_inputs"]
    evaluations = {
        "deterministic_control": body["deterministic_evaluation"],
        "llm_guided": body["llm_guided_evaluation"],
    }
    plans = {
        "deterministic_control": body["deterministic_plan"],
        "llm_guided": body["llm_guided_plan"],
    }
    for arm, stem in (
            ("deterministic_control", "deterministic"),
            ("llm_guided", "llm-guided")):
        binding_by_ordinal = {
            row["ordinal"]: row for row in bindings[arm]}
        for retained_row in retained_by_arm[arm]:
            ordinal = retained_row["ordinal"]
            candidate_raw = _read_regular(
                inputs / ("%s-%02d-candidate.json" % (stem, ordinal)),
                "generated symmetry frozen candidate")
            binding = binding_by_ordinal[ordinal]
            if (
                    len(candidate_raw) != binding["byte_count"] or
                    _sha256(candidate_raw) != binding["sha256"]):
                _reject("generated symmetry frozen candidate binding changed")
            candidate, parameter, parameter_reference = _candidate_metadata(
                candidate_raw, os.fspath(inputs), plans[arm])
            evaluation_row = evaluations[arm]["body"]["rows"][ordinal - 1]
            member = output.joinpath(*retained_row["member_directory"].split("/"))
            summary = BRIDGE.reopen(member, repo=repo)
            retained = BRIDGE.inspect_retained_result(member, summary)
            if (
                    retained["source_candidate_raw"] != candidate_raw or
                    retained["source_parameter_raw"] !=
                        CI.canonical_bytes(parameter) or
                    retained["candidate_reference"]["artifact_id"] !=
                        candidate["candidate_record_id"] or
                    retained["parameter_reference"] != parameter_reference or
                    evaluation_row["candidate_record_id"] !=
                        candidate["candidate_record_id"] or
                    evaluation_row["parameter_id"] !=
                        parameter["parameter_id"] or
                    evaluation_row["matrix_code"] !=
                        parameter["body"]["matrix_code"] or
                    retained["result_reference"] != retained_row["result"] or
                    retained["complete_presentation_reference"] !=
                        retained_row["complete_presentation"] or
                    summary.get("verification_receipt_id") !=
                        retained_row["verification_receipt_id"] or
                    summary.get("braided_category_identity_id") !=
                        retained_row["braided_category_identity_id"] or
                    summary.get("public_durable_reopen_passed") is not True):
                _reject("generated symmetry retained category changed on reopen")
    return observation


def reopen(output_directory, *, repo=BRIDGE.DEFAULT_REPO):
    """Publicly reopen one final aggregate calibration root."""
    return _reopen_exact(
        Path(output_directory).absolute(), OBSERVATION_FILE, repo)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True)
    parser.add_argument("--repo", default=BRIDGE.DEFAULT_REPO)
    parser.add_argument("--reopen", action="store_true", required=True)
    arguments = parser.parse_args(argv)
    observation = reopen(arguments.output, repo=arguments.repo)
    sys.stdout.write(CI.canonical_json(observation) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
