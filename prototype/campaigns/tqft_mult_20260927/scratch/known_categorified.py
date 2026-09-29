"""Exact slack  D - r + 2 - M^2 - M  for fusion rings with a published
categorification (citations in the 'cite' field), plus the non-categorified
controls that sit closest to the boundary.  Small rings: explicit N-tensor,
exact Sturm sign (exact_lib.exact_slack).  Near-integral families: closed form
P + Q sqrt(s) with exact integer sign decision (sign_quadratic)."""
import os, sys, json
import numpy as np
import sympy as sp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exact_lib import exact_slack, sign_quadratic, near_group

HERE = os.path.dirname(os.path.abspath(__file__))


def ring_from_rules(labels, rules):
    """rules: dict (a,b) -> dict c->mult, for all a,b (including unit)."""
    r = len(labels)
    ix = {l: i for i, l in enumerate(labels)}
    N = np.zeros((r, r, r), dtype=np.int64)
    for (a, b), prod in rules.items():
        for c, m in prod.items():
            N[ix[a], ix[b], ix[c]] = m
    return N


def complete_commutative(labels, table):
    rules = {}
    for a in labels:
        rules[(labels[0], a)] = {a: 1}
        rules[(a, labels[0])] = {a: 1}
    for (a, b), prod in table.items():
        rules[(a, b)] = prod
        rules[(b, a)] = prod
    return ring_from_rules(labels, rules)


def near_integral_closed(N_S, r0, kappa, M_S=1):
    """R(S, kappa): FPdim(S)=N_S, rank(S)=r0.  slack = P + Q sqrt(s)."""
    s = kappa * kappa + 4 * N_S
    r = r0 + 1
    M = max(kappa, M_S)
    P = sp.Rational(2 * N_S) + sp.Rational(kappa * kappa, 2) - r + 2 - M * M - M
    Q = sp.Rational(kappa, 2)
    rt = sp.sqrt(s)
    if rt.is_Integer:
        val = P + Q * rt
        sg = 1 if val > 0 else (0 if val == 0 else -1)
        D = 2 * N_S + sp.Rational(kappa * kappa, 2) + Q * rt
        return dict(r=r, M=M, D=str(D), slack=str(val), sign=int(sg), slack_float=float(val))
    sg = sign_quadratic(P, Q, s)
    D = 2 * N_S + sp.Rational(kappa * kappa, 2) + Q * rt
    return dict(r=r, M=M, D=str(sp.simplify(D)), slack=str(sp.simplify(P + Q * rt)), sign=sg,
                slack_float=float(sp.N(P + Q * rt, 30)))


rows = []

def add(name, cite, status, res, fam):
    rec = dict(family=fam, name=name, status=status, cite=cite, **res)
    rows.append(rec)

# ---------- near-groups via explicit rings (small) ----------
IZ = "Izumi arXiv:1512.04288"
EG = "Evans-Gannon arXiv:1208.1500 Prop. 6 / Table 2"
for orders, m, nm, st, cite in [
    ((3,), 6, "Z3+6", "categorified", IZ + " Thm 10.19 (two C* categories, complex conjugate); Larson arXiv:1401.1879 Thm 1.1(4) + Remark 1.2 (Liu-Snyder)"),
    ((3,), 3, "Z3+3 (Izumi-Xu)", "categorified", EG + "; Larson arXiv:1401.1879 Thm 1.1(3)"),
    ((3,), 2, "Z3+2 = Rep(A4)", "categorified", "Rep(A4)"),
    ((2,), 2, "Z2+2 = Ad(E6)", "categorified", "Ostrik arXiv:1309.4822 Thm 1.1(v); Edie-Michell-Izumi-Penneys QT 16 (2025)"),
    ((2,), 1, "Z2+1 = Rep(S3)", "categorified", "Rep(S3)"),
    ((1,), 1, "Fibonacci R(C1,1)", "categorified", "Ostrik rank 2 (math/0203255)"),
    ((4,), 4, "Z4+4", "categorified", EG + "; " + IZ + " Ex. 9.5"),
    ((2, 2), 4, "Z2xZ2+4", "categorified", EG + "; " + IZ + " Ex. 9.6; Schopieray arXiv:2208.07319 Thm 1.1(c)"),
    ((4,), 3, "Z4+3 = Rep(AGL(1,5))", "categorified", "Rep(F5 x| F5^*); Etingof-Gelaki-Ostrik Cor. 7.4"),
    ((5,), 5, "Z5+5", "categorified", EG),
    ((6,), 6, "Z6+6", "categorified", EG),
    ((6,), 5, "Z6+5 = Rep(AGL(1,7))", "categorified", "Rep(F7 x| F7^*)"),
    ((7,), 7, "Z7+7", "categorified", EG),
    ((2, 4), 8, "Z2xZ4+8", "categorified", EG),
    ((8,), 8, "Z8+8", "categorified", EG + "; Yu-Zhang arXiv:2412.20763"),
    ((3, 3), 9, "Z3xZ3+9", "categorified", EG + "; " + IZ + " Ex. 12.13"),
    ((2, 6), 12, "Z2xZ6+12", "categorified", EG + "; " + IZ + " Ex. 12.18"),
    # non-categorified boundary controls
    ((2, 2), 8, "Z2xZ2+8", "NOT categorifiable", "Schopieray arXiv:2208.07319 Thm 1.1; Izumi Thm 10.24 (C*)"),
    ((4,), 8, "Z4+8", "no C* categorification", IZ + " Thm 10.22 (C*); non-unitary status not settled in the sources read"),
    ((2,), 4, "Z2+4", "NOT categorifiable", "Ostrik arXiv:1309.4822 (pivotal) / Schopieray Thm 1.1"),
    ((1,), 2, "R(C1,2)", "NOT categorifiable", "Ostrik rank 2"),
    ((1,), 3, "R(C1,3)", "NOT categorifiable", "Ostrik rank 2"),
    ((2,), 6, "Z2+6", "NOT categorifiable", "Ostrik rank 3; Schopieray Thm 1.1"),
    ((3,), 9, "Z3+9", "NOT categorifiable", "Larson arXiv:1401.1879 (pseudo-unitary) + Dong-Schopieray arXiv:2407.15955 Lemma 4.1"),
    ((4,), 12, "Z4+12", "OPEN (no construction or exclusion found)", "-"),
    ((4,), 16, "Z4+16", "OPEN (no construction or exclusion found)", "-"),
    ((2, 2), 12, "Z2xZ2+12", "NOT categorifiable", "Schopieray arXiv:2208.07319 Thm 1.1"),
]:
    N = near_group(orders, m)
    res = exact_slack(N)
    add(nm, cite, st, {k: res[k] for k in ('r', 'M', 'D', 'slack', 'sign', 'slack_float')}, "near-group")

# ---------- near-groups via closed form (larger) ----------
for n in range(9, 14):
    add(f"Z{n}+{n}", EG, "categorified", near_integral_closed(n, n, n), "near-group")
for Nn in [3, 5, 7, 9, 11, 13, 15, 43]:
    add(f"Z{Nn}xZ{Nn}+{Nn*Nn}",
        "Gannon-Schopieray-Yadav arXiv:2609.25185 (every odd N, equivariantized HI); Izumi Ex. 12.15 (N=5,7,9)",
        "categorified", near_integral_closed(Nn * Nn, Nn * Nn, Nn * Nn), "near-group")
add("Z4xZ4+16", "Yu-Zhang arXiv:2412.20763", "categorified", near_integral_closed(16, 16, 16), "near-group")
for q in [7, 8, 9, 11, 13, 16, 17, 19, 23, 25, 27, 29, 31, 32]:
    add(f"Z{q-1}+{q-2} = Rep(AGL(1,{q}))", "Etingof-Gelaki-Ostrik Cor. 7.4 (integral)", "categorified",
        near_integral_closed(q - 1, q - 1, q - 2), "near-group")
for a in [1, 2, 3]:
    add(f"extraspecial 2^(1+{2*a}) + {2**a}", IZ + " Thm 1.1(2) (3 C* categories each)", "categorified",
        near_integral_closed(2 ** (2 * a + 1), 2 ** (2 * a + 1), 2 ** a), "near-group")
# k = 2 family asymptotics (hypothetical, for trend only)
for n in [3, 4, 10, 100, 1000]:
    add(f"hypothetical R(C{n},{2*n}) (k=2 trend)", "-", "hypothetical", near_integral_closed(n, n, 2 * n), "near-group-k2-trend")

# ---------- other small categorified rings with multiplicity ----------
# Haagerup H1 ring (H4 of Grossman-Snyder arXiv:1102.2631 Table 2)
L = ['1', 'nu', 'eta', 'mu']
H4 = complete_commutative(L, {
    ('nu', 'nu'): {'1': 1, 'nu': 2, 'eta': 2, 'mu': 1},
    ('nu', 'eta'): {'nu': 2, 'eta': 1, 'mu': 1},
    ('nu', 'mu'): {'nu': 1, 'eta': 1, 'mu': 1},
    ('eta', 'eta'): {'1': 1, 'nu': 1, 'eta': 1, 'mu': 1},
    ('eta', 'mu'): {'nu': 1, 'eta': 1},
    ('mu', 'mu'): {'1': 1, 'nu': 1},
})
res = exact_slack(H4)
add("Haagerup H1 (ring H4)", "Grossman-Snyder arXiv:1102.2631 Table 2", "categorified",
    {k: res[k] for k in ('r', 'M', 'D', 'slack', 'sign', 'slack_float')}, "subfactor-small-index")

# Z/2Z-quadratic Q3(m,n): 1, rho, a, a rho ; rho^2 = 1 + m rho + n a rho
def Q3(m, n):
    L = ['1', 'r', 'a', 'ar']
    return complete_commutative(L, {
        ('a', 'a'): {'1': 1}, ('a', 'r'): {'ar': 1}, ('a', 'ar'): {'r': 1},
        ('r', 'r'): {'1': 1, 'r': m, 'ar': n}, ('ar', 'ar'): {'1': 1, 'r': m, 'ar': n},
        ('r', 'ar'): {'a': 1, 'ar': m, 'r': n},
    })
res = exact_slack(Q3(2, 2))
add("2D2 even part, Z2-quadratic Q3(2,2)", "Edie-Michell-Izumi-Penneys QT 16 (2025) Thm A / Thm 2.4", "categorified",
    {k: res[k] for k in ('r', 'M', 'D', 'slack', 'sign', 'slack_float')}, "Z2-quadratic")
res = exact_slack(Q3(1, 1))
add("Ad(SU(2)_6), Q3(1,1)", "Edie-Michell-Izumi-Penneys Thm A", "categorified",
    {k: res[k] for k in ('r', 'M', 'D', 'slack', 'sign', 'slack_float')}, "Z2-quadratic")

# Z2xZ2-quadratic rank 6 R(m,n): 1,g,h,gh,X,Y=gX ; X^2 = 1 + h + mX + nY = Y^2
def R6(m, n):
    L = ['1', 'g', 'h', 'gh', 'X', 'Y']
    grp = {('g', 'g'): {'1': 1}, ('h', 'h'): {'1': 1}, ('gh', 'gh'): {'1': 1},
           ('g', 'h'): {'gh': 1}, ('g', 'gh'): {'h': 1}, ('h', 'gh'): {'g': 1}}
    t = dict(grp)
    t.update({('g', 'X'): {'Y': 1}, ('g', 'Y'): {'X': 1}, ('h', 'X'): {'X': 1}, ('h', 'Y'): {'Y': 1},
              ('gh', 'X'): {'Y': 1}, ('gh', 'Y'): {'X': 1},
              ('X', 'X'): {'1': 1, 'h': 1, 'X': m, 'Y': n}, ('Y', 'Y'): {'1': 1, 'h': 1, 'X': m, 'Y': n},
              ('X', 'Y'): {'g': 1, 'gh': 1, 'X': n, 'Y': m}})
    return complete_commutative(L, t)
res = exact_slack(R6(4, 6))
add("C_{4,8,4}: Z2xZ2-quadratic R(4,6)", "Meng-Yu arXiv:2608.06064 Thm 1.1 (and its ref. [6, Thm 5.2])", "categorified",
    {k: res[k] for k in ('r', 'M', 'D', 'slack', 'sign', 'slack_float')}, "Z2xZ2-quadratic")

# Larson rank 4 (6), c = 1
L = ['1', 'X', 'Y', 'Z']
Lc1 = complete_commutative(L, {
    ('X', 'X'): {'X': 1, 'Y': 1, 'Z': 1}, ('Y', 'Y'): {'1': 1}, ('Z', 'Z'): {'X': 1, 'Y': 1, 'Z': 1},
    ('X', 'Y'): {'Z': 1}, ('Y', 'Z'): {'X': 1}, ('X', 'Z'): {'1': 1, 'X': 1, 'Z': 1}})
res = exact_slack(Lc1)
add("Larson rank-4 (6), c=1", "Larson arXiv:1401.1879 Thm 1.1(6) + Remark 1.2", "categorified",
    {k: res[k] for k in ('r', 'M', 'D', 'slack', 'sign', 'slack_float')}, "rank<=4")

# Rep(PSU(3,2)) = Rep((Z3^2) x| Q8): near-integral R(Rep Q8, 7)
add("Rep(PSU(3,2)) = R(Rep(Q8),7)", "character ring of M9=PSU(3,2); Dong-Schopieray arXiv:2407.15955 Ex. 3.7", "categorified",
    near_integral_closed(8, 5, 7), "near-integral")
add("Rep(S3)+12 (k=2, non-pointed S)", "-", "unknown", near_integral_closed(6, 3, 12), "near-integral")
add("Rep(S3)+18 (k=3)", "-", "unknown (predicted non-categorifiable)", near_integral_closed(6, 3, 18), "near-integral")
add("Rep(S3)+16", "Dong-Schopieray Lemma 4.3 (6 does not divide 16)", "NOT categorifiable", near_integral_closed(6, 3, 16), "near-integral")
add("Rep(S3)+15", "Dong-Schopieray Lemma 4.3", "NOT categorifiable", near_integral_closed(6, 3, 15), "near-integral")

# greedy fusion R3 (Schopieray arXiv:2607.13126): r3^2 = 1 + r1 + 2 r2 + 5 r3, r2 = Rep(S3) 2-dim
L = ['r0', 'r1', 'r2', 'r3']
G3 = complete_commutative(L, {
    ('r1', 'r1'): {'r0': 1}, ('r1', 'r2'): {'r2': 1}, ('r1', 'r3'): {'r3': 1},
    ('r2', 'r2'): {'r0': 1, 'r1': 1, 'r2': 1}, ('r2', 'r3'): {'r3': 2},
    ('r3', 'r3'): {'r0': 1, 'r1': 1, 'r2': 2, 'r3': 5}})
res = exact_slack(G3)
add("greedy R3 (Rep(S3)+5)", "Schopieray arXiv:2607.13126 (not categorifiable)", "NOT categorifiable",
    {k: res[k] for k in ('r', 'M', 'D', 'slack', 'sign', 'slack_float')}, "greedy")

json.dump(rows, open(os.path.join(HERE, "known_categorified_exact.json"), "w"), indent=1)
for z in rows:
    print(f"{z['family']:22s} {z['name']:42s} r={z['r']:3d} M={z['M']:5d} sign={z['sign']:+d} "
          f"slack={z['slack']} ({z['slack_float']:.6f})  [{z['status']}]")
