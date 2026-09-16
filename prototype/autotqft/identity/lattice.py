"""Exact scalar gauge-character lattices in canonical saturated row-HNF.

Integer unit elimination or FLINT supplies an untrusted kernel candidate. The Python/SymPy
certificate checker proves complete rank, annihilation, saturation and row-HNF
without repeating that constructor. Shared arithmetic libraries alone are not
independent evidence; the complete C7 replay reconstructs its own inputs.
"""

from time import perf_counter
from math import gcd

from sympy import ZZ, factorint
from sympy.matrices.normalforms import hermite_normal_form
from sympy.polys.matrices import DomainMatrix


CANONICALIZATION = "autotqft-saturated-row-hnf@v1"


def integer_matrix(rows, label):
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
            if type(value) is not int:
                if isinstance(value, bool) or not isinstance(value, int):
                    raise ValueError(f"{label} contains a non-integer")
                value = int(value)
            converted.append(value)
        out.append(converted)
    return out, 0 if width is None else width


def _domain_matrix(rows, row_count, column_count):
    return DomainMatrix(
        [[ZZ(value) for value in row] for row in rows],
        (row_count, column_count),
        ZZ,
    )


def _is_row_hnf(basis):
    # Increasing first nonzero columns already imply zeros below every pivot.
    # At a new pivot, omitted upper entries are zero and meet its residue
    # bound; check only the previously observed nonzero entries in that column.
    upper = {}
    previous_pivot = -1
    for row in basis:
        nonzero = [(column, value) for column, value in enumerate(row) if value != 0]
        if not nonzero:
            return False
        pivot, pivot_value = nonzero[0]
        if pivot <= previous_pivot or pivot_value <= 0:
            return False
        if any(not 0 <= value < pivot_value for value in upper.pop(pivot, ())):
            return False
        for column, value in nonzero[1:]:
            upper.setdefault(column, []).append(value)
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
    # A row lattice is saturated iff its maximal minors have gcd one. The
    # triangular HNF pivot minor is nonzero, so every possible prime divisor
    # occurs in a pivot. Full rank at each such prime proves the gcd is one.
    candidate_primes = set()
    unit_columns, remaining = set(), []
    for row in basis:
        column, pivot = next((i, value) for i, value in enumerate(row) if value)
        if pivot == 1:
            unit_columns.add(column)
        else:
            remaining.append(row)
            candidate_primes.update(factorint(abs(pivot)))
    if not candidate_primes:
        return
    # HNF makes a unit pivot column zero on every other row. Unimodular
    # column subtraction clears its row without changing those rows, so
    # deleting that direct Z summand preserves saturation exactly.
    basis = [[value for column, value in enumerate(row) if column not in unit_columns]
             for row in remaining]
    rank = len(basis)
    for prime in sorted(candidate_primes):
        if _rank_mod_prime(basis, int(prime)) != rank:
            raise ValueError(
                "gauge-character basis spans a nonsaturated sublattice")


def validate_canonical_saturated_left_kernel(exponent_matrix, basis):
    """Validate the complete saturated row-HNF basis of ``ker_Z(M)``."""
    matrix, gauge_dimension = integer_matrix(
        exponent_matrix, "gauge exponent matrix")
    support_size = len(matrix)
    basis, basis_width = integer_matrix(
        basis, "canonical gauge-character basis")
    if basis and basis_width != support_size:
        raise ValueError("gauge-character basis has the wrong ambient dimension")

    if basis and not _is_row_hnf(basis):
        raise ValueError("gauge-character basis is not canonical row-Hermite")
    _validate_sparse_left_annihilation(matrix, basis, gauge_dimension)

    # HNF proves the supplied r rows independent and B*M=0 gives
    # rank_Q(M) <= m-r. Reduction modulo a prime gives a lower bound. Equality
    # closes the exact rank proof, not a probabilistic estimate. A bad prime
    # or incomplete basis still goes through the full rational calculation.
    if _rank_mod_prime(matrix, 65521) != support_size - len(basis):
        matrix_dm = _domain_matrix(matrix, support_size, gauge_dimension)
        expected_rank = support_size - len(
            matrix_dm.to_sparse().rref(method="GJ")[1])
        if len(basis) != expected_rank:
            raise ValueError("gauge-character basis has the wrong rank")
    _validate_saturated_row_lattice(basis)
    return basis


def canonical_row_hnf(rows, ambient_dimension=None):
    """Return the specified left-pivot row-Hermite basis of a row lattice."""
    rows, width = integer_matrix(rows, "lattice basis")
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

    # SymPy exposes a column-Hermite normal form. Reversing the ambient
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


def canonicalize_saturated_left_kernel(exponent_matrix, candidate_basis):
    """Canonicalize and validate a supplied complete integer-kernel basis."""
    matrix, _ = integer_matrix(
        exponent_matrix, "gauge exponent matrix")
    candidate, width = integer_matrix(
        candidate_basis, "candidate gauge-character basis")
    if candidate and width != len(matrix):
        raise ValueError("candidate kernel basis has the wrong ambient dimension")
    canonical = canonical_row_hnf(
        candidate, ambient_dimension=len(matrix))
    return validate_canonical_saturated_left_kernel(matrix, canonical)


def _observe(observer, phase, state, rows, columns, elapsed_seconds=None):
    if observer is not None:
        try:
            observer(phase, state, rows=rows, columns=columns,
                     elapsed_seconds=elapsed_seconds)
        except Exception:
            pass


def _unit_pivot_kernel(matrix, *, observer=None):
    """Solve M^t u=0 integrally while a unit pivot exists.

    Dividing a whole equation by its nonzero integer content preserves its
    integer solutions. A unit pivot then eliminates exactly one variable,
    without denominators or congruence loss. Rightmost pivots express dependent
    variables only in earlier free variables, giving row-HNF directly. If only
    an earlier column has a unit, it is equally valid for integral elimination;
    normalize the final free-coordinate basis once. With no unit anywhere,
    decline this method; never truncate or discard the residual constraints.
    """
    equations = [{i:row[j] for i,row in enumerate(matrix) if row[j]}
                 for j in range(len(matrix[0]))]
    pivots = {}
    needs_hnf = False
    while equations:
        equations = [row for row in equations if row]
        if not equations:
            break
        for row in equations:
            divisor = gcd(*row.values())
            if divisor > 1:
                for key in row:
                    row[key] //= divisor
        column = max(max(row) for row in equations)
        selected = next((i for i,row in enumerate(equations)
                         if abs(row.get(column, 0)) == 1), None)
        if selected is None:
            units = [(j, i) for i,row in enumerate(equations)
                     for j,value in row.items() if abs(value) == 1]
            if not units:
                return None
            column, selected = max(units)
            needs_hnf = True
        pivot = equations.pop(selected)
        sign = pivot.pop(column)
        pivot = {j:sign*value for j,value in pivot.items()}
        for row in [*equations, *pivots.values()]:
            coefficient = row.pop(column, 0)
            if coefficient:
                for j,value in pivot.items():
                    changed = row.get(j, 0) - coefficient*value
                    if changed:
                        row[j] = changed
                    else:
                        row.pop(j, None)
        pivots[column] = pivot
    basis = []
    for i in range(len(matrix)):
        if i not in pivots:
            row = [0]*len(matrix)
            row[i] = 1
            for j,pivot in pivots.items():
                row[j] = -pivot.get(i, 0)
            basis.append(row)
    if needs_hnf and basis:
        from flint import fmpz_mat

        start = perf_counter()
        _observe(observer, "UNIT_KERNEL_HNF", "STARTED", len(basis), len(matrix))
        try:
            basis = [[int(value) for value in row]
                     for row in fmpz_mat(basis).hnf().tolist()]
        except Exception:
            _observe(observer, "UNIT_KERNEL_HNF", "FAILED", len(basis),
                     len(matrix), perf_counter() - start)
            raise
        _observe(observer, "UNIT_KERNEL_HNF", "RETURNED", len(basis),
                 len(matrix), perf_counter() - start)
    return basis


def integer_left_kernel_candidate(exponent_matrix, *, observer=None):
    """Propose canonical ``ker_Z(M)`` by exact units or the full graph HNF.

    This graph lattice consists of (u*M, u) for integer u. In left-pivot HNF,
    the rows with zero first block span its entire intersection with (0, Z^m):
    successively eliminating the earlier pivots forces every other coefficient
    to zero. Their last blocks are already canonical row-HNF, so one HNF
    replaces a transformation plus a second normalization. Consumers must
    still call the complete independent checker; this is not a certificate.
    """
    from flint import fmpz_mat

    matrix, gauge_dimension = integer_matrix(
        exponent_matrix, "gauge exponent matrix")
    support_size = len(matrix)
    if not support_size:
        return []
    if not gauge_dimension:
        return [[int(i == j) for j in range(support_size)]
                for i in range(support_size)]

    start = perf_counter()
    _observe(observer, "UNIT_PIVOT_KERNEL", "STARTED", support_size, gauge_dimension)
    try:
        canonical = _unit_pivot_kernel(matrix, observer=observer)
    except Exception:
        _observe(observer, "UNIT_PIVOT_KERNEL", "FAILED", support_size,
                 gauge_dimension, perf_counter() - start)
        raise
    _observe(observer, "UNIT_PIVOT_KERNEL", "RETURNED", support_size,
             gauge_dimension, perf_counter() - start)
    if canonical is not None:
        return canonical

    start = perf_counter()
    graph_width = gauge_dimension + support_size
    _observe(observer, "GRAPH_LATTICE_HNF", "STARTED", support_size, graph_width)
    try:
        graph = fmpz_mat([
            row + [int(i == j) for j in range(support_size)]
            for i, row in enumerate(matrix)]).hnf()
    except Exception:
        _observe(observer, "GRAPH_LATTICE_HNF", "FAILED", support_size,
                 graph_width, perf_counter() - start)
        raise
    _observe(observer, "GRAPH_LATTICE_HNF", "RETURNED", support_size,
             graph_width, perf_counter() - start)
    start = perf_counter()
    _observe(observer, "KERNEL_EXTRACTION", "STARTED", support_size, graph_width)
    try:
        canonical = [
            [int(graph[row, column])
             for column in range(gauge_dimension, graph_width)]
            for row in range(support_size)
            if not any(graph[row, column] for column in range(gauge_dimension))]
    except Exception:
        _observe(observer, "KERNEL_EXTRACTION", "FAILED", support_size,
                 graph_width, perf_counter() - start)
        raise
    _observe(observer, "KERNEL_EXTRACTION", "RETURNED", len(canonical),
             support_size, perf_counter() - start)
    return canonical


def canonical_saturated_left_kernel(exponent_matrix):
    """Construct and independently check the complete canonical integer kernel."""
    return validate_canonical_saturated_left_kernel(
        exponent_matrix, integer_left_kernel_candidate(exponent_matrix))
