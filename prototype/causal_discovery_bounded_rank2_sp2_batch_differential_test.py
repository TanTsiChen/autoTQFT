#!/usr/bin/env python3
"""Cheap structural/adversarial checks for the real rank-two differential."""

import ast
import copy
import inspect
import os
import tempfile

import causal_discovery_bounded_rank2_pilot as PILOT
import causal_discovery_bounded_rank2_sp2_batch_differential_integration_test \
    as DIFFERENTIAL


def _must_fail(action, text=None):
    try:
        action()
    except DIFFERENTIAL.BoundedRank2SP2BatchDifferentialRejected as exc:
        if text is not None:
            assert text in str(exc)
        return
    raise AssertionError("off-contract rank-two differential was accepted")


def _locators():
    return [
        {
            "survivor_ordinal": ordinal,
            "cohort_ordinal": 1 if ordinal == 1 else 2,
            "ring_id": "R1_001" if ordinal == 1 else "R2_001",
            "parent_verification_ordinal": 1,
            "braiding_attempt_ordinal": 1,
            "child_verification_ordinal": ordinal,
            "parent_receipt_id": "parent-%02d" % ordinal,
            "child_receipt_id": "child-%02d" % ordinal,
        }
        for ordinal in range(1, DIFFERENTIAL.EXPECTED_OCCURRENCE_COUNT + 1)
    ]


def _validity(locators):
    return {
        "schema": PILOT.VALIDITY_SCHEMA,
        "canonicalizer": "autotqft-exact-json@v1",
        "digest_algorithm": "sha256",
        "validity_freeze_id": "synthetic-rank-two-differential-freeze",
        "body": {"survivor_locators": copy.deepcopy(locators)},
    }


def _identity(ordinal):
    # Occurrences one and nine deliberately share a semantic identity.  Their
    # complete archive-bound documents remain different and both must survive.
    semantic_ordinal = 1 if ordinal in (1, 9) else ordinal
    return {
        "schema": "synthetic-survivor-identity@v1",
        "result_id": "synthetic-survivor-%02d" % ordinal,
        "body": {
            "fusion_archive_binding": {"ordinal": ordinal, "role": "F"},
            "braided_archive_binding": {"ordinal": ordinal, "role": "R"},
            "fusion_semantic_parent": {
                "id": "synthetic-f-parent-%02d" % ordinal},
            "semantic_subject": {
                "id": "synthetic-r-subject-%02d" % semantic_ordinal},
            "equivalence_ruleset": "equivalence@v1-joint-fr-gauge@2",
        },
    }


def _batch(identities, occurrence_ids):
    return {
        "schema": "synthetic-survivor-identity-batch@v1",
        "body": {
            "occurrence_ids": list(occurrence_ids),
            "occurrence_results": [
                {"occurrence_id": occurrence_id, "result": copy.deepcopy(row)}
                for occurrence_id, row in zip(occurrence_ids, identities)
            ],
            "occurrence_count": len(identities),
            "kernel_process_launch_count": 1,
            "braided_identity_evaluation_count": len(identities),
            "c4_execution_count": 0,
            "c5_execution_count": 0,
            "all_occurrences_reopened_before_kernel_launch": True,
            "all_occurrences_evaluated": True,
            "occurrence_order_preserved": True,
            "mathematical_identity_deduplication_used": False,
            "atomic_full_batch_result": True,
        },
    }


def _assert(validity, identities, batch, **changes):
    arguments = {
        "repo": DIFFERENTIAL.PILOT.REPO,
        "search_phase_call_count": 1,
        "search_c4_evaluation_count":
            DIFFERENTIAL.EXPECTED_SEARCH_C4_EVALUATION_COUNT,
        "search_c5_evaluation_count":
            DIFFERENTIAL.EXPECTED_SEARCH_C5_EVALUATION_COUNT,
        "singleton_launch_count":
            DIFFERENTIAL.EXPECTED_OCCURRENCE_COUNT,
        "batch_launch_count": 1,
        "post_freeze_c4_call_count": 0,
        "post_freeze_c5_call_count": 0,
        "validate_pilot_schema": False,
    }
    arguments.update(changes)
    return DIFFERENTIAL._assert_claim_scoped_differential(
        validity, identities, batch, **arguments)


def _call_name(node):
    if isinstance(node.func, ast.Attribute):
        return node.func.attr
    if isinstance(node.func, ast.Name):
        return node.func.id
    return None


def main():
    source = inspect.getsource(DIFFERENTIAL)
    tree = ast.parse(source)
    imported = {
        alias.name
        for node in ast.walk(tree)
        if isinstance(node, (ast.Import, ast.ImportFrom))
        for alias in node.names
    }
    assert not any(
        "own_canon" in name or "external" in name for name in imported)
    calls = [
        _call_name(node) for node in ast.walk(tree)
        if isinstance(node, ast.Call)]
    assert calls.count("_PRODUCTION_SEARCH_PHASE") == 1
    assert calls.count("_G2_DEVELOPMENT_SINGLETON_IDENTITY_PHASE") == 1
    assert calls.count("_PRODUCTION_IDENTITY_PHASE") == 0
    assert calls.count("resolve_braided_survivor_identity_batch") == 1
    production_identity_source = inspect.getsource(PILOT._identity_phase)
    assert "_PRODUCTION_RESOLVE_IDENTITY_BATCH" in production_identity_source
    assert "_PRODUCTION_VALIDATE_IMMEDIATE_IDENTITY_BATCH" in (
        production_identity_source)
    singleton_identity_source = inspect.getsource(
        PILOT._g2_development_singleton_identity_phase)
    assert "_G2_DEVELOPMENT_RESOLVE_SINGLETON_IDENTITY" in (
        singleton_identity_source)
    assert "_G2_DEVELOPMENT_VALIDATE_IMMEDIATE_SINGLETON_IDENTITY" in (
        singleton_identity_source)
    assert "ArchiveQualifiedProposalVerification" in source
    assert "verification_after_complete_archive_observed" in source

    expected_project = os.path.join(
        PILOT.REPO, "prototype", "jl")
    assert DIFFERENTIAL._require_execution_roots(
        PILOT.REPO,
        {"JULIA_VERIFY_PROJECT": expected_project}) == os.path.realpath(
            PILOT.REPO)
    search_calls = []
    git_calls = []
    original_search = PILOT._PRODUCTION_SEARCH_PHASE
    original_git = DIFFERENTIAL._git
    original_project = os.environ.get("JULIA_VERIFY_PROJECT")

    def forbidden_search(*_arguments, **_keywords):
        search_calls.append(True)
        raise AssertionError("execution-root rejection reached search")

    def forbidden_git(*_arguments, **_keywords):
        git_calls.append(True)
        raise AssertionError("execution-root rejection reached git")

    PILOT._PRODUCTION_SEARCH_PHASE = forbidden_search
    DIFFERENTIAL._git = forbidden_git
    try:
        with tempfile.TemporaryDirectory(
                prefix="autotqft-rank2-differential-preflight-") as temporary:
            output = os.path.join(temporary, "output")
            os.environ["JULIA_VERIFY_PROJECT"] = expected_project
            _must_fail(lambda: DIFFERENTIAL.main([
                "--repo", os.path.join(temporary, "foreign-repo"),
                "--output-dir", output]), "execution roots")
            assert not os.path.lexists(output)
            os.environ["JULIA_VERIFY_PROJECT"] = os.path.join(
                temporary, "foreign-julia-project")
            _must_fail(lambda: DIFFERENTIAL.main([
                "--repo", PILOT.REPO, "--output-dir", output]),
                "execution roots")
            assert not os.path.lexists(output)
    finally:
        if original_project is None:
            os.environ.pop("JULIA_VERIFY_PROJECT", None)
        else:
            os.environ["JULIA_VERIFY_PROJECT"] = original_project
        DIFFERENTIAL._git = original_git
        PILOT._PRODUCTION_SEARCH_PHASE = original_search
    assert search_calls == []
    assert git_calls == []

    inside_output = os.path.join(
        PILOT.REPO, "prototype",
        "__bounded_rank2_differential_must_not_create__")
    assert not os.path.lexists(inside_output)
    original_julia = os.environ.get("JULIA_BIN")

    def clean_git(arguments, _repo):
        if arguments[0] == "rev-parse":
            return "a" * 40
        return ""

    PILOT._PRODUCTION_SEARCH_PHASE = forbidden_search
    DIFFERENTIAL._git = clean_git
    os.environ["JULIA_VERIFY_PROJECT"] = expected_project
    os.environ["JULIA_BIN"] = "/nonexecuted/exact-julia"
    try:
        _must_fail(lambda: DIFFERENTIAL.main([
            "--repo", PILOT.REPO, "--output-dir", inside_output]),
            "outside the repo")
    finally:
        if original_project is None:
            os.environ.pop("JULIA_VERIFY_PROJECT", None)
        else:
            os.environ["JULIA_VERIFY_PROJECT"] = original_project
        if original_julia is None:
            os.environ.pop("JULIA_BIN", None)
        else:
            os.environ["JULIA_BIN"] = original_julia
        DIFFERENTIAL._git = original_git
        PILOT._PRODUCTION_SEARCH_PHASE = original_search
    assert search_calls == []
    assert not os.path.lexists(inside_output)

    terminal_git_calls = []

    def unchanged_checkout(arguments, _repo):
        terminal_git_calls.append(tuple(arguments))
        return (
            "# branch.oid " + "a" * 40 + "\n"
            "# branch.head exact-copy")

    DIFFERENTIAL._git = unchanged_checkout
    try:
        assert DIFFERENTIAL._require_same_clean_commit(
            PILOT.REPO, "a" * 40) == "a" * 40
    finally:
        DIFFERENTIAL._git = original_git
    assert [row[0] for row in terminal_git_calls] == ["status"]

    terminal_git_calls.clear()

    def changed_head(arguments, _repo):
        terminal_git_calls.append(tuple(arguments))
        return "# branch.oid " + "b" * 40

    DIFFERENTIAL._git = changed_head
    try:
        _must_fail(lambda: DIFFERENTIAL._require_same_clean_commit(
            PILOT.REPO, "a" * 40), "drifted")
    finally:
        DIFFERENTIAL._git = original_git
    assert [row[0] for row in terminal_git_calls] == ["status"]

    terminal_git_calls.clear()

    def dirty_checkout(arguments, _repo):
        terminal_git_calls.append(tuple(arguments))
        return (
            "# branch.oid " + "a" * 40 + "\n"
            "1 .M N... 100644 100644 100644 " + "c" * 40 + " " +
            "c" * 40 + " prototype/drift.py")

    DIFFERENTIAL._git = dirty_checkout
    try:
        _must_fail(lambda: DIFFERENTIAL._require_same_clean_commit(
            PILOT.REPO, "a" * 40), "drifted")
    finally:
        DIFFERENTIAL._git = original_git
    assert [row[0] for row in terminal_git_calls] == ["status"]

    locators = _locators()
    validity = _validity(locators)
    identities = [
        _identity(ordinal)
        for ordinal in range(1, DIFFERENTIAL.EXPECTED_OCCURRENCE_COUNT + 1)
    ]
    occurrence_ids = DIFFERENTIAL._occurrence_ids(locators)
    batch = _batch(identities, occurrence_ids)
    projection = _assert(validity, identities, batch)
    assert len(projection["identity_occurrences"]) == 9
    assert projection["identity_occurrences"][0]["semantic_subject"] == (
        projection["identity_occurrences"][8]["semantic_subject"])
    assert projection["identity_occurrences"][0][
        "braided_archive_binding"] != projection[
            "identity_occurrences"][8]["braided_archive_binding"]

    reordered = copy.deepcopy(batch)
    reordered["body"]["occurrence_results"].reverse()
    _must_fail(
        lambda: _assert(validity, identities, reordered),
        "order, multiplicity")

    dropped = copy.deepcopy(batch)
    dropped["body"]["occurrence_ids"].pop()
    dropped["body"]["occurrence_results"].pop()
    dropped["body"]["occurrence_count"] -= 1
    dropped["body"]["braided_identity_evaluation_count"] -= 1
    _must_fail(
        lambda: _assert(validity, identities, dropped),
        "order, multiplicity")

    changed_subject = copy.deepcopy(batch)
    changed_subject["body"]["occurrence_results"][4]["result"]["body"][
        "semantic_subject"] = {"id": "different-subject"}
    _must_fail(
        lambda: _assert(validity, identities, changed_subject),
        "semantic identities")

    changed_document = copy.deepcopy(batch)
    changed_document["body"]["occurrence_results"][4]["result"]["body"][
        "braided_archive_binding"] = {"ordinal": 500, "role": "R"}
    _must_fail(
        lambda: _assert(validity, identities, changed_document),
        "complete survivor documents")

    wrong_evaluations = copy.deepcopy(batch)
    wrong_evaluations["body"]["braided_identity_evaluation_count"] = 8
    _must_fail(
        lambda: _assert(validity, identities, wrong_evaluations),
        "order, multiplicity")
    _must_fail(
        lambda: _assert(
            validity, identities, batch, search_phase_call_count=2),
        "topology")
    _must_fail(
        lambda: _assert(
            validity, identities, batch, post_freeze_c4_call_count=1),
        "topology")
    _must_fail(lambda: DIFFERENTIAL._occurrence_ids(
        [{"survivor_ordinal": 1}] * 9), "order or multiplicity")

    basename = os.path.basename(DIFFERENTIAL.__file__)
    assert basename.endswith("_integration_test.py")
    print(
        "causal_discovery_bounded_rank2_sp2_batch_differential_test: PASS; "
        "single search/freeze, nine ordered occurrence-preserving singleton/"
        "batch comparisons, full-document and semantic-subject equality, "
        "topology and post-freeze algebra replay controls, production batch "
        "binding, G2 singleton oracle retained")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
