#!/usr/bin/env python3
"""Focused exact feasibility controls for braided TY over E3=(Z/2)^3."""

from collections import Counter
import contextlib
import io
import os
from pathlib import Path
import tempfile
from unittest.mock import patch

import sympy

from autotqft.search import execution as EXECUTION
from autotqft.evidence import exact_json as CI
from autotqft.evidence import category as EVIDENCE, category_record as RECORD
from autotqft.identity import complete_scalar as IDENTITY
from autotqft.verification import scalar_spec as SPEC
from autotqft.backends import exact_algebraic as ALGEBRAIC
from . import braided_ty as TY
from autotqft.completion import tambara_yamagami as MATH


def _rank_mod2(matrix):
    rows = [sum(value << column for column, value in enumerate(row))
            for row in matrix]
    rank = 0
    for column in range(3):
        pivot = next(
            (index for index in range(rank, 3)
             if (rows[index] >> column) & 1), None)
        if pivot is None:
            continue
        rows[rank], rows[pivot] = rows[pivot], rows[rank]
        for index in range(3):
            if index != rank and (rows[index] >> column) & 1:
                rows[index] ^= rows[rank]
        rank += 1
    return rank


def _gl3():
    result = []
    for value in range(1 << 9):
        bits = [int(bit) for bit in format(value, "09b")]
        matrix = [bits[start:start + 3] for start in range(0, 9, 3)]
        if _rank_mod2(matrix) == 3:
            result.append(matrix)
    assert len(result) == 168
    return tuple(result)


def _matrix_vector(matrix, vector):
    return tuple(
        sum(matrix[row][column] * vector[column] for column in range(3)) % 2
        for row in range(3))


def _chi(matrix, left, right):
    return sum(
        left[row] * matrix[row][column] * right[column]
        for row in range(3) for column in range(3)) % 2


def _quadratic_exponent(point, vector):
    matrix = point["matrix"]
    generator_exponents = [
        2 * matrix[index][index] +
        (4 if point["generator_delta_signs"][index] == -1 else 0)
        for index in range(3)]
    return (
        sum(vector[index] * generator_exponents[index]
            for index in range(3)) +
        4 * sum(
            vector[left] * vector[right] * matrix[left][right]
            for left in range(3) for right in range(left + 1, 3))) % 8


def _point_key(point):
    return (
        point["matrix_code"], point["tau_sign"],
        tuple(point["generator_delta_signs"]), point["epsilon_sign"])


def _pullback_key(point, automorphism):
    generators = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
    images = tuple(
        _matrix_vector(automorphism, generator) for generator in generators)
    matrix = [
        [_chi(point["matrix"], images[row], images[column])
         for column in range(3)]
        for row in range(3)]
    deltas = []
    for index, image in enumerate(images):
        residual = (
            _quadratic_exponent(point, image) - 2 * matrix[index][index]) % 8
        assert residual in (0, 4)
        deltas.append(1 if residual == 0 else -1)
    return (
        "".join(str(value) for row in matrix for value in row),
        point["tau_sign"], tuple(deltas), point["epsilon_sign"])


def _exercise_exact_values():
    for exponent in range(16):
        value = sympy.expand_complex(
            sympy.cos(sympy.pi * exponent / 8) +
            sympy.I * sympy.sin(sympy.pi * exponent / 8))
        assert MATH._root_of_unity(exponent, 16) == ALGEBRAIC.serialize(value)
    for sign in (-1, 1):
        value = sign / sympy.sqrt(8)
        assert MATH._inverse_sqrt_value(8, sign_bit=0, tau_sign=sign) == (
            ALGEBRAIC.serialize(value))


def _exercise_denominator_and_action():
    stratum = TY.E3.stratum_document()
    body = stratum["body"]
    assert body["parameter_count"] == 896
    assert body["symmetric_nondegenerate_bicharacter_count"] == 28
    assert body["generator_delta_tuple_count"] == 8
    points = body["parameter_points"]
    assert [point["ordinal"] for point in points] == list(range(1, 897))
    ordinal_by_key = {_point_key(point): point["ordinal"] for point in points}
    assert len(ordinal_by_key) == 896

    actions = _gl3()
    images_by_ordinal = {}
    for point in points:
        images = {
            ordinal_by_key[_pullback_key(point, action)] for action in actions}
        images_by_ordinal[point["ordinal"]] = frozenset(images)
    pending = set(range(1, 897))
    orbits = []
    while pending:
        representative = min(pending)
        orbit = images_by_ordinal[representative]
        assert representative in orbit
        assert all(images_by_ordinal[ordinal] == orbit for ordinal in orbit)
        assert orbit <= pending
        pending -= orbit
        orbits.append(tuple(sorted(orbit)))
    assert len(orbits) == 16
    assert Counter(map(len, orbits)) == {28: 8, 84: 8}
    with patch.object(TY.E3, "construct", side_effect=AssertionError("orbit query constructs")):
        view = TY.E3.parameter_orbits()
    assert view["source_parameter_count"] == 896 and view["automorphism_count"] == 168
    assert [tuple(row["member_point_ordinals"]) for row in view["orbits"]] == orbits
    assert not view["category_validity_established"] and not view["sp2_identity_partition_computed"]
    with patch.object(TY.E3, "stratum_document", side_effect=AssertionError("parameter enumeration reads description")):
        parameters = TY.E3.all_parameters()
    assert len(parameters) == len(points)
    for parameter, point in zip(parameters, points, strict=True):
        assert parameter["body"]["point_ordinal"] == point["ordinal"]
        assert _point_key(parameter["body"]) == _point_key(point)
    parameters[0]["body"]["matrix"][0][0] = 9
    assert TY.E3.stratum_document() == stratum
    assert parameters[1]["body"]["matrix"][0][0] in (0, 1)
    view["orbits"][0]["member_point_ordinals"].clear()
    assert TY.E3.parameter_orbits()["orbits"][0]["member_point_ordinals"]
    return stratum


def _fixed_parameter():
    return TY.E3.build_parameter(
        [[1, 0, 0], [0, 1, 0], [0, 0, 1]],
        1, [1, 1, 1], 1)


def _exercise_complete_construction():
    parameter = _fixed_parameter()
    construction = TY.E3.construct(parameter)
    spec = construction["body"]["spec"]
    SPEC.validate_complete(spec)
    assert (len(spec["N"]), len(spec["F"]), len(spec["R"])) == (
        88, 722, 71)
    checks = construction["body"]["structural_checks"]
    assert checks["fusion_associativity_checks"] == 729
    assert checks["left_bicharacter_checks"] == 512
    assert checks["right_bicharacter_checks"] == 512
    assert checks["nonzero_character_rows_checked"] == 7
    assert checks["quadratic_refinement_checks"] == 64
    assert checks["reduced_hexagon_checks"] == 128
    assert checks["quadratic_gauss_sum_magnitude_squared"] == 8
    assert checks["sigma3_root_modulus"] == 16
    assert checks["solver_invoked"] is False
    return parameter




def _exercise_real_complete_category(parameter):
    if not (
            os.environ.get("JULIA_BIN") and
            os.environ.get("JULIA_VERIFY_PROJECT")):
        return "real-gate-unavailable"
    with tempfile.TemporaryDirectory(
            prefix="autotqft-braided-ty-e3-real-") as temporary:
        root = Path(temporary)
        source = root / "parameter.json"
        source.write_bytes(CI.source_bytes(parameter))
        output = root / "verified-category"
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            status = EXECUTION.main([str(source), str(output)])
        summary = CI.loads_exact_json(stdout.getvalue())
        assert status == 0 and summary["verification_outcome"] == "PROVED", summary
        assert not summary["category_identity_computed"]
        original = {p.name: p.read_bytes() for p in output.iterdir()}
        with patch("subprocess.Popen", side_effect=AssertionError("read reexecuted algebra")):
            reopened = RECORD.reopen(output / RECORD.FILE)
            retained = EVIDENCE.read(output)
        assert reopened.raw == retained["record"].raw
        assert reopened.scope == "NFR" and reopened.outcome == "PROVED"
        spec = CI.loads_source_json(reopened.input_bytes)
        assert (len(spec["N"]), len(spec["F"]), len(spec["R"])) == (88, 722, 71)
        with patch.object(EXECUTION.VERIFICATION, "verify_record",
                          side_effect=AssertionError("identity repeated verification")):
            identity = IDENTITY.compute_complete_scalar_braided_identity_kernel(reopened.input_bytes)
        assert identity["semantic_subject"]
        assert original == {p.name: p.read_bytes() for p in output.iterdir()}

    return "complete-verified-sp2-retained-reopened"


def main():
    _exercise_exact_values()
    _exercise_denominator_and_action()
    parameter = _exercise_complete_construction()
    real_status = _exercise_real_complete_category(parameter)
    print(
        "autotqft.search.braided_ty_e3_test: exact 896-point denominator, "
        "GL(3,2) 16-orbit action, complete 88/722/71 N/F/R, independent "
        "sqrt(8)/zeta16 values, and %s passed" % real_status)


if __name__ == "__main__":
    main()
