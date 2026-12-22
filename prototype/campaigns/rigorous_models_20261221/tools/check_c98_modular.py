"""Main-workflow check of the C98 emergent theory (C/FLAGSHIP_C9x.md, C/results/r7/c98_modules.json).

Independent of C's scripts. Uses only N, R, the field table and the stated twist list of c98_modules.json:
  - field elements are sums (num/den) zeta^k, zeta = exp(2 pi i/144) (FLAGSHIP_C9x §7 convention);
  - PF dimensions from N; twists recomputed from R traces theta_a = sum_c (d_c/d_a) Tr R^{aa}_c and compared
    with the stated twist exponents (zeta^t);
  - S from N and theta; S symmetric unitary, S^2 = C, (ST)^3 = p S^2, Verlinde; c = 3/2 mod 8; D^2 = 576;
  - (d, h) multiset equals the Z3 cyclic permutation orbifold of Ising^3, built here from the Ising data and the
    standard permutation-orbifold formulas (untwisted orbits, diagonal objects with three charges, two twisted
    sectors with d = 4 d_a and h = h_a/3 + 1/18 + k/3);
  - primality: every fusion subcategory is enumerated; none proper and nontrivial is modular;
  - fusion multiplicity: max N and the number of triples with N = 2.
binary64 arithmetic: a check, not a proof.
"""
import json
import sys
from collections import Counter
from fractions import Fraction
from itertools import product
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
data = json.loads((ROOT / "C/results/r7/c98_modules.json").read_bytes())
zeta = np.exp(2j * np.pi / 144)
fval = [sum(float(Fraction(num, den)) * zeta ** k for k, num, den in e) for e in data["field"]]
n = len(data["twist"])
N = np.zeros((n, n, n), dtype=int)
for a, b, c, m in data["N"]:
    N[a, b, c] = m
unit = 0
assert all(N[unit, a, a] == 1 for a in range(n))
dual = [int(np.nonzero(N[a, :, unit])[0][0]) for a in range(n)]
w, v = np.linalg.eig(N.sum(axis=0).astype(float))
d = np.abs(np.real(v[:, np.argmax(np.real(w))]))
d = d / d[unit]
assert max(abs(d[a] * d[b] - N[a, b] @ d) for a in range(n) for b in range(n)) < 1e-9
dim2_ok = np.allclose(d ** 2, data["dim2"], atol=1e-9)

tr = np.zeros((n, n), dtype=complex)
seen = set()
for a, b, c, mu, nu, idx in data["R"]:
    if a == b and mu == nu:
        tr[a, c] += fval[idx]
        seen.add((a, c, mu))
missing = sum(1 for a in range(n) for c in range(n) for mu in range(N[a, a, c]) if (a, c, mu) not in seen)
theta = np.array([sum(d[c] / d[a] * tr[a, c] for c in range(n)) for a in range(n)])
theta_stated = zeta ** np.array(data["twist"])
twist_ok = np.abs(theta - theta_stated).max()

Dt = np.sqrt((d ** 2).sum())
S = np.array([[sum(N[dual[a], b, c] * d[c] * theta[c] for c in range(n)) / (theta[a] * theta[b] * Dt)
               for b in range(n)] for a in range(n)])
C = np.zeros((n, n))
for a in range(n):
    C[a, dual[a]] = 1
T = np.diag(theta)
p = (d ** 2 * theta).sum() / Dt
res = {
    "|theta - stated twist|": twist_ok,
    "S-S^T": np.abs(S - S.T).max(),
    "SS^dag-1": np.abs(S @ S.conj().T - np.eye(n)).max(),
    "S^2-C": np.abs(S @ S - C).max(),
    "(ST)^3-pS^2": np.abs(np.linalg.matrix_power(S @ T, 3) - p * S @ S).max(),
    "Verlinde": max(np.abs(S.conj().T @ N[a] @ S - np.diag(S[a] / S[unit])).max() for a in range(n)),
}
c8 = float(np.angle(p) / (2 * np.pi) * 8) % 8

# target: Z3 permutation orbifold of Ising^3 (Ising: 1, psi, sigma)
ising = [(1.0, Fraction(0)), (1.0, Fraction(1, 2)), (np.sqrt(2), Fraction(1, 16))]
target = []
orbits = {tuple(min((t[i:] + t[:i]) for i in range(3))) for t in product(range(3), repeat=3) if len(set(t)) > 1}
for t in orbits:
    target.append((3 * np.prod([ising[i][0] for i in t]), sum(ising[i][1] for i in t)))
for i in range(3):
    target += [(ising[i][0] ** 3, 3 * ising[i][1])] * 3
for _sector in range(2):
    for i in range(3):
        for k in range(3):
            target.append((4 * ising[i][0], ising[i][1] / 3 + Fraction(1, 18) + Fraction(k, 3)))
tgt = Counter((round(float(x), 6), (h % 1)) for x, h in target)
got = Counter((round(float(d[a]), 6), Fraction(data["twist"][a], 144) % 1) for a in range(n))


# primality: enumerate fusion subcategories (closures under fusion and duals), test modularity of each
def closure(s):
    s = set(s) | {unit}
    while True:
        new = set(s)
        for a in s:
            new.add(dual[a])
            for b in s:
                new.update(np.nonzero(N[a, b])[0].tolist())
        if new == s:
            return frozenset(s)
        s = new


subs = {closure([a]) for a in range(n)}
while True:
    more = {closure(x | y) for x in subs for y in subs} | subs
    if more == subs:
        break
    subs = more
modular_proper = []
for s in subs:
    if 1 < len(s) < n:
        idx = sorted(s)
        Ss = S[np.ix_(idx, idx)]
        if abs(np.linalg.det(Ss)) > 1e-8 and np.abs(Ss @ Ss.conj().T * (Dt ** 2) / sum(d[i] ** 2 for i in idx)
                                                   - np.eye(len(idx))).max() < 1e-8:
            modular_proper.append(len(s))

print("rank", n, "D^2", round(Dt ** 2, 6), "c mod 8", round(c8, 9), "max N", int(N.max()),
      "triples with N=2:", int((N == 2).sum()), "PF dims match dim2:", dim2_ok,
      "diagonal R entries absent:", missing)
for k, vv in res.items():
    print(f"{k}: {vv:.2e}")
print("(d, h) multiset equals the Z3 orbifold of Ising^3:", got == tgt)
print("fusion subcategories:", sorted(len(s) for s in subs), "; proper nontrivial modular ones:", modular_proper)
ok = (all(vv < 1e-9 for vv in res.values()) and got == tgt and abs(c8 - 1.5) < 1e-9 and dim2_ok
      and N.max() == 2 and not modular_proper and abs(Dt ** 2 - 576) < 1e-6)
print("PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
