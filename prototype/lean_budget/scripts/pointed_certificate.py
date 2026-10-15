#!/usr/bin/env python3
"""Certificates for `no_sphericalRealization_of_pairCertPointed` (PointedExclusion.lean).

Same LP as `pair_certificate.py`, but only the branches with t >= 1 need a certificate
(for a pointed integral part, t_2 = #self-dual objects of K >= 1).  The certificates are
re-checked by the Lean kernel, so nothing here needs to be trusted.

Usage: pointed_certificate.py N k
"""
import sys
from fractions import Fraction as Fr
import pair_certificate as P


def certify_pos(N, k):
    kap, s, f, w, Pg, Pe = P.data(N, k)
    feats = sorted(set(P.profile(w, Pg, Pe)))
    Wm = 2 * N + Fr((N * N - 1) * k * k, 2)
    certs, failed = [], []
    for (eps, nu, t) in P.branches(N):
        if t < 1:
            continue
        m = P.moment(N, k, f, s, eps, nu, t)
        if any(sum(a * b for a, b in zip(c, m)) > Wm for c in certs):
            continue
        lam, val = P.simplex_max(feats, m)
        if val > Wm:
            certs.append(tuple(lam))
        else:
            failed.append((eps, nu, t))
    return dict(N=N, k=k, kap=kap, s=s, f=f, w=w, Pg=Pg, Pe=Pe, certs=certs, failed=failed)


if __name__ == "__main__":
    r = certify_pos(int(sys.argv[1]), int(sys.argv[2]))
    print(r)
    print("[" + ", ".join("(" + ", ".join(P.lean_q(v) for v in c) + ")" for c in r["certs"]) + "]")
