"""Main-workflow check of A265 (A/FLAGSHIP_PHYS3.md eqs. (1)-(2), A/results/phys3_pairs.json).

Independent of thread A's scripts. Decodes the literal row table and checks, in exact arithmetic over Q(sqrt2):
  1. physical filter: six four-level sites per cell, row arities <= 2, the distinct magnitudes D, t, j, 2j;
  2. for every even sign word rho on four links, O = M diag(rho) M / 4 (M_{mu l} = 1 - 2 delta) is a signed permutation;
  3. on a periodic L x L torus: the Gauss unitary of eq. (2),
        G_v = S_v prod_{e at v} X_e prod_{e out of v} T^z_e prod_{p at v} R_p(rho(v,p)),
     maps every scale group (D, t, j) of H_phys to itself EXACTLY under conjugation. G_v is a product of qubit
     permutations and Paulis, so conjugation is a signed relabelling of Pauli monomials; no matrix is built.
  4. adverse controls: G_v without the face unitaries R_p, and G_v without the sheet swap S_v, must FAIL.
Site layout read from the table: q0,q1 sheet quartets; h,v link ions (qubit 0: X_e,Z_e; qubit 1: T); f0,f1 face ions
carrying face spins mu = (0,1) and (2,3). Face link order bottom, right, top, left = h(0,0), v(1,0), h(0,1), v(0,0).
"""
import itertools
import json
import sys
from fractions import Fraction as Fr
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
data = json.loads((ROOT / "A/results/phys3_pairs.json").read_text())
L = 4

# numbers a + b*sqrt2 as (Fr a, Fr b)
def nmul(x, y): return (x[0] * y[0] + 2 * x[1] * y[1], x[0] * y[1] + x[1] * y[0])
def nadd(x, y): return (x[0] + y[0], x[1] + y[1])
def nneg(x): return (-x[0], -x[1])
ZERO = (Fr(0), Fr(0))
INV_SQRT = {1: (Fr(1), Fr(0)), 2: (Fr(0), Fr(1, 2)), 4: (Fr(1, 2), Fr(0))}

ok = True
# ---- 2. signed permutation property ----
M = [[1 - 2 * (m == l) for l in range(4)] for m in range(4)]
def Omat(rho):
    return [[Fr(sum(M[m][k] * rho[k] * M[k][n] for k in range(4)), 4) for n in range(4)] for m in range(4)]
for rho in itertools.product((1, -1), repeat=4):
    if rho.count(-1) % 2: continue
    O = Omat(rho)
    sp = all(sorted(abs(x) for x in row) == [0, 0, 0, 1] for row in O) and \
         all(sorted(abs(O[m][n]) for m in range(4)) == [0, 0, 0, 1] for n in range(4))
    ok &= sp
print("O = M diag(rho) M/4 is a signed permutation for all 8 even words:", "PASS" if ok else "FAIL")

# ---- physical filter ----
rows = data["rows"]
arity = max(len(r) - 2 for r in rows)
mags = sorted({f"{abs(r[0])}{r[1]}" for r in rows})
print(f"physical filter: sites per cell {data['sites']} (dimension {data['d']} each); {len(rows)} rows "
      f"({sum(len(r) == 4 for r in rows)} pair, {sum(len(r) == 3 for r in rows)} single); max arity {arity}; magnitudes {mags}")
ok &= arity <= 2 and len(data["sites"]) == 6

# ---- build H groups as Pauli polynomials over qubits (site, cx, cy, k) ----
axes = data["axes"]
def norm(c): return (c[0] % L, c[1] % L)

def factor_poly(site, cx, cy, axis):
    a = axes[axis]
    inv = INV_SQRT[a["norm2"]]
    out = {}
    for c, w in a["words"]:
        mono = tuple(sorted(((site,) + norm((cx, cy)) + (k,), w[k]) for k in range(2) if w[k] != "I"))
        out[mono] = nadd(out.get(mono, ZERO), nmul((Fr(c), Fr(0)), inv))
    return out

def pmul_disjoint(A, B):
    out = {}
    for (ma, ca), (mb, cb) in itertools.product(A.items(), B.items()):
        qa = {q for q, _ in ma}
        assert not (qa & {q for q, _ in mb}), "overlapping factors in one row"
        m = tuple(sorted(ma + mb))
        out[m] = nadd(out.get(m, ZERO), nmul(ca, cb))
    return out

groups = {}
for i, j in itertools.product(range(L), repeat=2):
    for r in rows:
        P = {(): (Fr(r[0]), Fr(0))}
        for site, dx, dy, axis in r[2:]:
            P = pmul_disjoint(P, factor_poly(site, i + dx, j + dy, axis))
        G = groups.setdefault(r[1], {})
        for m, c in P.items():
            G[m] = nadd(G.get(m, ZERO), c)
groups = {k: {m: c for m, c in v.items() if c != ZERO} for k, v in groups.items()}

# ---- Gauss conjugation map ----
SIGN_UNDER = {  # sign acquired by a single-qubit Pauli under conjugation by X or Z
    "X": {"X": 1, "Y": -1, "Z": -1}, "Z": {"X": -1, "Y": -1, "Z": 1}}

def gauss_map(v, with_R=True, with_S=True):
    vx, vy = v
    relabel, flips = {}, {}  # qubit -> qubit ; qubit -> list of Pauli conjugators
    if with_S:
        for k in range(2):
            a, b = ("q0", vx, vy, k), ("q1", vx, vy, k)
            relabel[a], relabel[b] = b, a
    incident = [("h",) + norm((vx, vy)), ("v",) + norm((vx, vy)), ("h",) + norm((vx - 1, vy)), ("v",) + norm((vx, vy - 1))]
    for e in incident: flips.setdefault(e + (0,), []).append("X")
    for e in incident[:2]: flips.setdefault(e + (1,), []).append("Z")
    if with_R:
        # faces at cells (0,0), (-1,0), (-1,-1), (0,-1) relative to v; rho negates the sides incident to v
        for (dx, dy), rho in (((0, 0), (-1, 1, 1, -1)), ((-1, 0), (-1, -1, 1, 1)),
                              ((-1, -1), (1, -1, -1, 1)), ((0, -1), (1, 1, -1, -1))):
            fx, fy = norm((vx + dx, vy + dy))
            O = Omat(rho)
            spin = lambda mu: ("f0" if mu < 2 else "f1", fx, fy, mu % 2)
            # R A^z_nu R^dag = sum_mu O[mu][nu] A^z_mu ; R A^x_nu R^dag = A^x_mu
            for nu in range(4):
                mu = next(m for m in range(4) if O[m][nu] != 0)
                relabel[spin(nu)] = spin(mu)
                if O[mu][nu] < 0: flips.setdefault(spin(mu), []).append("X")  # applied after relabel
    return relabel, flips

def conj(poly, gm):
    relabel, flips = gm
    out = {}
    for m, c in poly.items():
        sgn, new = 1, []
        for q, p in m:
            q2 = relabel.get(q, q)
            new.append((q2, p))
        for q2, p in new:
            for f in flips.get(q2, []):
                sgn *= SIGN_UNDER[f][p]
        # flips registered on pre-relabel link qubits are not relabelled (links are not permuted)
        nm = tuple(sorted(new))
        out[nm] = nadd(out.get(nm, ZERO), c if sgn == 1 else nneg(c))
    return {m: c for m, c in out.items() if c != ZERO}

def check(**kw):
    bad = 0
    for v in itertools.product(range(L), repeat=2):
        gm = gauss_map(v, **kw)
        for name, poly in groups.items():
            if conj(poly, gm) != poly: bad += 1
    return bad

b0 = check()
ok &= b0 == 0
print(f"A265 on {L}x{L} torus: groups {sorted(groups)} with {sum(len(g) for g in groups.values())} Pauli monomials; "
      f"(vertex, group) pairs not invariant under G_v: {b0} -> {'PASS' if b0 == 0 else 'FAIL'}")
b1, b2 = check(with_R=False), check(with_S=False)
print(f"adverse control: G_v without face unitaries -> {b1} failures ({'fails as required' if b1 else 'DID NOT FAIL'})")
print(f"adverse control: G_v without sheet swap -> {b2} failures ({'fails as required' if b2 else 'DID NOT FAIL'})")
ok &= b1 > 0 and b2 > 0
print("PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
