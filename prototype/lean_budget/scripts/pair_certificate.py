#!/usr/bin/env python3
"""Exploratory generator of dual certificates for `PairCertificate.lean`.

The certificates it prints are re-checked by the Lean kernel (`decide +kernel`), so nothing
here needs to be trusted.

For a pair (N, k) of `budget_core` (kappa = N k, kappa^2 + 4 N = f^2 s, s squarefree) the
coordinates of a root of unity y are the 4-tuples
    c(y) = (T y, T(y g), T(y^2), T(y^2 g)),
T the normalized trace and g = w * prod_{p | s odd} g_p (Gauss sums).  By multiplicativity of T
over coprime parts, c(y) is a componentwise product of local tuples, one for the 2-part, one
for each odd prime of s and one for each other Cauchy prime (`EvenCert.PairCert.profL`, mirrored
by `profile` below).

A certificate is lam in Q^4 with lam . c <= 1 for every tuple c and, on a branch
(eps, nu, t),
    lam . m > W,  m = (-k^2/2, -k f eps s/2, -k^2/2, eps f s (nu - k t/2)),
    W = 2N + (N^2 - 1) k^2 / 2.
The dual LP max lam . m s.t. lam . c <= 1 (with a box) is solved exactly.

Usage: pair_certificate.py N k
"""
import sys
from fractions import Fraction as Fr


def factor(n):
    f, d = {}, 2
    while d * d <= n:
        while n % d == 0:
            f[d] = f.get(d, 0) + 1
            n //= d
        d += 1
    if n > 1:
        f[n] = f.get(n, 0) + 1
    return f


def leg(p, a):
    a %= p
    if a == 0:
        return 0
    return 1 if pow(a, (p - 1) // 2, p) == 1 else -1


def tr16(n):
    n %= 16
    return Fr(1) if n == 0 else (Fr(-1) if n == 8 else Fr(0))


W_LISTS = {"one": [(1, 0)], "i": [(1, 4)], "r2": [(1, 2), (1, 14)], "rm2": [(1, 2), (1, 6)]}
W_SQ = {"one": 1, "i": -1, "r2": 2, "rm2": -2}


def trW(w, n):
    return sum((c * tr16(n + e) for c, e in W_LISTS[w]), Fr(0))


def loc2(w):
    L = [(Fr(0),) * 4]
    for j in range(16):
        L.append((tr16(j), trW(w, j), tr16(2 * j), trW(w, 2 * j)))
    return L


def locG(p):
    a, b, l = Fr(-1, p - 1), Fr(p, p - 1), leg(p, 2)
    return [(Fr(1), Fr(0), Fr(1), Fr(0)), (Fr(0),) * 4, (a, b, a, l * b), (a, -b, a, -l * b)]


def locE(q):
    c = Fr(-1, q - 1)
    return [(Fr(1),) * 4, (Fr(0),) * 4, (c,) * 4]


def mulL(A, B):
    return [tuple(x * y for x, y in zip(a, b)) for a in A for b in B]


def profile(w, Pg, Pe):
    acc = loc2(w)
    for p in reversed(Pg):
        acc = mulL(locG(p), acc)
    for q in reversed(Pe):
        acc = mulL(locE(q), acc)
    return acc


def data(N, k):
    kap = N * k
    disc = kap * kap + 4 * N
    fac = factor(disc)
    s = 1
    f = 1
    for p, e in fac.items():
        if e % 2:
            s *= p
        f *= p ** (e // 2)
    Pg = sorted(p for p in factor(s) if p != 2)
    so = 1
    for p in Pg:
        so *= p
    sgn = 1 if so % 4 == 1 else -1
    two = s // so  # 1 or 2
    target = Fr(s, sgn * so)
    w = {1: "one", -1: "i", 2: "r2", -2: "rm2"}[int(target)]
    assert W_SQ[w] * sgn * so == s and two in (1, 2)
    Pe = sorted(p for p in factor(N * disc) if p != 2 and s % p != 0)
    return kap, s, f, w, Pg, Pe


def simplex_max(C, m, box=Fr(10 ** 6)):
    """max m.x s.t. C x <= 1, |x_i| <= box; exact, Bland's rule.  x = xp - xn."""
    d = len(m)
    rows = []
    for c in C:
        rows.append(list(c) + [-v for v in c] + [Fr(1)])
    for i in range(d):
        e = [Fr(0)] * (2 * d)
        e[i] = Fr(1)
        rows.append(e + [box])
        e = [Fr(0)] * (2 * d)
        e[d + i] = Fr(1)
        rows.append(e + [box])
    nrow = len(rows)
    nv = 2 * d
    # tableau: vars (nv) + slacks (nrow), rhs
    tab = []
    for i, r in enumerate(rows):
        tab.append(r[:nv] + [Fr(1) if j == i else Fr(0) for j in range(nrow)] + [r[nv]])
    basis = [nv + i for i in range(nrow)]
    cost = list(m) + [-v for v in m] + [Fr(0)] * nrow
    ncol = nv + nrow
    while True:
        # reduced costs
        cb = [cost[b] for b in basis]
        enter = None
        for j in range(ncol):
            if j in basis:
                continue
            rc = cost[j] - sum(cb[i] * tab[i][j] for i in range(nrow) if tab[i][j] != 0)
            if rc > 0:
                enter = j
                break
        if enter is None:
            break
        best, leave = None, None
        for i in range(nrow):
            if tab[i][enter] > 0:
                ratio = tab[i][ncol] / tab[i][enter]
                if best is None or ratio < best or (ratio == best and basis[i] < basis[leave]):
                    best, leave = ratio, i
        piv = tab[leave][enter]
        tab[leave] = [v / piv for v in tab[leave]]
        for i in range(nrow):
            if i != leave and tab[i][enter] != 0:
                fct = tab[i][enter]
                tab[i] = [a - fct * c for a, c in zip(tab[i], tab[leave])]
        basis[leave] = enter
    x = [Fr(0)] * nv
    for i, b in enumerate(basis):
        if b < nv:
            x[b] = tab[i][ncol]
    lam = [x[i] - x[d + i] for i in range(d)]
    return lam, sum(a * b for a, b in zip(lam, m))


def branches(N):
    for eps in (1, -1):
        for nu in (1, -1):
            for t in range(-N, N + 1):
                if (N % 2 == 1 and t == 1) or (N % 2 == 0 and t % 2 == 0):
                    yield eps, nu, t


def moment(N, k, f, s, eps, nu, t):
    return (Fr(-k * k, 2), Fr(-k * f * eps * s, 2), Fr(-k * k, 2), eps * f * s * (nu - Fr(k * t, 2)))


def certify(N, k, verbose=True):
    kap, s, f, w, Pg, Pe = data(N, k)
    feats = sorted(set(profile(w, Pg, Pe)))
    Wm = 2 * N + Fr((N * N - 1) * k * k, 2)
    certs = []
    failed = []
    for (eps, nu, t) in branches(N):
        m = moment(N, k, f, s, eps, nu, t)
        if any(sum(a * b for a, b in zip(c, m)) > Wm for c in certs):
            continue
        lam, val = simplex_max(feats, m)
        if val > Wm:
            # simplify: round to small denominators keeping validity
            certs.append(tuple(lam))
        else:
            failed.append((eps, nu, t, val))
    if verbose:
        print(f"(N,k)=({N},{k}) kappa={kap} s={s} f={f} w={w} Pg={Pg} Pe={Pe} #feats={len(feats)}"
              f" W={Wm}")
        print("certs:", certs)
        print("uncovered branches:", [(e, n, t) for e, n, t, _ in failed])
    return dict(N=N, k=k, kap=kap, s=s, f=f, w=w, Pg=Pg, Pe=Pe, certs=certs, failed=failed)


def lean_q(x):
    x = Fr(x)
    if x.denominator == 1:
        return f"{x.numerator}"
    return f"{x.numerator}/{x.denominator}"


if __name__ == "__main__":
    r = certify(int(sys.argv[1]), int(sys.argv[2]))
    if not r["failed"]:
        print("[" + ", ".join("(" + ", ".join(lean_q(v) for v in c) + ")" for c in r["certs"]) + "]")
