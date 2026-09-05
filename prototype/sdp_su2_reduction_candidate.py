"""Full adjoint SU(2) reduction of explicitly declared Pauli operator spans.

Each nonidentity site carries spin one under conjugation, not spin one half.
On each declared support, exact rational highest-weight kernels decompose the
FULL tensor product of these spin-one spaces. All multiplicities and magnetic
components are retained. No many-body Hilbert matrix, ground spin, or ED data
is used. Numerical congruences are untrusted; final bounds still require the
ordinary exact certificate replay.

For a highest weight h of spin J let q_r=ad(S_-)^r h/r!. Its invariant Gram
form is sum_r q_r^dag G_J q_r/binom(2J,r). This avoids introducing square-root
Clebsch--Gordan coefficients in exact assembly. Every multiplicity matrix is
an unrestricted Hermitian PSD variable.
"""

from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from math import comb, sqrt

import pauli_hamiltonian_candidate as PH
import sdp_ground_energy_candidate as SDP


def _ladder(polynomial, raising):
    # '-' is physical S_+=(X+iY)/2; '+' is physical S_-.
    rules = {"Z": ("-", -2), "+": ("Z", 1)} if raising else {"Z": ("+", 2), "-": ("Z", -1)}
    result = {}
    for word, value in polynomial.items():
        for i, letter in enumerate(word):
            if letter in rules:
                replacement, factor = rules[letter]
                target = word[:i] + replacement + word[i+1:]
                result[target] = result.get(target, F(0)) + factor * value
    return {w: v for w, v in result.items() if v}


def _nullspace(matrix, columns):
    """Complete rational RREF nullspace, including an empty target space."""
    a = [[F(v) for v in row] for row in matrix]
    pivots = []
    for column in range(columns):
        pivot = next((r for r in range(len(pivots), len(a)) if a[r][column]), None)
        if pivot is None:
            continue
        row = len(pivots)
        a[row], a[pivot] = a[pivot], a[row]
        scale = a[row][column]
        a[row] = [v / scale for v in a[row]]
        for r in range(len(a)):
            if r != row and a[r][column]:
                factor = a[r][column]
                a[r] = [v - factor*u for v, u in zip(a[r], a[row])]
        pivots.append(column)
    vectors = []
    for free in sorted(set(range(columns)) - set(pivots)):
        vector = [F(0)] * columns
        vector[free] = F(1)
        for r, pivot in enumerate(pivots):
            vector[pivot] = -a[r][free]
        vectors.append(vector)
    return vectors


def _inner(left, right):
    return sum(v*right.get(w, 0)*F(1, 2**(w.count("+")+w.count("-"))) for w, v in left.items())


@lru_cache(maxsize=None)
def highest_weight_templates(support_size):
    """Exact local irreps, with complete dimensions and ladder identities checked."""
    if type(support_size) is not int or support_size < 0:
        raise ValueError("nonnegative integer support size required")
    weights = {}
    for letters in product("-Z+", repeat=support_size):
        word = "".join(letters)
        weights.setdefault(word.count("-")-word.count("+"), []).append(word)
    result = []
    for spin in range(support_size+1):
        source, target = weights.get(spin, []), weights.get(spin+1, [])
        images = [_ladder({w: F(1)}, True) for w in source]
        kernel = _nullspace([[im.get(w, 0) for im in images] for w in target], len(source))
        orthogonal = []
        for vector in kernel:
            highest = {w: v for w, v in zip(source, vector) if v}
            for previous in orthogonal:
                projection = _inner(highest, previous) / _inner(previous, previous)
                highest = {w: highest.get(w, 0)-projection*previous.get(w, 0)
                           for w in set(highest) | set(previous)}
                highest = {w: v for w, v in highest.items() if v}
            if not highest or _ladder(highest, True):
                raise RuntimeError("highest-weight kernel did not replay")
            orthogonal.append(highest)
            components = [highest]
            for r in range(1, 2*spin+1):
                component = {w: v/r for w, v in _ladder(components[-1], False).items()}
                if _ladder(component, True) != {w: (2*spin-r+1)*v for w, v in components[-1].items()}:
                    raise RuntimeError("SU(2) ladder identity failed")
                if _inner(component, component) != comb(2*spin, r)*_inner(highest, highest):
                    raise RuntimeError("SU(2) magnetic-component norm failed")
                components.append(component)
            if _ladder(components[-1], False):
                raise RuntimeError("SU(2) lowest-weight boundary failed")
            result.append((spin, tuple(components)))
    if sum(2*j+1 for j, _ in result) != 3**support_size:
        raise RuntimeError("incomplete SU(2) operator-space decomposition")
    return tuple(result)


def require_invariant_operator(operator, site_count, field):
    for letter in "XYZ":
        total_spin = {PH.pauli_word(site_count, {i: letter}): (field.one(), field.zero())
                      for i in range(site_count)}
        if PH.pauli_sum_commutator(operator, total_spin, field):
            raise ValueError("full SU(2) reduction requires exact spin-rotation invariance")


def operator_irreps(basis):
    """Return exact conjugate coefficient columns of every q_r on every support."""
    if not basis or len(set(basis)) != len(basis):
        raise ValueError("SU(2) requires a nonempty distinct Pauli basis")
    n = len(basis[0])
    if any(len(w) != n or any(a not in "IXYZ" for a in w) for w in basis):
        raise ValueError("SU(2) reduction requires an ordinary Pauli basis")
    index = {w: i for i, w in enumerate(basis)}
    supports = sorted({tuple(i for i, a in enumerate(w) if a != "I") for w in basis})
    result = {}
    field = PH.RATIONAL_FIELD
    for support in supports:
        expected = {PH.pauli_word(n, dict(zip(support, letters))) for letters in product("XYZ", repeat=len(support))}
        if not expected <= index.keys():
            raise ValueError("declared Pauli span is not closed under full SU(2) on a support")
        for spin, components in highest_weight_templates(len(support)):
            columns = []
            for component in components:
                column = {}
                for local_word, factor in component.items():
                    # Construct the ladder word before its exact Pauli expansion.
                    letters = ["I"]*n
                    for site, symbol in zip(support, local_word):
                        letters[site] = symbol
                    word = "".join(letters)
                    for pauli, (real, imaginary) in SDP.gram_basis_operator(word, field, charge_graded=True).items():
                        a, b = column.get(index[pauli], (F(0), F(0)))
                        column[index[pauli]] = (a+factor*real.as_rational(), b-factor*imaginary.as_rational())
                columns.append({i: z for i, z in column.items() if z[0] or z[1]})
            result.setdefault(spin, []).append(columns)
    return result


def su2_congruences(problem, hamiltonian):
    """Exact rational congruences and positive weights; never assume a singlet."""
    if problem["body"]["energy_scope"]["kind"] != SDP.SCOPE_GLOBAL:
        raise ValueError("full SU(2) requires a spin-invariant scope, not a fixed Sz/number sector")
    field = PH.hamiltonian_field(hamiltonian)
    n = len(hamiltonian["body"]["subject"]["site_labels"])
    require_invariant_operator(PH.hamiltonian_pauli_sum(hamiltonian), n, field)
    # Scalar constraints are a qualified supported subdomain. Non-scalar
    # constraint multiplets require an explicit closure map, not silent loss.
    for operator in SDP.problem_constraint_operators(problem, hamiltonian):
        require_invariant_operator({w: (v, field.zero()) for w, v in operator.items()}, n, field)
    exact, cone_ids, sizes, spins = [], [], [], []
    for block in problem["body"]["gram_blocks"]:
        matrices, ids = [], []
        for spin, channels in sorted(operator_irreps(block["basis_words"]).items()):
            cone = len(sizes)
            sizes.append(len(channels))
            spins.append(spin)
            for r in range(2*spin+1):
                matrices.append(([channel[r] for channel in channels], F(1, comb(2*spin, r))))
                ids.append(cone)
        exact.append(matrices)
        cone_ids.append(ids)
    return exact, cone_ids, sizes, spins


def packed_gram_map(blocks, variable_index, exact, cone_ids, sizes, *, progress=None):
    """All original Hermitian entries as exact rational reduced coordinates."""
    offsets, count = [], 0
    for m in sizes:
        offsets.append(count)
        count += m*m
    result = [{} for _ in variable_index]
    for b, (block, matrices, ids) in enumerate(zip(blocks, exact, cone_ids)):
        if progress is not None:
            progress("SU(2) exact Gram map blocks=%d/%d start" % (b, len(blocks)))
        n = len(block["basis_words"])
        for (columns, weight), cone in zip(matrices, ids):
            m = sizes[cone]
            row_entries = [[] for _ in range(n)]
            for c, column in enumerate(columns):
                for r, value in column.items():
                    row_entries[r].append((c, value))
            for r in range(n):
                for c in range(r, n):
                    for a, (lr, li) in row_entries[r]:
                        for d, (rr, ri) in row_entries[c]:
                            i, j = min(a, d), max(a, d)
                            real_col = offsets[cone] + i*m-i*(i+1)//2+j
                            re, im = weight*(lr*rr+li*ri), weight*(li*rr-lr*ri)
                            contributions = [(real_col, re, im)]
                            if a != d:
                                imaginary_col = offsets[cone]+m*(m+1)//2+i*(m-1)-i*(i-1)//2+j-i-1
                                sign = 1 if a < d else -1
                                contributions.append((imaginary_col, -sign*im, sign*re))
                            for col, re, im in contributions:
                                for part, value in ((SDP.GRAM_PART_REAL, re), (SDP.GRAM_PART_IMAGINARY, im)):
                                    if value and (r != c or part == SDP.GRAM_PART_REAL):
                                        entries = result[variable_index[b, r, c, part]]
                                        entries[col] = entries.get(col, F(0))+value
    return [{i: v for i, v in row.items() if v} for row in result], count


def assemble_system(problem, hamiltonian, variable_index, packed, count, *, progress=None):
    """Cancel transformed coefficient rows exactly BEFORE conversion to floats."""
    import scipy.sparse as sparse
    field = PH.hamiltonian_field(hamiltonian)
    rows, columns, values = [], [], []
    rational = field.depth == 0
    for row_index, equation in enumerate(problem["body"]["coefficient_constraints"]):
        if progress is not None and row_index % 1024 == 0:
            progress("SU(2) exact coefficient rows=%d/%d" % (row_index, len(problem["body"]["coefficient_constraints"])))
        entries = {}
        for term in equation["gram_terms"]:
            key = (term["block"], term["row"], term["column"], term["part"])
            coefficient = PH.as_scalar(term["coefficient"], field)
            coefficient = coefficient.as_rational() if rational else coefficient
            for col, value in packed[variable_index[key]].items():
                entries[col] = entries.get(col, 0)+coefficient*value
        for col, value in entries.items():
            if value:
                rows.append(row_index)
                columns.append(col)
                values.append(float(value) if rational else value.to_float())
    return sparse.csr_matrix((values, (rows, columns)), shape=(len(problem["body"]["coefficient_constraints"]), count))


def numerical_congruences(exact, cone_ids, sizes):
    """Normalized floating coordinates AFTER exact coefficient cancellation."""
    import scipy.sparse as sparse
    scales = [None]*len(sizes)
    matrices = []
    for group, ids in zip(exact, cone_ids):
        transformed = []
        n = 1+max(r for columns, _ in group for column in columns for r in column)
        for (columns, weight), cone in zip(group, ids):
            if scales[cone] is None:
                scales[cone] = [1/sqrt(float(sum(a*a+b*b for a, b in column.values()))) for column in columns]
            rows, cols, values = [], [], []
            for c, column in enumerate(columns):
                for r, (a, b) in column.items():
                    rows.append(r); cols.append(c)
                    values.append(complex(a, b)*sqrt(float(weight))*scales[cone][c])
            transformed.append(sparse.csr_matrix((values, (rows, cols)), shape=(n, sizes[cone])))
        matrices.append(transformed)
    packed_scale = []
    for scale in scales:
        m = len(scale)
        packed_scale.extend(scale[i]*scale[j] for i in range(m) for j in range(i, m))
        packed_scale.extend(scale[i]*scale[j] for i in range(m) for j in range(i+1, m))
    return matrices, packed_scale
