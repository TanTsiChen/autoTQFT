#!/usr/bin/env python3
"""Cheap structural/adversarial controls for the default-unrun 115 gate."""

from __future__ import annotations

import contextlib
import copy
import inspect
import io
import os
from pathlib import Path
import subprocess
import sys

import based_ring_canonical_sat as SAT
import based_ring_canonical_sat_watched_qualification_test as FAST
import based_ring_canonical_sat_watched_released_corpus_qualification as GATE
import canonical_identity as CI
import kac_rank15_external_feedback as KAC


def _must_fail(action, label):
    try:
        action()
    except (GATE.WatchedReleasedCorpusQualificationRejected, SystemExit,
            TypeError, ValueError):
        return
    raise AssertionError("released-corpus qualification accepted " + label)


def _synthetic_observation(corpus):
    source_files = [
        {
            "rank": member["rank"],
            "path": member["relative_path"],
            "sha256": member["file_sha256"],
            "byte_count": member["file_byte_count"],
        }
        for member in corpus["rank_files"]
    ]
    rows = []
    for member in corpus["rank_files"]:
        rank = member["rank"]
        for ordinal, ring in enumerate(member["rings"], start=1):
            locator = "R%d_%03d" % (rank, ordinal)
            digest = GATE._sha256_document({"locator": locator})
            rows.append({
                "record_locator": locator,
                "rank": rank,
                "released_ordinal": ordinal,
                "released_ring_sha256": digest,
                "certificate_sha256": digest,
                "canonical_payload_sha256": digest,
                "canonical_automorphism_order": ring["aut_order"],
                "blob_bindings": [
                    {"name": name, "sha256": digest, "byte_count": 1}
                    for name in GATE.EXPECTED_BLOB_NAMES
                ],
                "compatibility_certificate_exact": True,
                "watched_certificate_exact": True,
                "released_payload_exact": True,
            })
    module_files = [
        {
            "path": "prototype/synthetic_%d.py" % index,
            "sha256": "%x" % index * 64,
            "byte_count": 1,
        }
        for index in range(1, 5)
    ]
    projection = {
        "schema": GATE.PROJECTION_SCHEMA,
        "released_set_binding": {
            "release_sha256": GATE.EXPECTED_RELEASE_SHA256,
            "release_manifest_sha256":
                GATE.EXPECTED_RELEASE_MANIFEST_SHA256,
            "rank_counts": list(GATE.EXPECTED_RANK_COUNTS),
            "canon_manifest": corpus["canon_manifest"],
            "release_file": corpus["release_file"],
            "source_files": source_files,
        },
        "record_results": rows,
        "counters": GATE._counter_document(),
        "execution_scope": GATE._execution_scope_document(),
    }
    body = {
        "authority": GATE.OBSERVATION_AUTHORITY,
        "execution_binding": {
            "repository_root": str(GATE.REPO),
            "commit": "a" * 40,
            "runtime_fingerprint_sha256": "b" * 64,
            "module_files": module_files,
            "module_files_sha256": GATE._sha256_document(module_files),
        },
        "fast_malformed_controls_stdout_sha256": "c" * 64,
        "released_corpus_projection": projection,
        "released_corpus_aggregate_sha256":
            GATE._sha256_document(projection),
        "telemetry": {
            "wall_nanoseconds_observed": 0,
            "cpu_nanoseconds_observed": 0,
            "process_peak_rss_native_units_before": 0,
            "process_peak_rss_native_units_after": 0,
            "rss_native_unit": "synthetic_nonmeasurement",
        },
        "verdict_inert_telemetry": True,
        "result_persisted": False,
        "authority_boundaries": {
            field: False for field in GATE.AUTHORITY_FIELDS},
    }
    return {
        "schema": GATE.RESULT_SCHEMA,
        "observation_sha256": GATE._sha256_document(body),
        "body": body,
    }


def _remint(result):
    result["observation_sha256"] = GATE._sha256_document(result["body"])
    return result


def main():
    signature = inspect.signature(GATE.run_full_qualification)
    assert tuple(signature.parameters) == ("repo", "environment")
    assert all(name not in signature.parameters for name in (
        "ranks", "record_ids", "subset", "first", "count_cap", "timeout",
        "ram_cap", "expected_outcomes", "knowledge_base", "external_db"))
    assert GATE.EXPECTED_RANK_COUNTS == (1, 2, 4, 10, 16, 39, 43)
    assert GATE.EXPECTED_RECORD_COUNT == 115
    assert GATE.EXPECTED_CANONICAL_PRIMARY_CHOICE_COUNT == 375
    assert GATE.EXPECTED_COMPATIBILITY_PROOF_CHECK_COUNT == 460
    assert GATE.EXPECTED_WATCHED_PROOF_CHECK_COUNT == 230
    assert GATE._counter_document() == {
        "released_record_count": 115,
        "certificate_proposal_count": 115,
        "four_blob_bundle_count": 115,
        "physical_blob_count": 460,
        "compatibility_validator_invocation_count": 115,
        "compatibility_proof_check_count": 460,
        "watched_validator_invocation_count": 115,
        "watched_proof_check_count": 230,
        "fast_malformed_control_suite_execution_count": 1,
        "julia_process_count": 0,
        "external_database_read_count": 0,
        "knowledge_base_read_count": 0,
    }
    assert not any({field: False for field in GATE.AUTHORITY_FIELDS}.values())
    assert KAC._PRODUCTION_CANONICAL_VALIDATE is SAT.validate_certificate_bundle
    assert KAC._PRODUCTION_CANONICAL_VALIDATE is not \
        SAT.validate_certificate_bundle_compatibility
    assert GATE._PRODUCTION_COMPATIBILITY_VALIDATE is \
        SAT.validate_certificate_bundle_compatibility
    assert GATE._PRODUCTION_WATCHED_VALIDATE is \
        SAT.validate_certificate_bundle_watched_only_candidate

    completed = subprocess.run(
        [sys.executable, GATE.__file__, "--help"],
        stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, text=True, check=False,
        env={**os.environ, "PYTHONPATH": str(Path(__file__).resolve().parent)})
    assert completed.returncode == 0
    assert "--run-full-released-corpus-qualification" in completed.stdout
    assert "--repo" in completed.stdout
    for forbidden in (
            "--subset", "--record", "--rank", "--count-cap", "--timeout",
            "--ram", "--output", "--knowledge", "--external"):
        assert forbidden not in completed.stdout

    with contextlib.redirect_stderr(io.StringIO()):
        _must_fail(
            lambda: GATE.main([]),
            "a default invocation without the explicit full flag")

    # Loading/reopening the seven exact released files is cheap and invokes no
    # SAT proposer or proof checker.  It mechanically freezes the denominator
    # and source order used by the unrun full path.
    entered = []

    def forbidden_math(*_args, **_kwargs):
        entered.append(True)
        raise AssertionError("cheap denominator load entered mathematics")

    originals = (
        GATE._PRODUCTION_PROPOSE,
        GATE._PRODUCTION_COMPATIBILITY_VALIDATE,
        GATE._PRODUCTION_WATCHED_VALIDATE,
    )
    GATE._PRODUCTION_PROPOSE = forbidden_math
    GATE._PRODUCTION_COMPATIBILITY_VALIDATE = forbidden_math
    GATE._PRODUCTION_WATCHED_VALIDATE = forbidden_math
    try:
        corpus = GATE._load_released_corpus()
    finally:
        (
            GATE._PRODUCTION_PROPOSE,
            GATE._PRODUCTION_COMPATIBILITY_VALIDATE,
            GATE._PRODUCTION_WATCHED_VALIDATE,
        ) = originals
    assert entered == []
    members = corpus["rank_files"]
    assert corpus["canon_manifest"]["sha256"] == \
        GATE.EXPECTED_CANON_MANIFEST_SHA256
    assert corpus["release_file"]["sha256"] == \
        GATE.EXPECTED_RELEASE_SHA256
    assert [member["rank"] for member in members] == list(range(1, 8))
    assert [len(member["rings"]) for member in members] == [
        1, 2, 4, 10, 16, 39, 43]
    assert [member["file_sha256"] for member in members] == \
        list(GATE.EXPECTED_RANK_FILE_SHA256)
    assert sum(len(member["rings"]) for member in members) == 115
    assert sum(
        ring["aut_order"] for member in members for ring in member["rings"]
    ) == 375
    _must_fail(
        lambda: GATE._validate_corpus({
            **corpus, "rank_files": corpus["rank_files"][:-1]}),
        "a missing released rank member")
    _must_fail(
        lambda: GATE._validate_corpus({
            **corpus,
            "rank_files": (
                corpus["rank_files"][1], corpus["rank_files"][0],
                *corpus["rank_files"][2:])}),
        "a reordered released rank member")
    _must_fail(
        lambda: GATE._validate_corpus({
            **corpus,
            "rank_files": (
                *corpus["rank_files"][:-1], corpus["rank_files"][-2])}),
        "a duplicated released rank member")

    document, raw, path = GATE._load_release_document(1)
    index = GATE._load_canon_index()
    mutated = copy.deepcopy(document)
    mutated["count"] = 0
    _must_fail(
        lambda: GATE._validate_release_document(
            mutated, CI.canonical_bytes(mutated), 1, path, index),
        "a reminted rank-member count")
    _must_fail(
        lambda: GATE._validate_release_document(
            document, raw + b"\n", 1, path, index),
        "noncanonical released source bytes")

    # Reordering the released rank-2 rows and reminting every local digest
    # remains rejected by the exact committed manifest/release member join.
    document2, _raw2, path2 = GATE._load_release_document(2)
    reordered = copy.deepcopy(document2)
    reordered["replay"]["rings"].reverse()
    reordered_digest = GATE._sha256_bytes(b"\n".join(
        CI.canonical_bytes(ring) for ring in reordered["replay"]["rings"]))
    reordered["replay"]["accepted_ring_list_sha256"] = reordered_digest
    reordered["release_binding"]["accepted_ring_list_sha256"] = \
        reordered_digest
    _must_fail(
        lambda: GATE._validate_release_document(
            reordered, CI.canonical_bytes(reordered), 2, path2, index),
        "reordered rank-2 rows with reminted local digests")

    observation = _synthetic_observation(corpus)
    assert GATE._validate_execution_result(copy.deepcopy(observation)) == \
        observation
    mutated = copy.deepcopy(observation)
    mutated["body"]["authority_boundaries"]["production_switch_authority"] = \
        True
    _must_fail(
        lambda: GATE._validate_execution_result(_remint(mutated)),
        "a reminted production-switch authority")
    mutated = copy.deepcopy(observation)
    mutated["body"]["released_corpus_projection"]["counters"][
        "watched_proof_check_count"] = 229
    mutated["body"]["released_corpus_aggregate_sha256"] = \
        GATE._sha256_document(
            mutated["body"]["released_corpus_projection"])
    _must_fail(
        lambda: GATE._validate_execution_result(_remint(mutated)),
        "a reminted shortened watched-check denominator")
    mutated = copy.deepcopy(observation)
    rows = mutated["body"]["released_corpus_projection"]["record_results"]
    rows[0], rows[1] = rows[1], rows[0]
    mutated["body"]["released_corpus_aggregate_sha256"] = \
        GATE._sha256_document(
            mutated["body"]["released_corpus_projection"])
    _must_fail(
        lambda: GATE._validate_execution_result(_remint(mutated)),
        "a reminted record order")

    forged_entered = []

    def forged(*_args, **_kwargs):
        forged_entered.append(True)
        raise AssertionError("forged qualification callpoint entered")

    def rejected_patch(owner, attribute):
        original = getattr(owner, attribute)
        setattr(owner, attribute, forged)
        try:
            _must_fail(
                GATE._require_callpoints,
                "a replaced callpoint " + attribute)
        finally:
            setattr(owner, attribute, original)
        assert forged_entered == []

    def rejected_dual_patch(owner, attribute, alias):
        original_definition = getattr(owner, attribute)
        original_alias = getattr(GATE, alias)
        setattr(owner, attribute, forged)
        setattr(GATE, alias, forged)
        try:
            _must_fail(
                GATE._require_callpoints,
                "a dual-reminted callpoint " + attribute)
        finally:
            setattr(GATE, alias, original_alias)
            setattr(owner, attribute, original_definition)
        assert forged_entered == []

    def rejected_alias_patch(alias):
        original_alias = getattr(GATE, alias)
        setattr(GATE, alias, forged)
        try:
            _must_fail(
                GATE._require_callpoints,
                "a replaced frozen alias " + alias)
        finally:
            setattr(GATE, alias, original_alias)
        assert forged_entered == []

    def rejected_sealed_public(definition_name, alias_name, invoke):
        original_definition = getattr(GATE, definition_name)
        original_alias = getattr(GATE, alias_name)
        assert original_definition is original_alias
        for mode in ("definition", "alias", "dual"):
            if mode in ("definition", "dual"):
                setattr(GATE, definition_name, forged)
            if mode in ("alias", "dual"):
                setattr(GATE, alias_name, forged)
            try:
                _must_fail(
                    lambda: invoke(original_definition),
                    "a %s replacement of sealed %s" % (
                        mode, definition_name))
            finally:
                setattr(GATE, definition_name, original_definition)
                setattr(GATE, alias_name, original_alias)
            assert forged_entered == []

    for owner, attribute in (
            (CI, "canonical_bytes"),
            (CI, "loads_exact_json"),
            (GATE, "_git"),
            (SAT, "propose_certificate_bundle_untrusted"),
            (SAT, "validate_certificate_bundle_compatibility"),
            (SAT, "validate_certificate_bundle_watched_only_candidate"),
            (FAST, "main"),
            (GATE, "_released_payload"),
            (GATE, "_load_exact_document"),
            (GATE, "_load_canon_index"),
            (GATE, "_validate_release_document"),
            (GATE, "_run_fast_malformed_controls"),
            (GATE, "_validate_execution_result"),
            (GATE, "_load_released_corpus"),
            (GATE, "_qualify_ring"),
            (GATE, "_execute_full")):
        rejected_patch(owner, attribute)
    rejected_dual_patch(
        SAT, "propose_certificate_bundle_untrusted", "_PRODUCTION_PROPOSE")
    rejected_dual_patch(
        SAT, "validate_certificate_bundle_compatibility",
        "_PRODUCTION_COMPATIBILITY_VALIDATE")
    rejected_dual_patch(
        SAT, "validate_certificate_bundle_watched_only_candidate",
        "_PRODUCTION_WATCHED_VALIDATE")
    rejected_alias_patch("_PRODUCTION_WATCHED_VALIDATE")
    rejected_dual_patch(GATE, "_git", "_PRODUCTION_GIT")
    rejected_alias_patch("_PRODUCTION_GIT")
    rejected_dual_patch(FAST, "main", "_PRODUCTION_FAST_CONTROLS")
    rejected_dual_patch(
        GATE, "_released_payload", "_PRODUCTION_RELEASED_PAYLOAD")
    rejected_dual_patch(
        GATE, "_run_fast_malformed_controls",
        "_PRODUCTION_FAST_MALFORMED_CONTROLS")
    rejected_dual_patch(
        GATE, "_validate_execution_result",
        "_PRODUCTION_VALIDATE_EXECUTION_RESULT")
    rejected_dual_patch(GATE, "_execute_full", "_PRODUCTION_EXECUTE_FULL")

    # The guard and both public layers retain immutable closure captures; a
    # definition, alias, or coordinated definition+alias replacement cannot
    # enter forged code before rejection.
    rejected_sealed_public(
        "_require_callpoints", "_PRODUCTION_REQUIRE_CALLPOINTS",
        lambda original: original())
    rejected_sealed_public(
        "run_full_qualification", "_PRODUCTION_RUN_FULL_QUALIFICATION",
        lambda original: original(repo="/not/read", environment={}))
    rejected_sealed_public(
        "main", "_PRODUCTION_MAIN", lambda original: original([]))

    for definition_name, alias_name, invoke in (
            (
                "_require_callpoints", "_PRODUCTION_REQUIRE_CALLPOINTS",
                lambda original: original()),
            (
                "run_full_qualification",
                "_PRODUCTION_RUN_FULL_QUALIFICATION",
                lambda original: original(
                    repo="/not/read", environment={})),
            (
                "main", "_PRODUCTION_MAIN",
                lambda original: original([]))):
        original_definition = getattr(GATE, definition_name)
        original_alias = getattr(GATE, alias_name)
        original_watched_definition = \
            SAT.validate_certificate_bundle_watched_only_candidate
        original_watched_alias = GATE._PRODUCTION_WATCHED_VALIDATE
        setattr(GATE, definition_name, forged)
        setattr(GATE, alias_name, forged)
        SAT.validate_certificate_bundle_watched_only_candidate = forged
        GATE._PRODUCTION_WATCHED_VALIDATE = forged
        try:
            _must_fail(
                lambda: invoke(original_definition),
                "a sealed %s dual replacement combined with watched dual" %
                definition_name)
        finally:
            GATE._PRODUCTION_WATCHED_VALIDATE = original_watched_alias
            SAT.validate_certificate_bundle_watched_only_candidate = \
                original_watched_definition
            setattr(GATE, alias_name, original_alias)
            setattr(GATE, definition_name, original_definition)
        assert forged_entered == []

    for label, fake_value in (
            ("repository root", "/forged/repository"),
            ("HEAD", "0" * 40),
            ("worktree status", "?? forged-file")):
        git_entered = []

        def forged_git(*_args, _value=fake_value, **_kwargs):
            git_entered.append(True)
            return _value

        original_git = GATE._git
        GATE._git = forged_git
        try:
            _must_fail(
                GATE._PRODUCTION_REQUIRE_CALLPOINTS,
                "a forged Git " + label)
        finally:
            GATE._git = original_git
        assert git_entered == []
    original_rings_root = GATE.RINGS_ROOT
    GATE.RINGS_ROOT = Path("/")
    try:
        _must_fail(
            GATE._require_callpoints,
            "a reminted released-corpus source root")
    finally:
        GATE.RINGS_ROOT = original_rings_root
    original_ruleset = SAT.RULESET
    SAT.RULESET = "forged-ruleset"
    try:
        _must_fail(
            GATE._require_callpoints,
            "a reminted canonicalization ruleset")
    finally:
        SAT.RULESET = original_ruleset
    GATE._require_callpoints()

    print(
        "watched released-corpus qualification cheap controls: PASS "
        "(complete source-derived 115/375 denominator; default unrun; "
        "460 compatibility + 230 watched checks frozen; harness performs "
        "no switch and grants no authority)")


if __name__ == "__main__":
    main()
