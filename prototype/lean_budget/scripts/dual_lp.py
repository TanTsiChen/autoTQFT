"""Exact dual simplex for the certificate LPs (exploratory; every certificate is re-checked).

Primal:  max m.lam  s.t.  c.lam <= 1 for all feature tuples c.
Dual:    min sum mu   s.t.  sum mu_c c = m,  mu >= 0.
The dual has len(m) rows, so it is much smaller than the primal tableau.  Returns lam with
c.lam <= 1 for all c and m.lam > W, or None.
"""
from fractions import Fraction as Fr


def _simplex(T, basis, cost, nrow, ncol):
    """Minimize cost.x on tableau T (rows: [a_1..a_ncol, rhs]); Bland's rule."""
    while True:
        cb = [cost[b] for b in basis]
        enter = None
        for j in range(ncol):
            if j in basis:
                continue
            rc = cost[j] - sum(cb[i] * T[i][j] for i in range(nrow) if T[i][j] != 0)
            if rc < 0:
                enter = j
                break
        if enter is None:
            return
        best, leave = None, None
        for i in range(nrow):
            if T[i][enter] > 0:
                r = T[i][ncol] / T[i][enter]
                if best is None or r < best or (r == best and basis[i] < basis[leave]):
                    best, leave = r, i
        if leave is None:
            raise ValueError("unbounded")
        piv = T[leave][enter]
        T[leave] = [v / piv for v in T[leave]]
        for i in range(nrow):
            if i != leave and T[i][enter] != 0:
                f = T[i][enter]
                T[i] = [a - f * c for a, c in zip(T[i], T[leave])]
        basis[leave] = enter


def duals(T, basis, cost, nrow, art0):
    cb = [cost[b] for b in basis]
    return [sum(cb[i] * T[i][art0 + r] for i in range(nrow)) for r in range(nrow)]


def certify(feats, m, W):
    d = len(m)
    n = len(feats)
    # rows r: sum_c mu_c c[r] = m[r]; make rhs >= 0
    sgn = [1 if m[r] >= 0 else -1 for r in range(d)]
    T = []
    for r in range(d):
        row = [sgn[r] * Fr(c[r]) for c in feats] + [Fr(1) if q == r else Fr(0) for q in range(d)]
        row.append(sgn[r] * Fr(m[r]))
        T.append(row)
    ncol = n + d
    basis = [n + r for r in range(d)]
    cost1 = [Fr(0)] * n + [Fr(1)] * d
    _simplex(T, basis, cost1, d, ncol)
    val1 = sum(T[i][ncol] for i in range(d) if basis[i] >= n)
    if val1 > 0:
        # dual infeasible: Farkas vector y (phase-I duals) with y.c <= 0, y.m > 0
        y = duals(T, basis, cost1, d, n)
        y = [-(sgn[r] * y[r]) for r in range(d)]
        ym = sum(a * b for a, b in zip(y, m))
        if ym <= 0:
            return None
        t = (Fr(W) + 1) / ym
        lam = [t * v for v in y]
    else:
        # drive out artificial columns by forbidding them: set cost huge? simply phase 2 with
        # artificials barred from entering (they are at zero level)
        cost2 = [Fr(1)] * n + [Fr(10) ** 9] * d
        _simplex(T, basis, cost2, d, ncol)
        y = duals(T, basis, cost2, d, n)
        lam = [sgn[r] * y[r] for r in range(d)]
    # exact verification
    if any(sum(a * Fr(b) for a, b in zip(lam, c)) > 1 for c in feats):
        return None
    if sum(a * Fr(b) for a, b in zip(lam, m)) <= W:
        return None
    return lam
