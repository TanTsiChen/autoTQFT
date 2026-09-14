"""Independent exact comparison over a complete based-ring mapping fibre."""

from __future__ import annotations

import copy
import math
from typing import Any

from autotqft.evidence import exact_json as CI
import solver_verifier_causal_product_modular_projection_independent as PRODUCT
from autotqft.backends import exact_algebraic as EXACT


SCHEMA = "exact-modular-datum-comparison@v1-candidate"
SOURCE_SCHEMA = "exact-labelled-source-modular-datum@v1-candidate"
PROFILE = "complete-S_AW-and-h-over-complete-based-ring-fibre@v1"


class ExactModularDatumIndependentRejected(ValueError):
    """The normalized exact inputs or comparison result are malformed."""


def _reject(message: str) -> None:
    raise ExactModularDatumIndependentRejected(message)


def _copy_exact(value: Any) -> Any:
    try:
        return CI.loads_exact_json(CI.canonical_json(value))
    except (TypeError, ValueError) as exc:
        raise ExactModularDatumIndependentRejected(
            "modular comparison input is not exact JSON") from exc


def validate_source_datum(value: Any) -> dict[str, Any]:
    datum = _copy_exact(value)
    if not isinstance(datum, dict) or set(datum) != {
            "schema", "labels", "unit_label", "anyonwiki_convention_s",
            "twist_phases_mod_1"} or datum["schema"] != SOURCE_SCHEMA:
        _reject("source modular datum changed its exact field set")
    labels = datum["labels"]
    if (
            not isinstance(labels, list) or not labels or
            any(not isinstance(label, str) or not label for label in labels) or
            len(labels) != len(set(labels)) or datum["unit_label"] not in labels):
        _reject("source modular datum label domain is malformed")
    rows = datum["anyonwiki_convention_s"]
    if (
            not isinstance(rows, list) or
            [(row.get("row_label"), row.get("column_label")) for row in rows] !=
                [(a, b) for a in labels for b in labels] or
            any(not isinstance(row, dict) or set(row) != {
                "row_label", "column_label", "exact_value"} for row in rows)):
        _reject("source S projection is not complete row-major exact data")
    for row in rows:
        try:
            value = EXACT.decode(row["exact_value"])
            if EXACT.serialize(value) != row["exact_value"]:
                _reject("source S value is not canonical")
        except (EXACT.ProductExactAlgebraicRejected,
                EXACT.ProductExactAlgebraicOperationalUnavailable) as exc:
            raise ExactModularDatumIndependentRejected(
                "source S value violates the exact algebraic contract") from exc
    phases = datum["twist_phases_mod_1"]
    if not isinstance(phases, dict) or set(phases) != set(labels):
        _reject("source h projection does not cover every label exactly once")
    for pair in phases.values():
        if (
                not isinstance(pair, list) or len(pair) != 2 or
                any(type(item) is not int for item in pair) or pair[1] <= 0 or
                not 0 <= pair[0] < pair[1] or
                math.gcd(pair[0], pair[1]) != 1):
            _reject("source h value is not canonical in Q/Z")
    return datum


def _matrices(source: dict, product: dict):
    source_s = {
        (row["row_label"], row["column_label"]): row["exact_value"]
        for row in source["anyonwiki_convention_s"]}
    product_s = {
        (row["row_label"], row["column_label"]): row["exact_value"]
        for row in product["anyonwiki_convention_s"]}
    return source_s, product_s


def _evaluate_validated(
        source: dict[str, Any], product: dict[str, Any],
        complete_mapping_fibre: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Traverse one already canonical pair; the caller owns validation."""
    source_labels = source["labels"]
    product_labels = product["labels"]
    source_s, product_s = _matrices(source, product)
    results = []
    for row in complete_mapping_fibre:
        if not isinstance(row, dict) or set(row) != {"images"}:
            _reject("complete mapping fibre contains a malformed row")
        images = row["images"]
        if (
                [item.get("source_label") for item in images] != source_labels or
                set(item.get("product_label") for item in images) !=
                    set(product_labels)):
            _reject("complete mapping row is not a source-to-product bijection")
        mapping = {
            item["source_label"]: item["product_label"] for item in images}
        inverse = {target: source_label for source_label, target in mapping.items()}
        s_mismatches = []
        for product_a in product_labels:
            for product_b in product_labels:
                source_a = inverse[product_a]
                source_b = inverse[product_b]
                if source_s[(source_a, source_b)] != product_s[
                        (product_a, product_b)]:
                    s_mismatches.append({
                        "source_row_label": source_a,
                        "source_column_label": source_b,
                    })
        s_mismatches.sort(key=lambda item: (
            source_labels.index(item["source_row_label"]),
            source_labels.index(item["source_column_label"])))
        h_mismatches = [
            source_label for source_label in source_labels
            if source["twist_phases_mod_1"][source_label] !=
                product["twist_phases_mod_1"][mapping[source_label]]]
        state = "EXACT_MATCH" if not s_mismatches and not h_mismatches else (
            "EXACT_MISMATCH")
        results.append({
            "mapping": copy.deepcopy(row),
            "state": state,
            "s_coordinate_comparison_count": len(source_labels) ** 2,
            "h_coordinate_comparison_count": len(source_labels),
            "s_mismatch_count": len(s_mismatches),
            "h_mismatch_count": len(h_mismatches),
            "s_mismatch_coordinates": s_mismatches,
            "h_mismatch_labels": h_mismatches,
        })
    return results


def evaluate(
        source_value: Any, product_value: Any,
        complete_mapping_fibre: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Validate and compare by traversing the product basis inversely."""
    source = validate_source_datum(source_value)
    try:
        product = PRODUCT.validate_kernel(product_value)
    except PRODUCT.IndependentProductModularProjectionRejected as exc:
        raise ExactModularDatumIndependentRejected(
            "product modular datum is invalid") from exc
    return _evaluate_validated(source, product, complete_mapping_fibre)


def validate_result(value: Any) -> dict[str, Any]:
    result = _copy_exact(value)
    expected = {
        "schema", "profile", "source_datum_sha256", "product_datum_sha256",
        "based_ring_fibre_source_subject_sha256",
        "based_ring_fibre_product_subject_sha256",
        "based_ring_mapping_count", "mapping_results",
        "compatible_mapping_fibre", "compatible_mapping_count", "outcome",
        "complete_based_ring_fibre_consumed", "all_s_coordinates_compared",
        "all_h_coordinates_compared", "primary_independent_exact_comparison_equal",
        "source_value_truth_authority", "category_equivalence_authority",
        "external_mapping_authority", "external_error_authority",
        "record_disposition_authority", "admission_authority",
        "release_authority", "writer_authority", "product_authority",
        "external_union_authority",
    }
    if (
            not isinstance(result, dict) or set(result) != expected or
            result["schema"] != SCHEMA or result["profile"] != PROFILE or
            any(result[key] is not True for key in (
                "complete_based_ring_fibre_consumed", "all_s_coordinates_compared",
                "all_h_coordinates_compared",
                "primary_independent_exact_comparison_equal")) or
            any(result[key] is not False for key in expected if
                key.endswith("_authority")) or
            type(result["based_ring_mapping_count"]) is not int or
            type(result["compatible_mapping_count"]) is not int or
            result["based_ring_mapping_count"] < 0 or
            not 0 <= result["compatible_mapping_count"] <= result[
                "based_ring_mapping_count"] or
            not isinstance(result["mapping_results"], list) or
            len(result["mapping_results"]) != result[
                "based_ring_mapping_count"] or
            not isinstance(result["compatible_mapping_fibre"], list) or
            len(result["compatible_mapping_fibre"]) != result[
                "compatible_mapping_count"]):
        _reject("exact modular comparison changed its scientific boundary")
    states = []
    matches = []
    for row in result["mapping_results"]:
        required_row = {
            "mapping", "state", "s_coordinate_comparison_count",
            "h_coordinate_comparison_count", "s_mismatch_count",
            "h_mismatch_count", "s_mismatch_coordinates",
            "h_mismatch_labels"}
        if (
                not isinstance(row, dict) or set(row) != required_row or
                row["state"] not in {"EXACT_MATCH", "EXACT_MISMATCH"} or
                any(type(row[key]) is not int or row[key] < 0 for key in (
                    "s_coordinate_comparison_count", "h_coordinate_comparison_count",
                    "s_mismatch_count", "h_mismatch_count")) or
                row["s_mismatch_count"] != len(row["s_mismatch_coordinates"]) or
                row["h_mismatch_count"] != len(row["h_mismatch_labels"]) or
                (row["state"] == "EXACT_MATCH") != (
                    row["s_mismatch_count"] == row["h_mismatch_count"] == 0)):
            _reject("one exact modular mapping evaluation is malformed")
        states.append(row["state"])
        if row["state"] == "EXACT_MATCH":
            matches.append(row["mapping"])
    if result["compatible_mapping_fibre"] != matches:
        _reject("compatible mapping fibre differs from all exact matching rows")
    expected_outcome = (
        "BASED_RING_NONISOMORPHIC" if not result["mapping_results"] else
        "COMPATIBLE_FIBRE" if matches else "EXACT_ASSERTION_NONMATCH")
    if result["outcome"] != expected_outcome:
        _reject("exact modular comparison outcome differs from its full fibre")
    for key in (
            "source_datum_sha256", "product_datum_sha256",
            "based_ring_fibre_source_subject_sha256",
            "based_ring_fibre_product_subject_sha256"):
        digest = result[key]
        if not isinstance(digest, str) or len(digest) != 64 or any(
                char not in "0123456789abcdef" for char in digest):
            _reject("exact modular comparison digest is malformed")
    return result
