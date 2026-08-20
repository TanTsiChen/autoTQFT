#!/usr/bin/env python3
"""Focused exact and fail-closed controls for the primary S+h parser."""

from __future__ import annotations

import ast
import copy
import hashlib
import inspect

import sympy

import anyonwiki_sl2_exact_source_parse_contract as CONTRACT
import anyonwiki_sl2_exact_source_parse_primary as PRIMARY
import external_record_native_claim_profile as NATIVE


def _span(token: str, label: str = "token") -> dict:
    raw = token.encode("utf-8")
    prefix = (label + "=").encode("utf-8")
    source = NATIVE.artifact_reference(
        "focused-exact-source-page@v1", prefix + raw + b";end",
        media_type="text/plain")
    return {
        "source_artifact_id": source["artifact_id"],
        "byte_start": len(prefix),
        "byte_end_exclusive": len(prefix) + len(raw),
        "byte_count": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
    }


def _parse(token: str, *, aliases=None):
    expression, artifacts = PRIMARY.parse_source_expression(
        token, _span(token), aliases=aliases)
    CONTRACT._validate_source_expression(expression)
    for artifact_id, raw in artifacts.items():
        assert NATIVE.artifact_reference(
            PRIMARY.PROOF_SCHEMA, raw)["artifact_id"] == artifact_id
    return expression, artifacts


def _must_reject(action) -> None:
    try:
        action()
    except PRIMARY.AnyonWikiSL2PrimaryParseRejected:
        return
    raise AssertionError("malformed primary exact-parse input was accepted")


def main() -> None:
    tree = ast.parse(inspect.getsource(PRIMARY))
    forbidden_calls = {
        "eval", "evalf", "float", "complex", "sympify", "parse_latex", "N",
    }
    observed_forbidden_calls = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        if isinstance(node.func, ast.Name):
            name = node.func.id
        elif isinstance(node.func, ast.Attribute):
            name = node.func.attr
        else:
            continue
        if name in forbidden_calls:
            observed_forbidden_calls.append(name)
    assert observed_forbidden_calls == []

    integer, no_artifacts = _parse("-2")
    assert integer["exact_value"] == {"rat": [-2, 1]}
    assert no_artifacts == {}

    fraction, _ = _parse(r"\frac{3}{4}")
    assert fraction["exact_value"] == {"rat": [3, 4]}
    evaluated_fraction, evaluated_artifacts, process_value = (
        PRIMARY.parse_source_expression_evaluated(
            r"\frac{3}{4}", _span(r"\frac{3}{4}")))
    assert evaluated_fraction == fraction
    assert evaluated_artifacts == {}
    assert process_value == sympy.Rational(3, 4)

    radical, radical_artifacts = _parse(r"\sqrt{2}")
    assert radical["exact_value"] == {
        "coeffs": [-2, 0, 1],
        "root_order": "real_imag_lex_exact@v1",
        "root_index": 2,
    }
    assert len(radical_artifacts) == 1

    nested_radical, nested_radical_artifacts = _parse(
        r"\sqrt{1+\sqrt{2}}")
    assert nested_radical["parse_state"] == "PARSED_EXACT"
    assert len(nested_radical_artifacts) == 2

    unsimplified_rational, _ = _parse(
        r"\frac{1}{20} \left(5-\sqrt{5}\right) "
        r"\sqrt{17+5 \sqrt{5}+\left(1+\sqrt{5}\right)^2+"
        r"\frac{1}{2} \left(3+\sqrt{5}\right)^2}")
    assert unsimplified_rational["exact_value"] == {"rat": [1, 1]}

    trigonometric, _ = _parse(r"\frac{2\sin(\pi/7)}{\sqrt{7}}")
    assert trigonometric["parse_state"] == "PARSED_EXACT"

    phase, _ = _parse(r"-e^{i \pi/3}")
    assert phase["exact_value"] == {
        "coeffs": [1, 1, 1],
        "root_order": "real_imag_lex_exact@v1",
        "root_index": 1,
    }

    golden, _ = _parse(r"2+\phi")
    assert golden["parse_state"] == "PARSED_EXACT"

    proof_reference = NATIVE.artifact_reference(
        "focused-fp-definition@v1", b"D_2 exact definition",
        media_type="text/plain")
    alias_binding = {
        "D_2": {
            "object_ordinal": 2,
            "value": (sympy.Integer(1) + sympy.sqrt(5)) / 2,
            "definition_reference": {
                "source_artifact_id": proof_reference["artifact_id"],
                "byte_start": 0,
                "byte_end_exclusive": 3,
                "byte_count": 3,
                "sha256": hashlib.sha256(b"D_2").hexdigest(),
            },
        },
    }
    alias, _ = _parse("D_2", aliases=alias_binding)
    assert alias["postfix_instructions"][0]["opcode"] == (
        "FP_DIMENSION_ALIAS")
    assert alias["exact_value"] == {
        "coeffs": [-1, -1, 1],
        "root_order": "real_imag_lex_exact@v1",
        "root_index": 2,
    }

    all_real, _ = _parse(r"\text{Root}\left[x^2-2,2\right]")
    instruction = all_real["postfix_instructions"][0]
    assert instruction["source_order_state"] == "EXACT_ALL_REAL"
    assert instruction["source_to_canonical_root_index"] == 2

    negative_imaginary, _ = _parse(
        r"\text{Root}\left[x^2+1,1\right]")
    assert negative_imaginary["exact_value"] == {
        "coeffs": [1, 0, 1],
        "root_order": "real_imag_lex_exact@v1",
        "root_index": 1,
    }
    positive_imaginary, _ = _parse(
        r"\text{Root}\left[x^2+1,2\right]")
    assert positive_imaginary["exact_value"]["root_index"] == 2

    positive_phase_golden, _ = _parse(
        r"e^{\frac{1}{3} (2 i \pi )} \phi")
    assert positive_phase_golden["parse_state"] == "PARSED_EXACT"
    assert positive_phase_golden["exact_value"]["root_index"] == 2

    globally_ordered_complex_product, _ = _parse(
        r"(\frac{1}{\sqrt{\frac{3 \sqrt{5}}{2}+\frac{15}{2}}})*"
        r"(e^{-\frac{1}{3} (2 i \pi )})")
    assert globally_ordered_complex_product["exact_value"] == {
        "coeffs": [1, 0, 15, 0, 180, 0, 675, 0, 2025],
        "root_order": "real_imag_lex_exact@v1",
        "root_index": 3,
    }

    unordered_pairs, unordered_artifacts = _parse(
        r"\text{Root}\left[x^4+1,1\right]")
    assert unordered_pairs["parse_state"] == "TYPED_UNRESOLVED"
    assert unordered_pairs["residuals"][0]["code"] == (
        "UNRESOLVED_SOURCE_ROOT_ORDER")
    assert unordered_artifacts == {}
    braced_unordered_pairs, _ = _parse(
        r"\text{Root}\left[x^{4}+1,1\right]")
    assert braced_unordered_pairs["residuals"][0]["code"] == (
        "UNRESOLVED_SOURCE_ROOT_ORDER")

    undefined_alias, _ = _parse("-d2", aliases=alias_binding)
    assert undefined_alias["parse_state"] == "TYPED_UNRESOLVED"
    assert undefined_alias["residuals"][0]["code"] == "UNDEFINED_FP_ALIAS"

    branch, branch_artifacts = _parse(r"4^{2/3}")
    assert branch["parse_state"] == "PARSED_EXACT"
    assert branch["exact_value"] == {
        "coeffs": [-16, 0, 0, 1],
        "root_order": "real_imag_lex_exact@v1",
        "root_index": 3,
    }
    assert len(branch_artifacts) == 1
    ambiguous_branch, _ = _parse(r"(-1)^{2/3}")
    assert ambiguous_branch["parse_state"] == "TYPED_UNRESOLVED"
    assert ambiguous_branch["residuals"][0]["code"] == (
        "AMBIGUOUS_EXACT_BRANCH")

    unsupported_layout, _ = _parse(r"\left(1\middle|2\right)")
    assert unsupported_layout["parse_state"] == "TYPED_UNRESOLVED"
    assert unsupported_layout["residuals"][0]["code"] == (
        "UNSUPPORTED_SOURCE_TOKEN")
    unresolved_document, unresolved_artifacts, unresolved_value = (
        PRIMARY.parse_source_expression_evaluated(
            r"\left(1\middle|2\right)",
            _span(r"\left(1\middle|2\right)")))
    assert unresolved_document == unsupported_layout
    assert unresolved_artifacts == {}
    assert unresolved_value is None
    malformed_root, _ = _parse(r"\text{Root}\left[x^{},1\right]")
    assert malformed_root["parse_state"] == "TYPED_UNRESOLVED"
    assert malformed_root["residuals"][0]["code"] == (
        "UNSUPPORTED_SOURCE_TOKEN")

    h_negative = PRIMARY.parse_h_coordinate("-1/3", _span("-1/3", "h"))
    assert h_negative["exact_value"] == {
        "numerator": 2,
        "denominator": 3,
        "normalization": "unique_representative_in_[0,1)@v1",
    }
    h_latex_negative = PRIMARY.parse_h_coordinate(
        r"-\frac{1}{3}", _span(r"-\frac{1}{3}", "h"))
    assert h_latex_negative["exact_value"] == h_negative["exact_value"]
    h_latex_positive = PRIMARY.parse_h_coordinate(
        r"\frac{5}{4}", _span(r"\frac{5}{4}", "h"))
    assert h_latex_positive["exact_value"] == {
        "numerator": 1,
        "denominator": 4,
        "normalization": "unique_representative_in_[0,1)@v1",
    }
    h_nonzero_unit = PRIMARY.parse_h_coordinate("1/2", _span("1/2", "h"))
    assert h_nonzero_unit["parse_state"] == "PARSED_EXACT"
    h_unresolved = PRIMARY.parse_h_coordinate("sqrt(2)", _span("sqrt(2)", "h"))
    assert h_unresolved["residuals"][0]["code"] == "NONRATIONAL_H_TOKEN"
    h_zero_denominator = PRIMARY.parse_h_coordinate("1/0", _span("1/0", "h"))
    assert h_zero_denominator["residuals"][0]["code"] == (
        "NONRATIONAL_H_TOKEN")

    bad_span = copy.deepcopy(_span("1"))
    bad_span["sha256"] = "0" * 64
    _must_reject(lambda: PRIMARY.parse_source_expression("1", bad_span))

    print(
        "anyonwiki_sl2_exact_source_parse_primary_test=PASS "
        "closed_recursive_descent_exact_algebraic_serialization_source_root_"
        "translation_branch_proofs_aliases_h_mod_one_and_typed_residuals"
    )


if __name__ == "__main__":
    main()
