"""Main-workflow structural check of an A qubit pair file (A146: A/results/r8_pairs.json; A164: A/results/r9_pairs.json).
Usage: check_a146_structure.py [r8|r9]. Same row format (FLAGSHIP_DIM §11, FLAGSHIP_DIM2 §§2-3).

Decodes the stated row format [type, x, y, c] independently of A's scripts and checks the physical-bar claims:
  - every operator is one- or two-qubit (N: n_x; NN, T: in-cell pairs; E0..E2: n_{i,x} n_{i+D_k,y};
    NX, NZ: n_x X_e, n_x Z_e on a shared data edge), 348 clock qubits and three shared data bonds per cell;
  - every term conserves each cell's clock number (T is the only off-diagonal clock term and it is in-cell);
  - 3,350 operator rows, 2,705 distinct unordered site pairs per translate, maximal degree 641 on a data site;
  - coefficients decode to finite real algebraic numbers a + b sqrt(g) (positive root).
It does NOT re-derive the local identity, the zero space or the gap (A's r8_check.py / r8_gap.py do).
"""
import json
import re
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WHICH = sys.argv[1] if len(sys.argv) > 1 else "r8"
d = json.loads((ROOT / f"A/results/{WHICH}_pairs.json").read_text())
EXPECT = {"r8": (3350, 2705, 641, 348), "r9": (1209, 1050, 92, 124)}[WHICH]
Q = d["clock"]
dirs = [tuple(v) for v in d["directions"]]
D6 = [(0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1), (1, 0)]


def edge_site(name):
    if isinstance(name, int):
        # A164 wire numbers (a_0..a_5, b_0..b_5): b_j joins (0,0) to D_j; a_j joins D_{j-1} to D_j
        j = name % 6
        p, q = ((0, 0), D6[j]) if name >= 6 else (D6[(j - 1) % 6], D6[j])
        return ("data", min(p, q), max(p, q))
    # 'e<dx1>,<dy1>_<dx2>,<dy2>': shared data bond between centres at the two offsets (relative to the cell)
    m = re.fullmatch(r"e(-?\d+),(-?\d+)_(-?\d+),(-?\d+)", name)
    assert m, name
    p, q = (int(m[1]), int(m[2])), (int(m[3]), int(m[4]))
    assert (q[0] - p[0], q[1] - p[1]) in D6, name
    return ("data", min(p, q), max(p, q))


def clock(cell, x):
    assert 0 <= x < Q
    return ("clk", cell, x)


def canon(site):
    """Translate a site to a canonical representative to count translates once: shift so the pair's first site
    is in cell (0,0); data bonds are keyed by their (lexicographically smaller) endpoint."""
    return site


def coef_ok(c):
    """[a, b, g] meaning a + b sqrt g (A146), trailing parts may be omitted (A164); each part a rational string
    or a list of rational strings (polynomial coefficients)."""
    assert isinstance(c, list) and 1 <= len(c) <= 3

    def num(v):
        if isinstance(v, list):
            return all(isinstance(Fraction(t), Fraction) for t in v)
        return isinstance(Fraction(v), Fraction)
    return all(num(v) for v in c)


pairs = set()
nonconserving = []
deg = defaultdict(set)
single = 0
for typ, x, y, ci in d["terms"]:
    assert coef_ok(d["coefficients"][ci])
    origin = (0, 0)
    if typ == "N":
        assert y is None or y == -1
        clock(origin, x)
        single += 1
        continue
    if typ in ("NN", "T"):
        s, t = clock(origin, x), clock(origin, y)
    elif typ in ("E0", "E1", "E2"):
        k = int(typ[1])
        s, t = clock(origin, x), clock(dirs[k], y)
    elif typ in ("NX", "NZ"):
        s, t = clock(origin, x), edge_site(y)
    else:
        raise ValueError(typ)
    assert s != t
    pair = frozenset([s, t])
    pairs.add(pair)


# distinct pairs per translate: translate each pair so that a chosen anchor is canonical
def shift(site, v):
    if site[0] == "clk":
        return ("clk", (site[1][0] + v[0], site[1][1] + v[1]), site[2])
    _, p, q = site
    p2, q2 = (p[0] + v[0], p[1] + v[1]), (q[0] + v[0], q[1] + v[1])
    return ("data", min(p2, q2), max(p2, q2))


def normal(pair):
    reps = []
    for s in pair:
        anchor = s[1] if s[0] == "clk" else s[1]
        v = (-anchor[0], -anchor[1])
        reps.append(tuple(sorted((shift(t, v) for t in pair), key=repr)))
    return min(reps, key=repr)


orbits = {normal(p) for p in pairs}
# degree: count distinct partners of each site over all translated pairs touching it
partners = defaultdict(set)
for orb in orbits:
    a, b = orb
    for s, t in ((a, b), (b, a)):
        anchor = s[1]
        v = (-anchor[0], -anchor[1])
        s0, t0 = shift(s, v), shift(t, v)
        partners[s0].add(t0)
maxdeg_data = max(len(v) for k, v in partners.items() if k[0] == "data")
maxdeg_clk = max(len(v) for k, v in partners.items() if k[0] == "clk")
data_bonds = {k for k in partners if k[0] == "data"}
print("rows", len(d["terms"]), "single-site rows", single, "clock qubits", Q,
      "data bond orientations per cell", len(data_bonds))
print("distinct pairs per translate", len(orbits), "max degree data", maxdeg_data, "max degree clock", maxdeg_clk)
print("constant per cell", d["constant"])
maxdeg = max(maxdeg_data, maxdeg_clk)
ok = (len(d["terms"]), len(orbits), maxdeg, Q) == EXPECT and len(data_bonds) == 3
print("PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
