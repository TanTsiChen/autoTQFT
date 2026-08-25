#!/usr/bin/env python3
"""Focused fixed-39 package and outcome-campaign join controls."""

from __future__ import annotations

import contextlib
import copy
import io
from pathlib import Path
import tempfile

import category_l0_rank8_remaining_outcome_campaign_candidate as RUNNER
import category_l0_rank8_verified_positive_workload_accounting_candidate as ACCOUNT
import category_l0_rank8_verified_positive_workload_accounting_candidate_test as FIXTURE
import category_l0_rank8_remaining_structured_ansatz_batch_candidate as PACKAGE


def _rejects(action, label):
    try:
        action()
    except RUNNER.Rank8RemainingOutcomeCampaignRejected:
        return
    raise AssertionError("rank8 outcome runner accepted " + label)


def _campaign(batch_id, positive=5, unresolved=34):
    return {
        "plan_id": "synthetic-plan",
        "batch_id": batch_id,
        "result_id": "synthetic-result",
        "complete_id": "synthetic-complete",
        "candidate_count": 39,
        "verified_positive_candidate_count": positive,
        "unresolved_normal_return_candidate_count": unresolved,
        "all_candidate_outcomes_deep_reopened": True,
        "terminal_root_not_resume_eligible": True,
        **dict(RUNNER.CAMPAIGN._FALSE_AUTHORITIES),
    }


def main():
    stream = io.StringIO()
    with contextlib.redirect_stdout(stream):
        assert RUNNER.main([]) == 0
    assert stream.getvalue() == (
        "rank8 remaining outcome campaign: UNRUN (Python API only)\n")

    pointed = FIXTURE._pointed()
    group = FIXTURE._group()
    accounting = ACCOUNT.build(pointed, group)
    with tempfile.TemporaryDirectory(
            prefix="autotqft-rank8-outcome-runner-") as parent:
        package_directory = Path(parent) / "package"
        package = PACKAGE.run(
            accounting, pointed, group, package_directory)
        calls = []

        def campaign_run(batch, *, source_root, output_directory):
            calls.append((batch["batch_id"], source_root, output_directory))
            assert batch["body"]["candidate_count"] == 39
            assert Path(source_root) == package_directory
            return _campaign(batch["batch_id"])

        output = Path(parent) / "campaign"
        summary = RUNNER._run(
            package_directory, accounting, pointed, group, output,
            campaign_run, _test_token=RUNNER._TEST_TOKEN)
        assert len(calls) == 1
        assert summary["package_id"] == package["package_id"]
        assert summary["batch_id"] == package["batch_id"]
        assert summary["input_work_item_count"] == 45
        assert summary["previously_verified_positive_work_item_count"] == 6
        assert summary["experimental_candidate_count"] == 39
        assert summary["new_verified_positive_candidate_count"] == 5
        assert summary["unresolved_normal_return_candidate_count"] == 34
        assert summary["observed_verified_positive_work_item_lower_bound"] == 11
        assert summary["unresolved_is_not_nonexistence"] is True
        assert summary["observed_yield_is_not_solution_family_exhaustion"] is True
        assert summary["general_solver_skip_activation_performed"] is False
        assert all(summary[name] is False for name in RUNNER._FALSE_AUTHORITIES)

        reopened = RUNNER._reopen(
            package_directory, accounting, pointed, group, output,
            lambda _output: _campaign(package["batch_id"]),
            _test_token=RUNNER._TEST_TOKEN)
        assert reopened == summary

        _rejects(lambda: RUNNER._run(
            package_directory, accounting, pointed, group, output,
            lambda *_args, **_kwargs: _campaign(
                package["batch_id"], positive=5, unresolved=33),
            _test_token=RUNNER._TEST_TOKEN),
            "an incomplete 39-row disposition partition")

        changed = copy.deepcopy(accounting)
        changed["body"]["remaining_rows"][0]["ring_ordinal"] += 1
        _rejects(lambda: RUNNER._run(
            package_directory, changed, pointed, group, output,
            campaign_run, _test_token=RUNNER._TEST_TOKEN),
            "a changed 6+39 accounting input")

    print(
        "category_l0_rank8_remaining_outcome_campaign_candidate_test: PASS "
        "input=45 known_positive=6 experimental=39 observed=5+34 "
        "exhaustion=false solver_skip=false authority=false")


if __name__ == "__main__":
    main()
