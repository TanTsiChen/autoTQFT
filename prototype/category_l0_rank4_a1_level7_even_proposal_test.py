"""Complete focused A1-even proposal-to-identity control for R4_005."""

import os

import canonical_identity as CI
import category_l0_rank4_a1_level7_even_proposal as ROUTE
from autotqft.identity import complete_scalar as IDENTITY
from autotqft.verification import independent_scalar_c6 as C6
import solver_verifier_contract as CONTRACT


def _must_fail(action):
    try:
        action()
    except (TypeError, ValueError):
        return
    raise AssertionError("invalid retained R4_005 proposal closure was accepted")


def main():
    if not (
            os.environ.get("JULIA_BIN") and
            os.environ.get("JULIA_VERIFY_PROJECT")):
        print(
            "category_l0_rank4_a1_level7_even_proposal_test=UNRUN "
            "exact Julia runtime unavailable")
        return
    result = ROUTE.propose(source_mode="source_blind_discovery")
    batch = result["proposal_batch"]
    request = batch.request
    bundle = batch.bundle
    CONTRACT.validate_solver_request(request)
    CONTRACT.validate_solver_proposal_bundle(bundle, request)
    assert request["body"]["solver_route_profile"] == ROUTE.ROUTE
    assert request["body"]["query_kind"] == "complete_partial_presentation"
    assert request["body"]["exact_coordinate_domain"] == (
        request["body"]["input_artifacts"][0])
    assert bundle["body"]["scientific_verdict"] == "NONE"
    assert bundle["body"]["materialization_accounting"] == {
        "raw_engine_candidates_seen": 1,
        "complete_presentations_materialized": 1,
        "distinct_complete_presentations": 1,
        "emitted_distinct_proposals": 1,
        "byte_duplicate_materializations": 0,
        "all_raw_candidate_dispositions_accounted": True,
        "all_materialized_complete_presentations_accounted": True,
    }
    assert len(batch.proposal_ids) == 1
    reference, raw = batch.proposal(batch.proposal_ids[0])
    spec = CI.loads_exact_json(raw.decode("utf-8"))
    assert spec["ring"] == ROUTE.RING_ID
    assert (len(spec["N"]), len(spec["F"]), len(spec["R"])) == (
        30, 335, 23)
    output = result["subcategory_output"]
    assert output["parent_structure_primary_independent_equal"] is True
    assert output["subrings"][0]["complete_isomorphism_fibre"][
        "primary_independent_exact_fibre_equal"] is True
    assert output["proposals"][0]["source_to_target"] == (
        ROUTE.EXPECTED_SOURCE_TO_TARGET)
    assert all(value is False for value in output["authorities"].values())

    references, resolver = ROUTE.proposal_artifact_state(result)
    original_generate = ROUTE.A1.generate_primary
    ROUTE.A1.generate_primary = lambda *_args, **_kwargs: (_ for _ in ()).throw(
        AssertionError("durable proposal replay invoked Julia"))
    try:
        replayed = ROUTE.replay_artifact_closure(references, resolver)
    finally:
        ROUTE.A1.generate_primary = original_generate
    replayed_references, replayed_resolver = ROUTE.proposal_artifact_state(
        replayed)
    assert replayed_references == references
    assert replayed_resolver == resolver
    _must_fail(lambda: ROUTE.replay_artifact_closure(
        references[:-1], {
            reference["artifact_id"]: resolver[reference["artifact_id"]]
            for reference in references[:-1]}))
    damaged = dict(resolver)
    damaged[references[0]["artifact_id"]] += b"\n"
    _must_fail(lambda: ROUTE.replay_artifact_closure(references, damaged))

    execution = ROUTE.verify_one(result)
    receipt = execution.receipt
    assert receipt["body"]["outcome"] == "PROVED"
    assert receipt["body"]["verifier_role"] == "primary_exact"
    assert receipt["body"]["solver_invoked"] is False
    assert any(
        row["cost_class"] == "C4_global_coherence"
        for row in receipt["body"]["predicate_plan"])
    assert any(
        row["cost_class"] == "C5_child_profile"
        for row in receipt["body"]["predicate_plan"])
    assert execution.artifact_bytes(receipt["receipt_id"]) == (
        CI.canonical_bytes(receipt))

    # Keep the scientific assurance direct: the shared independent C6 kernel
    # consumes the same complete bytes in one fresh Julia process.  R4_005
    # needs no private archive/wrapper hierarchy around that general check.
    fusion = [{"presentation": reference, "spec": spec}]
    braided = [{
        "presentation": reference,
        "parent_fusion_presentation": reference,
        "spec": spec,
    }]
    c6_input = C6.build_input(reference["artifact_id"], fusion, braided)
    c6_implementation, _raw, _reference, _closure, _sources = (
        C6.implementation_snapshot())
    assert c6_implementation["body"]["primary_verify_jl_imported"] is False
    clean = C6.scrubbed_environment(os.environ.copy())
    runtime = C6.observe_runtime(clean)
    c6_kernel, c6_raw = C6.run_kernel(c6_input, runtime, clean)
    assert C6.validate_kernel(c6_kernel, c6_input["document"]) == c6_kernel
    assert c6_raw == CI.canonical_bytes(c6_kernel)
    assert c6_kernel["fusion_execution_count"] == 1
    assert c6_kernel["braided_kernel_execution_count"] == 1
    assert c6_kernel["fusion_results"][0]["fusion"]["outcome"] == "PROVED"
    assert C6.braided_outcome(c6_kernel["braided_results"][0]) == "PROVED"

    # The current family-neutral identity owner independently validates the
    # complete coordinate domain and the Julia-produced SP2 envelopes.
    identity_kernel = IDENTITY.compute_complete_scalar_braided_identity_kernel(
        raw, os.environ.copy())
    assert IDENTITY.validate_complete_scalar_braided_identity_kernel(
        raw, identity_kernel) == identity_kernel
    assert identity_kernel["fusion_semantic_parent"]["id"] == (
        "SP2-sha256-de42b8923b8ffa68d5020c2a2c5ab1f1c615c5a8dd14c376d6215ff67386e9c7")
    assert identity_kernel["semantic_subject"]["id"] == (
        "SP2-sha256-555fea25333a8ab5dfc56897a560fbbc8366a1ce976da12b132e681ee1ed840d")

    print(
        "category_l0_rank4_a1_level7_even_proposal_test=PASS "
        "R4_005=A1_7_even mapping=0:1,2:4,4:3,6:2 "
        "N/F/R=30/335/23 byte_replay_without_julia=PASS "
        "ordinary_exact_braided_verdict=PROVED independent_c6=PROVED "
        "exact_sp2_identity=PASS")


if __name__ == "__main__":
    main()
