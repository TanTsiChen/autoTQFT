#!/usr/bin/env python3
"""Focused ordinary-batch controls for rank-eight group proposals."""

from __future__ import annotations

import canonical_identity as CI
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_adapter_test as FIXTURES
import solver_verifier_proposal_adapters_v2_candidate as ADAPTER
import solver_verifier_rank8_group_rep_proposal_adapter_candidate as ROUTE
import category_l0_rank8_group_rep_proposals_candidate as GROUP


def _must_reject(action, label):
    try:
        action()
    except ROUTE.Rank8GroupRepProposalAdapterRejected:
        return
    raise AssertionError(label)


def main():
    rows = []
    for family, n_raw in GROUP.routed_inputs():
        n_reference = CONTRACT.artifact_reference(
            "rank8-group-input-" + GROUP._sha256(n_raw),
            "complete-exact-n-presentation@v1", n_raw)
        fusion_batch = ROUTE.propose_scalar_fusion(n_reference, n_raw)
        fusion_id, fusion_reference, fusion_raw = ROUTE.proposal_reference(
            fusion_batch)
        fusion = CI.loads_exact_json(fusion_raw.decode("utf-8"))
        assert fusion["F"] and not fusion["R"]
        assert fusion["N"] == CI.loads_exact_json(n_raw.decode("utf-8"))["N"]
        request_body = fusion_batch.request["body"]
        assert request_body["query_kind"] == "find_one_presentation"
        assert request_body["target_profile"] == "fusion-category-validity@v1"
        assert request_body["presentation_profile"] == (
            ADAPTER.FUSION_PRESENTATION_PROFILE)
        assert request_body["solver_route_profile"] == (
            "scalar-pentagon-normal-return-batch@v1")
        assert request_body["source_mode"] == ROUTE.SOURCE_MODE
        assert fusion_batch.bundle["body"]["execution_outcome"] == "COMPLETED"
        accounting = fusion_batch.bundle["body"]["materialization_accounting"]
        assert accounting["raw_engine_candidates_seen"] == 1
        assert accounting["complete_presentations_materialized"] == 1
        assert accounting["distinct_complete_presentations"] == 1
        assert accounting["emitted_distinct_proposals"] == 1
        assert accounting["byte_duplicate_materializations"] == 0
        assert accounting["all_raw_candidate_dispositions_accounted"] is True
        assert accounting[
            "all_materialized_complete_presentations_accounted"] is True

        original_runtime = FIXTURES.RUNTIME.observe
        FIXTURES.RUNTIME.observe = lambda *_args, **_kwargs: {
            "schema": FIXTURES.RUNTIME.SCHEMA,
            "attestation_id": "focused-rank8-group-runtime",
        }
        try:
            fusion_execution = FIXTURES._fusion_execution(
                fusion_reference, fusion_raw)
        finally:
            FIXTURES.RUNTIME.observe = original_runtime
        braiding_batch = ROUTE.propose_scalar_braiding(fusion_execution)
        braided_id, braided_reference, braided_raw = ROUTE.proposal_reference(
            braiding_batch)
        braided = CI.loads_exact_json(braided_raw.decode("utf-8"))
        assert braided["N"] == fusion["N"]
        assert braided["F"] == fusion["F"]
        assert braided["R"]
        assert braiding_batch.request["body"]["input_artifacts"] == [
            fusion_reference,
            CONTRACT.document_reference(fusion_execution.receipt),
        ]
        assert braiding_batch.request["body"]["exact_coordinate_domain"] == (
            fusion_reference)
        assert braiding_batch.request["body"]["solver_route_profile"] == (
            "scalar-hexagon-normal-return-batch@v1")
        assert braiding_batch.request["body"]["source_mode"] == ROUTE.SOURCE_MODE
        assert braiding_batch.bundle["body"]["execution_outcome"] == "COMPLETED"
        assert fusion_id != braided_id
        assert fusion_reference["artifact_schema"] == (
            ADAPTER.FUSION_PRESENTATION_PROFILE)
        assert braided_reference["artifact_schema"] == (
            ADAPTER.BRAIDED_PRESENTATION_PROFILE)
        rows.append((family, len(fusion["F"]), len(braided["R"])))

        _must_reject(
            lambda: ROUTE.propose_scalar_fusion(
                n_reference, n_raw, source_mode="synthetic_regression"),
            family + " alternate source mode survived")

    assert rows == [
        ("Rep(D20)", 991, 73),
        ("Rep(D26)", 1399, 91),
        ("Rep(Dic5)", 991, 73),
    ]
    unrelated_family, unrelated_raw = GROUP.routed_inputs()[0]
    changed = bytearray(unrelated_raw)
    changed[-1] = ord(" ")
    reference = CONTRACT.artifact_reference(
        "rank8-changed-input", "complete-exact-n-presentation@v1",
        bytes(changed))
    _must_reject(
        lambda: ROUTE.propose_scalar_fusion(reference, bytes(changed)),
        unrelated_family + " noncanonical input survived")

    print(
        "solver_verifier_rank8_group_rep_proposal_adapter_candidate_test: "
        "PASS families=3 fusion_batches=3 braiding_batches=3 "
        "ordinary_verifier_routes=true authority=untrusted")


if __name__ == "__main__":
    main()
