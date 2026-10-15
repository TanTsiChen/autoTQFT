#!/usr/bin/env python3
"""Exploratory (not kernel-checked): per-pair two-moment LP for a pointed integral part,
where t2 = T = #{g in G : g^2 = 1} is known exactly.  For each (N, k) prints the minimal T
from which every branch (eps, nu) with t2 = T has a certificate (so that pointed K with at
least that many self-dual objects are excluded), or 'none'.
Usage: pointed_T_scan.py N k [k ...]
"""
import sys
from fractions import Fraction as Fr
import pair_certificate as P

def closed_T(N, k):
    kap, s, f, w, Pg, Pe = P.data(N, k)
    if s == 1:
        return None, None
    feats = sorted(set(P.profile(w, Pg, Pe)))
    Wm = 2 * N + Fr((N * N - 1) * k * k, 2)
    res = {}
    for T in range(2 if N % 2 == 0 else 1, N + 1, 2):
        ok = True
        for eps in (1, -1):
            for nu in (1, -1):
                m = P.moment(N, k, f, s, eps, nu, T)
                lam, val = P.simplex_max(feats, m)
                if not val > Wm:
                    ok = False
        res[T] = ok
    return s, res

if __name__ == "__main__":
    N = int(sys.argv[1])
    for k in map(int, sys.argv[2:]):
        s, res = closed_T(N, k)
        if res is None:
            print(N, k, "s=1"); continue
        bad = [T for T, ok in res.items() if not ok]
        print(N, k, "s=%d" % s, "open T:", bad)
