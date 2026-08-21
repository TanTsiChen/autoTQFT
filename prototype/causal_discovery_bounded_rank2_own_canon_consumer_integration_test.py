#!/usr/bin/env python3
"""Real full-index to bounded-pilot own-canon integration harness.

This is an explicit, non-routine scientific integration run.  It builds the
25-F/35-R current reference index exactly once, freezes it, then consumes the
real bounded-rank2 pilot result.  It is intentionally not part of focused
development checks and must run only from a clean exact committed copy with
fresh output paths.
"""

import argparse
import os
import subprocess

import causal_discovery_bounded_rank2_own_canon_consumer as CONSUMER
import causal_discovery_bounded_rank2_pilot as PILOT
import solver_verifier_local_verification_campaign as CAMPAIGN
import solver_verifier_own_canon_reference_scope as SCOPE
import solver_verifier_own_canon_scalar_reference_index as INDEX


def _git(args, repo):
    completed = subprocess.run(
        ["git", *args], cwd=repo, check=False, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, text=True)
    if completed.returncode:
        raise RuntimeError("integration harness could not inspect git state")
    return completed.stdout.strip()


def _require_clean_exact_commit(repo):
    if _git(["status", "--porcelain", "--untracked-files=all"], repo):
        raise RuntimeError(
            "integration harness requires a clean exact committed copy")
    commit = _git(["rev-parse", "HEAD"], repo)
    if len(commit) != 40:
        raise RuntimeError("integration harness could not bind exact HEAD")
    return commit


def _fresh_root(path):
    direct = os.path.abspath(path)
    if os.path.lexists(direct):
        raise RuntimeError("integration output root must not already exist")
    os.mkdir(direct)
    return os.path.realpath(direct)


def _assert_rank_one_positive_match(body):
    rank_one_rows = [
        row for row in body["identity_occurrence_dispositions"]
        if row["survivor_locator"]["ring_id"] == "R1_001"]
    assert len(rank_one_rows) == 1
    rank_one_row, = rank_one_rows
    assert rank_one_row["status"] == "EXACT_KNOWN_MATCH"
    assert rank_one_row["match_occurrence_count"] > 0
    assert rank_one_row["positive_exact_known_match_authority"] is True


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=(
            "run the real bounded-rank2 own-canon reference integration"))
    parser.add_argument("--pilot-result-root", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--repo", default=CONSUMER.REPO)
    arguments = parser.parse_args(argv)

    repo = os.path.realpath(arguments.repo)
    commit = _require_clean_exact_commit(repo)
    if not (
            os.environ.get("JULIA_BIN") and
            os.environ.get("JULIA_VERIFY_PROJECT")):
        raise RuntimeError(
            "full own-canon integration requires the configured exact runtime")
    root = _fresh_root(arguments.output_dir)

    # Validate the parent result before starting the reference calculation.
    pilot_path = os.path.join(
        os.path.realpath(arguments.pilot_result_root), PILOT.RESULT_FILE)
    pilot, _pilot_raw = PILOT._load_exact(
        pilot_path, "bounded-rank2 pilot result")
    PILOT.validate_result(
        pilot, result_root=arguments.pilot_result_root, repo=repo)
    assert len(pilot["body"]["identity_occurrences"]) == 9
    assert len({
        CONSUMER._canonical_bytes(
            row["survivor_identity_result"]["body"]["semantic_subject"])
        for row in pilot["body"]["identity_occurrences"]}) == 9

    plan = INDEX.plan_current_reference_index()
    with CAMPAIGN.LocalVerificationCampaignSession() as verifier:
        index = INDEX.build_current_reference_index(
            plan, verifier, environment=os.environ)
        verifier_telemetry = verifier.telemetry
    index_body = index.document["body"]
    assert index_body["parent_disposition_counts"] == {
        INDEX.EXACT_SUPPORTED: 25,
        INDEX.TYPED_UNRESOLVED: 75,
        INDEX.REJECTED: 0,
        INDEX.OPERATIONAL: 0,
    }
    assert index_body["child_disposition_counts"] == {
        INDEX.EXACT_SUPPORTED: 35,
        INDEX.TYPED_UNRESOLVED: 166,
        INDEX.REJECTED: 0,
        INDEX.OPERATIONAL: 0,
    }
    assert index_body["execution_topology"]["c4_batch_request_count"] == 1
    assert index_body["execution_topology"]["c5_child_item_count"] == 35
    assert index_body["execution_topology"][
        "identity_process_launch_attempt_count"] == 1
    assert verifier_telemetry["worker_process_started_count"] == 1

    scope_path = os.path.join(root, SCOPE.SCOPE_FILE)
    SCOPE.freeze_reference_scope(
        plan, index, output_path=scope_path, repo=repo)

    # Nothing after the one build may re-enter execution or the Julia kernel.
    original_build = INDEX.build_current_reference_index
    original_execute = INDEX._execute
    original_sp2 = INDEX.SURVIVOR._run_kernel

    def forbidden(*_arguments, **_keywords):
        raise AssertionError(
            "post-build reference consumption replayed exact execution")

    INDEX.build_current_reference_index = forbidden
    INDEX._execute = forbidden
    INDEX.SURVIVOR._run_kernel = forbidden
    try:
        consumer_root = os.path.join(root, "consumer")
        result = CONSUMER.run(
            pilot_result_root=arguments.pilot_result_root,
            reference_scope_path=scope_path, output_dir=consumer_root,
            repo=repo)
        result_path = os.path.join(consumer_root, CONSUMER.RESULT_FILE)
        reopened, raw = CONSUMER._load_exact_result(result_path)
        assert raw == CONSUMER._canonical_bytes(result)
        assert CONSUMER.validate_result(
            reopened, pilot_result_root=arguments.pilot_result_root,
            reference_scope_path=scope_path, repo=repo) == reopened
    finally:
        INDEX.build_current_reference_index = original_build
        INDEX._execute = original_execute
        INDEX.SURVIVOR._run_kernel = original_sp2

    body = result["body"]
    assert body["candidate_identity_occurrence_count"] == 9
    assert body["unique_candidate_identity_count"] == 9
    assert body["exact_lookup_call_count"] == 9
    assert body["reference_scope_reopen_count"] == 1
    assert body["reference_index_build_count"] == 0
    assert body["c4_execution_count"] == 0
    assert body["c5_execution_count"] == 0
    assert body["julia_sp2_execution_count"] == 0
    assert body["pending_candidate_occurrence_count"] + body[
        "exact_known_match_candidate_occurrence_count"] == 9
    _assert_rank_one_positive_match(body)
    assert all(
        row["status"] == "EXACT_KNOWN_MATCH" or (
            row["status"] == "PENDING_REFERENCE_SCOPE_UNRESOLVED" and
            row["empty_lookup_interpreted_as_new_identity"] is False and
            row["novelty_authority"] is False)
        for row in body["identity_occurrence_dispositions"])
    assert [row["status"] for row in body["external_databases"]] == [
        "NOT_EVALUATED"] * 3
    assert body["three_database_comparison_authority"] is False
    assert body["novelty_authority"] is False
    assert body["admission_authority"] is False
    assert body["release_authority"] is False

    print(
        "causal_discovery_bounded_rank2_own_canon_consumer_integration_test: "
        "PASS commit=%s result=%s identities=9 known=%d pending=%d; one "
        "25F/35R index build, one occurrence-preserving scope, zero "
        "post-build C4/C5/Julia-SP2 replay, three databases not evaluated, "
        "and all higher authorities false" % (
            commit, result["result_id"],
            body["exact_known_match_candidate_occurrence_count"],
            body["pending_candidate_occurrence_count"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
