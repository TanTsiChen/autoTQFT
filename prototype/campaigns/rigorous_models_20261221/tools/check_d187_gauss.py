"""Main-workflow check of D187 (D/FLAGSHIP_PHYS4.md eqs. (1)-(3) and §3, D/results/r11/d187.json).

Independent of thread D's scripts. Exact Majorana-algebra arithmetic: each island has six Majoranas with
i g1 g2 g3 g4 g5 g6 = +1 imposed by reducing every even monomial to degree 0 or 2 (a basis of M_4); coefficients
are Gaussian rationals; no matrix is built. Checks:
  1. the swap W = (1 + p41 + p52 + p63)/2 squares to one; the vertex generator G_v = C_v S_v built from eq. (1)
     (S_v = (1 + sum_{j<k} p_jk,A (W p_jk W)_B)/4, C_v = (X_L X_R)_O (X_L X_R)_I) squares to one;
  2. the literal 'star' rows of each vertex sum to -J G_v (the table encodes eq. (1));
  3. on a periodic L x L torus of doubled cells: every G_v and every midpoint T_e = X_o X_i commutes exactly
     with every row family (x, y, star, field, midpoint), and the G's and T's mutually commute;
  4. adverse controls: S_v without the W conjugation on B, and G_v without C_v, must FAIL.
Physical-filter counts (boxes, contacts by arity, distinct coefficients) are printed from the table.
"""
import itertools
import json
import sys
from fractions import Fraction as Fr
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
data = json.loads((ROOT / "D/results/r11/d187.json").read_text())
L = 4
ZERO, ONE = (Fr(0), Fr(0)), (Fr(1), Fr(0))
def gm(a, b): return (a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0])
def ga(a, b): return (a[0] + b[0], a[1] + b[1])
IU = (Fr(0), Fr(1))
FULL = (1, 2, 3, 4, 5, 6)


def mono_mul(S, T):
    seq = list(S) + list(T)
    inv = sum(1 for i in range(len(seq)) for j in range(i + 1, len(seq)) if seq[i] > seq[j])
    seq.sort()
    out, i = [], 0
    while i < len(seq):
        if i + 1 < len(seq) and seq[i] == seq[i + 1]: i += 2
        else: out.append(seq[i]); i += 1
    return (-1) ** inv, tuple(out)


def reduce(S):
    """Return (phase, S') with S' of degree 0 or 2 using i g1..g6 = 1, i.e. g_123456 = -i."""
    if len(S) <= 2: return ONE, S
    Sc = tuple(x for x in FULL if x not in S)
    s, full = mono_mul(S, Sc)
    assert full == FULL
    if len(S) == 6: return (Fr(0), Fr(-1)), ()
    # g_S g_Sc = s(-i)  =>  g_S = s(-i)(g_Sc)^{-1} = s(-i)(-g_Sc) = i s g_Sc
    return (Fr(0), Fr(s)), Sc


def opmul(A, B):
    out = {}
    for (ka, ca), (kb, cb) in itertools.product(A.items(), B.items()):
        da, db = dict(ka), dict(kb)
        coef = gm(ca, cb)
        res = {}
        for isl in set(da) | set(db):
            s, m = mono_mul(da.get(isl, ()), db.get(isl, ()))
            ph, m = reduce(m)
            coef = gm(coef, gm((Fr(s), Fr(0)), ph))
            if m: res[isl] = m
        k = tuple(sorted(res.items()))
        out[k] = ga(out.get(k, ZERO), coef)
    return {k: v for k, v in out.items() if v != ZERO}


def opadd(A, B, sb=1):
    out = dict(A)
    for k, v in B.items(): out[k] = ga(out.get(k, ZERO), (sb * v[0], sb * v[1]))
    return {k: v for k, v in out.items() if v != ZERO}


def scal(A, c): return {k: gm(v, c) for k, v in A.items()}
def ident(): return {(): ONE}
def comm(A, B): return opadd(opmul(A, B), opmul(B, A), -1)


def p(isl, jk):
    j, k = int(jk[0]), int(jk[1])
    s, m = mono_mul((j,), (k,))
    return {((isl, m),): gm(IU, (Fr(s), Fr(0)))}


ok = True
X = "X"
W = scal(opadd(opadd(opadd(ident(), p(X, "41")), p(X, "52")), p(X, "63")), (Fr(1, 2), Fr(0)))
ok &= opmul(W, W) == ident()
pairs = [f"{j}{k}" for j, k in itertools.combinations(range(1, 7), 2)]
WpW = {jk: opmul(opmul(W, p(X, jk)), W) for jk in pairs}


def relabel(op, isl):
    return {tuple(sorted(((isl if i == X else i), m) for i, m in k)): v for k, v in op.items()}


def norm(c): return (c[0] % L, c[1] % L)


def G_op(v, with_W=True, with_C=True):
    A, B, O, I = (("A",) + v, ("B",) + v, ("O",) + v, ("I",) + v)
    S = ident()
    for jk in pairs:
        Bpart = relabel(WpW[jk], B) if with_W else p(B, jk)
        S = opadd(S, opmul(p(A, jk), Bpart))
    S = scal(S, (Fr(1, 4), Fr(0)))
    if not with_C: return S
    XLXR = lambda isl: opmul(p(isl, "32"), p(isl, "65"))
    C = opmul(XLXR(O), XLXR(I))
    return opmul(C, S)


v0 = (0, 0)
G0 = G_op(v0)
ok &= opmul(G0, G0) == ident()
C0 = opmul(opmul(p(("O",) + v0, "32"), p(("O",) + v0, "65")), opmul(p(("I",) + v0, "32"), p(("I",) + v0, "65")))
ok_C = C0 == opmul(p(("O",) + v0, "41"), p(("I",) + v0, "41")) or C0 == scal(opmul(p(("O",) + v0, "41"), p(("I",) + v0, "41")), (Fr(-1), Fr(0)))
print(f"W^2 = 1, G_v^2 = 1: {'PASS' if ok else 'FAIL'}; C_v equals +-p41,O p41,I: {ok_C}")
ok &= ok_C

# ---- literal rows ----
rows = data["rows"]
from collections import Counter
print("physical filter: boxes per doubled cell", sorted({pp[0] for r in rows for pp in r["ports"]}),
      "(four-state hexons each); rows by family/arity", dict(Counter((r['family'], len(r['ports'])) for r in rows)),
      "; coefficients", sorted({str(r['k']) for r in rows}))


def row_op(r, cell):
    op = ident()
    for isl, dx, dy, jk in r["ports"]:
        op = opmul(op, p((isl,) + norm((cell[0] + dx, cell[1] + dy)), jk))
    k = r["k"]
    c = (Fr(k), Fr(0)) if isinstance(k, int) else ONE  # symbolic mJ, -D: unit placeholder per family
    return scal(op, c)


fam = {}
for cell in itertools.product(range(L), repeat=2):
    for r in rows:
        fam.setdefault(r["family"], {})
        fam[r["family"]] = opadd(fam[r["family"]], row_op(r, cell))

# 2. star rows of one vertex equal -J G_v  (units J/4: sum k * op = -4 G_v)
star_v0 = {}
for r in rows:
    if r["family"] == "star": star_v0 = opadd(star_v0, row_op(r, v0))
enc = star_v0 == scal(G0, (Fr(-4), Fr(0)))
print("literal star rows of a vertex sum to -J G_v (eq. (1)):", "PASS" if enc else "FAIL")
ok &= enc

# 3. torus commutation
Gs = [G_op(v) for v in itertools.product(range(L), repeat=2)]
Ts = []
for v in itertools.product(range(L), repeat=2):
    Ts.append(opmul(p(("O",) + v, "32"), p(("I",) + norm((v[0] + 1, v[1])), "32")))
    Ts.append(opmul(p(("O",) + v, "65"), p(("I",) + norm((v[0], v[1] + 1)), "65")))
bad = {f: sum(1 for O_ in Gs + Ts if comm(O_, F)) for f, F in fam.items()}
bad_mut = sum(1 for A_, B_ in itertools.combinations(Gs + Ts, 2) if comm(A_, B_))
good = all(b == 0 for b in bad.values()) and bad_mut == 0
ok &= good
print(f"D187 on {L}x{L} doubled cells: {len(Gs)} G_v, {len(Ts)} T_e; non-commuting (generator, family) pairs {bad}; "
      f"mutual failures {bad_mut} -> {'PASS' if good else 'FAIL'}")

# 4. adverse controls
def fails(gen):
    return sum(1 for v in itertools.product(range(L), repeat=2) for F in fam.values() if comm(gen(v), F))
b1 = fails(lambda v: G_op(v, with_W=False))
b2 = fails(lambda v: G_op(v, with_C=False))
print(f"adverse control: S_v without W conjugation on B -> {b1} failures ({'fails as required' if b1 else 'DID NOT FAIL'})")
print(f"adverse control: G_v without C_v -> {b2} failures ({'fails as required' if b2 else 'DID NOT FAIL'})")
ok &= b1 > 0 and b2 > 0
print("PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
