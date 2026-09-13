"""Two-path exact modular-datum comparison over the complete ring fibre."""

from __future__ import annotations

import copy
import hashlib
from typing import Any

from autotqft.evidence import exact_json as CI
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


class PreparedExactModularDatum:
    """Immutable process-local reuse of one fully canonical exact datum."""

    __slots__ = ("_role", "_raw")

    def __init__(self, role, validated, *, _factory=False):
        if _factory is not _PREPARED_DATUM_FACTORY or role not in {
                "SOURCE", "PRODUCT"}:
            _reject("prepared exact datum lacks its exact factory")
        object.__setattr__(self, "_role", role)
        object.__setattr__(self, "_raw", CI.canonical_bytes(validated))

    def __setattr__(self, _name, _value):
        raise AttributeError("prepared exact datum is immutable")

    def __reduce__(self):
        raise TypeError("prepared exact datum is process-local")

    def _value(self, expected, role):
        if role != self._role or CI.canonical_bytes(expected) != self._raw:
            _reject("prepared exact datum belongs to different exact input")
        try:
            return CI.loads_exact_json(self._raw.decode("utf-8"))
        except (UnicodeDecodeError, ValueError) as exc:
            raise ExactModularDatumComparisonRejected(
                "prepared exact datum changed in memory") from exc


_PREPARED_DATUM_FACTORY = object()


def prepare_source_datum(value: Any) -> PreparedExactModularDatum:
    try:
        validated = INDEPENDENT.validate_source_datum(value)
    except INDEPENDENT.ExactModularDatumIndependentRejected as exc:
        raise ExactModularDatumComparisonRejected(str(exc)) from exc
    return PreparedExactModularDatum(
        "SOURCE", validated, _factory=_PREPARED_DATUM_FACTORY)


def prepare_product_datum(value: Any) -> PreparedExactModularDatum:
    try:
        validated = PRODUCT.validate_kernel(value)
    except PRODUCT.IndependentProductModularProjectionRejected as exc:
        raise ExactModularDatumComparisonRejected(str(exc)) from exc
    return PreparedExactModularDatum(
        "PRODUCT", validated, _factory=_PREPARED_DATUM_FACTORY)


class PreparedCompleteBasedRingFibre:
    """Immutable process-local reuse of one independently enumerated fibre."""

    __slots__ = ("_fibre_raw", "_product_dual_raw")

    def __init__(self, fibre, product_dual, *, _factory=False):
        if _factory is not _PREPARED_FIBRE_FACTORY:
            _reject("prepared complete fibre lacks its exact factory")
        try:
            validated = FIBRE.validate_result(fibre)
        except FIBRE.CompleteBasedRingIsomorphismRejected as exc:
            raise ExactModularDatumComparisonRejected(str(exc)) from exc
        object.__setattr__(self, "_fibre_raw", CI.canonical_bytes(validated))
        object.__setattr__(
            self, "_product_dual_raw", CI.canonical_bytes(product_dual))

    def __setattr__(self, _name, _value):
        raise AttributeError("prepared complete fibre is immutable")

    def __reduce__(self):
        raise TypeError("prepared complete fibre is process-local")

    def _values(self):
        try:
            # The private factory already consumed the complete primary and
            # independent enumeration plus its result validator.  Re-decoding
            # these immutable process-local bytes preserves exact input
            # binding without rerunning that same validator for every S/h row.
            fibre = CI.loads_exact_json(self._fibre_raw.decode("utf-8"))
            product_dual = CI.loads_exact_json(
                self._product_dual_raw.decode("utf-8"))
        except (UnicodeDecodeError, ValueError) as exc:
            raise ExactModularDatumComparisonRejected(
                "prepared complete fibre changed in memory") from exc
        return fibre, product_dual


_PREPARED_FIBRE_FACTORY = object()


def prepare_complete_fibre(
        source_subject: Any,
        product_subject: Any) -> PreparedCompleteBasedRingFibre:
    """Run both complete fibre implementations once for an immutable pair."""
    try:
        fibre = FIBRE.enumerate_complete_fibre(source_subject, product_subject)
        product_ring = FIBRE._parsed(product_subject)
    except FIBRE.CompleteBasedRingIsomorphismRejected as exc:
        raise ExactModularDatumComparisonRejected(str(exc)) from exc
    return PreparedCompleteBasedRingFibre(
        fibre, product_ring["dual"], _factory=_PREPARED_FIBRE_FACTORY)


def compare_prepared(
        source_subject_value: Any, source_datum_value: Any,
        product_subject_value: Any, product_datum_value: Any,
        prepared_fibre: PreparedCompleteBasedRingFibre, *,
        prepared_source_datum: PreparedExactModularDatum | None = None,
        prepared_product_datum: PreparedExactModularDatum | None = None,
        ) -> dict[str, Any]:
    """Compare one S/h row using one already complete two-path ring fibre."""
    if not isinstance(prepared_fibre, PreparedCompleteBasedRingFibre):
        _reject("comparison requires a prepared complete based-ring fibre")
    try:
        source_prepared = (
            prepare_source_datum(source_datum_value)
            if prepared_source_datum is None else prepared_source_datum)
        product_prepared = (
            prepare_product_datum(product_datum_value)
            if prepared_product_datum is None else prepared_product_datum)
        if not isinstance(source_prepared, PreparedExactModularDatum) or not isinstance(
                product_prepared, PreparedExactModularDatum):
            _reject("comparison received a non-datum prepared input")
        source = source_prepared._value(source_datum_value, "SOURCE")
        product = product_prepared._value(product_datum_value, "PRODUCT")
        fibre, product_dual = prepared_fibre._values()
    except (PRODUCT.IndependentProductModularProjectionRejected,
            INDEPENDENT.ExactModularDatumIndependentRejected) as exc:
        raise ExactModularDatumComparisonRejected(str(exc)) from exc
    if (
            _sha256(source_subject_value) !=
            fibre["source_subject_sha256"] or
            _sha256(product_subject_value) !=
            fibre["product_subject_sha256"]):
        _reject("prepared complete fibre belongs to different exact subjects")
    if (
            source["labels"] != fibre["source_labels"] or
            source["unit_label"] != fibre["source_unit"] or
            product["labels"] != fibre["product_labels"] or
            product["unit_label"] != fibre["product_unit"]):
        _reject("modular data label domains differ from the exact ring subjects")
    # The ring validator derives duals from complete N.  Every retained map
    # explicitly preserves them, and the product projection must name exactly
    # that same dual map rather than a self-consistent but detached one.
    if product["dual_labels"] != product_dual:
        _reject("product modular datum dual map differs from complete exact N")

    mappings = fibre["complete_mapping_fibre"]
    primary_rows = _primary_evaluate(source, product, mappings)
    try:
        independent_rows = INDEPENDENT._evaluate_validated(
            source, product, mappings)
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


def compare(
        source_subject: Any, source_datum_value: Any,
        product_subject: Any, product_datum_value: Any) -> dict[str, Any]:
    """Compare complete exact S/h data under every exact ring isomorphism."""
    prepared = prepare_complete_fibre(source_subject, product_subject)
    return compare_prepared(
        source_subject, source_datum_value,
        product_subject, product_datum_value, prepared)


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
