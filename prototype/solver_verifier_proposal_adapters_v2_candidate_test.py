#!/usr/bin/env python3
"""Direct finite-domain successor-adapter and predecessor-compatibility test."""

import os

import canonical_identity as CI
import solver_verifier_contract as CONTRACT
import solver_verifier_proposal_adapters as BASE
import solver_verifier_proposal_adapters_v2_candidate as ADAPTER


def main():
    original_command = ADAPTER.BASE._proposal_julia_command
    calls = []

    def command(environment, julia, project, *arguments):
        calls.append((environment, julia, project, arguments))
        return ["shared-untrusted-proposer-command"]

    ADAPTER.BASE._proposal_julia_command = command
    try:
        assert ADAPTER._category_driver_command(
            {"runtime": "test"}, "julia", "project", "driver", "arg") == [
                "shared-untrusted-proposer-command"]
    finally:
        ADAPTER.BASE._proposal_julia_command = original_command
    assert calls == [(
        {"runtime": "test"}, "julia", "project", ("driver", "arg"))]

    if not (os.environ.get("JULIA_BIN") and os.environ.get(
            "JULIA_VERIFY_PROJECT")):
        print(
            "solver_verifier_proposal_adapters_v2_candidate_test: runtime "
            "unavailable; no scientific verdict")
        return

    n_only = {
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "ring": "R1_PROPOSAL_ADAPTER_V2",
        "cat": "n-only-parent",
        "labels": ["1"],
        "unit": "1",
        "N": [["1", "1", "1", 1]],
        "F": {},
        "R": {},
        "unrecognised": [],
        "multiplicity_free": True,
    }
    n_raw = CI.canonical_bytes(n_only)
    n_reference = CONTRACT.artifact_reference(
        "proposal-adapter-v2-rank-one-n",
        "complete-exact-n-presentation@v1", n_raw)

    fusion_batch = ADAPTER.propose_scalar_fusion_atlas(
        n_reference, n_raw, source_mode="synthetic_regression")
    assert isinstance(fusion_batch, BASE.ResolvedProposalBatch)
    assert fusion_batch.request["body"]["query_kind"] == (
        "enumerate_declared_finite_solution_domain")
    assert fusion_batch.request["body"]["solver_route_profile"] == (
        "scalar-pentagon-full-ideal-atlas-normal-return-batch@v1")
    assert len(fusion_batch.proposal_ids) == 1
    certificates = fusion_batch.bundle["body"]["certificate_candidates"]
    assert len(certificates) == 1
    assert certificates[0]["certificate_kind"] == (
        "solution_family_coverage")
    assert certificates[0]["scientific_authority"] is False
    certificate_reference = certificates[0]["artifact"]
    assert fusion_batch.artifact_bytes(
        certificate_reference["artifact_id"])

    fusion_execution = ADAPTER.verify_one_proposal(
        fusion_batch, fusion_batch.proposal_ids[0])
    assert fusion_execution.receipt["body"]["outcome"] == "PROVED"

    braiding_batch = ADAPTER.propose_scalar_braiding_family(
        fusion_execution, source_mode="synthetic_regression")
    assert isinstance(braiding_batch, BASE.ResolvedProposalBatch)
    assert braiding_batch.request["body"]["query_kind"] == (
        "enumerate_declared_finite_solution_domain")
    assert braiding_batch.request["body"]["solver_route_profile"] == (
        "scalar-hexagon-enumeration-normal-return-batch@v1")
    assert len(braiding_batch.proposal_ids) == 1
    assert braiding_batch.bundle["body"]["certificate_candidates"] == []
    braided_execution = ADAPTER.verify_one_proposal(
        braiding_batch, braiding_batch.proposal_ids[0],
        parent_execution=fusion_execution)
    assert braided_execution.receipt["body"]["outcome"] == "PROVED"
    assert [
        row["cost_class"]
        for row in braided_execution.receipt["body"]["predicate_plan"]
    ] == ["C0_contract_bytes", "C0_contract_bytes", "C5_child_profile"]

    print(
        "solver_verifier_proposal_adapters_v2_candidate_test: additive "
        "rank-one full-atlas and per-F R-family public routes retain exact "
        "certificate/proposal bytes in the predecessor batch type, preserve "
        "their finite-domain quantifiers, and verify the R child without "
        "repeating C4 or granting producer-side scientific authority")


if __name__ == "__main__":
    main()
