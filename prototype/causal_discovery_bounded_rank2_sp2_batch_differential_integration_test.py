#!/usr/bin/env python3
"""Claim-scoped real rank<=2 singleton-versus-batch SP2 differential.

This development harness performs the released-L0 rank-one/two search and
validity freeze exactly once.  It retains the nine live archive-qualified
F/R occurrence capabilities, evaluates the retained development singleton
route nine times as the oracle, and evaluates the batch route once.  It grants
no persistence, admission, or release authority.

Run this only from a clean exact committed copy with a fresh output path.  It
requires that output path to resolve outside the repository and observes the
same clean commit again before PASS.  It is intentionally absent from routine
focused and pre-push checks.
"""

import argparse
import os
import subprocess
import sys

import canonical_identity as CI
import causal_discovery_bounded_rank2_pilot as PILOT
import solver_verifier_braided_child_executor as CHILD
import solver_verifier_causal_category_attempt as ATTEMPT
import solver_verifier_causal_survivor_identity as IDENTITY
import solver_verifier_object_executor as OBJECT


EXPECTED_OCCURRENCE_COUNT = 9
EXPECTED_SEARCH_C4_EVALUATION_COUNT = 5
EXPECTED_SEARCH_C5_EVALUATION_COUNT = 9


class BoundedRank2SP2BatchDifferentialRejected(AssertionError):
    """The development differential lost its exact claim-scoped contract."""


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _require_execution_roots(repo, environment):
    if type(repo) is not str or not repo:
        raise BoundedRank2SP2BatchDifferentialRejected(
            "rank-two SP2 differential repository root is absent")
    requested_repo = os.path.realpath(repo)
    pilot_repo = os.path.realpath(PILOT.REPO)
    identity_repo = os.path.realpath(IDENTITY._REPO)
    try:
        project = environment.get("JULIA_VERIFY_PROJECT", "").strip()
    except AttributeError as exc:
        raise BoundedRank2SP2BatchDifferentialRejected(
            "rank-two SP2 differential environment is malformed") from exc
    expected_project = os.path.realpath(
        os.path.join(pilot_repo, "prototype", "jl"))
    if (
            requested_repo != pilot_repo or
            identity_repo != pilot_repo or
            not project or
            os.path.realpath(project) != expected_project):
        raise BoundedRank2SP2BatchDifferentialRejected(
            "rank-two SP2 differential execution roots disagree")
    return pilot_repo


def _git(arguments, repo):
    completed = subprocess.run(
        ["git", *arguments], cwd=repo, check=False,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if completed.returncode:
        raise RuntimeError(
            "rank-two SP2 differential could not inspect git state")
    return completed.stdout.strip()


def _require_clean_exact_commit(repo):
    if _git(["status", "--porcelain", "--untracked-files=all"], repo):
        raise RuntimeError(
            "rank-two SP2 differential requires a clean exact committed copy")
    commit = _git(["rev-parse", "HEAD"], repo)
    if len(commit) != 40:
        raise RuntimeError(
            "rank-two SP2 differential could not bind exact HEAD")
    return commit


def _require_same_clean_commit(repo, expected_commit):
    porcelain = _git([
        "status", "--porcelain=v2", "--branch", "--untracked-files=all",
    ], repo)
    lines = porcelain.splitlines()
    commit_rows = [
        row.removeprefix("# branch.oid ")
        for row in lines if row.startswith("# branch.oid ")]
    dirty_rows = [row for row in lines if not row.startswith("# ")]
    if commit_rows != [expected_commit] or dirty_rows:
        raise BoundedRank2SP2BatchDifferentialRejected(
            "rank-two SP2 differential checkout drifted during execution")
    return expected_commit


def _within(base, path):
    try:
        return os.path.commonpath([base, path]) == base
    except ValueError:
        return False


def _fresh_root(path, repo):
    direct = os.path.abspath(path)
    resolved = os.path.realpath(path)
    repo = os.path.realpath(repo)
    if _within(repo, direct) or _within(repo, resolved):
        raise BoundedRank2SP2BatchDifferentialRejected(
            "rank-two SP2 differential output must remain outside the repo")
    if os.path.lexists(direct):
        raise RuntimeError(
            "rank-two SP2 differential output root must not already exist")
    os.mkdir(direct)
    return resolved


def _verification_evaluation_counts(ring_runs):
    c4_count = sum(
        len(run["fusion_attempt"]["verification_rows"])
        for run in ring_runs)
    c5_count = sum(
        len(child["attempt"]["verification_rows"])
        for run in ring_runs for child in run["braiding_attempts"])
    return c4_count, c5_count


def _run_search_and_freeze_once(*, output_dir, repo, environment):
    """Run the exact production validity prefix once and retain live handles."""
    PILOT._require_production_callpoints()
    output_dir = PILOT._PRODUCTION_GUARD_OUTPUT(output_dir, repo)
    cohort = PILOT._PRODUCTION_LOAD_COHORT_CALL(repo)
    clean_environment = PILOT._PRODUCTION_SOURCE_BLIND_ENVIRONMENT(environment)
    base_directory = os.path.join(output_dir, PILOT.ATTEMPT_DIRECTORY)
    proposer = None
    verifier = None
    search_phase_call_count = 0
    try:
        cohort_digest = PILOT._sha256(PILOT._canonical_bytes(cohort))[:24]
        proposer = PILOT._PRODUCTION_PROPOSER_SESSION(
            session_nonce="bounded-rank2-pilot-" + cohort_digest,
            environment=clean_environment)
        session_binding = PILOT._PRODUCTION_SESSION_BINDING(proposer)
        verifier = PILOT._PRODUCTION_VERIFIER_SESSION(
            environment=clean_environment)
        search_phase_call_count += 1
        ring_runs, live_survivors = PILOT._PRODUCTION_SEARCH_PHASE(
            cohort, base_directory=base_directory,
            environment=clean_environment, proposer=proposer,
            verifier=verifier)
        topology = PILOT._PRODUCTION_TOPOLOGY_OBSERVATION(
            proposer.telemetry, verifier.telemetry, ring_runs)
    finally:
        active_error = sys.exc_info()[0] is not None
        close_error = PILOT._PRODUCTION_CLOSE_SESSIONS(verifier, proposer)
        if close_error is not None and not active_error:
            raise PILOT.BoundedRank2PilotUnavailable(
                "rank-two differential campaign did not close cleanly") \
                from close_error

    validity = PILOT._PRODUCTION_VALIDITY_DOCUMENT(
        cohort, session_binding, ring_runs, live_survivors, topology, repo)
    validity_path = os.path.join(output_dir, PILOT.VALIDITY_FILE)
    PILOT._PRODUCTION_WRITE_NEW(validity_path, validity)
    frozen, raw = PILOT._PRODUCTION_LOAD_EXACT(
        validity_path, "rank-two differential validity freeze")
    if raw != PILOT._canonical_bytes(validity) or frozen != validity:
        raise BoundedRank2SP2BatchDifferentialRejected(
            "rank-two differential validity changed at persistence")
    PILOT._PRODUCTION_VALIDATE_VALIDITY_FREEZE(
        frozen, result_root=output_dir, repo=repo,
        full_archive_reopen=True)
    c4_count, c5_count = _verification_evaluation_counts(ring_runs)
    return frozen, live_survivors, clean_environment, {
        "search_phase_call_count": search_phase_call_count,
        "c4_evaluation_count": c4_count,
        "c5_evaluation_count": c5_count,
    }


def _occurrence_ids(locators):
    try:
        ordinals = [row["survivor_ordinal"] for row in locators]
    except (KeyError, TypeError) as exc:
        raise BoundedRank2SP2BatchDifferentialRejected(
            "frozen survivor locators are malformed") from exc
    if ordinals != list(range(1, EXPECTED_OCCURRENCE_COUNT + 1)):
        raise BoundedRank2SP2BatchDifferentialRejected(
            "frozen survivor occurrence order or multiplicity changed")
    return tuple(
        "bounded-rank2-survivor-%04d" % ordinal for ordinal in ordinals)


def _batch_inputs(frozen, live_survivors):
    locators = frozen["body"]["survivor_locators"]
    if len(live_survivors) != EXPECTED_OCCURRENCE_COUNT or [
            row[0] for row in live_survivors] != locators:
        raise BoundedRank2SP2BatchDifferentialRejected(
            "live survivor capabilities differ from the one validity freeze")
    occurrence_ids = _occurrence_ids(locators)
    rows = []
    for occurrence_id, (locator, fusion, braided) in zip(
            occurrence_ids, live_survivors):
        if (
                type(fusion) is not
                    ATTEMPT.ArchiveQualifiedProposalVerification or
                type(braided) is not
                    ATTEMPT.ArchiveQualifiedProposalVerification or
                fusion.verification_after_complete_archive_observed is not
                    True or
                braided.verification_after_complete_archive_observed is not
                    True or
                fusion.receipt["body"]["outcome"] != "PROVED" or
                braided.receipt["body"]["outcome"] != "PROVED" or
                fusion.receipt["receipt_id"] !=
                    locator["parent_receipt_id"] or
                braided.receipt["receipt_id"] !=
                    locator["child_receipt_id"]):
            raise BoundedRank2SP2BatchDifferentialRejected(
                "one retained survivor is not its archive-qualified F/R pair")
        rows.append({
            "occurrence_id": occurrence_id,
            "fusion_verification": fusion,
            "braided_verification": braided,
        })
    return rows


def _normalized_pilot_scientific_projection(result):
    """Drop route telemetry while retaining the ordered scientific claims."""
    body = result["body"]
    occurrences = []
    for row in body["identity_occurrences"]:
        identity_body = row["survivor_identity_result"]["body"]
        occurrences.append({
            "survivor_locator": _copy_exact(row["survivor_locator"]),
            "fusion_archive_binding": _copy_exact(
                identity_body["fusion_archive_binding"]),
            "braided_archive_binding": _copy_exact(
                identity_body["braided_archive_binding"]),
            "fusion_semantic_parent": _copy_exact(
                identity_body["fusion_semantic_parent"]),
            "semantic_subject": _copy_exact(
                identity_body["semantic_subject"]),
            "equivalence_ruleset": identity_body["equivalence_ruleset"],
        })
    return {
        "validity_freeze": _copy_exact(body["validity_freeze"]),
        "outcome": body["outcome"],
        "identity_occurrence_count": body["identity_kernel_execution_count"],
        "identity_occurrences": occurrences,
        "all_exact_valid_identity_occurrences_retained": body[
            "all_exact_valid_identity_occurrences_retained"],
        "first_positive_short_circuit_used": body[
            "first_positive_short_circuit_used"],
        "local_category_algebra_recomputed_post_freeze": body[
            "local_category_algebra_recomputed_post_freeze"],
    }


def _assert_claim_scoped_differential(
        frozen, singleton_documents, batch_document, *, repo,
        search_phase_call_count, search_c4_evaluation_count,
        search_c5_evaluation_count, singleton_launch_count,
        batch_launch_count, post_freeze_c4_call_count,
        post_freeze_c5_call_count, validate_pilot_schema=True):
    locators = frozen["body"]["survivor_locators"]
    expected_ids = list(_occurrence_ids(locators))
    body = batch_document["body"]
    rows = body["occurrence_results"]
    if (
            search_phase_call_count != 1 or
            search_c4_evaluation_count !=
                EXPECTED_SEARCH_C4_EVALUATION_COUNT or
            search_c5_evaluation_count !=
                EXPECTED_SEARCH_C5_EVALUATION_COUNT or
            singleton_launch_count != EXPECTED_OCCURRENCE_COUNT or
            batch_launch_count != 1 or
            post_freeze_c4_call_count != 0 or
            post_freeze_c5_call_count != 0):
        raise BoundedRank2SP2BatchDifferentialRejected(
            "differential search or execution topology changed")
    if (
            body["occurrence_ids"] != expected_ids or
            [row["occurrence_id"] for row in rows] != expected_ids or
            body["occurrence_count"] != EXPECTED_OCCURRENCE_COUNT or
            len(singleton_documents) != EXPECTED_OCCURRENCE_COUNT or
            len(rows) != EXPECTED_OCCURRENCE_COUNT or
            body["kernel_process_launch_count"] != 1 or
            body["braided_identity_evaluation_count"] !=
                EXPECTED_OCCURRENCE_COUNT or
            body["c4_execution_count"] != 0 or
            body["c5_execution_count"] != 0 or
            body["all_occurrences_reopened_before_kernel_launch"] is not
                True or
            body["all_occurrences_evaluated"] is not True or
            body["occurrence_order_preserved"] is not True or
            body["mathematical_identity_deduplication_used"] is not False or
            body["atomic_full_batch_result"] is not True):
        raise BoundedRank2SP2BatchDifferentialRejected(
            "batch lost occurrence order, multiplicity, or exact evaluation")

    batch_documents = [row["result"] for row in rows]
    singleton_subjects = [
        row["body"]["semantic_subject"] for row in singleton_documents]
    batch_subjects = [
        row["body"]["semantic_subject"] for row in batch_documents]
    if singleton_subjects != batch_subjects:
        raise BoundedRank2SP2BatchDifferentialRejected(
            "singleton and batch semantic identities disagree")
    if singleton_documents != batch_documents:
        raise BoundedRank2SP2BatchDifferentialRejected(
            "singleton and batch complete survivor documents disagree")

    singleton_result = PILOT._PRODUCTION_RESULT_DOCUMENT(
        frozen, singleton_documents, repo)
    batch_result = PILOT._PRODUCTION_RESULT_DOCUMENT(
        frozen, batch_documents, repo)
    if validate_pilot_schema:
        PILOT._schema_validator().validate(singleton_result)
        PILOT._schema_validator().validate(batch_result)
    singleton_projection = _normalized_pilot_scientific_projection(
        singleton_result)
    batch_projection = _normalized_pilot_scientific_projection(batch_result)
    if singleton_projection != batch_projection:
        raise BoundedRank2SP2BatchDifferentialRejected(
            "normalized pilot scientific projections disagree")
    return singleton_projection


def _run_identity_differential(
        frozen, live_survivors, *, environment, repo, search_counts):
    batch_inputs = _batch_inputs(frozen, live_survivors)
    original_run = IDENTITY.subprocess.run
    original_object = OBJECT.execute_closed_presentation
    original_child = CHILD.execute_braided_child_presentation
    launches = []
    post_freeze_algebra_calls = {"c4": 0, "c5": 0}

    def observed_run(arguments, **keywords):
        launches.append(tuple(arguments))
        return original_run(arguments, **keywords)

    def forbidden_c4(*_arguments, **_keywords):
        post_freeze_algebra_calls["c4"] += 1
        raise AssertionError("identity differential replayed C4")

    def forbidden_c5(*_arguments, **_keywords):
        post_freeze_algebra_calls["c5"] += 1
        raise AssertionError("identity differential replayed C5")

    IDENTITY.subprocess.run = observed_run
    OBJECT.execute_closed_presentation = forbidden_c4
    CHILD.execute_braided_child_presentation = forbidden_c5
    try:
        singleton_documents = PILOT._G2_DEVELOPMENT_SINGLETON_IDENTITY_PHASE(
            frozen, live_survivors, environment=environment)
        batch = IDENTITY.resolve_braided_survivor_identity_batch(
            batch_inputs, environment=environment)
        IDENTITY.validate_immediate_batch_result(batch)
        batch_documents = [result.document for result in batch.results]
        for locator, document in zip(
                frozen["body"]["survivor_locators"], batch_documents):
            PILOT._PRODUCTION_IDENTITY_ARCHIVE_JOIN(
                document, locator, frozen["body"]["cohort"],
                frozen["body"]["ring_runs"])
    finally:
        CHILD.execute_braided_child_presentation = original_child
        OBJECT.execute_closed_presentation = original_object
        IDENTITY.subprocess.run = original_run

    singleton_launch_count = sum(
        "--batch" not in arguments for arguments in launches)
    batch_launch_count = sum(
        "--batch" in arguments for arguments in launches)
    if batch_documents != [
            row["result"] for row in batch.document["body"][
                "occurrence_results"]]:
        raise BoundedRank2SP2BatchDifferentialRejected(
            "live batch handles changed their complete result documents")
    return _assert_claim_scoped_differential(
        frozen, singleton_documents, batch.document, repo=repo,
        search_phase_call_count=search_counts["search_phase_call_count"],
        search_c4_evaluation_count=search_counts["c4_evaluation_count"],
        search_c5_evaluation_count=search_counts["c5_evaluation_count"],
        singleton_launch_count=singleton_launch_count,
        batch_launch_count=batch_launch_count,
        post_freeze_c4_call_count=post_freeze_algebra_calls["c4"],
        post_freeze_c5_call_count=post_freeze_algebra_calls["c5"])


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=(
            "run the real rank-two singleton-versus-batch SP2 differential"))
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--repo", default=PILOT.REPO)
    arguments = parser.parse_args(argv)

    repo = _require_execution_roots(arguments.repo, os.environ)
    commit = _require_clean_exact_commit(repo)
    if not os.environ.get("JULIA_BIN"):
        raise RuntimeError(
            "rank-two SP2 differential requires the configured exact runtime")
    root = _fresh_root(arguments.output_dir, repo)
    frozen, live_survivors, environment, search_counts = (
        _run_search_and_freeze_once(
            output_dir=root, repo=repo, environment=os.environ))
    if search_counts != {
            "search_phase_call_count": 1,
            "c4_evaluation_count": EXPECTED_SEARCH_C4_EVALUATION_COUNT,
            "c5_evaluation_count": EXPECTED_SEARCH_C5_EVALUATION_COUNT,
    }:
        raise BoundedRank2SP2BatchDifferentialRejected(
            "real rank-two validity evaluation counts changed")
    projection = _run_identity_differential(
        frozen, live_survivors, environment=environment, repo=repo,
        search_counts=search_counts)
    if len(projection["identity_occurrences"]) != EXPECTED_OCCURRENCE_COUNT:
        raise BoundedRank2SP2BatchDifferentialRejected(
            "normalized projection lost a survivor occurrence")
    _require_same_clean_commit(repo, commit)

    print(
        "causal_discovery_bounded_rank2_sp2_batch_differential_"
        "integration_test: PASS commit=%s validity=%s occurrences=9; one "
        "search/freeze with 5 C4 and 9 C5 evaluations, singleton 9 launches, "
        "batch 1 launch and 9 evaluations, exact documents/subjects/order/"
        "multiplicity/projection equal, zero post-freeze C4/C5; development "
        "differential only, same clean commit observed at start/end, G2 "
        "singleton oracle retained; no persistence/admission/release "
        "authority" % (
            commit, frozen["validity_freeze_id"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
