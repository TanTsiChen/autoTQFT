#!/usr/bin/env python3
"""Real rank<=2 candidate x frozen three-database action integration.

This non-routine harness consumes one already-produced bounded-rank2 pilot
result and one already-frozen 3,848-occurrence reference scope.  It executes
the production action dossier once, then performs its durable validation once.
The build and durable replay each reopen the pilot and scope once; the full
build-plus-replay integration therefore reopens each input twice in total.
Run it only from a clean exact committed copy, with already-frozen input
artifacts and a fresh output root outside the repository.

The harness establishes only rank-mismatch and empty complete labelled-N
fibre necessary exclusions, plus typed unresolved dispositions.  It grants no
exact-positive, equivalence, database-unmatched, novelty, admission, release,
writer, or product authority.
"""

import argparse
import os
import subprocess

import canonical_identity as CI
import solver_verifier_rank2_three_database_action_executor as ACTION


EXPECTED_CANDIDATE_OCCURRENCE_COUNT = 9
EXPECTED_REFERENCE_OCCURRENCE_COUNT = 3848
IMPORTED_REPO = ACTION.REPO
PILOT_RESULT_FILE = ACTION.PILOT.RESULT_FILE
DOSSIER_FILE = ACTION.DOSSIER_FILE

_PRODUCTION_REQUIRE_REPOSITORY = ACTION._require_repository
_PRODUCTION_ACTION_RUN = ACTION.run
_PRODUCTION_ACTION_REOPEN = ACTION._load_exact
_PRODUCTION_ACTION_VALIDATE = ACTION.validate_dossier
_PRODUCTION_CANONICAL_BYTES = CI.canonical_bytes
_PRODUCTION_FALSE_AUTHORITIES = ACTION._FALSE_AUTHORITIES
_PRODUCTION_EXTERNAL_CALLPOINTS = (
    _PRODUCTION_REQUIRE_REPOSITORY,
    _PRODUCTION_ACTION_RUN,
    _PRODUCTION_ACTION_REOPEN,
    _PRODUCTION_ACTION_VALIDATE,
    _PRODUCTION_CANONICAL_BYTES,
)


class Rank2ThreeDatabaseActionIntegrationRejected(AssertionError):
    """The real integration lost its exact claim-scoped contract."""


def _git(arguments, repo):
    completed = subprocess.run(
        ["git", *arguments], cwd=repo, check=False,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if completed.returncode:
        raise Rank2ThreeDatabaseActionIntegrationRejected(
            "action integration could not inspect git state")
    return completed.stdout.strip()


def _require_clean_exact_commit(repo):
    porcelain = _PRODUCTION_GIT([
        "status", "--porcelain=v2", "--branch", "--untracked-files=all",
    ], repo)
    rows = porcelain.splitlines()
    commits = [
        row.removeprefix("# branch.oid ")
        for row in rows if row.startswith("# branch.oid ")]
    dirty = [row for row in rows if not row.startswith("# ")]
    if len(commits) != 1 or len(commits[0]) != 40 or dirty:
        raise Rank2ThreeDatabaseActionIntegrationRejected(
            "action integration requires a clean exact committed copy")
    return commits[0]


def _require_same_clean_commit(repo, expected):
    commit = _PRODUCTION_REQUIRE_CLEAN(repo)
    if commit != expected:
        raise Rank2ThreeDatabaseActionIntegrationRejected(
            "action integration checkout drifted during execution")


def _within(base, path):
    try:
        return os.path.commonpath([base, path]) == base
    except ValueError:
        return False


def _fresh_output_root(path, repo):
    direct = os.path.abspath(path)
    resolved = os.path.realpath(path)
    repo = os.path.realpath(repo)
    if _within(repo, direct) or _within(repo, resolved):
        raise Rank2ThreeDatabaseActionIntegrationRejected(
            "action integration output must remain outside the repository")
    if os.path.lexists(direct):
        raise Rank2ThreeDatabaseActionIntegrationRejected(
            "action integration output root must be create-new")
    parent = os.path.realpath(os.path.dirname(direct))
    if not os.path.isdir(parent):
        raise Rank2ThreeDatabaseActionIntegrationRejected(
            "action integration output parent is unavailable")
    os.mkdir(direct)
    return os.path.realpath(direct)


def _artifact_roots(arguments):
    return {
        "anyonwiki": arguments.anyonwiki_artifact_root,
        "gannon_hoehn": arguments.gannon_hoehn_artifact_root,
        "kac": arguments.kac_artifact_root,
    }


def _assert_claim_boundary(document):
    body = document["body"]
    coverage = body["coverage"]
    topology = body["execution_topology"]
    if (
            coverage["candidate_occurrence_count"] !=
                EXPECTED_CANDIDATE_OCCURRENCE_COUNT or
            coverage["reference_occurrence_count"] !=
                EXPECTED_REFERENCE_OCCURRENCE_COUNT or
            coverage["cartesian_occurrence_pair_count"] !=
                EXPECTED_CANDIDATE_OCCURRENCE_COUNT *
                EXPECTED_REFERENCE_OCCURRENCE_COUNT or
            coverage[
                "every_candidate_reference_occurrence_accounted_exactly_once"]
                is not True or
            coverage["occurrence_multiplicity_preserved"] is not True or
            coverage["expanded_occurrence_pairs_materialized"] is not False):
        raise Rank2ThreeDatabaseActionIntegrationRejected(
            "action integration lost complete factorized occurrence coverage")
    if (
            topology["candidate_result_full_reopen_count"] != 1 or
            topology["reference_scope_reopen_count"] != 1 or
            topology["reference_invariant_artifact_reopen_count"] < 1 or
            topology["complete_n_unique_pair_execution_count"] !=
                len(body["complete_n_fibre_receipts"]) or
            topology["complete_n_pair_execution_per_occurrence"] is not False or
            topology["candidate_c4_execution_count"] != 0 or
            topology["candidate_c5_execution_count"] != 0 or
            topology["candidate_julia_sp2_execution_count"] != 0 or
            topology["reference_scope_or_index_rebuild_count"] != 0 or
            topology[
                "all_pair_results_completed_before_dossier_construction"]
                is not True):
        raise Rank2ThreeDatabaseActionIntegrationRejected(
            "action integration execution topology changed")
    if (
            body["scoped_exact_necessary_exclusion_authority"] is not True or
            body["standalone_without_bound_inputs_authority"] is not False or
            body["claim_boundaries"]["exact_positive_allowed"] is not False or
            any(body[field] for field in _PRODUCTION_FALSE_AUTHORITIES) or
            any(row["body"]["exact_positive_allowed"] for row in
                body["rank_mismatch_receipts"]) or
            any(row["body"]["exact_positive_allowed"] for row in
                body["complete_n_fibre_receipts"]) or
            any(row["exact_positive_allowed"] for row in
                body["typed_unresolved_action_groups"])):
        raise Rank2ThreeDatabaseActionIntegrationRejected(
            "action integration exceeded its necessary-exclusion authority")


_PRODUCTION_GIT = _git
_PRODUCTION_REQUIRE_CLEAN = _require_clean_exact_commit
_PRODUCTION_REQUIRE_SAME = _require_same_clean_commit
_PRODUCTION_FRESH_OUTPUT = _fresh_output_root
_PRODUCTION_ARTIFACT_ROOTS = _artifact_roots
_PRODUCTION_ASSERT_CLAIM = _assert_claim_boundary
_PRODUCTION_INTERNAL_CALLPOINTS = (
    _PRODUCTION_GIT,
    _PRODUCTION_REQUIRE_CLEAN,
    _PRODUCTION_REQUIRE_SAME,
    _PRODUCTION_FRESH_OUTPUT,
    _PRODUCTION_ARTIFACT_ROOTS,
    _PRODUCTION_ASSERT_CLAIM,
)


def _require_production_callpoints(
        _external_expected=_PRODUCTION_EXTERNAL_CALLPOINTS,
        _internal_expected=_PRODUCTION_INTERNAL_CALLPOINTS,
        _false_authorities_expected=_PRODUCTION_FALSE_AUTHORITIES):
    external_current = (
        ACTION._require_repository,
        ACTION.run,
        ACTION._load_exact,
        ACTION.validate_dossier,
        CI.canonical_bytes,
    )
    external_aliases = (
        _PRODUCTION_REQUIRE_REPOSITORY,
        _PRODUCTION_ACTION_RUN,
        _PRODUCTION_ACTION_REOPEN,
        _PRODUCTION_ACTION_VALIDATE,
        _PRODUCTION_CANONICAL_BYTES,
    )
    internal_current = (
        _git,
        _require_clean_exact_commit,
        _require_same_clean_commit,
        _fresh_output_root,
        _artifact_roots,
        _assert_claim_boundary,
    )
    internal_aliases = (
        _PRODUCTION_GIT,
        _PRODUCTION_REQUIRE_CLEAN,
        _PRODUCTION_REQUIRE_SAME,
        _PRODUCTION_FRESH_OUTPUT,
        _PRODUCTION_ARTIFACT_ROOTS,
        _PRODUCTION_ASSERT_CLAIM,
    )
    if (
            len(external_current) != len(_external_expected) or
            len(external_aliases) != len(_external_expected) or
            len(internal_current) != len(_internal_expected) or
            len(internal_aliases) != len(_internal_expected) or
            any(current is not expected for current, expected in zip(
                external_current, _external_expected)) or
            any(alias is not expected for alias, expected in zip(
                external_aliases, _external_expected)) or
            any(current is not expected for current, expected in zip(
                internal_current, _internal_expected)) or
            any(alias is not expected for alias, expected in zip(
                internal_aliases, _internal_expected)) or
            ACTION._FALSE_AUTHORITIES is not _false_authorities_expected or
            _PRODUCTION_FALSE_AUTHORITIES is not
                _false_authorities_expected):
        raise Rank2ThreeDatabaseActionIntegrationRejected(
            "action integration production callpoint binding changed")


def main(argv=None):
    parser = argparse.ArgumentParser(description=(
        "run the real frozen rank<=2 candidate x three-database actions"))
    parser.add_argument("--candidate-result-root", required=True)
    parser.add_argument("--reference-scope", required=True)
    parser.add_argument("--anyonwiki-artifact-root", required=True)
    parser.add_argument("--gannon-hoehn-artifact-root", required=True)
    parser.add_argument("--kac-artifact-root", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--repo", default=IMPORTED_REPO)
    parser.add_argument(
        "--run-real-actions", action="store_true",
        help="acknowledge the non-routine 9 x 3,848 scientific integration")
    arguments = parser.parse_args(argv)
    if arguments.run_real_actions is not True:
        parser.error("--run-real-actions is required")

    _require_production_callpoints()
    repo = _PRODUCTION_REQUIRE_REPOSITORY(arguments.repo)
    commit = _PRODUCTION_REQUIRE_CLEAN(repo)
    output_root = _PRODUCTION_FRESH_OUTPUT(arguments.output_dir, repo)
    candidate_root = os.path.realpath(arguments.candidate_result_root)
    candidate_path = os.path.join(candidate_root, PILOT_RESULT_FILE)
    artifact_roots = _PRODUCTION_ARTIFACT_ROOTS(arguments)
    output_path = os.path.join(output_root, DOSSIER_FILE)

    document = _PRODUCTION_ACTION_RUN(
        candidate_result_path=candidate_path,
        candidate_result_root=candidate_root,
        reference_scope_path=arguments.reference_scope,
        artifact_roots=artifact_roots,
        output_path=output_path,
        repo=repo)
    reopened, raw = _PRODUCTION_ACTION_REOPEN(
        output_path, "published rank2 three-database action dossier")
    if raw != _PRODUCTION_CANONICAL_BYTES(document) or reopened != document:
        raise Rank2ThreeDatabaseActionIntegrationRejected(
            "published action dossier changed at exact reopen")
    if _PRODUCTION_ACTION_VALIDATE(
            reopened,
            candidate_result_path=candidate_path,
            candidate_result_root=candidate_root,
            reference_scope_path=arguments.reference_scope,
            artifact_roots=artifact_roots,
            repo=repo) != reopened:
        raise Rank2ThreeDatabaseActionIntegrationRejected(
            "durable action-dossier replay changed exact bytes")
    _PRODUCTION_ASSERT_CLAIM(reopened)
    _PRODUCTION_REQUIRE_SAME(repo, commit)

    body = reopened["body"]
    print(
        "solver_verifier_rank2_three_database_action_integration: PASS "
        "commit=%s dossier=%s candidate_occurrences=9 "
        "reference_occurrences=3848 occurrence_pairs=34632 "
        "build_candidate_reopens=1 build_scope_reopens=1 "
        "durable_replay_candidate_reopens=1 durable_replay_scope_reopens=1 "
        "combined_candidate_reopens=2 combined_scope_reopens=2 "
        "unique_fibres=%d exact_positive=false c4=0 c5=0 julia_sp2=0 "
        "all_higher_authorities=false" % (
            commit, reopened["dossier_id"], body["execution_topology"][
                "complete_n_unique_pair_execution_count"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
