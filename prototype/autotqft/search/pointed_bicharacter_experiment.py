#!/usr/bin/env python3
"""Matched proposal-method calibration inside one frozen symmetry stratum.

Both arms submit the same typed V4 bicharacter parameters to the same
deterministic complete-N/F/R constructor, ordinary closed-object verifier, and
scalar SP2 identity kernel.  Producer method is retained as proposal origin
only; it never changes construction, verification, or identity semantics.

This module owns only matched plans, exact slot accounting, and method
comparison.  Execution and retention belong to the public finite-symmetry
bridge; keeping verifier or identity calls here would create a second
scientific path.  C6/C7 assurance, novelty, admission, release, writer,
product, and any permanent LLM allocation remain outside this calibration.
"""

from __future__ import annotations

import hashlib
from types import MappingProxyType

from autotqft.evidence import exact_json as CI
from autotqft.evidence import reference as REFERENCE
from . import pointed_bicharacter as CONSTRUCTOR


PLAN_SCHEMA = (
    "symmetry-pointed-bicharacter-proposal-method-plan@v1-candidate")
EVALUATION_SCHEMA = (
    "symmetry-pointed-bicharacter-proposal-method-evaluation@v1-candidate")
COMPARISON_SCHEMA = (
    "symmetry-pointed-bicharacter-proposal-method-comparison@v1-candidate")
_PLAN_PREFIX = "symmetry-pointed-bicharacter-method-plan-sha256-"
_EVALUATION_PREFIX = (
    "symmetry-pointed-bicharacter-method-evaluation-sha256-")
_COMPARISON_PREFIX = (
    "symmetry-pointed-bicharacter-method-comparison-sha256-")
_DOMAIN = b"autoTQFT\0symmetry-pointed-bicharacter-method@v1\0"
_AUTHORITY = (
    "matched_symmetry_proposal_method_observation_no_scientific_or_lifecycle_"
    "authority")
_ARMS = ("deterministic_control", "llm_guided")
_PRODUCERS = {
    "deterministic_control": frozenset({
        "deterministic_enumerator", "deterministic_constructor"}),
    "llm_guided": frozenset({"main_agent", "untrusted_worker"}),
}
_FALSE_AUTHORITIES = MappingProxyType({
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
})
_TERMINAL_DISPOSITION = "TERMINAL_COMPLETE_VERIFIED_IDENTITY"
_EXACT_REJECTION_DISPOSITIONS = frozenset({
    "PARAMETER_REJECTED", "EXACT_VERIFIER_REJECTED"})
_UNRESOLVED_DISPOSITIONS = frozenset({
    "VERIFIER_NORMAL_RETURN_UNRESOLVED", "OPERATIONAL_UNRESOLVED",
    "IDENTITY_DISAGREEMENT_UNRESOLVED"})
_CLOSED_OBJECT_OUTCOMES = frozenset({
    "PROVED", "DISPROVED", "INPUT_INVALID", "INPUT_INCOMPLETE",
    "UNRESOLVED", "UNSUPPORTED", "IMPLEMENTATION_FAILURE",
})
_NORMAL_UNRESOLVED_OUTCOMES = frozenset({
    "UNRESOLVED", "UNSUPPORTED", "IMPLEMENTATION_FAILURE",
})
_ROW_FIELDS = frozenset({
    "ordinal", "submitted_bytes_sha256", "candidate_record_id",
    "parameter_id", "matrix_code", "proposal_artifact_id",
    "ordinary_verifier_receipt_id", "ordinary_verifier_outcome",
    "braided_category_identity_id", "disposition",
    "complete_exact_nfr_materialized", "terminal_success", "resources",
})
_RESOURCE_FIELDS = frozenset({
    "elapsed_ns", "process_tree_cpu_ns", "self_peak_rss_platform_units",
    "children_peak_rss_platform_units", "peak_rss_unit",
    "proposal_constructor_invocations", "ordinary_verifier_invocations",
    "logical_validity_replay_invocations", "identity_kernel_invocations",
    "solver_invocations",
})


class PointedBicharacterMethodExperimentRejected(ValueError):
    """A matched plan, slot observation, or comparison changed."""


def _reject(message):
    raise PointedBicharacterMethodExperimentRejected(message)


def _copy_exact(value):
    try:
        return CI.loads_exact_json(CI.canonical_bytes(value).decode("utf-8"))
    except (TypeError, UnicodeError, ValueError) as exc:
        raise PointedBicharacterMethodExperimentRejected(
            "symmetry method value is not exact JSON") from exc


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _content_id(prefix, kind, body):
    return prefix + _sha256(
        _DOMAIN + kind.encode("ascii") + b"\0" + CI.canonical_bytes(body))


def document_reference(document, id_field, schema):
    raw = CI.canonical_bytes(document)
    return REFERENCE.build(
        document[id_field], schema, raw)


def _plan_body(
        experiment_key, arm, producer_kind, producer_ruleset,
        proposal_slots):
    if (
            type(experiment_key) is not str or not experiment_key or
            len(experiment_key) > 100 or
            type(arm) is not str or
            arm not in _ARMS or
            type(producer_kind) is not str or
            producer_kind not in _PRODUCERS[arm] or
            type(producer_ruleset) is not str or not producer_ruleset or
            len(producer_ruleset) > 200 or
            type(proposal_slots) is not int or not 1 <= proposal_slots <= 8):
        _reject("symmetry method plan arguments are invalid")
    stratum = CONSTRUCTOR.stratum_document()
    return {
        "authority": _AUTHORITY,
        "activation": "bounded-source-blind-proposal-method-calibration",
        "experiment_key": experiment_key,
        "arm": arm,
        "proposal_method": {
            "producer_kind": producer_kind,
            "producer_ruleset": producer_ruleset,
        },
        "mathematical_task": {
            "coordinate_lane": "symmetry_coordinate",
            "representation": "constructor_parameter",
            "parameter_schema": CONSTRUCTOR.PARAMETER_SCHEMA,
            "stratum": document_reference(
                stratum, "stratum_id", CONSTRUCTOR.STRATUM_SCHEMA),
            "constructor_route": CONSTRUCTOR.CONSTRUCTOR_ROUTE,
            "constructor_output": "complete-exact-nfr-presentation@v1",
            "blocking_profile": "braided_fusion_category",
            "blocking_claims": ["object_existence"],
        },
        "budget": {
            "proposal_slots": proposal_slots,
            "feedback_round_count": 0,
            "proposal_slots_reported_separately_from_verification_resources":
                True,
        },
        "source_firewall": {
            "external_database_rows_available_to_proposer": False,
            "prior_product_catalogue_available_to_proposer": False,
            "post_freeze_comparison_answers_available_to_proposer": False,
            "proposal_origin_consumed_by_constructor": False,
            "proposal_origin_consumed_by_verifier": False,
            "proposal_origin_consumed_by_identity_kernel": False,
        },
        "success_contract": {
            "complete_exact_nfr_required": True,
            "ordinary_verifier_outcome_required": "PROVED",
            "second_logical_validity_replay_required": True,
            "complete_scalar_braided_orbit_identity_required": True,
            "distinct_yield_key": "spine-canonical-key@v3-R",
            "schema_valid_or_n_only_is_success": False,
            "c6_or_c7_assurance_computed": False,
            "novelty_computed": False,
        },
        "equal_hidden_inference_compute_attested": False,
        "permanent_llm_share_selected": False,
        "scientific_verdict": "NONE",
        "authorities": dict(_FALSE_AUTHORITIES),
    }


def build_plan(
        experiment_key, arm, *, producer_kind, producer_ruleset,
        proposal_slots=4):
    body = _plan_body(
        experiment_key, arm, producer_kind, producer_ruleset, proposal_slots)
    document = {
        "schema": PLAN_SCHEMA,
        "plan_id": _content_id(_PLAN_PREFIX, "PLAN", body),
        "body": body,
    }
    return validate_plan(document)


def build_paired_plans(
        experiment_key, *, deterministic_ruleset, llm_ruleset,
        llm_producer_kind="main_agent", proposal_slots=4):
    control = build_plan(
        experiment_key, "deterministic_control",
        producer_kind="deterministic_enumerator",
        producer_ruleset=deterministic_ruleset,
        proposal_slots=proposal_slots)
    guided = build_plan(
        experiment_key, "llm_guided",
        producer_kind=llm_producer_kind,
        producer_ruleset=llm_ruleset,
        proposal_slots=proposal_slots)
    validate_plan_pair(control, guided)
    return control, guided


def validate_plan(document):
    exact = _copy_exact(document)
    if (
            type(exact) is not dict or
            set(exact) != {"schema", "plan_id", "body"} or
            exact.get("schema") != PLAN_SCHEMA or
            exact["plan_id"] != _content_id(
                _PLAN_PREFIX, "PLAN", exact["body"])):
        _reject("symmetry method plan identity changed")
    body = exact["body"]
    try:
        expected = _plan_body(
            body["experiment_key"], body["arm"],
            body["proposal_method"]["producer_kind"],
            body["proposal_method"]["producer_ruleset"],
            body["budget"]["proposal_slots"])
    except (KeyError, TypeError, ValueError) as exc:
        if isinstance(exc, PointedBicharacterMethodExperimentRejected):
            raise
        raise PointedBicharacterMethodExperimentRejected(
            "symmetry method plan is malformed") from exc
    if body != expected:
        _reject("symmetry method plan semantics changed")
    return exact


def validate_plan_pair(control, guided):
    left = validate_plan(control)
    right = validate_plan(guided)
    if (
            left["body"]["arm"] != "deterministic_control" or
            right["body"]["arm"] != "llm_guided"):
        _reject("symmetry method plan pair has the wrong arms")
    ignored = {"arm", "proposal_method"}
    left_matched = {
        key: value for key, value in left["body"].items()
        if key not in ignored}
    right_matched = {
        key: value for key, value in right["body"].items()
        if key not in ignored}
    if left_matched != right_matched:
        _reject("symmetry method arms changed more than proposal method")
    return left, right


def _is_digest(value):
    return (
        type(value) is str and len(value) == 64 and
        all(character in "0123456789abcdef" for character in value))


def _optional_id(value):
    return value is None or (
        type(value) is str and 0 < len(value) <= 500)


def _validate_reference(reference, schema, label):
    try:
        REFERENCE.validate(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise PointedBicharacterMethodExperimentRejected(
            label + " is not a strict path-free artifact reference") from exc
    if reference["artifact_schema"] != schema:
        _reject(label + " changed artifact schema")


def _validate_rows(rows, expected_slots=None, *, allowed_matrix_codes=None):
    exact_rows = _copy_exact(rows)
    if (
            type(exact_rows) is not list or not exact_rows or
            len(exact_rows) > 8 or
            (expected_slots is not None and len(exact_rows) != expected_slots) or
            [row.get("ordinal") for row in exact_rows
             if type(row) is dict] != list(range(1, len(exact_rows) + 1))):
        _reject("symmetry method evaluation lost proposal slots")
    allowed_dispositions = {
        _TERMINAL_DISPOSITION, *_EXACT_REJECTION_DISPOSITIONS,
        *_UNRESOLVED_DISPOSITIONS}
    if allowed_matrix_codes is None:
        allowed_matrix_codes = {
            point["matrix_code"] for point in
            CONSTRUCTOR.stratum_document()["body"]["parameter_points"]}
    else:
        try:
            allowed_matrix_codes = frozenset(allowed_matrix_codes)
        except TypeError as exc:
            raise PointedBicharacterMethodExperimentRejected(
                "finite-symmetry matrix-code denominator is invalid") from exc
        if (
                not allowed_matrix_codes or
                any(type(code) is not str or not code
                    for code in allowed_matrix_codes)):
            _reject("finite-symmetry matrix-code denominator is invalid")
    invocation_fields = (
        "proposal_constructor_invocations",
        "ordinary_verifier_invocations",
        "logical_validity_replay_invocations",
        "identity_kernel_invocations",
    )
    for row in exact_rows:
        if type(row) is not dict or set(row) != _ROW_FIELDS:
            _reject("symmetry method slot fields changed")
        if type(row["ordinal"]) is not int:
            _reject("symmetry method slot ordinal changed")
        digest = row["submitted_bytes_sha256"]
        if digest is not None and not _is_digest(digest):
            _reject("symmetry method submitted-byte digest changed")
        for field in (
                "candidate_record_id", "parameter_id",
                "proposal_artifact_id", "ordinary_verifier_receipt_id"):
            if not _optional_id(row[field]):
                _reject("symmetry method slot identity changed at " + field)
        metadata_present = [
            type(row[field]) is str for field in
            ("candidate_record_id", "parameter_id", "matrix_code")]
        if any(metadata_present) != all(metadata_present):
            _reject("symmetry method parameter metadata became partial")
        if row["matrix_code"] is not None and (
                type(row["matrix_code"]) is not str or
                row["matrix_code"] not in allowed_matrix_codes):
            _reject("symmetry method row left the frozen matrix stratum")
        if (
                type(row["complete_exact_nfr_materialized"]) is not bool or
                type(row["terminal_success"]) is not bool or
                type(row["disposition"]) is not str or
                row["disposition"] not in allowed_dispositions):
            _reject("symmetry method slot state changed")
        resources = row["resources"]
        if type(resources) is not dict or set(resources) != _RESOURCE_FIELDS:
            _reject("symmetry method slot resource fields changed")
        for field in (
                "elapsed_ns", "process_tree_cpu_ns",
                "self_peak_rss_platform_units",
                "children_peak_rss_platform_units"):
            value = resources[field]
            if type(value) is not int or value < 0:
                _reject("symmetry method resource count changed at " + field)
        if resources["peak_rss_unit"] != "platform-native-getrusage":
            _reject("symmetry method peak-RSS unit changed")
        for field in invocation_fields:
            if resources[field] not in (0, 1) or type(resources[field]) is bool:
                _reject("symmetry method invocation count changed at " + field)
        if resources["solver_invocations"] != 0:
            _reject("symmetry method calibration unexpectedly invoked a solver")
        constructor, verifier, logical, identity = (
            resources[field] for field in invocation_fields)
        if not constructor >= verifier >= logical >= identity:
            _reject("symmetry method stage invocation order changed")

        complete = row["complete_exact_nfr_materialized"]
        proposal_present = type(row["proposal_artifact_id"]) is str
        if complete is not proposal_present or (complete and constructor != 1):
            _reject("symmetry method complete-NFR boundary changed")
        if complete and (verifier != 1 or not all(metadata_present)):
            _reject("symmetry method complete NFR did not enter verification")
        receipt_present = type(row["ordinary_verifier_receipt_id"]) is str
        outcome = row["ordinary_verifier_outcome"]
        if receipt_present is not (type(outcome) is str):
            _reject("symmetry method verifier receipt became partial")
        if outcome is not None and (
                type(outcome) is not str or
                outcome not in _CLOSED_OBJECT_OUTCOMES):
            _reject("symmetry method verifier outcome changed")
        if receipt_present and verifier != 1:
            _reject("symmetry method receipt exists without verifier invocation")
        if verifier and not complete:
            _reject("symmetry method verifier ran before complete NFR")
        if logical and not (receipt_present and outcome == "PROVED"):
            _reject("symmetry logical replay ran without ordinary proof")

        disposition = row["disposition"]
        terminal = disposition == _TERMINAL_DISPOSITION
        identity_value = row["braided_category_identity_id"]
        identity_present = (
            type(identity_value) is str and
            identity_value.startswith("SP2-sha256-") and
            _is_digest(identity_value[len("SP2-sha256-"):]))
        if (
                row["terminal_success"] is not terminal or
                identity_present is not terminal or
                (not terminal and identity_value is not None)):
            _reject("symmetry method terminal-success boundary changed")
        if terminal and not (
                complete and receipt_present and outcome == "PROVED" and
                (constructor, verifier, logical, identity) == (1, 1, 1, 1)):
            _reject("symmetry terminal slot did not complete every exact stage")
        if disposition == "PARAMETER_REJECTED" and (
                complete or verifier or logical or identity or receipt_present):
            _reject("symmetry parameter rejection crossed into verification")
        if disposition == "EXACT_VERIFIER_REJECTED" and not (
                complete and receipt_present and verifier == 1 and
                outcome in {"DISPROVED", "INPUT_INVALID", "INPUT_INCOMPLETE"}
                and logical == identity == 0):
            _reject("symmetry exact-verifier rejection boundary changed")
        if disposition == "VERIFIER_NORMAL_RETURN_UNRESOLVED" and not (
                complete and receipt_present and verifier == 1 and
                outcome in _NORMAL_UNRESOLVED_OUTCOMES and
                logical == identity == 0):
            _reject("symmetry normal unresolved boundary changed")
        if disposition == "IDENTITY_DISAGREEMENT_UNRESOLVED" and not (
                complete and receipt_present and outcome == "PROVED" and
                (constructor, verifier, logical) == (1, 1, 1)):
            _reject("symmetry identity-disagreement boundary changed")
        if disposition == "OPERATIONAL_UNRESOLVED" and receipt_present and (
                outcome != "PROVED"):
            _reject("symmetry operational failure followed a normal outcome")
        if verifier == 1 and not receipt_present and disposition != (
                "OPERATIONAL_UNRESOLVED"):
            _reject("symmetry verifier invocation lacks a terminal receipt")
    return exact_rows


def build_evaluation(plan, rows):
    """Build one exact method evaluation from already executed slot rows."""
    exact_plan = validate_plan(plan)
    slots = exact_plan["body"]["budget"]["proposal_slots"]
    exact_rows = _validate_rows(rows, expected_slots=slots)
    terminal_rows = [
        row for row in exact_rows if row["terminal_success"]]
    identities = {
        row["braided_category_identity_id"] for row in terminal_rows}
    exact_rejected = sum(
        row["disposition"] in _EXACT_REJECTION_DISPOSITIONS
        for row in exact_rows)
    unresolved = sum(
        row["disposition"] in _UNRESOLVED_DISPOSITIONS
        for row in exact_rows)
    body = {
        "authority": _AUTHORITY,
        "plan": document_reference(exact_plan, "plan_id", PLAN_SCHEMA),
        "arm": exact_plan["body"]["arm"],
        "rows": exact_rows,
        "proposal_accounting": {
            "proposal_slot_count": slots,
            "complete_exact_nfr_materialization_count": sum(
                bool(row["complete_exact_nfr_materialized"])
                for row in exact_rows),
            "terminal_complete_verified_slot_count": len(terminal_rows),
            "distinct_terminal_braided_category_identity_count":
                len(identities),
            "terminal_identity_duplicate_slot_count":
                len(terminal_rows) - len(identities),
            "exact_rejection_count": exact_rejected,
            "unresolved_count": unresolved,
            "terminal_distinct_verified_yield": {
                "numerator": len(identities),
                "denominator": slots,
            },
        },
        "verification_resource_accounting": {
            field: sum(row["resources"][field] for row in exact_rows)
            for field in (
                "elapsed_ns", "process_tree_cpu_ns",
                "proposal_constructor_invocations",
                "ordinary_verifier_invocations",
                "logical_validity_replay_invocations",
                "identity_kernel_invocations", "solver_invocations")
        },
        "proposal_slots_separate_from_verification_resources": True,
        "all_submitted_slots_retained_in_denominator": True,
        "schema_valid_or_n_only_counted_as_success": False,
        "category_equivalence_identity_computed_per_terminal_slot": True,
        "global_solution_family_quotient_computed": False,
        "c6_or_c7_assurance_computed": False,
        "novelty_computed": False,
        "scientific_verdict": "NONE",
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    document = {
        "schema": EVALUATION_SCHEMA,
        "evaluation_id": _content_id(
            _EVALUATION_PREFIX, "EVALUATION", body),
        "body": body,
    }
    return validate_evaluation(document)


def validate_evaluation(document):
    exact = _copy_exact(document)
    body = exact.get("body") if type(exact) is dict else None
    if (
            type(exact) is not dict or
            set(exact) != {"schema", "evaluation_id", "body"} or
            exact.get("schema") != EVALUATION_SCHEMA or
            type(body) is not dict or
            exact["evaluation_id"] != _content_id(
                _EVALUATION_PREFIX, "EVALUATION", body) or
            body.get("authority") != _AUTHORITY or
            body.get("authorities") != dict(_FALSE_AUTHORITIES)):
        _reject("symmetry method evaluation identity or authority changed")
    expected_body_fields = {
        "authority", "plan", "arm", "rows", "proposal_accounting",
        "verification_resource_accounting",
        "proposal_slots_separate_from_verification_resources",
        "all_submitted_slots_retained_in_denominator",
        "schema_valid_or_n_only_counted_as_success",
        "category_equivalence_identity_computed_per_terminal_slot",
        "global_solution_family_quotient_computed",
        "c6_or_c7_assurance_computed", "novelty_computed",
        "scientific_verdict", "authorities",
    }
    if set(body) != expected_body_fields or body.get("arm") not in _ARMS:
        _reject("symmetry method evaluation fields changed")
    rows = _validate_rows(body.get("rows"))
    plan_reference = body.get("plan")
    _validate_reference(
        plan_reference, PLAN_SCHEMA, "symmetry method evaluation plan")
    for field in (
            "proposal_slots_separate_from_verification_resources",
            "all_submitted_slots_retained_in_denominator",
            "category_equivalence_identity_computed_per_terminal_slot"):
        if body[field] is not True:
            _reject("symmetry method evaluation crossed its accounting boundary")
    for field in (
            "schema_valid_or_n_only_counted_as_success",
            "global_solution_family_quotient_computed",
            "c6_or_c7_assurance_computed", "novelty_computed"):
        if body[field] is not False:
            _reject("symmetry method evaluation crossed its scientific scope")
    if body["scientific_verdict"] != "NONE":
        _reject("symmetry method evaluation acquired a scientific verdict")
    # Recompute every count without requiring the plan bytes.  The plan-bound
    # slot denominator is exactly the retained row count at this boundary.
    terminal = [row for row in rows if row.get("terminal_success") is True]
    identities = {
        row.get("braided_category_identity_id") for row in terminal}
    expected = {
        "proposal_slot_count": len(rows),
        "complete_exact_nfr_materialization_count": sum(
            bool(row.get("complete_exact_nfr_materialized")) for row in rows),
        "terminal_complete_verified_slot_count": len(terminal),
        "distinct_terminal_braided_category_identity_count": len(identities),
        "terminal_identity_duplicate_slot_count": len(terminal) - len(identities),
        "exact_rejection_count": sum(
            row.get("disposition") in _EXACT_REJECTION_DISPOSITIONS
            for row in rows),
        "unresolved_count": sum(
            row.get("disposition") in _UNRESOLVED_DISPOSITIONS for row in rows),
        "terminal_distinct_verified_yield": {
            "numerator": len(identities), "denominator": len(rows)},
    }
    if body.get("proposal_accounting") != expected:
        _reject("symmetry method evaluation accounting changed")
    expected_resources = {
        field: sum(row["resources"][field] for row in rows)
        for field in (
            "elapsed_ns", "process_tree_cpu_ns",
            "proposal_constructor_invocations",
            "ordinary_verifier_invocations",
            "logical_validity_replay_invocations",
            "identity_kernel_invocations", "solver_invocations")}
    if body.get("verification_resource_accounting") != expected_resources:
        _reject("symmetry method verification-resource accounting changed")
    return exact


def compare_evaluations(
        control, guided, *, control_plan, guided_plan):
    left_plan, right_plan = validate_plan_pair(control_plan, guided_plan)
    left = validate_evaluation(control)
    right = validate_evaluation(guided)
    if (
            left["body"]["arm"] != "deterministic_control" or
            right["body"]["arm"] != "llm_guided" or
            left["body"]["plan"] != document_reference(
                left_plan, "plan_id", PLAN_SCHEMA) or
            right["body"]["plan"] != document_reference(
                right_plan, "plan_id", PLAN_SCHEMA)):
        _reject("symmetry method comparison crossed its plans")
    expected_slots = left_plan["body"]["budget"]["proposal_slots"]
    if (
            left["body"]["proposal_accounting"]["proposal_slot_count"] !=
                expected_slots or
            right["body"]["proposal_accounting"]["proposal_slot_count"] !=
                expected_slots):
        _reject("symmetry method comparison changed its matched denominator")
    left_ids = {
        row["braided_category_identity_id"] for row in left["body"]["rows"]
        if row["terminal_success"]}
    right_ids = {
        row["braided_category_identity_id"] for row in right["body"]["rows"]
        if row["terminal_success"]}
    body = {
        "authority": _AUTHORITY,
        "deterministic_evaluation": document_reference(
            left, "evaluation_id", EVALUATION_SCHEMA),
        "llm_guided_evaluation": document_reference(
            right, "evaluation_id", EVALUATION_SCHEMA),
        "proposal_slot_count_per_arm": left["body"][
            "proposal_accounting"]["proposal_slot_count"],
        "deterministic_terminal_slot_count": left["body"][
            "proposal_accounting"]["terminal_complete_verified_slot_count"],
        "llm_guided_terminal_slot_count": right["body"][
            "proposal_accounting"]["terminal_complete_verified_slot_count"],
        "deterministic_distinct_identity_count": len(left_ids),
        "llm_guided_distinct_identity_count": len(right_ids),
        "terminal_identity_overlap_count": len(left_ids & right_ids),
        "deterministic_only_terminal_identity_count": len(left_ids - right_ids),
        "llm_guided_only_terminal_identity_count": len(right_ids - left_ids),
        "proposal_slots_reported_separately_from_verification_resources": True,
        "equal_hidden_inference_compute_attested": False,
        "global_equivalence_quotient_computed": False,
        "novelty_computed": False,
        "permanent_llm_share_selected": False,
        "permanent_proposer_role_selected": False,
        "scientific_verdict": "NONE",
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    document = {
        "schema": COMPARISON_SCHEMA,
        "comparison_id": _content_id(
            _COMPARISON_PREFIX, "COMPARISON", body),
        "body": body,
    }
    return validate_comparison(document)


def validate_comparison(document):
    exact = _copy_exact(document)
    body = exact.get("body") if isinstance(exact, dict) else None
    expected_fields = {
        "authority", "deterministic_evaluation", "llm_guided_evaluation",
        "proposal_slot_count_per_arm", "deterministic_terminal_slot_count",
        "llm_guided_terminal_slot_count",
        "deterministic_distinct_identity_count",
        "llm_guided_distinct_identity_count",
        "terminal_identity_overlap_count",
        "deterministic_only_terminal_identity_count",
        "llm_guided_only_terminal_identity_count",
        "proposal_slots_reported_separately_from_verification_resources",
        "equal_hidden_inference_compute_attested",
        "global_equivalence_quotient_computed", "novelty_computed",
        "permanent_llm_share_selected", "permanent_proposer_role_selected",
        "scientific_verdict", "authorities",
    }
    if (
            type(exact) is not dict or
            set(exact) != {"schema", "comparison_id", "body"} or
            exact.get("schema") != COMPARISON_SCHEMA or
            type(body) is not dict or
            exact["comparison_id"] != _content_id(
                _COMPARISON_PREFIX, "COMPARISON", body) or
            body.get("authority") != _AUTHORITY or
            body.get("authorities") != dict(_FALSE_AUTHORITIES) or
            set(body) != expected_fields):
        _reject("symmetry method comparison identity or authority changed")
    for field, schema in (
            ("deterministic_evaluation", EVALUATION_SCHEMA),
            ("llm_guided_evaluation", EVALUATION_SCHEMA)):
        reference = body.get(field)
        _validate_reference(
            reference, schema,
            "symmetry method comparison " + field)
    if body["deterministic_evaluation"]["artifact_id"] == body[
            "llm_guided_evaluation"]["artifact_id"]:
        _reject("symmetry method comparison collapsed its two arms")
    count_fields = (
        "proposal_slot_count_per_arm", "deterministic_terminal_slot_count",
        "llm_guided_terminal_slot_count",
        "deterministic_distinct_identity_count",
        "llm_guided_distinct_identity_count",
        "terminal_identity_overlap_count",
        "deterministic_only_terminal_identity_count",
        "llm_guided_only_terminal_identity_count",
    )
    if any(type(body[field]) is not int or body[field] < 0
           for field in count_fields):
        _reject("symmetry method comparison count changed")
    slots = body["proposal_slot_count_per_arm"]
    deterministic_terminal = body["deterministic_terminal_slot_count"]
    guided_terminal = body["llm_guided_terminal_slot_count"]
    deterministic_distinct = body[
        "deterministic_distinct_identity_count"]
    guided_distinct = body["llm_guided_distinct_identity_count"]
    overlap = body["terminal_identity_overlap_count"]
    if (
            not 1 <= slots <= 8 or
            not 0 <= deterministic_distinct <= deterministic_terminal <= slots or
            not 0 <= guided_distinct <= guided_terminal <= slots or
            not 0 <= overlap <= min(
                deterministic_distinct, guided_distinct) or
            body["deterministic_only_terminal_identity_count"] !=
                deterministic_distinct - overlap or
            body["llm_guided_only_terminal_identity_count"] !=
                guided_distinct - overlap):
        _reject("symmetry method comparison arithmetic changed")
    if body[
            "proposal_slots_reported_separately_from_verification_resources"] \
            is not True:
        _reject("symmetry method comparison merged proposal and verify budgets")
    for field in (
            "equal_hidden_inference_compute_attested",
            "global_equivalence_quotient_computed", "novelty_computed",
            "permanent_llm_share_selected", "permanent_proposer_role_selected"):
        if body[field] is not False:
            _reject("symmetry method comparison crossed its scientific scope")
    if body["scientific_verdict"] != "NONE":
        _reject("symmetry method comparison acquired a scientific verdict")
    return exact
