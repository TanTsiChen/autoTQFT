#!/usr/bin/env python3
"""Real full-current-scope F/R reference-index requalification harness.

This intentionally includes the one-time 35-item batched-versus-singleton
R-SP2 differential and is not a routine development hot-path test.
"""

import collections
import os

import solver_verifier_local_verification_campaign as CAMPAIGN
import solver_verifier_own_canon_scalar_reference_index as INDEX


CURRENT_SNAPSHOT_SENTINELS = {
    "complete_occurrence_count": 5566,
    "object_tree_occurrence_count": 5560,
    "positive_witness_occurrence_count": 6,
    "v1_outside_lane_count": 5235,
    "current_v2_count": 325,
    "current_v2_f_parent_count": 100,
    "current_v2_r_child_count": 201,
    "current_v2_source_negative_assertion_count": 24,
}


def main():
    if not (
            os.environ.get("JULIA_BIN") and
            os.environ.get("JULIA_VERIFY_PROJECT")):
        print(
            "solver_verifier_own_canon_scalar_reference_index_integration_"
            "test: exact runtime unavailable; no full-scope verdict")
        return

    plan = INDEX.plan_current_reference_index()
    plan_body = plan.document["body"]
    assert plan_body["record_counts"] == CURRENT_SNAPSHOT_SENTINELS
    assert plan_body["parent_route_counts"] == {
        "EXACT_ROUTE_PENDING": 25,
        INDEX.TYPED_UNRESOLVED: 75,
        INDEX.REJECTED: 0,
    }
    assert plan_body["child_route_counts"] == {
        "EXACT_ROUTE_PENDING": 35,
        INDEX.TYPED_UNRESOLVED: 166,
        INDEX.REJECTED: 0,
    }
    assert plan_body["exact_route_n_domain_count"] == 10
    assert collections.Counter(
        row["source_assertion_review_state"]
        for row in plan_body["source_negative_assertions"]) == {
            "UNDER_REVIEW_NO_CURRENT_INVALIDATION_EVENT": 18,
            "INVALIDATED_WITH_SEPARATE_POSITIVE_WITNESS": 6,
        }
    exact_no_r = [
        row for row in plan_body["parent_actions"]
        if row["planned_action"] == "CURRENT_C4_THEN_F_SP2" and
        row["r_child_source_state"] ==
            "SOURCE_ABSENT_NO_NEGATIVE_INFERENCE"]
    exact_only_selector_r = [
        row for row in plan._parents
        if row["planned_action"] == "CURRENT_C4_THEN_F_SP2" and
        row["declared_r_child_occurrence_count"] and
        not any(
            child["planned_action"] == "CURRENT_C5_THEN_R_SP2" and
            child["parent_action_id"] == row["parent_action_id"]
            for child in plan._children)]
    assert len(exact_no_r) == 6
    assert len(exact_only_selector_r) == 4

    with CAMPAIGN.LocalVerificationCampaignSession() as verifier:
        index = INDEX.build_current_reference_index(
            plan, verifier, environment=os.environ)
        verifier_telemetry = verifier.telemetry
    body = index.document["body"]
    assert body["parent_disposition_counts"] == {
        INDEX.EXACT_SUPPORTED: 25,
        INDEX.TYPED_UNRESOLVED: 75,
        INDEX.REJECTED: 0,
        INDEX.OPERATIONAL: 0,
    }
    assert body["child_disposition_counts"] == {
        INDEX.EXACT_SUPPORTED: 35,
        INDEX.TYPED_UNRESOLVED: 166,
        INDEX.REJECTED: 0,
        INDEX.OPERATIONAL: 0,
    }
    topology = body["execution_topology"]
    assert topology == {
        "verifier_session_count": 1,
        "c4_batch_request_count": 1,
        "c4_parent_item_count": 25,
        "c5_batch_request_count": 15,
        "c5_child_item_count": 35,
        "c5_parent_load_count": 15,
        "parent_c4_rerun_per_child_count": 0,
        "identity_batch_request_count": 1,
        "identity_process_launch_attempt_count": 1,
        "identity_process_completed_count": 1,
        "identity_n_domain_count": 10,
        "identity_f_item_count": 25,
        "identity_r_item_count": 35,
    }
    assert verifier_telemetry["worker_process_started_count"] == 1
    assert verifier_telemetry["scientific_exact_n_domain_count"] == 10
    assert verifier_telemetry[
        "scientific_fusion_presentation_evaluation_count"] == 25
    assert verifier_telemetry[
        "scientific_braided_presentation_evaluation_count"] == 35
    assert verifier_telemetry["scientific_parent_load_count"] == 15
    assert sum(
        len(bucket["occurrence_action_ids"])
        for bucket in body["fusion_identity_buckets"]) == 25
    assert sum(
        len(bucket["occurrence_action_ids"])
        for bucket in body["braided_identity_buckets"]) == 35

    differential = INDEX.differential_braided_batch_against_singletons(
        index, plan, environment=os.environ)
    assert differential["checked_occurrence_count"] == 35
    assert differential["all_supported_braided_occurrences_checked"] is True
    assert differential["c4_rerun_count"] == 0
    assert differential["c5_rerun_count"] == 0
    assert differential["production_hot_path_authority"] is False

    print(
        "solver_verifier_own_canon_scalar_reference_index_integration_test: "
        "current snapshot 5566 occurrence accounting PASS; one canonical "
        "worker executed C1=10/C4=25/C5=35 with 15 parent loads, one "
        "N-grouped identity process computed F-SP2=25 and R-SP2=35, all 35 "
        "R-SP2 results matched singleton semantics, and 75 F plus 166 R "
        "finite-selector actions remained typed unresolved")


if __name__ == "__main__":
    main()
