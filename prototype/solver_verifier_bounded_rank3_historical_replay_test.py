#!/usr/bin/env python3
"""Cheap structural/adversarial checks for the historical replay bridge."""

from __future__ import annotations

import copy
import inspect
import json
import os
import pickle
import tempfile

import canonical_identity as CI
import solver_verifier_bounded_candidate_batch as CURRENT_BATCH
import solver_verifier_bounded_rank3_historical_replay as HISTORICAL
import solver_verifier_bounded_rank3_historical_replay_real_integration as REAL
import solver_verifier_bounded_three_database_action_executor_test as FIXTURE


def _must_fail(action, errors=(
        HISTORICAL.HistoricalRank3ReplayRejected,
        HISTORICAL.HistoricalRank3ReplayUnavailable,
        HISTORICAL.HistoricalRank3ReplayDisagreement)):
    try:
        action()
    except errors:
        return
    raise AssertionError("off-contract historical replay was accepted")


def _receipt(candidate_reference):
    body = {
        "authority": HISTORICAL.RECEIPT_AUTHORITY,
        "legacy_commit": HISTORICAL.LEGACY_COMMIT,
        "result": copy.deepcopy(candidate_reference),
        "validity": {
            "schema": "scientific-artifact-reference@v1",
            "artifact_id": "synthetic-rank3-validity",
            "artifact_schema": (
                "causal-discovery-bounded-rank3-validity-freeze@v1-candidate"),
            "media_type": "application/json",
            "byte_count": 1,
            "sha256": "1" * 64,
        },
        "historical_implementation": HISTORICAL._legacy_implementation(),
        "historical_scientific_projection": {
            "byte_count": 1,
            "sha256": "2" * 64,
        },
        "historical_replay_runtime": copy.deepcopy(
            HISTORICAL._runtime_binding()["receipt"]),
        "identity_occurrence_count": 31,
        "identity_occurrence_order_preserved": True,
        "execution_topology": {
            "persisted_validator_execution_count": 1,
            "full_archive_reopen_count": 1,
            "python_identity_validation_replay_count": 31,
            "candidate_c4_execution_count": 0,
            "candidate_c5_execution_count": 0,
            "candidate_julia_sp2_execution_count": 0,
            "complete_n_fibre_execution_count": 0,
        },
        **{field: False for field in HISTORICAL._FALSE_RECEIPT_AUTHORITIES},
    }
    return {
        "schema": HISTORICAL.RECEIPT_SCHEMA,
        "canonicalizer": "autotqft-exact-json@v1",
        "digest_algorithm": "sha256",
        "receipt_id": HISTORICAL._receipt_id(body),
        "body": body,
    }


def main():
    with open(HISTORICAL.CURRENT_RANK3.SCHEMA_PATH, encoding="utf-8") as handle:
        current_schema = json.load(handle)
    with open(HISTORICAL.SCHEMA_PATH, encoding="utf-8") as handle:
        historical_receipt_schema = json.load(handle)
    implementation = current_schema["$defs"]["implementation"]["properties"][
        "files"]
    assert implementation["minItems"] == implementation["maxItems"] == 6
    historical_implementation = historical_receipt_schema["$defs"][
        "implementation"]["properties"]["files"]
    assert historical_implementation["minItems"] == 5
    assert historical_implementation["maxItems"] == 5
    assert len(HISTORICAL._legacy_implementation()["files"]) == 5
    assert HISTORICAL.CURRENT_RANK3._implementation_binding()["files"] and \
        len(HISTORICAL.CURRENT_RANK3._implementation_binding()["files"]) == 6

    document, raw = FIXTURE._candidate_document()
    prepared = CURRENT_BATCH._derive_prepared(document, raw)
    receipt = _receipt(prepared["reference"])
    assert HISTORICAL.validate_receipt(receipt) == receipt
    capability = HISTORICAL._nonproduction_seal_prevalidated(
        prepared, receipt,
        _token=HISTORICAL._NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN)
    _must_fail(lambda: HISTORICAL.require_candidate_batch(capability))
    nonproduction = HISTORICAL._require_nonproduction_candidate_batch(
        capability,
        _token=HISTORICAL._NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN)
    assert nonproduction["occurrence_count"] == 31
    assert [len(row["candidate_occurrence_ordinals"])
            for row in nonproduction["groups"]] == [16, 6, 6, 3]
    _must_fail(lambda: HISTORICAL.HistoricalRank3CandidateBatch({}))
    _must_fail(lambda: pickle.dumps(capability), errors=(TypeError,))
    forged = object.__new__(HISTORICAL.HistoricalRank3CandidateBatch)
    forged._prepared = nonproduction
    forged._seal = object()
    _must_fail(lambda: HISTORICAL.require_candidate_batch(forged))

    public_require = HISTORICAL.require_candidate_batch
    seal_pairs = (
        ("_PRODUCTION_SEAL", "_PRODUCTION_CAPABILITY_SEAL",
         HISTORICAL._NONPRODUCTION_CAPABILITY_SEAL),
        ("_NONPRODUCTION_SEAL", "_NONPRODUCTION_CAPABILITY_SEAL",
         HISTORICAL._PRODUCTION_CAPABILITY_SEAL),
    )
    for direct_name, alias_name, replacement in seal_pairs:
        direct_original = getattr(HISTORICAL, direct_name)
        alias_original = getattr(HISTORICAL, alias_name)
        for mode in ("direct", "alias", "dual"):
            if mode in ("direct", "dual"):
                setattr(HISTORICAL, direct_name, replacement)
            if mode in ("alias", "dual"):
                setattr(HISTORICAL, alias_name, replacement)
            try:
                _must_fail(lambda: public_require(capability))
            finally:
                setattr(HISTORICAL, direct_name, direct_original)
                setattr(HISTORICAL, alias_name, alias_original)
            HISTORICAL._require_production_callpoints()
    capability_type = HISTORICAL.HistoricalRank3CandidateBatch
    capability_type_alias = HISTORICAL._PRODUCTION_CAPABILITY_TYPE

    class ForgedCapability:
        pass

    for mode in ("direct", "alias", "dual"):
        if mode in ("direct", "dual"):
            HISTORICAL.HistoricalRank3CandidateBatch = ForgedCapability
        if mode in ("alias", "dual"):
            HISTORICAL._PRODUCTION_CAPABILITY_TYPE = ForgedCapability
        try:
            _must_fail(lambda: public_require(capability))
        finally:
            HISTORICAL.HistoricalRank3CandidateBatch = capability_type
            HISTORICAL._PRODUCTION_CAPABILITY_TYPE = capability_type_alias
        HISTORICAL._require_production_callpoints()

    runtime = HISTORICAL._runtime_binding()
    assert runtime["launcher"] == os.path.abspath(
        os.environ[HISTORICAL.RUNTIME_ENVIRONMENT_KEY])
    assert os.path.samefile(runtime["launcher"], os.sys.executable)
    assert "launcher" not in runtime["receipt"]
    assert runtime["receipt"]["launcher_kind"] in (
        "symbolic-link", "regular-file")

    tampered = copy.deepcopy(receipt)
    tampered["body"]["execution_topology"][
        "python_identity_validation_replay_count"] = True
    tampered["receipt_id"] = HISTORICAL._receipt_id(tampered["body"])
    _must_fail(lambda: HISTORICAL.validate_receipt(tampered))
    tampered = copy.deepcopy(receipt)
    tampered["body"]["candidate_batch_authority"] = True
    tampered["receipt_id"] = HISTORICAL._receipt_id(tampered["body"])
    _must_fail(lambda: HISTORICAL.validate_receipt(tampered))
    _must_fail(lambda: HISTORICAL._parse_child_receipt(b"{}"))

    child_source = inspect.getsource(
        __import__("solver_verifier_bounded_rank3_historical_replay_child"))
    assert "rank3._require_production_callpoints()" in child_source
    assert "rank3.validate_result(" in child_source
    assert "counted_identity_join" in child_source
    assert "forbidden_search" in child_source
    assert "forbidden_sp2" in child_source
    assert "complete_n_fibre_execution_count" in child_source
    assert "_require_import_provenance" in child_source
    assert "sys.pycache_prefix" in child_source
    parent_child_source = inspect.getsource(HISTORICAL._run_child)
    assert 'runtime_binding["launcher"]' in parent_child_source
    assert '"-I", "-B"' in parent_child_source

    derived, fibre_counts = HISTORICAL._derive_prepared_without_fibre(
        document, raw)
    assert derived["occurrence_count"] == 31
    assert fibre_counts == {
        "enumerate_complete_fibre": 0,
        "validate_complete_fibre": 0,
        "replay_complete_fibre": 0,
    }

    public_reopen = HISTORICAL.reopen_candidate_batch
    original_guard = HISTORICAL._require_production_callpoints
    original_guard_alias = HISTORICAL._PRODUCTION_GUARD
    for mode in ("direct", "alias", "dual"):
        guard_entered = []

        def forged_guard():
            guard_entered.append(True)

        if mode in ("direct", "dual"):
            HISTORICAL._require_production_callpoints = forged_guard
        if mode in ("alias", "dual"):
            HISTORICAL._PRODUCTION_GUARD = forged_guard
        try:
            _must_fail(lambda: public_reopen(
                result_path="/not/read/result.json",
                result_root="/not/read", legacy_repo="/not/read"))
        finally:
            HISTORICAL._require_production_callpoints = original_guard
            HISTORICAL._PRODUCTION_GUARD = original_guard_alias
        assert guard_entered == []
        HISTORICAL._require_production_callpoints()

    original_child = HISTORICAL._run_child
    original_alias = HISTORICAL._PRODUCTION_RUN_CHILD
    entered = []

    def injected(*_args, **_kwargs):
        entered.append(True)
        raise AssertionError("injected historical child entered")

    try:
        for mode in ("direct", "alias", "dual"):
            HISTORICAL._run_child = (
                injected if mode in ("direct", "dual") else original_child)
            HISTORICAL._PRODUCTION_RUN_CHILD = (
                injected if mode in ("alias", "dual") else original_alias)
            _must_fail(lambda: HISTORICAL.reopen_candidate_batch(
                result_path="/not/read/result.json",
                result_root="/not/read", legacy_repo="/not/read"))
            assert entered == []
    finally:
        HISTORICAL._run_child = original_child
        HISTORICAL._PRODUCTION_RUN_CHILD = original_alias
    HISTORICAL._require_production_callpoints()

    guarded_pairs = (
        (HISTORICAL, "_runtime_binding", "_PRODUCTION_RUNTIME_BINDING"),
        (HISTORICAL.FIBRE, "enumerate_complete_fibre",
         "_PRODUCTION_FIBRE_ENUMERATE"),
        (HISTORICAL.FIBRE, "validate_result", "_PRODUCTION_FIBRE_VALIDATE"),
        (HISTORICAL.FIBRE, "replay_result", "_PRODUCTION_FIBRE_REPLAY"),
    )
    for owner, name, alias_name in guarded_pairs:
        direct_original = getattr(owner, name)
        alias_original = getattr(HISTORICAL, alias_name)
        for mode in ("direct", "alias", "dual"):
            entered = []

            def forbidden(*_args, **_kwargs):
                entered.append(True)
                raise AssertionError("forged replay helper entered")

            if mode in ("direct", "dual"):
                setattr(owner, name, forbidden)
            if mode in ("alias", "dual"):
                setattr(HISTORICAL, alias_name, forbidden)
            try:
                _must_fail(lambda: public_reopen(
                    result_path="/not/read/result.json",
                    result_root="/not/read", legacy_repo="/not/read"))
            finally:
                setattr(owner, name, direct_original)
                setattr(HISTORICAL, alias_name, alias_original)
            assert entered == []
            HISTORICAL._require_production_callpoints()

    original_child_path = HISTORICAL.CHILD_PATH
    original_child_alias = HISTORICAL._PRODUCTION_CHILD_PATH
    for mode in ("direct", "alias", "dual"):
        if mode in ("direct", "dual"):
            HISTORICAL.CHILD_PATH = "/forged-child-not-entered.py"
        if mode in ("alias", "dual"):
            HISTORICAL._PRODUCTION_CHILD_PATH = "/forged-child-not-entered.py"
        try:
            _must_fail(lambda: public_reopen(
                result_path="/not/read/result.json",
                result_root="/not/read", legacy_repo="/not/read"))
        finally:
            HISTORICAL.CHILD_PATH = original_child_path
            HISTORICAL._PRODUCTION_CHILD_PATH = original_child_alias
        HISTORICAL._require_production_callpoints()

    with tempfile.TemporaryDirectory(
            prefix="autotqft-historical-replay-cheap-") as root:
        _must_fail(lambda: HISTORICAL._require_legacy_repository(root))

    _must_fail(lambda: REAL.main([
        "--candidate-result-root", "/not/read",
        "--candidate-validator-repo", "/not/read",
    ]), errors=(REAL.HistoricalRank3ReplayIntegrationRejected,))

    public_main = REAL.main
    original_real_guard = REAL._require_production_callpoints
    original_real_alias = REAL._PRODUCTION_GUARD
    for mode in ("direct", "alias", "dual"):
        entered = []

        def forged_real_guard():
            entered.append(True)

        if mode in ("direct", "dual"):
            REAL._require_production_callpoints = forged_real_guard
        if mode in ("alias", "dual"):
            REAL._PRODUCTION_GUARD = forged_real_guard
        try:
            _must_fail(lambda: public_main([]), errors=(
                REAL.HistoricalRank3ReplayIntegrationRejected,))
        finally:
            REAL._require_production_callpoints = original_real_guard
            REAL._PRODUCTION_GUARD = original_real_alias
        assert entered == []
        REAL._require_production_callpoints()

    print(
        "bounded rank3 historical replay bridge: PASS "
        "(current_schema=6 legacy_schema=5 occurrences=31 "
        "groups=16,6,6,3 real_replay=UNRUN)")


if __name__ == "__main__":
    main()
