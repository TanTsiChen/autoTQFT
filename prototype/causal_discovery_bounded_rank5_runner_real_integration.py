#!/usr/bin/env python3
"""Explicit real complete released-L0 rank-five discovery harness.

The default path never runs science.  ``--run-real-rank5`` is required, as is
a clean exact committed checkout, the repository Julia project, and a fresh
output directory outside the repository.  The harness calls the public
rank-five runner once over all sixteen frozen records; it exposes no subset,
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
import causal_discovery_bounded_rank5_runner as RANK5


_HEX40 = re.compile(r"^[0-9a-f]{40}$")


class BoundedRank5RealIntegrationRejected(RuntimeError):
    """The explicit real harness crossed its operational boundary."""


def _reject(message):
    raise BoundedRank5RealIntegrationRejected(message)


_PRODUCTION_RUN = RANK5.run
_PRODUCTION_REQUIRE_REPOSITORY = RANK5._require_repository
_PRODUCTION_REQUIRE_JULIA_PROJECT = RANK5._require_julia_project
_PRODUCTION_SOURCE_BLIND_ENVIRONMENT = RANK5._source_blind_environment
_PRODUCTION_LOAD_EXACT = RANK5._load_exact
_PRODUCTION_VALIDATE_RESULT = RANK5.validate_result
_PRODUCTION_CANONICAL_BYTES = CI.canonical_bytes
_PRODUCTION_SHA256 = hashlib.sha256


def _git(arguments, repo):
    completed = subprocess.run(
        ["git", *arguments], cwd=repo, stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
    if completed.returncode != 0:
        _PRODUCTION_REJECT(
            "rank-five real harness could not inspect Git state")
    return completed.stdout


def _require_clean_exact_commit(repo):
    root = os.path.realpath(os.path.abspath(repo))
    top = os.path.realpath(
        _PRODUCTION_GIT(
            ["rev-parse", "--show-toplevel"], root).decode(
                "utf-8").strip())
    if top != root:
        _PRODUCTION_REJECT("rank-five real harness repository root differs")
    commit = _PRODUCTION_GIT(
        ["rev-parse", "HEAD"], root).decode("ascii").strip()
    if _HEX40.fullmatch(commit) is None:
        _PRODUCTION_REJECT("rank-five real harness could not bind exact HEAD")
    if _PRODUCTION_GIT(
            ["status", "--porcelain=v1", "-z", "--untracked-files=all"],
            root):
        _PRODUCTION_REJECT(
            "rank-five real harness requires a clean committed checkout")
    return root, commit


def _require_same_clean_commit(repo, commit):
    end_repo, end_commit = _PRODUCTION_REQUIRE_CLEAN_EXACT_COMMIT(repo)
    if end_repo != repo or end_commit != commit:
        _PRODUCTION_REJECT("rank-five checkout changed during the real run")


def _require_fresh_external_output(path, repo):
    if not isinstance(path, str) or not path:
        _PRODUCTION_REJECT("rank-five real output path is absent")
    direct = os.path.abspath(path)
    resolved = os.path.realpath(path)
    root = os.path.realpath(repo)
    try:
        inside = os.path.commonpath([root, resolved]) == root
    except ValueError:
        inside = False
    if inside:
        _PRODUCTION_REJECT(
            "rank-five real output must be outside the repository")
    parent = os.path.dirname(direct)
    expected_resolved = os.path.join(
        os.path.realpath(parent), os.path.basename(direct))
    if resolved != expected_resolved:
        _PRODUCTION_REJECT("rank-five real output traverses a symlink")
    if os.path.lexists(direct):
        _PRODUCTION_REJECT("rank-five real output must not already exist")
    if not os.path.isdir(parent) or os.path.islink(parent):
        _PRODUCTION_REJECT(
            "rank-five real output parent must be an existing directory")
    return resolved


def _assert_complete_result(result, validity):
    cohort = validity["body"]["cohort"]
    if (
            cohort["ring_count"] != 16 or
            tuple(row["ring_id"] for row in cohort["rings"]) !=
                _FROZEN_COHORT_IDS or
            [row["cohort_ordinal"] for row in cohort["rings"]] !=
                list(range(1, 17)) or
            sum(len(row["input_spec"]["N"])
                for row in cohort["rings"]) != 620 or
            len(validity["body"]["ring_runs"]) != 16):
        _PRODUCTION_REJECT(
            "rank-five real result changed the frozen 16/620 cohort")
    for ring, run in zip(cohort["rings"], validity["body"]["ring_runs"]):
        if (
                run["cohort_ordinal"] != ring["cohort_ordinal"] or
                run["ring_id"] != ring["ring_id"] or
                run["fusion_attempt"][
                    "all_archived_proposals_locally_verified"] is not True):
            _PRODUCTION_REJECT(
                "rank-five real result changed a complete F return")
        proved = sum(
            row["receipt"]["body"]["outcome"] == "PROVED"
            for row in run["fusion_attempt"]["verification_rows"])
        if len(run["braiding_attempts"]) != proved:
            _PRODUCTION_REJECT(
                "rank-five real result omitted a proved F parent")
        for child in run["braiding_attempts"]:
            if (
                    child["status"] != "COMPLETED" or
                    child["nonterminal_attempt"] is not None or
                    child["attempt"][
                        "all_archived_proposals_locally_verified"] is not True):
                _PRODUCTION_REJECT(
                    "rank-five real result changed a normal R return")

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
        _PRODUCTION_REJECT(
            "rank-five real result changed atomic occurrence identity")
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
                for database_id in _FROZEN_EXTERNAL_DATABASE_IDS] or
            any(result_body[field] is not False
                for field in _FROZEN_FALSE_AUTHORITIES)):
        _PRODUCTION_REJECT(
            "rank-five real result invented downstream authority")
    operational = validity["body"]["operational_scope"]
    if operational != {
            "operational_rank_cap_applied": False,
            "operational_count_cap_applied": False,
            "diagnostic_wall_time_stop_seconds": None,
            "diagnostic_process_tree_memory_stop_bytes": None,
            "worker_count": 1,
            "time_for_space_substitution": False,
    }:
        _PRODUCTION_REJECT(
            "rank-five real result introduced an operational cutoff")


def _usage_snapshot():
    return (
        resource.getrusage(resource.RUSAGE_SELF),
        resource.getrusage(resource.RUSAGE_CHILDREN),
    )


_PRODUCTION_REJECT = _reject
_PRODUCTION_GIT = _git
_PRODUCTION_REQUIRE_CLEAN_EXACT_COMMIT = _require_clean_exact_commit
_PRODUCTION_REQUIRE_SAME_CLEAN_COMMIT = _require_same_clean_commit
_PRODUCTION_REQUIRE_FRESH_EXTERNAL_OUTPUT = _require_fresh_external_output
_PRODUCTION_ASSERT_COMPLETE_RESULT = _assert_complete_result
_PRODUCTION_USAGE_SNAPSHOT = _usage_snapshot
_FROZEN_COHORT_IDS = RANK5.COHORT_IDS
_FROZEN_EXTERNAL_DATABASE_IDS = RANK5.EXTERNAL_DATABASE_IDS
_FROZEN_FALSE_AUTHORITIES = RANK5._FALSE_AUTHORITIES
_FROZEN_RESULT_FILE = RANK5.RESULT_FILE
_FROZEN_VALIDITY_FILE = RANK5.VALIDITY_FILE
_FROZEN_REPO = RANK5.REPO
_FROZEN_CALLPOINTS = (
    CI.canonical_bytes,
    hashlib.sha256,
    RANK5.run,
    RANK5._require_repository,
    RANK5._require_julia_project,
    RANK5._source_blind_environment,
    RANK5._load_exact,
    RANK5.validate_result,
    _reject,
    _git,
    _require_clean_exact_commit,
    _require_same_clean_commit,
    _require_fresh_external_output,
    _assert_complete_result,
    _usage_snapshot,
)


def _require_callpoints_core(_expected=_FROZEN_CALLPOINTS):
    definitions = (
        CI.canonical_bytes,
        hashlib.sha256,
        RANK5.run,
        RANK5._require_repository,
        RANK5._require_julia_project,
        RANK5._source_blind_environment,
        RANK5._load_exact,
        RANK5.validate_result,
        _reject,
        _git,
        _require_clean_exact_commit,
        _require_same_clean_commit,
        _require_fresh_external_output,
        _assert_complete_result,
        _usage_snapshot,
    )
    aliases = (
        _PRODUCTION_CANONICAL_BYTES,
        _PRODUCTION_SHA256,
        _PRODUCTION_RUN,
        _PRODUCTION_REQUIRE_REPOSITORY,
        _PRODUCTION_REQUIRE_JULIA_PROJECT,
        _PRODUCTION_SOURCE_BLIND_ENVIRONMENT,
        _PRODUCTION_LOAD_EXACT,
        _PRODUCTION_VALIDATE_RESULT,
        _PRODUCTION_REJECT,
        _PRODUCTION_GIT,
        _PRODUCTION_REQUIRE_CLEAN_EXACT_COMMIT,
        _PRODUCTION_REQUIRE_SAME_CLEAN_COMMIT,
        _PRODUCTION_REQUIRE_FRESH_EXTERNAL_OUTPUT,
        _PRODUCTION_ASSERT_COMPLETE_RESULT,
        _PRODUCTION_USAGE_SNAPSHOT,
    )
    if (
            len(definitions) != len(_expected) or
            len(aliases) != len(_expected) or
            any(current is not expected for current, expected in zip(
                definitions, _expected)) or
            any(current is not expected for current, expected in zip(
                aliases, _expected)) or
            RANK5.COHORT_IDS != _FROZEN_COHORT_IDS or
            RANK5.EXTERNAL_DATABASE_IDS != _FROZEN_EXTERNAL_DATABASE_IDS or
            RANK5._FALSE_AUTHORITIES != _FROZEN_FALSE_AUTHORITIES or
            RANK5.RESULT_FILE != _FROZEN_RESULT_FILE or
            RANK5.VALIDITY_FILE != _FROZEN_VALIDITY_FILE or
            RANK5.REPO != _FROZEN_REPO):
        raise BoundedRank5RealIntegrationRejected(
            "rank-five real harness production callpoint changed")


def _seal_callpoint_guard(core):
    def guard():
        if (
                _require_callpoints is not guard or
                _PRODUCTION_REQUIRE_CALLPOINTS is not guard or
                _require_callpoints_core is not core):
            raise BoundedRank5RealIntegrationRejected(
                "rank-five real harness guard binding changed")
        core()
    return guard


_require_callpoints = _seal_callpoint_guard(_require_callpoints_core)
_PRODUCTION_REQUIRE_CALLPOINTS = _require_callpoints


def _main_core(argv):
    parser = argparse.ArgumentParser(
        description="run the real complete released-L0 rank-five cohort")
    parser.add_argument("--run-real-rank5", action="store_true")
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--repo", default=_FROZEN_REPO)
    arguments = parser.parse_args(argv)
    if not arguments.run_real_rank5:
        parser.error("--run-real-rank5 is required; default is no run")

    repo, commit = _PRODUCTION_REQUIRE_CLEAN_EXACT_COMMIT(arguments.repo)
    _PRODUCTION_REQUIRE_REPOSITORY(repo)
    environment = _PRODUCTION_SOURCE_BLIND_ENVIRONMENT(os.environ)
    _PRODUCTION_REQUIRE_JULIA_PROJECT(environment, repo)
    output = _PRODUCTION_REQUIRE_FRESH_EXTERNAL_OUTPUT(
        arguments.output_dir, repo)

    before_self, before_children = _PRODUCTION_USAGE_SNAPSHOT()
    started = time.monotonic()
    result = _PRODUCTION_RUN(
        output_dir=output, repo=repo, environment=environment)
    wall_seconds = time.monotonic() - started
    after_self, after_children = _PRODUCTION_USAGE_SNAPSHOT()

    result_path = os.path.join(output, _FROZEN_RESULT_FILE)
    validity_path = os.path.join(output, _FROZEN_VALIDITY_FILE)
    reopened_result, result_raw = _PRODUCTION_LOAD_EXACT(
        result_path, "real rank-five result")
    validity, validity_raw = _PRODUCTION_LOAD_EXACT(
        validity_path, "real rank-five validity freeze")
    if (
            reopened_result != result or
            result_raw != _PRODUCTION_CANONICAL_BYTES(result) or
            validity_raw != _PRODUCTION_CANONICAL_BYTES(validity)):
        _PRODUCTION_REJECT(
            "rank-five real persistence changed canonical bytes")
    _PRODUCTION_VALIDATE_RESULT(result, result_root=output, repo=repo)
    _PRODUCTION_ASSERT_COMPLETE_RESULT(result, validity)
    _PRODUCTION_REQUIRE_SAME_CLEAN_COMMIT(repo, commit)

    print(
        "causal_discovery_bounded_rank5_runner_real_integration: PASS "
        "commit=%s result_sha256=%s records=16 nonzero_N=620 "
        "identity_occurrences=%d wall_seconds=%.6f user_cpu_seconds=%.6f "
        "system_cpu_seconds=%.6f max_rss_platform_units=%d swaps=%d; "
        "telemetry verdict-inert, own canon and three databases not "
        "evaluated, all higher authorities false" % (
            commit, _PRODUCTION_SHA256(result_raw).hexdigest(),
            len(result["body"]["identity_occurrences"]), wall_seconds,
            (after_self.ru_utime + after_children.ru_utime -
             before_self.ru_utime - before_children.ru_utime),
            (after_self.ru_stime + after_children.ru_stime -
             before_self.ru_stime - before_children.ru_stime),
            max(after_self.ru_maxrss, after_children.ru_maxrss),
            (after_self.ru_nswap + after_children.ru_nswap -
             before_self.ru_nswap - before_children.ru_nswap)))
    return 0


_PRODUCTION_MAIN_CORE = _main_core


def _seal_public_main(core, guard):
    def public(argv=None):
        if (
                main is not public or
                _PRODUCTION_MAIN is not public or
                _main_core is not core or
                _PRODUCTION_MAIN_CORE is not core or
                _require_callpoints is not guard or
                _PRODUCTION_REQUIRE_CALLPOINTS is not guard):
            raise BoundedRank5RealIntegrationRejected(
                "rank-five real harness public main binding changed")
        guard()
        return core(argv)
    return public


main = _seal_public_main(_PRODUCTION_MAIN_CORE, _PRODUCTION_REQUIRE_CALLPOINTS)
main.__name__ = "main"
_PRODUCTION_MAIN = main


if __name__ == "__main__":
    raise SystemExit(_PRODUCTION_MAIN())
