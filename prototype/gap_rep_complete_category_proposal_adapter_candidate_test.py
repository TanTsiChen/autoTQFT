#!/usr/bin/env python3
"""Focused real controls for the GAP-to-complete-category proposal bridge."""

from __future__ import annotations

import argparse
import copy
import os
from pathlib import Path
import tempfile

import canonical_identity as CI
import discovery_campaign as CAMPAIGN
import gap_rep_character_fusion_trial_candidate as GAP_TRIAL
import gap_rep_complete_category_proposal_adapter_candidate as ADAPTER
import solver_verifier_complete_scalar_category_identity as SCALAR_IDENTITY
import solver_verifier_contract as CONTRACT
import solver_verifier_object_executor as EXECUTOR


_EXPECTED = {
    "rep_s3": {
        "family": "Rep(S3)",
        "profile": "scalar@v1",
        "counts": (11, 24, 6),
        "spec_sha256": (
            "09dea7776d97bf193ad029466437885623e3e43c303472ac2ded55bbe9dc1219"),
        "verification_route": "exact-scalar-closed-object@v1",
    },
    "rep_d11_order_22": {
        "family": "Rep(D11-order22)",
        "profile": "scalar@v1",
        "counts": (79, 876, 66),
        "spec_sha256": (
            "5fa6c9068b5b38d7f419fb0c5c393b66fe11e2a315e6b27dba7afe7eb1622293"),
        "verification_route": "exact-scalar-closed-object@v1",
    },
    "rep_a4": {
        "family": "Rep(A4)",
        "profile": "multiplicity@v2",
        "counts": (19, 123, 15),
        "spec_sha256": (
            "af60573ebb6160f5517f531cad8cd9cd2a83af61e24114828727d8200747df36"),
        "verification_route": "exact-matrix-closed-object@v1",
    },
}


def _must_reject(operation, fragment=None):
    try:
        operation()
    except (
            ADAPTER.GapRepCompleteCategoryProposalRejected,
            GAP_TRIAL.TrialValidationError) as exc:
        if fragment is not None:
            assert fragment in str(exc), str(exc)
        return
    raise AssertionError("invalid GAP complete-category proposal was accepted")


def _assert_runtime():
    for name in ("GAP_BIN", "JULIA_BIN"):
        value = os.environ.get(name, "")
        assert value and os.path.isfile(value) and os.access(value, os.X_OK), (
            "source the persistent machine-local environment before this test: " +
            name)


def _verify_closed(observation, root):
    body = observation["body"]
    expected = _EXPECTED[body["group_identifier"]]
    relative = body["spec_artifact"]["file"]
    raw = (Path(root) / relative).read_bytes()
    reference = CONTRACT.artifact_reference(
        "gap-rep-complete-category-subject-" + expected["spec_sha256"],
        "complete-exact-nfr-presentation@v1", raw)
    execution = EXECUTOR.execute_closed_presentation(
        reference, raw, "braided_fusion_category")
    CONTRACT.validate_verification_receipt(execution.receipt)
    receipt = execution.receipt["body"]
    assert receipt["outcome"] == "PROVED", receipt
    assert receipt["subject"] == reference
    assert receipt["verification_scope"] == "one_closed_presentation"
    assert receipt["verification_route_profile"] == expected[
        "verification_route"]
    spec = CI.loads_exact_json(raw.decode("utf-8"))
    if spec["indexing"] == "scalar@v1":
        identity_stages = []
        subject = SCALAR_IDENTITY.compute_complete_scalar_braided_identity(
            raw, dict(os.environ), stage_observer=identity_stages.append)
        assert identity_stages == ["IDENTITY_KERNEL_INVOKED"]
        assert subject["id"].startswith("SP2-sha256-")
        return {
            "verification_route": receipt["verification_route_profile"],
            "disposition": "TERMINAL_COMPLETE_VERIFIED_IDENTITY",
            "braided_category_identity_id": subject["id"],
            "category_identity_computed": True,
        }
    assert spec["indexing"] == "multiplicity@v2"
    return {
        "verification_route": receipt["verification_route_profile"],
        "disposition": "VERIFIED_IDENTITY_CAPABILITY_UNAVAILABLE",
        "braided_category_identity_id": None,
        "category_identity_computed": False,
    }


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-general-verifier", action="store_true")
    arguments = parser.parse_args(argv)
    _assert_runtime()

    trial = GAP_TRIAL.build_trial()
    plan = ADAPTER.build_plan(trial)
    ADAPTER.validate_plan(plan, trial)
    assert plan["body"]["member_count"] == 3
    assert plan["body"]["complete_NFR_materialized_member_count"] == 0
    assert plan["body"]["gap_singular_interface_invoked"] is False
    assert [row["group_identifier"] for row in plan["body"]["members"]] == (
        list(_EXPECTED))
    for member in plan["body"]["members"]:
        expected = _EXPECTED[member["group_identifier"]]
        assert member["category_family"] == expected["family"]
        assert member["presentation_profile"] == expected["profile"]
        assert member["complete_gap_character_and_full_N_replayed"] is True
        assert member["complete_N_bridge_to_constructor_labels"] is True
        assert member["constructor_materialization_started"] is False
        assert member["F_coordinates_present"] is False
        assert member["R_coordinates_present"] is False

    changed_plan = copy.deepcopy(plan)
    changed_plan["body"]["members"][0]["category_family"] = "Rep(other)"
    _must_reject(
        lambda: ADAPTER.validate_plan(changed_plan, trial), "identity")
    changed_trial = copy.deepcopy(trial)
    changed_trial["gap_export"]["groups"][0][
        "fusion_coefficients"][0][0][0] += 1
    _must_reject(
        lambda: ADAPTER.build_plan(changed_trial), "tensor coefficients")

    poisoned = dict(os.environ)
    for name in set(CAMPAIGN.EXTERNAL_SOURCE_ENVIRONMENT) | {"KB_DIR"}:
        poisoned[name] = "/must/not/reach/source-blind-constructor"
    clean = ADAPTER._scrubbed_environment(poisoned)
    assert not ((set(CAMPAIGN.EXTERNAL_SOURCE_ENVIRONMENT) | {"KB_DIR"}) &
                set(clean))

    terminal_controls = {}
    with tempfile.TemporaryDirectory(
            prefix="autotqft-gap-rep-complete-proposal-") as root:
        observations = {}
        for identifier, expected in _EXPECTED.items():
            relative = identifier + ".spec.json"
            observation = ADAPTER.materialize_member(
                plan, trial, identifier, root, relative,
                environment=poisoned)
            ADAPTER.validate_materialized(observation, plan, trial, root)
            body = observation["body"]
            constructor = body["constructor"]
            assert body["category_family"] == expected["family"]
            assert body["spec_artifact"]["presentation_profile"] == expected[
                "profile"]
            assert (
                constructor["fusion_nonzero_row_count"],
                constructor["F_coordinate_count"],
                constructor["R_coordinate_count"],
            ) == expected["counts"]
            assert body["spec_artifact"]["sha256"] == expected["spec_sha256"]
            assert body["complete_N_bridge"]["exact_full_N_agreement"] is True
            assert (
                body["complete_N_bridge"]["planned_complete_N_sha256"] ==
                body["complete_N_bridge"]["constructor_complete_N_sha256"])
            assert body["unknown_coordinates_selected"] is False
            assert body["general_solver_invoked"] is False
            assert body["external_database_consumed"] is False
            assert body["gap_singular_interface_invoked"] is False
            assert set(body["authorities"].values()) == {False}
            candidate = body["theory_candidate"]
            assert candidate["body"]["origin"] == {
                "coordinate_lane": "symmetry_coordinate",
                "producer_kind": "deterministic_constructor",
                "producer_ruleset": ADAPTER.PRODUCER_RULESET,
            }
            observations[identifier] = observation
            _must_reject(
                lambda: ADAPTER.materialize_member(
                    plan, trial, identifier, root, relative,
                    environment=poisoned),
                "fresh local file")
            if arguments.run_general_verifier:
                terminal_controls[identifier] = _verify_closed(
                    observation, root)

        tampered = copy.deepcopy(observations["rep_s3"])
        tampered["body"]["general_solver_invoked"] = True
        _must_reject(
            lambda: ADAPTER.validate_materialized(
                tampered, plan, trial, root), "identity")
        malformed = {
            "schema": ADAPTER.OBSERVATION_SCHEMA,
            "body": [],
        }
        malformed["observation_id"] = (
            ADAPTER.OBSERVATION_ID_PREFIX +
            ADAPTER._sha256(CI.canonical_bytes(malformed["body"])))
        _must_reject(
            lambda: ADAPTER.validate_materialized(
                malformed, plan, trial, root), "body")
        spec_path = Path(root) / "rep_s3.spec.json"
        original = CI.loads_exact_json(spec_path.read_text(encoding="utf-8"))
        original["cat"] = "tampered-category"
        spec_path.write_bytes(CI.canonical_bytes(original))
        _must_reject(
            lambda: ADAPTER.validate_materialized(
                observations["rep_s3"], plan, trial, root),
            "complete plan")

    if arguments.run_general_verifier:
        scalar_controls = [
            terminal_controls[identifier]
            for identifier in ("rep_s3", "rep_d11_order_22")]
        assert all(
            row["disposition"] == "TERMINAL_COMPLETE_VERIFIED_IDENTITY" and
            row["category_identity_computed"] is True and
            row["braided_category_identity_id"] is not None
            for row in scalar_controls)
        assert len({
            row["braided_category_identity_id"]
            for row in scalar_controls}) == 2
        matrix_control = terminal_controls["rep_a4"]
        assert matrix_control == {
            "verification_route": "exact-matrix-closed-object@v1",
            "disposition": "VERIFIED_IDENTITY_CAPABILITY_UNAVAILABLE",
            "braided_category_identity_id": None,
            "category_identity_computed": False,
        }
    routes = [
        terminal_controls[identifier]["verification_route"]
        for identifier in _EXPECTED] if terminal_controls else []
    print(
        "gap_rep_complete_category_proposal_adapter_candidate_test: PASS "
        "members=3 complete_N_bridges=3 complete_NFR_proposals=3 "
        "general_verifier_routes=%s scalar_terminal_identities=%d "
        "matrix_identity_gap=%s authorities=false" % (
            ",".join(routes) if routes else "UNRUN",
            sum(row["category_identity_computed"]
                for row in terminal_controls.values()),
            (terminal_controls.get("rep_a4", {}).get("disposition")
             or "UNRUN")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
