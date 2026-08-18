#!/usr/bin/env python3
"""Focused exact agreement for the independent Julia/Nemo N/FP remint."""

from __future__ import annotations

import ast
import copy
import inspect

import anyonwiki_exact_based_ring_fp_derivation as PRIMARY
import anyonwiki_exact_based_ring_fp_derivation_independent as INDEPENDENT
import external_record_native_claim_profile as NATIVE


RING = "FR_1_1_0_1"
PAGE = b"""# Fusion Rules

$$
\\begin{array}{|l|}
\\hline
\\mathbf{1} \\\\
\\hline
\\end{array}
$$
# Frobenius-Perron Dimensions
"""
MULTTAB = b"1,1,1,1"
RING_TWO = "FR_2_1_0_2"
PAGE_TWO = b"""# Fusion Rules

\\begin{array}{|ll|}
\\hline
\\mathbf{1} & \\mathbf{2}\\\\
\\mathbf{2} & \\mathbf{1}+\\mathbf{2}\\\\
\\hline
\\end{array}

# Frobenius-Perron Dimensions
"""
MULTTAB_TWO = (
    b"1,1,1,1\n1,2,2,1\n2,1,2,1\n2,2,1,1\n2,2,2,1\n")


def _ref(schema: str, raw: bytes, media_type: str) -> dict:
    return NATIVE.artifact_reference(schema, raw, media_type=media_type)


def _independent(page=PAGE, multtab=MULTTAB):
    return INDEPENDENT.build(
        ring=RING, page_raw=page, multtab_raw=multtab,
        page_source_artifact=_ref(
            "anyonwiki-based-ring-page-occurrence@v1-candidate",
            page, "text/plain"),
        multtab_source_artifact=_ref(
            "anyonwiki-multtab-source-occurrence@v1-candidate",
            multtab, "text/csv"))


def _build_pair(ring: str, page: bytes, multtab: bytes):
    page_reference = _ref(
        "anyonwiki-based-ring-page-occurrence@v1-candidate",
        page, "text/plain")
    multtab_reference = _ref(
        "anyonwiki-multtab-source-occurrence@v1-candidate",
        multtab, "text/csv")
    independent = INDEPENDENT.build(
        ring=ring, page_raw=page, multtab_raw=multtab,
        page_source_artifact=page_reference,
        multtab_source_artifact=multtab_reference)
    primary = PRIMARY.build(
        ring=ring, page_raw=page, multtab_raw=multtab,
        page_source_artifact=page_reference,
        multtab_source_artifact=multtab_reference)
    return independent, primary


def _must_reject(action) -> None:
    try:
        action()
    except INDEPENDENT.AnyonWikiExactFPIndependentRejected:
        return
    raise AssertionError("malformed independent N/FP input was accepted")


def main() -> None:
    tree = ast.parse(inspect.getsource(INDEPENDENT))
    imports = {
        alias.name
        for node in ast.walk(tree)
        if isinstance(node, (ast.Import, ast.ImportFrom))
        for alias in node.names
    }
    assert "anyonwiki_exact_based_ring_fp_derivation" not in imports
    julia_raw = INDEPENDENT.JULIA_KERNEL.read_text(encoding="utf-8")
    assert "SymPy" not in julia_raw
    assert "anyonwiki_exact_based_ring_fp_derivation.py" not in julia_raw

    independent, primary = _build_pair(RING, PAGE, MULTTAB)
    assert independent == primary
    independent_reference, independent_raw = INDEPENDENT.artifact(independent)
    primary_reference, primary_raw = PRIMARY.artifact(primary)
    assert independent_raw == primary_raw
    assert independent_reference == primary_reference

    rank_two_independent, rank_two_primary = _build_pair(
        RING_TWO, PAGE_TWO, MULTTAB_TWO)
    assert rank_two_independent == rank_two_primary
    assert rank_two_independent["body"]["fp_dimensions"][1][
        "exact_value"] == {
            "minimal_polynomial_coefficients": [1, -1, -1],
            "root_index": 2,
            "root_order": "ascending_real_roots_exact@v1",
        }
    page_reference = _ref(
        "anyonwiki-based-ring-page-occurrence@v1-candidate",
        PAGE_TWO, "text/plain")
    multtab_reference = _ref(
        "anyonwiki-multtab-source-occurrence@v1-candidate",
        MULTTAB_TWO, "text/csv")
    translated_document, translated_aliases = (
        INDEPENDENT.build_with_alias_values(
            ring=RING_TWO, page_raw=PAGE_TWO, multtab_raw=MULTTAB_TWO,
            page_source_artifact=page_reference,
            multtab_source_artifact=multtab_reference))
    assert translated_document == rank_two_primary
    assert translated_aliases[1]["exact_value"] == {
        "coeffs": [-1, -1, 1],
        "root_index": 2,
        "root_order": "real_imag_lex_exact@v1",
    }

    detached = _ref(
        "anyonwiki-based-ring-page-occurrence@v1-candidate",
        PAGE + b"\n", "text/plain")
    _must_reject(lambda: INDEPENDENT.build(
        ring=RING, page_raw=PAGE, multtab_raw=MULTTAB,
        page_source_artifact=detached,
        multtab_source_artifact=_ref(
            "anyonwiki-multtab-source-occurrence@v1-candidate",
            MULTTAB, "text/csv")))
    _must_reject(lambda: _independent(
        page=PAGE.replace(b"\\mathbf{1}", b"\\mathbf{2}")))
    try:
        INDEPENDENT.build(
            ring=RING, page_raw=PAGE, multtab_raw=MULTTAB,
            page_source_artifact=_ref(
                "anyonwiki-based-ring-page-occurrence@v1-candidate",
                PAGE, "text/plain"),
            multtab_source_artifact=_ref(
                "anyonwiki-multtab-source-occurrence@v1-candidate",
                MULTTAB, "text/csv"),
            julia_bin="", julia_project="")
    except INDEPENDENT.AnyonWikiExactFPIndependentOperationalUnavailable:
        pass
    else:
        raise AssertionError("missing independent N/FP runtime became a verdict")

    changed = copy.deepcopy(independent)
    changed["body"]["authority_boundaries"]["source_value_truth_authority"] = True
    changed["derivation_id"] = INDEPENDENT.derivation_id(changed["body"])
    _must_reject(lambda: INDEPENDENT.validate(changed))
    changed_root = copy.deepcopy(independent)
    changed_root["body"]["fp_dimensions"][0]["exact_value"][
        "root_index"] = True
    changed_root["derivation_id"] = INDEPENDENT.derivation_id(
        changed_root["body"])
    _must_reject(lambda: INDEPENDENT.validate(changed_root))
    print(
        "anyonwiki_exact_based_ring_fp_derivation_independent_test=PASS "
        "distinct_julia_nemo_complete_N_based_ring_FP_exact_primary_agreement "
        "no_authority")


if __name__ == "__main__":
    main()
