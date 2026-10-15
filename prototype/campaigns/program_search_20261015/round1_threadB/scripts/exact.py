"""Small exact cyclotomic and fusion-ring utilities (no floating-point tests)."""
from fractions import Fraction
from functools import lru_cache
from itertools import product
from math import gcd, lcm

import sympy as sp


@lru_cache(None)
def field(n):
    return sp.QQ.cyclotomic_field(n)


def root(n, exponent=1):
    return field(n).unit ** (exponent % n)


def conjugate(x, n, power=-1):
    ans = field(n).zero
    for c in x.to_list():
        ans = ans * root(n, power) + field(n).convert(c)
    return ans


def embed(x, n, m):
    assert m % n == 0
    ans = field(m).zero
    for c in x.to_list():
        ans = ans * root(m, m // n) + field(m).convert(c)
    return ans


def poly(x):
    """Exact coefficient encoding, descending powers of the declared zeta."""
    return [str(c) for c in x.to_list()]


def pretty(x):
    coeffs = x.to_list()
    if not coeffs:
        return "0"
    return str(sp.Poly.from_list([sp.Rational(str(c)) for c in coeffs], sp.Symbol("z")).as_expr())


def integer(x):
    c = x.to_list()
    if not c:
        return 0
    if len(c) == 1 and sp.Rational(str(c[0])).q == 1:
        return int(c[0])
    return None


def quantum_integer(n, t, denominator):
    assert n % (2 * denominator) == 0
    q = root(n, n // (2 * denominator))
    return (q**t - q**(-t)) / (q - q**(-1))


def zero_tensor(r):
    return [[[0 for _ in range(r)] for _ in range(r)] for _ in range(r)]


def check_ring(N, dual=None, dimensions=None, exhaustive=True):
    r = len(N)
    assert all(len(row) == r and all(len(v) == r for v in row) for row in N)
    assert all(isinstance(c, int) and c >= 0 for row in N for v in row for c in v)
    assert all(N[0][i][j] == N[i][0][j] == int(i == j) for i in range(r) for j in range(r))
    if dual is not None:
        assert all(dual[dual[i]] == i for i in range(r))
        assert all(N[i][j][0] == int(dual[i] == j) for i in range(r) for j in range(r))
        assert all(N[i][j][k] == N[dual[i]][k][j] == N[k][dual[j]][i]
                   for i in range(r) for j in range(r) for k in range(r))
    if dimensions is not None:
        assert all(dimensions[i] * dimensions[j] == sum(N[i][j][k] * dimensions[k] for k in range(r))
                   for i in range(r) for j in range(r))
    sparse = [[[(k, v) for k, v in enumerate(N[i][j]) if v] for j in range(r)] for i in range(r)]
    count = 0
    if exhaustive:
        for a, b, c in product(range(r), repeat=3):
            left, right = [0] * r, [0] * r
            for t, x in sparse[a][b]:
                for d, y in sparse[t][c]:
                    left[d] += x * y
            for t, x in sparse[b][c]:
                for d, y in sparse[a][t]:
                    right[d] += x * y
            assert left == right, (a, b, c)
            count += r
    return {"rank": r, "unit": True, "rigidity": dual is not None,
            "associativity_scalar_equalities": count, "dimension_equations": r*r if dimensions is not None else 0}


def nonnegative_gram_factor(M):
    """Exact Gram peeling. A certificate, never an algebra-existence solver.

    A row of squared norm one forces one column. If peeling gets stuck, return
    the remaining matrix explicitly instead of inventing a module category.
    """
    M = sp.Matrix(M)
    columns = []
    while any(M):
        pivots = [i for i in range(M.rows) if M[i, i] == 1]
        if not pivots:
            # Identical orthogonal copies: e.g. the two fixed-point resolutions.
            candidates = [i for i in range(M.rows) if M[i, i] > 0]
            p = min(candidates, key=lambda i: M[i, i])
            multiplicity = int(M[p, p])
            if all(M[j, p] % multiplicity == 0 for j in range(M.rows)):
                v = M[:, p] / multiplicity
                trial = M - multiplicity * v * v.T
                if all(c >= 0 for c in trial) and all(trial[i,i] >= 0 for i in range(M.rows)):
                    columns.extend([v] * multiplicity)
                    M = trial
                    continue
            return columns, M
        p = pivots[0]
        v = M[:, p]
        M -= v * v.T
        assert all(c >= 0 for c in M), "Gram factorization attempted invalid negative step"
        columns.append(v)
    return columns, M


def fraction_string(q):
    return str(Fraction(q) % 1)


def exponent_of(phases):
    return lcm(*(Fraction(x).denominator for x in phases))
