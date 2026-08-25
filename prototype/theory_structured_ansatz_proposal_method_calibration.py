#!/usr/bin/env python3
"""Materialize one small source-blind structured-proposal calibration pair.

The control arm proposes two pointed cyclic fusion rings.  The informed arm
uses the inspected A1 construction note only to choose two finite A1 fusion
rules, then reconstructs their complete N tensors from the closed formula.
No F/R coordinate, external database row, verifier answer, or prior product is
read.  This module prepares untrusted inputs; the shared proposal experiment
and candidate-outcome campaign remain the only execution and accounting route.
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path

import canonical_identity as CI
import literature_proposal_context as LITERATURE
import theory_candidate as CANDIDATE
import theory_structured_ansatz_proposal_method_experiment as EXPERIMENT


RULESET = "bounded-structured-proposal-calibration@v1"
EXPERIMENT_KEY = "structured-basic-construction-calibration"
_ANSATZ_SCHEMA = "structured-based-ring-ansatz@v1-candidate"
_AUTHORITY = "untrusted_source_blind_calibration_inputs_no_verdict"
_FALSE_AUTHORITIES = {
    "scientific_authority": False,
    "execution_authority": False,
    "resume_authority": False,
    "standalone_authority": False,
    "category_validity_authority": False,
    "category_existence_authority": False,
    "category_identity_authority": False,
    "equivalence_authority": False,
    "external_comparison_authority": False,
    "novelty_authority": False,
    "admission_authority": False,
    "release_authority": False,
    "writer_authority": False,
    "product_authority": False,
}


class StructuredProposalCalibrationRejected(ValueError):
    """The fixed calibration formula, context, or fresh source root changed."""


def _reject(message):
    raise StructuredProposalCalibrationRejected(message)


def _cyclic_ansatz(order):
    if type(order) is not int or order not in {3, 4}:
        _reject("calibration cyclic order changed")
    labels = [str(value) for value in range(order)]
    return {
        "schema": _ANSATZ_SCHEMA,
        "ansatz_key": "cyclic-%d-pointed-control" % order,
        "coefficient_ring": "Z",
        "fusion_tensor": {
            "rank": order,
            "labels": labels,
            "unit_label": "0",
            "coefficients": [
                [left, right, str((int(left) + int(right)) % order), 1]
                for left in labels for right in labels
            ],
            "zero_coefficients_implicit": True,
        },
    }


def _a1_ansatz(level):
    if type(level) is not int or level not in {2, 3}:
        _reject("calibration A1 level changed")
    labels = [str(value) for value in range(level + 1)]
    coefficients = []
    for left in range(level + 1):
        for right in range(level + 1):
            lower = abs(left - right)
            upper = min(left + right, 2 * level - left - right)
            coefficients.extend(
                [str(left), str(right), str(target), 1]
                for target in range(lower, upper + 1, 2))
    return {
        "schema": _ANSATZ_SCHEMA,
        "ansatz_key": "a1-level-%d-literature-informed" % level,
        "coefficient_ring": "Z",
        "fusion_tensor": {
            "rank": level + 1,
            "labels": labels,
            "unit_label": "0",
            "coefficients": coefficients,
            "zero_coefficients_implicit": True,
        },
    }


def _write_new(path, document):
    raw = CI.canonical_bytes(document)
    try:
        with open(path, "xb", buffering=0) as handle:
            offset = 0
            while offset < len(raw):
                written = handle.write(raw[offset:])
                if not written:
                    _reject("calibration input write made no progress")
                offset += written
            os.fsync(handle.fileno())
    except OSError as exc:
        raise StructuredProposalCalibrationRejected(
            "calibration input could not be materialized") from exc
    return raw


def _fsync_directory(path):
    descriptor = os.open(
        str(path), os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def _candidate(root, arm, ordinal, ansatz):
    payload_relative = "%s/payload-%02d.json" % (arm, ordinal)
    envelope_relative = "%s/candidate-%02d.json" % (arm, ordinal)
    _write_new(root / payload_relative, ansatz)
    envelope = CANDIDATE.build_envelope(
        str(root), payload_relative,
        "structured_ansatz", "application/json", _ANSATZ_SCHEMA,
        "category_coordinate", "main_agent", RULESET, "scalar@v1",
        "braided_fusion_category", ["object_existence"])
    _write_new(root / envelope_relative, envelope)
    return envelope_relative, envelope


def materialize(root_directory, context):
    """Create exact candidate files and return their paired experiment plan."""
    root = Path(root_directory).absolute()
    LITERATURE.validate_context(context)
    if "a1-q6j-construction" not in {
            row["entry_id"] for row in context["body"]["entries"]}:
        _reject("calibration context lacks its A1 construction note")
    if (root.is_symlink() or not root.is_dir() or
            any(root.iterdir())):
        _reject("calibration source root must be one empty real directory")
    (root / "context_free").mkdir()
    (root / "literature_informed").mkdir()
    _fsync_directory(root)
    control_plan, informed_plan = EXPERIMENT.build_paired_plans(
        EXPERIMENT_KEY, producer_kind="main_agent",
        producer_ruleset=RULESET, blocking_claims=["object_existence"],
        max_proposals=2, max_total_payload_bytes=100000,
        context=context)
    control_plan_file = "context-free-plan.json"
    informed_plan_file = "literature-informed-plan.json"
    _write_new(root / control_plan_file, control_plan)
    _write_new(root / informed_plan_file, informed_plan)
    control_files = []
    for ordinal, order in enumerate((3, 4), 1):
        relative, _envelope = _candidate(
            root, "context_free", ordinal, _cyclic_ansatz(order))
        control_files.append(relative)
    informed_files = []
    attributions = []
    attribution_files = []
    for ordinal, level in enumerate((2, 3), 1):
        relative, envelope = _candidate(
            root, "literature_informed", ordinal, _a1_ansatz(level))
        informed_files.append(relative)
        attribution = LITERATURE.build_attribution(
            context, envelope, root=str(root))
        attribution_relative = (
            "literature_informed/attribution-%02d.json" % ordinal)
        _write_new(root / attribution_relative, attribution)
        attributions.append(attribution)
        attribution_files.append(attribution_relative)
    _fsync_directory(root / "context_free")
    _fsync_directory(root / "literature_informed")
    _fsync_directory(root)
    prepared_control, control_batch = EXPERIMENT._prepare_batch(
        control_plan, control_files, str(root), None, None)
    prepared_informed, informed_batch = EXPERIMENT._prepare_batch(
        informed_plan, informed_files, str(root), context, attributions)
    if prepared_control != control_plan or prepared_informed != informed_plan:
        _reject("calibration plans changed during materialization")
    return {
        "authority": _AUTHORITY,
        "root": str(root),
        "context_free": {
            "plan": control_plan,
            "plan_file": control_plan_file,
            "candidate_files": control_files,
            "candidate_batch_id": control_batch["batch_id"],
            "attributions": None,
        },
        "literature_informed": {
            "plan": informed_plan,
            "plan_file": informed_plan_file,
            "candidate_files": informed_files,
            "candidate_batch_id": informed_batch["batch_id"],
            "attributions": attributions,
            "attribution_files": attribution_files,
        },
        "formulae": {
            "context_free": "finite cyclic group multiplication",
            "literature_informed": "finite A1 truncated tensor rule",
            "f_or_r_coordinates_supplied": False,
            "external_database_rows_read": False,
        },
        "authorities": dict(_FALSE_AUTHORITIES),
    }


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.parse_args(argv)
    print(
        "structured proposal calibration: UNRUN "
        "(materialize through the Python API in a fresh source root)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
