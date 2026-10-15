"""Pointwise (per group element) norm LP for the C* Izumi system, Z/n, multiplicity k.

For every discrete datum (character branch, bicharacter alpha, rotation phases c_t, signs eps_t)
we impose, for w[x,g] = |b_x(g)|^2 >= 0, x = (r,s,t,u):
  * (p6) selection rule; (p9) support at p9-fixed indices: w[(r,s,rb,sb),g] = 0 unless
    chi_r chi_s (g) = 1;
  * (p7),(p8),(p9) identifications  w[x,g] = w[(t,sb,r,ub),-g] = w[(rb,u,tb,s),-g]
                                       = w[(tb,ub,rb,sb),g];
  * (p4),(p5) diagonal entries at every g:
        sum_{r,t} w[(r,s,t,u),g] = 1/n - [g=0][s=u] t,  sum_{s,u} w = 1/n - [g=0][r=t] t;
  * (p1) Parseval  sum_g w[x,g] = sum_g w[phi x,g],  phi(r,s,t,u) = (s,tb,rb,u);
  * (p1) at Fourier-fixed indices (r = s = tb):  b_x lies in the eigenvalue-1 space of the order-3
    unitary R_u f(g) = conj(c_u a(g) chi_u(g)) n^{-1/2} sum_h <g,h> f(h); hence
    w[x,g] <= P_u(g,g) * sum_h w[x,h]  (P_u the eigenprojector; rational upper bound used);
  * (p1) uncertainty: w[x,g] <= |supp b_{phi x}|/n * sum_h w[x,h].
Feasibility is decided exactly (Fractions) at two rational t bracketing 1/d (convexity).
"""
from fractions import Fraction as F
import cmath, itertools, sys, math
from z6k4_branches import patterns
from exact_lp import feasible, check_cert
from z6k4_positivity import tbracket


def zeta(m, j):
    return cmath.exp(2j * math.pi * j / m)


def qbound(x, den=10**6):
    # rational upper bound of a real number
    return F(math.ceil(x * den + 1e-7) , den)


def build(n, k, e, bar, eps_t, alpha, cidx, tval, use_fourier_fix=True, use_uncert=True):
    L = range(k)
    G = range(n)
    a = [zeta(2 * n, -alpha * g * g) for g in G] if n % 2 == 0 else [zeta(n, -alpha * g * g * ((n + 1) // 2)) for g in G]
    # check coboundary a(g+h)<g,h> = a(g)a(h) with <g,h> = zeta_n^{alpha g h}
    pair = lambda g, h: zeta(n, alpha * g * h)
    for g in G:
        for h in G:
            assert abs(a[(g + h) % n] * pair(g, h) - a[g] * a[h]) < 1e-9, "need n even for this a"
    chi = lambda t, g: zeta(n, e[t] * g)
    gam = lambda t: sum(a[g] * chi(t, g) for g in G) / math.sqrt(n)
    c = []
    for t in L:
        gm = gam(t)
        assert abs(abs(gm) - 1) < 1e-9
        base = gm ** (-1 / 3)
        c.append(base * zeta(3, cidx[t]))
    for t in L:
        assert abs(c[t] - c[bar[t]]) < 1e-9, "c_t must equal c_tbar"
    idx = list(itertools.product(L, repeat=4))
    var = [(x, g) for x in idx for g in G]
    par = {v: v for v in var}
    def find(v):
        while par[v] != v:
            par[v] = par[par[v]]; v = par[v]
        return v
    def union(u, v):
        a_, b_ = find(u), find(v)
        if a_ != b_: par[a_] = b_
    b = bar
    for (r, s, t, u) in idx:
        for g in G:
            union(((r, s, t, u), g), ((t, b[s], r, b[u]), (-g) % n))
            union(((r, s, t, u), g), ((b[r], u, b[t], s), (-g) % n))
            union(((r, s, t, u), g), ((b[t], b[u], b[r], b[s]), g))
    zero = set()
    for (r, s, t, u) in idx:
        for g in G:
            if (e[r] + e[s] - e[t] - e[u]) % n != 0:
                zero.add(((r, s, t, u), g))
            if (b[t], b[u], b[r], b[s]) == (r, s, t, u):
                if (e[r] + e[s]) * g % n != 0:
                    zero.add(((r, s, t, u), g))
    zroots = {find(v) for v in zero}
    roots = sorted({find(v) for v in var if find(v) not in zroots})
    col = {r_: i for i, r_ in enumerate(roots)}
    def cvar(v):
        r_ = find(v)
        return col.get(r_)
    nv = len(roots)
    eqA, eqb = [], []
    def addrow(terms, rhs):
        row = [F(0)] * nv
        for v, cf in terms:
            j = cvar(v)
            if j is not None: row[j] += cf
        eqA.append(row); eqb.append(rhs)
    for g in G:
        for s in L:
            for u in L:
                addrow([(((r, s, t, u), g), 1) for r in L for t in L],
                       F(1, n) - (tval if (g == 0 and s == u) else 0))
        for r in L:
            for t in L:
                addrow([(((r, s, t, u), g), 1) for s in L for u in L],
                       F(1, n) - (tval if (g == 0 and r == t) else 0))
    phi = lambda x: (x[1], b[x[2]], b[x[0]], x[3])
    for x in idx:
        y = phi(x)
        addrow([((x, g), 1) for g in G] + [((y, g), -1) for g in G], F(0))
    ineqs = []  # rows: sum cf*w <= 0
    def supp(x):
        return [g for g in G if cvar((x, g)) is not None]
    for x in idx:
        if all(cvar((x, g)) is None for g in G):
            continue
        r, s, t, u = x
        if use_fourier_fix and phi(x) == x:
            # eigenprojector of R_u
            def Rf(f):
                return [ (c[u] * a[g] * chi(u, g)).conjugate() * sum(pair(g, h) * f[h] for h in G) / math.sqrt(n) for g in G]
            P = [[0] * n for _ in G]
            for h in G:
                f = [1 if g == h else 0 for g in G]
                f1 = Rf(f); f2 = Rf(f1)
                for g in G:
                    P[g][h] = (f[g] + f1[g] + f2[g]) / 3
            # sanity R^3 = 1
            f = [zeta(7, g) for g in G]; f3 = Rf(Rf(Rf(f)))
            assert max(abs(f3[g] - f[g]) for g in G) < 1e-9, "R_u^3 != 1"
            for g in G:
                pg = P[g][g].real
                if pg < 1e-9:
                    ineqs.append([((x, g), F(1))])  # w <= 0
                else:
                    ineqs.append([((x, g), F(1))] + [((x, h), -qbound(pg)) for h in G])
        if use_uncert:
            S = supp(phi(x))
            if len(S) < n:
                for g in G:
                    ineqs.append([((x, g), F(1))] + [((x, h), -F(len(S), n)) for h in G])
    # map inequalities to column space and dedupe
    seenrows = set(); ineq_rows = []
    for terms in ineqs:
        row = {}
        for v, cf in terms:
            j = cvar(v)
            if j is not None: row[j] = row.get(j, F(0)) + cf
        key = tuple(sorted((j, c_) for j, c_ in row.items() if c_ != 0))
        if not key or key in seenrows: continue
        if all(c_ <= 0 for _, c_ in key): continue
        seenrows.add(key); ineq_rows.append(key)
    nslack = len(ineq_rows)
    A = [row + [F(0)] * nslack for row in eqA]
    bb = list(eqb)
    for i, key in enumerate(ineq_rows):
        row = [F(0)] * (nv + nslack)
        for j, cf in key: row[j] += cf
        row[nv + i] = F(1)
        A.append(row); bb.append(F(0))
    return A, bb, nv


def reduce_rows(A, b):
    # Gaussian elimination keeping consistency; returns independent rows or None if inconsistent
    M = [list(r) + [bi] for r, bi in zip(A, b)]
    m, n = len(M), len(M[0]) - 1
    rows = []
    piv_rows = []
    r = 0
    for cidx in range(n):
        p = next((i for i in range(r, m) if M[i][cidx] != 0), None)
        if p is None: continue
        M[r], M[p] = M[p], M[r]
        pv = M[r][cidx]
        M[r] = [x / pv for x in M[r]]
        for i in range(m):
            if i != r and M[i][cidx] != 0:
                f = M[i][cidx]
                M[i] = [x - f * y for x, y in zip(M[i], M[r])]
        r += 1
    for i in range(r, m):
        if M[i][n] != 0:
            return None
    return [row[:n] for row in M[:r]], [row[n] for row in M[:r]]


def simple_bracket(n, k):
    D = (n*k)**2 + 4*n
    d = ((n*k) + math.sqrt(D)) / 2
    t = 1 / d
    return F(math.floor(t * 10**7), 10**7), F(math.floor(t * 10**7) + 1, 10**7)


def decide(n, k, e, bar, eps_t, alpha, cidx, **kw):
    tlo, thi = simple_bracket(n, k)
    out = []
    for tv in (tlo, thi):
        A, b, nv = build(n, k, e, bar, eps_t, alpha, cidx, tv, **kw)
        red = reduce_rows(A, b)
        if red is None:
            return 'excluded(linear)'
        A2, b2 = red
        res = feasible(A2, b2)
        out.append(res[0])
        if res[0] == 'infeasible':
            return 'excluded(LP)'
    return 'survives'


def discrete_data(n, k, eps, e, bar):
    """eps_t choices (fixed by basis normalisation) and rotation phase choices c_t (c_t = c_tbar)."""
    L = list(range(k))
    eps_t = [1] * k
    if eps == -1:
        for t in L:
            if bar[t] > t: eps_t[t], eps_t[bar[t]] = 1, -1
    reps = [t for t in L if bar[t] >= t]
    seen = set()
    for choice in itertools.product(range(3), repeat=len(reps)):
        cidx = [0] * k
        for t, ch in zip(reps, choice):
            cidx[t] = ch; cidx[bar[t]] = ch
        key = tuple(sorted(zip(e, cidx, [bar[t] == t for t in L])))
        yield eps_t, cidx


if __name__ == '__main__':
    n, k = int(sys.argv[1]), int(sys.argv[2])
    only_lin_survivors = True
    for eps, e, bar in patterns(n, k):
        for alpha in [al for al in range(1, n) if math.gcd(al, n) == 1]:
            results = {}
            for eps_t, cidx in discrete_data(n, k, eps, e, bar):
                try:
                    st = decide(n, k, e, bar, eps_t, alpha, cidx)
                except AssertionError as ex:
                    st = 'skip:' + str(ex)
                results[tuple(cidx)] = st
            surv = [c for c, s in results.items() if s == 'survives']
            print(eps, e, bar, 'alpha', alpha, 'survivors', len(surv), 'of', len(results), surv[:6], flush=True)
