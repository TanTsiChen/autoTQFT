#!/usr/bin/env python3
"""Focused controls for the bounded theory-proposal method experiment."""

import copy
import os
import tempfile

import canonical_identity as CI
import literature_proposal_context as LITERATURE
import theory_candidate as CANDIDATE
import theory_proposal_method_experiment as EXPERIMENT


HERE = os.path.dirname(os.path.abspath(__file__))
CONTEXT_PATH = os.path.join(
    HERE, "literature", "initial_theory_proposal_context_v1.json")
FIXTURE = os.path.join(
    HERE, "fixtures", "scalar_refinement_z3_parent.spec.json")


def _reject(action, label, errors=(ValueError, RuntimeError, TypeError)):
    try:
        action()
    except errors:
        return
    raise AssertionError("proposal experiment accepted " + label)


def _write_candidate(root, name, *, cat, producer="main_agent"):
    spec = CI.loads_exact_json(open(FIXTURE, encoding="utf-8").read())
    spec["cat"] = cat
    relative = "payloads/" + name + ".json"
    path = os.path.join(root, relative)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as handle:
        handle.write(CI.canonical_bytes(spec))
    return CANDIDATE.build_envelope(
        root, relative, "claimed_exact_presentation", "application/json",
        "spec@v3", "symmetry_coordinate", producer,
        "bounded-theory-proposal-method-focused@v1", "scalar@v1",
        "braided_fusion_category", ["object_existence"])


class _FakeExecution:
    def __init__(self, outcome, subject_id):
        body = {"outcome": outcome}
        raw = CI.canonical_bytes([outcome, subject_id])
        self.receipt = {
            "schema": "synthetic-theory-proposal-verification@v1",
            "receipt_id": "synthetic-theory-proposal-receipt-sha256-" +
                EXPERIMENT._sha256(raw),
            "body": body,
        }


def main():
    context, _context_raw = LITERATURE.load_context(CONTEXT_PATH)
    control_plan, literature_plan = EXPERIMENT.build_paired_plans(
        "a1-direct-exact-calibration",
        coordinate_lane="symmetry_coordinate",
        producer_kind="main_agent",
        producer_ruleset="bounded-theory-proposal-method-focused@v1",
        presentation_profile="scalar@v1",
        blocking_profile="braided_fusion_category",
        blocking_claims=["object_existence"],
        max_proposals=4,
        max_total_payload_bytes=200000,
        context=context)
    EXPERIMENT.validate_plan(control_plan)
    EXPERIMENT.validate_plan(literature_plan, context=context)
    control_prompt = EXPERIMENT.render_action_prompt(control_plan)
    literature_prompt = EXPERIMENT.render_action_prompt(
        literature_plan, context=context)
    assert "NO LITERATURE PROPOSAL CONTEXT PROVIDED" in control_prompt
    assert "a1-q6j-construction" not in control_prompt
    assert "a1-q6j-construction" in literature_prompt
    assert "Do not claim validity" in control_prompt
    assert control_plan["body"]["task"] == literature_plan["body"]["task"]
    assert control_plan["body"]["submission_budget"] == (
        literature_plan["body"]["submission_budget"])

    with tempfile.TemporaryDirectory(
            prefix="autotqft-proposal-method-") as root:
        first = _write_candidate(root, "first", cat="proposal-control-a")
        second = _write_candidate(root, "second", cat="proposal-control-b")
        third = _write_candidate(root, "third", cat="proposal-control-c")
        fourth = _write_candidate(root, "fourth", cat="proposal-control-d")
        invalid = copy.deepcopy(first)
        invalid["candidate_record_id"] = (
            "theory-candidate-sha256:" + "0" * 64)

        calls = []

        def fake_verifier(subject, raw, profile, *, environment=None):
            assert profile == "braided_fusion_category"
            assert environment == {"SAFE": "retained"}
            calls.append(subject["artifact_id"])
            if b"proposal-control-d" in raw:
                raise EXPERIMENT.OBJECT.ClosedObjectUnavailable(
                    "focused operational unavailability")
            outcome = (
                "DISPROVED" if b"proposal-control-b" in raw else
                "INPUT_INVALID" if b"proposal-control-c" in raw else
                "PROVED")
            return _FakeExecution(outcome, subject["artifact_id"])

        control = EXPERIMENT.evaluate_candidate_batch(
            control_plan, [first, first, invalid], root=root,
            environment={"SAFE": "retained"},
            _test_evaluator=fake_verifier,
            _test_token=EXPERIMENT._SYNTHETIC_TEST_TOKEN)
        left = control.document
        summary = left["body"]["summary"]
        assert summary == {
            "submitted_count": 3,
            "schema_valid_on_task_count": 2,
            "unique_valid_payload_count": 1,
            "duplicate_count": 1,
            "verifier_invocation_count": 1,
            "exact_verified_count": 2,
            "distinct_exact_verified_payload_count": 1,
            "disproved_count": 0,
            "invalid_count": 1,
            "operational_failure_count": 0,
            "verifier_outcome_counts": {
                "DISPROVED": 0,
                "IMPLEMENTATION_FAILURE": 0,
                "INPUT_INCOMPLETE": 0,
                "INPUT_INVALID": 0,
                "INTERRUPTED": 0,
                "PROVED": 2,
                "RESOURCE_STOPPED": 0,
                "UNRESOLVED": 0,
                "UNSUPPORTED": 0,
            },
            "verified_yield_per_submission": {
                "numerator": 2, "denominator": 3},
            "verified_yield_per_unique_valid_payload": {
                "numerator": 1, "denominator": 1},
        }
        assert left["body"][
            "production_exact_verifier_route_selected"] is False
        assert left["body"][
            "production_exact_verifier_invocation_observed"] is False
        assert left["body"]["synthetic_test_evaluator_selected"] is True
        assert left["body"]["category_equivalence_classes_computed"] is False
        assert len(calls) == 1
        stratum = left["body"]["verified_presentation_strata"][0]
        assert stratum == {
            "rank": 3,
            "multiplicity_mode": "multiplicity_free",
            "maximum_fusion_multiplicity": 1,
            "maximum_coefficient_polynomial_degree": 2,
            "declared_ring": "Z3",
        }

        informed = EXPERIMENT.evaluate_candidate_batch(
            literature_plan, [first, second, third, fourth], root=root,
            context=context,
            environment={"SAFE": "retained"},
            _test_evaluator=fake_verifier,
            _test_token=EXPERIMENT._SYNTHETIC_TEST_TOKEN)
        right = informed.document
        assert right["body"]["summary"]["exact_verified_count"] == 1
        assert right["body"]["summary"]["disproved_count"] == 1
        assert right["body"]["summary"]["verifier_invocation_count"] == 4
        assert right["body"]["summary"]["operational_failure_count"] == 1
        assert right["body"]["summary"]["verifier_outcome_counts"][
            "INPUT_INVALID"] == 1
        comparison = EXPERIMENT.compare_evaluations(control, informed)
        EXPERIMENT.validate_comparison(comparison)
        assert comparison["body"]["verified_payload_overlap_count"] == 1
        assert comparison["body"][
            "literature_only_verified_payload_count"] == 0
        assert comparison["body"][
            "category_equivalence_classes_compared"] is False
        assert comparison["body"]["permanent_proposer_role_decided"] is False
        assert comparison["body"][
            "same_production_verifier_binding_observed"] is False
        assert comparison["body"][
            "equal_inference_and_tool_budget_observed"] is False

        # The literature sidecar is required only by the informed plan and is
        # never forwarded to the verifier callback.
        _reject(
            lambda: EXPERIMENT.validate_plan(literature_plan),
            "an informed plan without its context")
        _reject(
            lambda: EXPERIMENT.validate_plan(control_plan, context=context),
            "a context-free plan with context")
        changed_context = copy.deepcopy(context)
        changed_context["body"]["purpose"] += " changed"
        changed_context["context_id"] = LITERATURE._document_id(
            LITERATURE._CONTEXT_PREFIX, "literature-context",
            changed_context["body"])
        _reject(
            lambda: EXPERIMENT.validate_plan(
                literature_plan, context=changed_context),
            "a changed literature context")

        off_task = _write_candidate(
            root, "worker", cat="proposal-worker", producer="untrusted_worker")
        off_task_result = EXPERIMENT.evaluate_candidate_batch(
            control_plan, [off_task], root=root,
            _test_evaluator=fake_verifier,
            _test_token=EXPERIMENT._SYNTHETIC_TEST_TOKEN)
        assert off_task_result.document["body"]["summary"]["invalid_count"] == 1

        changed_claim = copy.deepcopy(first)
        changed_claim["body"]["requested_claim"]["blocking_claims"] = [
            "classification"]
        changed_claim["candidate_record_id"] = CANDIDATE._candidate_record_id(
            changed_claim["body"])
        changed_claim_result = EXPERIMENT.evaluate_candidate_batch(
            control_plan, [changed_claim], root=root,
            _test_evaluator=fake_verifier,
            _test_token=EXPERIMENT._SYNTHETIC_TEST_TOKEN)
        assert changed_claim_result.document["body"]["summary"][
            "invalid_count"] == 1

        _reject(
            lambda: EXPERIMENT.evaluate_candidate_batch(
                control_plan, [first], root=root,
                _test_evaluator=fake_verifier),
            "a caller synthetic evaluator without the private token")
        _reject(
            lambda: EXPERIMENT.evaluate_candidate_batch(
                control_plan, [first], root=root,
                _test_token=EXPERIMENT._SYNTHETIC_TEST_TOKEN),
            "a private token without a synthetic evaluator")

        small_budget = EXPERIMENT.build_plan(
            "a1-direct-exact-small", "context_free",
            coordinate_lane="symmetry_coordinate",
            producer_kind="main_agent", presentation_profile="scalar@v1",
            producer_ruleset="bounded-theory-proposal-method-focused@v1",
            blocking_profile="braided_fusion_category",
            blocking_claims=["object_existence"], max_proposals=1,
            max_total_payload_bytes=1)
        _reject(
            lambda: EXPERIMENT.evaluate_candidate_batch(
                small_budget, [first], root=root,
                _test_evaluator=fake_verifier,
                _test_token=EXPERIMENT._SYNTHETIC_TEST_TOKEN),
            "a payload-budget overflow")
        _reject(
            lambda: EXPERIMENT.evaluate_candidate_batch(
                control_plan, [first] * 5, root=root,
                _test_evaluator=fake_verifier,
                _test_token=EXPERIMENT._SYNTHETIC_TEST_TOKEN),
            "an item-budget overflow")

        bool_budget = copy.deepcopy(control_plan)
        bool_budget["body"]["submission_budget"]["max_proposals"] = True
        _reject(
            lambda: EXPERIMENT.validate_plan(bool_budget),
            "a bool-as-integer submission budget")

        def rejected_verifier(*_args, **_kwargs):
            raise EXPERIMENT.OBJECT.ClosedObjectRejected(
                "focused exact-verifier contract defect")

        try:
            EXPERIMENT.evaluate_candidate_batch(
                control_plan, [second], root=root,
                _test_evaluator=rejected_verifier,
                _test_token=EXPERIMENT._SYNTHETIC_TEST_TOKEN)
        except EXPERIMENT.OBJECT.ClosedObjectRejected:
            pass
        else:
            raise AssertionError(
                "proposal experiment hid an exact-verifier contract defect")

        forged = copy.deepcopy(left)
        forged["body"]["authority_boundaries"]["scientific_authority"] = True
        forged["evaluation_id"] = EXPERIMENT._content_id(
            EXPERIMENT.EVALUATION_PREFIX, EXPERIMENT._EVALUATION_TAG,
            forged["body"])
        _reject(
            lambda: EXPERIMENT.validate_evaluation(forged),
            "scientific authority")

        _reject(
            lambda: EXPERIMENT.ProposalMethodEvaluation(left, {}),
            "a caller-minted evaluation capability")

    # Coordinated replacement of the public exact verifier is rejected before
    # the forged verifier can observe candidate bytes.
    original = EXPERIMENT.OBJECT.execute_closed_presentation
    entered = {"count": 0}

    def forged_executor(*_args, **_kwargs):
        entered["count"] += 1
        return _FakeExecution("PROVED", "forged")

    EXPERIMENT.OBJECT.execute_closed_presentation = forged_executor
    try:
        _reject(
            lambda: EXPERIMENT.build_plan(
                "callpoint-control", "context_free",
                coordinate_lane="symmetry_coordinate",
                producer_kind="main_agent", presentation_profile="scalar@v1",
                producer_ruleset=(
                    "bounded-theory-proposal-method-focused@v1"),
                blocking_profile="braided_fusion_category",
                blocking_claims=["object_existence"], max_proposals=1,
                max_total_payload_bytes=1000),
            "a replaced exact verifier callpoint")
        assert entered["count"] == 0
    finally:
        EXPERIMENT.OBJECT.execute_closed_presentation = original

    for name in ("_copy_exact", "_content_id", "_reference"):
        original_internal = getattr(EXPERIMENT, name)
        internal_entered = {"count": 0}

        def forged_internal(*_args, **_kwargs):
            internal_entered["count"] += 1
            return {}

        setattr(EXPERIMENT, name, forged_internal)
        try:
            _reject(
                lambda: EXPERIMENT.build_plan(
                    "internal-callpoint-control", "context_free",
                    coordinate_lane="symmetry_coordinate",
                    producer_kind="main_agent",
                    producer_ruleset=(
                        "bounded-theory-proposal-method-focused@v1"),
                    presentation_profile="scalar@v1",
                    blocking_profile="braided_fusion_category",
                    blocking_claims=["object_existence"], max_proposals=1,
                    max_total_payload_bytes=1000),
                "a replaced internal " + name)
            assert internal_entered["count"] == 0
        finally:
            setattr(EXPERIMENT, name, original_internal)

    print(
        "theory_proposal_method_experiment_test=PASS paired_arms=2 "
        "same_budget=true exact_verifier_boundary=true duplicate_cache=true "
        "invalid_disposition=true verified_yield_vector=true "
        "equivalence_novelty_admission=false authorities=false")


if __name__ == "__main__":
    main()
