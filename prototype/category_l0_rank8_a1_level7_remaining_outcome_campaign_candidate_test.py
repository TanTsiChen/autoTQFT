#!/usr/bin/env python3
"""Focused fixed-38 package and outcome-campaign join controls."""

from __future__ import annotations

import contextlib
import copy
import io
from pathlib import Path
import tempfile

import category_l0_rank8_a1_level7_remaining_outcome_campaign_candidate as RUNNER
import category_l0_rank8_a1_level7_remaining_structured_ansatz_batch_candidate as PACKAGE
import category_l0_rank8_a1_level7_verified_positive_workload_accounting_candidate as ACCOUNT
import category_l0_rank8_a1_level7_verified_positive_workload_accounting_candidate_test as FIXTURE


def _rejects(action, label):
    try:
        action()
    except RUNNER.Rank8A1Level7RemainingOutcomeCampaignRejected:
        return
    raise AssertionError("rank8 38-row outcome runner accepted " + label)


def _campaign(batch_id, positive=5, unresolved=33):
    return {
        "plan_id": "synthetic-plan",
        "batch_id": batch_id,
        "result_id": "synthetic-result",
        "complete_id": "synthetic-complete",
        "candidate_count": 38,
        "verified_positive_candidate_count": positive,
        "unresolved_normal_return_candidate_count": unresolved,
        "all_candidate_outcomes_deep_reopened": True,
        "terminal_root_not_resume_eligible": True,
        **dict(RUNNER.CAMPAIGN._FALSE_AUTHORITIES),
    }


def _review(batch_id):
    return {
        "plan_id": "synthetic-plan",
        "batch_id": batch_id,
        "candidate_count": 38,
        "completed_candidate_count": 1,
        "next_candidate_ordinal": 2,
        "candidate_outcome_reused_count": 0,
        "candidate_outcome_fresh_count": 1,
        "review_boundary_reached": True,
        "campaign_terminal": False,
        "result_published": False,
        "complete_published": False,
        **dict(RUNNER.CAMPAIGN._FALSE_AUTHORITIES),
    }


def main():
    stream = io.StringIO()
    with contextlib.redirect_stdout(stream):
        assert RUNNER.main([]) == 0
    assert stream.getvalue() == (
        "rank8 A1 level7 remaining outcome campaign: UNRUN "
        "(Python API only)\n")

    pointed = FIXTURE.BASE_FIXTURE._pointed()
    group = FIXTURE.BASE_FIXTURE._group()
    a1 = FIXTURE._a1()
    accounting = ACCOUNT.build(pointed, group, a1)
    with tempfile.TemporaryDirectory(
            prefix="autotqft-rank8-a1-outcome-runner-") as parent:
        package_directory = Path(parent) / "package"
        package = PACKAGE.run(
            accounting, pointed, group, a1, package_directory)
        calls = []

        def campaign_run(batch, *, source_root, output_directory,
                         review_after_fresh_candidates=None):
            calls.append((batch["batch_id"], source_root, output_directory))
            assert batch["body"]["candidate_count"] == 38
            assert Path(source_root) == package_directory
            assert review_after_fresh_candidates is None
            return _campaign(batch["batch_id"])

        output = Path(parent) / "campaign"
        summary = RUNNER._run(
            package_directory, accounting, pointed, group, a1, output,
            campaign_run, _test_token=RUNNER._TEST_TOKEN)
        assert len(calls) == 1
        assert summary["package_id"] == package["package_id"]
        assert summary["batch_id"] == package["batch_id"]
        assert summary["input_work_item_count"] == 45
        assert summary["previously_verified_positive_work_item_count"] == 7
        assert summary["experimental_candidate_count"] == 38
        assert summary["new_verified_positive_candidate_count"] == 5
        assert summary["unresolved_normal_return_candidate_count"] == 33
        assert summary["observed_verified_positive_work_item_lower_bound"] == 12
        assert summary["all_38_candidate_outcomes_deep_reopened"] is True
        assert summary["unresolved_is_not_nonexistence"] is True
        assert summary["observed_yield_is_not_solution_family_exhaustion"] is True
        assert summary["general_solver_skip_activation_performed"] is False
        assert all(summary[name] is False for name in RUNNER._FALSE_AUTHORITIES)

        reopened = RUNNER._reopen(
            package_directory, accounting, pointed, group, a1, output,
            lambda _output: _campaign(package["batch_id"]),
            _test_token=RUNNER._TEST_TOKEN)
        assert reopened == summary

        review_calls = []

        def campaign_review(batch, *, source_root, output_directory,
                            review_after_fresh_candidates=None):
            review_calls.append((
                batch["batch_id"], source_root, output_directory,
                review_after_fresh_candidates))
            assert review_after_fresh_candidates == 1
            return _review(batch["batch_id"])

        review_summary = RUNNER._run(
            package_directory, accounting, pointed, group, a1,
            Path(parent) / "campaign-review", campaign_review,
            review_after_fresh_candidates=1,
            _test_token=RUNNER._TEST_TOKEN)
        assert len(review_calls) == 1
        assert review_summary == {
            "package_id": package["package_id"],
            "batch_id": package["batch_id"],
            "input_work_item_count": 45,
            "previously_verified_positive_work_item_count": 7,
            "experimental_candidate_count": 38,
            "completed_experimental_candidate_count": 1,
            "next_candidate_ordinal": 2,
            "candidate_outcome_reused_count": 0,
            "candidate_outcome_fresh_count": 1,
            "review_boundary_reached": True,
            "campaign_terminal": False,
            "result_published": False,
            "complete_published": False,
            "unresolved_is_not_nonexistence": True,
            "observed_yield_is_not_solution_family_exhaustion": True,
            "general_solver_skip_activation_performed": False,
            "released_database_used_as_resume_root": False,
            **dict(RUNNER._FALSE_AUTHORITIES),
        }

        _rejects(
            lambda: RUNNER._run(
                package_directory, accounting, pointed, group, a1, output,
                lambda *_args, **_kwargs: _campaign(
                    package["batch_id"], positive=5, unresolved=32),
                _test_token=RUNNER._TEST_TOKEN),
            "an incomplete 38-row outcome partition")

        changed = copy.deepcopy(accounting)
        changed["body"]["remaining_rows"][0]["ring_ordinal"] += 1
        _rejects(
            lambda: RUNNER._run(
                package_directory, changed, pointed, group, a1, output,
                campaign_run, _test_token=RUNNER._TEST_TOKEN),
            "a changed 7+38 accounting input")

    print(
        "category_l0_rank8_a1_level7_remaining_outcome_campaign_"
        "candidate_test: PASS input=45 known_positive=7 experimental=38 "
        "observed=5+33 review_after_one=true exhaustion=false "
        "solver_skip=false authority=false")


if __name__ == "__main__":
    main()
