#!/usr/bin/env python3
"""Bounded proposal-method experiment for structured based-ring ansatzes.

This is a thin experimental adapter.  It freezes matched context-free and
literature-informed proposal plans, then routes every submitted ansatz through
the existing candidate-batch and complete candidate-outcome owners.  Those
owners retain exactification, F/R production, C4/C5, C6, SP2, independent C7,
durable whole-candidate resume, and terminal reopen responsibility.

The adapter neither invokes an LLM nor defines a solver, verifier, checkpoint,
or category identity.  Literature and proposal provenance are measured only
at the input boundary and are never supplied to exactification or verification.
"""

from __future__ import annotations

import argparse
import copy
import hashlib
from pathlib import Path
import re
import sys
from types import MappingProxyType

import jsonschema

import canonical_identity as CI
import literature_proposal_context as LITERATURE
import solver_verifier_contract as CONTRACT
import theory_candidate as CANDIDATE
import theory_structured_ansatz_braided_outcome_batch_resume as CAMPAIGN
import theory_structured_ansatz_candidate_batch as BATCH


PLAN_SCHEMA = "structured-ansatz-proposal-method-plan@v1-candidate"
EVALUATION_SCHEMA = (
    "structured-ansatz-proposal-method-evaluation@v1-candidate")
COMPARISON_SCHEMA = (
    "structured-ansatz-proposal-method-comparison@v1-candidate")
PLAN_PREFIX = "structured-ansatz-proposal-method-plan-sha256-"
EVALUATION_PREFIX = "structured-ansatz-proposal-method-evaluation-sha256-"
COMPARISON_PREFIX = "structured-ansatz-proposal-method-comparison-sha256-"
_DOMAIN = b"autoTQFT\0structured-ansatz-proposal-method@v1\0"
_PROMPT_PROTOCOL = "bounded-untrusted-structured-ansatz-proposal-prompt@v1"
_PROGRESS_PREFIX = "AUTOTQFT_PROGRESS "
_PROGRESS_SCHEMA = "scientific-operational-progress-event@v1-candidate"
_AUTHORITY = (
    "bounded_structured_ansatz_proposal_method_observation_"
    "existing_exact_outcome_route_no_admission_no_release")
_ARMS = ("context_free", "literature_informed")
_PRODUCERS = ("main_agent", "untrusted_worker")
_KEY = re.compile(r"^[a-z][a-z0-9._-]{0,99}$")
_HERE = Path(__file__).resolve().parent
_SCHEMA_PATH = (
    _HERE / "schemas" /
    "theory_structured_ansatz_proposal_method_experiment_v1_candidate.schema.json")
_FALSE_AUTHORITIES = MappingProxyType({
    "scientific_authority": False,
    "execution_authority": False,
    "resume_authority": False,
    "standalone_authority": False,
    "category_validity_authority": False,
    "category_existence_authority": False,
    "category_identity_authority": False,
    "solution_family_exhaustion_authority": False,
    "equivalence_authority": False,
    "external_comparison_authority": False,
    "novelty_authority": False,
    "activation_authority": False,
    "admission_authority": False,
    "release_authority": False,
    "writer_authority": False,
    "product_authority": False,
    "permanent_proposer_role_authority": False,
})


class StructuredAnsatzProposalMethodRejected(ValueError):
    """A plan, attributed batch, terminal outcome, or comparison changed."""


def _reject(message):
    raise StructuredAnsatzProposalMethodRejected(message)


def _emit_progress(phase, state, arm, message):
    """Best-effort wrapper visibility with no scientific or resume role."""
    try:
        event = {
            "schema": _PROGRESS_SCHEMA,
            "lane": "structured_ansatz_proposal_method",
            "context": "PROPOSAL_METHOD_ARM",
            "phase": phase,
            "unit_kind": "ARM_STAGE",
            "unit_id": arm,
            "unit_ordinal": 1,
            "unit_count": 1,
            "state": state,
            "message": message,
            "scientific_authority": False,
            "execution_authority": False,
            "resume_authority": False,
            "standalone_authority": False,
        }
        sys.stderr.write(
            _PROGRESS_PREFIX + CI.canonical_json(event) + "\n")
        sys.stderr.flush()
    except Exception:
        return


def _observed_call(phase, arm, label, function, /, *args, **kwargs):
    """Call one existing owner between two fail-open progress events."""
    _emit_progress(phase, "STARTED", arm, label + " entered")
    returned = function(*args, **kwargs)
    _emit_progress(phase, "RETURNED", arm, label + " returned")
    return returned


def _copy_exact(value):
    try:
        return CI.loads_exact_json(CI.canonical_bytes(value).decode("utf-8"))
    except (TypeError, UnicodeError, ValueError) as exc:
        raise StructuredAnsatzProposalMethodRejected(
            "structured proposal value is not exact JSON") from exc


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _content_id(prefix, kind, body):
    return prefix + _sha256(
        _DOMAIN + kind.encode("ascii") + b"\0" + CI.canonical_bytes(body))


def _reference(document, id_field, schema):
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(
        document[id_field], schema, raw, media_type="application/json")


def _schema_validator():
    try:
        schema = CI.loads_exact_json(_SCHEMA_PATH.read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, TypeError, UnicodeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise StructuredAnsatzProposalMethodRejected(
            "structured proposal schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def _validate_schema(document, expected):
    try:
        _schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise StructuredAnsatzProposalMethodRejected(
            "structured proposal document fails its strict schema") from exc
    if document.get("schema") != expected:
        _reject("structured proposal document kind changed")


def _context_binding(context):
    exact = _copy_exact(context)
    LITERATURE.validate_context(exact)
    raw = CI.canonical_bytes(exact) + b"\n"
    rendered = LITERATURE.render_prompt_context(exact).encode("utf-8")
    return {
        "context_id": exact["context_id"],
        "canonical_document_sha256": _sha256(raw),
        "canonical_document_byte_count": len(raw),
        "rendered_prompt_sha256": _sha256(rendered),
        "rendered_prompt_byte_count": len(rendered),
    }


def _prompt(task, arm, context):
    lines = [
        "BOUNDED UNTRUSTED STRUCTURED-ANSATZ PROPOSAL TASK",
        "Produce only complete structured-based-ring-ansatz@v1-candidate JSON payloads.",
        "The ansatz supplies exact labels, unit, duals, and the complete fusion tensor N.",
        "Do not invent F or R coordinates; the existing exactifier and causal solver own them.",
        "Do not claim validity, completeness, equivalence, novelty, or database absence.",
        "TASK " + CI.canonical_json(task),
    ]
    if arm == "context_free":
        lines.append("NO LITERATURE PROPOSAL CONTEXT PROVIDED")
    else:
        lines.append(LITERATURE.render_prompt_context(context))
    return "\n".join(lines)


def validate_plan(document, *, context=None):
    exact = _copy_exact(document)
    _validate_schema(exact, PLAN_SCHEMA)
    body = exact["body"]
    if (
            exact["plan_id"] != _content_id(
                PLAN_PREFIX, "PLAN", body) or
            body["authority"] != _AUTHORITY or
            body["authorities"] != dict(_FALSE_AUTHORITIES) or
            body["task"]["blocking_claims"] != sorted(set(
                body["task"]["blocking_claims"]))):
        _reject("structured proposal plan identity or authority changed")
    if body["arm"] == "context_free":
        if body["context"] is not None or context is not None:
            _reject("context-free structured plan acquired context")
    elif context is None or body["context"] != _context_binding(context):
        _reject("literature-informed structured plan context changed")
    prompt_raw = _prompt(body["task"], body["arm"], context).encode("utf-8")
    if body["prompt_binding"] != {
            "protocol": _PROMPT_PROTOCOL,
            "sha256": _sha256(prompt_raw),
            "byte_count": len(prompt_raw)}:
        _reject("structured proposal prompt binding changed")
    return exact


def build_plan(experiment_key, arm, *, producer_kind, producer_ruleset,
               blocking_claims, max_proposals, max_total_payload_bytes,
               context=None):
    if (
            arm not in _ARMS or
            type(experiment_key) is not str or
            not _KEY.fullmatch(experiment_key) or
            producer_kind not in _PRODUCERS or
            type(producer_ruleset) is not str or
            not producer_ruleset or len(producer_ruleset) > 200 or
            not isinstance(blocking_claims, (list, tuple)) or
            not blocking_claims or
            any(type(value) is not str or not value
                for value in blocking_claims) or
            list(blocking_claims) != sorted(set(blocking_claims)) or
            type(max_proposals) is not int or
            not 1 <= max_proposals <= 128 or
            type(max_total_payload_bytes) is not int or
            max_total_payload_bytes <= 0):
        _reject("structured proposal plan arguments are invalid")
    if arm == "context_free" and context is not None:
        _reject("context-free structured plan cannot consume context")
    if arm == "literature_informed":
        LITERATURE.validate_context(_copy_exact(context))
    task = {
        "coordinate_lane": "category_coordinate",
        "producer_kind": producer_kind,
        "producer_ruleset": producer_ruleset,
        "representation": "structured_based_ring_ansatz",
        "payload_schema": BATCH.EXACTIFIER.ANSATZ_SCHEMA,
        "presentation_profile": "scalar@v1",
        "blocking_profile": "braided_fusion_category",
        "blocking_claims": list(blocking_claims),
    }
    bound_context = (
        None if arm == "context_free" else _context_binding(context))
    prompt_raw = _prompt(task, arm, context).encode("utf-8")
    body = {
        "activation": "untrusted-structured-proposal-method-experiment-candidate",
        "authority": _AUTHORITY,
        "experiment_key": experiment_key,
        "arm": arm,
        "task": task,
        "submission_budget": {
            "max_proposals": max_proposals,
            "max_total_payload_bytes": max_total_payload_bytes,
            "feedback_round_count": 0,
        },
        "context": bound_context,
        "prompt_binding": {
            "protocol": _PROMPT_PROTOCOL,
            "sha256": _sha256(prompt_raw),
            "byte_count": len(prompt_raw),
        },
        "source_firewall": {
            "exact_external_database_rows_available": False,
            "post_freeze_comparison_answers_available": False,
            "prior_product_catalogue_entries_available": False,
            "context_consumed_by_exactifier": False,
            "context_consumed_by_solver": False,
            "context_consumed_by_verifier": False,
            "proposal_origin_consumed_by_science_route": False,
        },
        "measurement_boundary": {
            "existing_exactifier_route_required": True,
            "existing_candidate_outcome_route_required": True,
            "whole_candidate_resume_only": True,
            "verified_positive_yield_reported": True,
            "distinct_verified_member_references_reported": True,
            "category_equivalence_classes_computed": False,
            "novelty_computed": False,
            "admission_computed": False,
            "equal_inference_and_tool_budget_attested": False,
            "permanent_proposer_role_decided": False,
        },
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    document = {
        "schema": PLAN_SCHEMA,
        "plan_id": _content_id(PLAN_PREFIX, "PLAN", body),
        "body": body,
    }
    return validate_plan(document, context=context)


def build_paired_plans(experiment_key, *, producer_kind, producer_ruleset,
                       blocking_claims, max_proposals,
                       max_total_payload_bytes, context):
    common = dict(
        producer_kind=producer_kind,
        producer_ruleset=producer_ruleset,
        blocking_claims=blocking_claims,
        max_proposals=max_proposals,
        max_total_payload_bytes=max_total_payload_bytes)
    control = build_plan(
        experiment_key, "context_free", context=None, **common)
    informed = build_plan(
        experiment_key, "literature_informed", context=context, **common)
    validate_plan_pair(control, informed, context)
    return control, informed


def validate_plan_pair(control, informed, context):
    left = validate_plan(control)
    right = validate_plan(informed, context=context)
    left_body = copy.deepcopy(left["body"])
    right_body = copy.deepcopy(right["body"])
    for field in ("arm", "context", "prompt_binding"):
        left_body.pop(field)
        right_body.pop(field)
    if left_body != right_body:
        _reject("structured proposal arms differ outside context presence")
    return left, right


def render_action_prompt(plan, *, context=None):
    exact = validate_plan(plan, context=context)
    return _prompt(exact["body"]["task"], exact["body"]["arm"], context)


def _load_candidate(root, relative):
    path = BATCH._safe_relative(root, relative)
    try:
        raw = path.read_bytes()
        candidate = CI.loads_exact_json(raw.decode("utf-8"))
        if CI.canonical_bytes(candidate) != raw:
            _reject("structured proposal candidate is not canonical")
        CANDIDATE.validate_envelope(candidate, root=root)
    except (OSError, TypeError, UnicodeError, ValueError) as exc:
        if isinstance(exc, StructuredAnsatzProposalMethodRejected):
            raise
        raise StructuredAnsatzProposalMethodRejected(
            "structured proposal candidate is unavailable") from exc
    return candidate


def _prepare_batch(plan, candidate_files, root, context, attributions):
    exact_plan = validate_plan(plan, context=context)
    try:
        files = list(candidate_files)
    except TypeError as exc:
        raise StructuredAnsatzProposalMethodRejected(
            "structured proposal batch is not ordered") from exc
    budget = exact_plan["body"]["submission_budget"]
    if not files or len(files) > budget["max_proposals"]:
        _reject("structured proposal batch exceeds its item budget")
    batch = BATCH.build(
        root, files, blocking_profile="braided_fusion_category")
    rows = batch["body"]["candidates"]
    task = exact_plan["body"]["task"]
    if any(
            row["producer_kind"] != task["producer_kind"] or
            row["producer_ruleset"] != task["producer_ruleset"]
            for row in rows):
        _reject("structured proposal batch has the wrong producer binding")
    if sum(row["payload_byte_count"] for row in rows) > (
            budget["max_total_payload_bytes"]):
        _reject("structured proposal batch exceeds its payload budget")
    candidates = [_load_candidate(root, relative) for relative in files]
    if any(
            candidate["body"]["requested_claim"] != {
                "presentation_profile": task["presentation_profile"],
                "blocking_profile": task["blocking_profile"],
                "blocking_claims": task["blocking_claims"],
                "optional_enrichment_profiles": [],
            }
            for candidate in candidates):
        _reject("structured proposal candidate claim differs from its plan")
    if exact_plan["body"]["arm"] == "context_free":
        if attributions not in (None, (), []):
            _reject("context-free structured batch acquired attribution")
    else:
        try:
            exact_attributions = list(attributions)
        except TypeError as exc:
            raise StructuredAnsatzProposalMethodRejected(
                "literature attribution batch is absent") from exc
        if len(exact_attributions) != len(files):
            _reject("literature attribution coverage changed")
        for candidate, attribution in zip(candidates, exact_attributions):
            try:
                LITERATURE.validate_attribution(
                    attribution, context, candidate, root=root)
            except (KeyError, TypeError, ValueError,
                    jsonschema.ValidationError) as exc:
                raise StructuredAnsatzProposalMethodRejected(
                    "literature attribution does not bind its candidate") \
                    from exc
    return exact_plan, batch


def _evaluation_document(plan, batch, campaign_summary, result):
    body = result["body"]
    if (
            result.get("schema") != CAMPAIGN.SCHEMA or
            result.get("document_kind") != "RESULT" or
            campaign_summary.get("result_id") != result.get("result_id") or
            campaign_summary.get("complete_id") is None or
            body.get("batch_id") != batch["batch_id"] or
            body.get("candidate_count") != batch["body"]["candidate_count"] or
            body.get("all_candidate_outcomes_deep_reopened") is not True or
            campaign_summary.get("all_candidate_outcomes_deep_reopened") is
                not True or
            campaign_summary.get("terminal_root_not_resume_eligible") is
                not True or
            any(campaign_summary.get(name) is not value
                for name, value in CAMPAIGN._FALSE_AUTHORITIES.items())):
        _reject("structured proposal terminal outcome join changed")
    rows = []
    member_ids = []
    for expected, observed in zip(
            batch["body"]["candidates"], body["ordered_outcomes"]):
        member = observed["verified_category_member"]
        member_id = None if member is None else member.get("artifact_id")
        if (
                observed["candidate_ordinal"] !=
                    expected["candidate_ordinal"] or
                observed["candidate_record_id"] !=
                    expected["candidate_record_id"] or
                ((observed["disposition"] == "VERIFIED_POSITIVE_ARCHIVED") !=
                 (type(member_id) is str and bool(member_id)))):
            _reject("structured proposal candidate outcome changed")
        if member_id is not None:
            member_ids.append(member_id)
        rows.append({
            "ordinal": expected["candidate_ordinal"],
            "candidate_record_id": expected["candidate_record_id"],
            "payload_sha256": expected["payload_sha256"],
            "payload_byte_count": expected["payload_byte_count"],
            "outcome_id": observed["outcome_id"],
            "disposition": observed["disposition"],
            "verified_member_artifact_id": member_id,
        })
    positive = sum(
        row["disposition"] == "VERIFIED_POSITIVE_ARCHIVED" for row in rows)
    unresolved = len(rows) - positive
    evaluation_body = {
        "authority": _AUTHORITY,
        "plan": _reference(plan, "plan_id", PLAN_SCHEMA),
        "arm": plan["body"]["arm"],
        "candidate_batch_id": batch["batch_id"],
        "candidate_outcome_plan_id": campaign_summary["plan_id"],
        "candidate_outcome_result_id": campaign_summary["result_id"],
        "candidate_outcome_complete_id": campaign_summary["complete_id"],
        "rows": rows,
        "summary": {
            "submitted_count": len(rows),
            "completed_candidate_count": len(rows),
            "verified_positive_candidate_count": positive,
            "unresolved_normal_return_candidate_count": unresolved,
            "distinct_verified_member_reference_count": len(set(member_ids)),
            "verified_yield": {
                "numerator": positive,
                "denominator": len(rows),
            },
        },
        "existing_exactifier_and_outcome_route_observed": True,
        "all_candidate_outcomes_deep_reopened": True,
        "whole_candidate_resume_only": True,
        "context_consumed_by_exactifier": False,
        "context_consumed_by_solver": False,
        "context_consumed_by_verifier": False,
        "proposal_origin_consumed_by_science_route": False,
        "category_equivalence_classes_computed": False,
        "novelty_computed": False,
        "admission_computed": False,
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    document = {
        "schema": EVALUATION_SCHEMA,
        "evaluation_id": _content_id(
            EVALUATION_PREFIX, "EVALUATION", evaluation_body),
        "body": evaluation_body,
    }
    return validate_evaluation(document)


def _review_observation(plan, batch, campaign_summary):
    """Validate and project a nonterminal whole-candidate review boundary."""
    completed = campaign_summary.get("completed_candidate_count")
    candidate_count = batch["body"]["candidate_count"]
    reused = campaign_summary.get("candidate_outcome_reused_count")
    fresh = campaign_summary.get("candidate_outcome_fresh_count")
    if (
            campaign_summary.get("plan_id") is None or
            campaign_summary.get("batch_id") != batch["batch_id"] or
            campaign_summary.get("candidate_count") != candidate_count or
            type(completed) is not int or
            not 1 <= completed < candidate_count or
            campaign_summary.get("next_candidate_ordinal") != completed + 1 or
            type(reused) is not int or reused < 0 or
            type(fresh) is not int or fresh <= 0 or
            reused + fresh != completed or
            campaign_summary.get("review_boundary_reached") is not True or
            campaign_summary.get("campaign_terminal") is not False or
            campaign_summary.get("result_published") is not False or
            campaign_summary.get("complete_published") is not False or
            any(campaign_summary.get(name) is not value
                for name, value in CAMPAIGN._FALSE_AUTHORITIES.items())):
        _reject("structured proposal review boundary changed")
    return {
        "plan_id": plan["plan_id"],
        "arm": plan["body"]["arm"],
        "candidate_batch_id": batch["batch_id"],
        "candidate_count": candidate_count,
        "completed_candidate_count": completed,
        "next_candidate_ordinal": completed + 1,
        "candidate_outcome_reused_count": reused,
        "candidate_outcome_fresh_count": fresh,
        "review_boundary_reached": True,
        "campaign_terminal": False,
        "evaluation_published": False,
        "comparison_published": False,
        **dict(_FALSE_AUTHORITIES),
    }


def validate_evaluation(document):
    exact = _copy_exact(document)
    _validate_schema(exact, EVALUATION_SCHEMA)
    body = exact["body"]
    rows = body["rows"]
    summary = body["summary"]
    members = {
        row["verified_member_artifact_id"] for row in rows
        if row["verified_member_artifact_id"] is not None}
    positive = sum(
        row["disposition"] == "VERIFIED_POSITIVE_ARCHIVED" for row in rows)
    try:
        CONTRACT._validate_artifact_reference(body["plan"])
    except (KeyError, TypeError, ValueError) as exc:
        raise StructuredAnsatzProposalMethodRejected(
            "structured proposal evaluation plan reference changed") from exc
    if (
            exact["evaluation_id"] != _content_id(
                EVALUATION_PREFIX, "EVALUATION", body) or
            body["authority"] != _AUTHORITY or
            body["authorities"] != dict(_FALSE_AUTHORITIES) or
            body["plan"]["artifact_schema"] != PLAN_SCHEMA or
            [row["ordinal"] for row in rows] !=
                list(range(1, len(rows) + 1)) or
            len({row["candidate_record_id"] for row in rows}) != len(rows) or
            any(
                (row["disposition"] == "VERIFIED_POSITIVE_ARCHIVED") !=
                    (row["verified_member_artifact_id"] is not None)
                for row in rows) or
            summary != {
                "submitted_count": len(rows),
                "completed_candidate_count": len(rows),
                "verified_positive_candidate_count": positive,
                "unresolved_normal_return_candidate_count":
                    len(rows) - positive,
                "distinct_verified_member_reference_count": len(members),
                "verified_yield": {
                    "numerator": positive, "denominator": len(rows)},
            }):
        _reject("structured proposal evaluation accounting changed")
    return exact


_TEST_TOKEN = object()
_PRODUCTION_OPERATIONS = MappingProxyType({
    "campaign_run": CAMPAIGN.run,
    "campaign_reopen": CAMPAIGN.reopen,
    "result_reopen": CAMPAIGN.reopen_result_document,
})


def _run_arm(plan, candidate_files, *, root, output_directory,
             context, attributions, operations,
             review_after_fresh_candidates=None, test_token=None):
    if test_token is not _TEST_TOKEN and operations is not _PRODUCTION_OPERATIONS:
        _reject("structured proposal operations are not production")
    exact_plan, batch = _prepare_batch(
        plan, candidate_files, root, context, attributions)
    arm = exact_plan["body"]["arm"]
    returned = _observed_call(
        "OUTCOME_CAMPAIGN", arm, "whole-candidate campaign",
        operations["campaign_run"],
        batch, source_root=root, output_directory=output_directory,
        review_after_fresh_candidates=review_after_fresh_candidates)
    if returned.get("review_boundary_reached") is True:
        return _review_observation(exact_plan, batch, returned)
    reopened = _observed_call(
        "TERMINAL_CAMPAIGN_REOPEN", arm,
        "terminal campaign deep reopen",
        operations["campaign_reopen"], output_directory)
    if any(returned.get(key) != reopened.get(key) for key in reopened):
        _reject("structured proposal run and terminal reopen differ")
    result = _observed_call(
        "TERMINAL_RESULT_REOPEN", arm, "terminal result deep reopen",
        operations["result_reopen"], output_directory)
    return _observed_call(
        "EVALUATION_ASSEMBLY", arm,
        "authority-free arm evaluation assembly",
        _evaluation_document, exact_plan, batch, reopened, result)


def _reopen_arm(plan, candidate_files, *, root, output_directory,
                context, attributions, operations, test_token=None):
    if test_token is not _TEST_TOKEN and operations is not _PRODUCTION_OPERATIONS:
        _reject("structured proposal reopen operations are not production")
    exact_plan, batch = _prepare_batch(
        plan, candidate_files, root, context, attributions)
    arm = exact_plan["body"]["arm"]
    reopened = _observed_call(
        "TERMINAL_CAMPAIGN_REOPEN", arm,
        "terminal campaign deep reopen",
        operations["campaign_reopen"], output_directory)
    result = _observed_call(
        "TERMINAL_RESULT_REOPEN", arm, "terminal result deep reopen",
        operations["result_reopen"], output_directory)
    return _observed_call(
        "EVALUATION_ASSEMBLY", arm,
        "authority-free arm evaluation assembly",
        _evaluation_document, exact_plan, batch, reopened, result)


def _build_execution_api():
    operations = _PRODUCTION_OPERATIONS
    run_core = _run_arm
    reopen_core = _reopen_arm
    guarded_internal = (
        ("_emit_progress", _emit_progress),
        ("_observed_call", _observed_call),
        ("_prepare_batch", _prepare_batch),
        ("_review_observation", _review_observation),
        ("_evaluation_document", _evaluation_document),
        ("_run_arm", run_core),
        ("_reopen_arm", reopen_core),
    )
    guarded_external = (
        (CAMPAIGN, "run", operations["campaign_run"]),
        (CAMPAIGN, "reopen", operations["campaign_reopen"]),
        (CAMPAIGN, "reopen_result_document", operations["result_reopen"]),
    )

    def require_execution_callpoints():
        if globals().get("_PRODUCTION_OPERATIONS") is not operations:
            _reject("structured proposal production operations changed")
        if any(globals().get(name) is not expected
               for name, expected in guarded_internal):
            _reject("structured proposal execution closure changed")
        if any(getattr(owner, name, None) is not expected
               for owner, name, expected in guarded_external):
            _reject("structured proposal outcome owner changed")

    def run_arm(plan, candidate_files, *, root, output_directory,
                context=None, attributions=None,
                review_after_fresh_candidates=None):
        """Run/resume the existing whole-candidate campaign for one arm."""
        require_execution_callpoints()
        return run_core(
            plan, candidate_files, root=root,
            output_directory=output_directory, context=context,
            attributions=attributions, operations=operations,
            review_after_fresh_candidates=review_after_fresh_candidates)

    def reopen_arm(plan, candidate_files, *, root, output_directory,
                   context=None, attributions=None):
        """Read-only rebuild of an evaluation from a terminal outcome root."""
        require_execution_callpoints()
        return reopen_core(
            plan, candidate_files, root=root,
            output_directory=output_directory, context=context,
            attributions=attributions, operations=operations)

    return run_arm, reopen_arm, require_execution_callpoints


run_arm, reopen_arm, _require_execution_callpoints = _build_execution_api()


def _comparison_document(
        control, informed, control_plan, informed_plan, context):
    left = validate_evaluation(control)
    right = validate_evaluation(informed)
    exact_control_plan, exact_informed_plan = validate_plan_pair(
        control_plan, informed_plan, context)
    if left["body"]["arm"] != "context_free" or right["body"]["arm"] != (
            "literature_informed"):
        _reject("structured proposal comparison arms changed")
    if (
            left["body"]["plan"] != _reference(
                exact_control_plan, "plan_id", PLAN_SCHEMA) or
            right["body"]["plan"] != _reference(
                exact_informed_plan, "plan_id", PLAN_SCHEMA)):
        _reject("structured proposal comparison plan binding changed")
    left_members = {
        row["verified_member_artifact_id"] for row in left["body"]["rows"]
        if row["verified_member_artifact_id"] is not None}
    right_members = {
        row["verified_member_artifact_id"] for row in right["body"]["rows"]
        if row["verified_member_artifact_id"] is not None}
    body = {
        "authority": _AUTHORITY,
        "context_free_evaluation": _reference(
            left, "evaluation_id", EVALUATION_SCHEMA),
        "literature_informed_evaluation": _reference(
            right, "evaluation_id", EVALUATION_SCHEMA),
        "context_free_verified_positive_count": left["body"]["summary"][
            "verified_positive_candidate_count"],
        "literature_informed_verified_positive_count": right["body"][
            "summary"]["verified_positive_candidate_count"],
        "exact_verified_member_reference_overlap_count": len(
            left_members & right_members),
        "context_free_only_verified_member_reference_count": len(
            left_members - right_members),
        "literature_only_verified_member_reference_count": len(
            right_members - left_members),
        "same_existing_exactifier_and_outcome_route_required": True,
        "category_equivalence_classes_compared": False,
        "novelty_computed": False,
        "equal_inference_and_tool_budget_observed": False,
        "permanent_proposer_role_decided": False,
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    document = {
        "schema": COMPARISON_SCHEMA,
        "comparison_id": _content_id(
            COMPARISON_PREFIX, "COMPARISON", body),
        "body": body,
    }
    return validate_comparison(document)


def validate_comparison(document):
    exact = _copy_exact(document)
    _validate_schema(exact, COMPARISON_SCHEMA)
    body = exact["body"]
    try:
        CONTRACT._validate_artifact_reference(
            body["context_free_evaluation"])
        CONTRACT._validate_artifact_reference(
            body["literature_informed_evaluation"])
    except (KeyError, TypeError, ValueError) as exc:
        raise StructuredAnsatzProposalMethodRejected(
            "structured proposal comparison reference changed") from exc
    if (
            exact["comparison_id"] != _content_id(
                COMPARISON_PREFIX, "COMPARISON", body) or
            body["authority"] != _AUTHORITY or
            body["authorities"] != dict(_FALSE_AUTHORITIES) or
            body["context_free_evaluation"]["artifact_schema"] !=
                EVALUATION_SCHEMA or
            body["literature_informed_evaluation"]["artifact_schema"] !=
                EVALUATION_SCHEMA):
        _reject("structured proposal comparison identity changed")
    return exact


def compare_evaluations(
        control, informed, *, control_plan, informed_plan, context):
    return _comparison_document(
        control, informed, control_plan, informed_plan, context)


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.parse_args(argv)
    print(
        "structured ansatz proposal method experiment: UNRUN "
        "(use the bounded Python API with explicit candidate roots)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
