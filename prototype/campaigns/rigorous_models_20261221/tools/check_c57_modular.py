"""Main-workflow check of the C57 category identification (C/FLAGSHIP_C57.md, C/results/r4/c57_nfr.json).

Independent of C's scripts and of the package verifier: from the supplied N and R only,
compute Perron-Frobenius dimensions, twists theta_a = sum_c (d_c/d_a) R^{aa}_c, the S-matrix
S_ab = D^-1 sum_c N_{a* b}^c theta_c/(theta_a theta_b) d_c, and check
  - S symmetric and unitary, (ST)^3 = (p+/D) S^2, S^2 = charge conjugation;
  - central charge from the Gauss sum p+/D = exp(2 pi i c/8);
  - the (dimension, twist) multiset against the c = 1 reflection orbifold U(1)_16/Z2
    (DVVV): four dim-1 bosons (h = 0, 1, 2, 2), seven dim-2 fields h = k^2/32 (k = 1..7),
    two twist fields h = 1/16 and two h = 9/16 of dimension sqrt(8);
  - consistency of F: |F^{a a* a}_a[1,1]| = 1/d_a.
Field: x^32 + 1, root_index (one-based, (Re, Im) lexicographic) 32 = exp(i pi/32); values are
power-basis coordinates.  Arithmetic in binary64 (a check, not a proof).
"""
import json
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
D = json.load(open(ROOT / "C/results/r4/c57_nfr.json"))
coeffs = D["coefficient_field"]["coeffs"]
roots = np.roots(coeffs[::-1])
order = sorted(range(len(roots)), key=lambda i: (round(roots[i].real, 12), round(roots[i].imag, 12)))
x = roots[order[D["coefficient_field"]["root_index"] - 1]]


def val(v):
    if "rat" in v:
        return float(Fraction(*v["rat"]))
    return sum(float(Fraction(*c)) * x ** k for k, c in enumerate(v["coordinates"]))


labels = D["labels"]
L = {a: i for i, a in enumerate(labels)}
n = len(labels)
N = np.zeros((n, n, n), dtype=int)
for a, b, c, m in D["N"]:
    N[L[a], L[b], L[c]] = m
unit = L[D["unit"]]
dual = [int(np.nonzero(N[a, :, unit])[0][0]) for a in range(n)]
# Perron-Frobenius dimensions
w, v = np.linalg.eig(sum(N[a] for a in range(n)).astype(float))
pf = np.abs(np.real(v[:, np.argmax(np.real(w))]))
d = pf / pf[unit]
for a in range(n):  # exact eigen-check d_a d_b = sum_c N d_c
    for b in range(n):
        assert abs(d[a] * d[b] - N[a, b] @ d) < 1e-9
R = {tuple(L[t] for t in k.split("|")): val(v) for k, v in D["R"].items()}
Fv = {tuple(L[t] for t in k.split("|")): val(v) for k, v in D["F"].items()}
def Rget(a, b, c):
    if a == unit or b == unit:  # unit entries are omitted from the file: R^{1b}_b = R^{a1}_a = 1
        return 1.0 if N[a, b, c] else 0.0
    return R.get((a, b, c), 0)


theta = np.array([sum(d[c] / d[a] * Rget(a, a, c) for c in range(n)) for a in range(n)])
Dtot = np.sqrt((d ** 2).sum())
S = np.zeros((n, n), dtype=complex)
for a in range(n):
    for b in range(n):
        S[a, b] = sum(N[dual[a], b, c] * theta[c] / (theta[a] * theta[b]) * d[c] for c in range(n)) / Dtot
T = np.diag(theta)
C = np.zeros((n, n))
for a in range(n):
    C[a, dual[a]] = 1
pplus = (d ** 2 * theta).sum()
ph = pplus / Dtot
c_central = (np.angle(ph) / (2 * np.pi) * 8) % 8
res = {
    "|theta|-1": np.abs(np.abs(theta) - 1).max(),
    "S-S^T": np.abs(S - S.T).max(),
    "S S^dag - 1": np.abs(S @ S.conj().T - np.eye(n)).max(),
    "S^2 - C": np.abs(S @ S - C).max(),
    "(ST)^3 - p S^2": np.abs(np.linalg.matrix_power(S @ T, 3) - ph * S @ S).max(),
    "|p+|/D - 1": abs(abs(ph) - 1),
}
fcheck = 0.0
for a in range(n):
    key = (a, dual[a], a, a, unit, unit)
    if a == unit:
        continue
    if key in Fv:
        fcheck = max(fcheck, abs(abs(Fv[key]) - 1 / d[a]))
    else:
        fcheck = max(fcheck, 1.0)
h = np.mod(np.angle(theta) / (2 * np.pi), 1)
got = sorted((round(float(d[a]), 9), round(float(h[a]), 9)) for a in range(n))
r8 = np.sqrt(8)
target = sorted([(1.0, 0.0)] * 4
                + [(2.0, round((k * k / 32) % 1, 9)) for k in range(1, 8)]
                + [(round(r8, 9), round(1 / 16, 9))] * 2 + [(round(r8, 9), round(9 / 16, 9))] * 2)
print("labels", labels)
print("dims", np.round(d, 6).tolist())
print("h", np.round(h, 6).tolist())
print("D^2 =", round(Dtot ** 2, 9), "central charge mod 8 =", round(c_central, 9))
for k, vv in res.items():
    print(f"{k}: {vv:.2e}")
print(f"F^(a a* a)_a[1,1] vs 1/d_a: {fcheck:.2e}")
print("(d, h) multiset equals U(1)_16/Z2 orbifold:", got == target)
if got != target:
    print(" got   ", got)
    print(" target", target)
ok = all(vv < 1e-9 for vv in res.values()) and fcheck < 1e-9 and got == target and abs(c_central - 1) < 1e-9
print("PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
