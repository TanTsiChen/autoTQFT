#!/usr/bin/env python3
"""Exploratory generator of dual certificates with an extra coordinate T(y^J)
(`PairCertificateJ.lean`).  The certificates are re-checked by the Lean kernel.

Five coordinates of a root of unity y:  (T y, T(y g), T(y^2), T(y^2 g), T(y^J)).
Local tuples: as in pair_certificate.py, extended by the local value of T(v^J).
The fifth moment coordinate is T(P_J) = -k^2/2 (valid when some odd p | s does not divide J:
nu_J is a sum of J-th roots of unity, and T(g * z) = 0 for z in their span).

Usage: pair_certificate_j.py N k J
"""
import sys
from fractions import Fraction as Fr
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import pair_certificate as pc


def hiJ(p, J, a):
    if J % p == 0:
        if J % (p * p) == 0:
            return [Fr(0), a, Fr(1)]
        return [Fr(0), a]
    return [Fr(0)]


def loc2J(w, J):
    L = [(Fr(0),) * 4 + (x,) for x in ([Fr(0), Fr(-1), Fr(1)] if J % 8 == 0 else [Fr(0)])]
    for j in range(16):
        L.append((pc.tr16(j), pc.trW(w, j), pc.tr16(2 * j), pc.trW(w, 2 * j), pc.tr16(J * j)))
    return L


def locGJ(p, J):
    a, b, l = Fr(-1, p - 1), Fr(p, p - 1), pc.leg(p, 2)
    c1 = Fr(1) if J % p == 0 else a
    L = [(Fr(1), Fr(0), Fr(1), Fr(0), Fr(1)), (a, b, a, l * b, c1), (a, -b, a, -l * b, c1)]
    L += [(Fr(0),) * 4 + (x,) for x in hiJ(p, J, a)]
    return L


def locEJ(q, J):
    c = Fr(-1, q - 1)
    c1 = Fr(1) if J % q == 0 else c
    return [(Fr(1),) * 5, (c, c, c, c, c1)] + [(Fr(0),) * 4 + (x,) for x in hiJ(q, J, c)]


def profileJ(w, Pg, Pe, J):
    acc = loc2J(w, J)
    for p in reversed(Pg):
        acc = pc.mulL(locGJ(p, J), acc)
    for q in reversed(Pe):
        acc = pc.mulL(locEJ(q, J), acc)
    return acc


def certifyJ(N, k, J, verbose=True):
    kap, s, f, w, Pg, Pe = pc.data(N, k)
    ok = J >= 1 and any(J % p for p in Pg)
    if not ok:
        return None
    feats = sorted(set(profileJ(w, Pg, Pe, J)))
    Wm = 2 * N + Fr((N * N - 1) * k * k, 2)
    certs, failed = [], []
    for (eps, nu, tt) in pc.branches(N):
        m = pc.moment(N, k, f, s, eps, nu, tt) + (Fr(-k * k, 2),)
        if any(sum(a * b for a, b in zip(c, m)) > Wm for c in certs):
            continue
        lam, val = pc.simplex_max(feats, m)
        if val > Wm:
            certs.append(tuple(lam))
        else:
            failed.append((eps, nu, tt, val))
    if verbose:
        print(f"(N,k)=({N},{k}) J={J} kappa={kap} s={s} f={f} w={w} Pg={Pg} Pe={Pe} #feats={len(feats)} W={Wm}")
        print("certs:", certs)
        print("uncovered:", [(e, n, x) for e, n, x, _ in failed])
    return dict(N=N, k=k, J=J, kap=kap, s=s, f=f, w=w, Pg=Pg, Pe=Pe, certs=certs, failed=failed)


if __name__ == "__main__":
    r = certifyJ(int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]))
    if r and not r["failed"]:
        print("[" + ", ".join("(" + ", ".join(pc.lean_q(v) for v in c) + ")" for c in r["certs"]) + "]")
