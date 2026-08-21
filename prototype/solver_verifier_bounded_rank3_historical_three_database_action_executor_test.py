#!/usr/bin/env python3
"""Cheap focused controls for the historical rank-three action successor."""

from __future__ import annotations

import copy
import inspect
import os
import tempfile

import solver_verifier_bounded_candidate_batch as CURRENT_BATCH
import solver_verifier_bounded_rank3_historical_replay as HISTORICAL
import solver_verifier_bounded_rank3_historical_replay_test as HIST_TEST
import solver_verifier_bounded_rank3_historical_three_database_action_executor as ACTION
import solver_verifier_bounded_rank3_historical_three_database_action_integration as INTEGRATION
import solver_verifier_bounded_three_database_action_executor_test as FIXTURE


def _must_fail(action, errors=(
        ACTION.HistoricalRank3ActionRejected,
        ACTION.HistoricalRank3ActionUnavailable,
        ACTION.HistoricalRank3ActionDisagreement,
        HISTORICAL.HistoricalRank3ReplayRejected,
        HISTORICAL.HistoricalRank3ReplayUnavailable,
        HISTORICAL.HistoricalRank3ReplayDisagreement)):
    try:
        action()
    except errors:
        return
    raise AssertionError("off-contract historical action was accepted")


def main():
    document, raw = FIXTURE._candidate_document()
    prepared = CURRENT_BATCH._derive_prepared(document, raw)
    receipt = HIST_TEST._receipt(prepared["reference"])
    capability = HISTORICAL._nonproduction_seal_prevalidated(
        prepared, receipt,
        _token=HISTORICAL._NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN)
    ordinary_capability = CURRENT_BATCH._nonproduction_seal_prevalidated(
        document, raw,
        _token=CURRENT_BATCH._NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN)
    reference = FIXTURE._reference(ordinary_capability)
    candidate = HISTORICAL._require_nonproduction_candidate_batch(
        capability,
        _token=HISTORICAL._NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN)
    bridge_implementation = HISTORICAL._bridge_implementation_binding(
        ACTION.REPO)
    candidate["historical_replay_implementation"] = bridge_implementation

    enumerate_calls = []
    validate_calls = []
    replay_calls = []

    def enumerate_once(source, product):
        enumerate_calls.append(True)
        return FIXTURE._fibre_result(source, product)

    def validate_once(result):
        validate_calls.append(True)
        return copy.deepcopy(result)

    def replay_once(result, source, product):
        replay_calls.append(True)
        expected = FIXTURE._fibre_result(source, product)
        if result != expected:
            raise ACTION.BASE.FIBRE.CompleteBasedRingIsomorphismRejected(
                "synthetic historical fibre changed")
        return copy.deepcopy(result)

    _must_fail(lambda: ACTION._nonproduction_execute_prepared(
        capability, reference, enumerate_fibre=enumerate_once,
        validate_fibre=validate_once, replay_fibre=replay_once))
    result = ACTION._nonproduction_execute_prepared(
        capability, reference, enumerate_fibre=enumerate_once,
        validate_fibre=validate_once, replay_fibre=replay_once,
        _token=ACTION._NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN)
    assert len(enumerate_calls) == len(validate_calls) == len(replay_calls) == 16
    ACTION._schema_validator().validate(result)
    body = result["body"]
    assert body["candidate_validation_profile"] == HISTORICAL.LEGACY_PROFILE
    assert body["candidate_historical_replay"] == receipt
    assert body["candidate_historical_replay_implementation"] == \
        bridge_implementation
    implementation_paths = tuple(
        row["relative_path"] for row in body["implementation"]["files"])
    expected_paths = tuple(dict.fromkeys((
        "prototype/"
        "solver_verifier_bounded_rank3_historical_three_database_action_executor.py",
        "prototype/schemas/"
        "bounded_rank3_historical_three_database_action_dossier_v1_candidate.schema.json",
        *HISTORICAL._BRIDGE_IMPLEMENTATION_FILES,
        *ACTION.BASE._IMPLEMENTATION_FILES,
    )))
    assert len(implementation_paths) == 15
    assert implementation_paths == expected_paths
    run_source = inspect.getsource(ACTION._run_core)
    assert run_source.index("_PRODUCTION_PREPARE_REFERENCE_EXECUTION(") < \
        run_source.index("_PRODUCTION_REQUIRE_REFERENCE_EXECUTION(") < \
        run_source.index("_PRODUCTION_BASE_EXECUTE(")
    assert run_source.rindex(
        "_PRODUCTION_REQUIRE_CANDIDATE_SNAPSHOT(") < run_source.index(
            "_PRODUCTION_BASE_PUBLISH(")
    validate_source = inspect.getsource(ACTION._validate_dossier_core)
    assert validate_source.index(
        "_PRODUCTION_PREPARE_REFERENCE_EXECUTION(") < \
        validate_source.index("_PRODUCTION_REQUIRE_REFERENCE_EXECUTION(") < \
        validate_source.index("_PRODUCTION_VALIDATE_PREPARED(")
    assert body["coverage"]["candidate_occurrence_count"] == 31
    assert body["coverage"]["reference_occurrence_count"] == 3848
    assert body["coverage"]["cartesian_occurrence_pair_count"] == 119288
    assert body["execution_topology"]["candidate_result_full_reopen_count"] == 1
    assert body["execution_topology"][
        "complete_n_unique_pair_execution_count"] == 16
    assert body["execution_topology"]["candidate_c4_execution_count"] == 0
    assert body["execution_topology"]["candidate_c5_execution_count"] == 0
    assert body["execution_topology"]["candidate_julia_sp2_execution_count"] == 0
    assert not any(body[field] for field in ACTION.BASE._FALSE_AUTHORITIES)

    base = ACTION._base_action_projection_core(result)
    ACTION.BASE._schema_validator().validate(base)
    assert base["schema"] == ACTION.BASE.SCHEMA
    assert base["body"]["candidate_result"] == receipt["body"]["result"]
    assert "candidate_validation_profile" not in base["body"]
    assert "candidate_historical_replay" not in base["body"]
    assert "candidate_historical_replay_implementation" not in base["body"]
    _must_fail(lambda: ACTION.base_action_projection(result))
    _must_fail(lambda: ACTION.execution_document(result))
    _must_fail(lambda: ACTION._seal_execution((result, candidate, reference)))
    assert not hasattr(ACTION, "_PRODUCTION_EXECUTION_FACTORY_TOKEN")
    assert not hasattr(ACTION, "_PRODUCTION_EXECUTION_SEAL_ALIAS")
    unconstructed = object.__new__(ACTION.HistoricalRank3ActionExecution)
    object.__setattr__(
        unconstructed, "_document_bytes", ACTION._canonical_bytes(result))
    try:
        unconstructed._document_bytes = ACTION._canonical_bytes(result)
    except AttributeError:
        pass
    else:
        raise AssertionError("execution type allowed attribute reassignment")
    try:
        unconstructed._document["body"]["novelty_authority"] = True
    except AttributeError:
        pass
    else:
        raise AssertionError("execution type exposed a mutable nested document")

    authority_remint = copy.deepcopy(result)
    authority_remint["body"]["novelty_authority"] = True
    authority_remint["dossier_id"] = ACTION._dossier_id(
        authority_remint["body"])
    ACTION._schema_validator().validate(authority_remint)
    _must_fail(lambda: ACTION.base_action_projection(authority_remint))
    _must_fail(lambda: ACTION._seal_execution((
        authority_remint, copy.deepcopy(candidate),
        copy.deepcopy(reference))))

    coordinated = copy.deepcopy(result)
    coordinated["body"]["candidate_historical_replay"]["body"][
        "historical_replay_runtime"]["pyvenv_cfg_sha256"] = "f" * 64
    coordinated["body"]["candidate_historical_replay"]["receipt_id"] = (
        HISTORICAL._receipt_id(
            coordinated["body"]["candidate_historical_replay"]["body"]))
    coordinated["dossier_id"] = ACTION._dossier_id(coordinated["body"])
    ACTION._schema_validator().validate(coordinated)
    _must_fail(lambda: ACTION.base_action_projection(coordinated))
    forged_candidate = copy.deepcopy(candidate)
    forged_candidate["historical_replay_receipt"] = copy.deepcopy(
        coordinated["body"]["candidate_historical_replay"])
    forged_parent = (
        coordinated, forged_candidate, copy.deepcopy(reference))
    _must_fail(lambda: ACTION.HistoricalRank3ActionExecution(
        forged_parent, coordinated, _token=object()))
    _must_fail(lambda: ACTION._seal_execution(forged_parent))

    tampered = copy.deepcopy(result)
    tampered["body"]["candidate_historical_replay"]["body"][
        "identity_occurrence_count"] = 30
    tampered["body"]["candidate_historical_replay"]["receipt_id"] = (
        HISTORICAL._receipt_id(
            tampered["body"]["candidate_historical_replay"]["body"]))
    tampered["dossier_id"] = ACTION._dossier_id(tampered["body"])
    _must_fail(lambda: ACTION._validate_prepared_document(
        tampered, candidate, reference, repo=ACTION.REPO, replay=True,
        replay_fibre=replay_once))
    stale_candidate = copy.deepcopy(candidate)
    stale_candidate["historical_replay_implementation"][0]["sha256"] = \
        "0" * 64
    fibre_calls_before_stale = len(replay_calls)
    _must_fail(lambda: ACTION._validate_prepared_document(
        result, stale_candidate, reference, repo=ACTION.REPO, replay=True,
        replay_fibre=replay_once))
    assert len(replay_calls) == fibre_calls_before_stale

    with tempfile.TemporaryDirectory(
            prefix="autotqft-historical-action-cheap-") as root:
        output = os.path.join(root, "must-not-exist.json")
        _must_fail(lambda: ACTION.run(
            candidate_batch=capability,
            reference_scope_path=os.path.join(root, "scope.json"),
            artifact_roots={}, output_path=output))
        assert not os.path.lexists(output)

    public_run = ACTION.run
    public_validate = ACTION.validate_dossier
    public_projection = ACTION.base_action_projection
    action_guard = ACTION._require_production_callpoints
    action_guard_alias = ACTION._PRODUCTION_GUARD
    for mode in ("direct", "alias", "dual"):
        entered = []

        def forged_guard():
            entered.append(True)

        if mode in ("direct", "dual"):
            ACTION._require_production_callpoints = forged_guard
        if mode in ("alias", "dual"):
            ACTION._PRODUCTION_GUARD = forged_guard
        try:
            with tempfile.TemporaryDirectory(
                    prefix="autotqft-historical-action-sealed-") as root:
                output = os.path.join(root, "must-not-exist.json")
                _must_fail(lambda: public_run(
                    candidate_batch=capability,
                    reference_scope_path=os.path.join(root, "scope.json"),
                    artifact_roots={}, output_path=output))
                assert entered == [] and not os.path.lexists(output)
                _must_fail(lambda: public_validate(
                    result, candidate_batch=capability,
                    reference_scope_path=os.path.join(root, "scope.json"),
                    artifact_roots={}))
                _must_fail(lambda: public_projection(result))
                assert entered == [] and not os.path.lexists(output)
        finally:
            ACTION._require_production_callpoints = action_guard
            ACTION._PRODUCTION_GUARD = action_guard_alias
        ACTION._require_production_callpoints()

    action_callpoints = (
        (HISTORICAL, "require_candidate_batch",
         "_PRODUCTION_HISTORICAL_REQUIRE"),
        (HISTORICAL, "validate_receipt",
         "_PRODUCTION_HISTORICAL_VALIDATE_RECEIPT"),
        (HISTORICAL, "_bridge_implementation_binding",
         "_PRODUCTION_HISTORICAL_IMPLEMENTATION_BINDING"),
        (ACTION.BASE, "_plan", "_PRODUCTION_BASE_PLAN"),
        (ACTION.BASE, "_schema_validator",
         "_PRODUCTION_BASE_SCHEMA_VALIDATOR"),
        (ACTION.BASE.LEGACY.SCOPE, "FrozenThreeDatabaseReferenceScope",
         "_PRODUCTION_REFERENCE_SCOPE_TYPE"),
        (ACTION, "_validate_prepared_document",
         "_PRODUCTION_VALIDATE_PREPARED_DOCUMENT"),
        (ACTION, "_prepare_reference_execution",
         "_PRODUCTION_PREPARE_REFERENCE_EXECUTION"),
        (ACTION, "_validate_prepared", "_PRODUCTION_VALIDATE_PREPARED"),
    )
    for owner, name, alias_name in action_callpoints:
        direct_original = getattr(owner, name)
        alias_original = getattr(ACTION, alias_name)
        for mode in ("direct", "alias", "dual"):
            entered = []

            def injected(*_args, **_kwargs):
                entered.append(True)
                raise AssertionError("injected historical action entered")

            if mode in ("direct", "dual"):
                setattr(owner, name, injected)
            if mode in ("alias", "dual"):
                setattr(ACTION, alias_name, injected)
            try:
                with tempfile.TemporaryDirectory(
                        prefix="autotqft-historical-action-guard-") as root:
                    output = os.path.join(root, "must-not-exist.json")
                    _must_fail(lambda: ACTION.run(
                        candidate_batch=capability,
                        reference_scope_path=os.path.join(root, "scope.json"),
                        artifact_roots={}, output_path=output))
                    assert entered == [] and not os.path.lexists(output)
            finally:
                setattr(owner, name, direct_original)
                setattr(ACTION, alias_name, alias_original)
            ACTION._require_production_callpoints()

    public_bindings = (
        ("validate_dossier", "_PRODUCTION_PUBLIC_VALIDATE",
         public_validate, lambda public: public(
             result, candidate_batch=capability,
             reference_scope_path="/not/read/scope.json", artifact_roots={})),
        ("_validate_dossier_core", "_PRODUCTION_VALIDATE_DOSSIER_CORE",
         public_validate, lambda public: public(
             result, candidate_batch=capability,
             reference_scope_path="/not/read/scope.json", artifact_roots={})),
        ("base_action_projection", "_PRODUCTION_PUBLIC_BASE_PROJECTION",
         public_projection, lambda public: public(result)),
        ("_base_action_projection_core", "_PRODUCTION_BASE_PROJECTION_CORE",
         public_projection, lambda public: public(result)),
    )
    for direct_name, alias_name, public, invoke in public_bindings:
        direct_original = getattr(ACTION, direct_name)
        alias_original = getattr(ACTION, alias_name)
        for mode in ("direct", "alias", "dual"):
            entered = []

            def injected(*_args, **_kwargs):
                entered.append(True)
                raise AssertionError("injected public action route entered")

            if mode in ("direct", "dual"):
                setattr(ACTION, direct_name, injected)
            if mode in ("alias", "dual"):
                setattr(ACTION, alias_name, injected)
            try:
                _must_fail(lambda: invoke(public))
            finally:
                setattr(ACTION, direct_name, direct_original)
                setattr(ACTION, alias_name, alias_original)
            assert entered == []
            ACTION._require_production_callpoints()

    source = inspect.getsource(INTEGRATION._main_core)
    assert source.index("_PRODUCTION_HISTORICAL_REOPEN") < source.index(
        "_PRODUCTION_FRESH_OUTPUT")
    with tempfile.TemporaryDirectory(
            prefix="autotqft-historical-action-integration-") as root:
        output = os.path.join(root, "must-not-exist")
        arguments = [
            "--candidate-result-root", root,
            "--candidate-validator-repo", root,
            "--reference-scope", os.path.join(root, "scope.json"),
            "--anyonwiki-artifact-root", root,
            "--gannon-hoehn-artifact-root", root,
            "--kac-artifact-root", root,
            "--output-dir", output,
            "--run-real-rank3-historical-actions",
        ]
        _must_fail(lambda: INTEGRATION.main(arguments), errors=(
            INTEGRATION.HistoricalRank3ActionIntegrationRejected,
            INTEGRATION.OLD.
            BoundedRank3ThreeDatabaseActionIntegrationRejected,))
        assert not os.path.lexists(output)

        public_main = INTEGRATION.main
        integration_guard = INTEGRATION._require_production_callpoints
        integration_guard_alias = INTEGRATION._PRODUCTION_GUARD
        for mode in ("direct", "alias", "dual"):
            entered = []

            def forged_guard():
                entered.append(True)

            if mode in ("direct", "dual"):
                INTEGRATION._require_production_callpoints = forged_guard
            if mode in ("alias", "dual"):
                INTEGRATION._PRODUCTION_GUARD = forged_guard
            try:
                _must_fail(lambda: public_main(arguments), errors=(
                    INTEGRATION.HistoricalRank3ActionIntegrationRejected,))
                assert entered == [] and not os.path.lexists(output)
            finally:
                INTEGRATION._require_production_callpoints = integration_guard
                INTEGRATION._PRODUCTION_GUARD = integration_guard_alias
            INTEGRATION._require_production_callpoints()

        integration_callpoints = (
            (HISTORICAL, "reopen_candidate_batch",
             "_PRODUCTION_HISTORICAL_REOPEN"),
            (HISTORICAL, "validate_receipt",
             "_PRODUCTION_HISTORICAL_VALIDATE_RECEIPT"),
            (ACTION, "run", "_PRODUCTION_ACTION_RUN"),
            (ACTION, "validate_dossier", "_PRODUCTION_ACTION_VALIDATE"),
            (ACTION, "execution_document",
             "_PRODUCTION_ACTION_EXECUTION_DOCUMENT"),
            (ACTION, "base_action_projection",
             "_PRODUCTION_ACTION_PROJECTION"),
            (INTEGRATION, "_assert_claim", "_PRODUCTION_ASSERT_CLAIM"),
        )
        for owner, name, alias_name in integration_callpoints:
            direct_original = getattr(owner, name)
            alias_original = getattr(INTEGRATION, alias_name)
            for mode in ("direct", "alias", "dual"):
                entered = []

                def injected(*_args, **_kwargs):
                    entered.append(True)
                    raise AssertionError(
                        "injected historical integration entered")

                if mode in ("direct", "dual"):
                    setattr(owner, name, injected)
                if mode in ("alias", "dual"):
                    setattr(INTEGRATION, alias_name, injected)
                try:
                    _must_fail(lambda: INTEGRATION.main(arguments), errors=(
                        INTEGRATION.HistoricalRank3ActionIntegrationRejected,))
                    assert entered == [] and not os.path.lexists(output)
                finally:
                    setattr(owner, name, direct_original)
                    setattr(INTEGRATION, alias_name, alias_original)
                INTEGRATION._require_production_callpoints()

        public_main = INTEGRATION.main
        for direct_name, alias_name in (
                ("main", "_PRODUCTION_PUBLIC_MAIN"),
                ("_main_core", "_PRODUCTION_MAIN_CORE")):
            direct_original = getattr(INTEGRATION, direct_name)
            alias_original = getattr(INTEGRATION, alias_name)
            for mode in ("direct", "alias", "dual"):
                entered = []

                def injected(*_args, **_kwargs):
                    entered.append(True)
                    raise AssertionError(
                        "injected historical integration core entered")

                if mode in ("direct", "dual"):
                    setattr(INTEGRATION, direct_name, injected)
                if mode in ("alias", "dual"):
                    setattr(INTEGRATION, alias_name, injected)
                try:
                    _must_fail(lambda: public_main(arguments), errors=(
                        INTEGRATION.HistoricalRank3ActionIntegrationRejected,))
                finally:
                    setattr(INTEGRATION, direct_name, direct_original)
                    setattr(INTEGRATION, alias_name, alias_original)
                assert entered == [] and not os.path.lexists(output)
                INTEGRATION._require_production_callpoints()

    print(
        "bounded rank3 historical action successor: PASS "
        "(31x3848=119288 unique_fibres=16 real_action=UNRUN)")


if __name__ == "__main__":
    main()
