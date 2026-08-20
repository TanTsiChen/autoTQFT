#!/usr/bin/env python3
"""Focused complete-fibre controls for exact modular-data comparison."""

import copy
from pathlib import Path

import canonical_identity as CI
import solver_verifier_causal_product_modular_projection_independent as PRODUCT
import solver_verifier_exact_modular_datum_comparison as COMPARISON


HERE = Path(__file__).resolve().parent


def _subject(spec):
    labels = spec["labels"]
    return {
        "labels": list(labels),
        "unit": spec["unit"],
        "N": [list(row) for row in spec["N"]],
        "zero_coefficients_implicit": True,
    }


def _source(kernel, relabel):
    source_labels = [relabel[label] for label in kernel["labels"]]
    inverse = {value: key for key, value in relabel.items()}
    product_s = {
        (row["row_label"], row["column_label"]): row["exact_value"]
        for row in kernel["anyonwiki_convention_s"]}
    return {
        "schema": "exact-labelled-source-modular-datum@v1-candidate",
        "labels": source_labels,
        "unit_label": relabel[kernel["unit_label"]],
        "anyonwiki_convention_s": [
            {
                "row_label": a,
                "column_label": b,
                "exact_value": copy.deepcopy(product_s[
                    (inverse[a], inverse[b])]),
            }
            for a in source_labels for b in source_labels],
        "twist_phases_mod_1": {
            relabel[label]: copy.deepcopy(value)
            for label, value in kernel["twist_phases_mod_1"].items()},
    }


def _relabel_subject(subject, relabel):
    labels = [relabel[label] for label in subject["labels"]]
    return {
        "labels": labels,
        "unit": relabel[subject["unit"]],
        "N": [[relabel[a], relabel[b], relabel[c], value]
              for a, b, c, value in subject["N"]],
        "zero_coefficients_implicit": True,
    }


def _rejects(action):
    try:
        action()
    except (ValueError, RuntimeError):
        return
    raise AssertionError("malformed exact modular comparison was accepted")


def main():
    spec = CI.loads_exact_json((
        HERE / "fixtures" / "scalar_refinement_z3_parent.spec.json"
    ).read_text(encoding="utf-8"))
    product_subject = _subject(spec)
    product = PRODUCT.project(spec)
    relabel = {"1": "u", "a": "x", "b": "y"}
    source_subject = _relabel_subject(product_subject, relabel)
    source = _source(product, relabel)
    result = COMPARISON.compare(
        source_subject, source, product_subject, product)
    # Z3 inversion is a nontrivial based-ring automorphism and this datum is
    # invariant under it.  Both compatible maps must remain in the fibre.
    assert result["based_ring_mapping_count"] == 2
    assert result["compatible_mapping_count"] == 2
    assert result["outcome"] == "COMPATIBLE_FIBRE"
    assert all(row["state"] == "EXACT_MATCH"
               for row in result["mapping_results"])
    assert all(result[key] is False for key in result
               if key.endswith("_authority"))

    prepared = COMPARISON.prepare_complete_fibre(
        source_subject, product_subject)
    original_enumerator = COMPARISON.FIBRE.enumerate_complete_fibre
    original_parser = COMPARISON.FIBRE._parsed

    def no_reenumeration(*_args, **_kwargs):
        raise AssertionError("prepared comparison repeated ring mathematics")

    COMPARISON.FIBRE.enumerate_complete_fibre = no_reenumeration
    COMPARISON.FIBRE._parsed = no_reenumeration
    try:
        assert CI.canonical_bytes(COMPARISON.compare_prepared(
            source_subject, source, product_subject, product,
            prepared)) == CI.canonical_bytes(result)
    finally:
        COMPARISON.FIBRE.enumerate_complete_fibre = original_enumerator
        COMPARISON.FIBRE._parsed = original_parser
    try:
        prepared._fibre_raw = b"changed"
    except AttributeError:
        pass
    else:
        raise AssertionError("prepared complete fibre was mutable")

    one_s_mismatch = copy.deepcopy(source)
    one_s_mismatch["anyonwiki_convention_s"][1]["exact_value"] = {"rat": [0, 1]}
    mismatch = COMPARISON.compare(
        source_subject, one_s_mismatch, product_subject, product)
    assert mismatch["compatible_mapping_count"] == 0
    assert mismatch["outcome"] == "EXACT_ASSERTION_NONMATCH"
    assert sum(row["s_mismatch_count"] for row in mismatch[
        "mapping_results"]) >= 2
    assert CI.canonical_bytes(COMPARISON.compare_prepared(
        source_subject, one_s_mismatch, product_subject, product,
        prepared)) == CI.canonical_bytes(mismatch)
    detached_subject = copy.deepcopy(source_subject)
    detached_subject["labels"] = list(reversed(detached_subject["labels"]))
    _rejects(lambda: COMPARISON.compare_prepared(
        detached_subject, source, product_subject, product, prepared))

    stale = copy.deepcopy(result)
    stale["compatible_mapping_fibre"].pop()
    stale["compatible_mapping_count"] -= 1
    _rejects(lambda: COMPARISON.replay_result(
        stale, source_subject, source, product_subject, product))
    escalated = copy.deepcopy(result)
    escalated["category_equivalence_authority"] = True
    _rejects(lambda: COMPARISON.replay_result(
        escalated, source_subject, source, product_subject, product))
    malformed_h = copy.deepcopy(source)
    malformed_h["twist_phases_mod_1"]["x"] = [True, 1]
    _rejects(lambda: COMPARISON.compare(
        source_subject, malformed_h, product_subject, product))
    detached_dual = copy.deepcopy(product)
    detached_dual["dual_labels"] = {"1": "1", "a": "a", "b": "b"}
    _rejects(lambda: COMPARISON.compare(
        source_subject, source, product_subject, detached_dual))

    print(
        "solver_verifier_exact_modular_datum_comparison_test=PASS "
        "z3_complete_ring_maps=2 compatible_maps=2 exact-mismatch-control")


if __name__ == "__main__":
    main()
