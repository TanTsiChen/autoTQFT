#!/usr/bin/env python3
"""Default-unrun real rank-three candidate x three-database action harness.

Run only from a clean exact committed copy, with the pinned rank-three result,
the frozen 3,848-occurrence scope, its three invariant roots, and a fresh
external output directory.  The build and durable validation each reopen the
candidate and scope once and execute or replay each of sixteen unique exact-N
pairs once.  This harness grants only necessary exclusions and typed
unresolved actions; it grants no exact positive or higher authority.
"""

from __future__ import annotations

import argparse
import hashlib
import os
import subprocess

import canonical_identity as CI
import solver_verifier_bounded_candidate_batch as BATCH
import solver_verifier_bounded_three_database_action_executor as ACTION


IMPORTED_REPO = ACTION.REPO
_SOURCE_IDS = tuple(ACTION._SOURCE_IDS)

_PRODUCTION_REQUIRE_REPOSITORY = ACTION._require_repository
_PRODUCTION_ACTION_RUN = ACTION.run
_PRODUCTION_ACTION_LOAD = ACTION._load_exact
_PRODUCTION_ACTION_VALIDATE = ACTION.validate_dossier
_PRODUCTION_CANONICAL_BYTES = CI.canonical_bytes
_PRODUCTION_EXTERNAL_CALLPOINTS = (
    _PRODUCTION_REQUIRE_REPOSITORY,
    _PRODUCTION_ACTION_RUN,
    _PRODUCTION_ACTION_LOAD,
    _PRODUCTION_ACTION_VALIDATE,
    _PRODUCTION_CANONICAL_BYTES,
)


class BoundedRank3ThreeDatabaseActionIntegrationRejected(AssertionError):
    """The real integration lost its exact claim-scoped contract."""


def _git(arguments, repo):
    completed = subprocess.run(
        ["git", *arguments], cwd=repo, check=False,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if completed.returncode:
        raise BoundedRank3ThreeDatabaseActionIntegrationRejected(
            "rank-three action integration could not inspect git state")
    return completed.stdout.strip()


def _require_clean_exact_commit(repo):
    porcelain = _PRODUCTION_GIT([
        "status", "--porcelain=v2", "--branch", "--untracked-files=all",
    ], repo)
    rows = porcelain.splitlines()
    commits = [row.removeprefix("# branch.oid ")
               for row in rows if row.startswith("# branch.oid ")]
    dirty = [row for row in rows if not row.startswith("# ")]
    if len(commits) != 1 or len(commits[0]) != 40 or dirty:
        raise BoundedRank3ThreeDatabaseActionIntegrationRejected(
            "rank-three action integration requires a clean exact commit")
    return commits[0]


def _require_same_clean_commit(repo, expected):
    if _PRODUCTION_REQUIRE_CLEAN(repo) != expected:
        raise BoundedRank3ThreeDatabaseActionIntegrationRejected(
            "rank-three action integration checkout drifted during execution")


def _within(base, path):
    try:
        return os.path.commonpath([base, path]) == base
    except ValueError:
        return False


def _resolve_existing(path, label, *, directory):
    try:
        direct = os.path.abspath(os.fspath(path))
        resolved = os.path.realpath(direct)
    except (TypeError, ValueError) as exc:
        raise BoundedRank3ThreeDatabaseActionIntegrationRejected(
            label + " path is malformed") from exc
    predicate = os.path.isdir if directory else os.path.isfile
    if direct != resolved or os.path.islink(direct) or not predicate(resolved):
        raise BoundedRank3ThreeDatabaseActionIntegrationRejected(
            label + " must be an existing real " +
            ("directory" if directory else "file"))
    return resolved


def _fresh_output_root(path, protected):
    direct = os.path.abspath(path)
    parent = os.path.realpath(os.path.dirname(direct))
    resolved = os.path.join(parent, os.path.basename(direct))
    if not os.path.isdir(parent) or os.path.lexists(direct):
        raise BoundedRank3ThreeDatabaseActionIntegrationRejected(
            "rank-three action output root must be create-new")
    if any(_within(root, resolved) or _within(resolved, root)
           for root in protected):
        raise BoundedRank3ThreeDatabaseActionIntegrationRejected(
            "rank-three action output must be isolated from code and inputs")
    os.mkdir(resolved)
    return resolved


def _sha256_file(path):
    digest = hashlib.sha256()
    try:
        with open(path, "rb") as handle:
            while chunk := handle.read(1024 * 1024):
                digest.update(chunk)
    except OSError as exc:
        raise BoundedRank3ThreeDatabaseActionIntegrationRejected(
            "rank-three candidate bytes are unavailable") from exc
    return digest.hexdigest()


def _assert_claim_boundary(document):
    body = document["body"]
    coverage = body["coverage"]
    topology = body["execution_topology"]
    counts = coverage["disposition_occurrence_pair_counts"]
    fibre_total = sum(counts.get(status, 0) for status in (
        "NECESSARY_EXCLUSION_EMPTY_UNIT_FIXING_N_FIBRE",
        "UNRESOLVED_NONEMPTY_UNIT_FIXING_N_FIBRE"))
    if (
            body["candidate_profile"] != BATCH.PROFILE or
            len(body["candidate_occurrence_index"]) != 31 or
            [row["candidate_occurrence_ordinal"] for row in
             body["candidate_occurrence_index"]] != list(range(1, 32)) or
            [len(row["candidate_occurrence_ordinals"])
             for row in body["candidate_groups"]] != [16, 6, 6, 3] or
            coverage["candidate_occurrence_count"] != 31 or
            coverage["reference_occurrence_count"] != 3848 or
            coverage["cartesian_occurrence_pair_count"] != 119288 or
            sum(counts.values()) != 119288 or
            counts.get("NECESSARY_EXCLUSION_EXACT_RANK_MISMATCH") != 81499 or
            counts.get("NOT_APPLICABLE_NONCATEGORY_RECORD") != 20243 or
            counts.get("UNRESOLVED_KAC_REFERENCE_ROLE") != 13206 or
            counts.get("UNRESOLVED_COMPATIBLE_RANK_NO_COMPLETE_N") != 1240 or
            counts.get("UNRESOLVED_NO_EXACT_COMPARISON") != 682 or
            fibre_total != 2418):
        raise BoundedRank3ThreeDatabaseActionIntegrationRejected(
            "rank-three action lost its frozen occurrence denominator")
    if (
            topology["candidate_result_full_reopen_count"] != 1 or
            topology["reference_scope_reopen_count"] != 1 or
            topology["reference_invariant_artifact_reopen_count"] < 1 or
            topology["candidate_exact_n_group_count"] != 4 or
            topology["reference_complete_n_subject_group_count"] != 4 or
            topology["complete_n_unique_pair_execution_count"] != 16 or
            len(body["complete_n_fibre_receipts"]) != 16 or
            topology["complete_n_pair_execution_per_occurrence"] is not False or
            topology["candidate_c4_execution_count"] != 0 or
            topology["candidate_c5_execution_count"] != 0 or
            topology["candidate_julia_sp2_execution_count"] != 0 or
            topology["reference_scope_or_index_rebuild_count"] != 0 or
            topology[
                "all_pair_results_completed_before_dossier_construction"]
                is not True):
        raise BoundedRank3ThreeDatabaseActionIntegrationRejected(
            "rank-three action execution topology changed")
    if (
            body["scoped_exact_necessary_exclusion_authority"] is not True or
            body["standalone_without_bound_inputs_authority"] is not False or
            body["claim_boundaries"]["exact_positive_allowed"] is not False or
            any(body[field] for field in ACTION._FALSE_AUTHORITIES) or
            any(row["body"]["exact_positive_allowed"] for row in
                body["rank_mismatch_receipts"]) or
            any(row["body"]["exact_positive_allowed"] for row in
                body["complete_n_fibre_receipts"]) or
            any(row["exact_positive_allowed"] for row in
                body["typed_unresolved_action_groups"])):
        raise BoundedRank3ThreeDatabaseActionIntegrationRejected(
            "rank-three action exceeded necessary-exclusion authority")


_PRODUCTION_GIT = _git
_PRODUCTION_REQUIRE_CLEAN = _require_clean_exact_commit
_PRODUCTION_REQUIRE_SAME = _require_same_clean_commit
_PRODUCTION_RESOLVE_EXISTING = _resolve_existing
_PRODUCTION_FRESH_OUTPUT = _fresh_output_root
_PRODUCTION_SHA256_FILE = _sha256_file
_PRODUCTION_ASSERT_CLAIM = _assert_claim_boundary
_PRODUCTION_INTERNAL_CALLPOINTS = (
    _PRODUCTION_GIT,
    _PRODUCTION_REQUIRE_CLEAN,
    _PRODUCTION_REQUIRE_SAME,
    _PRODUCTION_RESOLVE_EXISTING,
    _PRODUCTION_FRESH_OUTPUT,
    _PRODUCTION_SHA256_FILE,
    _PRODUCTION_ASSERT_CLAIM,
)


def _require_production_callpoints(
        _external_expected=_PRODUCTION_EXTERNAL_CALLPOINTS,
        _internal_expected=_PRODUCTION_INTERNAL_CALLPOINTS):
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
        _PRODUCTION_ACTION_LOAD,
        _PRODUCTION_ACTION_VALIDATE,
        _PRODUCTION_CANONICAL_BYTES,
    )
    internal_current = (
        _git, _require_clean_exact_commit, _require_same_clean_commit,
        _resolve_existing, _fresh_output_root, _sha256_file,
        _assert_claim_boundary)
    internal_aliases = (
        _PRODUCTION_GIT, _PRODUCTION_REQUIRE_CLEAN,
        _PRODUCTION_REQUIRE_SAME, _PRODUCTION_RESOLVE_EXISTING,
        _PRODUCTION_FRESH_OUTPUT, _PRODUCTION_SHA256_FILE,
        _PRODUCTION_ASSERT_CLAIM)
    if (
            any(actual is not expected for actual, expected in zip(
                external_current, _external_expected)) or
            any(alias is not expected for alias, expected in zip(
                external_aliases, _external_expected)) or
            any(actual is not expected for actual, expected in zip(
                internal_current, _internal_expected)) or
            any(alias is not expected for alias, expected in zip(
                internal_aliases, _internal_expected))):
        raise BoundedRank3ThreeDatabaseActionIntegrationRejected(
            "rank-three action integration callpoint binding changed")


def main(argv=None):
    parser = argparse.ArgumentParser(description=(
        "run the pinned rank-three candidate x three-database actions"))
    parser.add_argument("--candidate-result-root", required=True)
    parser.add_argument("--reference-scope", required=True)
    parser.add_argument("--anyonwiki-artifact-root", required=True)
    parser.add_argument("--gannon-hoehn-artifact-root", required=True)
    parser.add_argument("--kac-artifact-root", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--repo", default=IMPORTED_REPO)
    parser.add_argument("--run-real-rank3-actions", action="store_true")
    arguments = parser.parse_args(argv)
    if not arguments.run_real_rank3_actions:
        raise BoundedRank3ThreeDatabaseActionIntegrationRejected(
            "real rank-three actions require --run-real-rank3-actions")
    _require_production_callpoints()
    repo = _PRODUCTION_REQUIRE_REPOSITORY(arguments.repo)
    commit = _PRODUCTION_REQUIRE_CLEAN(repo)
    candidate_root = _PRODUCTION_RESOLVE_EXISTING(
        arguments.candidate_result_root, "candidate result root",
        directory=True)
    candidate_path = _PRODUCTION_RESOLVE_EXISTING(
        os.path.join(candidate_root, BATCH.RANK3.RESULT_FILE),
        "candidate result", directory=False)
    scope_path = _PRODUCTION_RESOLVE_EXISTING(
        arguments.reference_scope, "reference scope", directory=False)
    artifact_roots = {
        "anyonwiki": _PRODUCTION_RESOLVE_EXISTING(
            arguments.anyonwiki_artifact_root, "AnyonWiki artifact root",
            directory=True),
        "gannon_hoehn": _PRODUCTION_RESOLVE_EXISTING(
            arguments.gannon_hoehn_artifact_root, "GHY artifact root",
            directory=True),
        "kac": _PRODUCTION_RESOLVE_EXISTING(
            arguments.kac_artifact_root, "Kac artifact root", directory=True),
    }
    if _PRODUCTION_SHA256_FILE(candidate_path) != BATCH.EXPECTED_RESULT_SHA256:
        raise BoundedRank3ThreeDatabaseActionIntegrationRejected(
            "candidate result differs from the registered exact bytes")
    protected = [
        os.path.realpath(repo), candidate_root,
        os.path.realpath(os.path.dirname(scope_path)),
        *artifact_roots.values(),
    ]
    output_root = _PRODUCTION_FRESH_OUTPUT(arguments.output_dir, protected)
    output_path = os.path.join(output_root, ACTION.DOSSIER_FILE)
    document = _PRODUCTION_ACTION_RUN(
        candidate_profile=BATCH.PROFILE,
        candidate_result_path=candidate_path,
        candidate_result_root=candidate_root,
        reference_scope_path=scope_path,
        artifact_roots=artifact_roots,
        output_path=output_path,
        repo=repo)
    _PRODUCTION_ASSERT_CLAIM(document)
    validated = _PRODUCTION_ACTION_VALIDATE(
        document,
        candidate_profile=BATCH.PROFILE,
        candidate_result_path=candidate_path,
        candidate_result_root=candidate_root,
        reference_scope_path=scope_path,
        artifact_roots=artifact_roots,
        repo=repo)
    if validated != document:
        raise BoundedRank3ThreeDatabaseActionIntegrationRejected(
            "durable rank-three action validation changed the dossier")
    reopened, raw = _PRODUCTION_ACTION_LOAD(
        output_path, "rank-three action dossier")
    if reopened != document or raw != _PRODUCTION_CANONICAL_BYTES(document):
        raise BoundedRank3ThreeDatabaseActionIntegrationRejected(
            "rank-three action dossier changed after publication")
    _PRODUCTION_REQUIRE_SAME(repo, commit)
    print(
        "bounded_rank3_three_database_action_integration=PASS "
        "commit=%s candidate_result_id=%s candidate_occurrences=31 "
        "reference_occurrences=3848 occurrence_pairs=119288 "
        "unique_fibre_pairs=16 build_candidate_scope_reopens=1/1 "
        "durable_candidate_scope_reopens=1/1 c4=0 c5=0 julia_sp2=0 "
        "exact_positive=false" %
        (commit, document["body"]["candidate_result"]["artifact_id"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
