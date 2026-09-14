"""Complete R4_005 A1-even control through the existing general owners."""

import copy
import hashlib
import os

from autotqft.evidence import exact_json as CI
import causal_discovery_bounded_multi_n_runner_core as COHORT
import scalar_fusion_subcategory_proposal as SUBCATEGORY
from autotqft.completion import quantum_group as A1
from autotqft.identity import complete_scalar as IDENTITY
from autotqft.verification import closed_object as OBJECT
from autotqft.verification import independent_scalar_c6 as C6
import solver_verifier_contract as CONTRACT


def _must_fail(action):
    try:
        action()
    except (TypeError, ValueError):
        return
    raise AssertionError("invalid complete R4_005 subcategory output was accepted")


def main():
    if not (
            os.environ.get("JULIA_BIN") and
            os.environ.get("JULIA_VERIFY_PROJECT")):
        print(
            "category_l0_rank4_a1_level7_even_proposal_test=UNRUN "
            "exact Julia runtime unavailable")
        return
    # A fixed scientific control needs no ring-specific production wrapper.
    # The N-only target is frozen independently of the source-blind A1 parent.
    cohort = COHORT.BoundedCohortRunner(4).load_cohort()
    assert cohort["ring_count"] == 10
    targets = [row for row in cohort["rings"] if row["ring_id"] == "R4_005"]
    assert len(targets) == 1 and targets[0]["cohort_ordinal"] == 5
    target = targets[0]["input_spec"]
    assert target["labels"] == ["1", "2", "3", "4"] and target["unit"] == "1"
    assert not target["F"] and not target["R"]
    parent = A1.generate_primary(7)["spec"]
    assert parent["labels"] == [str(index) for index in range(8)]
    assert parent["unit"] == "0" and parent["ring"] == "A1-level-7-fusion-ring"
    output = SUBCATEGORY.enumerate_proposals(parent, target)
    assert output["parent_fusion_subring_count"] == 4
    assert output["target_rank"] == 4 and output["rank_matched_subring_count"] == 1
    assert output["accounting"] == {
        "every_parent_fusion_subring_enumerated": True,
        "every_target_rank_subring_classified_by_complete_fibre": True,
        "raw_embedding_count": 1, "complete_presentations_materialized": 1,
    }
    assert len(output["proposals"]) == 1
    proposal = output["proposals"][0]
    assert proposal["source_subset"] == ["0", "2", "4", "6"]
    assert proposal["source_to_target"] == [
        {"source_label": "0", "target_label": "1"},
        {"source_label": "2", "target_label": "4"},
        {"source_label": "4", "target_label": "3"},
        {"source_label": "6", "target_label": "2"},
    ]
    spec = proposal["spec"]
    assert spec["ring"] == "R4_005" and spec["N"] == target["N"]
    assert (len(spec["N"]), len(spec["F"]), len(spec["R"])) == (
        30, 335, 23)
    assert proposal["coordinate_counts"] == {"N": 30, "F": 335, "R": 23}
    assert output["scientific_verdict"] == proposal["scientific_verdict"] == "NONE"
    assert output["parent_structure_primary_independent_equal"] is True
    assert output["subrings"][0]["complete_isomorphism_fibre"][
        "primary_independent_exact_fibre_equal"] is True
    assert all(value is False for value in output["authorities"].values())

    # Reopen the generic derivation from complete supplied bytes, not by
    # regenerating the A1 parent or keeping an obsolete proposal archive API.
    original_generate = A1.generate_primary
    A1.generate_primary = lambda *_args, **_kwargs: (_ for _ in ()).throw(
        AssertionError("subcategory output replay regenerated the parent"))
    try:
        assert SUBCATEGORY.validate_output(output, parent, target) == output
        forged = copy.deepcopy(output)
        forged["proposals"][0]["spec"]["R"].pop(next(iter(spec["R"])))
        _must_fail(lambda: SUBCATEGORY.validate_output(forged, parent, target))
        forged = copy.deepcopy(output)
        forged["proposals"][0]["source_to_target"][1]["target_label"] = "3"
        _must_fail(lambda: SUBCATEGORY.validate_output(forged, parent, target))
    finally:
        A1.generate_primary = original_generate

    raw = CI.canonical_bytes(spec)
    reference = CONTRACT.artifact_reference(
        "r4-a1-even-control-sha256-" + hashlib.sha256(raw).hexdigest(),
        "spec@v3", raw)
    execution = OBJECT.execute_closed_presentation(
        reference, raw, "braided_fusion_category")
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
        "N/F/R=30/335/23 complete_subcategory_replay_without_julia=PASS "
        "ordinary_exact_braided_verdict=PROVED independent_c6=PROVED "
        "exact_sp2_identity=PASS")


if __name__ == "__main__":
    main()
