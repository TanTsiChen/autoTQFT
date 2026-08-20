#!/usr/bin/env python3
"""Focused exact agreement and fail-closed tests for the Julia/Nemo parser."""

from __future__ import annotations

import ast
import hashlib
import inspect

import sympy

import anyonwiki_sl2_exact_source_parse_independent as INDEPENDENT
import anyonwiki_sl2_exact_source_parse_primary as PRIMARY
import external_record_native_claim_profile as NATIVE


def _span(token: str, label: str) -> dict:
    raw = token.encode("utf-8")
    prefix = (label + "=").encode("utf-8")
    reference = NATIVE.artifact_reference(
        "focused-independent-source-page@v1", prefix + raw + b";end",
        media_type="text/plain")
    return {
        "source_artifact_id": reference["artifact_id"],
        "byte_start": len(prefix),
        "byte_end_exclusive": len(prefix) + len(raw),
        "byte_count": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
    }


def _must_reject(action) -> None:
    try:
        action()
    except INDEPENDENT.AnyonWikiSL2IndependentParseRejected:
        return
    raise AssertionError("malformed independent exact-parse input was accepted")


def main() -> None:
    independent_tree = ast.parse(inspect.getsource(INDEPENDENT))
    imports = {
        alias.name
        for node in ast.walk(independent_tree)
        if isinstance(node, (ast.Import, ast.ImportFrom))
        for alias in node.names
    }
    assert not any("primary" in name for name in imports)
    julia_raw = INDEPENDENT.JULIA_KERNEL.read_text(encoding="utf-8")
    assert "SymPy" not in julia_raw
    assert "anyonwiki_sl2_exact_source_parse_primary" not in julia_raw
    assert "eval(" not in julia_raw

    definition_token = "D_2"
    definition_span = _span(definition_token, "definition")
    phi_exact = {
        "coeffs": [-1, -1, 1],
        "root_order": "real_imag_lex_exact@v1",
        "root_index": 2,
    }
    independent_aliases = {
        "D_2": {
            "object_ordinal": 2,
            "exact_value": phi_exact,
            "definition_reference": definition_span,
        },
    }
    primary_aliases = {
        "D_2": {
            "object_ordinal": 2,
            "value": (sympy.Integer(1) + sympy.sqrt(5)) / 2,
            "definition_reference": definition_span,
        },
    }
    tokens = [
        "-2",
        r"\frac{3}{4}",
        r"\sqrt{2}",
        r"\sqrt{1+\sqrt{2}}",
        r"\frac{2\sin(\pi/7)}{\sqrt{7}}",
        r"-e^{i \pi/3}",
        r"2+\phi",
        "D_2",
        r"\text{Root}\left[x^2-2,2\right]",
        r"\text{Root}\left[x^2+1,1\right]",
        r"e^{\frac{1}{3} (2 i \pi )} \phi",
        (r"(\frac{1}{\sqrt{\frac{3 \sqrt{5}}{2}+\frac{15}{2}}})*"
         r"(e^{-\frac{1}{3} (2 i \pi )})"),
        r"\text{Root}\left[x^4+1,1\right]",
        "-d2",
        r"4^{2/3}",
        r"(-1)^{2/3}",
        r"\left(1\middle|2\right)",
        r"\text{Root}\left[x^{},1\right]",
    ]
    expression_tasks = [
        {
            "token": token,
            "source_span": _span(token, "expression-%d" % ordinal),
            "aliases": independent_aliases,
        }
        for ordinal, token in enumerate(tokens, 1)
    ]
    h_tokens = ["-1/3", r"-\frac{1}{3}", r"\frac{5}{4}", "sqrt(2)"]
    h_tasks = [
        {
            "token": token,
            "source_span": _span(token, "h-%d" % ordinal),
        }
        for ordinal, token in enumerate(h_tokens, 1)
    ]

    expressions, h_coordinates, independent_artifacts = (
        INDEPENDENT.parse_batch(expression_tasks, h_tasks))
    primary_expressions = []
    primary_artifacts: dict[str, bytes] = {}
    for task in expression_tasks:
        expression, artifacts = PRIMARY.parse_source_expression(
            task["token"], task["source_span"], aliases=primary_aliases)
        primary_expressions.append(expression)
        for artifact_id, raw in artifacts.items():
            prior = primary_artifacts.get(artifact_id)
            assert prior is None or prior == raw
            primary_artifacts[artifact_id] = raw
    primary_h = [
        PRIMARY.parse_h_coordinate(task["token"], task["source_span"])
        for task in h_tasks]
    assert expressions == primary_expressions
    assert h_coordinates == primary_h
    assert independent_artifacts == primary_artifacts
    globally_ordered = expressions[tokens.index(
        (r"(\frac{1}{\sqrt{\frac{3 \sqrt{5}}{2}+\frac{15}{2}}})*"
         r"(e^{-\frac{1}{3} (2 i \pi )})"))]
    assert globally_ordered["exact_value"] == {
        "coeffs": [1, 0, 15, 0, 180, 0, 675, 0, 2025],
        "root_order": "real_imag_lex_exact@v1",
        "root_index": 3,
    }

    bad_span = dict(expression_tasks[0]["source_span"])
    bad_span["sha256"] = "0" * 64
    _must_reject(lambda: INDEPENDENT.parse_batch(
        [{"token": "-2", "source_span": bad_span, "aliases": {}}], []))
    _must_reject(lambda: INDEPENDENT.parse_batch(
        [{"token": "D_2", "source_span": _span("D_2", "bad-alias"),
          "aliases": {"D_2": {
              "object_ordinal": 2, "exact_value": {"rat": [1, True]},
              "definition_reference": definition_span}}}], []))
    try:
        INDEPENDENT.parse_batch([], [], julia_bin="", julia_project="")
    except INDEPENDENT.AnyonWikiSL2IndependentParseOperationalUnavailable:
        pass
    else:
        raise AssertionError("missing independent runtime became a verdict")

    print(
        "anyonwiki_sl2_exact_source_parse_independent_test=PASS "
        "distinct_julia_nemo_kernel exact_primary_agreement "
        "typed_unresolved_agreement no_authority")


if __name__ == "__main__":
    main()
