"""Main-workflow check of the C138 term templates (C/FLAGSHIP_C13x.md eq. (4), C/results/r10/c138_terms.json).

Independent of C's scripts. Each template {dims, entries [[out], [in], coords]} is a matrix on <= 3 sites with
coordinates in the power basis of t (t^4 + t^2 = 1, t > 0). Checks: every support has at most three sites of
dimension <= 4; every template is a REAL orthogonal projector (P = P^T, P^2 = P) to 1e-12; reports ranks.
Also checks exactly (sympy, minimal polynomial reduction) that P^2 - P = 0 and P - P^T = 0 hold in Q(t).
Does NOT check the face identity, the four-state vacuum, the gap 451J/10000 or the category.
"""
import json
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np
import sympy as sp

ROOT = Path(__file__).resolve().parent.parent
d = json.loads((ROOT / "C/results/r10/c138_terms.json").read_text())
assert d["field"].startswith("t^4+t^2=1")
tt = sp.symbols("t")
minpoly = tt ** 4 + tt ** 2 - 1
tnum = float(sp.sqrt((sp.sqrt(5) - 1) / 2))


def index(idx, dims):
    k = 0
    for i, n in zip(idx, dims):
        assert 0 <= i < n
        k = k * n + i
    return k


ok = True
for name, T in d["costs"].items():
    dims = T["dims"]
    assert len(dims) <= 3 and max(dims) <= 4
    D = int(np.prod(dims))
    P = np.zeros((D, D))
    Ps = sp.zeros(D, D)
    for out, inn, coords in T["entries"]:
        o, i = index(out, dims), index(inn, dims)
        P[o, i] += sum(float(Fraction(c)) * tnum ** k for k, c in enumerate(coords))
        Ps[o, i] += sum(sp.Rational(str(Fraction(c))) * tt ** k for k, c in enumerate(coords))
    herm = np.abs(P - P.T).max()
    idem = np.abs(P @ P - P).max()
    rank = int(round(np.trace(P)))
    nz = [(r, c) for r in range(D) for c in range(D) if Ps[r, c] != 0]
    E1 = (Ps * Ps - Ps).applyfunc(lambda e: sp.rem(sp.expand(e), minpoly, tt))
    E2 = (Ps - Ps.T).applyfunc(lambda e: sp.rem(sp.expand(e), minpoly, tt))
    exact = E1.is_zero_matrix and E2.is_zero_matrix
    good = herm < 1e-12 and idem < 1e-12 and exact
    ok &= good
    print(f"{name:12s} dims {dims} rank {rank:3d} |P-P^T| {herm:.1e} |P^2-P| {idem:.1e} exact {exact}")
print("templates", len(d["costs"]), "penalty templates", d["penalty"], "ratio", d["ratio"])
print("PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
