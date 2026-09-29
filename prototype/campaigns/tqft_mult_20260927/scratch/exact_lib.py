"""Exact slack tools for the multiplicity-budget inequality
    slack := D - r + 2 - M^2 - M,  D = FPdim(R) = sum_i d_i^2.
D is the Perron root of the integer symmetric matrix A = sum_a N_a N_a^T
(left multiplication by the regular element sum_a x_a x_a*).  The sign of
D - c for an integer c is decided by exact Sturm root counting of charpoly(A)
on [c, oo) (D is the largest real root).  For quadratic D we also return a
closed form a + b*sqrt(s) and decide its sign by exact integer comparisons."""
import itertools
import numpy as np
import sympy as sp

x = sp.symbols('x')


def ring_invariants(N):
    r = N.shape[0]
    M = int(N.max())
    dual = [int(np.nonzero(N[a][:, 0])[0][0]) for a in range(r)]
    return r, M, dual


def check_axioms(N):
    r = N.shape[0]
    assert (N[0] == np.eye(r, dtype=N.dtype)).all(), "unit"
    for a in range(r):
        assert N[a][:, 0].sum() == 1, "duality"
    dual = [int(np.nonzero(N[a][:, 0])[0][0]) for a in range(r)]
    for a in range(r):
        assert (N[a] == N[dual[a]].T).all(), "Frobenius reciprocity"
    lhs = np.einsum('abe,ecf->abcf', N, N)
    rhs = np.einsum('bce,aef->abcf', N, N)
    assert (lhs == rhs).all(), "associativity"


def exact_slack(N):
    """Return dict with r, M, exact sign of slack, minimal polynomial of D,
    closed form of D and slack when D has degree <= 2."""
    check_axioms(N)
    r, M, dual = ring_invariants(N)
    c = r - 2 + M * M + M
    A = sum(N[a] @ N[a].T for a in range(r))
    p = sp.Poly(sp.Matrix(A.tolist()).charpoly(x).as_expr(), x)
    # Poly.count_roots counts DISTINCT real roots (Sturm); c counted once if a root
    at_c = 1 if p.eval(c) == 0 else 0
    n_gt = p.count_roots(c, None) - at_c
    sign = 1 if n_gt > 0 else (0 if at_c else -1)
    # minimal polynomial of D: irreducible factor of p whose largest real root is largest
    best = None
    for f, _ in sp.factor_list(p.as_expr())[1]:
        fp = sp.Poly(f, x)
        rts = fp.real_roots()
        if not rts:
            continue
        mx = max(rts)
        if best is None or sp.N(mx - best[0], 50) > 0:
            best = (mx, fp)
    Droot, mp = best
    Dform = sp.radsimp(sp.simplify(Droot)) if mp.degree() <= 2 else None
    slack_form = sp.simplify(Dform - c) if Dform is not None else None
    return dict(r=r, M=M, c=c, sign=sign, D_minpoly=str(mp.as_expr()),
                D=str(Dform) if Dform is not None else f"largest root of {mp.as_expr()}",
                slack=str(slack_form) if slack_form is not None else f"(largest root of {mp.as_expr()}) - {c}",
                slack_float=float(sp.N(Droot - c, 30)))


def sign_quadratic(p, q, s):
    """Exact sign of p + q*sqrt(s), p, q rational, s positive integer non-square."""
    p, q = sp.Rational(p), sp.Rational(q)
    if p >= 0 and q >= 0:
        return 0 if (p == 0 and q == 0) else 1
    if p <= 0 and q <= 0:
        return -1
    # opposite signs: compare p^2 with q^2 s
    lhs, rhs = p * p, q * q * s
    if lhs == rhs:
        return 0
    if p > 0:
        return 1 if lhs > rhs else -1
    return 1 if rhs > lhs else -1


def near_integral_slack(N_int, r0, kappa, M_int=1):
    """Exact slack of R(S, kappa): S integral of FPdim N_int and rank r0,
    rho^2 = sum_{x in S} d_x x + kappa rho.  Returns (closed form, sign)."""
    s = kappa * kappa + 4 * N_int
    d = (kappa + sp.sqrt(s)) / 2
    D = 2 * N_int + kappa * d
    r = r0 + 1
    M = max(kappa, M_int)
    slack = sp.expand(D - r + 2 - M * M - M)
    # slack = P + Q sqrt(s)
    P = slack.subs(sp.sqrt(s), 0) if not sp.sqrt(s).is_Integer else slack
    if sp.sqrt(s).is_Integer:
        return sp.nsimplify(D), slack, (1 if slack > 0 else (0 if slack == 0 else -1)), M, r
    Q = sp.expand((slack - P) / sp.sqrt(s))
    sg = sign_quadratic(P, Q, s)
    return sp.nsimplify(D), slack, sg, M, r


# ---------- ring constructors ----------

def group_ring(elems, mul, inv):
    idx = {g: i for i, g in enumerate(elems)}
    n = len(elems)
    N = np.zeros((n, n, n), dtype=np.int64)
    for a in elems:
        for b in elems:
            N[idx[a], idx[b], idx[mul(a, b)]] = 1
    return N, idx


def abelian_group(orders):
    elems = list(itertools.product(*[range(o) for o in orders]))
    mul = lambda a, b: tuple((x + y) % o for x, y, o in zip(a, b, orders))
    return elems, mul


def near_group(orders, m):
    elems, mul = abelian_group(orders)
    # identity first
    elems.sort(key=lambda g: (any(g), g))
    n = len(elems)
    r = n + 1
    N = np.zeros((r, r, r), dtype=np.int64)
    for i, a in enumerate(elems):
        for j, b in enumerate(elems):
            N[i, j, elems.index(mul(a, b))] = 1
        N[i, n, n] = 1
        N[n, i, n] = 1
    for i in range(n):
        N[n, n, i] = 1
    N[n, n, n] = m
    return N
