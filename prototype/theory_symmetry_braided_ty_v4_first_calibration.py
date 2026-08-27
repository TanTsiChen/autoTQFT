#!/usr/bin/env python3
"""Freeze the first matched 4+4 braided-TY V4 calibration inputs.

The deterministic arm takes the first four canonical parameter points.  The
main-agent structural arm takes four points that cover all bicharacter matrices
and balance each sign axis two-to-two.  Point 16, whose representative
ordinary/Atlas/SP2 outcome was already available, is excluded from both arms.

This module freezes inputs only.  It invokes no verifier or identity kernel and
grants no method, category, equivalence, novelty, or lifecycle verdict.
"""

from __future__ import annotations

import hashlib
import os
from pathlib import Path
import sys
from types import MappingProxyType

import canonical_identity as CI
import symmetry_braided_tambara_yamagami_v4 as CONSTRUCTOR
import theory_candidate as CANDIDATE


SELECTION_SCHEMA = (
    "symmetry-braided-ty-v4-first-calibration-selection@v1-candidate")
EXPERIMENT_KEY = "braided-ty-v4-first-matched-calibration"
CONTROL_RULESET = "braided-ty-v4-canonical-first-four@v1"
GUIDED_RULESET = "braided-ty-v4-balanced-structural-selection@v1"
CONTROL_ORDINALS = (1, 2, 3, 4)
GUIDED_ORDINALS = (8, 29, 35, 58)
KNOWN_PROBE_ORDINAL = 16
_DOMAIN = b"autoTQFT\0braided-ty-v4-first-calibration@v1\0"
_SELECTION_PREFIX = "braided-ty-v4-calibration-selection-sha256-"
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


class FirstBraidedTYV4CalibrationRejected(ValueError):
    """The pre-verification TY V4 selection or frozen inputs changed."""


def _reject(message):
    raise FirstBraidedTYV4CalibrationRejected(message)


def _copy_exact(value):
    try:
        return CI.loads_exact_json(CI.canonical_bytes(value).decode("utf-8"))
    except (TypeError, UnicodeError, ValueError) as exc:
        raise FirstBraidedTYV4CalibrationRejected(
            "first TY V4 calibration value is not exact JSON") from exc


def _content_id(prefix, kind, body):
    digest = hashlib.sha256(
        _DOMAIN + kind.encode("ascii") + b"\0" +
        CI.canonical_bytes(body)).hexdigest()
    return prefix + digest


def _selected_rows(ordinals):
    parameters = CONSTRUCTOR.all_parameters()
    rows = []
    for slot, ordinal in enumerate(ordinals, 1):
        parameter = parameters[ordinal - 1]
        body = parameter["body"]
        checks = CONSTRUCTOR.construct(parameter)["body"]["structural_checks"]
        rows.append({
            "slot": slot,
            "point_ordinal": ordinal,
            "parameter_id": parameter["parameter_id"],
            "matrix_code": body["matrix_code"],
            "tau_sign": body["tau_sign"],
            "generator_delta_signs": body["generator_delta_signs"],
            "epsilon_sign": body["epsilon_sign"],
            "pre_verification_structural_profile": {
                "sigma1_zeta8_exponents": checks[
                    "sigma1_zeta8_exponents"],
                "sigma3_zeta8_exponents": checks[
                    "sigma3_zeta8_exponents"],
                "nonrational_coordinate_count": checks[
                    "nonrational_coordinate_count"],
            },
        })
    return rows


def _selection_body():
    stratum_reference, _stratum_raw = CONSTRUCTOR.stratum_reference()
    return {
        "authority": "committed_pre_verification_selection_no_scientific_verdict",
        "experiment_key": EXPERIMENT_KEY,
        "stratum": stratum_reference,
        "proposal_slots_per_arm": 4,
        "deterministic_control": {
            "producer_kind": "deterministic_enumerator",
            "producer_ruleset": CONTROL_RULESET,
            "selection_rule": "first-four-canonical-stratum-points",
            "point_ordinals": list(CONTROL_ORDINALS),
            "selected_points": _selected_rows(CONTROL_ORDINALS),
        },
        "main_agent_structural": {
            "producer_kind": "main_agent",
            "producer_ruleset": GUIDED_RULESET,
            "selection_rule": (
                "cover-four-bicharacter-matrices-and-balance-each-sign-axis"),
            "point_ordinals": list(GUIDED_ORDINALS),
            "selected_points": _selected_rows(GUIDED_ORDINALS),
            "proposal_only_hypothesis": (
                "balanced matrix-and-sign coverage may increase distinct "
                "terminal SP2 identity yield per proposal slot"),
        },
        "pre_verification_information_boundary": {
            "all_selected_parameter_and_complete_nfr_bytes_available": True,
            "selected_point_local_formula_checks_available": True,
            "selected_point_ordinary_verifier_outcomes_available": False,
            "selected_point_atlas_replay_outcomes_available": False,
            "selected_point_sp2_identities_available": False,
            "known_representative_point_ordinal": KNOWN_PROBE_ORDINAL,
            "known_representative_point_excluded_from_both_arms": True,
            "known_representative_ordinary_atlas_sp2_available": True,
            "external_database_rows_available": False,
            "prior_product_catalogue_available": False,
            "equal_hidden_inference_compute_attested": False,
        },
        "known_literature_family_calibration_not_discovery": True,
        "scientific_verdict": "NONE",
        "authorities": dict(_FALSE_AUTHORITIES),
    }


def selection_document():
    body = _selection_body()
    return validate_selection({
        "schema": SELECTION_SCHEMA,
        "selection_id": _content_id(
            _SELECTION_PREFIX, "SELECTION", body),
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
                _SELECTION_PREFIX, "SELECTION", exact.get("body"))):
        _reject("first TY V4 calibration selection changed")
    return exact


def _write_new(path, document):
    raw = CI.canonical_bytes(document)
    try:
        with open(path, "xb", buffering=0) as handle:
            offset = 0
            while offset < len(raw):
                written = handle.write(raw[offset:])
                if not written:
                    _reject("first TY V4 input write made no progress")
                offset += written
            os.fsync(handle.fileno())
    except OSError as exc:
        raise FirstBraidedTYV4CalibrationRejected(
            "first TY V4 input could not be frozen") from exc
    return raw


def _candidate(root, arm, slot, parameter, producer_kind, ruleset):
    stem = "%s-%02d" % (arm, slot)
    payload_file = stem + "-parameter.json"
    parameter_raw = _write_new(root / payload_file, parameter)
    envelope = CANDIDATE.build_envelope(
        os.fspath(root), payload_file, "structured_ansatz",
        "application/json", CONSTRUCTOR.PARAMETER_SCHEMA,
        "symmetry_coordinate", producer_kind, ruleset, "scalar@v1",
        "braided_fusion_category", ["object_existence"])
    envelope_raw = _write_new(root / (stem + "-candidate.json"), envelope)
    return {
        "slot": slot,
        "point_ordinal": parameter["body"]["point_ordinal"],
        "parameter_id": parameter["parameter_id"],
        "parameter_byte_count": len(parameter_raw),
        "parameter_sha256": hashlib.sha256(parameter_raw).hexdigest(),
        "candidate_record_id": envelope["candidate_record_id"],
        "candidate_byte_count": len(envelope_raw),
        "candidate_sha256": hashlib.sha256(envelope_raw).hexdigest(),
        "candidate_raw": envelope_raw,
    }


def materialize_inputs(root_directory):
    root = Path(root_directory)
    if not root.is_dir() or any(root.iterdir()):
        _reject("first TY V4 input root must be one empty directory")
    parameters = CONSTRUCTOR.all_parameters()
    if len(parameters) != 64 or [
            parameter["body"]["point_ordinal"]
            for parameter in parameters] != list(range(1, 65)):
        _reject("braided TY V4 parameter denominator changed")
    control = tuple(
        _candidate(
            root, "deterministic", slot, parameters[ordinal - 1],
            "deterministic_enumerator", CONTROL_RULESET)
        for slot, ordinal in enumerate(CONTROL_ORDINALS, 1))
    guided = tuple(
        _candidate(
            root, "main-agent", slot, parameters[ordinal - 1],
            "main_agent", GUIDED_RULESET)
        for slot, ordinal in enumerate(GUIDED_ORDINALS, 1))
    if len(tuple(root.iterdir())) != 16:
        _reject("first TY V4 calibration did not freeze all sixteen files")
    selection = selection_document()
    for arm, rows, selected in (
            ("deterministic_control", control,
             selection["body"]["deterministic_control"]),
            ("main_agent_structural", guided,
             selection["body"]["main_agent_structural"])):
        if (
                [row["point_ordinal"] for row in rows] !=
                    selected["point_ordinals"] or
                [row["parameter_id"] for row in rows] != [
                    row["parameter_id"]
                    for row in selected["selected_points"]]):
            _reject("first TY V4 frozen input crossed " + arm)
    return {
        "selection": selection,
        "deterministic_control": control,
        "main_agent_structural": guided,
    }


def main():
    sys.stdout.write(CI.canonical_json(selection_document()) + "\n")


if __name__ == "__main__":
    main()
