"""Exact validation of a canonical saturated integer left kernel.

This module validates the lattice certificate emitted by the pinned Julia
identity computation.  It deliberately does not construct or canonicalize a
kernel; generation remains a backend responsibility.
"""

from sympy import ZZ, factorint
from sympy.polys.matrices import DomainMatrix


CANONICALIZATION = "autotqft-saturated-row-hnf@v1"


def _integer_matrix(rows, label):
    if not isinstance(rows, list):
        raise ValueError(f"{label} must be an integer row array")
    width = None
    out = []
    for row in rows:
        if not isinstance(row, list):
            raise ValueError(f"{label} must be an integer row array")
        if width is None:
            width = len(row)
        elif len(row) != width:
            raise ValueError(f"{label} is not rectangular")
        converted = []
        for value in row:
            if isinstance(value, bool) or not isinstance(value, int):
                raise ValueError(f"{label} contains a non-integer")
            converted.append(int(value))
        out.append(converted)
    return out, 0 if width is None else width


def _domain_matrix(rows, row_count, column_count):
    return DomainMatrix(
        [[ZZ(value) for value in row] for row in rows],
        (row_count, column_count),
        ZZ,
    )


def _is_row_hnf(basis):
    previous_pivot = -1
    for row_index, row in enumerate(basis):
        nonzero = [
            column for column, value in enumerate(row)
            if value != 0
        ]
        if not nonzero:
            return False
        pivot = nonzero[0]
        pivot_value = row[pivot]
        if pivot <= previous_pivot or pivot_value <= 0:
            return False
        if any(
                basis[lower][pivot] != 0
                for lower in range(row_index + 1, len(basis))):
            return False
        if any(
                not 0 <= basis[upper][pivot] < pivot_value
                for upper in range(row_index)):
            return False
        previous_pivot = pivot
    return True


def _validate_sparse_left_annihilation(matrix, basis, gauge_dimension):
    row_supports = [
        tuple(
            (column, value)
            for column, value in enumerate(matrix_row)
            if value != 0)
        for matrix_row in matrix
    ]
    for basis_row in basis:
        accumulated = [0] * gauge_dimension
        for source_index, coefficient in enumerate(basis_row):
            if coefficient == 0:
                continue
            for column, exponent in row_supports[source_index]:
                accumulated[column] += coefficient * exponent
        if any(accumulated):
            raise ValueError(
                "gauge-character basis does not annihilate the exponent matrix")


def _rank_mod_prime(rows, prime):
    pivots = {}
    for source in rows:
        row = {
            column: value % prime
            for column, value in enumerate(source)
            if value % prime
        }
        for pivot_column in sorted(pivots):
            coefficient = row.get(pivot_column, 0)
            if coefficient == 0:
                continue
            pivot = pivots[pivot_column]
            for column, value in pivot.items():
                changed = (row.get(column, 0) - coefficient * value) % prime
                if changed:
                    row[column] = changed
                else:
                    row.pop(column, None)
        if not row:
            continue
        pivot_column = min(row)
        inverse = pow(row[pivot_column], -1, prime)
        pivots[pivot_column] = {
            column: value * inverse % prime
            for column, value in row.items()
        }
    return len(pivots)


def _validate_saturated_row_lattice(basis):
    rank = len(basis)
    candidate_primes = set()
    for row in basis:
        pivot = next(value for value in row if value != 0)
        candidate_primes.update(factorint(abs(pivot)))
    for prime in sorted(candidate_primes):
        if _rank_mod_prime(basis, int(prime)) != rank:
            raise ValueError(
                "gauge-character basis spans a nonsaturated sublattice")


def validate_canonical_saturated_left_kernel(exponent_matrix, basis):
    """Validate the complete saturated row-HNF basis of ``ker_Z(M)``."""
    matrix, gauge_dimension = _integer_matrix(
        exponent_matrix, "gauge exponent matrix")
    support_size = len(matrix)
    basis, basis_width = _integer_matrix(
        basis, "canonical gauge-character basis")
    if basis and basis_width != support_size:
        raise ValueError("gauge-character basis has the wrong ambient dimension")

    matrix_dm = _domain_matrix(matrix, support_size, gauge_dimension)
    expected_rank = support_size - int(matrix_dm.rank())
    if len(basis) != expected_rank:
        raise ValueError("gauge-character basis has the wrong rank")
    if not basis:
        return basis
    if not _is_row_hnf(basis):
        raise ValueError("gauge-character basis is not canonical row-Hermite")

    _validate_sparse_left_annihilation(matrix, basis, gauge_dimension)
    _validate_saturated_row_lattice(basis)
    return basis
