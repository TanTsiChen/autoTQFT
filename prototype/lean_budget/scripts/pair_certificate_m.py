#!/usr/bin/env python3
"""Exploratory generator of dual certificates with extra coordinates T(y^J), J in Js
(`PairCertificateM.lean`, `PairExclusionM.lean`).  Everything printed is re-checked by the
Lean kernel, so nothing here needs to be trusted.

Coordinates of a root of unity y:  (T y, T(y g), T(y^2), T(y^2 g); T(y^J) for J in Js).
For a p-primary local factor v of order p^e the value T(v^J) is lv(p, p^e / gcd(p^e, J)),
lv(p, 1) = 1, lv(p, p) = -1/(p-1), lv(p, m) = 0 otherwise.  Local classes: as in
pair_certificate.py, with the class "order >= p^2" split by the exponent e in [2, E+1]
(2-part: e in [5, E+1]); classes e > E+1 coincide with E+1 when p^E divides no J.

Moment coordinate for each J: T(P_J) = -k^2/2, valid when some odd p | s does not divide J
(nu_J is a sum of J-th roots of unity, NS higher indicators Thm 5.1, and T(g z) = 0 on their
span).

Usage: pair_certificate_m.py N k
"""
import sys, itertools
from fractions import Fraction as Fr
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import pair_certificate as pc


def lv(p, m):
    if m == 1:
        return Fr(1)
    if m == p:
        return Fr(-1, p - 1)
    return Fr(0)


def gcd(a, b):
    while b:
        a, b = b, a % b
    return a


def jl(p, e, Js):
    return tuple(lv(p, p ** e // gcd(p ** e, J)) for J in Js)


def loc2M(w, Js, E):
    L = [((Fr(0),) * 4, jl(2, e, Js)) for e in range(E + 2) if 5 <= e]
    for j in range(16):
        L.append(((pc.tr16(j), pc.trW(w, j), pc.tr16(2 * j), pc.trW(w, 2 * j)),
                  tuple(pc.tr16(J * j) for J in Js)))
    return L


def high(p, Js, E):
    return [((Fr(0),) * 4, jl(p, e, Js)) for e in range(E + 2) if 2 <= e]


def locGM(p, Js, E):
    a, b, l = Fr(-1, p - 1), Fr(p, p - 1), pc.leg(p, 2)
    return [((Fr(1), Fr(0), Fr(1), Fr(0)), jl(p, 0, Js)), ((a, b, a, l * b), jl(p, 1, Js)),
            ((a, -b, a, -l * b), jl(p, 1, Js))] + high(p, Js, E)


def locEM(q, Js, E):
    c = Fr(-1, q - 1)
    return [((Fr(1),) * 4, jl(q, 0, Js)), ((c,) * 4, jl(q, 1, Js))] + high(q, Js, E)


def mulM(a, b):
    return (tuple(x * y for x, y in zip(a[0], b[0])), tuple(x * y for x, y in zip(a[1], b[1])))


def profM(w, Pg, Pe, Js, E):
    acc = loc2M(w, Js, E)
    for p in reversed(Pg):
        acc = [mulM(a, b) for a in locGM(p, Js, E) for b in acc]
    for q in reversed(Pe):
        acc = [mulM(a, b) for a in locEM(q, Js, E) for b in acc]
    return acc


def chooseE(Js, primes):
    E = 4
    while any(J % (p ** E) == 0 for J in Js for p in primes):
        E += 1
    return E


def certM(N, k, Js):
    kap, s, f, w, Pg, Pe = pc.data(N, k)
    E = chooseE(Js, [2] + Pg + Pe)
    feats = sorted(set(a + b for a, b in profM(w, Pg, Pe, Js, E)))
    Wm = 2 * N + Fr((N * N - 1) * k * k, 2)
    certs, failed = [], []
    for (eps, nu, tt) in pc.branches(N):
        m = pc.moment(N, k, f, s, eps, nu, tt) + tuple(Fr(-k * k, 2) for _ in Js)
        if any(sum(a * b for a, b in zip(c, m)) > Wm for c in certs):
            continue
        lam, val = pc.simplex_max(feats, m)
        if val > Wm:
            certs.append(tuple(lam))
        else:
            failed.append((eps, nu, tt))
    return dict(N=N, k=k, kap=kap, s=s, f=f, w=w, Pg=Pg, Pe=Pe, Js=Js, E=E, certs=certs,
                failed=failed, nfeat=len(feats))


def candidates(Pg, Pe):
    primes = [2] + Pg + Pe
    cands = set()
    for ex in itertools.product(*[range(5) if p == 2 else range(3) for p in primes]):
        if not Pg or all(ex[primes.index(p)] > 0 for p in Pg):
            continue
        J = 1
        for p, e in zip(primes, ex):
            J *= p ** e
        if J > 1:
            cands.add(J)
    return sorted(cands)


def search(N, k):
    kap, s, f, w, Pg, Pe = pc.data(N, k)
    Js = candidates(Pg, Pe)
    if not Js:
        return None
    r = certM(N, k, Js)
    if r['failed']:
        return r
    # drop the J whose coefficient vanishes in every certificate, then prune greedily
    while True:
        keep = [J for i, J in enumerate(Js) if any(c[4 + i] != 0 for c in r['certs'])]
        if len(keep) == len(Js) or not keep:
            break
        r2 = certM(N, k, keep)
        if r2['failed']:
            break
        Js, r = keep, r2
    i = 0
    while i < len(Js) and len(Js) <= 8:
        trial = Js[:i] + Js[i + 1:]
        if trial:
            r2 = certM(N, k, trial)
            if not r2['failed']:
                Js = trial
                r = r2
                continue
        i += 1
    return r


if __name__ == "__main__":
    r = search(int(sys.argv[1]), int(sys.argv[2]))
    if r is None:
        print("no candidate J")
    else:
        print({x: r[x] for x in ('N', 'k', 's', 'f', 'w', 'Pg', 'Pe', 'Js', 'E', 'failed', 'nfeat')})
        print("certs:", [tuple(pc.lean_q(v) for v in c) for c in r['certs']])
