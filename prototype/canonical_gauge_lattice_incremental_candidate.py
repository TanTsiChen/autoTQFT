"""Incremental exact candidate for the saturated integer left kernel.

The released Python replay in :mod:`canonical_gauge_lattice` asks SymPy for a
full Smith decomposition.  SymPy recursively constructs and multiplies a new
square left-transform at every pivot.  For the tall gauge exponent matrices
used by C7 this repeats dense work on an already large ambient row space.

This candidate performs the same kind of unimodular row and column reduction
in place while maintaining one left transform.  The zero rows of the reduced
matrix are therefore a complete saturated integer left-kernel basis.  The
candidate then delegates canonical row-Hermite normalization and the complete
rank, annihilation, saturation, and HNF checks to the existing implementation.

The optional observer is operational only.  It receives immutable-by-contract
integer counters, its return value is ignored, and every ``Exception`` is
swallowed.  No observer value enters the mathematical result.  This module is
an unactivated performance/observability candidate; callers must independently
qualify it before using it in a scientific execution closure.
"""

from __future__ import annotations

import canonical_gauge_lattice as BASE


class IncrementalGaugeKernelRejected(ValueError):
    """The candidate received an invalid matrix or violated its invariant."""


def _observe(observer, phase, state, *, completed, total):
    if observer is None:
        return
    try:
        observer(
            phase,
            state,
            completed=completed,
            total=total,
        )
    except Exception:
        return


def _extended_gcd(left, right):
    """Return ``x, y, g`` with ``x*left + y*right == g == gcd``."""
    old_remainder, remainder = abs(left), abs(right)
    old_left, current_left = 1, 0
    old_right, current_right = 0, 1
    while remainder:
        quotient = old_remainder // remainder
        old_remainder, remainder = (
            remainder,
            old_remainder - quotient * remainder,
        )
        old_left, current_left = (
            current_left,
            old_left - quotient * current_left,
        )
        old_right, current_right = (
            current_right,
            old_right - quotient * current_right,
        )
    return (
        old_left if left >= 0 else -old_left,
        old_right if right >= 0 else -old_right,
        old_remainder,
    )


def _reduce_with_left_transform(matrix, observer):
    """Diagonalize ``matrix`` and return its exact left-kernel transform rows.

    Only the left transform is retained because right/column operations do not
    alter the left kernel.  Every two-row or two-column update has determinant
    ``+/-1``; hence the final zero-row transform is an integral saturated basis
    of the complete left kernel, even though diagonal divisibility is not
    normalized into Smith invariant-factor order.
    """
    row_count = len(matrix)
    column_count = 0 if not matrix else len(matrix[0])
    transform = [
        [1 if row == column else 0 for column in range(row_count)]
        for row in range(row_count)
    ]
    pivot_upper_bound = min(row_count, column_count)
    pivot = 0

    def add_rows(first, second, a, b, c, d):
        first_matrix = matrix[first]
        second_matrix = matrix[second]
        first_transform = transform[first]
        second_transform = transform[second]
        matrix[first] = [
            a * left + b * right
            for left, right in zip(first_matrix, second_matrix)
        ]
        matrix[second] = [
            c * left + d * right
            for left, right in zip(first_matrix, second_matrix)
        ]
        transform[first] = [
            a * left + b * right
            for left, right in zip(first_transform, second_transform)
        ]
        transform[second] = [
            c * left + d * right
            for left, right in zip(first_transform, second_transform)
        ]

    def add_columns(first, second, a, b, c, d):
        for row in matrix:
            left = row[first]
            right = row[second]
            row[first] = a * left + b * right
            row[second] = c * left + d * right

    _observe(
        observer,
        "UNIMODULAR_DIAGONALIZATION",
        "STARTED",
        completed=0,
        total=pivot_upper_bound,
    )
    while pivot < pivot_upper_bound:
        selected = None
        for row in range(pivot, row_count):
            for column in range(pivot, column_count):
                if matrix[row][column] != 0:
                    selected = (row, column)
                    break
            if selected is not None:
                break
        if selected is None:
            break

        _observe(
            observer,
            "DIAGONAL_PIVOT",
            "STARTED",
            completed=pivot,
            total=pivot_upper_bound,
        )
        selected_row, selected_column = selected
        if selected_row != pivot:
            matrix[pivot], matrix[selected_row] = (
                matrix[selected_row], matrix[pivot])
            transform[pivot], transform[selected_row] = (
                transform[selected_row], transform[pivot])
        if selected_column != pivot:
            for row in matrix:
                row[pivot], row[selected_column] = (
                    row[selected_column], row[pivot])

        while (
                any(matrix[row][pivot] != 0
                    for row in range(pivot + 1, row_count)) or
                any(matrix[pivot][column] != 0
                    for column in range(pivot + 1, column_count))):
            pivot_value = matrix[pivot][pivot]
            for row in range(pivot + 1, row_count):
                value = matrix[row][pivot]
                if value == 0:
                    continue
                quotient, remainder = divmod(value, pivot_value)
                if remainder == 0:
                    add_rows(pivot, row, 1, 0, -quotient, 1)
                else:
                    left, right, divisor = _extended_gcd(
                        pivot_value, value)
                    add_rows(
                        pivot,
                        row,
                        left,
                        right,
                        value // divisor,
                        -pivot_value // divisor,
                    )
                    pivot_value = divisor

            pivot_value = matrix[pivot][pivot]
            for column in range(pivot + 1, column_count):
                value = matrix[pivot][column]
                if value == 0:
                    continue
                quotient, remainder = divmod(value, pivot_value)
                if remainder == 0:
                    add_columns(pivot, column, 1, 0, -quotient, 1)
                else:
                    left, right, divisor = _extended_gcd(
                        pivot_value, value)
                    add_columns(
                        pivot,
                        column,
                        left,
                        right,
                        value // divisor,
                        -pivot_value // divisor,
                    )
                    pivot_value = divisor

        if matrix[pivot][pivot] < 0:
            matrix[pivot] = [-value for value in matrix[pivot]]
            transform[pivot] = [-value for value in transform[pivot]]
        pivot += 1
        _observe(
            observer,
            "DIAGONAL_PIVOT",
            "RETURNED",
            completed=pivot,
            total=pivot_upper_bound,
        )

    _observe(
        observer,
        "UNIMODULAR_DIAGONALIZATION",
        "RETURNED",
        completed=pivot,
        total=pivot_upper_bound,
    )
    return transform[pivot:]


def canonical_saturated_left_kernel(exponent_matrix, *, observer=None):
    """Return the existing canonical exact kernel with incremental reduction."""
    try:
        matrix, _gauge_dimension = BASE._integer_matrix(
            exponent_matrix, "gauge exponent matrix")
    except ValueError as exc:
        raise IncrementalGaugeKernelRejected(str(exc)) from exc
    row_count = len(matrix)

    candidate = _reduce_with_left_transform(matrix, observer)
    _observe(
        observer,
        "CANONICAL_ROW_HNF",
        "STARTED",
        completed=0,
        total=1,
    )
    canonical = BASE.canonical_row_hnf(
        candidate, ambient_dimension=row_count)
    _observe(
        observer,
        "CANONICAL_ROW_HNF",
        "RETURNED",
        completed=1,
        total=1,
    )
    _observe(
        observer,
        "COMPLETE_KERNEL_VALIDATION",
        "STARTED",
        completed=0,
        total=1,
    )
    try:
        validated = BASE.validate_canonical_saturated_left_kernel(
            exponent_matrix, canonical)
    except ValueError as exc:
        raise IncrementalGaugeKernelRejected(str(exc)) from exc
    _observe(
        observer,
        "COMPLETE_KERNEL_VALIDATION",
        "RETURNED",
        completed=1,
        total=1,
    )
    return validated
