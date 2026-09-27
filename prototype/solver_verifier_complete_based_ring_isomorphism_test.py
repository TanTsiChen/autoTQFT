#!/usr/bin/env python3
"""Focused exact/adversarial controls for complete based-ring fibres."""

import copy
import itertools
from unittest.mock import patch

from autotqft.evidence import exact_json as CI
from autotqft.identity import spine as SPINE
import solver_verifier_complete_based_ring_isomorphism as FIBRE
import solver_verifier_complete_based_ring_isomorphism_independent as INDEPENDENT


def _subject(labels, unit, product):
    rows = []
    for a in labels:
        for b in labels:
            c = product[(a, b)]
            rows.append([a, b, c, 1])
    rows.sort(key=lambda row: tuple(labels.index(value) for value in row[:3]))
    return {
        "labels": list(labels),
        "unit": unit,
        "N": rows,
        "zero_coefficients_implicit": True,
    }


def _group(labels, table):
    return _subject(labels, labels[0], {
        (labels[a], labels[b]): labels[table[a][b]]
        for a in range(len(labels)) for b in range(len(labels))})


def _rejects(callable_):
    try:
        callable_()
    except (FIBRE.CompleteBasedRingIsomorphismRejected,
            INDEPENDENT.CompleteBasedRingIndependentRejected):
        return
    raise AssertionError("malformed complete-fibre input was accepted")


def _brute_mapping_rows(source, product):
    """Tiny-test oracle that enumerates every label permutation."""
    source_labels = source["labels"]
    product_labels = product["labels"]
    source_n = {tuple(row[:3]): row[3] for row in source["N"]}
    product_n = {tuple(row[:3]): row[3] for row in product["N"]}
    rows = []
    for images in itertools.permutations(product_labels):
        mapping = dict(zip(source_labels, images))
        if mapping[source["unit"]] != product["unit"]:
            continue
        if all(
                source_n.get((a, b, c), 0) ==
                product_n.get((mapping[a], mapping[b], mapping[c]), 0)
                for a in source_labels for b in source_labels
                for c in source_labels):
            rows.append(INDEPENDENT._mapping_row(
                tuple(source_labels), mapping))
    positions = {label: index for index, label in enumerate(product_labels)}
    rows.sort(key=lambda row: tuple(
        positions[item["product_label"]] for item in row["images"]))
    return rows


def main():
    # The consumer's shared input check must preserve the complete integer
    # domain. These 625 rank-three tables have an independent one-polynomial
    # associativity criterion, including multiplicities and exact negatives.
    from completeness_semantics_test import rank_three_ring_controls
    for spec, associative in rank_three_ring_controls():
        labels = spec["basis_labels"]
        subject = dict(labels=labels, unit=spec["unit_label"],
            N=sorted([[row[k] for k in ("a", "b", "c", "n")]
                      for row in spec["fusion_coefficients"]],
                     key=lambda row: tuple(labels.index(x) for x in row[:3])),
            zero_coefficients_implicit=True)
        if associative:
            assert INDEPENDENT._subject(subject)["document"] == subject
            reordered = copy.deepcopy(subject)
            reordered["labels"].reverse()
            reordered["N"].sort(key=lambda row: tuple(reordered["labels"].index(x) for x in row[:3]))
            assert FIBRE.enumerate_complete_fibre(subject, reordered)["complete_mapping_fibre"] == (
                _brute_mapping_rows(subject, reordered))
        else:
            _rejects(lambda: INDEPENDENT._subject(subject))

    z3 = _group(("1", "a", "b"), (
        (0, 1, 2), (1, 2, 0), (2, 0, 1)))
    renamed = _group(("u", "y", "x"), (
        (0, 1, 2), (1, 2, 0), (2, 0, 1)))
    fibre = FIBRE.enumerate_complete_fibre(z3, renamed)
    assert fibre["mapping_count"] == 2
    assert [[entry["product_label"] for entry in row["images"]]
            for row in fibre["complete_mapping_fibre"]] == [
                ["u", "y", "x"], ["u", "x", "y"]]
    assert fibre["primary_independent_exact_fibre_equal"] is True
    # Temporary input-codec labels never narrow the original fibre domain.
    unusual = _group(("unit|label", "0", "0|"), (
        (0, 1, 2), (1, 2, 0), (2, 0, 1)))
    unusual_fibre, unusual_duals = FIBRE.enumerate_complete_fibre(
        z3, unusual, with_duals=True)
    assert unusual_fibre["mapping_count"] == 2
    assert unusual_fibre["product_labels"] == unusual["labels"]
    assert unusual_duals["product"] == {"unit|label":"unit|label", "0":"0|", "0|":"0"}
    with patch.object(INDEPENDENT, "_subject", wraps=INDEPENDENT._subject) as parse:
        result, duals = FIBRE.enumerate_complete_fibre(z3, renamed, with_duals=True)
    assert parse.call_count == 2 and result == fibre
    assert duals == {"source":{"1":"1","a":"b","b":"a"},
                     "product":{"u":"u","y":"x","x":"y"}}
    duals["product"]["y"] = "wrong"
    assert FIBRE.enumerate_complete_fibre(z3,renamed,with_duals=True)[1]["product"]["y"] == "x"
    # Both algorithms consume the copied inputs checked at call entry. A
    # progress callback cannot mutate them by changing the caller's raw data;
    # a later separate call must still reject that malformed raw input.
    raw_source, raw_product = copy.deepcopy(z3), copy.deepcopy(renamed)
    def mutate_raw(_event):
        raw_source["N"][0][3] = True
        raw_product["unit"] = "absent"
    assert FIBRE.enumerate_complete_fibre(raw_source,raw_product,progress=mutate_raw) == fibre
    _rejects(lambda: FIBRE.enumerate_complete_fibre(raw_source,renamed))
    _rejects(lambda: FIBRE.enumerate_complete_fibre(z3,raw_product))
    _rejects(lambda: INDEPENDENT.reconstruct(raw_source,renamed))
    _rejects(lambda: INDEPENDENT.reconstruct(z3,raw_product))
    primary = FIBRE._complete_primary
    def mutating_primary(source, product, **kwargs):
        result = primary(source, product, **kwargs)
        source["tensor"]["1","1","1"] = 999
        product["dual"]["y"] = "wrong"
        return result
    with patch.object(FIBRE, "_complete_primary", side_effect=mutating_primary):
        isolated, isolated_duals = FIBRE.enumerate_complete_fibre(z3,renamed,with_duals=True)
    assert isolated == fibre and isolated_duals["product"]["y"] == "x"

    progress = []
    observed_fibre = FIBRE.enumerate_complete_fibre(
        z3, renamed, progress=progress.append)
    assert CI.canonical_bytes(observed_fibre) == CI.canonical_bytes(fibre)
    assert [(row["phase"], row["state"]) for row in progress] == [
        ("PRIMARY_TENSOR_GRAPH", "STARTED"),
        ("PRIMARY_TENSOR_GRAPH", "RETURNED"),
        ("PRIMARY_AUTOMORPHISM_GROUP", "STARTED"),
        ("PRIMARY_AUTOMORPHISM_GROUP", "RETURNED"),
        ("PRIMARY_COMPLETE_FIBRE", "STARTED"),
        ("PRIMARY_COMPLETE_FIBRE", "RETURNED"),
        ("INDEPENDENT_FIXED_ORDER_CONSTRAINT_BACKTRACK", "STARTED"),
        ("INDEPENDENT_FIXED_ORDER_CONSTRAINT_BACKTRACK", "RETURNED"),
    ]
    assert progress[1]["isomorphic"] is True
    assert progress[3]["automorphism_order"] == 2
    assert [row["completed"] for row in progress[4:6]] == [0,2]
    assert all(row["total"] == 2 for row in progress[4:6])
    assert all(row.get(
        "colour_preserving_candidate_bijection_count",
        row.get("candidate_bijection_count")) == 2 for row in progress[6:])
    assert [row["complete_candidates_checked"] for row in progress[6:]] == [0,2]
    assert progress[6]["search_nodes_visited"] == 0
    assert progress[7]["search_nodes_visited"] > 0

    chunked_progress = []
    primary_chunk = SPINE._ISOMORPHISM_PROGRESS_CHUNK
    independent_chunk = INDEPENDENT._PROGRESS_CHUNK
    try:
        SPINE._ISOMORPHISM_PROGRESS_CHUNK = 1
        INDEPENDENT._PROGRESS_CHUNK = 1
        chunked_fibre = FIBRE.enumerate_complete_fibre(
            z3, renamed, progress=chunked_progress.append)
    finally:
        SPINE._ISOMORPHISM_PROGRESS_CHUNK = primary_chunk
        INDEPENDENT._PROGRESS_CHUNK = independent_chunk
    assert CI.canonical_bytes(chunked_fibre) == CI.canonical_bytes(fibre)
    assert {row["phase"] for row in chunked_progress
            if row["state"] == "OBSERVED"} == {
                "PRIMARY_COMPLETE_FIBRE",
                "INDEPENDENT_FIXED_ORDER_CONSTRAINT_BACKTRACK",
            }

    def broken_progress(_event):
        raise OSError("synthetic progress sink failure")

    broken_observed = FIBRE.enumerate_complete_fibre(
        z3, renamed, progress=broken_progress)
    assert CI.canonical_bytes(broken_observed) == CI.canonical_bytes(fibre)

    for owner, name, phase in (
            (SPINE, "_tensor_graph", "PRIMARY_TENSOR_GRAPH"),
            (SPINE, "_tensor_automorphisms", "PRIMARY_AUTOMORPHISM_GROUP"),
            (SPINE.PermutationGroup, "generate_schreier_sims", "PRIMARY_COMPLETE_FIBRE")):
        failed_progress = []
        failure = RuntimeError("native graph or group operation failed")
        with patch.object(owner, name, side_effect=failure):
            try:
                FIBRE.enumerate_complete_fibre(z3, renamed, progress=failed_progress.append)
            except RuntimeError as exc:
                assert exc is failure
            else:
                raise AssertionError("operational failure returned a mathematical fibre")
        assert failed_progress[-1]["phase"] == phase
        assert failed_progress[-1]["state"] == "FAILED"

    # V4 has S3 based-ring automorphisms; every one must be retained.
    v4 = _group(("1", "a", "b", "c"), (
        (0, 1, 2, 3), (1, 0, 3, 2),
        (2, 3, 0, 1), (3, 2, 1, 0)))
    v4_fibre = FIBRE.enumerate_complete_fibre(v4, v4)
    assert v4_fibre["mapping_count"] == 6
    assert len({tuple(entry["product_label"] for entry in row["images"])
                for row in v4_fibre["complete_mapping_fibre"]}) == 6
    for left, right in ((z3, renamed), (v4, v4)):
        independent = INDEPENDENT.reconstruct(left, right)
        assert independent["complete_mapping_fibre"] == (
            _brute_mapping_rows(left, right))

    # Prefix extension must inspect all three tensor positions, not assume
    # commutativity. Check the complete noncommutative S3 group-ring fibre
    # against a third, unpruned permutation oracle.
    permutations = list(itertools.permutations(range(3)))
    labels = tuple(str(i) for i in range(len(permutations)))
    s3 = _group(labels, tuple(tuple(permutations.index(tuple(a[b[i]] for i in range(3)))
                                   for b in permutations) for a in permutations))
    primary = FIBRE._complete_primary(INDEPENDENT._subject(s3), INDEPENDENT._subject(s3))
    s3_fibre = FIBRE.enumerate_complete_fibre(s3, s3)
    assert s3_fibre["mapping_count"] == 6
    assert primary["complete_mapping_fibre"] == s3_fibre["complete_mapping_fibre"] == _brute_mapping_rows(s3,s3)
    # Independent evidence must not become a second call to the shared kernel.
    with patch.object(SPINE, "based_ring_isomorphisms", return_value=[]):
        assert INDEPENDENT.reconstruct(s3,s3)["mapping_count"] == 6
        _rejects(lambda: FIBRE.enumerate_complete_fibre(s3,s3))
    with patch.object(INDEPENDENT, "validate_result", wraps=INDEPENDENT.validate_result) as validate:
        assert FIBRE.validate_result(s3_fibre) == s3_fibre
    assert validate.call_count == 1

    # The rank-15 cyclic group ring has one 14-label coarse colour block.
    # The former independent implementation materialized 14! permutations;
    # exact fixed-order prefix constraints reach only its eight automorphisms.
    z15_labels = tuple(str(value) for value in range(15))
    z15 = _group(z15_labels, tuple(
        tuple((left + right) % 15 for right in range(15))
        for left in range(15)))
    z15_progress = []
    z15_fibre = FIBRE.enumerate_complete_fibre(
        z15, z15, progress=z15_progress.append)
    assert z15_fibre["mapping_count"] == 8
    assert z15_fibre["independent_enumerated_candidate_bijection_count"] == 8
    independent_return = next(row for row in z15_progress if
        row["phase"] == "INDEPENDENT_FIXED_ORDER_CONSTRAINT_BACKTRACK" and
        row["state"] == "RETURNED")
    assert independent_return[
        "colour_preserving_candidate_bijection_count"] == (
            87178291200)
    assert independent_return["complete_candidates_checked"] == 8
    assert independent_return["search_nodes_visited"] < 1000

    # Same rank and unit, but Z4 and V4 are not isomorphic.  Empty is a
    # complete exact fibre, not a category/error/disposition verdict.
    z4 = _group(("1", "p", "q", "r"), (
        (0, 1, 2, 3), (1, 2, 3, 0),
        (2, 3, 0, 1), (3, 0, 1, 2)))
    empty = FIBRE.enumerate_complete_fibre(z4, v4)
    assert empty["mapping_count"] == 0
    assert empty["complete_mapping_fibre"] == []
    assert all(empty[key] is False for key in empty if key.endswith("_authority"))

    reordered = copy.deepcopy(z3)
    reordered["N"][0], reordered["N"][1] = (
        reordered["N"][1], reordered["N"][0])
    _rejects(lambda: FIBRE.enumerate_complete_fibre(reordered, renamed))
    bad_unit = copy.deepcopy(z3)
    bad_unit["unit"] = "a"
    _rejects(lambda: FIBRE.enumerate_complete_fibre(bad_unit, renamed))
    bad_n = copy.deepcopy(z3)
    bad_n["N"][0][3] = True
    _rejects(lambda: FIBRE.enumerate_complete_fibre(bad_n, renamed))
    escalated = copy.deepcopy(fibre)
    escalated["category_equivalence_authority"] = True
    _rejects(lambda: FIBRE.validate_result(escalated))
    for field in ("independent_enumerated_candidate_bijection_count",
                  "primary_independent_exact_fibre_equal", "mapping_count"):
        missing = copy.deepcopy(fibre)
        del missing[field]
        _rejects(lambda: FIBRE.validate_result(missing))
    extra = dict(fibre, unrelated=True)
    _rejects(lambda: FIBRE.validate_result(extra))
    omitted = copy.deepcopy(fibre)
    omitted["complete_mapping_fibre"].pop()
    omitted["mapping_count"] -= 1
    # An envelope alone cannot prove exhaustive enumeration.  Persisted
    # consumption must replay both exact subjects and both algorithms.
    FIBRE.validate_result(omitted)
    _rejects(lambda: FIBRE.replay_result(omitted, z3, renamed))

    # Complete replay proves the mathematical fibre, not the historical
    # search algorithm's work count. Both telemetry fields stay validated
    # and unchanged; this is not permission to ignore mappings or subjects.
    counters = ("enumerated_candidate_bijection_count",
                "independent_enumerated_candidate_bijection_count")
    for fields in ((counters[0],), (counters[1],), counters):
        recorded = copy.deepcopy(fibre)
        for field in fields:
            recorded[field] += 7
        original = CI.canonical_bytes(recorded)
        assert FIBRE.replay_result(recorded, z3, renamed) == recorded
        assert CI.canonical_bytes(recorded) == original
    for field in counters:
        for value in (-1, True, "2"):
            malformed = dict(fibre, **{field: value})
            _rejects(lambda: FIBRE.replay_result(malformed, z3, renamed))
    detached = dict(fibre, source_subject_sha256="0" * 64)
    _rejects(lambda: FIBRE.replay_result(detached, z3, renamed))
    with patch.object(INDEPENDENT, "_reconstruct", side_effect=TimeoutError("unavailable")):
        try:
            FIBRE.replay_result(recorded, z3, renamed)
        except TimeoutError:
            pass
        else:
            raise AssertionError("recorded fibre substituted for unavailable fresh evidence")

    print(
        "solver_verifier_complete_based_ring_isomorphism_test=PASS "
        "z3_maps=2 v4_maps=6 z4_v4_maps=0 no_category_authority")


if __name__ == "__main__":
    main()
