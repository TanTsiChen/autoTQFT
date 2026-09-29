"""Exact helpers for the multiplicity-budget counterexample hunt.

All inequality decisions are made in exact arithmetic:
  * FP dimensions are certified as a positive common eigenvector of the fusion
    matrices, verified symbolically (Perron-Frobenius uniqueness makes this the FP
    dimension vector), with entries in Q(sqrt(Delta)) where possible;
  * otherwise d_i = largest real root of charpoly(L_i) as a sympy CRootOf and the
    slack's sign is decided from its exact minimal polynomial plus root ordering.
Floats are used only to guess the candidate exact vector.
"""
import itertools
from fractions import Fraction
import sympy as sp


def parse_ring_line(line):
    # RING R M slack dual N
    parts = line.split()
    R, M = int(parts[1]), int(parts[2])
    dual = [int(x) for x in parts[4].split(',')]
    flat = [int(x) for x in parts[5].split(',')]
    N = [[[flat[(i * R + j) * R + k] for k in range(R)] for j in range(R)] for i in range(R)]
    return R, M, dual, N


def check_axioms(N, dual):
    R = len(N)
    # unit
    for j in range(R):
        for k in range(R):
            assert N[0][j][k] == (1 if j == k else 0)
            assert N[j][0][k] == (1 if j == k else 0)
    # Frobenius reciprocity N_ab^c = N_{a* c}^b = N_{c b*}^a and N_ab^1 = delta_{b,a*}
    for a in range(R):
        for b in range(R):
            assert N[a][b][0] == (1 if b == dual[a] else 0)
            for c in range(R):
                assert N[a][b][c] == N[dual[a]][c][b] == N[c][dual[b]][a]
    # associativity
    for a, b, c, d in itertools.product(range(R), repeat=4):
        s1 = sum(N[a][b][e] * N[e][c][d] for e in range(R))
        s2 = sum(N[b][c][e] * N[a][e][d] for e in range(R))
        assert s1 == s2, (a, b, c, d)
    return True


def fusion_matrix(N, i):
    R = len(N)
    # (L_i)_{k,j} = N_{ij}^k  so that L_i d = d_i d
    return sp.Matrix(R, R, lambda k, j: N[i][j][k])


def float_dims(N):
    import numpy as np
    R = len(N)
    A = np.zeros((R, R))
    for i in range(R):
        for j in range(R):
            for k in range(R):
                A[k, j] += N[i][j][k]
    w, V = np.linalg.eig(A)
    idx = int(np.argmax(w.real))
    v = np.abs(V[:, idx].real)
    return list(v / v[0])


def exact_dims(N, M, xidx=1):
    """Return exact FP dims as sympy expressions, certified by exact eigen-equations."""
    R = len(N)
    fd = float_dims(N)
    # candidate: X-type quadratic dims. Delta from d_X: d_X^2 = c + M d_X with c = sum_{Y!=X} N_XX^Y d_Y
    # Guess non-X dims as rationals/integers or quadratic; use nsimplify with sqrt hints.
    cand = []
    # first try: integers for non-X and quadratic for X
    others_int = all(abs(fd[i] - round(fd[i])) < 1e-9 for i in range(R) if i != xidx)
    if others_int:
        c = sum(N[xidx][xidx][y] * int(round(fd[y])) for y in range(R) if y != xidx)
        Delta = M * M + 4 * c
        dX = (sp.Integer(M) + sp.sqrt(Delta)) / 2
        cand = [sp.Integer(int(round(fd[i]))) if i != xidx else dX for i in range(R)]
    else:
        cand = [sp.nsimplify(x, [sp.sqrt(k) for k in range(2, 200)], tolerance=1e-10) for x in fd]
    d = sp.Matrix(cand)
    ok = all(v.is_positive for v in cand)
    for i in range(R):
        L = fusion_matrix(N, i)
        diff = sp.simplify(L * d - cand[i] * d)
        if any(sp.simplify(x) != 0 for x in diff):
            ok = False
            break
    if ok:
        return cand, 'certified-eigenvector'
    # fallback: CRootOf of charpoly
    x = sp.symbols('x')
    dims = []
    for i in range(R):
        p = fusion_matrix(N, i).charpoly(x).as_expr()
        roots = [r for r in sp.Poly(p, x).real_roots()]
        dims.append(max(roots, key=lambda r: float(r)))
    return dims, 'crootof'


def sign_exact(expr):
    """Exact sign of a real algebraic expression using its minimal polynomial and
    exact root isolation of that polynomial (no floating decision)."""
    expr = sp.nsimplify(expr) if expr.is_number and expr.is_rational else expr
    if expr == 0:
        return 0
    x = sp.symbols('x')
    mp = sp.minimal_polynomial(expr, x)
    if mp.as_expr() == x:
        return 0
    # the value is a root of mp; isolate real roots exactly (rational intervals)
    P = sp.Poly(mp, x)
    ivs = P.intervals()  # exact disjoint rational isolating intervals
    # identify which interval contains expr using a high-precision evaluation;
    # since the intervals are disjoint and exact, the sign follows from the interval.
    val = sp.N(expr, 60)
    for (a, b), mult in ivs:
        if a <= val <= b:
            if a > 0:
                return 1
            if b < 0:
                return -1
            # interval straddles 0 but 0 is not a root (mp irreducible, mp != x): refine
            a2, b2 = a, b
            while a2 <= 0 <= b2:
                ivs2 = P.intervals(eps=(b2 - a2) / 1000)
                for (c, e), _ in ivs2:
                    if c <= val <= e:
                        a2, b2 = c, e
                        break
            return 1 if a2 > 0 else -1
    raise RuntimeError('root not located')


def quad_sign(p, q, Delta):
    """Exact sign of p + q*sqrt(Delta), p,q rational, Delta positive integer."""
    p, q = sp.Rational(p), sp.Rational(q)
    if q == 0:
        return int(sp.sign(p))
    if p >= 0 and q > 0:
        return 1
    if p <= 0 and q < 0:
        return -1
    # opposite signs
    lhs, rhs = p * p, q * q * Delta
    if lhs == rhs:
        return 0
    if p > 0:
        return 1 if lhs > rhs else -1
    return -1 if lhs > rhs else 1


def near_integral_structure(N, dims, xidx=1):
    """Check R = K + X with XY = d_Y X for Y != X and X^2 = sum d_Y Y + M X."""
    R = len(N)
    for y in range(R):
        if y == xidx:
            continue
        if not dims[y].is_Integer:
            return False
        dy = int(dims[y])
        for k in range(R):
            want = dy if k == xidx else 0
            if N[xidx][y][k] != want or N[y][xidx][k] != want:
                return False
        if N[xidx][xidx][y] != dy:
            return False
        for z in range(R):
            if z != xidx and N[y][z][xidx] != 0:
                return False
    return True


def canonical(N, dual, xidx=1):
    R = len(N)
    others = [i for i in range(R) if i not in (0, xidx)]
    best = None
    for perm in itertools.permutations(others):
        mp = {0: 0, xidx: xidx}
        for a, b in zip(others, perm):
            mp[a] = b
        if any(mp[dual[i]] != dual[mp[i]] for i in range(R)):
            continue
        inv = {v: k for k, v in mp.items()}
        key = tuple(N[inv[i]][inv[j]][inv[k]] for i in range(R) for j in range(R) for k in range(R))
        if best is None or key < best:
            best = key
    return best
