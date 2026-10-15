#!/usr/bin/env python3
"""Exploratory (NOT machine-checked): which (N, k) of `budget_core` are excluded by the
parametric first-moment theorem `isEmpty_centreDataEven_of_firstMoment`?

Criterion: kappa = N k, kappa^2 + 4N = f^2 s with s squarefree > 1, H(s) = prod_{p | s} H_p
(H_2 = 2, H_p = p - 1), and 4 N^3 + (N^2 - 1) kappa^2 < H(s) kappa f N.
Pairs with N, k both odd are excluded separately (`CentreData.kappa_eq_N`).

Usage: first_moment_frontier.py NMAX KMAX
"""
import sys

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

def sqfree_part(n):
    s, r = 1, 1
    for p, e in factor(n).items():
        if e % 2:
            s *= p
        r *= p ** (e // 2)
    return s, r

def cost(s):
    h = 1
    for p in factor(s):
        h *= 2 if p == 2 else p - 1
    return h

def excluded(N, k):
    kap = N * k
    s, f = sqfree_part(kap * kap + 4 * N)
    return s > 1 and 4 * N ** 3 + (N * N - 1) * kap * kap < cost(s) * kap * f * N, s, f

if __name__ == "__main__":
    NM, KM = int(sys.argv[1]), int(sys.argv[2])
    tot = exc = 0
    surv = []
    for N in range(2, NM + 1):
        for k in range(3, KM + 1):
            if N % 2 == 1 and k % 2 == 1:
                continue
            tot += 1
            ok, s, f = excluded(N, k)
            if ok:
                exc += 1
            else:
                surv.append((N, k, s))
    print(f"pairs {tot}, excluded by the first moment {exc}, surviving {len(surv)}")
    print("first survivors (N, k, s):", surv[:40])
