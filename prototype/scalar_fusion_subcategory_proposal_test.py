"""Focused controls for complete scalar full-subcategory proposals."""

import copy

import scalar_fusion_subcategory_proposal as PROPOSAL


def _pointed_spec(order, *, ring, cat, labels=None):
    labels = labels or [str(index) for index in range(order)]
    if len(labels) != order:
        raise AssertionError("pointed control labels differ from the group order")
    unit = labels[0]
    add = lambda left, right: labels[
        (labels.index(left) + labels.index(right)) % order]
    rows = [
        [left, right, add(left, right), 1]
        for left in labels for right in labels]
    nonunit = labels[1:]
    f_values = {}
    for a in nonunit:
        for b in nonunit:
            for c in nonunit:
                d = add(add(a, b), c)
                e = add(a, b)
                f = add(b, c)
                f_values["|".join((a, b, c, d, e, f))] = {
                    "rat": [1, 1]}
    r_values = {
        "|".join((a, b, add(a, b))): {"rat": [1, 1]}
        for a in nonunit for b in nonunit}
    return {
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "ring": ring,
        "cat": cat,
        "labels": labels,
        "unit": unit,
        "N": rows,
        "F": f_values,
        "R": r_values,
        "unrecognised": [],
        "multiplicity_free": True,
    }


def _must_fail(action):
    try:
        action()
    except (TypeError, ValueError):
        return
    raise AssertionError("invalid fusion-subcategory proposal was accepted")


def main():
    parent = _pointed_spec(4, ring="Z4", cat="Vec(Z4)-trivial")
    target = _pointed_spec(
        2, ring="Z2-target", cat="", labels=["u", "x"])
    target["F"] = {}
    target["R"] = {}
    output = PROPOSAL.enumerate_proposals(parent, target)
    assert PROPOSAL.validate_output(output, parent, target) == output
    assert output["scientific_verdict"] == "NONE"
    assert all(value is False for value in output["authorities"].values())
    assert output["parent_structure_primary_independent_equal"] is True
    assert output["subrings"][0]["complete_isomorphism_fibre"][
        "primary_independent_exact_fibre_equal"] is True
    assert output["parent_fusion_subring_count"] == 3
    assert output["rank_matched_subring_count"] == 1
    assert output["accounting"] == {
        "every_parent_fusion_subring_enumerated": True,
        "every_target_rank_subring_classified_by_complete_fibre": True,
        "raw_embedding_count": 1,
        "complete_presentations_materialized": 1,
    }
    row = output["proposals"][0]
    assert row["source_subset"] == ["0", "2"]
    assert row["source_to_target"] == [
        {"source_label": "0", "target_label": "u"},
        {"source_label": "2", "target_label": "x"},
    ]
    assert row["coordinate_counts"] == {"N": 4, "F": 1, "R": 1}
    assert row["spec"]["F"] == {
        "x|x|x|x|u|u": {"rat": [1, 1]}}
    assert row["spec"]["R"] == {
        "x|x|u": {"rat": [1, 1]}}

    forged = copy.deepcopy(output)
    forged["proposals"][0]["spec"]["R"]["x|x|u"] = {"rat": [-1, 1]}
    _must_fail(lambda: PROPOSAL.validate_output(forged, parent, target))

    target_with_coordinates = copy.deepcopy(target)
    target_with_coordinates["R"] = {"x|x|u": {"rat": [1, 1]}}
    _must_fail(lambda: PROPOSAL.enumerate_proposals(
        parent, target_with_coordinates))

    broken_parent = copy.deepcopy(parent)
    broken_parent["N"] = [
        row for row in broken_parent["N"]
        if row[:3] != ["2", "2", "0"]]
    _must_fail(lambda: PROPOSAL.enumerate_proposals(broken_parent, target))

    incomplete_parent = copy.deepcopy(parent)
    del incomplete_parent["F"][next(iter(incomplete_parent["F"]))]
    _must_fail(lambda: PROPOSAL.enumerate_proposals(
        incomplete_parent, target))

    overcomplete_parent = copy.deepcopy(parent)
    overcomplete_parent["F"]["1|1|1|0|0|0"] = {"rat": [1, 1]}
    _must_fail(lambda: PROPOSAL.enumerate_proposals(
        overcomplete_parent, target))

    original_replay = PROPOSAL.STRUCTURE_INDEPENDENT.replay
    PROPOSAL.STRUCTURE_INDEPENDENT.replay = (
        lambda *_args, **_kwargs: (_ for _ in ()).throw(
            PROPOSAL.STRUCTURE_INDEPENDENT.
            BasedRingExactStructureIndependentRejected("forced mismatch")))
    try:
        _must_fail(lambda: PROPOSAL.enumerate_proposals(parent, target))
    finally:
        PROPOSAL.STRUCTURE_INDEPENDENT.replay = original_replay

    print(
        "scalar_fusion_subcategory_proposal_test=PASS complete parent "
        "subring census primary+independent replay, exact N fibres, exact "
        "F/R key universes, lossless restriction, mutation controls, and "
        "zero leaked authority")


if __name__ == "__main__":
    main()
