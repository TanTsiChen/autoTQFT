#!/usr/bin/env python3
"""Explicit read-only validation harness for the rank-four resume plan.

This harness validates the interrupted attempt store and its process-local
continuation capability.  It never launches the proposer, verifier, Julia,
SP2, or a continuation, and it writes no checkpoint or output directory.  It
is not a fresh-output resume executor and cannot establish that a continuation
was run, that retry attempt 46 was published, or that the remaining cohort was
completed.
"""

from __future__ import annotations

import argparse
import hashlib
import os
import re
import resource
import stat
import subprocess
import time

import canonical_identity as CI
import causal_discovery_bounded_rank4_resume as RESUME


_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
_FROZEN_REPOSITORY_ROOT = os.path.realpath(REPO)
_COMMIT = re.compile(r"^[0-9a-f]{40}$")


class BoundedRank4ResumeIntegrationRejected(RuntimeError):
    """The exact read-only integration boundary changed."""


def _reject(message):
    raise BoundedRank4ResumeIntegrationRejected(message)


def _require_repository(repo=REPO, _expected=_FROZEN_REPOSITORY_ROOT):
    try:
        root = os.path.realpath(os.fspath(repo))
        expected_file = os.path.join(
            _expected, "prototype",
            "causal_discovery_bounded_rank4_resume_real_integration.py")
    except (TypeError, ValueError) as exc:
        raise BoundedRank4ResumeIntegrationRejected(
            "rank-four resume integration repository is malformed") from exc
    if (
            root != _expected or os.path.realpath(REPO) != _expected or
            os.path.realpath(RESUME.REPO) != _expected or
            os.path.realpath(__file__) != expected_file):
        _reject("rank-four resume integration repository binding changed")
    return root


def _git(repo, *arguments):
    completed = _PRODUCTION_SUBPROCESS_RUN(
        ["git", "-C", repo, *arguments], stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        check=False)
    if completed.returncode != 0:
        _reject("rank-four resume integration Git query failed")
    return completed.stdout


def _require_clean_exact_commit(repo, expected_commit):
    if type(expected_commit) is not str or not _COMMIT.fullmatch(
            expected_commit):
        _reject("rank-four resume expected commit is not exact")
    head = _PRODUCTION_GIT(repo, "rev-parse", "HEAD").strip()
    if head != expected_commit:
        _reject("rank-four resume checkout does not match expected commit")
    status = _PRODUCTION_GIT(
        repo, "status", "--porcelain=v1", "--untracked-files=all")
    if status:
        _reject("rank-four resume checkout is not clean")
    return head


def _read_only_tree_fingerprint(path, repo):
    try:
        direct = os.path.abspath(os.fspath(path))
        root = os.path.realpath(direct)
    except (TypeError, ValueError) as exc:
        raise BoundedRank4ResumeIntegrationRejected(
            "rank-four interrupted path is malformed") from exc
    if (
            direct != root or os.path.islink(direct) or
            not os.path.isdir(direct) or
            os.path.commonpath([repo, root]) == repo):
        _reject("rank-four interrupted path is absent, linked, or in repo")
    rows = []
    for current, directories, files in os.walk(root, topdown=True):
        directories.sort()
        files.sort()
        relative_root = os.path.relpath(current, root)
        if relative_root == ".":
            relative_root = ""
        for name in directories:
            child = os.path.join(current, name)
            metadata = os.lstat(child)
            if stat.S_ISLNK(metadata.st_mode) or not stat.S_ISDIR(
                    metadata.st_mode):
                _reject("rank-four interrupted directory traverses a link")
            rows.append({
                "path": os.path.join(relative_root, name),
                "kind": "directory",
                "byte_count": 0,
                "sha256": None,
            })
        for name in files:
            child = os.path.join(current, name)
            metadata = os.lstat(child)
            if stat.S_ISLNK(metadata.st_mode) or not stat.S_ISREG(
                    metadata.st_mode):
                _reject("rank-four interrupted file is not regular")
            with open(child, "rb") as handle:
                raw = handle.read()
            rows.append({
                "path": os.path.join(relative_root, name),
                "kind": "file",
                "byte_count": len(raw),
                "sha256": _PRODUCTION_HASHLIB_SHA256(raw).hexdigest(),
            })
    raw = _PRODUCTION_CI_CANONICAL_BYTES(rows)
    return {
        "entry_count": len(rows),
        "tree_sha256": _PRODUCTION_HASHLIB_SHA256(raw).hexdigest(),
    }


def _argument_parser():
    parser = argparse.ArgumentParser(
        description=(
            "read-only exact validation of the interrupted rank-four resume "
            "plan; not a continuation or fresh-output executor"))
    parser.add_argument("--repo", default=REPO)
    parser.add_argument("--expected-commit", required=True)
    parser.add_argument("--interrupted-output", required=True)
    parser.add_argument(
        "--validate-resume-plan", action="store_true",
        help=(
            "explicitly authorize the read-only 45-attempt deep replay; "
            "this cannot launch Julia, create fresh output, or resume search"))
    return parser


_PRODUCTION_HASHLIB_SHA256 = hashlib.sha256
_PRODUCTION_CI_CANONICAL_BYTES = CI.canonical_bytes
_PRODUCTION_SUBPROCESS_RUN = subprocess.run
_PRODUCTION_RESOURCE_GETRUSAGE = resource.getrusage
_PRODUCTION_TIME_PERF_COUNTER_NS = time.perf_counter_ns
_PRODUCTION_TIME_PROCESS_TIME_NS = time.process_time_ns
_PRODUCTION_RESUME_BUILD = RESUME.build_resume_checkpoint
_PRODUCTION_RESUME_VALIDATE = RESUME.validate_resume_checkpoint
_PRODUCTION_RESUME_REQUIRE_REPOSITORY = RESUME._require_repository
_PRODUCTION_REQUIRE_REPOSITORY = _require_repository
_PRODUCTION_GIT = _git
_PRODUCTION_REQUIRE_CLEAN_EXACT_COMMIT = _require_clean_exact_commit
_PRODUCTION_TREE_FINGERPRINT = _read_only_tree_fingerprint
_PRODUCTION_ARGUMENT_PARSER = _argument_parser

_EXTERNAL_EXPECTED = (
    _PRODUCTION_HASHLIB_SHA256,
    _PRODUCTION_CI_CANONICAL_BYTES,
    _PRODUCTION_SUBPROCESS_RUN,
    _PRODUCTION_RESOURCE_GETRUSAGE,
    _PRODUCTION_TIME_PERF_COUNTER_NS,
    _PRODUCTION_TIME_PROCESS_TIME_NS,
    _PRODUCTION_RESUME_BUILD,
    _PRODUCTION_RESUME_VALIDATE,
    _PRODUCTION_RESUME_REQUIRE_REPOSITORY,
)
_INTERNAL_EXPECTED = (
    _reject, _require_repository, _git, _require_clean_exact_commit,
    _read_only_tree_fingerprint, _argument_parser,
)


def _make_guard(external_expected, internal_expected):
    frozen_external = tuple(external_expected)
    frozen_internal = tuple(internal_expected)

    def guard(_self=None):
        if _self is not guard:
            _reject("rank-four resume integration guard is not self-bound")
        direct_external = (
            hashlib.sha256,
            CI.canonical_bytes,
            subprocess.run,
            resource.getrusage,
            time.perf_counter_ns,
            time.process_time_ns,
            RESUME.build_resume_checkpoint,
            RESUME.validate_resume_checkpoint,
            RESUME._require_repository,
        )
        alias_external = (
            _PRODUCTION_HASHLIB_SHA256,
            _PRODUCTION_CI_CANONICAL_BYTES,
            _PRODUCTION_SUBPROCESS_RUN,
            _PRODUCTION_RESOURCE_GETRUSAGE,
            _PRODUCTION_TIME_PERF_COUNTER_NS,
            _PRODUCTION_TIME_PROCESS_TIME_NS,
            _PRODUCTION_RESUME_BUILD,
            _PRODUCTION_RESUME_VALIDATE,
            _PRODUCTION_RESUME_REQUIRE_REPOSITORY,
        )
        direct_internal = (
            _reject, _require_repository, _git,
            _require_clean_exact_commit, _read_only_tree_fingerprint,
            _argument_parser,
        )
        alias_internal = (
            _reject, _PRODUCTION_REQUIRE_REPOSITORY, _PRODUCTION_GIT,
            _PRODUCTION_REQUIRE_CLEAN_EXACT_COMMIT,
            _PRODUCTION_TREE_FINGERPRINT, _PRODUCTION_ARGUMENT_PARSER,
        )
        if (
                len(direct_external) != len(frozen_external) or
                len(alias_external) != len(frozen_external) or
                len(direct_internal) != len(frozen_internal) or
                len(alias_internal) != len(frozen_internal) or
                any(current is not expected for current, expected in zip(
                    direct_external, frozen_external)) or
                any(current is not expected for current, expected in zip(
                    alias_external, frozen_external)) or
                any(current is not expected for current, expected in zip(
                    direct_internal, frozen_internal)) or
                any(current is not expected for current, expected in zip(
                    alias_internal, frozen_internal))):
            _reject("rank-four resume integration callpoint binding changed")

    return guard


_PUBLIC_GUARD = _make_guard(_EXTERNAL_EXPECTED, _INTERNAL_EXPECTED)
_PRODUCTION_PUBLIC_GUARD = _PUBLIC_GUARD


def _require_callpoints(_guard=_PUBLIC_GUARD):
    if (
            _PUBLIC_GUARD is not _guard or
            _PRODUCTION_PUBLIC_GUARD is not _guard):
        _reject("rank-four resume integration public guard was reminted")
    _guard(_guard)


_PRODUCTION_REQUIRE_CALLPOINTS = _require_callpoints


def _main_core(argv=None):
    parser = _PRODUCTION_ARGUMENT_PARSER()
    arguments = parser.parse_args(argv)
    if not arguments.validate_resume_plan:
        parser.error(
            "--validate-resume-plan is required; default is no run")

    repo = _PRODUCTION_REQUIRE_REPOSITORY(arguments.repo)
    _PRODUCTION_RESUME_REQUIRE_REPOSITORY(repo)
    commit = _PRODUCTION_REQUIRE_CLEAN_EXACT_COMMIT(
        repo, arguments.expected_commit)
    before = _PRODUCTION_TREE_FINGERPRINT(
        arguments.interrupted_output, repo)
    usage_before = _PRODUCTION_RESOURCE_GETRUSAGE(resource.RUSAGE_SELF)
    wall_started = _PRODUCTION_TIME_PERF_COUNTER_NS()
    cpu_started = _PRODUCTION_TIME_PROCESS_TIME_NS()
    checkpoint, capability = _PRODUCTION_RESUME_BUILD(
        arguments.interrupted_output, repo=repo)
    _PRODUCTION_RESUME_VALIDATE(
        checkpoint, interrupted_output=arguments.interrupted_output,
        repo=repo)
    wall_elapsed = _PRODUCTION_TIME_PERF_COUNTER_NS() - wall_started
    cpu_elapsed = _PRODUCTION_TIME_PROCESS_TIME_NS() - cpu_started
    usage_after = _PRODUCTION_RESOURCE_GETRUSAGE(resource.RUSAGE_SELF)
    after = _PRODUCTION_TREE_FINGERPRINT(
        arguments.interrupted_output, repo)
    if before != after:
        _reject("rank-four interrupted store changed during read-only replay")
    _PRODUCTION_REQUIRE_CLEAN_EXACT_COMMIT(repo, commit)
    body = checkpoint["body"]
    if (
            capability.next_global_request_ordinal != 46 or
            body["interrupted_prefix"]["completed_request_count"] != 44 or
            body["nonterminal_request"]["global_request_ordinal"] != 45 or
            body["nonterminal_request"]["ring_id"] != "R4_005" or
            body["continuation_executed"] is not False or
            body["resume_output_created"] is not False or
            body["checkpoint_persisted"] is not False or
            any(value is not False for name, value in body.items()
                if name.endswith("_authority"))):
        _reject("rank-four resume checkpoint changed its no-authority scope")

    print(
        "causal_discovery_bounded_rank4_resume_plan_validation=PASS "
        "commit=%s checkpoint_id=%s attempts=45 closed=44 "
        "nonterminal_global_ordinal=45 next_operational_ordinal=46 "
        "retry_scientific_ordinal=45 next_ring=R4_005 "
        "executable_resume_implemented=false fresh_output_created=false "
        "failure_prefix_consumed=false retry_attempt_published=false "
        "remaining_scientific_mapping_executed=false "
        "final_differential_executed=false continuation_executed=false "
        "julia_launched=false scientific_receipts_recomputed=false "
        "tree_entries=%d tree_sha256=%s wall_nanoseconds_observed=%d "
        "cpu_nanoseconds_observed=%d max_rss_native_units_before=%d "
        "max_rss_native_units_after=%d verdict_inert_telemetry=true "
        "scientific_authority=false result_authority=false "
        "release_authority=false product_authority=false" % (
            commit, checkpoint["resume_checkpoint_id"],
            before["entry_count"], before["tree_sha256"], wall_elapsed,
            cpu_elapsed, int(usage_before.ru_maxrss),
            int(usage_after.ru_maxrss)))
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
            _reject("rank-four resume integration public main changed")
        guard()
        return core(argv)
    return public


main = _seal_public_main(
    _PRODUCTION_MAIN_CORE, _PRODUCTION_REQUIRE_CALLPOINTS)
main.__name__ = "main"
_PRODUCTION_MAIN = main


if __name__ == "__main__":
    raise SystemExit(_PRODUCTION_MAIN())
