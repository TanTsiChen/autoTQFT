#!/usr/bin/env python3
"""Cheap exact differential for the incremental gauge-kernel candidate."""

from __future__ import annotations

import itertools
import random

from sympy import ZZ
from sympy.polys.matrices import DomainMatrix
from sympy.polys.matrices.normalforms import smith_normal_decomp

import canonical_gauge_lattice as BASE
import canonical_gauge_lattice_incremental_candidate as CANDIDATE


def prior_smith_kernel(exponent_matrix):
    """Reproduce the displaced backend solely as an independent test oracle."""
    matrix, gauge_dimension = BASE._integer_matrix(
        exponent_matrix, "gauge exponent matrix")
    support_size = len(matrix)
    matrix_dm = DomainMatrix(
        [[ZZ(value) for value in row] for row in matrix],
        (support_size, gauge_dimension),
        ZZ,
    )
    diagonal, left_transform, _right_transform = smith_normal_decomp(
        matrix_dm)
    diagonal = diagonal.to_Matrix()
    kernel_start = sum(
        diagonal[index, index] != 0
        for index in range(min(support_size, gauge_dimension)))
    transform = left_transform.to_Matrix()
    candidate = [
        [
            int(transform[row, column])
            for column in range(support_size)
        ]
        for row in range(kernel_start, support_size)
    ]
    return BASE.canonicalize_saturated_left_kernel(matrix, candidate)


def _compare(matrix):
    expected = prior_smith_kernel(matrix)
    observed = CANDIDATE.canonical_saturated_left_kernel(matrix)
    assert observed == expected
    assert BASE.validate_canonical_saturated_left_kernel(
        matrix, observed) == expected


def _exhaustive_small_differential():
    for rows, columns in ((1, 1), (1, 2), (2, 1), (2, 2), (3, 2)):
        for entries in itertools.product((-1, 0, 1), repeat=rows * columns):
            matrix = [
                list(entries[row * columns:(row + 1) * columns])
                for row in range(rows)
            ]
            _compare(matrix)


def _deterministic_rectangular_differential():
    controls = [
        [],
        [[]],
        [[], []],
        [[0]],
        [[2]],
        [[2, 4], [1, 2]],
        [[1, 1], [1, -1], [2, 0]],
        [[2, 0], [0, 2], [1, 1]],
        [[1, 2, 3], [2, 4, 6], [0, 1, 1], [1, 0, 1]],
    ]
    generator = random.Random(20260825)
    for rows in range(1, 9):
        for columns in range(1, 6):
            for _case in range(12):
                controls.append([
                    [generator.randrange(-3, 4) for _column in range(columns)]
                    for _row in range(rows)
                ])
    for matrix in controls:
        _compare(matrix)


def _sparse_tall_differential():
    generator = random.Random(1733)
    matrix = []
    for _row in range(96):
        row = [0] * 11
        for column in generator.sample(range(11), 4):
            row[column] = generator.choice((-1, 1))
        matrix.append(row)
    _compare(matrix)


def _observer_contract():
    matrix = [
        [1, 0, -1],
        [0, 1, -1],
        [1, -1, 0],
        [2, -1, -1],
    ]
    events = []

    def observer(phase, state, *, completed, total):
        events.append((phase, state, completed, total))
        return {"forged": "result"}

    expected = prior_smith_kernel(matrix)
    assert CANDIDATE.canonical_saturated_left_kernel(
        matrix, observer=observer) == expected
    assert events[0] == (
        "UNIMODULAR_DIAGONALIZATION", "STARTED", 0, 3)
    pivot_events = [
        event for event in events
        if event[0] == "DIAGONAL_PIVOT" and
        event[1] == "RETURNED"
    ]
    assert pivot_events
    assert [event[2] for event in pivot_events] == sorted(
        event[2] for event in pivot_events)
    assert any(
        event[0] == "UNIMODULAR_DIAGONALIZATION" and
        event[1] == "RETURNED"
        for event in events)
    assert events[-1] == (
        "COMPLETE_KERNEL_VALIDATION", "RETURNED", 1, 1)

    calls = 0

    def broken_observer(*_arguments, **_keywords):
        nonlocal calls
        calls += 1
        raise RuntimeError("operational observer failure")

    assert CANDIDATE.canonical_saturated_left_kernel(
        matrix, observer=broken_observer) == expected
    assert calls > 0


def _invalid_inputs():
    invalid = (
        None,
        [1, 2],
        [[1], [1, 2]],
        [[True]],
        [[1.0]],
    )
    for matrix in invalid:
        try:
            CANDIDATE.canonical_saturated_left_kernel(matrix)
        except CANDIDATE.IncrementalGaugeKernelRejected:
            pass
        else:
            raise AssertionError("incremental candidate accepted invalid input")


def main():
    _exhaustive_small_differential()
    _deterministic_rectangular_differential()
    _sparse_tall_differential()
    _observer_contract()
    _invalid_inputs()
    print("canonical gauge lattice incremental candidate: PASS")


if __name__ == "__main__":
    main()
