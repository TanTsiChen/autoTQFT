#!/usr/bin/env python3
"""Explicit real complete released-L0 rank-four discovery harness.

The default path never runs science.  ``--run-real-rank4`` is required, as is
a clean exact committed checkout, the repository Julia project, and a fresh
output directory outside the repository.  The harness calls the public
rank-four runner once over all ten frozen records; it exposes no subset,
record, timeout, memory, or candidate-count parameter.

Printed resource measurements are operational and verdict-inert.  This run
does not evaluate own canon or any external database and cannot grant novelty,
admission, release, writer, product, census, or genesis authority.
"""

from __future__ import annotations

import argparse
import hashlib
import os
import re
import resource
import subprocess
import time

import canonical_identity as CI
import causal_discovery_bounded_rank4_runner as RANK4


_HEX40 = re.compile(r"^[0-9a-f]{40}$")


class BoundedRank4RealIntegrationRejected(RuntimeError):
    """The explicit real harness crossed its operational boundary."""


def _reject(message):
    raise BoundedRank4RealIntegrationRejected(message)


_PRODUCTION_RUN = RANK4.run
_PRODUCTION_REQUIRE_REPOSITORY = RANK4._require_repository
_PRODUCTION_REQUIRE_JULIA_PROJECT = RANK4._require_julia_project
_PRODUCTION_SOURCE_BLIND_ENVIRONMENT = RANK4._source_blind_environment
_PRODUCTION_LOAD_EXACT = RANK4._load_exact
_PRODUCTION_VALIDATE_RESULT = RANK4.validate_result
_FROZEN_CALLPOINTS = (
    RANK4.run,
    RANK4._require_repository,
    RANK4._require_julia_project,
    RANK4._source_blind_environment,
    RANK4._load_exact,
    RANK4.validate_result,
)


def _require_callpoints(_expected=_FROZEN_CALLPOINTS):
    definitions = (
        RANK4.run,
        RANK4._require_repository,
        RANK4._require_julia_project,
        RANK4._source_blind_environment,
        RANK4._load_exact,
        RANK4.validate_result,
    )
    aliases = (
        _PRODUCTION_RUN,
        _PRODUCTION_REQUIRE_REPOSITORY,
        _PRODUCTION_REQUIRE_JULIA_PROJECT,
        _PRODUCTION_SOURCE_BLIND_ENVIRONMENT,
        _PRODUCTION_LOAD_EXACT,
        _PRODUCTION_VALIDATE_RESULT,
    )
    if (
            len(definitions) != len(_expected) or
            len(aliases) != len(_expected) or
            any(current is not expected for current, expected in zip(
                definitions, _expected)) or
            any(current is not expected for current, expected in zip(
                aliases, _expected))):
        _reject("rank-four real harness production callpoint changed")


def _git(arguments, repo):
    completed = subprocess.run(
        ["git", *arguments], cwd=repo, stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
    if completed.returncode != 0:
        _reject("rank-four real harness could not inspect Git state")
    return completed.stdout


def _require_clean_exact_commit(repo):
    root = os.path.realpath(os.path.abspath(repo))
    top = os.path.realpath(
        _git(["rev-parse", "--show-toplevel"], root).decode("utf-8").strip())
    if top != root:
        _reject("rank-four real harness repository root differs")
    commit = _git(["rev-parse", "HEAD"], root).decode("ascii").strip()
    if _HEX40.fullmatch(commit) is None:
        _reject("rank-four real harness could not bind exact HEAD")
    if _git(["status", "--porcelain=v1", "-z", "--untracked-files=all"], root):
        _reject("rank-four real harness requires a clean committed checkout")
    return root, commit


def _require_same_clean_commit(repo, commit):
    end_repo, end_commit = _require_clean_exact_commit(repo)
    if end_repo != repo or end_commit != commit:
        _reject("rank-four checkout changed during the real run")


def _require_fresh_external_output(path, repo):
    if not isinstance(path, str) or not path:
        _reject("rank-four real output path is absent")
    direct = os.path.abspath(path)
    resolved = os.path.realpath(path)
    root = os.path.realpath(repo)
    try:
        inside = os.path.commonpath([root, resolved]) == root
    except ValueError:
        inside = False
    if inside:
        _reject("rank-four real output must be outside the repository")
    parent = os.path.dirname(direct)
    expected_resolved = os.path.join(
        os.path.realpath(parent), os.path.basename(direct))
    if resolved != expected_resolved:
        _reject("rank-four real output traverses a symlink")
    if os.path.lexists(direct):
        _reject("rank-four real output must not already exist")
    if not os.path.isdir(parent) or os.path.islink(parent):
        _reject("rank-four real output parent must be an existing directory")
    return resolved


def _assert_complete_result(result, validity):
    cohort = validity["body"]["cohort"]
    if (
            cohort["ring_count"] != 10 or
            tuple(row["ring_id"] for row in cohort["rings"]) !=
                RANK4.COHORT_IDS or
            [row["cohort_ordinal"] for row in cohort["rings"]] !=
                list(range(1, 11)) or
            sum(len(row["input_spec"]["N"])
                for row in cohort["rings"]) != 214 or
            len(validity["body"]["ring_runs"]) != 10):
        _reject("rank-four real result changed the frozen 10/214 cohort")
    for ring, run in zip(cohort["rings"], validity["body"]["ring_runs"]):
        if (
                run["cohort_ordinal"] != ring["cohort_ordinal"] or
                run["ring_id"] != ring["ring_id"] or
                run["fusion_attempt"][
                    "all_archived_proposals_locally_verified"] is not True):
            _reject("rank-four real result changed a complete F return")
        proved = sum(
            row["receipt"]["body"]["outcome"] == "PROVED"
            for row in run["fusion_attempt"]["verification_rows"])
        if len(run["braiding_attempts"]) != proved:
            _reject("rank-four real result omitted a proved F parent")
        for child in run["braiding_attempts"]:
            if (
                    child["status"] != "COMPLETED" or
                    child["nonterminal_attempt"] is not None or
                    child["attempt"][
                        "all_archived_proposals_locally_verified"] is not True):
                _reject("rank-four real result changed a normal R return")

    result_body = result["body"]
    locators = validity["body"]["survivor_locators"]
    occurrences = result_body["identity_occurrences"]
    if (
            [row["survivor_locator"] for row in occurrences] != locators or
            result_body["identity_kernel_execution_count"] != len(locators) or
            result_body["all_exact_valid_identity_occurrences_retained"]
                is not True or
            result_body["first_positive_short_circuit_used"] is not False or
            result_body["local_category_algebra_recomputed_post_freeze"]
                is not False or
            result_body["persisted_validator_reruns_sp2_kernel"] is not False):
        _reject("rank-four real result changed atomic occurrence identity")
    if (
            result_body["own_canon"] != {
                "status": "PENDING_NOT_EVALUATED",
                "lookup_performed": False,
                "match_count": None,
                "empty_lookup_interpreted_as_new_identity": False,
            } or
            any(row["own_canon_status"] != "PENDING_NOT_EVALUATED"
                for row in occurrences) or
            result_body["external_databases"] != [
                {"database_id": database_id, "status": "NOT_EVALUATED"}
                for database_id in RANK4.EXTERNAL_DATABASE_IDS] or
            any(result_body[field] is not False
                for field in RANK4._FALSE_AUTHORITIES)):
        _reject("rank-four real result invented downstream authority")
    operational = validity["body"]["operational_scope"]
    if operational != {
            "operational_rank_cap_applied": False,
            "operational_count_cap_applied": False,
            "diagnostic_wall_time_stop_seconds": None,
            "diagnostic_process_tree_memory_stop_bytes": None,
            "worker_count": 1,
            "time_for_space_substitution": False,
    }:
        _reject("rank-four real result introduced an operational cutoff")


def _usage_snapshot():
    return (
        resource.getrusage(resource.RUSAGE_SELF),
        resource.getrusage(resource.RUSAGE_CHILDREN),
    )


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="run the real complete released-L0 rank-four cohort")
    parser.add_argument("--run-real-rank4", action="store_true")
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--repo", default=RANK4.REPO)
    arguments = parser.parse_args(argv)
    if not arguments.run_real_rank4:
        parser.error("--run-real-rank4 is required; default is no run")

    _require_callpoints()
    repo, commit = _require_clean_exact_commit(arguments.repo)
    _PRODUCTION_REQUIRE_REPOSITORY(repo)
    environment = _PRODUCTION_SOURCE_BLIND_ENVIRONMENT(os.environ)
    _PRODUCTION_REQUIRE_JULIA_PROJECT(environment, repo)
    output = _require_fresh_external_output(arguments.output_dir, repo)

    before_self, before_children = _usage_snapshot()
    started = time.monotonic()
    result = _PRODUCTION_RUN(
        output_dir=output, repo=repo, environment=environment)
    wall_seconds = time.monotonic() - started
    after_self, after_children = _usage_snapshot()

    result_path = os.path.join(output, RANK4.RESULT_FILE)
    validity_path = os.path.join(output, RANK4.VALIDITY_FILE)
    reopened_result, result_raw = _PRODUCTION_LOAD_EXACT(
        result_path, "real rank-four result")
    validity, validity_raw = _PRODUCTION_LOAD_EXACT(
        validity_path, "real rank-four validity freeze")
    if (
            reopened_result != result or
            result_raw != CI.canonical_bytes(result) or
            validity_raw != CI.canonical_bytes(validity)):
        _reject("rank-four real persistence changed canonical bytes")
    _PRODUCTION_VALIDATE_RESULT(result, result_root=output, repo=repo)
    _assert_complete_result(result, validity)
    _require_same_clean_commit(repo, commit)

    print(
        "causal_discovery_bounded_rank4_runner_real_integration: PASS "
        "commit=%s result_sha256=%s records=10 nonzero_N=214 "
        "identity_occurrences=%d wall_seconds=%.6f user_cpu_seconds=%.6f "
        "system_cpu_seconds=%.6f max_rss_platform_units=%d swaps=%d; "
        "telemetry verdict-inert, own canon and three databases not "
        "evaluated, all higher authorities false" % (
            commit, hashlib.sha256(result_raw).hexdigest(),
            len(result["body"]["identity_occurrences"]), wall_seconds,
            (after_self.ru_utime + after_children.ru_utime -
             before_self.ru_utime - before_children.ru_utime),
            (after_self.ru_stime + after_children.ru_stime -
             before_self.ru_stime - before_children.ru_stime),
            max(after_self.ru_maxrss, after_children.ru_maxrss),
            (after_self.ru_nswap + after_children.ru_nswap -
             before_self.ru_nswap - before_children.ru_nswap)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
