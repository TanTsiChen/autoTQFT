#!/usr/bin/env python3
"""Cheap controls for the inactive rank-four external-action scaffold."""

from __future__ import annotations

import copy
import inspect
import os
import tempfile

import solver_verifier_bounded_rank4_candidate_batch as BATCH
import solver_verifier_bounded_rank4_three_database_action_integration as \
    INTEGRATION


def _must_reject(action):
    try:
        action()
    except (
            BATCH.BoundedRank4CandidateBatchRejected,
            BATCH.BoundedRank4CandidateBatchDisagreement,
            INTEGRATION.BoundedRank4ThreeDatabaseActionIntegrationRejected):
        return
    raise AssertionError("malformed rank-four action scaffold was accepted")


def _must_be_unavailable(action):
    try:
        action()
    except BATCH.BoundedRank4CandidateBatchUnavailable:
        return
    raise AssertionError("inactive rank-four action scaffold became available")


def main() -> None:
    registration = BATCH.load_registration()
    body = registration["body"]
    result = body["candidate_result_registration"]
    action = body["action_denominator"]
    activation = body["activation"]

    assert body["source_denominator"] == {
        "categorical_rank": 4,
        "cohort_record_count": 10,
        "nonzero_n_row_count": 214,
        "cohort_ring_ids": ["R4_%03d" % ordinal for ordinal in range(1, 11)],
    }
    assert result == {
        "result_schema": BATCH.RANK4.RESULT_SCHEMA,
        "result_file": BATCH.RANK4.RESULT_FILE,
        "registered_exact_result": False,
        "exact_result_id": None,
        "exact_result_sha256": None,
        "exact_result_byte_count": None,
        "identity_occurrence_count": None,
        "candidate_exact_n_group_count": None,
        "candidate_exact_n_group_multiplicities": None,
    }
    assert action["reference_scope_occurrence_count"] == 3848
    assert action["cartesian_occurrence_pair_count"] is None
    assert action["complete_n_unique_pair_count"] is None
    assert action["candidate_occurrence_count_is_derived_not_configured"]
    assert action["occurrence_order_and_multiplicity_must_be_preserved"]
    assert action["survivor_count_cap_applied"] is False
    assert activation["status"] == BATCH.REGISTRATION_STATUS
    assert activation["production_candidate_batch_available"] is False
    assert activation["production_action_available"] is False
    assert activation["existing_registered_route_is_rank3_only"] is True
    assert not any(body["authority_boundaries"].values())

    # A coordinated self-hash cannot convert an absent real result into a pin.
    reminted = copy.deepcopy(registration)
    reminted_result = reminted["body"]["candidate_result_registration"]
    reminted_result["registered_exact_result"] = True
    reminted_result["exact_result_id"] = "invented-rank4-result"
    reminted_result["exact_result_sha256"] = "0" * 64
    reminted_result["exact_result_byte_count"] = 1
    reminted_result["identity_occurrence_count"] = 31
    reminted_result["candidate_exact_n_group_count"] = 1
    reminted_result["candidate_exact_n_group_multiplicities"] = [31]
    reminted["registration_id"] = BATCH._registration_id(reminted["body"])
    _must_reject(lambda: BATCH.validate_registration(reminted))

    # Neither 31 nor any other survivor count is a production constant here.
    source = inspect.getsource(BATCH)
    assert "EXPECTED_CANDIDATE_OCCURRENCE_COUNT" not in source
    assert "EXPECTED_CANDIDATE_GROUP_MULTIPLICITIES" not in source
    assert "invented-rank4-result" not in source
    _must_be_unavailable(lambda: BATCH.reopen_candidate_batch(
        BATCH.GENERIC_BATCH.PROFILE,
        result_path="/not/read/rank3.json", result_root="/not/read"))
    for public in (
            BATCH.reopen_candidate_batch, BATCH.require_candidate_batch,
            BATCH.run_registered_action, BATCH.validate_registered_dossier):
        assert "require_frozen_activation(repo)" in inspect.getsource(public)

    # Direct, alias, and coordinated activation-gate replacement all remain
    # typed-unavailable.  The replacement gate and both downstream action
    # callpoints remain unentered, and no path is opened or output created.
    original_gate = BATCH.require_activated_registration
    original_gate_alias = BATCH._PRODUCTION_REQUIRE_ACTIVATED_REGISTRATION
    original_action = BATCH._PRODUCTION_ACTION_RUN
    original_validate = BATCH._PRODUCTION_ACTION_VALIDATE
    gate_entered = []
    action_entered = []
    validate_entered = []

    def bypass_gate(*, repo=BATCH.REPO):
        del repo
        gate_entered.append(True)
        return None

    def forged_action(**_kwargs):
        action_entered.append(True)
        raise AssertionError("forged action entered")

    def forged_validate(*_args, **_kwargs):
        validate_entered.append(True)
        raise AssertionError("forged durable validation entered")

    def public_calls(output_path):
        return (
            lambda: BATCH.reopen_candidate_batch(
                BATCH.PROFILE, result_path="/not/read/result.json",
                result_root="/not/read"),
            lambda: BATCH.require_candidate_batch(object()),
            lambda: BATCH.run_registered_action(
                candidate_result_path="/not/read/result.json",
                candidate_result_root="/not/read",
                reference_scope_path="/not/read/scope.json",
                artifact_roots={}, output_path=output_path),
            lambda: BATCH.validate_registered_dossier(
                {}, candidate_result_path="/not/read/result.json",
                candidate_result_root="/not/read",
                reference_scope_path="/not/read/scope.json",
                artifact_roots={}),
        )

    with tempfile.TemporaryDirectory(
            prefix="autotqft-rank4-gate-closure-") as gate_root:
        forbidden_output = os.path.join(gate_root, "must-not-exist.json")
        BATCH._PRODUCTION_ACTION_RUN = forged_action
        BATCH._PRODUCTION_ACTION_VALIDATE = forged_validate
        try:
            for mode in ("direct", "alias", "dual"):
                BATCH.require_activated_registration = (
                    bypass_gate if mode in ("direct", "dual") else
                    original_gate)
                BATCH._PRODUCTION_REQUIRE_ACTIVATED_REGISTRATION = (
                    bypass_gate if mode in ("alias", "dual") else
                    original_gate_alias)
                for call in public_calls(forbidden_output):
                    _must_be_unavailable(call)
                assert gate_entered == []
                assert action_entered == []
                assert validate_entered == []
                assert not os.path.lexists(forbidden_output)
        finally:
            BATCH.require_activated_registration = original_gate
            BATCH._PRODUCTION_REQUIRE_ACTIVATED_REGISTRATION = (
                original_gate_alias)
            BATCH._PRODUCTION_ACTION_RUN = original_action
            BATCH._PRODUCTION_ACTION_VALIDATE = original_validate

    with tempfile.TemporaryDirectory(
            prefix="autotqft-rank4-action-scaffold-") as root:
        output = os.path.join(root, "must-not-exist")
        arguments = [
            "--candidate-result-root", os.path.join(root, "candidate"),
            "--reference-scope", os.path.join(root, "scope.json"),
            "--anyonwiki-artifact-root", os.path.join(root, "aw"),
            "--gannon-hoehn-artifact-root", os.path.join(root, "ghy"),
            "--kac-artifact-root", os.path.join(root, "kac"),
            "--output-dir", output,
        ]
        _must_reject(lambda: INTEGRATION.main(arguments))
        _must_be_unavailable(lambda: INTEGRATION.main(
            [*arguments, "--run-real-rank4-actions"]))
        assert not os.path.lexists(output)

        original_run = BATCH.run_registered_action
        integration_entered = []

        def forged_integration_action(**_kwargs):
            integration_entered.append(True)
            raise AssertionError("forged integration action entered")

        BATCH.run_registered_action = forged_integration_action
        try:
            _must_reject(lambda: INTEGRATION.main(
                [*arguments, "--run-real-rank4-actions"]))
        finally:
            BATCH.run_registered_action = original_run
        assert integration_entered == []
        assert not os.path.lexists(output)

    integration_source = inspect.getsource(INTEGRATION.main)
    assert integration_source.index(
        "_PRODUCTION_REQUIRE_REGISTRATION") < integration_source.index(
            "candidate_result_path")
    print(
        "bounded rank4 external-action inactive scaffold: PASS "
        "(10 records; 214 N rows; result/occurrences/action unavailable)")


if __name__ == "__main__":
    main()
