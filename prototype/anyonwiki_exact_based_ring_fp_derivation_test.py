#!/usr/bin/env python3
"""Focused one-fault controls for exact AnyonWiki N/FP derivation."""

from __future__ import annotations

import copy
from unittest.mock import patch

import anyonwiki_exact_based_ring_fp_derivation as DERIVATION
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
"""
MULTTAB = b"1,1,1,1"


def _ref(schema: str, raw: bytes, media_type: str = "application/json") -> dict:
    return NATIVE.artifact_reference(schema, raw, media_type=media_type)


def _build(page=PAGE, multtab=MULTTAB):
    return DERIVATION.build(
        ring=RING,
        page_raw=page,
        multtab_raw=multtab,
        page_source_artifact=_ref(
            "anyonwiki-based-ring-page-occurrence@v1-candidate",
            page, "text/plain"),
        multtab_source_artifact=_ref(
            "anyonwiki-multtab-source-occurrence@v1-candidate",
            multtab, "text/csv"),
    )


def _must_reject(action):
    try:
        action()
    except DERIVATION.AnyonWikiExactFPDerivationRejected:
        return
    raise AssertionError("malformed exact N/FP derivation was accepted")


def main():
    with patch.object(DERIVATION.FP, "derive_exact_dimensions",
                      wraps=DERIVATION.FP.derive_exact_dimensions) as derive:
        document = _build()
        assert derive.call_count == 1
    assert DERIVATION.validate(document) is document
    bindings = document["body"]["bindings"]
    closure = {
        bindings["page_source_artifact"]["artifact_id"]: PAGE,
        bindings["multtab_source_artifact"]["artifact_id"]: MULTTAB,
    }
    assert DERIVATION.validate_with_artifacts(document, closure) is document
    # Each separate read performs one complete derivation, rather than trusting
    # constructor state or repeating root decoding/equality within that read.
    with patch.object(DERIVATION.FP, "derive_exact_dimensions",
                      wraps=DERIVATION.FP.derive_exact_dimensions) as derive:
        assert DERIVATION.validate_with_artifacts(document, closure) is document
        assert derive.call_count == 1
        assert DERIVATION.artifact(document)[1]
        assert derive.call_count == 2
    with patch.object(DERIVATION.FP, "derive_exact_dimensions", side_effect=MemoryError):
        try:
            DERIVATION.validate(document)
        except MemoryError:
            pass
        else:
            raise AssertionError("resource exhaustion became a scientific verdict")
    reference, raw = DERIVATION.artifact(document)
    assert reference["sha256"] == __import__("hashlib").sha256(raw).hexdigest()
    assert document["body"]["fp_dimensions"] == [{
        "object_ordinal": 1,
        "basis_label": "1",
        "exact_value": {
            "minimal_polynomial_coefficients": [1, -1],
            "root_index": 1,
            "root_order": "ascending_real_roots_exact@v1",
        },
    }]

    stale_id = copy.deepcopy(document)
    stale_id["derivation_id"] = DERIVATION.DERIVATION_PREFIX + "0" * 64
    _must_reject(lambda: DERIVATION.validate(stale_id))

    changed_n = copy.deepcopy(document)
    changed_n["body"]["fusion_coefficients"][0][3] = 2
    changed_n["derivation_id"] = DERIVATION.derivation_id(changed_n["body"])
    _must_reject(lambda: DERIVATION.validate(changed_n))

    changed_fp = copy.deepcopy(document)
    changed_fp["body"]["fp_dimensions"][0]["exact_value"] = {
        "minimal_polynomial_coefficients": [1, -2],
        "root_index": 1,
        "root_order": "ascending_real_roots_exact@v1",
    }
    changed_fp["derivation_id"] = DERIVATION.derivation_id(changed_fp["body"])
    _must_reject(lambda: DERIVATION.validate(changed_fp))

    for coefficients, index in (([2, -2], 1), ([1, -3, 2], 1),
                                ([1, -1], True), ([1, -1], 2)):
        malformed_root = copy.deepcopy(document)
        malformed_root["body"]["fp_dimensions"][0]["exact_value"].update(
            minimal_polynomial_coefficients=coefficients, root_index=index)
        malformed_root["derivation_id"] = DERIVATION.derivation_id(
            malformed_root["body"])
        _must_reject(lambda: DERIVATION.validate(malformed_root))

    wrong_total = copy.deepcopy(document)
    wrong_total["body"]["total_fp_dimension_squared"][
        "minimal_polynomial_coefficients"] = [1, -2]
    wrong_total["derivation_id"] = DERIVATION.derivation_id(wrong_total["body"])
    _must_reject(lambda: DERIVATION.validate(wrong_total))

    reordered = copy.deepcopy(document)
    reordered["body"]["fusion_coefficients"] *= 2
    reordered["derivation_id"] = DERIVATION.derivation_id(reordered["body"])
    _must_reject(lambda: DERIVATION.validate(reordered))

    escalated = copy.deepcopy(document)
    escalated["body"]["authority_boundaries"][
        "source_value_truth_authority"] = True
    escalated["derivation_id"] = DERIVATION.derivation_id(escalated["body"])
    _must_reject(lambda: DERIVATION.validate(escalated))

    mismatched_page = PAGE.replace(b"\\mathbf{1}", b"\\mathbf{2}")
    _must_reject(lambda: _build(page=mismatched_page))

    detached_page_reference = _ref(
        "anyonwiki-based-ring-page-occurrence@v1-candidate",
        b"different page", "text/plain")
    _must_reject(lambda: DERIVATION.build(
        ring=RING,
        page_raw=PAGE,
        multtab_raw=MULTTAB,
        page_source_artifact=detached_page_reference,
        multtab_source_artifact=_ref(
            "anyonwiki-multtab-source-occurrence@v1-candidate",
            MULTTAB, "text/csv"),
    ))

    _must_reject(lambda: DERIVATION.validate_with_artifacts(
        document, {
            **closure,
            _ref("extra@v1", b"extra")["artifact_id"]: b"extra",
        }))

    changed_page_closure = dict(closure)
    changed_page_closure[
        bindings["page_source_artifact"]["artifact_id"]] = PAGE + b"\n"
    _must_reject(lambda: DERIVATION.validate_with_artifacts(
        document, changed_page_closure))

    wrong_source_role = copy.deepcopy(document)
    wrong_source_role["body"]["bindings"]["page_source_artifact"] = _ref(
        "wrong-page-role@v1", PAGE, "text/plain")
    wrong_source_role["derivation_id"] = DERIVATION.derivation_id(
        wrong_source_role["body"])
    _must_reject(lambda: DERIVATION.validate(wrong_source_role))

    print(
        "anyonwiki_exact_based_ring_fp_derivation_test=PASS "
        "complete_exact_N_page_multtab_join_based_ring_FP_roots_"
        "content_identity_and_all_false_authority"
    )


if __name__ == "__main__":
    main()
