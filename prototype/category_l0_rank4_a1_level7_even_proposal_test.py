"""Complete R4_005 A1-even control through the existing general owners."""

import copy
import hashlib
import os

from autotqft.evidence import exact_json as CI
from autotqft.search import bounded_scalar as COHORT
from autotqft.search import subcategory as SUBCATEGORY
from autotqft.identity import spine as FUSION
import based_ring_exact_structure_independent as INDEPENDENT
import solver_verifier_complete_based_ring_isomorphism as FIBRE
from autotqft.completion import quantum_group as A1
from autotqft.identity import complete_scalar as IDENTITY
from autotqft.verification import closed_object as OBJECT
from autotqft.verification import independent_scalar_c6 as C6
from autotqft.evidence import reference as REFERENCE


def _must_fail(action):
    try:
        action()
    except (TypeError, ValueError):
        return
    raise AssertionError("invalid complete R4_005 subcategory output was accepted")


def complete_target_transports(parent, target):
    """Exercise current mathematical owners directly; no proposal/output envelope."""
    if target["F"] or target["R"]:
        raise ValueError("this target-transport control requires an N-only target")
    subsets = FUSION.full_fusion_subcategories(parent)
    independent = INDEPENDENT.reconstruct(dict(rank=len(parent["labels"]), labels=parent["labels"],
        unit_label=parent["unit"], coefficients=parent["N"], zero_coefficients_implicit=True))
    if subsets != independent["fusion_subrings"]:
        raise ValueError("complete parent subcategory lattice differs from independent reconstruction")
    def subject(spec):
        positions = {label: i for i, label in enumerate(spec["labels"])}
        rows = sorted(spec["N"], key=lambda row: tuple(positions[a] for a in row[:3]))
        return dict(labels=spec["labels"], unit=spec["unit"], N=rows, zero_coefficients_implicit=True)
    fibres, proposals = [], []
    for subset in subsets:
        if len(subset) != len(target["labels"]):
            continue
        restricted = SUBCATEGORY.restrict_spec(parent, subset)
        fibre = FIBRE.enumerate_complete_fibre(subject(restricted), subject(target))
        fibres.append({"source_subset": subset, "complete_isomorphism_fibre": fibre, "mapping_count": fibre["mapping_count"]})
        for row in fibre["complete_mapping_fibre"]:
            mapping = {image["source_label"]: image["product_label"] for image in row["images"]}
            child = SUBCATEGORY.restrict_spec(restricted, subset, label_map=mapping)
            # Use the independent target's basis order and metadata after full N matching.
            assert sorted(child["N"]) == sorted(target["N"])
            spec = copy.deepcopy(target)
            spec.update(F=child["F"], R=child["R"],
                cat=parent["cat"] + "::full-subcategory[" + ",".join(subset) + "]")
            SUBCATEGORY.SPEC.validate_complete(spec)
            proposals.append(dict(source_subset=subset,
                source_to_target=[dict(source_label=a, target_label=mapping[a]) for a in subset], spec=spec))
    return subsets, fibres, proposals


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
    cohort = COHORT.BoundedCohort(4).load_cohort()
    assert cohort["ring_count"] == 10
    targets = [row for row in cohort["rings"] if row["ring_id"] == "R4_005"]
    assert len(targets) == 1 and targets[0]["cohort_ordinal"] == 5
    target = targets[0]["input_spec"]
    assert target["labels"] == ["1", "2", "3", "4"] and target["unit"] == "1"
    assert not target["F"] and not target["R"]
    parent = A1.generate_primary(7)["spec"]
    assert parent["labels"] == [str(index) for index in range(8)]
    assert parent["unit"] == "0" and parent["ring"] == "A1-level-7-fusion-ring"
    subsets, fibres, proposals = complete_target_transports(parent, target)
    assert len(subsets) == 4 and len(fibres) == len(proposals) == 1
    assert fibres[0]["mapping_count"] == 1
    assert fibres[0]["complete_isomorphism_fibre"]["primary_independent_exact_fibre_equal"] is True
    proposal = proposals[0]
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
    # Reproduce the whole supplied-data derivation without regenerating the
    # parent; this is mathematics, not an extra persisted-proposal reader.
    original_generate = A1.generate_primary
    A1.generate_primary = lambda *_args, **_kwargs: (_ for _ in ()).throw(
        AssertionError("subcategory output replay regenerated the parent"))
    try:
        assert complete_target_transports(parent, target) == (subsets, fibres, proposals)
        incomplete = copy.deepcopy(parent)
        incomplete["R"].pop(next(iter(parent["R"])))
        _must_fail(lambda: complete_target_transports(incomplete, target))
        _must_fail(lambda: SUBCATEGORY.restrict_spec(parent, proposal["source_subset"],
            label_map={a: "same" for a in proposal["source_subset"]}))
    finally:
        A1.generate_primary = original_generate

    raw = CI.canonical_bytes(spec)
    reference = REFERENCE.build(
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
    assert c6_implementation["body"]["sources"] == {name: data.decode("utf-8") for name, data in _sources.items()}
    assert not any(name.endswith("/Verify.jl") for name in _sources)
    assert not _closure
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
