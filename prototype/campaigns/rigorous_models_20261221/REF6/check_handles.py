"""Rank-15 exact test of twists, subcategories and both handle measurements.

Only the supplied fusion and braiding tables are used. All phases are powers
of z, the specified primitive 64th root, with z**32 = -1.
"""
from collections import defaultdict
from itertools import product
import json
from pathlib import Path

spec = json.loads(Path("../A/results/phys2_swap.spec.json").read_text())
field = spec["coefficient_field"]
assert field["root_index"] == 32 and field["coeffs"] == [1] + [0]*31 + [1]
labels = spec["labels"]
assert labels == list("IJKL") + [f"Y{i}" for i in range(1, 8)] + list("DEPQ")
N = defaultdict(set)
for a, b, c, n in spec["N"]:
    assert n == 1 and c not in N[a, b]
    N[a, b].add(c)


def phase(row):
    coeff = [row["rat"]] if "rat" in row else row["coordinates"]
    (i, v, den), = [(i, v, den) for i, (v, den) in enumerate(coeff) if v]
    assert abs(v) == den == 1
    return i if v > 0 else i+32


def braiding(a, b, c):
    return 0 if "I" in (a, b) else phase(spec["R"]["|".join([a, b, c])])


def canonical(exponents):
    coeff = [0]*32
    for k in exponents:
        coeff[k % 32] += 1 if k % 64 < 32 else -1
    return tuple(coeff)


# Dimension written as a sum of monomials.
d = {a: [0] if a in "IJKL" else [0, 0] if a.startswith("Y") else [8, -8]*2 for a in labels}
theta = {}
for a in labels:
    trace = canonical(braiding(a, a, c) + u for c in N[a, a] for u in d[c])
    theta[a], = [j for j in range(64) if canonical(j + u for u in d[a]) == trace]
print("Twist exponents", theta)
assert canonical(u+v for a in labels for u in d[a] for v in d[a]) == canonical([0]*64)
assert canonical(theta[a]+u+v for a in labels for u in d[a] for v in d[a]) == canonical([8]*8)
central = defaultdict(set)
for a, b in product(labels, repeat=2):
    assert ("I" in N[a, b]) == (a == b)
    assert canonical(u+v for u in d[a] for v in d[b]) == canonical(u for c in N[a,b] for u in d[c])
    for c in N[a, b]:
        assert (braiding(a,b,c) + braiding(b,a,c) + theta[a] + theta[b] - theta[c]) % 64 == 0
    if all((theta[c]-theta[a]-theta[b]) % 64 == 0 for c in N[a, b]):
        central[a].add(b)

# Self-duality reduces the fusion-subcategory test to product closure.
ranks = []
for mask in range(1 << (len(labels)-1)):
    subset = {"I"} | {x for i, x in enumerate(labels[1:]) if mask >> i & 1}
    if all(N[a,b] <= subset for a, b in product(subset, repeat=2)):
        center = {a for a in subset if subset <= central[a]}
        print("Closed", " ".join(sorted(subset)), "  center", " ".join(sorted(center)))
        ranks.append(len(subset))
        assert (center == {"I"}) == (len(subset) in (1, 15))
assert sorted(ranks) == [1, 2, 2, 2, 4, 5, 7, 9, 9, 11, 15]

# h=K (permutation), h*l=J (determinant), l=L.
lines = "IKLJ"
bits = list(product(range(2), repeat=2))
for a, b in product(lines, repeat=2):
    assert N[a,b] == {lines[lines.index(a) ^ lines.index(b)]}


def character(line, p, det):
    return (-1)**{"I": 0, "K": p, "J": det, "L": p ^ det}[line]


def monodromy(line, x):
    y, = N[line, x]
    return {0: 1, 32: -1}[(theta[y]-theta[x]) % 64]


traces = {(g,h): sum(monodromy(h, x) for x in labels if x in N[g,x])
          for g, h in product(lines, repeat=2)}
print("Core/transverse traces in IKLJ order")
for g in lines:
    print([traces[g,h] for h in lines])
print("Multiplicities by permutation (rows) and determinant (columns)")
for p in bits:
    row = []
    for det in bits:
        t = sum(character(g, p[0], det[0]) * character(h, p[1], det[1]) * tr
                for (g,h), tr in traces.items())
        assert t % 16 == 0
        row.append(t//16)
    print(p, row)
    assert row == ([3, 1, 1, 1] if p == (0,0) else [2] + [int(y == p) for y in bits[1:]])
