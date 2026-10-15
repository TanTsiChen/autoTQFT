#!/usr/bin/env python3
"""Exploratory driver: which pairs (N, k) of `budget_core` survive the first-moment (FM) and
two-moment (TM) theorems, and which of those get an exact two-moment dual certificate from
`pair_certificate.py` (checked afterwards by the Lean kernel)?

Usage: frontier_certs.py NMAX KMAX
"""
import sys
from fractions import Fraction as Fr
import pair_certificate as P


def cost(s):
    h = 1
    for p in P.factor(s):
        h *= 2 if p == 2 else p - 1
    return h


def joint_cost(s):
    rho = Fr(1)
    for p in P.factor(s):
        if p != 2:
            rho *= Fr(-1, p - 1)
    if s % 2 == 0:
        return Fr(1)
    if s % 4 == 1:
        return 1 + max(Fr(0), -2 * rho)
    return 1 + max(Fr(0), rho)


def fm_tm(N, k):
    kap, s, f, w, Pg, Pe = P.data(N, k)
    fm = s > 1 and 4 * N ** 3 + (N * N - 1) * kap * kap < cost(s) * kap * f * N
    tm = s > 1 and joint_cost(s) * (4 * N ** 3 + (N * N - 1) * kap * kap) < \
        cost(s) * kap * f * N + 2 * kap * kap
    return fm or tm


if __name__ == "__main__":
    NM, KM = int(sys.argv[1]), int(sys.argv[2])
    for N in range(3, NM + 1):
        for k in range(3, KM + 1):
            if N % 2 == 1 and k % 2 == 1:
                continue
            if fm_tm(N, k):
                continue
            r = P.certify(N, k, verbose=False)
            status = "CERT" if not r["failed"] else "LP-feasible"
            print(N, k, r["s"], r["f"], r["w"], r["Pg"], r["Pe"], status, len(r["certs"]),
                  [(e, n, t) for e, n, t, _ in r["failed"]][:4], flush=True)
