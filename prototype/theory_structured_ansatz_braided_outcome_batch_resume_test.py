#!/usr/bin/env python3
"""Focused complete-outcome resume, yield, and interruption controls."""

from __future__ import annotations

import contextlib
import copy
import hashlib
import io
import os
from pathlib import Path
import tempfile

import jsonschema

import canonical_identity as CI
import theory_structured_ansatz_braided_outcome_batch_resume as CAMPAIGN
import theory_structured_ansatz_candidate_batch_test as FIXTURE


def _rejects(action, label):
    try:
        action()
    except CAMPAIGN.StructuredAnsatzBraidedOutcomeBatchRejected:
        return
    raise AssertionError("outcome batch accepted " + label)


def _operations(positive_ids, interrupted_id=None):
    state = {"interrupted": False, "run_ids": [], "reopen_ids": []}

    def summary(root, candidate):
        batch = CAMPAIGN.BATCH.build(
            root, [candidate],
            blocking_profile="braided_fusion_category")
        row = batch["body"]["candidates"][0]
        positive = row["candidate_record_id"] in positive_ids
        digest = hashlib.sha256(
            row["candidate_record_id"].encode("ascii")).hexdigest()
        return row, {
            "outcome_id": CAMPAIGN.OUTCOME.ID_PREFIX + digest,
            "candidate_batch_id": batch["batch_id"],
            "candidate_record_id": row["candidate_record_id"],
            "disposition": (
                "VERIFIED_POSITIVE_ARCHIVED" if positive else
                "UNRESOLVED_NORMAL_RETURN"),
            "verified_category_member": (
                {"artifact_id": "synthetic-member-sha256-" + digest}
                if positive else None),
            "public_durable_reopen_passed": True,
            **dict(CAMPAIGN._FALSE_AUTHORITIES),
        }

    def outcome_run(root, candidate, output):
        row, returned = summary(root, candidate)
        state["run_ids"].append(row["candidate_record_id"])
        if (row["candidate_record_id"] == interrupted_id and
                not state["interrupted"]):
            state["interrupted"] = True
            raise CAMPAIGN.StructuredAnsatzBraidedOutcomeBatchRejected(
                "synthetic interrupted candidate")
        target = Path(output)
        target.mkdir()
        marker = {
            "candidate_record_id": row["candidate_record_id"],
            "outcome_id": returned["outcome_id"],
        }
        (target / "SYNTHETIC_OUTCOME.json").write_bytes(
            CI.canonical_bytes(marker))
        return copy.deepcopy(returned)

    def outcome_reopen(root, candidate, output):
        row, returned = summary(root, candidate)
        state["reopen_ids"].append(row["candidate_record_id"])
        target = Path(output)
        raw = (target / "SYNTHETIC_OUTCOME.json").read_bytes()
        marker = CI.loads_exact_json(raw.decode("utf-8"))
        if (CI.canonical_bytes(marker) != raw or
                marker != {
                    "candidate_record_id": row["candidate_record_id"],
                    "outcome_id": returned["outcome_id"],
                }):
            raise CAMPAIGN.StructuredAnsatzBraidedOutcomeBatchRejected(
                "synthetic outcome changed")
        return copy.deepcopy(returned)

    operations = {
        "outcome_run": outcome_run,
        "outcome_reopen": outcome_reopen,
        "mkdtemp": CAMPAIGN.tempfile.mkdtemp,
        "replace": CAMPAIGN.os.replace,
        "rmtree": CAMPAIGN.shutil.rmtree,
    }
    return operations, state


def main():
    stream = io.StringIO()
    with contextlib.redirect_stdout(stream):
        assert CAMPAIGN.main([]) == 0
    assert stream.getvalue() == (
        "structured-ansatz braided outcome batch: UNRUN "
        "(explicit --run required)\n")

    with tempfile.TemporaryDirectory(
            prefix="autotqft-outcome-batch-") as parent:
        source = Path(parent) / "source"
        source.mkdir()
        candidates = [FIXTURE._candidate(str(source), ordinal)
                      for ordinal in range(1, 4)]
        batch = CAMPAIGN.BATCH.build(
            str(source), candidates,
            blocking_profile="braided_fusion_category")
        rows = batch["body"]["candidates"]
        positive_ids = {
            rows[0]["candidate_record_id"], rows[2]["candidate_record_id"]}
        interrupted_id = rows[1]["candidate_record_id"]
        operations, state = _operations(positive_ids, interrupted_id)
        output = Path(parent) / "campaign"

        first_progress = io.StringIO()
        with contextlib.redirect_stderr(first_progress):
            _rejects(lambda: CAMPAIGN._execute(
                batch, str(source), output, operations,
                _test_token=CAMPAIGN._TEST_TOKEN), "an interrupted candidate")
        first_lines = first_progress.getvalue().splitlines()
        assert len(first_lines) == 3
        assert "candidate-00000001" in first_lines[0]
        assert "candidate-00000001" in first_lines[1]
        assert "candidate-00000002" in first_lines[2]
        assert '"state":"RETURNED"' not in first_lines[2]
        assert not (output / CAMPAIGN._RESULT_FILE).exists()
        assert not (output / CAMPAIGN._COMPLETE_FILE).exists()
        assert {_path.name for _path in (output / CAMPAIGN._MEMBERS).iterdir()} == {
            "member-00000001"}

        orphan = (
            output / CAMPAIGN._MEMBERS /
            (CAMPAIGN._OUTCOME_STAGING_PREFIX + "synthetic"))
        orphan.mkdir()
        (orphan / "partial").write_bytes(b"untrusted partial bytes\n")

        resumed_progress = io.StringIO()
        with contextlib.redirect_stderr(resumed_progress):
            resumed = CAMPAIGN._execute(
                batch, str(source), output, operations,
                _test_token=CAMPAIGN._TEST_TOKEN)
        assert resumed["candidate_outcome_reused_count"] == 1
        assert resumed["candidate_outcome_fresh_count"] == 2
        assert resumed["verified_positive_candidate_count"] == 2
        assert resumed["unresolved_normal_return_candidate_count"] == 1
        assert state["run_ids"].count(rows[0]["candidate_record_id"]) == 1
        assert state["run_ids"].count(rows[1]["candidate_record_id"]) == 2
        assert state["run_ids"].count(rows[2]["candidate_record_id"]) == 1
        assert not tuple((output / CAMPAIGN._MEMBERS).glob(
            CAMPAIGN._OUTCOME_STAGING_PREFIX + "*"))
        progress_lines = resumed_progress.getvalue().splitlines()
        assert len(progress_lines) == 8
        assert sum('"phase":"CANDIDATE_OUTCOME"' in line
                   for line in progress_lines) == 6
        assert sum('"state":"RETURNED"' in line
                   for line in progress_lines) == 4
        assert any("reused=true" in line for line in progress_lines)
        assert any("reused=false" in line for line in progress_lines)
        assert all('"scientific_authority":false' in line and
                   '"execution_authority":false' in line and
                   '"resume_authority":false' in line and
                   '"standalone_authority":false' in line
                   for line in progress_lines)
        preserved = tuple((output / CAMPAIGN._ORPHANS).iterdir())
        assert len(preserved) == 1
        assert (preserved[0] / "partial").read_bytes() == (
            b"untrusted partial bytes\n")

        reopened = CAMPAIGN._reopen_core(output, operations)
        assert {key: resumed[key] for key in reopened} == reopened
        result, _raw = CAMPAIGN._load_document(
            output / CAMPAIGN._RESULT_FILE)
        observed_result = CAMPAIGN._reopen_result_document_core(
            output, operations)
        assert observed_result == result
        assert observed_result is not result
        body = result["body"]
        assert body["candidate_count"] == 3
        assert body["completed_candidate_count"] == 3
        assert body["observed_verified_positive_yield_numerator"] == 2
        assert body["observed_verified_positive_yield_denominator"] == 3
        assert body["yield_is_not_solution_family_exhaustion"] is True
        assert body["unresolved_is_not_nonexistence"] is True
        assert [row["disposition"] for row in body["ordered_outcomes"]] == [
            "VERIFIED_POSITIVE_ARCHIVED", "UNRESOLVED_NORMAL_RETURN",
            "VERIFIED_POSITIVE_ARCHIVED"]
        assert all(body["authorities"][name] is False
                   for name in CAMPAIGN._FALSE_AUTHORITIES)

        _rejects(lambda: CAMPAIGN._execute(
            batch, str(source), output, operations,
            _test_token=CAMPAIGN._TEST_TOKEN), "a terminal resume root")

        first_marker = (
            output / CAMPAIGN._MEMBERS / "member-00000001" /
            "SYNTHETIC_OUTCOME.json")
        raw = first_marker.read_bytes()
        first_marker.write_bytes(raw + b" ")
        _rejects(lambda: CAMPAIGN._reopen_core(output, operations),
                 "a changed completed candidate")
        first_marker.write_bytes(raw)

        plan_path = output / CAMPAIGN._PLAN_FILE
        plan_raw = plan_path.read_bytes()
        linked_plan = Path(parent) / "linked-plan.json"
        linked_plan.write_bytes(plan_raw)
        plan_path.unlink()
        os.link(linked_plan, plan_path)
        _rejects(lambda: CAMPAIGN._reopen_core(output, operations),
                 "a hard-linked plan leaf")
        plan_path.unlink()
        plan_path.write_bytes(plan_raw)

        bool_count = copy.deepcopy(result)
        bool_count["body"]["verified_positive_candidate_count"] = True
        try:
            CAMPAIGN._schema_validator().validate(bool_count)
        except jsonschema.ValidationError:
            pass
        else:
            raise AssertionError("outcome batch accepted bool-as-integer count")

        complete = output / CAMPAIGN._COMPLETE_FILE
        complete_raw = complete.read_bytes()
        complete.unlink()
        finalized_progress = io.StringIO()
        with contextlib.redirect_stderr(finalized_progress):
            finalized = CAMPAIGN._execute(
                batch, str(source), output, operations,
                _test_token=CAMPAIGN._TEST_TOKEN)
        assert finalized["candidate_outcome_reused_count"] == 3
        assert finalized["candidate_outcome_fresh_count"] == 0
        assert complete.read_bytes() == complete_raw

        class BrokenStderr:
            def write(self, _value):
                raise OSError("synthetic operational stderr failure")

            def flush(self):
                raise OSError("synthetic operational stderr failure")

        operations2, _state2 = _operations(positive_ids)
        output2 = Path(parent) / "campaign-broken-stderr"
        original_stderr = CAMPAIGN.sys.stderr
        CAMPAIGN.sys.stderr = BrokenStderr()
        try:
            broken = CAMPAIGN._execute(
                batch, str(source), output2, operations2,
                _test_token=CAMPAIGN._TEST_TOKEN)
        finally:
            CAMPAIGN.sys.stderr = original_stderr
        assert {
            key: broken[key] for key in broken
            if key not in {
                "candidate_outcome_reused_count",
                "candidate_outcome_fresh_count",
            }
        } == reopened
        for name in (
                CAMPAIGN._PLAN_FILE,
                CAMPAIGN._RESULT_FILE,
                CAMPAIGN._COMPLETE_FILE):
            assert (output2 / name).read_bytes() == (output / name).read_bytes()

        operations3, state3 = _operations(positive_ids)
        output3 = Path(parent) / "campaign-review-boundaries"
        review_progress = io.StringIO()
        with contextlib.redirect_stderr(review_progress):
            review1 = CAMPAIGN._execute(
                batch, str(source), output3, operations3,
                review_after_fresh_candidates=1,
                _test_token=CAMPAIGN._TEST_TOKEN)
        assert review1 == {
            "plan_id": review1["plan_id"],
            "batch_id": batch["batch_id"],
            "candidate_count": 3,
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
        assert not (output3 / CAMPAIGN._RESULT_FILE).exists()
        assert not (output3 / CAMPAIGN._COMPLETE_FILE).exists()
        assert {path.name for path in (
            output3 / CAMPAIGN._MEMBERS).iterdir()} == {
                "member-00000001"}

        with contextlib.redirect_stderr(review_progress):
            review2 = CAMPAIGN._execute(
                batch, str(source), output3, operations3,
                review_after_fresh_candidates=1,
                _test_token=CAMPAIGN._TEST_TOKEN)
        assert review2["completed_candidate_count"] == 2
        assert review2["next_candidate_ordinal"] == 3
        assert review2["candidate_outcome_reused_count"] == 1
        assert review2["candidate_outcome_fresh_count"] == 1
        assert not (output3 / CAMPAIGN._RESULT_FILE).exists()
        assert not (output3 / CAMPAIGN._COMPLETE_FILE).exists()

        with contextlib.redirect_stderr(review_progress):
            reviewed_terminal = CAMPAIGN._execute(
                batch, str(source), output3, operations3,
                review_after_fresh_candidates=1,
                _test_token=CAMPAIGN._TEST_TOKEN)
        assert reviewed_terminal["candidate_outcome_reused_count"] == 2
        assert reviewed_terminal["candidate_outcome_fresh_count"] == 1
        assert state3["run_ids"] == [
            row["candidate_record_id"] for row in rows]
        for name in (
                CAMPAIGN._PLAN_FILE,
                CAMPAIGN._RESULT_FILE,
                CAMPAIGN._COMPLETE_FILE):
            assert (output3 / name).read_bytes() == (output2 / name).read_bytes()
        assert review_progress.getvalue().count(
            '"phase":"CAMPAIGN_REVIEW_BOUNDARY"') == 2

        invalid_review = Path(parent) / "invalid-review"
        _rejects(lambda: CAMPAIGN._execute(
            batch, str(source), invalid_review, operations3,
            review_after_fresh_candidates=True,
            _test_token=CAMPAIGN._TEST_TOKEN),
            "a bool review boundary")
        assert not invalid_review.exists()

    print(
        "theory_structured_ansatz_braided_outcome_batch_resume_test: PASS "
        "candidates=3 positive=2 unresolved=1 prefix_reused=1 "
        "review_boundaries=2 orphan_preserved=true terminal_resume=false "
        "authority=false")


if __name__ == "__main__":
    main()
