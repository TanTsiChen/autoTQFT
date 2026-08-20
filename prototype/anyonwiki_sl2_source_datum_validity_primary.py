#!/usr/bin/env python3
"""Primary exact checker for one physical AnyonWiki ``S+h`` pairing.

The checker consumes the already authenticated primary exact-parse receipt and
its complete source-derived ``N``/FP projection.  It evaluates the frozen
fourteen-condition source-datum proposition without a numerical tolerance,
rank window, sampled coordinate set, timeout, or memory cap.

A proved result establishes only exact internal consistency of this labelled
source datum.  A disproved result is only an assertion-level mathematical
refutation candidate.  Neither outcome establishes source correctness,
categorifiability, category identity, reproduction, mapping, external error,
record disposition, admission, release, writer, product, novelty, census, or
union authority.
"""

from __future__ import annotations

import copy
import functools
import hashlib
import math
from pathlib import Path
import platform
import sys
from types import MappingProxyType
from typing import Any, Iterable

import jsonschema
import sympy
from sympy.polys.polyerrors import CoercionFailed

import anyonwiki_exact_based_ring_fp_derivation as FP_DERIVATION
import anyonwiki_sl2_exact_source_parse_contract as PARSE_CONTRACT
import anyonwiki_sl2_exact_source_parse_primary as EXACT_PARSE
import anyonwiki_sl2_exact_source_parse_primary_profile as PRIMARY_PARSE
import anyonwiki_sl2_source_datum_validity_pari as PARI_EXACT
import anyonwiki_sl2_source_semantics as SEMANTICS
import canonical_identity as CI
import external_record_native_claim_profile as NATIVE
import numberfield as NF
import verify_based_ring as BASED_RING


HERE = Path(__file__).resolve().parent
SCHEMA_PATH = (
    HERE / "schemas" /
    "anyonwiki_sl2_source_datum_validity_v1_candidate.schema.json")
SCHEMA = "anyonwiki-sl2-source-datum-validity@v1-candidate"
RECEIPT_PREFIX = "anyonwiki-sl2-source-datum-validity-sha256:"
RUNTIME_SCHEMA = (
    "anyonwiki-sl2-source-datum-validity-primary-runtime@v1-candidate")
COMPONENT_SCHEMA = (
    "anyonwiki-sl2-source-datum-validity-component@v1-candidate")
SEMANTIC_SCHEMA = "anyonwiki-sl2-source-semantics@v1-candidate"
AUTHORITY = (
    "primary_exact_source_datum_self_consistency_candidate_only_no_source_"
    "truth_no_categorifiability_no_reproduction_no_mapping_no_error_no_"
    "disposition_no_admission_no_release_no_writer_no_product_no_union")

EQUATIONS = (
    "COMPLETE_EXACT_UNITAL_BASED_RING_WITH_DUALITY",
    "S_AW_COMPLETE_RANK_BY_RANK_MATRIX",
    "S_AW_SYMMETRIC",
    "S_AW_UNITARY",
    "S_AW_POSITIVE_FP_FIRST_ROW",
    "S_AW_SQUARED_EQUALS_CHARGE_CONJUGATION",
    "S_AW_SIMULTANEOUSLY_DIAGONALIZES_ALL_LABELLED_FUSION_MATRICES",
    "S_AW_EXACT_VERLINDE_REPRODUCES_LABELLED_N",
    "H_RATIONAL_MOD_ONE_WITH_UNIT_ZERO",
    "THETA_FINITE_ORDER",
    "THETA_DUAL_CONSISTENCY",
    "DUAL_FIRST_INDEX_SOURCE_BALANCING",
    "SOURCE_PROJECTIVE_ST_CUBED_EQUALS_POSITIVE_GAUSS_ANOMALY_TIMES_S_SQUARED",
    "POSITIVE_GAUSS_ANOMALY_EXACT_UNIT_MODULUS",
)

_FALSE_BOUNDARIES = {
    "source_value_truth_authority": False,
    "source_correctness_authority": False,
    "categorifiability_authority": False,
    "category_identity_authority": False,
    "blind_product_reproduction_authority": False,
    "category_mapping_authority": False,
    "category_equivalence_authority": False,
    "compatible_mapping_fibre_authority": False,
    "external_error_authority": False,
    "record_disposition_authority": False,
    "admission_authority": False,
    "release_authority": False,
    "writer_authority": False,
    "product_authority": False,
    "novelty_authority": False,
    "census_authority": False,
    "genesis_authority": False,
    "union_authority": False,
}

_CANDIDATE_FACTORY_TOKEN = object()
_PROCESS_LOCAL_BLOCK_CACHE_TOKEN = object()


class AnyonWikiSL2SourceDatumValidityRejected(ValueError):
    """The requested pairing or receipt is malformed."""


class AnyonWikiSL2SourceDatumValidityOperationalUnavailable(RuntimeError):
    """Required exact bytes or exact algebra are unavailable; no verdict."""


def _reject(message: str) -> None:
    raise AnyonWikiSL2SourceDatumValidityRejected(message)


def _is_int(value: Any) -> bool:
    return type(value) is int


def _copy_exact(value: Any) -> Any:
    return CI.loads_exact_json(CI.canonical_json(value))


def _read(path: Path) -> bytes:
    try:
        return path.read_bytes()
    except OSError as exc:
        raise AnyonWikiSL2SourceDatumValidityOperationalUnavailable(
            "required validity component is unavailable: " + path.name
        ) from exc


@functools.lru_cache(maxsize=1)
def _schema() -> dict[str, Any]:
    try:
        document = CI.loads_exact_json(SCHEMA_PATH.read_text())
        jsonschema.Draft202012Validator.check_schema(document)
    except OSError as exc:
        raise AnyonWikiSL2SourceDatumValidityOperationalUnavailable(
            "source-datum validity schema is unavailable") from exc
    except (UnicodeDecodeError, ValueError,
            jsonschema.exceptions.SchemaError) as exc:
        raise AnyonWikiSL2SourceDatumValidityRejected(
            "source-datum validity schema is malformed") from exc
    return document


def _reference(
        schema: str, raw: bytes, *,
        media_type: str = "application/json") -> dict[str, Any]:
    try:
        return NATIVE.artifact_reference(schema, raw, media_type=media_type)
    except NATIVE.NativeClaimProfileRejected as exc:
        raise AnyonWikiSL2SourceDatumValidityRejected(
            "source-datum validity artifact reference is malformed") from exc


def _insert(
        artifacts: dict[str, bytes], reference: dict[str, Any], raw: bytes
) -> None:
    prior = artifacts.get(reference["artifact_id"])
    if prior is not None and prior != raw:
        _reject("one content identity binds unequal artifact bytes")
    artifacts[reference["artifact_id"]] = bytes(raw)


def _artifact_references(document: Any) -> Iterable[dict[str, Any]]:
    if isinstance(document, dict):
        if set(document) == {
                "artifact_id", "artifact_schema", "media_type",
                "byte_count", "sha256"}:
            try:
                NATIVE._validate_artifact_reference(document)
            except NATIVE.NativeClaimProfileRejected as exc:
                raise AnyonWikiSL2SourceDatumValidityRejected(
                    "nested artifact reference is malformed") from exc
            yield document
            return
        for value in document.values():
            yield from _artifact_references(value)
    elif isinstance(document, list):
        for value in document:
            yield from _artifact_references(value)


def _recursive_closure(document: dict, artifacts: dict[str, bytes]) -> None:
    references: dict[str, dict] = {}
    pending = list(_artifact_references(document))
    while pending:
        reference = pending.pop()
        artifact_id = reference["artifact_id"]
        prior = references.get(artifact_id)
        if prior is not None:
            if prior != reference:
                _reject("one closure identity aliases unequal metadata")
            continue
        references[artifact_id] = copy.deepcopy(reference)
        try:
            raw = artifacts[artifact_id]
        except KeyError as exc:
            raise AnyonWikiSL2SourceDatumValidityOperationalUnavailable(
                "source-datum validity closure is incomplete") from exc
        if _reference(
                reference["artifact_schema"], raw,
                media_type=reference["media_type"]) != reference:
            _reject("source-datum validity artifact bytes are stale")
        if reference["media_type"] == "application/json":
            try:
                nested = CI.loads_exact_json(raw.decode("utf-8"))
            except (UnicodeDecodeError, ValueError) as exc:
                raise AnyonWikiSL2SourceDatumValidityRejected(
                    "JSON closure artifact is malformed") from exc
            pending.extend(_artifact_references(nested))
    if set(references) != set(artifacts):
        _reject("source-datum validity closure contains an unreferenced artifact")


def _decode_algnum_uncached(identity: dict[str, Any]) -> sympy.Expr:
    if not isinstance(identity, dict):
        _reject("exact algebraic identity is not an object")
    if set(identity) == {"rat"}:
        pair = identity["rat"]
        if (
                not isinstance(pair, list) or len(pair) != 2 or
                not all(_is_int(value) for value in pair) or pair[1] <= 0 or
                math.gcd(abs(pair[0]), pair[1]) != 1):
            _reject("exact rational identity is not reduced")
        return sympy.Rational(pair[0], pair[1])
    if set(identity) != {"coeffs", "root_order", "root_index"}:
        _reject("exact algebraic identity has an unknown field set")
    coefficients = identity["coeffs"]
    if (
            not isinstance(coefficients, list) or len(coefficients) < 3 or
            not all(_is_int(value) for value in coefficients) or
            identity["root_order"] != "real_imag_lex_exact@v1" or
            not _is_int(identity["root_index"])):
        _reject("exact algebraic root identity is malformed")
    variable = sympy.Symbol("_anyonwiki_validity_root")
    try:
        polynomial = sympy.Poly(
            list(reversed(coefficients)), variable, domain=sympy.ZZ)
        roots = EXACT_PARSE._canonical_exact_roots(polynomial)
    except AnyonWikiSL2SourceDatumValidityOperationalUnavailable:
        raise
    except EXACT_PARSE.AnyonWikiSL2PrimaryParseOperationalUnavailable as exc:
        raise AnyonWikiSL2SourceDatumValidityOperationalUnavailable(
            "canonical source root cannot be reconstructed") from exc
    except (sympy.PolynomialError, ValueError, TypeError) as exc:
        raise AnyonWikiSL2SourceDatumValidityRejected(
            "exact algebraic root polynomial is malformed") from exc
    index = identity["root_index"]
    if not 1 <= index <= len(roots):
        _reject("exact algebraic root index is out of range")
    value = roots[index - 1]
    if EXACT_PARSE.serialize_exact_value(value) != identity:
        _reject("exact algebraic root identity is not canonical")
    return value


@functools.lru_cache(maxsize=None)
def _decode_algnum_cached(canonical_identity: str) -> sympy.Expr:
    try:
        identity = CI.loads_exact_json(canonical_identity)
    except ValueError as exc:
        raise AnyonWikiSL2SourceDatumValidityRejected(
            "exact algebraic identity is not canonical JSON") from exc
    return _decode_algnum_uncached(identity)


def _decode_algnum(identity: dict[str, Any]) -> sympy.Expr:
    """Decode one canonical exact value, reusing only identical mathematics."""
    return _decode_algnum_cached(CI.canonical_json(identity))


def _fusion_data_uncached(fp_document: dict[str, Any]) -> tuple[
        tuple[str, ...], str, list[list[list[int]]], list[int],
        list[sympy.Expr], sympy.Expr]:
    FP_DERIVATION.validate(fp_document)
    body = fp_document["body"]
    labels = tuple(body["labels"])
    unit = body["unit_label"]
    position = {label: index for index, label in enumerate(labels)}
    rank = len(labels)
    tensor = [[[0 for _ in labels] for _ in labels] for _ in labels]
    for a, b, c, value in body["fusion_coefficients"]:
        tensor[position[a]][position[b]][position[c]] = value
    dual = []
    unit_index = position[unit]
    for a in range(rank):
        partners = [
            b for b in range(rank)
            if tensor[a][b][unit_index] == 1 and all(
                tensor[a][other][unit_index] == (1 if other == b else 0)
                for other in range(rank))]
        if len(partners) != 1:
            _reject("complete exact N does not determine one simple dual")
        dual.append(partners[0])
    dimensions = [
        FP_DERIVATION._validate_real_root(row["exact_value"])
        for row in body["fp_dimensions"]]
    total_squared = FP_DERIVATION._validate_real_root(
        body["total_fp_dimension_squared"])
    return labels, unit, tensor, dual, dimensions, total_squared


@functools.lru_cache(maxsize=None)
def _fusion_data_cached(canonical_document: str) -> tuple[
        tuple[str, ...], str, list[list[list[int]]], list[int],
        list[sympy.Expr], sympy.Expr]:
    try:
        document = CI.loads_exact_json(canonical_document)
    except ValueError as exc:
        raise AnyonWikiSL2SourceDatumValidityRejected(
            "exact N/FP derivation is not canonical JSON") from exc
    return _fusion_data_uncached(document)


def _fusion_data(fp_document: dict[str, Any]) -> tuple[
        tuple[str, ...], str, list[list[list[int]]], list[int],
        list[sympy.Expr], sympy.Expr]:
    """Validate and decode one exact N/FP subject once per content identity.

    The returned structures are read-only within this module.  This cache
    removes repeated validation/root reconstruction for multiple physical
    ``S+h`` pairings of the same source record; it does not omit a coordinate,
    equation, or mathematical value.
    """
    return _fusion_data_cached(CI.canonical_json(fp_document))


def _failure(kind: str, *location: str) -> dict[str, Any]:
    return {"kind": kind, "location": list(location)}


def _equation(
        name: str, total: int, checked: int, failures: list[dict[str, Any]],
        unresolved: list[str] | None = None) -> dict[str, Any]:
    unresolved = sorted(set(unresolved or []))
    failures = sorted(
        (_copy_exact(row) for row in failures),
        key=CI.canonical_json)
    if (
            not _is_int(total) or not _is_int(checked) or
            total < 0 or not 0 <= checked <= total or
            len(failures) > checked):
        _reject("equation quantifier accounting is malformed")
    unresolved_count = total - checked
    if unresolved_count and not unresolved:
        _reject("unresolved equation coordinates lack a typed reason")
    if not unresolved_count and unresolved:
        _reject("equation has an unresolved reason without an unresolved coordinate")
    if failures and unresolved_count:
        state = "DISPROVED_WITH_TYPED_UNRESOLVED"
    elif failures:
        state = "DISPROVED"
    elif unresolved_count:
        state = "TYPED_UNRESOLVED"
    else:
        state = "PROVED"
    return {
        "equation": name,
        "state": state,
        "quantifier_total": total,
        "quantifier_checked": checked,
        "quantifier_unresolved": unresolved_count,
        "failure_count": len(failures),
        "failures": failures,
        "unresolved_reasons": unresolved,
    }


def _unresolved_equation(name: str, total: int, reason: str) -> dict[str, Any]:
    return _equation(name, total, 0, [], [reason])


def _matmul(left: list[list[Any]], right: list[list[Any]], zero: Any) -> list[list[Any]]:
    rank = len(left)
    return [[
        sum((left[a][x] * right[x][b] for x in range(rank)), zero)
        for b in range(rank)] for a in range(rank)]


def _common_field(generators: Iterable[sympy.Expr]) -> NF.Field:
    """Build the exact common field without redundant primitive generators.

    Membership is decided only by exact domain coercion.  A generator is
    omitted precisely when it already lies in the current exact field; after
    every extension all preceding values are rechecked.  This changes no
    mathematical domain and uses no numerical selector.
    """
    values: list[sympy.Expr] = []
    seen = set()
    for generator in generators:
        value = sympy.sympify(generator)
        if value in seen:
            continue
        seen.add(value)
        values.append(value)
    field = NF.Field([])
    retained: list[sympy.Expr] = []
    for value in values:
        try:
            field(value)
            continue
        except (ValueError, TypeError, CoercionFailed):
            pass
        seeds = [value] if field.theta is None else [field.theta, value]
        field = NF.Field(seeds)
        retained.append(value)
        try:
            for prior in values[:values.index(value) + 1]:
                field(prior)
        except (ValueError, TypeError, CoercionFailed) as exc:
            raise AnyonWikiSL2SourceDatumValidityOperationalUnavailable(
                "incremental exact field lost a prior generator") from exc
    try:
        for value in values:
            field(value)
    except (ValueError, TypeError, CoercionFailed) as exc:
        raise AnyonWikiSL2SourceDatumValidityOperationalUnavailable(
            "incremental exact common field is incomplete") from exc
    return field


def _based_ring_quantifier_total(rank: int) -> int:
    # coefficient integrality/index closure, left/right unit, dual involution,
    # simple-unit pairing, associativity, dual anti-involution, and both
    # Frobenius-reciprocity equalities.
    return (
        rank ** 3 + 2 * rank ** 2 + (rank + 1) + rank ** 2 +
        rank ** 4 + rank ** 3 + 2 * rank ** 3)


def _static_s_subject_sha256(
        fp_document: dict[str, Any], block: dict[str, Any]) -> str:
    return hashlib.sha256(CI.canonical_bytes({
        "exact_based_ring_fp_derivation": fp_document,
        "physical_s_block": block,
    })).hexdigest()


def _evaluate_exact_s_conditions(
        labels: list[str], unit: int, N: list[list[list[int]]],
        dual: list[int], dimensions: list[sympy.Expr],
        S: list[list[sympy.Expr]], D: sympy.Expr, field: NF.Field,
        SK: list[list[Any]], cSK: list[list[Any]], dK: list[Any],
        DK: Any,
) -> list[dict[str, Any]]:
    """Evaluate E2--E7 once for one exact physical S block."""
    rank = len(labels)
    equations: list[dict[str, Any]] = []

    symmetry_failures = []
    for a in range(rank):
        for b in range(rank):
            if SK[a][b] != SK[b][a]:
                symmetry_failures.append(_failure(
                    "EXACT_SYMMETRY_EQUALITY_FALSE",
                    "a=" + labels[a], "b=" + labels[b]))
    equations.append(_equation(
        EQUATIONS[2], rank ** 2, rank ** 2, symmetry_failures))

    unitarity_failures = []
    for a in range(rank):
        for b in range(rank):
            lhs = sum(
                (SK[a][x] * cSK[b][x] for x in range(rank)),
                field.zero)
            rhs = field.one if a == b else field.zero
            if lhs != rhs:
                unitarity_failures.append(_failure(
                    "EXACT_UNITARITY_EQUALITY_FALSE",
                    "a=" + labels[a], "b=" + labels[b]))
    equations.append(_equation(
        EQUATIONS[3], rank ** 2, rank ** 2, unitarity_failures))

    first_row_failures = []
    first_row_checked = rank
    first_row_unresolved = []
    for a in range(rank):
        if SK[unit][a] != dK[a] / DK:
            first_row_failures.append(_failure(
                "FIRST_ROW_DIFFERS_FROM_FP_DIMENSION_OVER_TOTAL_DIMENSION",
                "a=" + labels[a]))
        sign = NF.exact_sign(S[unit][a])
        if sign is None and S[unit][a].is_real is not False:
            first_row_unresolved.append(
                "EXACT_FIRST_ROW_SIGN_DECISION_UNAVAILABLE")
            continue
        first_row_checked += 1
        if sign != 1:
            first_row_failures.append(_failure(
                "FIRST_ROW_ENTRY_NOT_EXACTLY_POSITIVE",
                "a=" + labels[a]))
    equations.append(_equation(
        EQUATIONS[4], 2 * rank, first_row_checked,
        first_row_failures, first_row_unresolved))

    S2 = _matmul(SK, SK, field.zero)
    square_failures = []
    for a in range(rank):
        for b in range(rank):
            rhs = field.one if b == dual[a] else field.zero
            if S2[a][b] != rhs:
                square_failures.append(_failure(
                    "S_SQUARED_DIFFERS_FROM_CHARGE_CONJUGATION",
                    "a=" + labels[a], "b=" + labels[b]))
    equations.append(_equation(
        EQUATIONS[5], rank ** 2, rank ** 2, square_failures))

    # E6 and E7 use the same unit-row denominator for every quantified
    # tuple at fixed x.  Compute each exact inverse once while retaining the
    # original coordinate-level zero-denominator witnesses.
    unit_row_inverses = [
        None if SK[unit][x] == field.zero
        else field.one / SK[unit][x]
        for x in range(rank)]
    labelled_eigenvalues = [[
        None if unit_row_inverses[x] is None
        else SK[a][x] * unit_row_inverses[x]
        for x in range(rank)] for a in range(rank)]

    diagonal_failures = []
    for a in range(rank):
        for x in range(rank):
            for b in range(rank):
                if unit_row_inverses[x] is None:
                    diagonal_failures.append(_failure(
                        "ZERO_UNIT_ROW_EIGENVALUE_DENOMINATOR",
                        "a=" + labels[a], "x=" + labels[x],
                        "b=" + labels[b]))
                    continue
                lhs = sum(
                    (field(N[a][b][c]) * SK[c][x]
                     for c in range(rank)), field.zero)
                rhs = labelled_eigenvalues[a][x] * SK[b][x]
                if lhs != rhs:
                    diagonal_failures.append(_failure(
                        "FUSION_MATRIX_COLUMN_EIGENVECTOR_EQUALITY_FALSE",
                        "a=" + labels[a], "x=" + labels[x],
                        "b=" + labels[b]))
    equations.append(_equation(
        EQUATIONS[6], rank ** 3, rank ** 3, diagonal_failures))

    verlinde_failures = []
    zero_denominator = any(
        value is None for value in unit_row_inverses)
    verlinde_conjugate_factors = None
    if not zero_denominator:
        verlinde_conjugate_factors = [[
            cSK[c][x] * unit_row_inverses[x]
            for x in range(rank)] for c in range(rank)]
    for a in range(rank):
        for b in range(rank):
            for c in range(rank):
                if zero_denominator:
                    verlinde_failures.append(_failure(
                        "VERLINDE_HAS_ZERO_UNIT_ROW_DENOMINATOR",
                        "a=" + labels[a], "b=" + labels[b],
                        "c=" + labels[c]))
                    continue
                assert verlinde_conjugate_factors is not None
                lhs = sum((
                    SK[a][x] * SK[b][x] *
                    verlinde_conjugate_factors[c][x]
                    for x in range(rank)), field.zero)
                if lhs != field(N[a][b][c]):
                    verlinde_failures.append(_failure(
                        "VERLINDE_COEFFICIENT_DIFFERS_FROM_LABELLED_N",
                        "a=" + labels[a], "b=" + labels[b],
                        "c=" + labels[c]))
    equations.append(_equation(
        EQUATIONS[7], rank ** 3, rank ** 3, verlinde_failures))
    return equations


def _failures_from_bits(
        bits: str, coordinates: Iterable[tuple[str, ...]], kind: str,
) -> list[dict[str, Any]]:
    rows = list(coordinates)
    if (
            not isinstance(bits, str) or len(bits) != len(rows) or
            set(bits) - {"0", "1"}):
        _reject("PARI exact failure projection changed its quantifier domain")
    return [
        _failure(kind, *location)
        for bit, location in zip(bits, rows) if bit == "1"]


def _summary_from_complete_equations(
        equations: list[dict[str, Any]], dual: list[int],
        theta_orders: list[int] | None, common_order: int | None,
) -> dict[str, Any]:
    if tuple(row["equation"] for row in equations) != EQUATIONS:
        _reject("source-datum evaluator omitted or reordered an equation")
    failure_count = sum(row["failure_count"] for row in equations)
    unresolved_count = sum(row["quantifier_unresolved"] for row in equations)
    if failure_count:
        state = "REFUTED_SOURCE_DATUM_SELF_CONSISTENCY_CANDIDATE"
    elif unresolved_count:
        state = "TYPED_UNRESOLVED_SOURCE_DATUM"
    else:
        state = "PROVED_SOURCE_DATUM_SELF_CONSISTENCY_CANDIDATE"
    return {
        "state": state,
        "equation_count": len(equations),
        "proved_equation_count": sum(
            row["state"] == "PROVED" for row in equations),
        "disproved_equation_count": sum(
            row["state"] in {
                "DISPROVED", "DISPROVED_WITH_TYPED_UNRESOLVED"}
            for row in equations),
        "typed_unresolved_equation_count": sum(
            row["state"] in {
                "TYPED_UNRESOLVED", "DISPROVED_WITH_TYPED_UNRESOLVED"}
            for row in equations),
        "failure_count": failure_count,
        "quantifier_total": sum(
            row["quantifier_total"] for row in equations),
        "quantifier_checked": sum(
            row["quantifier_checked"] for row in equations),
        "quantifier_unresolved": unresolved_count,
        "derived": {
            "dual_object_ordinals": [value + 1 for value in dual],
            "theta_orders": theta_orders,
            "common_theta_order": common_order,
            "all_equations_retained": True,
            "first_error_stop_used": False,
        },
    }


def _pari_complete_equations(
        labels: list[str], dual: list[int], h_vector: dict[str, Any],
        based_equation: dict[str, Any], matrix_equation: dict[str, Any],
        h_equation: dict[str, Any], projection: dict[str, Any],
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Materialize the frozen coordinate witnesses from exact PARI bits."""
    rank = len(labels)
    pair_ordinal = h_vector["pair_ordinal_within_block"]
    if (
            projection.get("backend") != PARI_EXACT.BACKEND or
            projection.get("rank") != rank or
            not _is_int(projection.get("pair_count")) or
            not 1 <= pair_ordinal <= projection["pair_count"] or
            projection.get("all_coordinates_evaluated") is not True or
            projection.get("numerical_tolerance_used") is not False or
            projection.get("sampled_quantifier_used") is not False or
            projection.get("rank_or_record_cap_used") is not False or
            projection.get("first_error_stop_used") is not False):
        _reject("PARI exact projection changed its completeness contract")
    bits = projection.get("failure_bits")
    if not isinstance(bits, dict):
        _reject("PARI exact projection omitted its coordinate bits")
    pairs = tuple(
        ("a=" + labels[a], "b=" + labels[b])
        for a in range(rank) for b in range(rank))
    triples_axb = tuple(
        ("a=" + labels[a], "x=" + labels[x], "b=" + labels[b])
        for a in range(rank) for x in range(rank) for b in range(rank))
    triples_abc = tuple(
        ("a=" + labels[a], "b=" + labels[b], "c=" + labels[c])
        for a in range(rank) for b in range(rank) for c in range(rank))
    singles = tuple(("a=" + label,) for label in labels)
    equations = [copy.deepcopy(based_equation), copy.deepcopy(matrix_equation)]
    equations.append(_equation(
        EQUATIONS[2], rank ** 2, rank ** 2,
        _failures_from_bits(
            bits["SYM"], pairs, "EXACT_SYMMETRY_EQUALITY_FALSE")))
    equations.append(_equation(
        EQUATIONS[3], rank ** 2, rank ** 2,
        _failures_from_bits(
            bits["UNITARY"], pairs, "EXACT_UNITARITY_EQUALITY_FALSE")))
    first_failures = _failures_from_bits(
        bits["FIRST_EQUAL"], singles,
        "FIRST_ROW_DIFFERS_FROM_FP_DIMENSION_OVER_TOTAL_DIMENSION")
    first_failures.extend(_failures_from_bits(
        bits["FIRST_POSITIVE"], singles,
        "FIRST_ROW_ENTRY_NOT_EXACTLY_POSITIVE"))
    equations.append(_equation(
        EQUATIONS[4], 2 * rank, 2 * rank, first_failures))
    equations.append(_equation(
        EQUATIONS[5], rank ** 2, rank ** 2,
        _failures_from_bits(
            bits["SQUARE"], pairs,
            "S_SQUARED_DIFFERS_FROM_CHARGE_CONJUGATION")))
    zero_unit_bits = bits.get("UNIT_ROW_ZERO")
    if (
            not isinstance(zero_unit_bits, str) or
            len(zero_unit_bits) != rank or
            set(zero_unit_bits) - {"0", "1"}):
        _reject("PARI exact unit-row zero projection is malformed")
    diagonal_bits = bits["DIAGONAL"]
    if len(diagonal_bits) != len(triples_axb):
        _reject("PARI exact diagonal projection changed its quantifier")
    diagonal_failures = []
    for ordinal, (bit, location) in enumerate(zip(
            diagonal_bits, triples_axb)):
        if bit == "1":
            x = (ordinal // rank) % rank
            diagonal_failures.append(_failure(
                "ZERO_UNIT_ROW_EIGENVALUE_DENOMINATOR"
                if zero_unit_bits[x] == "1" else
                "FUSION_MATRIX_COLUMN_EIGENVECTOR_EQUALITY_FALSE",
                *location))
    equations.append(_equation(
        EQUATIONS[6], rank ** 3, rank ** 3, diagonal_failures))
    verlinde_kind = (
        "VERLINDE_HAS_ZERO_UNIT_ROW_DENOMINATOR"
        if "1" in zero_unit_bits else
        "VERLINDE_COEFFICIENT_DIFFERS_FROM_LABELLED_N")
    equations.append(_equation(
        EQUATIONS[7], rank ** 3, rank ** 3,
        _failures_from_bits(bits["VERLINDE"], triples_abc, verlinde_kind)))
    equations.append(copy.deepcopy(h_equation))
    h_coordinates = h_vector["coordinates"]
    theta_orders = [row["exact_value"]["denominator"] for row in h_coordinates]
    common_order = math.lcm(*theta_orders)
    equations.append(_equation(EQUATIONS[9], rank + 1, rank + 1, []))
    dual_failures = []
    for a in range(rank):
        if h_coordinates[a]["exact_value"] != h_coordinates[dual[a]][
                "exact_value"]:
            dual_failures.append(_failure(
                "THETA_DIFFERS_ON_DUAL_LABEL", "a=" + labels[a]))
    equations.append(_equation(
        EQUATIONS[10], rank, rank, dual_failures))
    prefix = "H%d_" % pair_ordinal
    equations.append(_equation(
        EQUATIONS[11], rank ** 2, rank ** 2,
        _failures_from_bits(
            bits[prefix + "BALANCE"], pairs,
            "DUAL_FIRST_BALANCING_EQUALITY_FALSE")))
    equations.append(_equation(
        EQUATIONS[12], rank ** 2, rank ** 2,
        _failures_from_bits(
            bits[prefix + "PROJECTIVE"], pairs,
            "SOURCE_PROJECTIVE_ST_CUBED_EQUALITY_FALSE")))
    equations.append(_equation(
        EQUATIONS[13], 1, 1,
        _failures_from_bits(
            bits[prefix + "GAUSS"], (("all-labels",),),
            "POSITIVE_GAUSS_ANOMALY_UNIT_MODULUS_EQUALITY_FALSE")))
    return equations, _summary_from_complete_equations(
        equations, dual, theta_orders, common_order)


class _ExactFieldContext:
    """Process-local exact arithmetic for one S block and theta conductor."""

    __slots__ = (
        "conductor", "field", "SK", "cSK", "dK", "DK",
        "_factory_token")

    def __init__(
            self, conductor: int | None, field: NF.Field,
            SK: list[list[Any]], cSK: list[list[Any]], dK: list[Any],
            DK: Any, *, _factory_token: object):
        if _factory_token is not _PROCESS_LOCAL_BLOCK_CACHE_TOKEN:
            _reject("exact field context was not minted by this checker")
        self.conductor = conductor
        self.field = field
        self.SK = SK
        self.cSK = cSK
        self.dK = dK
        self.DK = DK
        self._factory_token = _factory_token


def _construct_exact_field_context(
        fp_document: dict[str, Any], block: dict[str, Any],
        conductor: int | None,
) -> tuple[_ExactFieldContext, list[dict[str, Any]]]:
    """Construct one exact compositum and its S-only equation results.

    Every rational twist in a vector is a power of the single primitive
    ``conductor``-th root of unity. Supplying that primitive root once is an
    exact presentation of the same cyclotomic compositum, not a numerical or
    heuristic field guess.
    """
    if conductor is not None and (
            not _is_int(conductor) or conductor < 1):
        _reject("exact theta conductor is malformed")
    labels, unit_label, N, dual, dimensions, total_squared = _fusion_data(
        fp_document)
    unit = labels.index(unit_label)
    rank = len(labels)
    s_coordinates = block["s_coordinates"]
    if (
            block["declared_shape_matches_physical_shape"] is not True or
            block["residuals"] or len(s_coordinates) != rank * rank or
            any(row["s_parse_state"] != "PARSED_EXACT"
                for row in s_coordinates)):
        _reject("exact field context requires one complete exact S block")
    S = [[sympy.Integer(0) for _ in labels] for _ in labels]
    for row in s_coordinates:
        S[row["row_ordinal"] - 1][row["column_ordinal"] - 1] = (
            _decode_algnum(row["s_exact_value"]))
    D = sympy.sqrt(total_squared)
    generators: list[sympy.Expr] = []
    if conductor is not None:
        generators.append(sympy.exp(
            2 * sympy.pi * sympy.I / sympy.Integer(conductor)))
    generators.append(D)
    generators.extend(dimensions)
    generators.extend(value for row in S for value in row)
    generators.extend(sympy.conjugate(value) for row in S for value in row)
    try:
        field = _common_field(generators)
        dK = [field(value) for value in dimensions]
        DK = field(D)
        SK = [[field(value) for value in row] for row in S]
        cSK = [[field(sympy.conjugate(value)) for value in row] for row in S]
    except (NF.FieldConstructionError, ValueError, TypeError,
            CoercionFailed) as exc:
        raise AnyonWikiSL2SourceDatumValidityOperationalUnavailable(
            "one exact common source-datum field could not be constructed"
        ) from exc
    context = _ExactFieldContext(
        conductor, field, SK, cSK, dK, DK,
        _factory_token=_PROCESS_LOCAL_BLOCK_CACHE_TOKEN)
    static_equations = _evaluate_exact_s_conditions(
        labels, unit, N, dual, dimensions,
        S, D, field, SK, cSK, dK, DK)
    return context, static_equations


class _BlockEvaluationCache:
    """Bound, block-local cache; never serialized and never used by replay."""

    __slots__ = (
        "subject_sha256", "_contexts", "_static_equations",
        "_pari_projection", "_pari_attempted", "_pari_gauss_projection",
        "_pari_gauss_attempted", "_factory_token")

    def __init__(
            self, fp_document: dict[str, Any], block: dict[str, Any], *,
            _factory_token: object):
        if _factory_token is not _PROCESS_LOCAL_BLOCK_CACHE_TOKEN:
            _reject("block evaluation cache was not minted by this checker")
        self.subject_sha256 = _static_s_subject_sha256(fp_document, block)
        self._contexts: dict[int | None, _ExactFieldContext] = {}
        self._static_equations: list[dict[str, Any]] | None = None
        self._pari_projection: dict[str, Any] | None = None
        self._pari_attempted = False
        self._pari_gauss_projection: dict[str, Any] | None = None
        self._pari_gauss_attempted = False
        self._factory_token = _factory_token

    def pari_projection(
            self, fp_document: dict[str, Any], block: dict[str, Any],
    ) -> dict[str, Any] | None:
        """Return one block-wide exact PARI projection when supported.

        ``None`` is only a process-local routing result.  It never changes the
        scientific domain: the caller then executes the complete SymPy exact
        route.  A configured backend failure is not silently converted into a
        source result or fallback.
        """
        if (
                self._factory_token is not _PROCESS_LOCAL_BLOCK_CACHE_TOKEN or
                self.subject_sha256 != _static_s_subject_sha256(
                    fp_document, block)):
            _reject("block evaluation cache is detached from its exact subject")
        if not self._pari_attempted:
            try:
                projection = PARI_EXACT.evaluate_if_supported(
                    fp_document, block)
            except PARI_EXACT.AnyonWikiSL2PariRejected as exc:
                raise AnyonWikiSL2SourceDatumValidityRejected(
                    "PARI exact accelerator rejected its source subject") from exc
            except PARI_EXACT.AnyonWikiSL2PariOperationalUnavailable as exc:
                raise AnyonWikiSL2SourceDatumValidityOperationalUnavailable(
                    "PARI exact accelerator became operationally unavailable"
                ) from exc
            self._pari_projection = copy.deepcopy(projection)
            self._pari_attempted = True
        return copy.deepcopy(self._pari_projection)

    def pari_gauss_projection(
            self, fp_document: dict[str, Any], block: dict[str, Any],
    ) -> dict[str, Any] | None:
        """Return one exact block-wide h-only Gauss projection when supported."""
        if (
                self._factory_token is not _PROCESS_LOCAL_BLOCK_CACHE_TOKEN or
                self.subject_sha256 != _static_s_subject_sha256(
                    fp_document, block)):
            _reject("block evaluation cache is detached from its h-only subject")
        if not self._pari_gauss_attempted:
            try:
                projection = PARI_EXACT.evaluate_gauss_if_supported(
                    fp_document, block)
            except PARI_EXACT.AnyonWikiSL2PariRejected as exc:
                raise AnyonWikiSL2SourceDatumValidityRejected(
                    "PARI h-only accelerator rejected its source subject") from exc
            except PARI_EXACT.AnyonWikiSL2PariOperationalUnavailable as exc:
                raise AnyonWikiSL2SourceDatumValidityOperationalUnavailable(
                    "PARI h-only accelerator became operationally unavailable"
                ) from exc
            self._pari_gauss_projection = copy.deepcopy(projection)
            self._pari_gauss_attempted = True
        return copy.deepcopy(self._pari_gauss_projection)

    def context(
            self, fp_document: dict[str, Any], block: dict[str, Any],
            conductor: int | None,
    ) -> tuple[_ExactFieldContext, list[dict[str, Any]]]:
        if (
                self._factory_token is not _PROCESS_LOCAL_BLOCK_CACHE_TOKEN or
                self.subject_sha256 != _static_s_subject_sha256(
                    fp_document, block)):
            _reject("block evaluation cache is detached from its exact subject")
        context = self._contexts.get(conductor)
        if context is None:
            context, static_equations = _construct_exact_field_context(
                fp_document, block, conductor)
            self._contexts[conductor] = context
            if self._static_equations is None:
                self._static_equations = copy.deepcopy(static_equations)
        if self._static_equations is None:
            _reject("block evaluation cache omitted exact S equations")
        return context, copy.deepcopy(self._static_equations)


def _new_block_evaluation_cache(
        fp_document: dict[str, Any], block: dict[str, Any]
) -> _BlockEvaluationCache:
    return _BlockEvaluationCache(
        fp_document, block,
        _factory_token=_PROCESS_LOCAL_BLOCK_CACHE_TOKEN)


def _evaluate_pair(
        fp_document: dict[str, Any], block: dict[str, Any],
        h_vector: dict[str, Any], *,
        _block_cache: _BlockEvaluationCache | None = None,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Evaluate every still-defined condition without early termination."""
    labels, unit_label, N, dual, dimensions, total_squared = _fusion_data(
        fp_document)
    rank = len(labels)
    unit = labels.index(unit_label)
    if block["block_ordinal"] < 1 or h_vector[
            "pair_ordinal_within_block"] < 1:
        _reject("physical S+h pairing has an invalid source ordinal")
    equations: list[dict[str, Any]] = []

    based_total = _based_ring_quantifier_total(rank)
    equations.append(_equation(
        EQUATIONS[0], based_total, based_total, []))

    s_coordinates = block["s_coordinates"]
    matrix_checked = sum(
        row["s_parse_state"] == "PARSED_EXACT" for row in s_coordinates)
    shape_ready = (
        block["declared_shape_matches_physical_shape"] is True and
        not block["residuals"] and len(s_coordinates) == rank * rank)
    matrix_checked += int(shape_ready)
    matrix_total = rank * rank + 1
    matrix_unresolved = []
    if matrix_checked != matrix_total:
        matrix_unresolved.append(
            "SOURCE_S_MATRIX_SHAPE_OR_EXACT_TOKEN_UNRESOLVED")
    equations.append(_equation(
        EQUATIONS[1], matrix_total, matrix_checked, [], matrix_unresolved))
    s_ready = equations[-1]["state"] == "PROVED"

    h_coordinates = h_vector["coordinates"]
    if len(h_coordinates) != rank:
        _reject("physical h vector is not rank-complete")
    exact_h_count = sum(
        row["parse_state"] == "PARSED_EXACT" for row in h_coordinates)
    h_failures = []
    unit_checked = 0
    if h_coordinates[unit]["parse_state"] == "PARSED_EXACT":
        unit_checked = 1
        value = h_coordinates[unit]["exact_value"]
        if value["numerator"] != 0:
            h_failures.append(_failure("UNIT_H_CLASS_IS_NONZERO", "a=" + labels[unit]))
    h_checked = exact_h_count + unit_checked
    h_unresolved = []
    if h_checked != rank + 1:
        h_unresolved.append("SOURCE_H_COORDINATE_UNRESOLVED")
    equations_h = _equation(
        EQUATIONS[8], rank + 1, h_checked, h_failures, h_unresolved)

    if not s_ready:
        equations.extend([
            _unresolved_equation(EQUATIONS[2], rank ** 2, "COMPLETE_EXACT_S_REQUIRED"),
            _unresolved_equation(EQUATIONS[3], rank ** 2, "COMPLETE_EXACT_S_REQUIRED"),
            _unresolved_equation(EQUATIONS[4], 2 * rank, "COMPLETE_EXACT_S_REQUIRED"),
            _unresolved_equation(EQUATIONS[5], rank ** 2, "COMPLETE_EXACT_S_REQUIRED"),
            _unresolved_equation(EQUATIONS[6], rank ** 3, "COMPLETE_EXACT_S_REQUIRED"),
            _unresolved_equation(EQUATIONS[7], rank ** 3, "COMPLETE_EXACT_S_REQUIRED"),
        ])
        S = None
    else:
        S = [[sympy.Integer(0) for _ in labels] for _ in labels]
        for row in s_coordinates:
            S[row["row_ordinal"] - 1][row["column_ordinal"] - 1] = (
                _decode_algnum(row["s_exact_value"]))

    h_ready = exact_h_count == rank
    phases: list[sympy.Rational] | None = None
    theta: list[sympy.Expr] | None = None
    theta_orders: list[int] | None = None
    if h_ready:
        phases = [
            sympy.Rational(
                row["exact_value"]["numerator"],
                row["exact_value"]["denominator"])
            for row in h_coordinates]
        theta = [
            sympy.exp(2 * sympy.pi * sympy.I * phase)
            for phase in phases]
        theta_orders = [int(phase.q) for phase in phases]

    # The optional PARI route is a complete exact accelerator, never a
    # scientific selector.  It returns a result only after certifying that the
    # whole real source field is representable and after evaluating every
    # coordinate for every physical h vector in this S block.  Otherwise the
    # original complete SymPy route below remains authoritative.
    if s_ready and h_ready and isinstance(block.get("h_vectors"), list):
        pari_cache = _block_cache
        if pari_cache is None:
            pari_cache = _new_block_evaluation_cache(fp_document, block)
        pari_projection = pari_cache.pari_projection(fp_document, block)
        if pari_projection is not None:
            return _pari_complete_equations(
                list(labels), dual, h_vector,
                equations[0], equations[1], equations_h, pari_projection)

    D = sympy.sqrt(total_squared)
    theta_conductor = (
        math.lcm(*theta_orders) if theta_orders is not None else None)
    field = None
    SK = cSK = dK = thetaK = theta_inverseK = None
    if s_ready:
        cache = _block_cache
        if cache is None:
            cache = _new_block_evaluation_cache(fp_document, block)
        try:
            context, static_equations = cache.context(
                fp_document, block, theta_conductor)
            field = context.field
            dK = context.dK
            DK = context.DK
            SK = context.SK
            cSK = context.cSK
            if theta is not None:
                thetaK = [field(value) for value in theta]
                theta_inverseK = [field.one / value for value in thetaK]
        except (NF.FieldConstructionError, ValueError, TypeError,
                CoercionFailed) as exc:
            raise AnyonWikiSL2SourceDatumValidityOperationalUnavailable(
                "one exact common source-datum field could not be constructed"
            ) from exc

        assert field is not None and SK is not None and cSK is not None
        equations.extend(static_equations)

    equations.append(equations_h)

    if not h_ready:
        equations.extend([
            _unresolved_equation(EQUATIONS[9], rank + 1, "COMPLETE_EXACT_H_REQUIRED"),
            _unresolved_equation(EQUATIONS[10], rank, "COMPLETE_EXACT_H_REQUIRED"),
        ])
    else:
        assert theta is not None and theta_orders is not None
        torsion_failures = []
        for a, order in enumerate(theta_orders):
            data = NF.root_of_unity_data(theta[a])
            if data is None:
                raise AnyonWikiSL2SourceDatumValidityOperationalUnavailable(
                    "exact root-of-unity certificate could not be constructed")
            if data[2] != order:
                _reject("rational h and its exact theta order are inconsistent")
            if field is not None and thetaK[a] ** order != field.one:
                _reject("rational h and its field theta order are inconsistent")
        common_order = math.lcm(*theta_orders)
        if field is not None and any(
                value ** common_order != field.one for value in thetaK):
            _reject("derived common theta order is internally inconsistent")
        equations.append(_equation(
            EQUATIONS[9], rank + 1, rank + 1, torsion_failures))

        assert phases is not None
        dual_failures = []
        for a in range(rank):
            if phases[a] != phases[dual[a]]:
                dual_failures.append(_failure(
                    "THETA_DIFFERS_ON_DUAL_LABEL", "a=" + labels[a]))
        equations.append(_equation(
            EQUATIONS[10], rank, rank, dual_failures))

    if not (s_ready and h_ready):
        equations.extend([
            _unresolved_equation(
                EQUATIONS[11], rank ** 2,
                "COMPLETE_EXACT_S_AND_H_REQUIRED"),
            _unresolved_equation(
                EQUATIONS[12], rank ** 2,
                "COMPLETE_EXACT_S_AND_H_REQUIRED"),
        ])
    else:
        assert field is not None and SK is not None and thetaK is not None
        assert theta_inverseK is not None and dK is not None
        balancing_failures = []
        for a in range(rank):
            for b in range(rank):
                numerator = sum((
                    field(N[dual[a]][b][c]) * thetaK[c] * dK[c]
                    for c in range(rank)), field.zero)
                rhs = numerator / (DK * thetaK[a] * thetaK[b])
                if SK[a][b] != rhs:
                    balancing_failures.append(_failure(
                        "DUAL_FIRST_BALANCING_EQUALITY_FALSE",
                        "a=" + labels[a], "b=" + labels[b]))
        equations.append(_equation(
            EQUATIONS[11], rank ** 2, rank ** 2, balancing_failures))

        T = [[
            thetaK[b] if a == b else field.zero
            for b in range(rank)] for a in range(rank)]
        ST = _matmul(SK, T, field.zero)
        ST3 = _matmul(_matmul(ST, ST, field.zero), ST, field.zero)
        S2 = _matmul(SK, SK, field.zero)
        gauss_tilde = sum((
            dK[a] * dK[a] * thetaK[a] for a in range(rank)), field.zero)
        xi_plus = gauss_tilde / DK
        projective_failures = []
        for a in range(rank):
            for b in range(rank):
                if ST3[a][b] != xi_plus * S2[a][b]:
                    projective_failures.append(_failure(
                        "SOURCE_PROJECTIVE_ST_CUBED_EQUALITY_FALSE",
                        "a=" + labels[a], "b=" + labels[b]))
        equations.append(_equation(
            EQUATIONS[12], rank ** 2, rank ** 2, projective_failures))

    if not h_ready:
        equations.append(_unresolved_equation(
            EQUATIONS[13], 1, "COMPLETE_EXACT_H_REQUIRED"))
        common_order = None
    else:
        assert theta is not None
        gauss_failures = []
        gauss_unresolved = []
        if field is not None:
            assert thetaK is not None and theta_inverseK is not None
            assert dK is not None
            gauss_plus = sum((
                dK[a] * dK[a] * thetaK[a]
                for a in range(rank)), field.zero)
            gauss_minus = sum((
                dK[a] * dK[a] * theta_inverseK[a]
                for a in range(rank)), field.zero)
            gauss_status = (
                "zero" if gauss_plus * gauss_minus == field(total_squared)
                else "nonzero")
        else:
            gauss_projection = None
            if isinstance(block.get("h_vectors"), list):
                gauss_cache = _block_cache
                if gauss_cache is None:
                    gauss_cache = _new_block_evaluation_cache(
                        fp_document, block)
                gauss_projection = gauss_cache.pari_gauss_projection(
                    fp_document, block)
            if gauss_projection is not None:
                key = "H%d_GAUSS" % h_vector[
                    "pair_ordinal_within_block"]
                try:
                    gauss_bit = gauss_projection["failure_bits"][key]
                except KeyError as exc:
                    _reject("PARI h-only projection omitted one physical vector")
                if gauss_bit not in {"0", "1"}:
                    _reject("PARI h-only projection returned a malformed bit")
                gauss_status = "zero" if gauss_bit == "0" else "nonzero"
            else:
                gauss_plus_expression = sympy.expand(sum(
                    dimensions[a] ** 2 * theta[a] for a in range(rank)))
                gauss_minus_expression = sympy.expand(sum(
                    dimensions[a] ** 2 / theta[a] for a in range(rank)))
                gauss_status = NF.zero_status(sympy.expand(
                    gauss_plus_expression * gauss_minus_expression -
                    total_squared))
        if gauss_status == "nonzero":
            gauss_failures.append(_failure(
                "POSITIVE_GAUSS_ANOMALY_UNIT_MODULUS_EQUALITY_FALSE",
                "all-labels"))
        elif gauss_status == "unknown":
            gauss_unresolved.append(
                "EXACT_GAUSS_ANOMALY_EQUALITY_DECISION_UNAVAILABLE")
        equations.append(_equation(
            EQUATIONS[13], 1, 0 if gauss_unresolved else 1,
            gauss_failures, gauss_unresolved))

    return equations, _summary_from_complete_equations(
        equations, dual, theta_orders, common_order)


def receipt_id(body: dict[str, Any]) -> str:
    return RECEIPT_PREFIX + hashlib.sha256(CI.canonical_bytes(body)).hexdigest()


def validate_receipt(document: dict[str, Any]) -> None:
    try:
        jsonschema.Draft202012Validator(_schema()).validate(document)
    except jsonschema.exceptions.ValidationError as exc:
        _reject("source-datum validity receipt violates schema: " + exc.message)
    body = document["body"]
    if document["receipt_id"] != receipt_id(body):
        _reject("source-datum validity receipt ID is stale")
    if body["authority"] != AUTHORITY or body[
            "authority_boundaries"] != _FALSE_BOUNDARIES:
        _reject("source-datum validity receipt changed its authority ceiling")
    if body["checker_role"] != "PRIMARY_PYTHON_SYMPY_PARI_GP":
        _reject("primary source-datum receipt changed checker role")
    semantic = SEMANTICS.load_profile()["source_datum_validity_proposition"]
    if (
            semantic["proposition_id"] != body["proposition_id"] or
            tuple(semantic["required_equations"]) != EQUATIONS or
            semantic["equation_omission_permitted"] is not False):
        _reject("source-datum receipt differs from the frozen proposition")
    equations = body["equation_results"]
    if tuple(row["equation"] for row in equations) != EQUATIONS:
        _reject("source-datum receipt omitted or reordered an equation")
    rank = body["rank"]
    if not _is_int(rank) or rank < 1:
        _reject("source-datum rank is not a positive exact integer")
    expected_totals = (
        _based_ring_quantifier_total(rank), rank ** 2 + 1,
        rank ** 2, rank ** 2, 2 * rank, rank ** 2,
        rank ** 3, rank ** 3, rank + 1, rank + 1, rank,
        rank ** 2, rank ** 2, 1,
    )
    for row, expected_total in zip(equations, expected_totals):
        failure_keys = [CI.canonical_json(value) for value in row["failures"]]
        if (
                not all(_is_int(row[key]) for key in (
                    "quantifier_total", "quantifier_checked",
                    "quantifier_unresolved", "failure_count")) or
                row["quantifier_total"] != expected_total or
                row["quantifier_checked"] + row[
                    "quantifier_unresolved"] != row["quantifier_total"] or
                row["failure_count"] != len(row["failures"]) or
                row["failure_count"] > row["quantifier_checked"] or
                row["unresolved_reasons"] != sorted(set(
                    row["unresolved_reasons"])) or
                failure_keys != sorted(set(failure_keys))):
            _reject("source-datum equation accounting is stale")
        expected_state = (
            "DISPROVED_WITH_TYPED_UNRESOLVED"
            if row["failure_count"] and row["quantifier_unresolved"] else
            "DISPROVED" if row["failure_count"] else
            "TYPED_UNRESOLVED" if row["quantifier_unresolved"] else
            "PROVED")
        if row["state"] != expected_state:
            _reject("source-datum equation state differs from exact accounting")
    summary = body["summary"]
    expected = {
        "equation_count": len(equations),
        "proved_equation_count": sum(
            row["state"] == "PROVED" for row in equations),
        "disproved_equation_count": sum(
            row["state"] in {
                "DISPROVED", "DISPROVED_WITH_TYPED_UNRESOLVED"}
            for row in equations),
        "typed_unresolved_equation_count": sum(
            row["state"] in {
                "TYPED_UNRESOLVED", "DISPROVED_WITH_TYPED_UNRESOLVED"}
            for row in equations),
        "failure_count": sum(row["failure_count"] for row in equations),
        "quantifier_total": sum(row["quantifier_total"] for row in equations),
        "quantifier_checked": sum(row["quantifier_checked"] for row in equations),
        "quantifier_unresolved": sum(
            row["quantifier_unresolved"] for row in equations),
    }
    for key, value in expected.items():
        if summary[key] != value:
            _reject("source-datum summary differs from equation accounting")
    expected_state = (
        "REFUTED_SOURCE_DATUM_SELF_CONSISTENCY_CANDIDATE"
        if expected["failure_count"] else
        "TYPED_UNRESOLVED_SOURCE_DATUM"
        if expected["quantifier_unresolved"] else
        "PROVED_SOURCE_DATUM_SELF_CONSISTENCY_CANDIDATE")
    if summary["state"] != expected_state:
        _reject("source-datum aggregate state differs from exact accounting")
    pair = body["pair_identity"]
    if (
            body["source_id"] != "anyonwiki" or
            body["source_record_id"] != "anyonwiki:based-ring:" + body[
                "ring_source_key"] or
            not all(_is_int(pair[key]) and pair[key] >= 1 for key in (
                "block_ordinal", "pair_ordinal_within_block"))):
        _reject("source-datum physical pairing identity is malformed")
    derived = summary["derived"]
    dual = derived["dual_object_ordinals"]
    if (
            len(dual) != rank or any(
                not _is_int(value) or not 1 <= value <= rank for value in dual) or
            any(dual[dual[index] - 1] != index + 1 for index in range(rank))):
        _reject("source-datum derived duality is incomplete or noninvolutive")
    theta_orders = derived["theta_orders"]
    common_order = derived["common_theta_order"]
    if theta_orders is None:
        if common_order is not None:
            _reject("unresolved theta orders carry a common order")
    elif (
            len(theta_orders) != rank or
            any(not _is_int(value) or value < 1 for value in theta_orders) or
            common_order != math.lcm(*theta_orders)):
        _reject("source-datum theta-order accounting is stale")
    for reference in body["bindings"].values():
        try:
            NATIVE._validate_artifact_reference(reference)
        except NATIVE.NativeClaimProfileRejected as exc:
            raise AnyonWikiSL2SourceDatumValidityRejected(
                "source-datum binding reference is malformed") from exc
    expected_binding_roles = {
        "primary_parse_receipt": (
            PARSE_CONTRACT.SCHEMA, "application/json"),
        "exact_based_ring_fp_derivation": (
            FP_DERIVATION.SCHEMA, "application/json"),
        "semantic_profile": (SEMANTIC_SCHEMA, "application/json"),
        "checker_component": (COMPONENT_SCHEMA, "text/x-python"),
        "runtime_manifest": (RUNTIME_SCHEMA, "application/json"),
    }
    for role, expected in expected_binding_roles.items():
        reference = body["bindings"][role]
        if (reference["artifact_schema"], reference["media_type"]) != expected:
            _reject("source-datum binding role is stale: " + role)


def _artifact_document(
        reference: dict[str, Any], artifacts: dict[str, bytes], label: str
) -> dict[str, Any]:
    try:
        raw = artifacts[reference["artifact_id"]]
    except KeyError as exc:
        raise AnyonWikiSL2SourceDatumValidityOperationalUnavailable(
            label + " is unavailable") from exc
    if _reference(
            reference["artifact_schema"], raw,
            media_type=reference["media_type"]) != reference:
        _reject(label + " bytes differ from their artifact reference")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise AnyonWikiSL2SourceDatumValidityRejected(
            label + " is not exact JSON") from exc
    if not isinstance(document, dict):
        _reject(label + " is not an object")
    return document


def validate_with_artifacts(
        document: dict[str, Any], artifacts: dict[str, bytes]
) -> None:
    """Replay the primary result from its exact predecessor byte closure."""
    validate_receipt(document)
    if not isinstance(artifacts, dict):
        _reject("source-datum validity artifact closure is not a mapping")
    _recursive_closure(document, artifacts)
    body = document["body"]
    bindings = body["bindings"]
    parse_receipt = _artifact_document(
        bindings["primary_parse_receipt"], artifacts,
        "primary exact-parse receipt")
    PARSE_CONTRACT.validate_receipt(parse_receipt)
    parse_body = parse_receipt["body"]
    if parse_body["parser_role"] != "PRIMARY_PYTHON":
        _reject("validity closure contains a non-primary parse receipt")
    if (
            (body["source_id"], body["source_record_id"],
             body["ring_source_key"], body["rank"]) !=
            (parse_body["source_id"], parse_body["source_record_id"],
             parse_body["ring_source_key"], parse_body["rank"]) or
            bindings["exact_based_ring_fp_derivation"] != parse_body[
                "bindings"]["exact_based_ring_fp_derivation"] or
            bindings["semantic_profile"] != parse_body[
                "bindings"]["semantic_profile"]):
        _reject("validity receipt is detached from its primary parse subject")
    fp_document = _artifact_document(
        bindings["exact_based_ring_fp_derivation"], artifacts,
        "exact N/FP derivation")
    FP_DERIVATION.validate(fp_document)
    fp_body = fp_document["body"]
    if (
            (fp_body["source_id"], fp_body["source_record_id"],
             fp_body["ring_source_key"], fp_body["rank"]) !=
            (body["source_id"], body["source_record_id"],
             body["ring_source_key"], body["rank"])):
        _reject("validity receipt is detached from its exact N/FP subject")
    pair = body["pair_identity"]
    block_ordinal = pair["block_ordinal"]
    if not 1 <= block_ordinal <= len(parse_body["blocks"]):
        _reject("validity receipt selects an absent physical S block")
    block = parse_body["blocks"][block_ordinal - 1]
    if (
            block["block_ordinal"] != block_ordinal or
            block["source_block_id"] != pair["source_block_id"]):
        _reject("validity receipt changed its physical S block identity")
    h_ordinal = pair["pair_ordinal_within_block"]
    if not 1 <= h_ordinal <= len(block["h_vectors"]):
        _reject("validity receipt selects an absent physical h occurrence")
    h_vector = block["h_vectors"][h_ordinal - 1]
    if h_vector["pair_ordinal_within_block"] != h_ordinal:
        _reject("validity receipt changed its physical h occurrence identity")
    equations, summary = _evaluate_pair(fp_document, block, h_vector)
    if (
            body["equation_results"] != equations or
            body["summary"] != summary):
        _reject("stored source-datum result differs from exact replay")


def _runtime_document() -> tuple[dict[str, Any], dict[str, bytes]]:
    components = []
    artifacts: dict[str, bytes] = {}
    for role, path in (
            ("primary_source_datum_checker", Path(__file__).resolve()),
            ("primary_pari_exact_accelerator", Path(PARI_EXACT.__file__).resolve()),
            ("primary_exact_source_parser", Path(EXACT_PARSE.__file__).resolve()),
            ("primary_exact_parse_profile", Path(PRIMARY_PARSE.__file__).resolve()),
            ("exact_based_ring_fp_derivation", Path(FP_DERIVATION.__file__).resolve()),
            ("exact_number_field", Path(NF.__file__).resolve()),
            ("based_ring_checker", Path(BASED_RING.__file__).resolve()),
            ("source_semantics", Path(SEMANTICS.__file__).resolve())):
        raw = _read(path)
        reference = _reference(COMPONENT_SCHEMA, raw, media_type="text/x-python")
        _insert(artifacts, reference, raw)
        components.append({"role": role, "reference": reference})
    for role, path, schema, media_type in (
            (
                "source_datum_validity_schema", SCHEMA_PATH,
                "anyonwiki-sl2-source-datum-validity-schema@v1-candidate",
                "application/schema+json"),
            (
                "scientific_equation_audit",
                HERE.parent / "docs" / "reports" /
                "anyonwiki-sl2-source-datum-validity-equation-audit-2026-08-18.md",
                "anyonwiki-sl2-source-datum-validity-scientific-audit@v1-candidate",
                "text/markdown"),
            (
                "scientific_reference_registry",
                HERE.parent / "docs" / "SCIENTIFIC_REFERENCES.md",
                "autotqft-scientific-reference-registry@v1-candidate",
                "text/markdown")):
        raw = _read(path)
        reference = _reference(schema, raw, media_type=media_type)
        _insert(artifacts, reference, raw)
        components.append({"role": role, "reference": reference})
    document = {
        "schema": RUNTIME_SCHEMA,
        "python_implementation": platform.python_implementation(),
        "python_version": ".".join(str(value) for value in sys.version_info[:3]),
        "sympy_version": sympy.__version__,
        "optional_exact_pari_accelerator": PARI_EXACT.runtime_capability(),
        "complete_exact_sympy_fallback_retained": True,
        "canonicalizer": "autotqft-exact-json@v1",
        "components": components,
        "numerical_tolerance_used": False,
        "sampled_quantifier_used": False,
        "rank_or_record_cap_used": False,
        "source_truth_authority": False,
        "release_authority": False,
    }
    return document, artifacts


class _ValidatedPrimaryRecordEvidence:
    """One immutable primary closure shared by all rows of one record."""

    __slots__ = (
        "_artifacts", "_bindings_raw", "_parse_reference_raw",
        "_fp_document")

    def __init__(
            self, bindings: dict[str, Any], artifacts: dict[str, bytes], *,
            _factory_token: object | None = None):
        if _factory_token is not _CANDIDATE_FACTORY_TOKEN:
            _reject("primary record evidence requires its factory")
        _recursive_closure({"bindings": bindings}, artifacts)
        self._artifacts = {
            key: bytes(value) for key, value in artifacts.items()}
        self._bindings_raw = CI.canonical_bytes(bindings)
        self._parse_reference_raw = CI.canonical_bytes(
            bindings["primary_parse_receipt"])
        self._fp_document = _artifact_document(
            bindings["exact_based_ring_fp_derivation"], self._artifacts,
            "exact N/FP derivation")
        FP_DERIVATION.validate(self._fp_document)

    def accepts(
            self, receipt: dict[str, Any], parse_reference: dict[str, Any],
    ) -> bool:
        return (
            CI.canonical_bytes(receipt["body"]["bindings"]) ==
                self._bindings_raw and
            CI.canonical_bytes(parse_reference) == self._parse_reference_raw)

    def bindings(self) -> dict[str, Any]:
        return CI.loads_exact_json(self._bindings_raw.decode("utf-8"))

    def fp_document(self) -> dict[str, Any]:
        # The validated process-local document is read-only throughout this
        # module; returning it avoids reparsing the same exact N/FP object for
        # every physical S+h row.
        return self._fp_document

    def artifact_closure(self) -> dict[str, bytes]:
        return {key: bytes(value) for key, value in self._artifacts.items()}


class AnyonWikiSL2SourceDatumValidityCandidate:
    """Immutable primary per-pair result and complete byte closure."""

    __slots__ = ("_receipt_raw", "_record_evidence")

    def __init__(
            self, receipt: dict[str, Any],
            record_evidence: _ValidatedPrimaryRecordEvidence, *,
            _factory_token: object | None = None):
        if (
                _factory_token is not _CANDIDATE_FACTORY_TOKEN or
                type(record_evidence) is not _ValidatedPrimaryRecordEvidence):
            _reject("source-datum candidates require the authenticated factory")
        validate_receipt(receipt)
        self._receipt_raw = CI.canonical_bytes(receipt)
        self._record_evidence = record_evidence

    @property
    def receipt(self) -> dict[str, Any]:
        return CI.loads_exact_json(self._receipt_raw.decode("utf-8"))

    @property
    def receipt_raw(self) -> bytes:
        return bytes(self._receipt_raw)

    def artifact_closure(self) -> dict[str, bytes]:
        return self._record_evidence.artifact_closure()


def _live_factory_view(
        candidate: AnyonWikiSL2SourceDatumValidityCandidate,
) -> tuple[dict[str, Any], MappingProxyType]:
    """Expose one read-only same-process view without copying record evidence."""
    if type(candidate) is not AnyonWikiSL2SourceDatumValidityCandidate:
        _reject("live factory view requires a primary factory candidate")
    return (
        candidate.receipt,
        MappingProxyType(candidate._record_evidence._artifacts),
    )


def build_from_primary_parse(
        parse_candidate: PRIMARY_PARSE.AnyonWikiSL2PrimaryParseCandidate,
        *, block_ordinal: int, pair_ordinal_within_block: int,
) -> AnyonWikiSL2SourceDatumValidityCandidate:
    """Evaluate one exact physical pairing from one primary parse candidate."""
    return _build_from_primary_parse(
        parse_candidate, block_ordinal=block_ordinal,
        pair_ordinal_within_block=pair_ordinal_within_block,
        _block_cache=None, _factory_token=None)


def _build_from_primary_parse(
        parse_candidate: PRIMARY_PARSE.AnyonWikiSL2PrimaryParseCandidate,
        *, block_ordinal: int, pair_ordinal_within_block: int,
        _block_cache: _BlockEvaluationCache | None,
        _record_evidence: _ValidatedPrimaryRecordEvidence | None = None,
        _factory_token: object | None,
) -> AnyonWikiSL2SourceDatumValidityCandidate:
    if _block_cache is not None and (
            _factory_token is not _PROCESS_LOCAL_BLOCK_CACHE_TOKEN or
            not isinstance(_block_cache, _BlockEvaluationCache)):
        _reject("process-local block cache crossed the primary session boundary")
    if _record_evidence is not None and (
            _factory_token is not _PROCESS_LOCAL_BLOCK_CACHE_TOKEN or
            type(_record_evidence) is not _ValidatedPrimaryRecordEvidence):
        _reject("process-local record evidence crossed the primary boundary")
    parse_receipt = parse_candidate.receipt
    PARSE_CONTRACT.validate_receipt(parse_receipt)
    if parse_receipt["body"]["parser_role"] != "PRIMARY_PYTHON":
        _reject("source-datum primary path received a non-primary parse")
    parse_raw = parse_candidate.receipt_raw
    parse_reference = _reference(parse_receipt["schema"], parse_raw)
    # The parse candidate constructor already validated its complete recursive
    # byte closure.  ``NATIVE.validate_artifact_closure`` is intentionally not
    # called here: it accepts native-profile envelopes, not parse receipts.
    if not _is_int(block_ordinal) or not _is_int(pair_ordinal_within_block):
        _reject("physical S+h ordinals must be exact integers")
    blocks = parse_receipt["body"]["blocks"]
    if not 1 <= block_ordinal <= len(blocks):
        _reject("requested physical S block is out of range")
    block = blocks[block_ordinal - 1]
    vectors = block["h_vectors"]
    if not 1 <= pair_ordinal_within_block <= len(vectors):
        _reject("requested physical h vector is out of range")
    h_vector = vectors[pair_ordinal_within_block - 1]

    fp_reference = parse_receipt["body"]["bindings"][
        "exact_based_ring_fp_derivation"]
    if _record_evidence is None:
        parse_artifacts = parse_candidate.artifact_closure()
        try:
            fp_raw = parse_artifacts[fp_reference["artifact_id"]]
            fp_document = CI.loads_exact_json(fp_raw.decode("utf-8"))
        except KeyError as exc:
            raise AnyonWikiSL2SourceDatumValidityOperationalUnavailable(
                "exact N/FP derivation is unavailable") from exc
        except (UnicodeDecodeError, ValueError) as exc:
            raise AnyonWikiSL2SourceDatumValidityRejected(
                "exact N/FP derivation is malformed") from exc
        FP_DERIVATION.validate(fp_document)
    else:
        common_bindings = _record_evidence.bindings()
        if (
                common_bindings["primary_parse_receipt"] != parse_reference or
                common_bindings["exact_based_ring_fp_derivation"] !=
                    fp_reference):
            _reject("primary record evidence changed its exact parse subject")
        fp_document = _record_evidence.fp_document()

    equations, summary = _evaluate_pair(
        fp_document, block, h_vector, _block_cache=_block_cache)
    if _record_evidence is None:
        artifacts = dict(parse_artifacts)
        _insert(artifacts, parse_reference, parse_raw)
        runtime, runtime_artifacts = _runtime_document()
        for artifact_id, raw in runtime_artifacts.items():
            prior = artifacts.get(artifact_id)
            if prior is not None and prior != raw:
                _reject("runtime component aliases unequal predecessor bytes")
            artifacts[artifact_id] = raw
        runtime_raw = CI.canonical_bytes(runtime)
        runtime_reference = _reference(RUNTIME_SCHEMA, runtime_raw)
        _insert(artifacts, runtime_reference, runtime_raw)
        checker_raw = _read(Path(__file__).resolve())
        checker_reference = _reference(
            COMPONENT_SCHEMA, checker_raw, media_type="text/x-python")
        _insert(artifacts, checker_reference, checker_raw)
        common_bindings = {
            "primary_parse_receipt": parse_reference,
            "exact_based_ring_fp_derivation": fp_reference,
            "semantic_profile": parse_receipt["body"]["bindings"][
                "semantic_profile"],
            "checker_component": checker_reference,
            "runtime_manifest": runtime_reference,
        }
        _record_evidence = _ValidatedPrimaryRecordEvidence(
            common_bindings, artifacts,
            _factory_token=_CANDIDATE_FACTORY_TOKEN)
    else:
        common_bindings = _record_evidence.bindings()

    parse_body = parse_receipt["body"]
    body = {
        "authority": AUTHORITY,
        "checker_role": "PRIMARY_PYTHON_SYMPY_PARI_GP",
        "proposition_id": SEMANTICS.load_profile()[
            "source_datum_validity_proposition"]["proposition_id"],
        "source_id": "anyonwiki",
        "source_record_id": parse_body["source_record_id"],
        "ring_source_key": parse_body["ring_source_key"],
        "rank": parse_body["rank"],
        "pair_identity": {
            "source_block_id": block["source_block_id"],
            "block_ordinal": block_ordinal,
            "pair_ordinal_within_block": pair_ordinal_within_block,
        },
        "bindings": copy.deepcopy(common_bindings),
        "equation_results": equations,
        "summary": summary,
        "authority_boundaries": copy.deepcopy(_FALSE_BOUNDARIES),
    }
    receipt = {
        "schema": SCHEMA,
        "receipt_id": receipt_id(body),
        "body": body,
    }
    if not _record_evidence.accepts(receipt, parse_reference):
        _reject("primary pair changed its validated record evidence")
    return AnyonWikiSL2SourceDatumValidityCandidate(
        receipt, _record_evidence, _factory_token=_CANDIDATE_FACTORY_TOKEN)


class AnyonWikiSL2SourceDatumValiditySession:
    """Stream per-pair primary results without retaining a candidate batch."""

    __slots__ = ("_parse",)

    def __init__(
            self, universe: dict, *, root: str, artifact_root: str,
            source_registry: dict):
        self._parse = PRIMARY_PARSE.AnyonWikiSL2PrimaryParseSession(
            universe, root=root, artifact_root=artifact_root,
            source_registry=source_registry)

    def supported_record_ids(self) -> tuple[str, ...]:
        return self._parse.supported_record_ids()

    def build_pair(
            self, record_id: str, *, block_ordinal: int,
            pair_ordinal_within_block: int,
    ) -> AnyonWikiSL2SourceDatumValidityCandidate:
        parse_candidate = self._parse.build(record_id)
        return build_from_primary_parse(
            parse_candidate, block_ordinal=block_ordinal,
            pair_ordinal_within_block=pair_ordinal_within_block)

    def iter_record(
            self, record_id: str,
    ) -> Iterable[AnyonWikiSL2SourceDatumValidityCandidate]:
        parse_candidate = self._parse.build(record_id)
        fp_reference = parse_candidate.receipt["body"]["bindings"][
            "exact_based_ring_fp_derivation"]
        fp_document = CI.loads_exact_json(
            parse_candidate.artifact_closure()[
                fp_reference["artifact_id"]].decode("utf-8"))
        record_evidence = None
        for block in parse_candidate.receipt["body"]["blocks"]:
            block_cache = _new_block_evaluation_cache(fp_document, block)
            for h_vector in block["h_vectors"]:
                candidate = _build_from_primary_parse(
                    parse_candidate,
                    block_ordinal=block["block_ordinal"],
                    pair_ordinal_within_block=h_vector[
                        "pair_ordinal_within_block"],
                    _block_cache=block_cache,
                    _record_evidence=record_evidence,
                    _factory_token=_PROCESS_LOCAL_BLOCK_CACHE_TOKEN)
                if record_evidence is None:
                    record_evidence = candidate._record_evidence
                yield candidate
