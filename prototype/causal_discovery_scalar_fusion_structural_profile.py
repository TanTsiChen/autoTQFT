#!/usr/bin/env python3
"""Source-blind structural cost profile for scalar fusion proposals.

The profile is derived only from a complete multiplicity-free ``spec@v3``
fusion tensor.  It reproduces the coordinate and loop predicates used by the
Julia scalar Pentagon builder, but it never constructs an ideal, launches a
solver, verifies a category, selects a candidate, or changes a scientific
denominator.  A future runner may use these exact integer features to choose
between already qualified lossless proposer implementations.

Every returned field is diagnostic and verdict-inert.  In particular, a small
or large profile is neither evidence for nor against categorifiability.
"""

from __future__ import annotations

from fractions import Fraction
from typing import Any

import jsonschema

import db_schema as DBS


PROFILE_SCHEMA = (
    "source-blind-scalar-fusion-structural-profile@v1-candidate")


class ScalarFusionStructuralProfileRejected(ValueError):
    """The supplied object is outside the exact scalar N-only domain."""


def _matrix_rank(rows: list[list[int]]) -> int:
    """Return exact rational row rank without a numerical dependency."""
    if not rows:
        return 0
    matrix = [[Fraction(value) for value in row] for row in rows]
    row_count = len(matrix)
    column_count = len(matrix[0])
    active = 0
    for column in range(column_count):
        pivot = next(
            (row for row in range(active, row_count)
             if matrix[row][column]),
            None)
        if pivot is None:
            continue
        matrix[active], matrix[pivot] = matrix[pivot], matrix[active]
        scale = matrix[active][column]
        matrix[active] = [value / scale for value in matrix[active]]
        for row in range(row_count):
            if row == active or not matrix[row][column]:
                continue
            coefficient = matrix[row][column]
            matrix[row] = [
                left - coefficient * right
                for left, right in zip(matrix[row], matrix[active])]
        active += 1
        if active == row_count:
            break
    return active


def _f_is_structurally_nonzero(
        nonzero_n: set[tuple[str, str, str]], unit: str,
        a: str, b: str, c: str, d: str, e: str, f: str) -> bool:
    if not (
            (a, b, e) in nonzero_n and
            (e, c, d) in nonzero_n and
            (b, c, f) in nonzero_n and
            (a, f, d) in nonzero_n):
        return False
    if a == unit:
        return e == b and f == d
    if b == unit:
        return e == a and f == c
    if c == unit:
        return e == d and f == b
    return True


def profile_spec(document: dict[str, Any]) -> dict[str, Any]:
    """Derive exact, claim-neutral structural integers from one N-only spec."""
    try:
        DBS.validate_spec_v3(document)
        labels = document["labels"]
        unit = document["unit"]
        rows = document["N"]
    except (
            KeyError, TypeError, ValueError,
            jsonschema.ValidationError) as exc:
        raise ScalarFusionStructuralProfileRejected(
            "structural profile input is not spec@v3") from exc
    if (
            document.get("indexing") != "scalar@v1" or
            document.get("multiplicity_free") is not True or
            document.get("F") != {} or document.get("R") != {} or
            document.get("unrecognised") != [] or
            type(labels) is not list or not labels or
            any(type(label) is not str or not label for label in labels) or
            len(set(labels)) != len(labels) or unit not in labels):
        raise ScalarFusionStructuralProfileRejected(
            "structural profile requires a complete scalar N-only input")
    nonzero_n: set[tuple[str, str, str]] = set()
    for row in rows:
        if (
                type(row) is not list or len(row) != 4 or
                type(row[0]) is not str or type(row[1]) is not str or
                type(row[2]) is not str or type(row[3]) is not int or
                isinstance(row[3], bool) or row[3] != 1):
            raise ScalarFusionStructuralProfileRejected(
                "structural profile requires multiplicity-free N rows")
        key = (row[0], row[1], row[2])
        if key in nonzero_n:
            raise ScalarFusionStructuralProfileRejected(
                "structural profile input repeats an N coordinate")
        nonzero_n.add(key)

    nonunit = [label for label in labels if label != unit]
    fusion_keys = [
        (a, b, c, d, e, f)
        for a in nonunit for b in nonunit for c in nonunit
        for d in labels for e in labels for f in labels
        if (
            (a, b, e) in nonzero_n and
            (e, c, d) in nonzero_n and
            (b, c, f) in nonzero_n and
            (a, f, d) in nonzero_n)
    ]

    gauge_vertices = [
        (a, b, c)
        for a in nonunit for b in nonunit for c in labels
        if (a, b, c) in nonzero_n
    ]
    vertex_index = {
        vertex: ordinal for ordinal, vertex in enumerate(gauge_vertices)}
    gauge_rows = []
    for a, b, c, d, e, f in fusion_keys:
        row = [0] * len(gauge_vertices)
        for vertex, sign in (
                ((a, b, e), 1), ((e, c, d), 1),
                ((b, c, f), -1), ((a, f, d), -1)):
            if (
                    vertex[0] != unit and vertex[1] != unit and
                    vertex in vertex_index):
                row[vertex_index[vertex]] += sign
        gauge_rows.append(row)

    raw_rows = 0
    rhs_terms = 0
    for a in labels:
        for b in labels:
            fusion_outputs = [
                f for f in labels if (a, b, f) in nonzero_n]
            for c in labels:
                for d in labels:
                    right_outputs = [
                        l for l in labels if (c, d, l) in nonzero_n]
                    for e in labels:
                        left_inputs = [
                            g for g in labels if (g, d, e) in nonzero_n]
                        middle_inputs = [
                            k for k in labels if (a, k, e) in nonzero_n]
                        raw_rows += (
                            len(fusion_outputs) * len(left_inputs) *
                            len(middle_inputs) * len(right_outputs))
                        for f in fusion_outputs:
                            for g in left_inputs:
                                for k in middle_inputs:
                                    for l in right_outputs:
                                        for h in labels:
                                            if (
                                                _f_is_structurally_nonzero(
                                                    nonzero_n, unit,
                                                    a, b, c, g, f, h) and
                                                _f_is_structurally_nonzero(
                                                    nonzero_n, unit,
                                                    a, h, d, e, g, k) and
                                                _f_is_structurally_nonzero(
                                                    nonzero_n, unit,
                                                    b, c, d, k, h, l)
                                            ):
                                                rhs_terms += 1

    return {
        "schema": PROFILE_SCHEMA,
        "categorical_rank": len(labels),
        "nonzero_n_coordinate_count": len(nonzero_n),
        "fusion_coordinate_count": len(fusion_keys),
        "gauge_character_vertex_count": len(gauge_vertices),
        "gauge_character_rank": _matrix_rank(gauge_rows),
        "pentagon_raw_row_count": raw_rows,
        "pentagon_structurally_nonzero_rhs_term_count": rhs_terms,
        "operational_routing_input_only": True,
        "solver_executed": False,
        "verifier_executed": False,
        "candidate_search_completeness_authority": False,
        "categorifiability_authority": False,
        "category_validity_authority": False,
        "category_equivalence_authority": False,
        "admission_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
