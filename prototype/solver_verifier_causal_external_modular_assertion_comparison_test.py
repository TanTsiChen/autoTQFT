#!/usr/bin/env python3
"""Focused binding controls for package/source exact modular comparison."""

from __future__ import annotations

import copy
from pathlib import Path

import canonical_identity as CI
import solver_verifier_causal_external_modular_assertion_comparison as JOIN
import solver_verifier_causal_product_modular_projection_independent as PRODUCT_I


HERE = Path(__file__).resolve().parent


def _must_fail(action, label, expected=(ValueError, RuntimeError, TypeError)):
    try:
        action()
    except expected:
        return
    raise AssertionError("external modular comparison accepted " + label)


def _contexts():
    specification = CI.loads_exact_json(
        (HERE / "fixtures" / "scalar_refinement_z3_parent.spec.json").read_text())
    product_datum = PRODUCT_I.project(specification)
    product_subject = {
        "labels": specification["labels"],
        "unit": specification["unit"],
        "N": specification["N"],
        "zero_coefficients_implicit": True,
    }
    source_subject = copy.deepcopy(product_subject)
    source_datum = {
        "schema": JOIN.COMPARISON_I.SOURCE_SCHEMA,
        "labels": product_datum["labels"],
        "unit_label": product_datum["unit_label"],
        "anyonwiki_convention_s": copy.deepcopy(
            product_datum["anyonwiki_convention_s"]),
        "twist_phases_mod_1": copy.deepcopy(
            product_datum["twist_phases_mod_1"]),
    }

    product = {
        "projection_id": "causal-product-modular-projection-1",
        "release_package_id": "causal-family-release-package-1",
        "selected_assurance_id": "causal-family-release-assurance-1",
        "specification_id": "scientific-artifact-specification-1",
        "primary_projection_id": "causal-product-primary-projection-1",
        "independent_projection_id": "causal-product-independent-projection-1",
        "subject": product_subject,
        "datum": product_datum,
    }
    source = {
        "record_id": "anyonwiki:based-ring:synthetic-z3",
        "primary_receipt_id": "anyonwiki-source-primary-1",
        "independent_receipt_id": "anyonwiki-source-independent-1",
        "projection_sha256": "a" * 64,
        "exact_fp_derivation_id": "anyonwiki-exact-fp-derivation-1",
        "source_block_id": 1,
        "block_ordinal": 1,
        "pair_ordinal": 1,
        "subject": source_subject,
        "datum": source_datum,
    }
    return product, source


def main():
    product, source = _contexts()
    original_compare = JOIN.COMPARISON.compare_prepared
    compare_calls = []

    def counted_compare(*args, **kwargs):
        compare_calls.append(1)
        return original_compare(*args, **kwargs)

    JOIN.COMPARISON.compare_prepared = counted_compare
    try:
        execution = JOIN._execute_from_contexts(
            product, source, product_execution=None,
            source_primary=None, source_independent=None)
        result = execution.result
    finally:
        JOIN.COMPARISON.compare_prepared = original_compare
    assert len(compare_calls) == 1
    assert JOIN.validate_result(result) == result
    body = result["body"]
    assert body["comparison"]["outcome"] == "COMPATIBLE_FIBRE"
    assert body["comparison"]["based_ring_mapping_count"] == 2
    assert body["comparison"]["compatible_mapping_count"] == 2
    assert all(body[field] is True for field in JOIN._TRUE_FIELDS)
    assert all(body[field] is False for field in JOIN._FALSE_FIELDS)
    assert body["binding"]["source_primary_receipt_id"] == (
        "anyonwiki-source-primary-1")
    _must_fail(lambda: execution.__reduce__(), "a serializable execution")

    mutated_source = copy.deepcopy(source)
    mutated_source["datum"]["twist_phases_mod_1"]["a"] = [1, 7]
    mismatch = JOIN._execute_from_contexts(
        product, mutated_source, product_execution=None,
        source_primary=None, source_independent=None).result
    assert mismatch["body"]["comparison"]["outcome"] == (
        "EXACT_ASSERTION_NONMATCH")
    assert mismatch["body"]["comparison"]["compatible_mapping_count"] == 0

    escalated = copy.deepcopy(result)
    escalated["body"]["product_authority"] = True
    escalated["comparison_id"] = JOIN._content_id(escalated["body"])
    _must_fail(lambda: JOIN.validate_result(escalated), "product authority")

    detached = copy.deepcopy(result)
    detached["body"]["binding"]["source_datum_sha256"] = "0" * 64
    detached["comparison_id"] = JOIN._content_id(detached["body"])
    _must_fail(lambda: JOIN.validate_result(detached), "a detached source datum")

    for value in (0, True, "1"):
        malformed_block = copy.deepcopy(result)
        malformed_block["body"]["binding"]["source_block_id"] = value
        malformed_block["comparison_id"] = JOIN._content_id(
            malformed_block["body"])
        _must_fail(
            lambda value=malformed_block: JOIN.validate_result(value),
            "a non-positive or non-integer source block identity")

    _must_fail(
        lambda: JOIN.execute_comparison(
            product, source, source_block_ordinal=1, source_pair_ordinal=1),
        "raw dictionaries in place of process-local executions")

    print(
        "solver_verifier_causal_external_modular_assertion_comparison_test="
        "PASS normalized live-root binding; complete fibre; no disposition")


if __name__ == "__main__":
    main()
