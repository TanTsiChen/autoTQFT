"""Exact enumeration of the character branches of Z/6, k = 4 (and controls) and their
integrated (norm-orbit) linear systems.  Pure Python, exact Fractions.

Variables v[r,s,t,u] = sum_g b^{rs}_{tu}(g) * bcheck^{rs}_{tu}(g)  (C*: sum_g |b|^2).
Symmetries (Izumi (p1),(p7),(p8),(p9)):
  v[r,s,t,u] = v[s,tb,rb,u] = v[t,sb,r,ub] = v[rb,u,tb,s] = v[tb,ub,rb,sb]
Selection (p6): v[r,s,t,u] = 0 unless e_r + e_s = e_t + e_u  (mod n).
Integrated (p4): sum_{r,t} v[r,s,t,u] = 1 - delta_{su} t
Integrated (p5): sum_{s,u} v[r,s,t,u] = 1 - delta_{rt} t          (t = 1/d)
"""
from fractions import Fraction as F
import itertools, sys, json


def patterns(n, k):
    """All character branches (eps, e, bar) up to relabelling."""
    out = []
    selfdual = [x for x in range(n) if (2 * x) % n == 0]
    pairs = sorted({tuple(sorted((x, (-x) % n))) for x in range(n) if (2 * x) % n != 0})
    # eps = +1 : fixed labels with self-dual chars, pairs (x,-x) with x != -x
    for np_ in range(k // 2 + 1):
        for pc in itertools.combinations_with_replacement(pairs, np_):
            nf = k - 2 * np_
            for fc in itertools.combinations_with_replacement(selfdual, nf):
                e, bar = [], []
                for x in fc:
                    bar.append(len(e)); e.append(x)
                for (x, y) in pc:
                    i = len(e); e += [x, y]; bar += [i + 1, i]
                out.append((1, tuple(e), tuple(bar)))
    # eps = -1 : all labels paired, (x,-x) any x
    if k % 2 == 0:
        allpairs = sorted({tuple(sorted((x, (-x) % n))) for x in range(n)})
        for pc in itertools.combinations_with_replacement(allpairs, k // 2):
            e, bar = [], []
            for (x, y) in pc:
                i = len(e); e += [x, y]; bar += [i + 1, i]
            out.append((-1, tuple(e), tuple(bar)))
    return out


def system(n, k, e, bar):
    L = range(k)
    idx = list(itertools.product(L, repeat=4))
    def sym(x):
        r, s, t, u = x
        b = bar
        return [(s, b[t], b[r], u), (t, b[s], r, b[u]), (b[r], u, b[t], s), (b[t], b[u], b[r], b[s])]
    # orbits (union-find)
    par = {x: x for x in idx}
    def find(x):
        while par[x] != x:
            par[x] = par[par[x]]; x = par[x]
        return x
    for x in idx:
        for y in sym(x):
            a, c = find(x), find(y)
            if a != c: par[a] = c
    zero = lambda x: (e[x[0]] + e[x[1]] - e[x[2]] - e[x[3]]) % n != 0
    orb = {}
    for x in idx:
        orb.setdefault(find(x), []).append(x)
    # an orbit is killed if any member is killed (symmetries preserve the rule anyway)
    live = [o for o in orb.values() if not any(zero(x) for x in o)]
    killed_inconsistent = [o for o in orb.values() if any(zero(x) for x in o) and not all(zero(x) for x in o)]
    col = {}
    for j, o in enumerate(live):
        for x in o: col[x] = j
    rows, b0, b1 = [], [], []
    for s in L:
        for u in L:
            row = [0] * len(live)
            for r in L:
                for t in L:
                    if (r, s, t, u) in col: row[col[(r, s, t, u)]] += 1
            rows.append(row); b0.append(1); b1.append(-1 if s == u else 0)
    for r in L:
        for t in L:
            row = [0] * len(live)
            for s in L:
                for u in L:
                    if (r, s, t, u) in col: row[col[(r, s, t, u)]] += 1
            rows.append(row); b0.append(1); b1.append(-1 if r == t else 0)
    return live, rows, b0, b1, killed_inconsistent


def rref_solve(A, bs):
    """Return for each rhs in bs either a solution vector or a left-null certificate y
    (y A = 0, y b != 0)."""
    m, nv = len(A), len(A[0]) if A else 0
    M = [[F(x) for x in A[i]] + [F(bb[i]) for bb in bs] + [F(1 if j == i else 0) for j in range(m)]
         for i in range(m)]
    nb = len(bs)
    piv = []
    r = 0
    for c in range(nv):
        p = next((i for i in range(r, m) if M[i][c] != 0), None)
        if p is None: continue
        M[r], M[p] = M[p], M[r]
        pv = M[r][c]
        M[r] = [x / pv for x in M[r]]
        for i in range(m):
            if i != r and M[i][c] != 0:
                f = M[i][c]
                M[i] = [a - f * bq for a, bq in zip(M[i], M[r])]
        piv.append(c); r += 1
    res = []
    for q in range(nb):
        bad = next((i for i in range(r, m) if M[i][nv + q] != 0), None)
        if bad is None:
            x = [F(0)] * nv
            for i, c in enumerate(piv): x[c] = M[i][nv + q]
            res.append(('sol', x))
        else:
            y = M[bad][nv + nb:]
            res.append(('cert', y))
    return res, r


def analyse(n, k, kappa):
    out = []
    for eps, e, bar in patterns(n, k):
        live, A, b0, b1, inc = system(n, k, e, bar)
        assert not inc
        res, rank = rref_solve(A, [b0, b1])
        ok0, ok1 = res[0][0] == 'sol', res[1][0] == 'sol'
        rec = dict(eps=eps, e=e, bar=bar, orbits=len(live), rank=rank,
                   b0_in_span=ok0, b1_in_span=ok1, linear_survives=ok0 and ok1)
        out.append(rec)
    return out


if __name__ == '__main__':
    n, k = int(sys.argv[1]), int(sys.argv[2])
    for rec in analyse(n, k, n * k):
        print(rec)
