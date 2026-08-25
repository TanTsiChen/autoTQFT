#!/usr/bin/env python3
"""Focused bounded structured-proposal plan and outcome-route controls."""

from __future__ import annotations

import contextlib
import copy
import hashlib
import io
from pathlib import Path
import tempfile
from types import MappingProxyType

import jsonschema

import canonical_identity as CI
import literature_proposal_context as LITERATURE
import theory_structured_ansatz_braided_outcome_batch_resume as CAMPAIGN
import theory_structured_ansatz_candidate_batch_test as FIXTURE
import theory_structured_ansatz_proposal_method_experiment as EXPERIMENT


CONTEXT_PATH = (
    Path(__file__).resolve().parent / "literature" /
    "initial_theory_proposal_context_v1.json")


def _reject(action, label):
    try:
        action()
    except (EXPERIMENT.StructuredAnsatzProposalMethodRejected,
            CAMPAIGN.StructuredAnsatzBraidedOutcomeBatchRejected,
            ValueError):
        return
    raise AssertionError("structured proposal experiment accepted " + label)


def _operations(positive_by_output):
    state = {
        "run_count": 0,
        "reopen_count": 0,
        "review_count": 0,
        "records": {},
    }

    def build_record(batch, output):
        key = str(output)
        if key in state["records"]:
            return state["records"][key]
        plan = CAMPAIGN._plan_document(batch, CI.canonical_bytes(batch))
        positives = positive_by_output[Path(output).name]
        outcomes = []
        for row in batch["body"]["candidates"]:
            ordinal = row["candidate_ordinal"]
            digest = hashlib.sha256(
                (Path(output).name + ":" + str(ordinal)).encode("ascii")) \
                .hexdigest()
            positive = ordinal in positives
            outcomes.append({
                "candidate_ordinal": ordinal,
                "candidate_record_id": row["candidate_record_id"],
                "outcome_id": CAMPAIGN.OUTCOME.ID_PREFIX + digest,
                "disposition": (
                    "VERIFIED_POSITIVE_ARCHIVED" if positive else
                    "UNRESOLVED_NORMAL_RETURN"),
                "verified_category_member": (
                    {"artifact_id": "synthetic-member-" + str(ordinal)}
                    if positive else None),
            })
        result = CAMPAIGN._result_document(plan, batch, outcomes)
        result_raw = CI.canonical_bytes(result)
        complete = CAMPAIGN._complete_document(
            plan, batch, result, result_raw)
        summary = {
            "plan_id": plan["plan_id"],
            "batch_id": batch["batch_id"],
            "result_id": result["result_id"],
            "complete_id": complete["complete_id"],
            "candidate_count": len(outcomes),
            "verified_positive_candidate_count": len(positives),
            "unresolved_normal_return_candidate_count":
                len(outcomes) - len(positives),
            "all_candidate_outcomes_deep_reopened": True,
            "terminal_root_not_resume_eligible": True,
            **dict(CAMPAIGN._FALSE_AUTHORITIES),
        }
        state["records"][key] = (copy.deepcopy(summary), result)
        return state["records"][key]

    def campaign_run(batch, *, source_root, output_directory,
                     review_after_fresh_candidates=None):
        del source_root
        state["run_count"] += 1
        if review_after_fresh_candidates is not None:
            assert review_after_fresh_candidates == 1
            state["review_count"] += 1
            return {
                "plan_id": "synthetic-outcome-plan",
                "batch_id": batch["batch_id"],
                "candidate_count": len(batch["body"]["candidates"]),
                "completed_candidate_count": 1,
                "next_candidate_ordinal": 2,
                "candidate_outcome_reused_count": 0,
                "candidate_outcome_fresh_count": 1,
                "review_boundary_reached": True,
                "campaign_terminal": False,
                "result_published": False,
                "complete_published": False,
                **dict(CAMPAIGN._FALSE_AUTHORITIES),
            }
        summary, _result = build_record(batch, output_directory)
        return {
            **copy.deepcopy(summary),
            "candidate_outcome_reused_count": (
                len(batch["body"]["candidates"])
                if state["run_count"] > 2 else 0),
            "candidate_outcome_fresh_count": (
                0 if state["run_count"] > 2 else
                len(batch["body"]["candidates"])),
        }

    def campaign_reopen(output_directory):
        state["reopen_count"] += 1
        summary, _result = state["records"][str(output_directory)]
        return copy.deepcopy(summary)

    def result_reopen(output_directory):
        _summary, result = state["records"][str(output_directory)]
        return copy.deepcopy(result)

    return {
        "campaign_run": campaign_run,
        "campaign_reopen": campaign_reopen,
        "result_reopen": result_reopen,
    }, state


def main():
    stream = io.StringIO()
    with contextlib.redirect_stdout(stream):
        assert EXPERIMENT.main([]) == 0
    assert stream.getvalue() == (
        "structured ansatz proposal method experiment: UNRUN "
        "(use the bounded Python API with explicit candidate roots)\n")

    def fail_focused_stage():
        raise RuntimeError("focused stage failure")

    failed_stage_stream = io.StringIO()
    try:
        with contextlib.redirect_stderr(failed_stage_stream):
            EXPERIMENT._observed_call(
                "FOCUSED_FAILURE", "context_free", "focused stage",
                fail_focused_stage)
    except RuntimeError:
        pass
    else:
        raise AssertionError("observed-call wrapper swallowed stage failure")
    failed_stage_events = [
        CI.loads_exact_json(
            line.removeprefix(EXPERIMENT._PROGRESS_PREFIX))
        for line in failed_stage_stream.getvalue().splitlines()]
    assert [row["state"] for row in failed_stage_events] == ["STARTED"]

    context, _context_raw = LITERATURE.load_context(CONTEXT_PATH)
    ruleset = "structured-ansatz-batch-control@v1"
    control_plan, informed_plan = EXPERIMENT.build_paired_plans(
        "structured-z3-calibration",
        producer_kind="untrusted_worker",
        producer_ruleset=ruleset,
        blocking_claims=["object_existence"],
        max_proposals=3,
        max_total_payload_bytes=100000,
        context=context)
    EXPERIMENT.validate_plan_pair(control_plan, informed_plan, context)
    control_prompt = EXPERIMENT.render_action_prompt(control_plan)
    informed_prompt = EXPERIMENT.render_action_prompt(
        informed_plan, context=context)
    assert "NO LITERATURE PROPOSAL CONTEXT PROVIDED" in control_prompt
    assert "a1-q6j-construction" not in control_prompt
    assert "a1-q6j-construction" in informed_prompt
    assert "Do not invent F or R coordinates" in control_prompt
    assert control_plan["body"]["task"] == informed_plan["body"]["task"]

    with tempfile.TemporaryDirectory(
            prefix="autotqft-structured-proposal-") as temporary:
        root = Path(temporary) / "source"
        root.mkdir()
        candidates = [FIXTURE._candidate(str(root), ordinal)
                      for ordinal in range(1, 4)]
        envelopes = [
            EXPERIMENT._load_candidate(str(root), relative)
            for relative in candidates]
        attributions = [
            LITERATURE.build_attribution(
                context, envelope, root=str(root))
            for envelope in envelopes]
        operations, state = _operations({
            "control": {1},
            "informed": {1, 2},
        })
        control_output = Path(temporary) / "control"
        informed_output = Path(temporary) / "informed"
        progress_stream = io.StringIO()
        with contextlib.redirect_stderr(progress_stream):
            control = EXPERIMENT._run_arm(
                control_plan, candidates,
                root=str(root), output_directory=control_output,
                context=None, attributions=None, operations=operations,
                test_token=EXPERIMENT._TEST_TOKEN)
        progress_lines = progress_stream.getvalue().splitlines()
        assert all(
            line.startswith(EXPERIMENT._PROGRESS_PREFIX)
            for line in progress_lines)
        progress_events = [
            CI.loads_exact_json(
                line.removeprefix(EXPERIMENT._PROGRESS_PREFIX))
            for line in progress_lines]
        assert [(row["phase"], row["state"]) for row in progress_events] == [
            ("OUTCOME_CAMPAIGN", "STARTED"),
            ("OUTCOME_CAMPAIGN", "RETURNED"),
            ("TERMINAL_CAMPAIGN_REOPEN", "STARTED"),
            ("TERMINAL_CAMPAIGN_REOPEN", "RETURNED"),
            ("TERMINAL_RESULT_REOPEN", "STARTED"),
            ("TERMINAL_RESULT_REOPEN", "RETURNED"),
            ("EVALUATION_ASSEMBLY", "STARTED"),
            ("EVALUATION_ASSEMBLY", "RETURNED"),
        ]
        assert all(
            row["unit_id"] == "context_free" and
            row["unit_ordinal"] == row["unit_count"] == 1 and
            row["scientific_authority"] is False and
            row["execution_authority"] is False and
            row["resume_authority"] is False and
            row["standalone_authority"] is False
            for row in progress_events)
        informed = EXPERIMENT._run_arm(
            informed_plan, candidates,
            root=str(root), output_directory=informed_output,
            context=context, attributions=attributions,
            operations=operations, test_token=EXPERIMENT._TEST_TOKEN)
        assert control["body"]["summary"] == {
            "submitted_count": 3,
            "completed_candidate_count": 3,
            "verified_positive_candidate_count": 1,
            "unresolved_normal_return_candidate_count": 2,
            "distinct_verified_member_reference_count": 1,
            "verified_yield": {"numerator": 1, "denominator": 3},
        }
        assert informed["body"]["summary"][
            "verified_positive_candidate_count"] == 2
        assert informed["body"]["summary"][
            "distinct_verified_member_reference_count"] == 2
        assert all(
            informed["body"][field] is False for field in (
                "context_consumed_by_exactifier",
                "context_consumed_by_solver",
                "context_consumed_by_verifier",
                "proposal_origin_consumed_by_science_route",
                "category_equivalence_classes_computed",
                "novelty_computed",
                "admission_computed"))
        assert all(value is False
                   for value in informed["body"]["authorities"].values())

        comparison = EXPERIMENT.compare_evaluations(
            control, informed, control_plan=control_plan,
            informed_plan=informed_plan, context=context)
        body = comparison["body"]
        assert body["context_free_verified_positive_count"] == 1
        assert body["literature_informed_verified_positive_count"] == 2
        assert body["exact_verified_member_reference_overlap_count"] == 1
        assert body["literature_only_verified_member_reference_count"] == 1
        assert body["category_equivalence_classes_compared"] is False
        assert body["permanent_proposer_role_decided"] is False
        changed_plan = copy.deepcopy(informed_plan)
        changed_plan["body"]["task"]["blocking_claims"] = ["classification"]
        changed_plan["plan_id"] = EXPERIMENT._content_id(
            EXPERIMENT.PLAN_PREFIX, "PLAN", changed_plan["body"])
        _reject(lambda: EXPERIMENT.compare_evaluations(
            control, informed, control_plan=control_plan,
            informed_plan=changed_plan, context=context),
            "arms with different tasks")

        # Operational fresh/reused accounting is deliberately absent from the
        # scientific-looking, authority-free evaluation identity.
        control_again = EXPERIMENT._run_arm(
            control_plan, candidates,
            root=str(root), output_directory=control_output,
            context=None, attributions=None, operations=operations,
            test_token=EXPERIMENT._TEST_TOKEN)
        assert CI.canonical_bytes(control_again) == CI.canonical_bytes(control)
        assert state["run_count"] == 3
        assert state["reopen_count"] == 3
        reopened_control = EXPERIMENT._reopen_arm(
            control_plan, candidates,
            root=str(root), output_directory=control_output,
            context=None, attributions=None, operations=operations,
            test_token=EXPERIMENT._TEST_TOKEN)
        assert CI.canonical_bytes(reopened_control) == CI.canonical_bytes(control)
        assert state["run_count"] == 3

        class BrokenStderr:
            def write(self, _value):
                raise OSError("focused broken progress stream")

            def flush(self):
                raise OSError("focused broken progress stream")

        with contextlib.redirect_stderr(BrokenStderr()):
            broken_progress_reopen = EXPERIMENT._reopen_arm(
                control_plan, candidates,
                root=str(root), output_directory=control_output,
                context=None, attributions=None, operations=operations,
                test_token=EXPERIMENT._TEST_TOKEN)
        assert CI.canonical_bytes(broken_progress_reopen) == (
            CI.canonical_bytes(control))

        review_output = Path(temporary) / "review-boundary"
        review = EXPERIMENT._run_arm(
            control_plan, candidates,
            root=str(root), output_directory=review_output,
            context=None, attributions=None, operations=operations,
            review_after_fresh_candidates=1,
            test_token=EXPERIMENT._TEST_TOKEN)
        assert review == {
            "plan_id": control_plan["plan_id"],
            "arm": "context_free",
            "candidate_batch_id": control["body"]["candidate_batch_id"],
            "candidate_count": 3,
            "completed_candidate_count": 1,
            "next_candidate_ordinal": 2,
            "candidate_outcome_reused_count": 0,
            "candidate_outcome_fresh_count": 1,
            "review_boundary_reached": True,
            "campaign_terminal": False,
            "evaluation_published": False,
            "comparison_published": False,
            **dict(EXPERIMENT._FALSE_AUTHORITIES),
        }
        assert state["review_count"] == 1
        assert state["reopen_count"] == 5

        _reject(lambda: EXPERIMENT._run_arm(
            informed_plan, candidates,
            root=str(root), output_directory=informed_output,
            context=context, attributions=None, operations=operations,
            test_token=EXPERIMENT._TEST_TOKEN),
            "a literature arm without attribution")
        changed = copy.deepcopy(attributions)
        changed[0] = attributions[1]
        _reject(lambda: EXPERIMENT._run_arm(
            informed_plan, candidates,
            root=str(root), output_directory=informed_output,
            context=context, attributions=changed, operations=operations,
            test_token=EXPERIMENT._TEST_TOKEN),
            "an attribution for another candidate")
        _reject(lambda: EXPERIMENT._run_arm(
            control_plan, candidates,
            root=str(root), output_directory=control_output,
            context=None, attributions=attributions, operations=operations,
            test_token=EXPERIMENT._TEST_TOKEN),
            "attribution on the context-free arm")
        _reject(lambda: EXPERIMENT._run_arm(
            control_plan, candidates,
            root=str(root), output_directory=control_output,
            context=None, attributions=None, operations=operations),
            "caller-selected operations")

        too_small = EXPERIMENT.build_plan(
            "structured-z3-small", "context_free",
            producer_kind="untrusted_worker", producer_ruleset=ruleset,
            blocking_claims=["object_existence"], max_proposals=2,
            max_total_payload_bytes=100000)
        _reject(lambda: EXPERIMENT._run_arm(
            too_small, candidates,
            root=str(root), output_directory=control_output,
            context=None, attributions=None, operations=operations,
            test_token=EXPERIMENT._TEST_TOKEN),
            "an item-budget overflow")

        candidate_path = root / candidates[2]
        candidate_raw = candidate_path.read_bytes()
        changed_candidate = CI.loads_exact_json(candidate_raw.decode("utf-8"))
        changed_candidate["body"]["requested_claim"]["blocking_claims"] = [
            "classification"]
        changed_candidate["candidate_record_id"] = (
            EXPERIMENT.CANDIDATE._candidate_record_id(
                changed_candidate["body"]))
        candidate_path.write_bytes(CI.canonical_bytes(changed_candidate))
        _reject(lambda: EXPERIMENT._run_arm(
            control_plan, candidates,
            root=str(root), output_directory=control_output,
            context=None, attributions=None, operations=operations,
            test_token=EXPERIMENT._TEST_TOKEN),
            "a candidate claim different from its plan")
        candidate_path.write_bytes(candidate_raw)

        entered = []
        original_operations = EXPERIMENT._PRODUCTION_OPERATIONS
        original_emit = EXPERIMENT._emit_progress
        original_observed_call = EXPERIMENT._observed_call
        original_prepare = EXPERIMENT._prepare_batch
        original_review = EXPERIMENT._review_observation
        original_campaign_run = EXPERIMENT.CAMPAIGN.run
        try:
            EXPERIMENT._PRODUCTION_OPERATIONS = MappingProxyType(operations)
            _reject(lambda: EXPERIMENT.run_arm(
                control_plan, candidates,
                root=str(root), output_directory=control_output),
                "coherently reminted production operations")
            assert entered == []
            EXPERIMENT._PRODUCTION_OPERATIONS = original_operations

            def forged_emit(*_args, **_kwargs):
                entered.append("progress")

            EXPERIMENT._emit_progress = forged_emit
            _reject(lambda: EXPERIMENT.run_arm(
                control_plan, candidates,
                root=str(root), output_directory=control_output),
                "a replaced progress callpoint")
            assert entered == []
            EXPERIMENT._emit_progress = original_emit

            def forged_observed_call(*_args, **_kwargs):
                entered.append("observed_call")
                raise AssertionError("forged observed call entered")

            EXPERIMENT._observed_call = forged_observed_call
            _reject(lambda: EXPERIMENT.run_arm(
                control_plan, candidates,
                root=str(root), output_directory=control_output),
                "a replaced observed-call wrapper")
            assert entered == []
            EXPERIMENT._observed_call = original_observed_call

            def forged_prepare(*_args, **_kwargs):
                entered.append("prepare")
                return original_prepare(*_args, **_kwargs)

            EXPERIMENT._prepare_batch = forged_prepare
            _reject(lambda: EXPERIMENT.run_arm(
                control_plan, candidates,
                root=str(root), output_directory=control_output),
                "a replaced preparation callpoint")
            assert entered == []
            EXPERIMENT._prepare_batch = original_prepare

            def forged_review(*_args, **_kwargs):
                entered.append("review")
                raise AssertionError("forged review entered")

            EXPERIMENT._review_observation = forged_review
            _reject(lambda: EXPERIMENT.run_arm(
                control_plan, candidates,
                root=str(root), output_directory=control_output),
                "a replaced review-boundary callpoint")
            assert entered == []
            EXPERIMENT._review_observation = original_review

            def forged_campaign_run(*_args, **_kwargs):
                entered.append("campaign")
                raise AssertionError("forged campaign entered")

            EXPERIMENT.CAMPAIGN.run = forged_campaign_run
            _reject(lambda: EXPERIMENT.run_arm(
                control_plan, candidates,
                root=str(root), output_directory=control_output),
                "a replaced outcome-owner callpoint")
            assert entered == []
        finally:
            EXPERIMENT._PRODUCTION_OPERATIONS = original_operations
            EXPERIMENT._emit_progress = original_emit
            EXPERIMENT._observed_call = original_observed_call
            EXPERIMENT._prepare_batch = original_prepare
            EXPERIMENT._review_observation = original_review
            EXPERIMENT.CAMPAIGN.run = original_campaign_run
        EXPERIMENT._require_execution_callpoints()

        bool_count = copy.deepcopy(control)
        bool_count["body"]["summary"]["submitted_count"] = True
        try:
            EXPERIMENT._schema_validator().validate(bool_count)
        except jsonschema.ValidationError:
            pass
        else:
            raise AssertionError(
                "structured proposal schema accepted bool-as-integer")

    print(
        "theory_structured_ansatz_proposal_method_experiment_test: PASS "
        "arms=2 candidates=3 whole_candidate_resume=true "
        "same_outcome_route=true arm_stages=4 progress_fail_open=true "
        "authority=false")


if __name__ == "__main__":
    main()
