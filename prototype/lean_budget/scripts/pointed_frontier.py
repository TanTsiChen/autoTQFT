#!/usr/bin/env python3
"""Exploratory scan (not kernel-checked): which pointed (N, k) survive the two uniform
Gauss criteria proved in Lean,

  first moment  (no_sphericalRealization_of_firstMoment):  4N + (N^2-1)k^2 < H(s) f k
  t2-moment     (no_sphericalRealization_pointed_of_tMoment): 4N + (N^2-1)k^2 < H(s) f (kT - 2)

with T = #{g in G : g^2 = 1} (T = 1 for odd N, T >= 2 for even N; T = 2 is the worst case,
attained by cyclic G).  kappa = N k, kappa^2 + 4N = f^2 s, s squarefree.
Usage: pointed_frontier.py Nmax kmax T  (T = 0 means T = 1 for odd N and 2 for even N)
"""
import sys
from math import isqrt
from pair_certificate import factor

def sf(n):
    s, f = 1, 1
    for p, e in factor(n).items():
        if e % 2: s *= p
        f *= p ** (e // 2)
    return s, f

def H(s):
    r = 1
    for p in factor(s):
        r *= 2 if p == 2 else p - 1
    return r

def beats(lhs, H_, f, m):
    # lhs < H f m  with lhs > 0
    return m > 0 and lhs < H_ * f * m

def survivors(Nmax, kmax, Tfix):
    out = []
    for N in range(2, Nmax + 1):
        for k in range(3, kmax + 1):
            if N % 2 == 1 and k % 2 == 1:
                continue
            T = Tfix if Tfix else (1 if N % 2 else 2)
            s, f = sf((N * k) ** 2 + 4 * N)
            if s == 1:
                continue
            lhs = 4 * N + (N * N - 1) * k * k
            h = H(s)
            if beats(lhs, h, f, k) or beats(lhs, h, f, k * T - 2):
                continue
            out.append((N, k, s))
    return out

if __name__ == "__main__":
    Nmax, kmax, T = map(int, sys.argv[1:4])
    sv = survivors(Nmax, kmax, T)
    print(len(sv))
    for x in sv: print(*x)
