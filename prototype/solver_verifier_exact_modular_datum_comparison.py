"""Two-path exact modular-datum comparison over the complete ring fibre."""

from __future__ import annotations

import copy
import hashlib
from typing import Any

import canonical_identity as CI
import solver_verifier_causal_product_modular_projection_independent as PRODUCT
import solver_verifier_complete_based_ring_isomorphism as FIBRE
import solver_verifier_exact_modular_datum_comparison_independent as INDEPENDENT


class ExactModularDatumComparisonRejected(ValueError):
    """The exact source/product comparison contract is malformed."""


def _reject(message: str) -> None:
    raise ExactModularDatumComparisonRejected(message)


def _sha256(value: Any) -> str:
    return hashlib.sha256(CI.canonical_bytes(value)).hexdigest()


def _primary_evaluate(source: dict, product: dict, mappings: list[dict]):
    source_s = {
        (row["row_label"], row["column_label"]): row["exact_value"]
        for row in source["anyonwiki_convention_s"]}
    product_s = {
        (row["row_label"], row["column_label"]): row["exact_value"]
        for row in product["anyonwiki_convention_s"]}
    source_labels = source["labels"]
    rows = []
    for mapping_row in mappings:
        mapping = {
            item["source_label"]: item["product_label"]
            for item in mapping_row["images"]}
        s_mismatches = [
            {"source_row_label": a, "source_column_label": b}
            for a in source_labels for b in source_labels
            if source_s[(a, b)] != product_s[(mapping[a], mapping[b])]]
        h_mismatches = [
            a for a in source_labels
            if source["twist_phases_mod_1"][a] !=
                product["twist_phases_mod_1"][mapping[a]]]
        rows.append({
            "mapping": copy.deepcopy(mapping_row),
            "state": (
                "EXACT_MATCH" if not s_mismatches and not h_mismatches
                else "EXACT_MISMATCH"),
            "s_coordinate_comparison_count": len(source_labels) ** 2,
            "h_coordinate_comparison_count": len(source_labels),
            "s_mismatch_count": len(s_mismatches),
            "h_mismatch_count": len(h_mismatches),
            "s_mismatch_coordinates": s_mismatches,
            "h_mismatch_labels": h_mismatches,
        })
    return rows


def compare(
        source_subject: Any, source_datum_value: Any,
        product_subject: Any, product_datum_value: Any) -> dict[str, Any]:
    """Compare complete exact S/h data under every exact ring isomorphism."""
    source = INDEPENDENT.validate_source_datum(source_datum_value)
    try:
        product = PRODUCT.validate_kernel(product_datum_value)
        fibre = FIBRE.enumerate_complete_fibre(source_subject, product_subject)
    except (PRODUCT.IndependentProductModularProjectionRejected,
            FIBRE.CompleteBasedRingIsomorphismRejected) as exc:
        raise ExactModularDatumComparisonRejected(str(exc)) from exc
    if (
            source["labels"] != fibre["source_labels"] or
            source["unit_label"] != fibre["source_unit"] or
            product["labels"] != fibre["product_labels"] or
            product["unit_label"] != fibre["product_unit"]):
        _reject("modular data label domains differ from the exact ring subjects")
    # The ring validator derives duals from complete N.  Every retained map
    # explicitly preserves them, and the product projection must name exactly
    # that same dual map rather than a self-consistent but detached one.
    try:
        product_ring = FIBRE._parsed(product_subject)
    except FIBRE.CompleteBasedRingIsomorphismRejected as exc:
        raise ExactModularDatumComparisonRejected(str(exc)) from exc
    if product["dual_labels"] != product_ring["dual"]:
        _reject("product modular datum dual map differs from complete exact N")

    mappings = fibre["complete_mapping_fibre"]
    primary_rows = _primary_evaluate(source, product, mappings)
    try:
        independent_rows = INDEPENDENT.evaluate(source, product, mappings)
    except INDEPENDENT.ExactModularDatumIndependentRejected as exc:
        raise ExactModularDatumComparisonRejected(str(exc)) from exc
    if CI.canonical_bytes(primary_rows) != CI.canonical_bytes(independent_rows):
        _reject("primary and independent exact modular comparisons disagree")
    compatible = [
        copy.deepcopy(row["mapping"]) for row in primary_rows
        if row["state"] == "EXACT_MATCH"]
    outcome = (
        "BASED_RING_NONISOMORPHIC" if not mappings else
        "COMPATIBLE_FIBRE" if compatible else "EXACT_ASSERTION_NONMATCH")
    result = {
        "schema": INDEPENDENT.SCHEMA,
        "profile": INDEPENDENT.PROFILE,
        "source_datum_sha256": _sha256(source),
        "product_datum_sha256": _sha256(product),
        "based_ring_fibre_source_subject_sha256": fibre[
            "source_subject_sha256"],
        "based_ring_fibre_product_subject_sha256": fibre[
            "product_subject_sha256"],
        "based_ring_mapping_count": len(mappings),
        "mapping_results": primary_rows,
        "compatible_mapping_fibre": compatible,
        "compatible_mapping_count": len(compatible),
        "outcome": outcome,
        "complete_based_ring_fibre_consumed": True,
        "all_s_coordinates_compared": True,
        "all_h_coordinates_compared": True,
        "primary_independent_exact_comparison_equal": True,
        "source_value_truth_authority": False,
        "category_equivalence_authority": False,
        "external_mapping_authority": False,
        "external_error_authority": False,
        "record_disposition_authority": False,
        "admission_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
        "external_union_authority": False,
    }
    try:
        return INDEPENDENT.validate_result(result)
    except INDEPENDENT.ExactModularDatumIndependentRejected as exc:
        raise ExactModularDatumComparisonRejected(str(exc)) from exc


def replay_result(
        result: Any, source_subject: Any, source_datum: Any,
        product_subject: Any, product_datum: Any) -> dict[str, Any]:
    """Stored comparison bytes gain acceptance only after complete replay."""
    try:
        validated = INDEPENDENT.validate_result(result)
    except INDEPENDENT.ExactModularDatumIndependentRejected as exc:
        raise ExactModularDatumComparisonRejected(str(exc)) from exc
    replayed = compare(
        source_subject, source_datum, product_subject, product_datum)
    if CI.canonical_bytes(validated) != CI.canonical_bytes(replayed):
        _reject("stored modular comparison differs from fresh complete replay")
    return validated
