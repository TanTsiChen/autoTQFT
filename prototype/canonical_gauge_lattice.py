"""Independent exact replay of the scalar gauge-character lattice.

For an integer exponent matrix ``M`` with one row per nonzero F/R coordinate,
the complete character lattice is

    L = {ell in Z^rows(M) : ell * M = 0}.

ADR 0023 fixes its public basis to
``autotqft-saturated-row-hnf@v1``.  This module is the Python/SymPy replay
path.  The Julia/Nemo producer lives in ``jl/src/CanonicalGaugeLattice.jl``;
the two paths deliberately use different integer-normal-form engines.
"""

from sympy import ZZ
from sympy.matrices.normalforms import hermite_normal_form
from sympy.polys.matrices import DomainMatrix
from sympy.polys.matrices.normalforms import (
    smith_normal_decomp,
    smith_normal_form,
)


CANONICALIZATION = "autotqft-saturated-row-hnf@v1"


def _integer_matrix(rows, label):
    if not isinstance(rows, list):
        raise ValueError("%s must be an integer row array" % label)
    width = None
    out = []
    for row in rows:
        if not isinstance(row, list):
            raise ValueError("%s must be an integer row array" % label)
        if width is None:
            width = len(row)
        elif len(row) != width:
            raise ValueError("%s is not rectangular" % label)
        converted = []
        for value in row:
            if isinstance(value, bool) or not isinstance(value, int):
                raise ValueError("%s contains a non-integer" % label)
            converted.append(int(value))
        out.append(converted)
    return out, 0 if width is None else width


def _domain_matrix(rows, row_count, column_count):
    return DomainMatrix(
        [[ZZ(value) for value in row] for row in rows],
        (row_count, column_count),
        ZZ,
    )


def canonical_row_hnf(rows, ambient_dimension=None):
    """Return the specified left-pivot row-Hermite basis of a row lattice."""
    rows, width = _integer_matrix(rows, "lattice basis")
    if ambient_dimension is None:
        ambient_dimension = width
    if (
            isinstance(ambient_dimension, bool) or
            not isinstance(ambient_dimension, int) or
            ambient_dimension < 0 or
            (rows and width != ambient_dimension)):
        raise ValueError("invalid row-lattice ambient dimension")
    if not rows:
        return []

    # SymPy exposes a column-Hermite normal form.  Reversing the ambient
    # coordinates and the resulting basis converts its right-pivot convention
    # into ADR 0023's increasing left-pivot row convention.
    from sympy import Matrix

    matrix = Matrix(rows)
    reversed_columns = matrix[:, ::-1]
    column_hnf = hermite_normal_form(reversed_columns.T)
    row_hnf = column_hnf.T[::-1, ::-1]
    return [
        [
            int(row_hnf[row, column])
            for column in range(ambient_dimension)
        ]
        for row in range(row_hnf.rows)
    ]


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
    """Check ``basis * matrix == 0`` without multiplying structural zeros.

    Gauge exponent rows have only a few nonzero entries, and canonical kernel
    rows are commonly sparse as well.  The former implementation scanned the
    complete support axis for every basis-row/column pair.  That is exact but
    becomes the dominant SP2 cost for large scalar coordinate sets.  This
    implementation accumulates the same integer dot products from the exact
    nonzero supports of both operands; it changes neither the accepted lattice
    nor the independent rank, saturation, or HNF checks below.
    """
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


def validate_canonical_saturated_left_kernel(exponent_matrix, basis):
    """Prove that ``basis`` is the canonical complete integer left kernel.

    Containment, rational rank, and saturation together prove equality with
    ``ker_Z(M)``.  Row-Hermite conditions then prove that the serialized basis
    is its unique ADR 0023 normal form.
    """
    matrix, gauge_dimension = _integer_matrix(
        exponent_matrix, "gauge exponent matrix")
    support_size = len(matrix)
    basis, basis_width = _integer_matrix(
        basis, "canonical gauge-character basis")
    if basis and basis_width != support_size:
        raise ValueError("gauge-character basis has the wrong ambient dimension")

    matrix_dm = _domain_matrix(
        matrix, support_size, gauge_dimension)
    expected_rank = support_size - int(matrix_dm.rank())
    if len(basis) != expected_rank:
        raise ValueError("gauge-character basis has the wrong rank")
    if not basis:
        return basis
    if not _is_row_hnf(basis):
        raise ValueError("gauge-character basis is not canonical row-Hermite")

    _validate_sparse_left_annihilation(matrix, basis, gauge_dimension)

    basis_dm = _domain_matrix(
        basis, len(basis), support_size)
    if int(basis_dm.rank()) != expected_rank:
        raise ValueError("gauge-character basis rows are dependent")
    smith = smith_normal_form(basis_dm).to_Matrix()
    if any(abs(int(smith[index, index])) != 1
           for index in range(expected_rank)):
        raise ValueError(
            "gauge-character basis spans a nonsaturated sublattice")
    return basis


def canonicalize_saturated_left_kernel(exponent_matrix, candidate_basis):
    """Canonicalize and validate a supplied complete integer-kernel basis."""
    matrix, _ = _integer_matrix(
        exponent_matrix, "gauge exponent matrix")
    candidate, width = _integer_matrix(
        candidate_basis, "candidate gauge-character basis")
    if candidate and width != len(matrix):
        raise ValueError("candidate kernel basis has the wrong ambient dimension")
    canonical = canonical_row_hnf(
        candidate, ambient_dimension=len(matrix))
    return validate_canonical_saturated_left_kernel(matrix, canonical)


def canonical_saturated_left_kernel(exponent_matrix):
    """Compute ``ker_Z(M)`` by Smith decomposition and return canonical HNF."""
    matrix, gauge_dimension = _integer_matrix(
        exponent_matrix, "gauge exponent matrix")
    support_size = len(matrix)
    matrix_dm = _domain_matrix(
        matrix, support_size, gauge_dimension)
    diagonal, left_transform, _ = smith_normal_decomp(matrix_dm)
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
    return canonicalize_saturated_left_kernel(matrix, candidate)
