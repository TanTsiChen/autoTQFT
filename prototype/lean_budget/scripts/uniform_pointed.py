#!/usr/bin/env python3
"""Exploratory: k-uniform (bound-form) certificates for fixed s.

Asymptotic LP: maximize  -(y1+y3) - N sqrt(s) (y2 + t y4)  subject to the bound-form local
constraints (profile of 2 and the primes of s, all other primes scaled by |tau| <= 1/B).
A value > N^2 - 1 means that one certificate works for all large k with squarefree part s.
"""
import sys, math
from fractions import Fraction as Fr
import pair_certificate as P

def wPg(s):
    Pg = sorted(p for p in P.factor(s) if p != 2)
    so = 1
    for p in Pg: so *= p
    sgn = 1 if so % 4 == 1 else -1
    w = {1: "one", -1: "i", 2: "r2", -2: "rm2"}[int(Fr(s, sgn * so))]
    return w, Pg

def Bof(Pg):
    q = 3
    while True:
        if all(q % d for d in range(2, q)) and q not in Pg:
            return q - 1
        q += 2

def feats(s):
    w, Pg = wPg(s)
    B = Bof(Pg)
    C = sorted(set(P.profile(w, Pg, [])))
    F = list(C) + [tuple(v / B for v in c) for c in C] + [tuple(-v / B for v in c) for c in C]
    return w, Pg, B, sorted(set(F))

def asym(s, N, t, prec=10**6):
    w, Pg, B, F = feats(s)
    r = Fr(int(math.isqrt(s * prec * prec)), prec)
    m = (Fr(-1), -N * r, Fr(-1), -N * r * t)
    lam, val = P.simplex_max(F, m, box=Fr(10**4))
    return lam, val

if __name__ == "__main__":
    N = int(sys.argv[1]); t = int(sys.argv[2])
    for s in map(int, sys.argv[3:]):
        lam, val = asym(s, N, t)
        print(s, float(val), N * N - 1, [str(x) for x in lam])
