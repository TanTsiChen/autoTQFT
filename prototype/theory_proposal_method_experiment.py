#!/usr/bin/env python3
"""Bounded context-free/literature-informed theory proposal experiment.

The main agent (or an explicitly untrusted worker) may use a rendered prompt
to produce ``theory-candidate@v1`` envelopes.  This module does not invoke an
LLM and does not grant a proposer any authority.  It applies the same fixed
task, submission budget, and exact closed-object verifier to two arms that
differ only by the presence of reviewed, authority-free literature context.

The first executable representation is deliberately narrow: complete exact
``spec@v3`` presentations.  Structured ansatz and constructor experiments
need their own exactifier/compiler before they can contribute to verified
yield.  Reported diversity is therefore diversity of exact presentations and
derived coordinate strata, never a count of category-equivalence classes.
"""

import builtins
import copy
import hashlib
import os
import re

import jsonschema

import canonical_identity as CI
import db_schema as DBS
import literature_proposal_context as LITERATURE
import solver_verifier_contract as CONTRACT
import solver_verifier_object_executor as OBJECT
import theory_candidate as CANDIDATE


PLAN_SCHEMA = "scientific-theory-proposal-method-plan@v1-candidate"
EVALUATION_SCHEMA = (
    "scientific-theory-proposal-method-evaluation@v1-candidate")
COMPARISON_SCHEMA = (
    "scientific-theory-proposal-method-comparison@v1-candidate")

PLAN_PREFIX = "theory-proposal-method-plan-sha256-"
EVALUATION_PREFIX = "theory-proposal-method-evaluation-sha256-"
COMPARISON_PREFIX = "theory-proposal-method-comparison-sha256-"

_PLAN_TAG = "autotqft-theory-proposal-method-plan@v1"
_EVALUATION_TAG = "autotqft-theory-proposal-method-evaluation@v1"
_COMPARISON_TAG = "autotqft-theory-proposal-method-comparison@v1"
_PROMPT_PROTOCOL = "bounded-untrusted-direct-exact-proposal-prompt@v1"
_AUTHORITY = (
    "bounded_untrusted_proposal_method_observation_same_exact_verifier_"
    "no_admission_no_release_no_writer")
_KEY = re.compile(r"^[a-z][a-z0-9._-]{0,99}$")
_ARMS = ("context_free", "literature_informed")
_PRODUCERS = ("main_agent", "untrusted_worker")
_PROFILES = {
    "fusion_category": "complete-exact-nf-presentation@v1",
    "braided_fusion_category": "complete-exact-nfr-presentation@v1",
}

_FALSE_AUTHORITIES = {
    "scientific_authority": False,
    "verifier_authority": False,
    "equivalence_authority": False,
    "novelty_authority": False,
    "admission_authority": False,
    "release_authority": False,
    "writer_authority": False,
    "product_authority": False,
    "standalone_evidence_authority": False,
    "permanent_proposer_role_authority": False,
}

_HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "scientific_theory_proposal_method_experiment_v1_candidate.schema.json")


class TheoryProposalMethodExperimentRejected(ValueError):
    """A proposal arm, candidate, verifier result, or comparison is invalid."""


class TheoryProposalMethodBudgetExceeded(RuntimeError):
    """The fixed whole-arm submission budget was exceeded."""


def _copy_exact(value):
    try:
        return CI.loads_exact_json(CI.canonical_bytes(value).decode("utf-8"))
    except (UnicodeError, TypeError, ValueError) as exc:
        raise TheoryProposalMethodExperimentRejected(
            "proposal experiment value is not exact JSON") from exc


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _content_id(prefix, tag, body):
    return prefix + _sha256(CI.canonical_bytes([tag, body]))


def _reference(document, id_field, schema):
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(
        document[id_field], schema, raw, media_type="application/json")


def _reference_matches(reference, raw, label):
    try:
        CONTRACT._validate_artifact_reference(reference)
        expected = CONTRACT.artifact_reference(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (KeyError, TypeError, ValueError) as exc:
        raise TheoryProposalMethodExperimentRejected(
            label + " is not an exact artifact") from exc
    if expected != reference:
        raise TheoryProposalMethodExperimentRejected(
            label + " differs from its exact bytes")


def _build_public_api():
    rejected = TheoryProposalMethodExperimentRejected
    canonical_bytes = CI.canonical_bytes
    loads_exact_json = CI.loads_exact_json
    validate_context = LITERATURE.validate_context
    render_context = LITERATURE.render_prompt_context
    validate_candidate = CANDIDATE.validate_envelope
    payload_path = CANDIDATE._payload_path
    validate_spec = DBS.validate_spec_v3
    execute_closed = OBJECT.execute_closed_presentation
    unavailable_type = OBJECT.ClosedObjectUnavailable
    object_rejected_type = OBJECT.ClosedObjectRejected
    validate_receipt = CONTRACT.validate_verification_receipt
    receipt_schema = CONTRACT.RECEIPT_SCHEMA
    receipt_outcomes = frozenset(CONTRACT.RECEIPT_OUTCOMES)
    document_reference = CONTRACT.document_reference
    artifact_reference = CONTRACT.artifact_reference
    validate_artifact_reference = CONTRACT._validate_artifact_reference
    sha256 = hashlib.sha256
    open_file = builtins.open
    schema_path = SCHEMA_PATH
    source_path = __file__
    json_validator_type = jsonschema.Draft202012Validator
    json_validation_error = jsonschema.ValidationError
    json_schema_error = jsonschema.SchemaError
    copy_exact = _copy_exact
    content_id = _content_id
    make_reference = _reference
    reference_matches = _reference_matches
    fixed_protocol = {
        "plan_schema": PLAN_SCHEMA,
        "evaluation_schema": EVALUATION_SCHEMA,
        "comparison_schema": COMPARISON_SCHEMA,
        "plan_prefix": PLAN_PREFIX,
        "evaluation_prefix": EVALUATION_PREFIX,
        "comparison_prefix": COMPARISON_PREFIX,
        "plan_tag": _PLAN_TAG,
        "evaluation_tag": _EVALUATION_TAG,
        "comparison_tag": _COMPARISON_TAG,
        "prompt_protocol": _PROMPT_PROTOCOL,
        "authority": _AUTHORITY,
        "arms": _ARMS,
        "producers": _PRODUCERS,
        "receipt_schema": receipt_schema,
    }

    try:
        with open_file(schema_path, "rb") as handle:
            schema_raw = handle.read()
        schema_document = loads_exact_json(schema_raw.decode("utf-8"))
        json_validator_type.check_schema(schema_document)
        schema_validator = json_validator_type(schema_document)
        with open_file(source_path, "rb") as handle:
            source_raw = handle.read()
    except (OSError, UnicodeError, TypeError, ValueError,
            json_schema_error) as exc:
        raise RuntimeError("proposal experiment source/schema unavailable") \
            from exc

    source_digest = sha256(source_raw).hexdigest()
    schema_digest = sha256(schema_raw).hexdigest()
    fixed_false_authorities = copy.deepcopy(_FALSE_AUTHORITIES)
    fixed_profiles = copy.deepcopy(_PROFILES)
    guarded_callpoints = (
        (CI, "canonical_bytes", canonical_bytes),
        (CI, "loads_exact_json", loads_exact_json),
        (LITERATURE, "validate_context", validate_context),
        (LITERATURE, "render_prompt_context", render_context),
        (CANDIDATE, "validate_envelope", validate_candidate),
        (CANDIDATE, "_payload_path", payload_path),
        (DBS, "validate_spec_v3", validate_spec),
        (OBJECT, "execute_closed_presentation", execute_closed),
        (CONTRACT, "validate_verification_receipt", validate_receipt),
        (CONTRACT, "document_reference", document_reference),
        (CONTRACT, "artifact_reference", artifact_reference),
        (CONTRACT, "_validate_artifact_reference",
         validate_artifact_reference),
        (hashlib, "sha256", sha256),
        (builtins, "open", open_file),
        (jsonschema, "Draft202012Validator", json_validator_type),
    )
    guarded_internal = (
        ("_copy_exact", copy_exact),
        ("_content_id", content_id),
        ("_reference", make_reference),
        ("_reference_matches", reference_matches),
    )

    def require_callpoints():
        if any(getattr(owner, name, None) is not expected
               for owner, name, expected in guarded_callpoints):
            raise rejected("proposal experiment callpoint closure changed")
        if any(globals().get(name) is not expected
               for name, expected in guarded_internal):
            raise rejected("proposal experiment internal closure changed")
        if (
                _FALSE_AUTHORITIES != fixed_false_authorities or
                _PROFILES != fixed_profiles or
                frozenset(CONTRACT.RECEIPT_OUTCOMES) != receipt_outcomes or
                {
                    "plan_schema": PLAN_SCHEMA,
                    "evaluation_schema": EVALUATION_SCHEMA,
                    "comparison_schema": COMPARISON_SCHEMA,
                    "plan_prefix": PLAN_PREFIX,
                    "evaluation_prefix": EVALUATION_PREFIX,
                    "comparison_prefix": COMPARISON_PREFIX,
                    "plan_tag": _PLAN_TAG,
                    "evaluation_tag": _EVALUATION_TAG,
                    "comparison_tag": _COMPARISON_TAG,
                    "prompt_protocol": _PROMPT_PROTOCOL,
                    "authority": _AUTHORITY,
                    "arms": _ARMS,
                    "producers": _PRODUCERS,
                    "receipt_schema": CONTRACT.RECEIPT_SCHEMA,
                } != fixed_protocol):
            raise rejected("proposal experiment protocol constants changed")
        try:
            with open_file(source_path, "rb") as handle:
                current_source = handle.read()
            with open_file(schema_path, "rb") as handle:
                current_schema = handle.read()
        except OSError as exc:
            raise rejected("proposal experiment source is unavailable") \
                from exc
        if (
                current_source != source_raw or
                sha256(current_source).hexdigest() != source_digest or
                current_schema != schema_raw or
                sha256(current_schema).hexdigest() != schema_digest):
            raise rejected("proposal experiment source changed after import")

    def schema_validate(document, expected_schema):
        try:
            schema_validator.validate(document)
        except json_validation_error as exc:
            raise rejected("proposal experiment schema rejected") from exc
        if document.get("schema") != expected_schema:
            raise rejected("proposal experiment document kind changed")

    def context_binding(context):
        exact = validate_context(copy_exact(context))
        raw = canonical_bytes(exact) + b"\n"
        prompt_raw = render_context(exact).encode("utf-8")
        return {
            "context_id": exact["context_id"],
            "canonical_document_sha256": sha256(raw).hexdigest(),
            "canonical_document_byte_count": len(raw),
            "rendered_prompt_sha256": sha256(prompt_raw).hexdigest(),
            "rendered_prompt_byte_count": len(prompt_raw),
        }

    def action_prompt(task, arm, context):
        lines = [
            "UNTRUSTED THEORY PROPOSAL ACTION",
            "Prompt protocol: " + _PROMPT_PROTOCOL,
            "Return only candidates for this exact task: " +
                canonical_bytes(task).decode("utf-8"),
            "Every candidate remains unverified until the independent exact "
            "verifier returns a receipt.",
            "Do not claim validity, novelty, completeness, admission, or "
            "database absence.",
        ]
        if arm == "literature_informed":
            lines.append(render_context(context))
        else:
            lines.append("NO LITERATURE PROPOSAL CONTEXT PROVIDED")
        return "\n".join(lines)

    def validate_plan(document, context=None):
        require_callpoints()
        exact = copy_exact(document)
        schema_validate(exact, PLAN_SCHEMA)
        body = exact["body"]
        if (
                exact["plan_id"] != content_id(
                    PLAN_PREFIX, _PLAN_TAG, body) or
                body["activation"] !=
                    "untrusted-proposal-method-experiment-candidate" or
                body["authority"] != _AUTHORITY or
                body["arm"] not in _ARMS or
                not _KEY.fullmatch(body["experiment_key"]) or
                body["task"]["representation"] !=
                    "direct_exact_presentation" or
                body["task"]["producer_kind"] not in _PRODUCERS or
                not isinstance(body["task"]["producer_ruleset"], str) or
                not body["task"]["producer_ruleset"] or
                body["task"]["blocking_profile"] not in _PROFILES or
                body["task"]["presentation_profile"] not in
                    {"scalar@v1", "multiplicity@v2"} or
                body["submission_budget"]["feedback_round_count"] != 0 or
                body["source_firewall"] != {
                    "exact_external_database_rows_available": False,
                    "post_freeze_comparison_answers_available": False,
                    "prior_product_catalogue_entries_available": False,
                    "context_consumed_by_verifier": False,
                    "proposal_origin_consumed_by_verifier": False,
                } or
                body["measurement_boundary"] != {
                    "same_exact_verifier_route_required": True,
                    "exact_verified_yield_reported": True,
                    "distinct_exact_payloads_reported": True,
                    "presentation_strata_reported": True,
                    "category_equivalence_classes_computed": False,
                    "novelty_computed": False,
                    "admission_computed": False,
                    "equal_inference_and_tool_budget_attested": False,
                    "permanent_proposer_role_decided": False,
                } or
                body["authority_boundaries"] != _FALSE_AUTHORITIES):
            raise rejected("proposal plan crossed its fixed boundary")
        if body["arm"] == "context_free":
            if body["context"] is not None or context is not None:
                raise rejected("context-free arm acquired proposal context")
        else:
            if context is None or body["context"] != context_binding(context):
                raise rejected("literature arm context binding changed")
        expected_prompt = action_prompt(body["task"], body["arm"], context)
        expected_prompt_raw = expected_prompt.encode("utf-8")
        if body["prompt_binding"] != {
                "protocol": _PROMPT_PROTOCOL,
                "sha256": sha256(expected_prompt_raw).hexdigest(),
                "byte_count": len(expected_prompt_raw)}:
            raise rejected("proposal plan prompt binding changed")
        return exact

    def build_plan(
            experiment_key, arm, *, coordinate_lane, producer_kind,
            producer_ruleset,
            presentation_profile, blocking_profile, blocking_claims,
            max_proposals, max_total_payload_bytes, context=None):
        require_callpoints()
        if (
                arm not in _ARMS or
                not isinstance(experiment_key, str) or
                not _KEY.fullmatch(experiment_key) or
                producer_kind not in _PRODUCERS or
                not isinstance(producer_ruleset, str) or
                not producer_ruleset or len(producer_ruleset) > 200 or
                coordinate_lane not in {
                    "category_coordinate", "symmetry_coordinate"} or
                presentation_profile not in {"scalar@v1", "multiplicity@v2"} or
                blocking_profile not in _PROFILES or
                not isinstance(blocking_claims, (list, tuple)) or
                not blocking_claims or
                any(not isinstance(value, str) or not value
                    for value in blocking_claims) or
                list(blocking_claims) != sorted(set(blocking_claims)) or
                isinstance(max_proposals, bool) or
                not isinstance(max_proposals, int) or
                max_proposals <= 0 or max_proposals > 128 or
                isinstance(max_total_payload_bytes, bool) or
                not isinstance(max_total_payload_bytes, int) or
                max_total_payload_bytes <= 0):
            raise rejected("proposal plan arguments are invalid")
        task = {
            "coordinate_lane": coordinate_lane,
            "producer_kind": producer_kind,
            "producer_ruleset": producer_ruleset,
            "representation": "direct_exact_presentation",
            "presentation_profile": presentation_profile,
            "blocking_profile": blocking_profile,
            "blocking_claims": list(blocking_claims),
        }
        bound_context = (
            None if arm == "context_free" else context_binding(context))
        prompt_raw = action_prompt(task, arm, context).encode("utf-8")
        body = {
            "activation": "untrusted-proposal-method-experiment-candidate",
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
                "sha256": sha256(prompt_raw).hexdigest(),
                "byte_count": len(prompt_raw),
            },
            "source_firewall": {
                "exact_external_database_rows_available": False,
                "post_freeze_comparison_answers_available": False,
                "prior_product_catalogue_entries_available": False,
                "context_consumed_by_verifier": False,
                "proposal_origin_consumed_by_verifier": False,
            },
            "measurement_boundary": {
                "same_exact_verifier_route_required": True,
                "exact_verified_yield_reported": True,
                "distinct_exact_payloads_reported": True,
                "presentation_strata_reported": True,
                "category_equivalence_classes_computed": False,
                "novelty_computed": False,
                "admission_computed": False,
                "equal_inference_and_tool_budget_attested": False,
                "permanent_proposer_role_decided": False,
            },
            "authority_boundaries": copy.deepcopy(_FALSE_AUTHORITIES),
        }
        document = {
            "schema": PLAN_SCHEMA,
            "plan_id": content_id(PLAN_PREFIX, _PLAN_TAG, body),
            "body": body,
        }
        return validate_plan(document, context=context)

    def paired_plans(
            experiment_key, *, coordinate_lane, producer_kind,
            producer_ruleset,
            presentation_profile, blocking_profile, blocking_claims,
            max_proposals, max_total_payload_bytes, context):
        validate_context(_copy_exact(context))
        common = dict(
            coordinate_lane=coordinate_lane, producer_kind=producer_kind,
            producer_ruleset=producer_ruleset,
            presentation_profile=presentation_profile,
            blocking_profile=blocking_profile,
            blocking_claims=blocking_claims,
            max_proposals=max_proposals,
            max_total_payload_bytes=max_total_payload_bytes)
        control = build_plan(
            experiment_key, "context_free", context=None, **common)
        informed = build_plan(
            experiment_key, "literature_informed", context=context, **common)
        return validate_pair(control, informed, context), informed

    def validate_pair(control, informed, context):
        left = validate_plan(control, context=None)
        right = validate_plan(informed, context=context)
        left_body = copy.deepcopy(left["body"])
        right_body = copy.deepcopy(right["body"])
        left_body.pop("arm")
        right_body.pop("arm")
        left_body.pop("context")
        right_body.pop("context")
        left_body.pop("prompt_binding")
        right_body.pop("prompt_binding")
        if left_body != right_body:
            raise rejected("proposal arms differ outside context presence")
        return left

    def render_action_prompt(plan, context=None):
        exact = validate_plan(plan, context=context)
        return action_prompt(
            exact["body"]["task"], exact["body"]["arm"], context)

    def validate_evaluation(document):
        require_callpoints()
        exact = copy_exact(document)
        schema_validate(exact, EVALUATION_SCHEMA)
        body = exact["body"]
        summary = body["summary"]
        rows = body["rows"]
        if (
                exact["evaluation_id"] != content_id(
                    EVALUATION_PREFIX, _EVALUATION_TAG, body) or
                body["authority"] != _AUTHORITY or
                body["arm"] not in _ARMS or
                body["authority_boundaries"] != _FALSE_AUTHORITIES or
                body["category_equivalence_classes_computed"] is not False or
                body["novelty_computed"] is not False or
                body["admission_computed"] is not False or
                body["production_exact_verifier_route_selected"] is
                    body["synthetic_test_evaluator_selected"] or
                body["production_exact_verifier_invocation_observed"] is not (
                    body["production_exact_verifier_route_selected"] and
                    summary["verifier_invocation_count"] > 0)):
            raise rejected("proposal evaluation crossed its fixed boundary")
        validate_artifact_reference(body["plan"])
        if body["plan"]["artifact_schema"] != PLAN_SCHEMA:
            raise rejected("proposal evaluation has the wrong plan profile")
        if (
                [row["ordinal"] for row in rows] !=
                    list(range(1, len(rows) + 1)) or
                summary["submitted_count"] != len(rows) or
                summary["invalid_count"] != sum(
                    row["disposition"] == "INVALID_OR_OFF_TASK"
                    for row in rows) or
                summary["duplicate_count"] != sum(
                    row["disposition"] == "DUPLICATE_REUSED"
                    for row in rows) or
                summary["exact_verified_count"] != sum(
                    row["verifier_outcome"] == "PROVED" for row in rows) or
                summary["disproved_count"] != sum(
                    row["verifier_outcome"] == "DISPROVED" for row in rows) or
                summary["operational_failure_count"] != sum(
                    row["disposition"] == "OPERATIONAL_UNAVAILABLE"
                    for row in rows) or
                summary["verifier_invocation_count"] != sum(
                    row["disposition"] in {
                        "EXACT_VERIFIER_RETURNED", "OPERATIONAL_UNAVAILABLE"}
                    for row in rows) or
                summary["verifier_outcome_counts"] != {
                    outcome: sum(
                        row["verifier_outcome"] == outcome for row in rows)
                    for outcome in sorted(receipt_outcomes)}):
            raise rejected("proposal evaluation accounting changed")
        valid_payloads = {
            row["payload_sha256"] for row in rows
            if row["candidate_record_id"] is not None}
        proved_payloads = {
            row["payload_sha256"] for row in rows
            if row["verifier_outcome"] == "PROVED"}
        if (
                summary["schema_valid_on_task_count"] != sum(
                    row["candidate_record_id"] is not None for row in rows) or
                summary["unique_valid_payload_count"] != len(valid_payloads) or
                summary["distinct_exact_verified_payload_count"] !=
                    len(proved_payloads) or
                summary["verified_yield_per_submission"] != {
                    "numerator": summary["exact_verified_count"],
                    "denominator": len(rows)} or
                summary["verified_yield_per_unique_valid_payload"] != {
                    "numerator": len(proved_payloads),
                    "denominator": len(valid_payloads)}):
            raise rejected("proposal evaluation yield accounting changed")
        for row in rows:
            evidence = row["verification_evidence"]
            if evidence is not None:
                validate_artifact_reference(evidence)
            disposition = row["disposition"]
            if disposition == "INVALID_OR_OFF_TASK":
                if any(row[field] is not None for field in (
                        "candidate_record_id", "payload_sha256",
                        "payload_byte_count", "verifier_outcome",
                        "verification_evidence", "presentation_stratum")):
                    raise rejected("invalid proposal retained verifier evidence")
            elif disposition == "OPERATIONAL_UNAVAILABLE":
                if (
                        row["candidate_record_id"] is None or
                        row["payload_sha256"] is None or
                        row["payload_byte_count"] is None or
                        row["presentation_stratum"] is None or
                        row["verifier_outcome"] is not None or
                        evidence is not None):
                    raise rejected(
                        "unavailable proposal has an invalid observation")
            else:
                if (
                        row["candidate_record_id"] is None or
                        row["payload_sha256"] is None or
                        row["payload_byte_count"] is None or
                        row["presentation_stratum"] is None or
                        row["verifier_outcome"] not in receipt_outcomes or
                        evidence is None):
                    raise rejected(
                        "verified or duplicate proposal lost its evidence")
        expected_strata = sorted(
            {canonical_bytes(row["presentation_stratum"]).decode("utf-8")
             for row in rows if row["verifier_outcome"] == "PROVED"})
        if body["verified_presentation_strata"] != [
                loads_exact_json(value) for value in expected_strata]:
            raise rejected("proposal evaluation diversity accounting changed")
        binding = body["verification_binding"]
        if (
                binding["entrypoint"] !=
                    "solver_verifier_object_executor.execute_closed_presentation" or
                binding["blocking_profile"] not in _PROFILES or
                binding["production_receipt_implementation_ids"] != sorted(
                    set(binding["production_receipt_implementation_ids"])) or
                binding["production_receipt_route_profiles"] != sorted(
                    set(binding["production_receipt_route_profiles"]))):
            raise rejected("proposal evaluation verifier binding changed")
        if body["production_exact_verifier_route_selected"] is False and (
                binding["production_receipt_implementation_ids"] or
                binding["production_receipt_route_profiles"]):
            raise rejected("synthetic evaluation acquired production bindings")
        if body["production_exact_verifier_route_selected"]:
            returned = [
                row for row in rows
                if row["disposition"] in {
                    "EXACT_VERIFIER_RETURNED", "DUPLICATE_REUSED"}]
            if any(
                    row["verification_evidence"]["artifact_schema"] !=
                        receipt_schema
                    for row in returned):
                raise rejected(
                    "production evaluation retained non-receipt evidence")
            if summary["verifier_invocation_count"] > 0 and not (
                    binding["production_receipt_implementation_ids"] and
                    binding["production_receipt_route_profiles"]):
                raise rejected(
                    "production evaluation lost its verifier binding")
        return exact

    def spec_stratum(spec):
        degrees = [1]

        def visit(value):
            if isinstance(value, dict):
                coeffs = value.get("coeffs")
                if (
                        isinstance(coeffs, list) and
                        len(coeffs) >= 2 and
                        all(isinstance(item, int) and not isinstance(item, bool)
                            for item in coeffs)):
                    degrees.append(len(coeffs) - 1)
                for item in value.values():
                    visit(item)
            elif isinstance(value, list):
                for item in value:
                    visit(item)

        visit(spec.get("F", {}))
        visit(spec.get("R", {}))
        multiplicities = [row[3] for row in spec["N"]]
        return {
            "rank": len(spec["labels"]),
            "multiplicity_mode": (
                "multiplicity_free" if spec["multiplicity_free"] else
                "genuine_multiplicity"),
            "maximum_fusion_multiplicity": max(multiplicities),
            "maximum_coefficient_polynomial_degree": max(degrees),
            "declared_ring": spec["ring"],
        }

    def evaluation_document(
            plan, rows, production_verifier_used, implementation_ids,
            route_profiles):
        valid_rows = [row for row in rows if row["candidate_record_id"]]
        unique_payloads = {
            row["payload_sha256"] for row in valid_rows
            if row["payload_sha256"] is not None}
        verified_payloads = {
            row["payload_sha256"] for row in rows
            if row["verifier_outcome"] == "PROVED"}
        outcome_counts = {
            outcome: sum(row["verifier_outcome"] == outcome for row in rows)
            for outcome in sorted(receipt_outcomes)}
        strata = sorted(
            {canonical_bytes(row["presentation_stratum"]).decode("utf-8")
             for row in rows
             if row["verifier_outcome"] == "PROVED"})
        strata = [loads_exact_json(value) for value in strata]
        summary = {
            "submitted_count": len(rows),
            "schema_valid_on_task_count": len(valid_rows),
            "unique_valid_payload_count": len(unique_payloads),
            "duplicate_count": sum(
                row["disposition"] == "DUPLICATE_REUSED" for row in rows),
            "verifier_invocation_count": sum(
                row["disposition"] in {
                    "EXACT_VERIFIER_RETURNED", "OPERATIONAL_UNAVAILABLE"}
                for row in rows),
            "exact_verified_count": sum(
                row["verifier_outcome"] == "PROVED" for row in rows),
            "distinct_exact_verified_payload_count": len(verified_payloads),
            "disproved_count": sum(
                row["verifier_outcome"] == "DISPROVED" for row in rows),
            "invalid_count": sum(
                row["disposition"] == "INVALID_OR_OFF_TASK" for row in rows),
            "operational_failure_count": sum(
                row["disposition"] == "OPERATIONAL_UNAVAILABLE"
                for row in rows),
            "verifier_outcome_counts": outcome_counts,
            "verified_yield_per_submission": {
                "numerator": sum(
                    row["verifier_outcome"] == "PROVED" for row in rows),
                "denominator": len(rows),
            },
            "verified_yield_per_unique_valid_payload": {
                "numerator": len(verified_payloads),
                "denominator": len(unique_payloads),
            },
        }
        body = {
            "authority": _AUTHORITY,
            "plan": make_reference(plan, "plan_id", PLAN_SCHEMA),
            "arm": plan["body"]["arm"],
            "rows": rows,
            "summary": summary,
            "verified_presentation_strata": strata,
            "verification_binding": {
                "entrypoint": (
                    "solver_verifier_object_executor."
                    "execute_closed_presentation"),
                "blocking_profile": plan["body"]["task"][
                    "blocking_profile"],
                "production_receipt_implementation_ids": sorted(
                    implementation_ids),
                "production_receipt_route_profiles": sorted(route_profiles),
            },
            "production_exact_verifier_route_selected":
                production_verifier_used,
            "production_exact_verifier_invocation_observed": (
                production_verifier_used and
                summary["verifier_invocation_count"] > 0),
            "synthetic_test_evaluator_selected": not production_verifier_used,
            "context_consumed_by_verifier": False,
            "proposal_origin_consumed_by_verifier": False,
            "category_equivalence_classes_computed": False,
            "novelty_computed": False,
            "admission_computed": False,
            "authority_boundaries": copy.deepcopy(_FALSE_AUTHORITIES),
        }
        result = {
            "schema": EVALUATION_SCHEMA,
            "evaluation_id": content_id(
                EVALUATION_PREFIX, _EVALUATION_TAG, body),
            "body": body,
        }
        return validate_evaluation(result)

    test_token = object()

    def evaluate_candidate_batch(
            plan, candidates, *, root, context=None, environment=None,
            _test_evaluator=None, _test_token=None):
        exact_plan = validate_plan(plan, context=context)
        if not isinstance(candidates, (list, tuple)):
            raise rejected("proposal batch is not an ordered sequence")
        budget = exact_plan["body"]["submission_budget"]
        if len(candidates) > budget["max_proposals"]:
            raise rejected("proposal batch exceeds its item budget")
        test_mode = _test_evaluator is not None
        if test_mode != (_test_token is test_token):
            raise rejected("proposal experiment synthetic evaluator is private")
        executor = _test_evaluator if test_mode else execute_closed
        task = exact_plan["body"]["task"]
        total_payload_bytes = 0
        cached = {}
        rows = []
        implementation_ids = set()
        route_profiles = set()
        artifacts = {
            exact_plan["plan_id"]: canonical_bytes(exact_plan)}
        for ordinal, proposed in enumerate(candidates, 1):
            base = {
                "ordinal": ordinal,
                "candidate_record_id": None,
                "payload_sha256": None,
                "payload_byte_count": None,
                "disposition": "INVALID_OR_OFF_TASK",
                "verifier_outcome": None,
                "verification_evidence": None,
                "presentation_stratum": None,
            }
            try:
                candidate = validate_candidate(_copy_exact(proposed), root=root)
                body = candidate["body"]
                requested = body["requested_claim"]
                payload = body["payload"]
                if (
                        body["origin"]["coordinate_lane"] !=
                            task["coordinate_lane"] or
                        body["origin"]["producer_kind"] !=
                            task["producer_kind"] or
                        body["origin"]["producer_ruleset"] !=
                            task["producer_ruleset"] or
                        payload["kind"] != "claimed_exact_presentation" or
                        payload["payload_schema"] != DBS.SPEC_V3 or
                        requested["presentation_profile"] !=
                            task["presentation_profile"] or
                        requested["blocking_profile"] !=
                            task["blocking_profile"] or
                        requested["blocking_claims"] !=
                            task["blocking_claims"]):
                    raise rejected("candidate is outside the fixed task")
                path = payload_path(root, payload["file"])
                with open_file(path, "rb") as handle:
                    raw = handle.read()
                total_payload_bytes += len(raw)
                if total_payload_bytes > budget["max_total_payload_bytes"]:
                    raise TheoryProposalMethodBudgetExceeded(
                        "proposal batch exceeds its payload budget")
                spec = loads_exact_json(raw.decode("utf-8"))
                validate_spec(spec)
                base.update({
                    "candidate_record_id": candidate["candidate_record_id"],
                    "payload_sha256": sha256(raw).hexdigest(),
                    "payload_byte_count": len(raw),
                    "presentation_stratum": spec_stratum(spec),
                })
                cache_key = (task["blocking_profile"], base["payload_sha256"])
                if cache_key in cached:
                    prior = cached[cache_key]
                    base.update({
                        "disposition": "DUPLICATE_REUSED",
                        "verifier_outcome": prior["verifier_outcome"],
                        "verification_evidence": copy.deepcopy(
                            prior["verification_evidence"]),
                    })
                    rows.append(base)
                    continue
                subject = artifact_reference(
                    "theory-proposal-subject-sha256-" + base["payload_sha256"],
                    _PROFILES[task["blocking_profile"]], raw)
                try:
                    execution = executor(
                        subject, raw, task["blocking_profile"],
                        environment=environment)
                except unavailable_type:
                    base["disposition"] = "OPERATIONAL_UNAVAILABLE"
                    rows.append(base)
                    continue
                receipt = execution.receipt
                if not test_mode:
                    validate_receipt(receipt)
                    implementation_ids.add(
                        receipt["body"]["implementation"]["artifact_id"])
                    route_profiles.add(
                        receipt["body"]["verification_route_profile"])
                receipt_raw = canonical_bytes(receipt)
                receipt_ref = artifact_reference(
                    receipt.get("receipt_id", (
                        "synthetic-theory-proposal-receipt-sha256-" +
                        sha256(receipt_raw).hexdigest())),
                    receipt.get("schema", "synthetic-verification@v1"),
                    receipt_raw)
                outcome = receipt["body"]["outcome"]
                if outcome not in receipt_outcomes:
                    raise rejected("exact verifier returned an unknown outcome")
                base.update({
                    "disposition": "EXACT_VERIFIER_RETURNED",
                    "verifier_outcome": outcome,
                    "verification_evidence": receipt_ref,
                })
                cached[cache_key] = copy.deepcopy(base)
                artifacts[receipt_ref["artifact_id"]] = receipt_raw
            except TheoryProposalMethodBudgetExceeded:
                raise
            except object_rejected_type:
                # A fully validated on-task spec reaching a rejected exact
                # executor is a route/implementation defect, not proposer
                # invalidity.  Never improve the method's malformed rate by
                # hiding verifier contract failures in it.
                raise
            except (
                    KeyError, OSError, UnicodeError, TypeError, ValueError,
                    jsonschema.ValidationError):
                # Invalid proposer output is an experimental disposition.  It
                # never becomes a verifier result and does not abort siblings.
                pass
            rows.append(base)
        document = evaluation_document(
            exact_plan, rows, production_verifier_used=not test_mode,
            implementation_ids=implementation_ids,
            route_profiles=route_profiles)
        return ProposalMethodEvaluation(
            document, artifacts, context=context,
            _factory_token=evaluation_factory_token)

    class ProposalMethodEvaluation:
        __slots__ = ("_raw", "_artifacts", "_sealed")

        def __init__(
                self, document, artifacts, *, context=None,
                _factory_token=None):
            if _factory_token is not evaluation_factory_token:
                raise rejected("proposal evaluation lacks its exact factory")
            exact = validate_evaluation(document)
            plan_ref = exact["body"]["plan"]
            references = [plan_ref] + [
                row["verification_evidence"]
                for row in exact["body"]["rows"]
                if row["verification_evidence"] is not None]
            expected_ids = {reference["artifact_id"] for reference in references}
            if set(artifacts) != expected_ids:
                raise rejected(
                    "proposal evaluation artifact inventory is partial or expanded")
            for reference in references:
                try:
                    raw = artifacts[reference["artifact_id"]]
                except KeyError as exc:
                    raise rejected("proposal evaluation artifact is absent") \
                        from exc
                reference_matches(reference, raw, "proposal evaluation artifact")
            plan = loads_exact_json(
                artifacts[plan_ref["artifact_id"]].decode("utf-8"))
            validate_plan(plan, context=context)
            if (
                    exact["body"]["arm"] != plan["body"]["arm"] or
                    exact["body"]["verification_binding"][
                        "blocking_profile"] !=
                            plan["body"]["task"]["blocking_profile"]):
                raise rejected("proposal evaluation differs from its plan")
            object.__setattr__(self, "_raw", canonical_bytes(exact))
            object.__setattr__(self, "_artifacts", dict(artifacts))
            object.__setattr__(self, "_sealed", True)

        def __setattr__(self, _name, _value):
            raise AttributeError("proposal evaluations are immutable")

        def __reduce__(self):
            raise TypeError("proposal evaluations are process-local")

        def __reduce_ex__(self, _protocol):
            raise TypeError("proposal evaluations are process-local")

        @property
        def document(self):
            return validate_evaluation(loads_exact_json(
                self._raw.decode("utf-8")))

        @property
        def artifact_ids(self):
            return tuple(sorted(self._artifacts))

        def artifact_bytes(self, artifact_id):
            try:
                return self._artifacts[artifact_id]
            except KeyError as exc:
                raise rejected("artifact is outside proposal evaluation") \
                    from exc

    evaluation_factory_token = object()

    def validate_comparison(document):
        require_callpoints()
        exact = copy_exact(document)
        schema_validate(exact, COMPARISON_SCHEMA)
        body = exact["body"]
        if (
                exact["comparison_id"] != content_id(
                    COMPARISON_PREFIX, _COMPARISON_TAG, body) or
                body["authority"] != _AUTHORITY or
                body["authority_boundaries"] != _FALSE_AUTHORITIES or
                body["category_equivalence_classes_compared"] is not False or
                body["permanent_proposer_role_decided"] is not False or
                body["equal_inference_and_tool_budget_observed"] is not False or
                not isinstance(
                    body["same_production_verifier_binding_observed"], bool)):
            raise rejected("proposal comparison crossed its fixed boundary")
        for field in ("context_free_evaluation", "literature_evaluation"):
            validate_artifact_reference(body[field])
            if body[field]["artifact_schema"] != EVALUATION_SCHEMA:
                raise rejected("proposal comparison evaluation profile changed")
        return exact

    def compare_evaluations(control, informed):
        if (
                type(control) is not ProposalMethodEvaluation or
                type(informed) is not ProposalMethodEvaluation):
            raise rejected("proposal comparison requires exact evaluations")
        left = control.document
        right = informed.document
        if (
                left["body"]["arm"] != "context_free" or
                right["body"]["arm"] != "literature_informed" or
                left["body"]["production_exact_verifier_route_selected"] is not
                    right["body"]["production_exact_verifier_route_selected"]):
            raise rejected("proposal comparison arms are reversed or absent")
        left_plan_raw = control.artifact_bytes(
            left["body"]["plan"]["artifact_id"])
        right_plan_raw = informed.artifact_bytes(
            right["body"]["plan"]["artifact_id"])
        left_plan = loads_exact_json(left_plan_raw.decode("utf-8"))
        right_plan = loads_exact_json(right_plan_raw.decode("utf-8"))
        # Context bytes are unavailable by design here; pair compatibility is
        # the exact equality of every non-arm/non-context plan field.
        left_body = copy.deepcopy(left_plan["body"])
        right_body = copy.deepcopy(right_plan["body"])
        left_body.pop("arm")
        right_body.pop("arm")
        left_body.pop("context")
        right_body.pop("context")
        left_body.pop("prompt_binding")
        right_body.pop("prompt_binding")
        if left_body != right_body:
            raise rejected("proposal comparison plans are not paired")
        left_binding = left["body"]["verification_binding"]
        right_binding = right["body"]["verification_binding"]
        if (
                left["body"]["production_exact_verifier_route_selected"] and
                left_binding != right_binding):
            raise rejected("production proposal arms used different verifiers")
        left_verified = {
            row["payload_sha256"] for row in left["body"]["rows"]
            if row["verifier_outcome"] == "PROVED"}
        right_verified = {
            row["payload_sha256"] for row in right["body"]["rows"]
            if row["verifier_outcome"] == "PROVED"}
        metrics = {}
        for key in (
                "exact_verified_count",
                "distinct_exact_verified_payload_count",
                "invalid_count", "duplicate_count",
                "operational_failure_count", "verifier_invocation_count"):
            metrics[key + "_delta_literature_minus_control"] = (
                right["body"]["summary"][key] -
                left["body"]["summary"][key])
        body = {
            "authority": _AUTHORITY,
            "context_free_evaluation": make_reference(
                left, "evaluation_id", EVALUATION_SCHEMA),
            "literature_evaluation": make_reference(
                right, "evaluation_id", EVALUATION_SCHEMA),
            "metric_deltas": metrics,
            "verified_payload_overlap_count": len(left_verified & right_verified),
            "context_free_only_verified_payload_count": len(
                left_verified - right_verified),
            "literature_only_verified_payload_count": len(
                right_verified - left_verified),
            "same_task_and_submission_budget": True,
            "same_exact_verifier_route_required": True,
            "same_production_verifier_binding_observed": (
                left["body"]["production_exact_verifier_invocation_observed"] and
                right["body"]["production_exact_verifier_invocation_observed"] and
                bool(left_binding[
                    "production_receipt_implementation_ids"])),
            "context_is_only_planned_arm_difference": True,
            "equal_inference_and_tool_budget_observed": False,
            "category_equivalence_classes_compared": False,
            "permanent_proposer_role_decided": False,
            "authority_boundaries": copy.deepcopy(_FALSE_AUTHORITIES),
        }
        document = {
            "schema": COMPARISON_SCHEMA,
            "comparison_id": content_id(
                COMPARISON_PREFIX, _COMPARISON_TAG, body),
            "body": body,
        }
        return validate_comparison(document)

    return {
        "build_plan": build_plan,
        "build_paired_plans": paired_plans,
        "validate_plan": validate_plan,
        "render_action_prompt": render_action_prompt,
        "evaluate_candidate_batch": evaluate_candidate_batch,
        "validate_evaluation": validate_evaluation,
        "compare_evaluations": compare_evaluations,
        "validate_comparison": validate_comparison,
        "ProposalMethodEvaluation": ProposalMethodEvaluation,
        "test_token": test_token,
    }


_API = _build_public_api()
build_plan = _API["build_plan"]
build_paired_plans = _API["build_paired_plans"]
validate_plan = _API["validate_plan"]
render_action_prompt = _API["render_action_prompt"]
evaluate_candidate_batch = _API["evaluate_candidate_batch"]
validate_evaluation = _API["validate_evaluation"]
compare_evaluations = _API["compare_evaluations"]
validate_comparison = _API["validate_comparison"]
ProposalMethodEvaluation = _API["ProposalMethodEvaluation"]
_SYNTHETIC_TEST_TOKEN = _API["test_token"]
