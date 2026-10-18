"""Exact lattice and binary linear algebra for K11 (column conventions)."""
from itertools import product
from math import prod
import sympy as sp
from sympy.matrices.normalforms import hermite_normal_form, smith_normal_decomp


def bits(x, n):
    return sp.Matrix([(x >> i) & 1 for i in range(n)])


def mask(v):
    return sum((int(x) & 1) << i for i, x in enumerate(v))


def binary_basis(vectors):
    pivots = {}
    for x in vectors:
        for p in sorted(pivots, reverse=True):
            if (x >> p) & 1:
                x ^= pivots[p]
        if x:
            p = x.bit_length() - 1
            for q in list(pivots):
                if (pivots[q] >> p) & 1:
                    pivots[q] ^= x
            pivots[p] = x
    return tuple(pivots[p] for p in sorted(pivots, reverse=True))


def binary_span(basis):
    words = [0]
    for x in basis:
        words += [y ^ x for y in words]
    return words


def binary_kernel(rows, n):
    basis = binary_basis(rows)
    pivots = {x.bit_length() - 1 for x in basis}
    out = []
    for j in range(n):
        if j in pivots:
            continue
        x = 1 << j
        for row in basis:
            if (row >> j) & 1:
                x |= 1 << (row.bit_length() - 1)
        out.append(x)
    assert all((x & row).bit_count() % 2 == 0 for x in out for row in rows)
    return out


def solve_binary(equations, n):
    """Equations are (coefficient bitmask, RHS bit); return one solution."""
    pivots = {}
    for row, rhs in equations:
        for p in sorted(pivots, reverse=True):
            if (row >> p) & 1:
                a, b = pivots[p]
                row, rhs = row ^ a, rhs ^ b
        if row == 0:
            if rhs:
                raise ValueError("inconsistent binary equations")
        else:
            pivots[row.bit_length() - 1] = (row, rhs)
    x = 0
    for p in sorted(pivots):
        row, rhs = pivots[p]
        if ((row & x).bit_count() & 1) ^ rhs:
            x |= 1 << p
    assert all(((row & x).bit_count() & 1) == rhs for row, rhs in equations)
    return x


def integral(A):
    return all(x.q == 1 for x in A)


def integer_kernel(A):
    """Saturated kernel with a unimodular Smith transformation certificate."""
    A = sp.Matrix(A)
    if A.rows == 0 or A == sp.zeros(*A.shape):
        return sp.eye(A.cols)
    D, left, right = smith_normal_decomp(A, domain=sp.ZZ)
    assert D == left * A * right
    assert abs(left.det()) == abs(right.det()) == 1
    r = sum(D[i, i] != 0 for i in range(min(A.shape)))
    U = right[:, r:]
    assert A * U == sp.zeros(A.rows, U.cols)
    assert integral(U)
    # A left inverse certifies primitivity without enumerating maximal minors.
    assert right.inv()[r:, :] * U == sp.eye(U.cols)
    return U


def preimage_basis(K, n):
    """Basis of {x in Z^n : x mod 2 belongs to span(K)}."""
    cols = [bits(x, n) for x in K]
    T = hermite_normal_form(sp.Matrix.hstack(2 * sp.eye(n), *cols))
    assert abs(T.det()) == 2 ** (n - len(binary_basis(K)))
    return T


def cocycle(G):
    n = G.rows
    C = sp.Matrix(n, n, lambda i, j: G[i, j] if i > j else G[i, i] / 2 if i == j else 0)
    assert C + C.T == G
    return C


def f_coeff(C, S):
    D = C - S.T * C * S
    assert D + D.T == sp.zeros(D.rows)
    return [(i, j) for i in range(D.rows) for j in range(i + 1, D.cols) if int(D[i, j]) & 1]


def f_eval(coeff, v):
    return sum(int(v[i]) * int(v[j]) for i, j in coeff) & 1


def compose(C, a, b):
    """Compose sign lifts (S, phase mask), first b then a."""
    S, p = a
    T, q = b
    fc = f_coeff(C, S)
    phase = sum((((p & mask(T[:, i])).bit_count() & 1) ^ ((q >> i) & 1)
                 ^ f_eval(fc, T[:, i])) << i for i in range(T.cols))
    return S * T, phase


def dplus_basis(n):
    assert n % 8 == 0
    D = sp.zeros(n)
    for j in range(n - 1):
        D[j, j], D[j + 1, j] = 1, -1
    D[n - 2, n - 1] = D[n - 1, n - 1] = 1
    return hermite_normal_form(sp.Matrix.hstack(2 * D, sp.ones(n, 1))) / 2


def e8_basis():
    # Same basis as the supplied K10 certificate.
    cols = [sp.Matrix([1, -1, -1, -1, -1, -1, -1, 1]) / 2,
            sp.Matrix([1, 1, 0, 0, 0, 0, 0, 0]),
            sp.Matrix([-1, 1, 0, 0, 0, 0, 0, 0])]
    for j in range(1, 6):
        x = sp.zeros(8, 1)
        x[j], x[j + 1] = -1, 1
        cols.append(x)
    return sp.Matrix.hstack(*cols)


def bw32_basis():
    # Columns; Euclidean scalar product is divided by 8.
    B = sp.Matrix(32, 32, lambda i, j:
                  2 ** ((6 - int(i).bit_count()) // 2) if int(j) & int(i) == int(j) else 0)
    return B.T


def rm13_basis():
    return [255] + [sum(((i >> j) & 1) << i for i in range(8)) for j in range(3)]


def matrix_json(A):
    return [[int(x) if x.q == 1 else str(x) for x in A.row(i)] for i in range(A.rows)]


def assert_even_unimodular(G):
    assert G == G.T and integral(G)
    assert all(G[i, i] % 2 == 0 for i in range(G.rows))
    assert G.det() == 1
    # Exact Sylvester/LDL positivity certificate.
    _, D = G.LDLdecomposition(hermitian=False)
    assert all(D[i, i] > 0 for i in range(G.rows))


def all_subspaces(n):
    """Every binary subspace, exactly once, via unique reduced echelon bases."""
    from itertools import combinations
    for d in range(n + 1):
        for ps in combinations(range(n), d):
            ps = tuple(reversed(ps))
            free = [[j for j in range(p) if j not in ps] for p in ps]
            positions = [(i, j) for i, js in enumerate(free) for j in js]
            for t in range(1 << len(positions)):
                rows = [1 << p for p in ps]
                for h, (i, j) in enumerate(positions):
                    if (t >> h) & 1:
                        rows[i] |= 1 << j
                yield tuple(rows)
