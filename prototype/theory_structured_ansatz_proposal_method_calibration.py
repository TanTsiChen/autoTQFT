#!/usr/bin/env python3
"""Prepare and execute one small source-blind proposal calibration pair.

The control arm proposes two pointed cyclic fusion rings.  The informed arm
uses the inspected A1 construction note only to choose two finite A1 fusion
rules, then reconstructs their complete N tensors from the closed formula.
No F/R coordinate, external database row, verifier answer, or prior product is
read.  This module deeply reopens its fixed untrusted input package and offers
only a thin CLI; the shared proposal experiment and candidate-outcome campaign
remain the only execution, whole-candidate resume, and accounting route.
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
_HERE = Path(__file__).resolve().parent
_DEFAULT_CONTEXT = (
    _HERE / "literature" / "initial_theory_proposal_context_v1.json")
_ANSATZ_SCHEMA = "structured-based-ring-ansatz@v1-candidate"
_AUTHORITY = "untrusted_source_blind_calibration_inputs_no_verdict"
_ARMS = ("context_free", "literature_informed")
_EXPECTED_ROOT_FILES = frozenset({
    "context-free-plan.json",
    "literature-informed-plan.json",
})
_EXPECTED_ARM_FILES = {
    "context_free": frozenset({
        "payload-01.json",
        "payload-02.json",
        "candidate-01.json",
        "candidate-02.json",
    }),
    "literature_informed": frozenset({
        "payload-01.json",
        "payload-02.json",
        "candidate-01.json",
        "candidate-02.json",
        "attribution-01.json",
        "attribution-02.json",
    }),
}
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


def _read_document(root, relative):
    try:
        path = Path(CANDIDATE._payload_path(str(root), relative))
        raw = path.read_bytes()
        document = CI.loads_exact_json(raw.decode("utf-8"))
        if CI.canonical_bytes(document) != raw:
            _reject("calibration input is not canonical exact JSON")
        return document
    except StructuredProposalCalibrationRejected:
        raise
    except (OSError, TypeError, UnicodeError, ValueError) as exc:
        raise StructuredProposalCalibrationRejected(
            "calibration input could not be reopened") from exc


def _expected_candidate(root, arm, ordinal, ansatz):
    payload_relative = "%s/payload-%02d.json" % (arm, ordinal)
    envelope_relative = "%s/candidate-%02d.json" % (arm, ordinal)
    if _read_document(root, payload_relative) != ansatz:
        _reject("calibration ansatz payload changed")
    expected = CANDIDATE.build_envelope(
        str(root), payload_relative,
        "structured_ansatz", "application/json", _ANSATZ_SCHEMA,
        "category_coordinate", "main_agent", RULESET, "scalar@v1",
        "braided_fusion_category", ["object_existence"])
    observed = _read_document(root, envelope_relative)
    if observed != expected:
        _reject("calibration candidate envelope changed")
    return envelope_relative, observed


def _package(root, context, control_plan, informed_plan,
             control_files, informed_files, attributions,
             attribution_files):
    prepared_control, control_batch = EXPERIMENT._prepare_batch(
        control_plan, control_files, str(root), None, None)
    prepared_informed, informed_batch = EXPERIMENT._prepare_batch(
        informed_plan, informed_files, str(root), context, attributions)
    if prepared_control != control_plan or prepared_informed != informed_plan:
        _reject("calibration plans changed during package validation")
    return {
        "authority": _AUTHORITY,
        "root": str(root),
        "context_free": {
            "plan": control_plan,
            "plan_file": "context-free-plan.json",
            "candidate_files": control_files,
            "candidate_batch_id": control_batch["batch_id"],
            "attributions": None,
        },
        "literature_informed": {
            "plan": informed_plan,
            "plan_file": "literature-informed-plan.json",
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


def _require_exact_topology(root):
    if root.is_symlink() or not root.is_dir():
        _reject("calibration source root is absent, non-directory, or a symlink")
    try:
        root_entries = {path.name: path for path in root.iterdir()}
    except OSError as exc:
        raise StructuredProposalCalibrationRejected(
            "calibration source root could not be inventoried") from exc
    if set(root_entries) != _EXPECTED_ROOT_FILES | set(_ARMS):
        _reject("calibration source root topology changed")
    for name in _EXPECTED_ROOT_FILES:
        path = root_entries[name]
        if path.is_symlink() or not path.is_file():
            _reject("calibration plan leaf changed type")
    for arm in _ARMS:
        directory = root_entries[arm]
        if directory.is_symlink() or not directory.is_dir():
            _reject("calibration arm directory changed type")
        try:
            entries = {path.name: path for path in directory.iterdir()}
        except OSError as exc:
            raise StructuredProposalCalibrationRejected(
                "calibration arm could not be inventoried") from exc
        if set(entries) != _EXPECTED_ARM_FILES[arm]:
            _reject("calibration arm topology changed")
        if any(path.is_symlink() or not path.is_file()
               for path in entries.values()):
            _reject("calibration arm leaf changed type")


def reopen_inputs(root_directory, context):
    """Deep-validate and rebuild the fixed calibration input package."""
    root = Path(root_directory).absolute()
    LITERATURE.validate_context(context)
    if "a1-q6j-construction" not in {
            row["entry_id"] for row in context["body"]["entries"]}:
        _reject("calibration context lacks its A1 construction note")
    _require_exact_topology(root)

    expected_control, expected_informed = EXPERIMENT.build_paired_plans(
        EXPERIMENT_KEY, producer_kind="main_agent",
        producer_ruleset=RULESET, blocking_claims=["object_existence"],
        max_proposals=2, max_total_payload_bytes=100000,
        context=context)
    control_plan = _read_document(root, "context-free-plan.json")
    informed_plan = _read_document(root, "literature-informed-plan.json")
    if (control_plan != expected_control or
            informed_plan != expected_informed):
        _reject("calibration plan bytes changed")

    control_files = []
    for ordinal, order in enumerate((3, 4), 1):
        relative, _envelope = _expected_candidate(
            root, "context_free", ordinal, _cyclic_ansatz(order))
        control_files.append(relative)
    informed_files = []
    attributions = []
    attribution_files = []
    for ordinal, level in enumerate((2, 3), 1):
        relative, envelope = _expected_candidate(
            root, "literature_informed", ordinal, _a1_ansatz(level))
        informed_files.append(relative)
        attribution_relative = (
            "literature_informed/attribution-%02d.json" % ordinal)
        attribution = _read_document(root, attribution_relative)
        expected = LITERATURE.build_attribution(
            context, envelope, root=str(root))
        if attribution != expected:
            _reject("calibration literature attribution changed")
        attributions.append(attribution)
        attribution_files.append(attribution_relative)
    return _package(
        root, context, control_plan, informed_plan,
        control_files, informed_files, attributions, attribution_files)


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
    for ordinal, order in enumerate((3, 4), 1):
        _relative, _envelope = _candidate(
            root, "context_free", ordinal, _cyclic_ansatz(order))
    for ordinal, level in enumerate((2, 3), 1):
        _relative, envelope = _candidate(
            root, "literature_informed", ordinal, _a1_ansatz(level))
        attribution = LITERATURE.build_attribution(
            context, envelope, root=str(root))
        attribution_relative = (
            "literature_informed/attribution-%02d.json" % ordinal)
        _write_new(root / attribution_relative, attribution)
    _fsync_directory(root / "context_free")
    _fsync_directory(root / "literature_informed")
    _fsync_directory(root)
    return reopen_inputs(root, context)


def _arm_arguments(package, arm, context):
    if arm not in _ARMS:
        _reject("calibration arm changed")
    selected = package[arm]
    return {
        "plan": selected["plan"],
        "candidate_files": selected["candidate_files"],
        "root": package["root"],
        "context": context if arm == "literature_informed" else None,
        "attributions": selected["attributions"],
    }


def run_arm(root_directory, context, arm, output_directory, *,
            review_after_fresh_candidates=None):
    """Run one fixed arm through the existing whole-candidate owner."""
    package = reopen_inputs(root_directory, context)
    arguments = _arm_arguments(package, arm, context)
    return EXPERIMENT.run_arm(
        **arguments,
        output_directory=str(Path(output_directory).absolute()),
        review_after_fresh_candidates=review_after_fresh_candidates)


def reopen_arm(root_directory, context, arm, output_directory):
    """Read-only rebuild of one fixed arm's terminal evaluation."""
    package = reopen_inputs(root_directory, context)
    arguments = _arm_arguments(package, arm, context)
    return EXPERIMENT.reopen_arm(
        **arguments,
        output_directory=str(Path(output_directory).absolute()))


def compare(root_directory, context, control_output_directory,
            informed_output_directory):
    """Compare two independently reopened terminal arm evaluations."""
    package = reopen_inputs(root_directory, context)
    control = EXPERIMENT.reopen_arm(
        **_arm_arguments(package, "context_free", context),
        output_directory=str(Path(control_output_directory).absolute()))
    informed = EXPERIMENT.reopen_arm(
        **_arm_arguments(package, "literature_informed", context),
        output_directory=str(Path(informed_output_directory).absolute()))
    return EXPERIMENT.compare_evaluations(
        control, informed,
        control_plan=package["context_free"]["plan"],
        informed_plan=package["literature_informed"]["plan"],
        context=context)


def _load_context(path):
    try:
        return LITERATURE.load_context(path)[0]
    except (OSError, TypeError, UnicodeError, ValueError) as exc:
        raise StructuredProposalCalibrationRejected(
            "calibration context could not be loaded") from exc


def main(argv=None):
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command")

    def add_inputs(command):
        command.add_argument("--root", required=True)
        command.add_argument("--context", default=str(_DEFAULT_CONTEXT))

    prepare_parser = commands.add_parser("prepare")
    add_inputs(prepare_parser)
    validate_parser = commands.add_parser("validate-inputs")
    add_inputs(validate_parser)
    run_parser = commands.add_parser("run-arm")
    add_inputs(run_parser)
    run_parser.add_argument("--arm", choices=_ARMS, required=True)
    run_parser.add_argument("--output-directory", required=True)
    run_parser.add_argument(
        "--review-after-fresh-candidates", type=int)
    reopen_parser = commands.add_parser("reopen-arm")
    add_inputs(reopen_parser)
    reopen_parser.add_argument("--arm", choices=_ARMS, required=True)
    reopen_parser.add_argument("--output-directory", required=True)
    compare_parser = commands.add_parser("compare")
    add_inputs(compare_parser)
    compare_parser.add_argument(
        "--context-free-output-directory", required=True)
    compare_parser.add_argument(
        "--literature-informed-output-directory", required=True)

    arguments = parser.parse_args(argv)
    if arguments.command is None:
        print(
            "structured proposal calibration: UNRUN "
            "(explicit prepare/run-arm/reopen-arm/compare required)")
        return 0
    context = _load_context(arguments.context)
    if arguments.command == "prepare":
        document = materialize(arguments.root, context)
    elif arguments.command == "validate-inputs":
        document = reopen_inputs(arguments.root, context)
    elif arguments.command == "run-arm":
        document = run_arm(
            arguments.root, context, arguments.arm,
            arguments.output_directory,
            review_after_fresh_candidates=
                arguments.review_after_fresh_candidates)
    elif arguments.command == "reopen-arm":
        document = reopen_arm(
            arguments.root, context, arguments.arm,
            arguments.output_directory)
    else:
        document = compare(
            arguments.root, context,
            arguments.context_free_output_directory,
            arguments.literature_informed_output_directory)
    print(CI.canonical_json(document))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
