"""Python-owned frozen inputs for the first bounded Z14 seed trial.

This module owns only target/plan/proposal binding and deterministic mechanical
proposal rederivation.  It launches no backend, writes no work state, resumes
nothing, and assigns no scientific or category verdict.  A later execution
owner may consume this exact binding through the shared native-backend adapter.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
import functools
import hashlib
from pathlib import Path
from typing import Any

import jsonschema
from referencing import Registry, Resource

import canonical_identity as CI
import cyclic_near_group_selected_target_binding as TARGET


class Z14TrialRejected(ValueError):
    """The selected plan, proposal, or exact binding changed."""


class Z14TrialUnavailable(RuntimeError):
    """A selected trial input or schema could not be reopened."""


_REPO = Path(__file__).resolve().parents[3]
_CAMPAIGNS = _REPO / "prototype" / "campaigns"
_SCHEMAS = _REPO / "prototype" / "schemas"

DEFAULT_PLAN = _CAMPAIGNS / "cyclic_near_group_z14_seed_trial_plan_v1.json"
DEFAULT_PROPOSAL = (
    _CAMPAIGNS / "cyclic_near_group_z14_mechanical_seed_proposals_v1.json")

PLAN_SCHEMA = "cyclic-near-group-z14-seed-trial-plan@v1-candidate"
PROPOSAL_SCHEMA = "cyclic-near-group-z14-seed-proposals@v1-candidate"
PLAN_ID_PREFIX = "cyclic-near-group-z14-seed-trial-plan-sha256-"
PROPOSAL_ID_PREFIX = "cyclic-near-group-z14-seed-proposals-sha256-"
PLAN_DOMAIN = b"autoTQFT\0cyclic-near-group-z14-seed-trial-plan@v1\0"
PROPOSAL_DOMAIN = b"autoTQFT\0cyclic-near-group-z14-seed-proposals@v1\0"

SELECTED_PLAN_ID = (
    PLAN_ID_PREFIX +
    "f6c3cbb4c4bc34d0a4c5b99601a4c3e4e4eef5b9b7ba01768e4b47ddf0cebcd4")
SELECTED_PLAN_SHA256 = (
    "96aaa69273425080b4366e6102c648a727ead5064eb22b09c684134b95fb5c51")
SELECTED_PLAN_BYTE_COUNT = 3968
SELECTED_PROPOSAL_ID = (
    PROPOSAL_ID_PREFIX +
    "e6e5aa56bcc870113b29cc4787749cfc15c6903b015864e507ca0a76648bf2b3")
SELECTED_PROPOSAL_SHA256 = (
    "484453620b2e7a8cdcf73b0a7c0f0d22d39bbee4920bd1e3575ccd1ca18ecb7c")
SELECTED_PROPOSAL_BYTE_COUNT = 40780

EXPERIMENT_KEY = "z14-cyclic-near-group-mechanical-trial-v1"
SLOTS_PER_BRANCH = 4
TOTAL_SLOTS = 144

_FALSE_AUTHORITIES = (
    "scientific_authority",
    "execution_authority",
    "resume_authority",
    "standalone_authority",
    "category_validity_authority",
    "category_existence_authority",
    "category_identity_authority",
    "solution_family_exhaustion_authority",
    "negative_authority",
    "equivalence_authority",
    "external_comparison_authority",
    "novelty_authority",
    "proposal_method_advantage_authority",
    "permanent_proposer_share_authority",
    "admission_authority",
    "release_authority",
    "writer_authority",
    "product_authority",
)
_FIREWALL_FIELDS = (
    "exact_literature_solution_values_available_to_proposer",
    "known_exact_b_values_available_to_proposer",
    "known_complete_category_coordinates_available_to_proposer",
    "external_database_rows_available_to_proposer",
    "post_freeze_comparison_answers_available_to_proposer",
    "solver_or_verifier_feedback_rounds_available_to_proposer",
)
_PAYLOAD_ABSENCE_FIELDS = (
    "b_values_present",
    "f_coordinates_present",
    "r_coordinates_present",
    "category_verdict_present",
    "negative_result_present",
    "equivalence_result_present",
    "external_comparison_result_present",
    "novelty_result_present",
)


@dataclass(frozen=True)
class Z14TrialBinding:
    """Exact Python-rederived selected bytes with no execution authority."""

    target: TARGET.SelectedTargetBinding
    plan: dict[str, Any]
    plan_raw: bytes
    proposal: dict[str, Any]
    proposal_raw: bytes
    scientific_authority: bool = False
    execution_authority: bool = False
    resume_authority: bool = False
    standalone_authority: bool = False
    category_validity_authority: bool = False
    category_existence_authority: bool = False
    category_identity_authority: bool = False
    negative_authority: bool = False
    equivalence_authority: bool = False
    external_comparison_authority: bool = False
    novelty_authority: bool = False
    proposal_method_advantage_authority: bool = False
    permanent_proposer_share_authority: bool = False
    admission_authority: bool = False
    release_authority: bool = False
    writer_authority: bool = False
    product_authority: bool = False


def _reject(message: str) -> None:
    raise Z14TrialRejected(message)


def _false_map(fields: tuple[str, ...]) -> dict[str, bool]:
    return {field: False for field in fields}


def _content_id(prefix: str, domain: bytes, body: dict[str, Any]) -> str:
    return prefix + hashlib.sha256(domain + CI.canonical_bytes(body)).hexdigest()


def _require_selected_target(target: TARGET.SelectedTargetBinding) -> None:
    try:
        selected = (
            isinstance(target, TARGET.SelectedTargetBinding) and
            len(target.raw) == TARGET.SELECTED_FILE_BYTE_COUNT and
            hashlib.sha256(target.raw).hexdigest() ==
                TARGET.SELECTED_FILE_SHA256 and
            CI.canonical_bytes(target.document) == target.raw and
            target.document["artifact_id"] == TARGET.SELECTED_ARTIFACT_ID)
    except (KeyError, TypeError, ValueError):
        selected = False
    if not selected:
        _reject("Z14 trial requires the exact selected target binding")


def _target_reference(target: TARGET.SelectedTargetBinding) -> dict[str, Any]:
    body = target.document["body"]
    return {
        "schema": target.document["schema"],
        "artifact_id": target.document["artifact_id"],
        "canonical_sha256": hashlib.sha256(target.raw).hexdigest(),
        "canonical_byte_count": len(target.raw),
        "target_role": body["target_role"],
        "target_key": body["target_key"],
        "order": body["order"],
        "base_branch_count": body["base_branch_count"],
    }


def build_z14_trial_plan(
        target: TARGET.SelectedTargetBinding) -> dict[str, Any]:
    """Rederive the exact finite budget selected by the Python control plane."""

    _require_selected_target(target)
    body = {
        "authority": (
            "bounded_source_blind_mechanical_trial_plan_no_scientific_verdict"),
        "experiment_key": EXPERIMENT_KEY,
        "target": _target_reference(target),
        "arms": ["mechanical_control"],
        "equal_seed_slots_per_branch": SLOTS_PER_BRANCH,
        "total_seed_slots_per_arm": TOTAL_SLOTS,
        "feedback_round_count": 0,
        "seed_representation": {
            "profile": "normalized-polar-direction@v1",
            "proposer_controls": (
                "relative_nonnegative_weights_and_rational_phase_turns"),
            "unknown_coordinate_scope": "b(1)_through_b(n-1)",
            "b_zero_fixed_by_exact_equation": True,
            "autocorrelation_x0_energy_normalized_by_common_boundary": True,
        },
        "common_route": {
            "numerical_solver_ruleset": (
                "deterministic-central-finite-difference-damped-"
                "least-squares@v1"),
            "initial_damping_decimal": "1e-6",
            "coarse_precision_bits": 256,
            "coarse_target_bits": 72,
            "coarse_maximum_iterations": 80,
            "coarse_maximum_residual_evaluations": 4500,
            "fine_precision_bits": 2048,
            "fine_target_bits": 480,
            "fine_maximum_iterations": 30,
            "fine_maximum_residual_evaluations": 1800,
            "fine_stage_requires_coarse_convergence": True,
            "recognition_enclosure_radius_power_of_two": -420,
            "recognition_schedule": [
                [4, 32], [8, 64], [16, 64], [24, 96], [32, 128],
                [48, 128], [64, 128]],
            "all_exact_b_residuals_must_be_literal_zero": True,
            "complete_f_compilation_required": True,
            "general_matrix_pentagon_verification_required": True,
            "fusion_only_target_requires_r_coordinates": False,
        },
        "measurement_boundary": {
            "complete_terminal_presentation": (
                "exact_invariants_plus_complete_NF_plus_PROVED_matrix_pentagon"),
            "proposal_slots_reported_separately_from_solver_resources": True,
            "residual_evaluations_reported_per_slot": True,
            "exact_duplicate_presentations_reported": True,
            "distinct_category_yield_requires_later_equivalence": True,
            "stopped_or_unsuccessful_slot_has_negative_meaning": False,
            "equal_slots_set_permanent_llm_share": False,
            "clean_context_llm_response_required": False,
        },
        "interruption_recovery": {
            "scope": "completed_seed_to_exact_slot_only",
            "partial_numerical_state_reused": False,
            "complete_f_or_verified_category_used_as_resume_input": False,
            "published_or_database_artifact_used_as_resume_input": False,
            "exact_plan_target_proposal_code_runtime_binding_required": True,
            "changed_binding_action": "reject_resume_and_start_fresh",
            "checkpoint_has_scientific_or_negative_authority": False,
        },
        "source_firewall": _false_map(_FIREWALL_FIELDS),
        "authorities": _false_map(_FALSE_AUTHORITIES),
        "trial_execution": {
            "maximum_concurrent_seed_slots": 1,
            "fresh_invocation_maximum_new_slots": 1,
            "resume_invocation_maximum_new_slots": 4,
            "slot_progress_minimum_interval_seconds": 300,
        },
    }
    return {
        "schema": PLAN_SCHEMA,
        "plan_id": _content_id(PLAN_ID_PREFIX, PLAN_DOMAIN, body),
        "body": body,
    }


def _encode(value: Fraction) -> list[int]:
    return [value.numerator, value.denominator]


def _unit_interval(value: Fraction) -> Fraction:
    return value % 1


# scientific-ref:Evans_Gannon_neargroup_cuntz@arxiv_1208_1500v1
def _mechanical_seeds(branch: dict[str, Any], order: int) -> list[dict[str, Any]]:
    unknown_count = order - 1
    p = branch["pairing_parameter"]
    q = branch["quadratic_exponent"]
    c = branch["cubic_root_index"]
    coordinates = range(1, unknown_count + 1)
    uniform = [Fraction(1) for _ in coordinates]
    linear_grid = [Fraction(x - 1, unknown_count) for x in coordinates]
    cyclic_grid = [Fraction(x % order, order) for x in coordinates]
    branch_linear = [
        _unit_interval(Fraction((p * x) % order, order) + Fraction(c - 1, 3))
        for x in coordinates]
    branch_quadratic = [
        _unit_interval(Fraction(p * x * x + q * x + c - 1, 2 * order + 1))
        for x in coordinates]
    ramp = [Fraction(order + x, order) for x in coordinates]
    alternating = [Fraction(2 if x % 2 else 1) for x in coordinates]
    rows = (
        ("uniform-linear-grid", uniform, linear_grid),
        ("uniform-cyclic-grid", uniform, cyclic_grid),
        ("branch-linear-ramp", ramp, branch_linear),
        ("branch-quadratic-alternating", alternating, branch_quadratic),
    )
    return [
        {
            "slot_ordinal": ordinal,
            "seed_key": key,
            "weights": [_encode(value) for value in weights],
            "phase_turns": [_encode(value) for value in phases],
        }
        for ordinal, (key, weights, phases) in enumerate(rows, 1)]


def build_z14_mechanical_proposal(
        target: TARGET.SelectedTargetBinding,
        plan: dict[str, Any]) -> dict[str, Any]:
    """Rederive all 144 source-blind mechanical directions in Python."""

    expected_plan = build_z14_trial_plan(target)
    if plan != expected_plan:
        _reject("Z14 mechanical proposal requires the exact rederived plan")
    order = target.document["body"]["order"]
    branch_seed_sets = [
        {
            "branch_key": branch["branch_key"],
            "seeds": _mechanical_seeds(branch, order),
        }
        for branch in target.document["body"]["branches"]]
    body = {
        "authority": (
            "untrusted_polar_seed_proposals_no_solution_or_category_verdict"),
        "experiment_key": EXPERIMENT_KEY,
        "plan_id": plan["plan_id"],
        "target_artifact_id": target.document["artifact_id"],
        "arm": "mechanical_control",
        "producer": {
            "producer_kind": "deterministic_constructor",
            "producer_ruleset": "cyclic-near-group-polar-control@v1",
        },
        "branch_seed_sets": branch_seed_sets,
        "proposal_slot_count": TOTAL_SLOTS,
        "source_firewall": _false_map(_FIREWALL_FIELDS),
        "payload_absence": _false_map(_PAYLOAD_ABSENCE_FIELDS),
        "authorities": _false_map(_FALSE_AUTHORITIES),
    }
    return {
        "schema": PROPOSAL_SCHEMA,
        "proposal_id": _content_id(
            PROPOSAL_ID_PREFIX, PROPOSAL_DOMAIN, body),
        "body": body,
    }


def _read_canonical(path: Path | str, label: str) -> tuple[dict[str, Any], bytes]:
    requested = Path(path).absolute()
    if requested.is_symlink():
        _reject(label + " path is not a direct file")
    try:
        selected = requested.resolve(strict=True)
        raw = selected.read_bytes()
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except OSError as exc:
        raise Z14TrialUnavailable(label + " is unavailable") from exc
    except (UnicodeDecodeError, ValueError) as exc:
        raise Z14TrialRejected(label + " is not exact JSON") from exc
    if not selected.is_file() or not isinstance(document, dict):
        _reject(label + " is not a canonical object file")
    if CI.canonical_bytes(document) != raw:
        _reject(label + " bytes are not canonical")
    return document, raw


@functools.lru_cache(maxsize=2)
def _validator(schema_name: str) -> jsonschema.Draft202012Validator:
    names = {
        "cyclic_near_group_seed_calibration_plan_v1_candidate.schema.json",
        schema_name,
    }
    registry = Registry()
    selected_schema = None
    try:
        for name in names:
            document = CI.loads_exact_json(
                (_SCHEMAS / name).read_text(encoding="utf-8"))
            jsonschema.Draft202012Validator.check_schema(document)
            registry = registry.with_resource(
                document["$id"], Resource.from_contents(document))
            if name == schema_name:
                selected_schema = document
    except (OSError, TypeError, ValueError, jsonschema.SchemaError) as exc:
        raise Z14TrialUnavailable("Z14 trial schema is unavailable") from exc
    if selected_schema is None:
        raise Z14TrialUnavailable("Z14 trial schema was not selected")
    return jsonschema.Draft202012Validator(
        selected_schema, registry=registry)


def _validate_schema(document: dict[str, Any], schema_name: str, label: str) -> None:
    try:
        _validator(schema_name).validate(document)
    except jsonschema.ValidationError as exc:
        raise Z14TrialRejected(label + " schema validation failed") from exc


def reopen_selected_z14_trial(
        *, target_path: Path | str = TARGET.DEFAULT_TARGET,
        plan_path: Path | str = DEFAULT_PLAN,
        proposal_path: Path | str = DEFAULT_PROPOSAL) -> Z14TrialBinding:
    """Reopen the selected target and independently rederive plan/proposal."""

    target = TARGET.reopen_selected_z14_target(target_path)
    plan, plan_raw = _read_canonical(plan_path, "selected Z14 trial plan")
    proposal, proposal_raw = _read_canonical(
        proposal_path, "selected Z14 mechanical proposal")
    _validate_schema(
        plan,
        "cyclic_near_group_z14_seed_trial_plan_v1_candidate.schema.json",
        "selected Z14 trial plan")
    _validate_schema(
        proposal,
        "cyclic_near_group_z14_seed_proposals_v1_candidate.schema.json",
        "selected Z14 mechanical proposal")
    expected_plan = build_z14_trial_plan(target)
    expected_proposal = build_z14_mechanical_proposal(target, expected_plan)
    if plan != expected_plan or plan["plan_id"] != SELECTED_PLAN_ID:
        _reject("selected Z14 trial plan differs from Python rederivation")
    if proposal != expected_proposal or proposal["proposal_id"] != SELECTED_PROPOSAL_ID:
        _reject("selected Z14 proposal differs from Python rederivation")
    if (
            len(plan_raw) != SELECTED_PLAN_BYTE_COUNT or
            hashlib.sha256(plan_raw).hexdigest() != SELECTED_PLAN_SHA256 or
            len(proposal_raw) != SELECTED_PROPOSAL_BYTE_COUNT or
            hashlib.sha256(proposal_raw).hexdigest() !=
                SELECTED_PROPOSAL_SHA256):
        _reject("selected Z14 plan or proposal bytes changed")
    return Z14TrialBinding(
        target=target,
        plan=plan,
        plan_raw=plan_raw,
        proposal=proposal,
        proposal_raw=proposal_raw)
