#!/usr/bin/env python3
"""Focused scientific and fail-closed tests for the primary S+h checker."""

from __future__ import annotations

import copy

import sympy

import anyonwiki_exact_based_ring_fp_derivation as FP
import anyonwiki_sl2_exact_source_parse_contract as PARSE_CONTRACT
import anyonwiki_sl2_exact_source_parse_primary as EXACT_PARSE
import anyonwiki_sl2_source_datum_validity_pari as PARI_EXACT
import anyonwiki_sl2_source_datum_validity_primary as VALIDITY
import canonical_identity as CI
import external_record_native_claim_profile as NATIVE
import numberfield as NF


def _must_reject(callable_, label: str) -> None:
    try:
        callable_()
    except VALIDITY.AnyonWikiSL2SourceDatumValidityRejected:
        return
    raise AssertionError(label + " did not fail closed")


def _reference(schema: str, token: bytes, media_type: str = "application/json") -> dict:
    return NATIVE.artifact_reference(schema, token, media_type=media_type)


def _cyclic_fp_document(rank: int) -> dict:
    labels = [str(index + 1) for index in range(rank)]
    coefficients = []
    for a in range(rank):
        for b in range(rank):
            coefficients.append([
                labels[a], labels[b], labels[(a + b) % rank], 1])
    page = _reference(
        "anyonwiki-based-ring-page-occurrence@v1-candidate", b"page",
        "text/plain")
    multtab = _reference(
        "anyonwiki-multtab-source-occurrence@v1-candidate", b"multtab",
        "text/csv")
    ring = "FR_%d_1_0_1" % rank
    body = {
        "authority": FP.AUTHORITY,
        "source_id": "anyonwiki",
        "source_record_id": "anyonwiki:based-ring:" + ring,
        "ring_source_key": ring,
        "rank": rank,
        "bindings": {
            "page_source_artifact": page,
            "multtab_source_artifact": multtab,
        },
        "labels": labels,
        "unit_label": "1",
        "fusion_coefficients": coefficients,
        "zero_coefficients_implicit": True,
        "page_fusion_tensor_equals_multtab": True,
        "based_ring_axioms_proved": True,
        "fp_dimensions": [{
            "object_ordinal": index + 1,
            "basis_label": label,
            "exact_value": FP._real_root_identity(sympy.Integer(1)),
        } for index, label in enumerate(labels)],
        "total_fp_dimension_squared": FP._real_root_identity(
            sympy.Integer(rank)),
        "derivation_state": "EXACT_FROM_COMPLETE_N",
        "authority_boundaries": dict(FP._FALSE_BOUNDARIES),
    }
    document = {
        "schema": FP.SCHEMA,
        "derivation_id": FP.derivation_id(body),
        "body": body,
    }
    FP.validate(document)
    return document


def _semion_inputs() -> tuple[dict, dict, dict]:
    inverse_root_two = sympy.sqrt(2) / 2
    matrix = [
        [inverse_root_two, inverse_root_two],
        [inverse_root_two, -inverse_root_two],
    ]
    coordinates = []
    for row, values in enumerate(matrix, 1):
        for column, value in enumerate(values, 1):
            coordinates.append({
                "row_ordinal": row,
                "column_ordinal": column,
                "s_parse_state": "PARSED_EXACT",
                "s_exact_value": EXACT_PARSE.serialize_exact_value(value),
            })
    block = {
        "block_ordinal": 1,
        "source_block_id": 1,
        "declared_shape_matches_physical_shape": True,
        "residuals": [],
        "s_coordinates": coordinates,
    }
    h_vector = {
        "pair_ordinal_within_block": 1,
        "coordinates": [{
            "parse_state": "PARSED_EXACT",
            "exact_value": {
                "numerator": numerator,
                "denominator": denominator,
                "normalization": "unique_representative_in_[0,1)@v1",
            },
        } for numerator, denominator in ((0, 1), (1, 4))],
    }
    return _cyclic_fp_document(2), block, h_vector


def _z3_inputs() -> tuple[dict, dict, dict]:
    rank = 3
    omega = sympy.exp(2 * sympy.pi * sympy.I / 3)
    root_three = sympy.sqrt(3)
    coordinates = []
    for a in range(rank):
        for b in range(rank):
            coordinates.append({
                "row_ordinal": a + 1,
                "column_ordinal": b + 1,
                "s_parse_state": "PARSED_EXACT",
                "s_exact_value": EXACT_PARSE.serialize_exact_value(
                    omega ** (a * b) / root_three),
            })
    return _cyclic_fp_document(rank), {
        "block_ordinal": 1,
        "source_block_id": 1,
        "declared_shape_matches_physical_shape": True,
        "residuals": [],
        "s_coordinates": coordinates,
    }, {
        "pair_ordinal_within_block": 1,
        "coordinates": [{
            "parse_state": "PARSED_EXACT",
            "exact_value": {
                "numerator": numerator,
                "denominator": denominator,
                "normalization": "unique_representative_in_[0,1)@v1",
            },
        } for numerator, denominator in ((0, 1), (1, 3), (1, 3))],
    }


def _receipt(
        equations: list[dict], summary: dict, *, rank: int = 2) -> dict:
    ring = "FR_%d_1_0_1" % rank
    body = {
        "authority": VALIDITY.AUTHORITY,
        "checker_role": "PRIMARY_PYTHON_SYMPY_PARI_GP",
        "proposition_id": (
            "anyonwiki-fusion-ring-s-h-datum-validity@v2-candidate"),
        "source_id": "anyonwiki",
        "source_record_id": "anyonwiki:based-ring:" + ring,
        "ring_source_key": ring,
        "rank": rank,
        "pair_identity": {
            "source_block_id": 1,
            "block_ordinal": 1,
            "pair_ordinal_within_block": 1,
        },
        "bindings": {
            "primary_parse_receipt": _reference(
                PARSE_CONTRACT.SCHEMA, b"parse"),
            "exact_based_ring_fp_derivation": _reference(
                FP.SCHEMA, b"fp"),
            "semantic_profile": _reference(
                VALIDITY.SEMANTIC_SCHEMA, b"semantic"),
            "checker_component": _reference(
                VALIDITY.COMPONENT_SCHEMA, b"checker", "text/x-python"),
            "runtime_manifest": _reference(
                VALIDITY.RUNTIME_SCHEMA, b"runtime"),
        },
        "equation_results": copy.deepcopy(equations),
        "summary": copy.deepcopy(summary),
        "authority_boundaries": copy.deepcopy(VALIDITY._FALSE_BOUNDARIES),
    }
    return {
        "schema": VALIDITY.SCHEMA,
        "receipt_id": VALIDITY.receipt_id(body),
        "body": body,
    }


def main() -> None:
    fp_document, block, h_vector = _semion_inputs()
    equations, summary = VALIDITY._evaluate_pair(
        fp_document, block, h_vector)
    assert tuple(row["equation"] for row in equations) == VALIDITY.EQUATIONS
    assert summary == {
        **summary,
        "state": "PROVED_SOURCE_DATUM_SELF_CONSISTENCY_CANDIDATE",
        "equation_count": 14,
        "proved_equation_count": 14,
        "disproved_equation_count": 0,
        "typed_unresolved_equation_count": 0,
        "failure_count": 0,
        "quantifier_unresolved": 0,
    }
    receipt = _receipt(equations, summary)
    VALIDITY.validate_receipt(receipt)

    z3_fp, z3_block, z3_h = _z3_inputs()
    z3_equations, z3_summary = VALIDITY._evaluate_pair(
        z3_fp, z3_block, z3_h)
    assert z3_summary["state"] == (
        "PROVED_SOURCE_DATUM_SELF_CONSISTENCY_CANDIDATE")
    assert z3_summary["derived"]["dual_object_ordinals"] == [1, 3, 2]
    assert z3_equations[11]["state"] == "PROVED"
    omega = sympy.exp(2 * sympy.pi * sympy.I / 3)
    source_dual_first_value = omega / sympy.sqrt(3)
    wrong_direct_standard_value = omega ** 2 / sympy.sqrt(3)
    assert NF.zero_status(
        source_dual_first_value - wrong_direct_standard_value) == "nonzero"

    changed_s = copy.deepcopy(block)
    changed_s["s_coordinates"][-1]["s_exact_value"] = (
        EXACT_PARSE.serialize_exact_value(sympy.sqrt(2) / 2))
    changed_equations, changed_summary = VALIDITY._evaluate_pair(
        fp_document, changed_s, h_vector)
    assert changed_summary["state"] == (
        "REFUTED_SOURCE_DATUM_SELF_CONSISTENCY_CANDIDATE")
    assert changed_summary["failure_count"] > 1
    assert tuple(row["equation"] for row in changed_equations) == (
        VALIDITY.EQUATIONS)
    failed_names = {
        row["equation"] for row in changed_equations if row["failure_count"]}
    assert "S_AW_UNITARY" in failed_names
    assert "S_AW_SQUARED_EQUALS_CHARGE_CONJUGATION" in failed_names
    assert changed_summary["derived"]["first_error_stop_used"] is False

    changed_h = copy.deepcopy(h_vector)
    changed_h["coordinates"][1]["exact_value"] = {
        "numerator": 0,
        "denominator": 1,
        "normalization": "unique_representative_in_[0,1)@v1",
    }
    changed_h_equations, changed_h_summary = VALIDITY._evaluate_pair(
        fp_document, block, changed_h)
    assert changed_h_summary["state"] == (
        "REFUTED_SOURCE_DATUM_SELF_CONSISTENCY_CANDIDATE")
    changed_h_failed = {
        row["equation"] for row in changed_h_equations
        if row["failure_count"]}
    assert "DUAL_FIRST_INDEX_SOURCE_BALANCING" in changed_h_failed
    assert (
        "SOURCE_PROJECTIVE_ST_CUBED_EQUALS_POSITIVE_GAUSS_ANOMALY_TIMES_S_SQUARED"
        in changed_h_failed)

    unresolved_s = copy.deepcopy(block)
    unresolved_coordinate = unresolved_s["s_coordinates"][-1]
    del unresolved_coordinate["s_exact_value"]
    unresolved_coordinate["s_parse_state"] = "TYPED_UNRESOLVED"
    unresolved_s["residuals"] = [{"code": "TEST_TYPED_UNRESOLVED"}]
    unresolved_equations, unresolved_summary = VALIDITY._evaluate_pair(
        fp_document, unresolved_s, h_vector)
    assert unresolved_summary["state"] == "TYPED_UNRESOLVED_SOURCE_DATUM"
    assert unresolved_summary["failure_count"] == 0
    states = {row["equation"]: row["state"] for row in unresolved_equations}
    assert states["COMPLETE_EXACT_UNITAL_BASED_RING_WITH_DUALITY"] == "PROVED"
    assert states["S_AW_COMPLETE_RANK_BY_RANK_MATRIX"] == "TYPED_UNRESOLVED"
    assert states["S_AW_UNITARY"] == "TYPED_UNRESOLVED"
    assert states["H_RATIONAL_MOD_ONE_WITH_UNIT_ZERO"] == "PROVED"
    assert states["THETA_FINITE_ORDER"] == "PROVED"
    assert states["POSITIVE_GAUSS_ANOMALY_EXACT_UNIT_MODULUS"] == "PROVED"

    # S-source roots and FP roots intentionally use opposite coefficient
    # orientations.  This one-fault boundary prevents a self-consistent but
    # scientifically wrong PARI embedding of the FP dimensions and D^2.
    assert PARI_EXACT._s_polynomial({
        "coeffs": [-1, 0, 2],
        "root_index": 2,
        "root_order": "real_imag_lex_exact@v1",
    }).startswith("sel(Polrev(")
    assert PARI_EXACT._s_polynomial({
        "coeffs": [-1, 0, 2],
        "root_index": 2,
        "root_order": "real_imag_lex_exact@v1",
    }, selector="selL").startswith("selL(Polrev(")
    try:
        PARI_EXACT._s_polynomial({
            "coeffs": [-1, 0, 2],
            "root_index": 2,
            "root_order": "real_imag_lex_exact@v1",
        }, selector="unbound")
    except PARI_EXACT.AnyonWikiSL2PariRejected:
        pass
    else:
        raise AssertionError("an unbound PARI root selector was accepted")
    assert PARI_EXACT._fp_polynomial(
        FP._real_root_identity(sympy.sqrt(2))).startswith("sel(Pol(")

    capability = PARI_EXACT.runtime_capability()
    if capability["available"]:
        assert capability["version"] == PARI_EXACT.SUPPORTED_PARI_VERSION
        original_version = PARI_EXACT._pari_version
        PARI_EXACT._pari_version = lambda _path: "0.0-unreviewed"
        try:
            try:
                PARI_EXACT.runtime_capability()
            except PARI_EXACT.AnyonWikiSL2PariOperationalUnavailable:
                pass
            else:
                raise AssertionError("an unaudited PARI version was accepted")
        finally:
            PARI_EXACT._pari_version = original_version
        # Conductor 8 contains the exact real Hadamard S entries.  Compare the
        # complete optional accelerator projection with the complete SymPy
        # fallback; no equation or coordinate may differ.
        pari_h = copy.deepcopy(h_vector)
        pari_h["coordinates"][1]["exact_value"] = {
            "numerator": 1,
            "denominator": 8,
            "normalization": "unique_representative_in_[0,1)@v1",
        }
        fallback_equations, fallback_summary = VALIDITY._evaluate_pair(
            fp_document, block, pari_h)
        pari_block = copy.deepcopy(block)
        pari_block["h_vectors"] = [copy.deepcopy(pari_h)]
        projection = PARI_EXACT.evaluate_if_supported(
            fp_document, pari_block)
        assert projection is not None
        pari_equations, pari_summary = VALIDITY._evaluate_pair(
            fp_document, pari_block, pari_h)
        assert pari_equations == fallback_equations
        assert pari_summary == fallback_summary
        assert projection["all_coordinates_evaluated"] is True
        assert projection["numerical_tolerance_used"] is False
        assert projection["sampled_quantifier_used"] is False
        assert projection["rank_or_record_cap_used"] is False

        # Equation 14 remains a complete exact proposition when the source S
        # layout is malformed but the FP dimensions and h vectors are exact.
        # The h-only PARI route must agree with the complete SymPy fallback,
        # and one block-local cache must evaluate the whole physical h-vector
        # inventory exactly once rather than once per S+h pairing.
        h_only_block = copy.deepcopy(pari_block)
        h_only_block["declared_shape_matches_physical_shape"] = False
        h_only_block["residuals"] = [{
            "code": "TEST_DECLARED_S_SHAPE_MISMATCH",
        }]
        second_pari_h = copy.deepcopy(pari_h)
        second_pari_h["pair_ordinal_within_block"] = 2
        h_only_block["h_vectors"].append(second_pari_h)
        original_gauss_evaluate = PARI_EXACT.evaluate_gauss_if_supported
        PARI_EXACT.evaluate_gauss_if_supported = (
            lambda _fp_document, _block: None)
        try:
            h_only_fallbacks = [
                VALIDITY._evaluate_pair(fp_document, h_only_block, vector)
                for vector in h_only_block["h_vectors"]
            ]
        finally:
            PARI_EXACT.evaluate_gauss_if_supported = original_gauss_evaluate
        h_only_projection = PARI_EXACT.evaluate_gauss_if_supported(
            fp_document, h_only_block)
        assert h_only_projection is not None
        assert h_only_projection["all_coordinates_evaluated"] is True
        assert h_only_projection["numerical_tolerance_used"] is False
        assert h_only_projection["sampled_quantifier_used"] is False
        assert h_only_projection["rank_or_record_cap_used"] is False
        gauss_call_count = 0

        def counted_gauss(fp_subject, block_subject):
            nonlocal gauss_call_count
            gauss_call_count += 1
            return original_gauss_evaluate(fp_subject, block_subject)

        PARI_EXACT.evaluate_gauss_if_supported = counted_gauss
        try:
            h_only_cache = VALIDITY._new_block_evaluation_cache(
                fp_document, h_only_block)
            h_only_actual = [
                VALIDITY._evaluate_pair(
                    fp_document, h_only_block, vector,
                    _block_cache=h_only_cache)
                for vector in h_only_block["h_vectors"]
            ]
        finally:
            PARI_EXACT.evaluate_gauss_if_supported = original_gauss_evaluate
        assert gauss_call_count == 1
        assert h_only_actual == h_only_fallbacks

        # The exact S roots need not lie in the real theta field before the
        # positive square root of the total dimension is adjoined.  Here the
        # theta field is Q(sqrt(5)), while the Hadamard entries require the
        # exact positive-D extension by sqrt(2).  Root selection must occur in
        # that final field and must reproduce the complete SymPy proposition.
        extension_h = copy.deepcopy(h_vector)
        extension_h["coordinates"][1]["exact_value"] = {
            "numerator": 1,
            "denominator": 5,
            "normalization": "unique_representative_in_[0,1)@v1",
        }
        extension_block = copy.deepcopy(block)
        extension_block["h_vectors"] = [copy.deepcopy(extension_h)]
        original_evaluate = PARI_EXACT.evaluate_if_supported
        PARI_EXACT.evaluate_if_supported = (
            lambda _fp_document, _block: None)
        try:
            extension_fallback = VALIDITY._evaluate_pair(
                fp_document, extension_block, extension_h)
        finally:
            PARI_EXACT.evaluate_if_supported = original_evaluate
        extension_projection = PARI_EXACT.evaluate_if_supported(
            fp_document, extension_block)
        assert extension_projection is not None
        assert VALIDITY._evaluate_pair(
            fp_document, extension_block, extension_h) == extension_fallback
        for first_row_value in (-sympy.sqrt(2) / 2, sympy.Integer(0)):
            changed_block = copy.deepcopy(block)
            changed_block["s_coordinates"][0]["s_exact_value"] = (
                EXACT_PARSE.serialize_exact_value(first_row_value))
            expected_equations, expected_summary = VALIDITY._evaluate_pair(
                fp_document, changed_block, pari_h)
            changed_block["h_vectors"] = [copy.deepcopy(pari_h)]
            actual_equations, actual_summary = VALIDITY._evaluate_pair(
                fp_document, changed_block, pari_h)
            assert actual_equations == expected_equations
            assert actual_summary == expected_summary

        mixed_block = copy.deepcopy(pari_block)
        unresolved_h = copy.deepcopy(pari_h)
        unresolved_h["pair_ordinal_within_block"] = 2
        del unresolved_h["coordinates"][1]["exact_value"]
        unresolved_h["coordinates"][1]["parse_state"] = "TYPED_UNRESOLVED"
        mixed_block["h_vectors"].append(unresolved_h)
        assert PARI_EXACT.evaluate_if_supported(
            fp_document, mixed_block) is None
        mixed_equations, mixed_summary = VALIDITY._evaluate_pair(
            fp_document, mixed_block, pari_h)
        assert mixed_equations == fallback_equations
        assert mixed_summary == fallback_summary

        complex_fp, complex_block, complex_h = _z3_inputs()
        for coordinate in complex_h["coordinates"][1:]:
            coordinate["exact_value"] = {
                "numerator": 1,
                "denominator": 5,
                "normalization": "unique_representative_in_[0,1)@v1",
            }
        complex_block["h_vectors"] = [complex_h]
        assert PARI_EXACT.evaluate_if_supported(
            complex_fp, complex_block) is None

    omitted = copy.deepcopy(receipt)
    del omitted["body"]["equation_results"][3]
    omitted["receipt_id"] = VALIDITY.receipt_id(omitted["body"])
    _must_reject(
        lambda: VALIDITY.validate_receipt(omitted),
        "omitted equation")

    lowered = copy.deepcopy(receipt)
    lowered_row = lowered["body"]["equation_results"][6]
    lowered_row["quantifier_total"] -= 1
    lowered_row["quantifier_checked"] -= 1
    lowered["body"]["summary"]["quantifier_total"] -= 1
    lowered["body"]["summary"]["quantifier_checked"] -= 1
    lowered["receipt_id"] = VALIDITY.receipt_id(lowered["body"])
    _must_reject(
        lambda: VALIDITY.validate_receipt(lowered),
        "lowered complete quantifier")

    escalated = copy.deepcopy(receipt)
    escalated["body"]["authority_boundaries"]["external_error_authority"] = True
    escalated["receipt_id"] = VALIDITY.receipt_id(escalated["body"])
    _must_reject(
        lambda: VALIDITY.validate_receipt(escalated),
        "external-error authority escalation")

    wrong_role = copy.deepcopy(receipt)
    wrong_role["body"]["bindings"]["primary_parse_receipt"] = _reference(
        FP.SCHEMA, b"wrong-role")
    wrong_role["receipt_id"] = VALIDITY.receipt_id(wrong_role["body"])
    _must_reject(
        lambda: VALIDITY.validate_receipt(wrong_role),
        "binding role substitution")

    print(
        "anyonwiki_sl2_source_datum_validity_primary_test=PASS "
        "fourteen_exact_conditions nonselfdual_dual_first_balancing "
        "no_first_error_stop typed_unresolved_preserved quantifier_totals_locked "
        "pari_exact_complete_or_sympy_complete_fallback authority_false")


if __name__ == "__main__":
    main()
