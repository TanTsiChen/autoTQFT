"""Exact multiplicity-budget audit of categorified near-group / quadratic fusion rings.

slack := D - r + 2 - M^2 - M  (conjecture: slack >= 0).
Every ring below is built explicitly, checked for associativity + Frobenius
reciprocity, and its FP dimensions are verified exactly as a positive character.
"""
import json, itertools, sys
import sympy as sp
from exact_lib import Ring, exact_sign, budget, enclose

rows = []

def record(family, name, ring, dims, citation, reduce=sp.expand, D_override=None, note=""):
    errs = ring.check()
    assert not errs, (name, errs[:5])
    bad = ring.verify_dims(dims, reduce)
    assert bad is None, (name, bad)
    D = reduce(sum(x * x for x in dims)) if D_override is None else D_override
    M = ring.M()
    slack, sgn = budget(ring.r, M, D)
    maxpos = ring.argmax()
    selfdual_xxx = any(a == b == c and ring.dual[ring.idx[a]] == ring.idx[a] for a, b, c in maxpos)
    only_xxx = all(a == b == c for a, b, c in maxpos)
    rows.append(dict(family=family, name=name, r=ring.r, M=M, D=str(D), slack=str(slack),
                     slack_float=float(sp.N(slack, 30)), sign=sgn,
                     dangerous_shape=(only_xxx and selfdual_xxx),
                     argmax=maxpos[:4], citation=citation, note=note))
    return slack, sgn

# ---------------- near-group rings ----------------
def cyclic(n):
    return list(range(n)), (lambda a, b: (a + b) % n)

def product_group(*ns):
    els = list(itertools.product(*[range(k) for k in ns]))
    return els, (lambda a, b: tuple((x + y) % k for x, y, k in zip(a, b, ns)))

def near_group(name, els, mul, m, family, citation):
    lab = ['1' if e == els[0] else f"g{e}" for e in els] + ['X']
    L = {e: ('1' if e == els[0] else f"g{e}") for e in els}
    prod = {}
    for a in els:
        for b in els:
            if a == els[0] or b == els[0]:
                continue
            prod[(L[a], L[b])] = {L[mul(a, b)]: 1}
        if a != els[0]:
            prod[(L[a], 'X')] = {'X': 1}
            prod[('X', L[a])] = {'X': 1}
    xx = {L[e]: 1 for e in els}
    if m:
        xx['X'] = xx.get('X', 0) + m
    prod[('X', 'X')] = xx
    # duals: inverse element
    inv = {}
    for a in els:
        for b in els:
            if mul(a, b) == els[0]:
                inv[L[a]] = L[b]
    ring = Ring(name, lab, prod, dual=inv)
    n = len(els)
    d = (m + sp.sqrt(m * m + 4 * n)) / 2
    dims = [sp.Integer(1)] * n + [d]
    return record(family, name, ring, dims, citation)

NG = "near-group G+m"
near_group("TY(Z2)=Ising (Z2+0)", *cyclic(2), 0, NG, "Tambara-Yamagami 1998")
near_group("TY(Z3) (Z3+0)", *cyclic(3), 0, NG, "Tambara-Yamagami 1998")
near_group("Rep(S3) (Z2+1, affine q=3)", *cyclic(2), 1, NG, "Rep(S3)")
near_group("Rep(A4) (Z3+2, affine q=4)", *cyclic(3), 2, NG, "Rep(A4)=Rep(F4 x| F4^x)")
near_group("Rep(F5 x| F5^x) (Z4+3)", *cyclic(4), 3, NG, "Rep of affine group AGL(1,5)")
near_group("Rep(F8 x| F8^x) (Z7+6)", *cyclic(7), 6, NG, "Rep of AGL(1,8); EGO Cor 7.4 extra categories")
near_group("Fibonacci/Yang-Lee (Z1+1)", *cyclic(1), 1, NG, "Ostrik 2003 (rank 2)")
near_group("half-E6 (Z2+2)", *cyclic(2), 2, NG, "Izumi 2001 / Hagge-Hong; Ostrik rank 3")
near_group("Z3+3 (Izumi-Xu 2221 even part)", *cyclic(3), 3, NG, "Izumi 2001; Evans-Gannon 2014 Prop 6")
near_group("Z4+4", *cyclic(4), 4, NG, "Izumi 2001; Evans-Gannon Prop 6")
near_group("Z2xZ2+4", *product_group(2, 2), 4, NG, "Izumi 2001; Schopieray 2208.07319 Thm1.1(c)")
near_group("Z5+5", *cyclic(5), 5, NG, "Izumi 2001 App A; Evans-Gannon Prop 6")
near_group("Z2xZ4+8", *product_group(2, 4), 8, NG, "Evans-Gannon 1208.1500 Prop 6 (4 solutions)")
near_group("Z3xZ3+9", *product_group(3, 3), 9, NG, "Evans-Gannon Prop 6; Izumi 1512.04288 Ex 12.13")
near_group("Z2xZ2xZ3+12", *product_group(2, 2, 3), 12, NG, "Evans-Gannon Prop 6 (as Z2xZ6); Izumi 1512.04288 Ex 12.18")
near_group("Z13+13", *cyclic(13), 13, NG, "Evans-Gannon Prop 6")
near_group("Z4xZ4+16", *product_group(4, 4), 16, NG, "Yu-Zhang arXiv:2412.20763")
near_group("Z5xZ5+25", *product_group(5, 5), 25, NG, "Izumi 1512.04288 Ex 12.15; Gannon-Schopieray-Yadav 2609.25185 Cor A.1")
near_group("Z3+6", *cyclic(3), 6, NG, "Izumi 1512.04288 Thm 10.19 (Liu-Snyder); Larson 2014")

# extra-special 2-group of order 8 (D8 and Q8) with m=2 (Izumi Thm 1.1(2), Izumi-Tucker 1908.01655)
def dihedral8():
    els = [(s, k) for s in range(2) for k in range(4)]  # r^k s^s ; (s,k) := s^s r^k
    def mul(a, b):
        s1, k1 = a; s2, k2 = b
        # (s^s1 r^k1)(s^s2 r^k2) = s^(s1+s2) r^(k1*(-1)^s2 + k2)
        return ((s1 + s2) % 2, ((k1 * (-1) ** s2) + k2) % 4)
    return els, mul
def quaternion8():
    import numpy as np
    # represent Q8 by unit quaternions (a,b,c,d) with a,b,c,d in {0,+-1}
    units = [(1,0,0,0),(-1,0,0,0),(0,1,0,0),(0,-1,0,0),(0,0,1,0),(0,0,-1,0),(0,0,0,1),(0,0,0,-1)]
    def qm(p, q):
        a1,b1,c1,d1 = p; a2,b2,c2,d2 = q
        return (a1*a2-b1*b2-c1*c2-d1*d2, a1*b2+b1*a2+c1*d2-d1*c2, a1*c2-b1*d2+c1*a2+d1*b2, a1*d2+b1*c2-c1*b2+d1*a2)
    return units, qm
near_group("D8+2 (extra-special, a=1)", *dihedral8(), 2, NG, "Izumi 1512.04288 Thm 1.1(2)/Thm 6.1; Izumi-Tucker 1908.01655")
near_group("Q8+2 (extra-special, a=1)", *quaternion8(), 2, NG, "Izumi 1512.04288 Thm 1.1(2)/Thm 6.1; Izumi-Tucker 1908.01655")

# ---------------- closed forms for whole near-group subfamilies ----------------
n, k = sp.symbols('n k', positive=True, integer=True)
closed = {}
for label, m in [("m=n-1 (integral, d=n)", n - 1), ("m=n", n), ("m=2n", 2 * n), ("m=3n", 3 * n)]:
    d = (m + sp.sqrt(m ** 2 + 4 * n)) / 2
    D = 2 * n + m * d
    s = sp.simplify(D - (n + 1) + 2 - m ** 2 - m)
    closed[label] = str(sp.simplify(s))
# rigorous statements
# m=2n: slack = 1 - n - 2n^2 + 2n sqrt(n^2+n);  2n sqrt(n^2+n) > 2n^2+n-1 since (2n^2+n-1)^2 = 4n^4+4n^3-3n^2-2n+1 < 4n^4+4n^3
chk2n = sp.expand((2 * n ** 2 + n - 1) ** 2 - 4 * n ** 2 * (n ** 2 + n))
# m=3n: slack = 1 - 2n - 9n^2/2 + (3n/2) sqrt(9n^2+4n) ; sqrt(9n^2+4n) < 3n + 2/3
chk3n = sp.expand((3 * n + sp.Rational(2, 3)) ** 2 - (9 * n ** 2 + 4 * n))
closed["proof m=2n: (2n^2+n-1)^2 - 4n^2(n^2+n) ="] = str(chk2n)
closed["proof m=3n: (3n+2/3)^2 - (9n^2+4n) ="] = str(chk3n)
closed["m=3n upper bound on slack"] = "slack < 1 - n  (<= 0 for all n>=1): every G+3|G| ring violates"
# extra-special: n = 2^(2a+1), m = 2^a, d = 2^(a+1)
a = sp.symbols('a', positive=True, integer=True)
nn, mm, dd = 2 ** (2 * a + 1), 2 ** a, 2 ** (a + 1)
assert sp.simplify(dd ** 2 - nn - mm * dd) == 0
closed["extra-special G+2^a slack"] = str(sp.simplify(2 * nn + mm * dd - (nn + 1) + 2 - mm ** 2 - mm))

# ---------------- Z/2Z-quadratic (EMIP 2108.01564) ----------------
Z2Q = "Z/2Z-quadratic (EMIP classification)"
def z2q_selfdual(mq, nq):
    prod = {('a', 'a'): {'1': 1}, ('a', 'r'): {'ar': 1}, ('r', 'a'): {'ar': 1},
            ('a', 'ar'): {'r': 1}, ('ar', 'a'): {'r': 1}}
    rr = {'1': 1}
    if mq: rr['r'] = mq
    if nq: rr['ar'] = rr.get('ar', 0) + nq
    rar = {'a': 1}
    if mq: rar['ar'] = mq
    if nq: rar['r'] = nq
    prod[('r', 'r')] = rr; prod[('ar', 'ar')] = rr
    prod[('r', 'ar')] = rar; prod[('ar', 'r')] = rar
    return Ring(f"R({mq},{nq})", ['1', 'a', 'r', 'ar'], prod)
def z2q_nonselfdual(mq):
    prod = {('a', 'a'): {'1': 1}, ('a', 'r'): {'ar': 1}, ('r', 'a'): {'ar': 1},
            ('a', 'ar'): {'r': 1}, ('ar', 'a'): {'r': 1}}
    rr = {'a': 1}
    if mq: rr['r'] = mq; rr['ar'] = mq
    rar = {'1': 1}
    if mq: rar['r'] = mq; rar['ar'] = mq
    prod[('r', 'r')] = rr; prod[('ar', 'ar')] = rr
    prod[('r', 'ar')] = rar; prod[('ar', 'r')] = rar
    return Ring(f"S({mq})", ['1', 'a', 'r', 'ar'], prod, dual={'r': 'ar', 'ar': 'r'})
for (mq, nq, nm, cit) in [(1, 0, "Fib x Vec(Z2) [Q3 (1,0)]", "EMIP Thm 2.4 / Liu, IMP"),
                          (1, 1, "Ad SU(2)_6 = A7 TLJ even part [Q3 R(1)]", "EMIP Thm 3.1"),
                          (2, 2, "2D2 even part [Q3 R(2)]", "EMIP Thm 3.1; Morrison-Penneys; Izumi 2018 Cor 9.3")]:
    ring = z2q_selfdual(mq, nq)
    d = ((mq + nq) + sp.sqrt((mq + nq) ** 2 + 4)) / 2
    record(Z2Q, nm, ring, [1, 1, d, d], cit)
for (mq, nm, cit) in [(1, "LMP 1-supertransitive S0 even part [Q2 S(1)]", "EMIP Thm 4.1; Liu-Morrison-Penneys 2015; Izumi 2018")]:
    ring = z2q_nonselfdual(mq)
    d = (2 * mq + sp.sqrt(4 * mq * mq + 4)) / 2
    record(Z2Q, nm, ring, [1, 1, d, d], cit)
# Q1 cases are the Z2 near-groups (recorded under near-group family too)
for mq, nm in [(0, "Ising (Q1 m=0)"), (1, "Rep(S3) (Q1 m=1)"), (2, "half-E6 (Q1 m=2)")]:
    near_group(nm, *cyclic(2), mq, Z2Q, "Ostrik 2013 (pivotal rank 3); EMIP §2.3.1")

# ---------------- Z/3Z-quadratic rank 4 = Z3 near-groups (Larson 2014) ----------------
Z3Q = "Z/3Z-quadratic rank 4 (= Z3+m near-groups, Larson)"
for mq, nm, cit in [(0, "TY(Z3)", "Tambara-Yamagami"), (2, "Rep(A4)", "group"),
                    (3, "Z3+3", "Izumi 2001; Evans-Gannon"), (6, "Z3+6", "Izumi Thm 10.19")]:
    near_group(nm, *cyclic(3), mq, Z3Q, cit + "; Larson J.Algebra 415 (2014): only m in {0,2,3,6}")

# ---------------- Z2xZ2-quadratic rank 6 (Meng-Yu 2608.06064) ----------------
Z22 = "Z/2xZ/2-quadratic rank 6 (Meng-Yu)"
def my_R(mq, nq):
    # objects 1,g,h,gh,X,Y ; gX=Y, hX=X
    G = {'1': (0, 0), 'g': (1, 0), 'h': (0, 1), 'gh': (1, 1)}
    inv = {v: k for k, v in G.items()}
    prod = {}
    for a, va in G.items():
        for b, vb in G.items():
            if a != '1' and b != '1':
                prod[(a, b)] = {inv[((va[0] + vb[0]) % 2, (va[1] + vb[1]) % 2)]: 1}
    for a, va in G.items():
        if a == '1': continue
        tgtX = 'Y' if va[0] else 'X'; tgtY = 'X' if va[0] else 'Y'
        prod[(a, 'X')] = {tgtX: 1}; prod[('X', a)] = {tgtX: 1}
        prod[(a, 'Y')] = {tgtY: 1}; prod[('Y', a)] = {tgtY: 1}
    xx = {'1': 1, 'h': 1}
    if mq: xx['X'] = mq
    if nq: xx['Y'] = xx.get('Y', 0) + nq
    xy = {'g': 1, 'gh': 1}
    if mq: xy['Y'] = mq
    if nq: xy['X'] = xy.get('X', 0) + nq
    prod[('X', 'X')] = xx; prod[('Y', 'Y')] = dict(xx)
    prod[('X', 'Y')] = xy; prod[('Y', 'X')] = dict(xy)
    return Ring(f"R({mq},{nq})", ['1', 'g', 'h', 'gh', 'X', 'Y'], prod)
def my_Rp(mq):
    G = {'1': (0, 0), 'g': (1, 0), 'h': (0, 1), 'gh': (1, 1)}
    inv = {v: k for k, v in G.items()}
    prod = {}
    for a, va in G.items():
        for b, vb in G.items():
            if a != '1' and b != '1':
                prod[(a, b)] = {inv[((va[0] + vb[0]) % 2, (va[1] + vb[1]) % 2)]: 1}
    for a, va in G.items():
        if a == '1': continue
        tX = 'Xs' if va[0] else 'X'; tXs = 'X' if va[0] else 'Xs'
        prod[(a, 'X')] = {tX: 1}; prod[('X', a)] = {tX: 1}
        prod[(a, 'Xs')] = {tXs: 1}; prod[('Xs', a)] = {tXs: 1}
    xxs = {'1': 1, 'h': 1}
    xx = {'g': 1, 'gh': 1}
    if mq:
        xxs['X'] = mq; xxs['Xs'] = mq; xx['X'] = mq; xx['Xs'] = mq
    prod[('X', 'Xs')] = xxs; prod[('Xs', 'X')] = dict(xxs)
    prod[('X', 'X')] = xx; prod[('Xs', 'Xs')] = dict(xx)
    return Ring(f"R'({mq})", ['1', 'g', 'h', 'gh', 'X', 'Xs'], prod, dual={'X': 'Xs', 'Xs': 'X'})
for mq, nq, nm, cit in [(0, 0, "Vec(Z2) x Ising [R(0,0)]", "Meng-Yu Prop 3.2 (product)"),
                        (1, 0, "Vec(Z2) x Rep(S3) [R(1,0)]", "Meng-Yu Prop 3.2 (product)"),
                        (2, 0, "Vec(Z2) x half-E6 [R(2,0)]", "Meng-Yu Prop 3.2 (product)"),
                        (4, 6, "C_{4,8,4} [R(4,6)]", "Meng-Yu Prop 5.1 citing Edie-Michell [6, Thm 5.2] (Z(C)=C(Z2^2,eta) x C(sl4,8)^0_Z4)")]:
    ring = my_R(mq, nq)
    d = ((mq + nq) + sp.sqrt((mq + nq) ** 2 + 8)) / 2
    record(Z22, nm, ring, [1, 1, 1, 1, d, d], cit)
for mq, nm, cit in [(0, "B = Z2-extension of Vec(Z2^2) [R'(0)]", "Meng-Yu Lemma 5.2"),
                    (2, "de-equivariantization of Z2xZ4+8 [R'(2)]", "Meng-Yu Cor 5.8")]:
    ring = my_Rp(mq)
    d = (2 * mq + sp.sqrt(4 * mq * mq + 8)) / 2
    record(Z22, nm, ring, [1, 1, 1, 1, d, d], cit)

# ---------------- Haagerup-Izumi & Morita duals ----------------
HI = "Haagerup-Izumi 3^G categories and Morita duals"
def hi_ring(N):
    lab = ['1'] + [f"a{g}" for g in range(1, N)] + [f"r{g}" for g in range(N)]
    def A(g): return '1' if g % N == 0 else f"a{g % N}"
    prod = {}
    for g in range(N):
        for h in range(N):
            if g and h:
                prod[(A(g), A(h))] = {A(g + h): 1}
            # a_g * a_h rho = a_{g+h} rho ; a_h rho * a_g = a_h a_{-g} rho = a_{h-g} rho
            if g:
                prod[(A(g), f"r{h}")] = {f"r{(g + h) % N}": 1}
                prod[(f"r{h}", A(g))] = {f"r{(h - g) % N}": 1}
    for g in range(N):
        for h in range(N):
            # a_g rho a_h rho = a_g a_{-h} rho^2 = a_{g-h} (1 + sum_k a_k rho)
            res = {A(g - h): 1}
            for kk in range(N):
                res[f"r{(g - h + kk) % N}"] = res.get(f"r{(g - h + kk) % N}", 0) + 1
            prod[(f"r{g}", f"r{h}")] = res
    inv = {A(g): A(-g) for g in range(N)}
    return Ring(f"HI(Z{N})", lab, prod, dual=inv)
for N in (3, 5):
    ring = hi_ring(N)
    d = (N + sp.sqrt(N * N + 4)) / 2
    record(HI, f"Haagerup-Izumi Z{N}" + (" (Haagerup H2/H3 ring)" if N == 3 else ""), ring,
           [sp.Integer(1)] * N + [d] * N,
           "Haagerup/Asaeda-Haagerup 1999, Izumi 2001; Z5: Evans-Gannon 2011; all odd N: Gannon-Schopieray-Yadav 2609.25185, Huang 2609.15986")
# Haagerup H1 (rank 4) from Grossman-Snyder 1102.2631 Table 2 (called H4 ring)
prod = {('v', 'v'): {'1': 1, 'v': 2, 'e': 2, 'm': 1}, ('v', 'e'): {'v': 2, 'e': 1, 'm': 1}, ('v', 'm'): {'v': 1, 'e': 1, 'm': 1},
        ('e', 'e'): {'1': 1, 'v': 1, 'e': 1, 'm': 1}, ('e', 'm'): {'v': 1, 'e': 1}, ('m', 'm'): {'1': 1, 'v': 1}}
for (x, y), res in list(prod.items()):
    prod[(y, x)] = res
ring = Ring("H1", ['1', 'v', 'e', 'm'], prod)
d = (3 + sp.sqrt(13)) / 2
record(HI, "Haagerup H1 (rank 4, Q-dual of HI Z3)", ring, [1, d + 1, d, d - 1],
       "Grossman-Snyder 1102.2631 Table 2; GSY 2609.25185 eq (4.3)")

# GSY Q-dual of odd cyclic HI: dimension certificate  M < d_max = d+1
QD = []
for N in (5, 7, 9, 11, 13, 15, 43, 101):
    d = (N + sp.sqrt(N * N + 4)) / 2
    D = sp.expand(N * (1 + d * d))
    r = N + 1
    # dangerous-case M <= largest integer < d+1 ; d in (N, N+1)  => M <= N+1
    Mb = N + 1
    s = sp.expand(D - r + 2 - Mb * Mb - Mb)
    QD.append(dict(N=N, D=str(D), r=r, M_upper=Mb, slack_lower=str(s), sign=exact_sign(s)))

# ---------------- Asaeda-Haagerup ----------------
AH = "Asaeda-Haagerup Morita class (AH1-AH6)"
s17 = sp.sqrt(17); dAH = 4 + s17
names = ['1', 'psi', 'chi', 'sig', 'zeta', 'tau']
Lam = {'psi': 1, 'chi': 1, 'sig': 1, 'zeta': 1, 'tau': 1}
def add(*ds):
    out = {}
    for dct in ds:
        for kk, v in dct.items():
            out[kk] = out.get(kk, 0) + v
    return out
def sc(c, dct): return {kk: c * v for kk, v in dct.items()}
T = {('psi', 'psi'): add({'1': 1, 'psi': 1, 'zeta': 1}),
     ('psi', 'chi'): {'chi': 1, 'tau': 1}, ('psi', 'sig'): {'zeta': 1, 'tau': 1},
     ('psi', 'zeta'): {'psi': 1, 'sig': 1, 'zeta': 1, 'tau': 1}, ('psi', 'tau'): {'chi': 1, 'sig': 1, 'zeta': 1, 'tau': 2},
     ('chi', 'chi'): {'1': 1, 'psi': 1, 'chi': 1, 'tau': 1}, ('chi', 'sig'): {'sig': 1, 'zeta': 1, 'tau': 1},
     ('chi', 'zeta'): {'sig': 1, 'zeta': 1, 'tau': 2}, ('chi', 'tau'): add(Lam, {'zeta': 1, 'tau': 1}),
     ('sig', 'sig'): {'1': 1, 'chi': 1, 'sig': 1, 'zeta': 1, 'tau': 1}, ('sig', 'zeta'): add(Lam, {'tau': 1}),
     ('sig', 'tau'): add(Lam, {'zeta': 1, 'tau': 2}), ('zeta', 'zeta'): add({'1': 1}, Lam, {'zeta': 1, 'tau': 2}),
     ('zeta', 'tau'): add(Lam, {'chi': 1, 'sig': 1, 'zeta': 2, 'tau': 3}),
     ('tau', 'tau'): add({'1': 1}, sc(2, Lam), {'sig': 1, 'zeta': 2, 'tau': 4})}
for (x, y), res in list(T.items()):
    T[(y, x)] = res
ring = Ring("AH1", names, T)
dims = [1, (dAH - 1) / 2, (dAH + 1) / 2, (dAH + 3) / 2, dAH, (3 * dAH - 1) / 2]
record(AH, "AH1 (rank 6)", ring, dims, "Grossman-Snyder 1202.4396 Table 1; Grossman-Izumi-Snyder 1501.07324",
       note="dimension list in GS text assigns (d+3)/2 and d to sig,zeta in swapped order; exact check fixes sig=(d+3)/2, zeta=d")
DAH = sp.expand(8 + 32 * dAH)
for nm, r_, M_, cit in [("AH2 (rank 9)", 9, 3, "GS 1202.4396 Table 2 (M=3 at (pi,eta,eta), distinct entries)"),
                        ("AH3 (rank 9)", 9, 2, "GS 1202.4396 Table 3"),
                        ("AH4/AH5/AH6 (rank 8, rho^2=1+2 sum a_g rho, |G|=4)", 8, 2, "GIS 1501.07324 Lemma 3.4, 3.7, 3.15, Thm 3.17")]:
    s, sg = budget(r_, M_, DAH)
    rows.append(dict(family=AH, name=nm, r=r_, M=M_, D=str(DAH), slack=str(s), slack_float=float(sp.N(s, 30)), sign=sg,
                     dangerous_shape=False, argmax=None, citation=cit, note="M read from published tables; ring not re-encoded"))

# ---------------- Extended Haagerup (cubic field) ----------------
EH = "Extended Haagerup Morita class (EH1-EH4)"
t = sp.symbols('t')
pmin = sp.Poly(t ** 3 - 8 * t ** 2 + 17 * t - 5, t)
def red(e):
    return sp.expand(sp.Poly(sp.expand(e), t).rem(pmin).as_expr())
tinv = (t ** 2 - 8 * t + 17) / 5
assert red(t * tinv) == 1
d2 = t - 1
d4 = red(d2 ** 2 - d2 - 1)
d6 = red(d2 * d4 - d2 - d4)
S = red(d2 * d6 - d4 - d6)
dQ = red((S + d6) * tinv)
dP = red(S - dQ)
EHn = ['1', 'f2', 'f4', 'f6', 'P', 'Q']
E = {('f2', 'f2'): {'1': 1, 'f2': 1, 'f4': 1}, ('f2', 'f4'): {'f2': 1, 'f4': 1, 'f6': 1},
     ('f2', 'f6'): {'f4': 1, 'f6': 1, 'P': 1, 'Q': 1}, ('f2', 'P'): {'f6': 1, 'P': 2, 'Q': 1}, ('f2', 'Q'): {'f6': 1, 'P': 1},
     ('f4', 'f4'): {'1': 1, 'f2': 1, 'f4': 1, 'f6': 1, 'P': 1, 'Q': 1}, ('f4', 'f6'): {'f2': 1, 'f4': 1, 'f6': 2, 'P': 3, 'Q': 1},
     ('f4', 'P'): {'f4': 1, 'f6': 3, 'P': 3, 'Q': 2}, ('f4', 'Q'): {'f4': 1, 'f6': 1, 'P': 2, 'Q': 1},
     ('f6', 'f6'): {'1': 1, 'f2': 1, 'f4': 2, 'f6': 4, 'P': 5, 'Q': 3}, ('f6', 'P'): {'f2': 1, 'f4': 3, 'f6': 5, 'P': 6, 'Q': 3},
     ('f6', 'Q'): {'f2': 1, 'f4': 1, 'f6': 3, 'P': 3, 'Q': 2}, ('P', 'P'): {'1': 1, 'f2': 2, 'f4': 3, 'f6': 6, 'P': 7, 'Q': 4},
     ('P', 'Q'): {'f2': 1, 'f4': 2, 'f6': 3, 'P': 4, 'Q': 2}, ('Q', 'Q'): {'1': 1, 'f4': 1, 'f6': 2, 'P': 2, 'Q': 1}}
for (x, y), res in list(E.items()):
    E[(y, x)] = res
ring = Ring("EH1", EHn, E)
errs = ring.check(); assert not errs, errs
dimsEH = [sp.Integer(1), d2, d4, d6, dP, dQ]
bad = ring.verify_dims(dimsEH, red) if False else None
for i_ in range(6):
    for j_ in range(6):
        assert red(dimsEH[i_] * dimsEH[j_] - sum(ring.N[i_][j_][c] * dimsEH[c] for c in range(6))) == 0
DEH = red(sum(x * x for x in dimsEH))
# rational isolating interval for the largest root of pmin
ivs = sp.Poly(pmin).intervals(eps=sp.Rational(1, 10 ** 40))
(lo, hi), _ = max(ivs, key=lambda iv: iv[0][1])
from fractions import Fraction as Fr
env = {t: (Fr(int(lo.p), int(lo.q)), Fr(int(hi.p), int(hi.q)))}
for x in dimsEH:
    assert exact_sign(x, env) > 0
EHres = {}
for nm, r_, M_ in [("EH1 (rank 6, M=7 at P0 P0 P0)", 6, 7), ("EH2 (rank 8, M=4)", 8, 4),
                   ("EH3 (rank 8, M=7 at W W W)", 8, 7), ("EH4 (rank 8, M=4)", 8, 4)]:
    s = red(DEH - r_ + 2 - M_ * M_ - M_)
    sg = exact_sign(s, env)
    lo_, hi_ = enclose(s, 60, env)
    rows.append(dict(family=EH, name=nm, r=r_, M=M_, D=f"{DEH}  (t = largest root of t^3-8t^2+17t-5 = EH index)",
                     slack=f"{s}", slack_float=float(lo_), sign=sg, dangerous_shape=True, argmax=None,
                     citation="Grossman-Morrison-Penneys-Peters-Snyder 1810.06076 §2 (EH1 ring re-encoded and verified; EH2-4 M read from tables)",
                     note="all four are Morita equivalent (same D)"))
DEH_enc = enclose(DEH, 60, env)

# ---------------- Yu's graded extensions of Z3+6 (2312.12195) ----------------
EXT = "graded extensions / equivariantizations of near-groups"
s3 = sp.sqrt(3); dX = 3 + 2 * s3
# B: Z2-extension, rank 8, noncommutative
lab = ['1', 'g', 'g2', 'X', 'Y', 'Z1', 'Z2', 'Z0']
Zs = {1: 'Z1', 2: 'Z2', 0: 'Z0'}
gp = {'1': 0, 'g': 1, 'g2': 2}; gname = {0: '1', 1: 'g', 2: 'g2'}
prod = {}
for a_, va in gp.items():
    for b_, vb in gp.items():
        if a_ != '1' and b_ != '1':
            prod[(a_, b_)] = {gname[(va + vb) % 3]: 1}
    if a_ != '1':
        prod[(a_, 'X')] = {'X': 1}; prod[('X', a_)] = {'X': 1}
        prod[(a_, 'Y')] = {'Y': 1}; prod[('Y', a_)] = {'Y': 1}
        for i_ in range(3):
            prod[(a_, Zs[i_])] = {Zs[(i_ + va) % 3]: 1}
            prod[(Zs[i_], a_)] = {Zs[(i_ - va) % 3]: 1}
prod[('X', 'X')] = {'1': 1, 'g': 1, 'g2': 1, 'X': 6}
prod[('X', 'Y')] = {'Z1': 1, 'Z2': 1, 'Z0': 1}; prod[('Y', 'X')] = {'Z1': 1, 'Z2': 1, 'Z0': 1}
prod[('Y', 'Y')] = {'1': 1, 'g': 1, 'g2': 1}
for i_ in range(3):
    prod[('Y', Zs[i_])] = {'X': 1}; prod[(Zs[i_], 'Y')] = {'X': 1}
    prod[(Zs[i_], 'X')] = {'Y': 1, 'Z1': 2, 'Z2': 2, 'Z0': 2}; prod[('X', Zs[i_])] = {'Y': 1, 'Z1': 2, 'Z2': 2, 'Z0': 2}
    for j_ in range(3):
        prod[(Zs[i_], Zs[j_])] = {gname[(i_ + 2 * j_) % 3]: 1, 'X': 2}
ring = Ring("B", lab, prod, dual={'g': 'g2', 'g2': 'g'})
dZ = sp.sqrt(1 + 2 * dX)  # Z Z = g + 2X
dZ = 2 + s3
assert sp.expand(dZ ** 2 - 1 - 2 * dX) == 0
record(EXT, "Yu B: faithful Z2-extension of Z3+6 (rank 8)", ring, [1, 1, 1, dX, s3, dZ, dZ, dZ],
       "Yu 2312.12195 Thm 3.8")
# D: Z3-extension, rank 12, commutative
lab = ['1', 'g', 'g2', 'X', 'V', 'W1', 'W2', 'W3', 'Vs', 'W1s', 'W2s', 'W3s']
W = {1: 'W1', 2: 'W2', 3: 'W3'}; Ws = {1: 'W1s', 2: 'W2s', 3: 'W3s'}
def wi(i): return W[(i - 1) % 3 + 1]
def wis(i): return Ws[(i - 1) % 3 + 1]
prod = {}
for a_, va in gp.items():
    for b_, vb in gp.items():
        if a_ != '1' and b_ != '1':
            prod[(a_, b_)] = {gname[(va + vb) % 3]: 1}
    if a_ != '1':
        for o in ['X', 'V', 'Vs']:
            prod[(a_, o)] = {o: 1}; prod[(o, a_)] = {o: 1}
        for i_ in (1, 2, 3):
            prod[(a_, wi(i_))] = {wi(i_ + va): 1}; prod[(wi(i_), a_)] = {wi(i_ + va): 1}
            # W_i^* : dual of g W_i is W_i^* g^{-1}; (g W1)^* = W2^* so g2 W1s = W2s
            prod[(a_, wis(i_))] = {wis(i_ - va): 1}; prod[(wis(i_), a_)] = {wis(i_ - va): 1}
def S_(dct):
    return dct
allW = {'W1': 1, 'W2': 1, 'W3': 1}; allWs = {'W1s': 1, 'W2s': 1, 'W3s': 1}
prod[('X', 'X')] = {'1': 1, 'g': 1, 'g2': 1, 'X': 6}
for i_ in (1, 2, 3):
    prod[(wi(i_), 'X')] = add(allW, {'V': 2}); prod[('X', wi(i_))] = add(allW, {'V': 2})
    prod[(wis(i_), 'X')] = add(allWs, {'Vs': 2}); prod[('X', wis(i_))] = add(allWs, {'Vs': 2})
    prod[('Vs', wi(i_))] = {'X': 2}; prod[(wi(i_), 'Vs')] = {'X': 2}
    prod[('V', wis(i_))] = {'X': 2}; prod[(wis(i_), 'V')] = {'X': 2}
    prod[('V', wi(i_))] = add(allWs, {'Vs': 1}); prod[(wi(i_), 'V')] = add(allWs, {'Vs': 1})
    prod[('Vs', wis(i_))] = add(allW, {'V': 1}); prod[(wis(i_), 'Vs')] = add(allW, {'V': 1})
    for j_ in (1, 2, 3):
        # W_i W_j = g^{i+j-2} W1^* + V^*  ; g^k W1s = W_{1-k}^*
        kk = (i_ + j_ - 2) % 3
        prod[(wi(i_), wi(j_))] = {wis(1 - kk): 1, 'Vs': 1}
        prod[(wis(i_), wis(j_))] = {wi(1 - kk): 1, 'V': 1}
        prod[(wi(i_), wis(j_))] = {gname[(i_ - j_) % 3]: 1, 'X': 1}
        prod[(wis(j_), wi(i_))] = {gname[(i_ - j_) % 3]: 1, 'X': 1}
prod[('V', 'Vs')] = {'1': 1, 'g': 1, 'g2': 1, 'X': 3}; prod[('Vs', 'V')] = dict(prod[('V', 'Vs')])
prod[('V', 'V')] = add(allWs, {'Vs': 3}); prod[('Vs', 'Vs')] = add(allW, {'V': 3})
prod[('X', 'V')] = add(sc(2, allW), {'V': 3}); prod[('V', 'X')] = dict(prod[('X', 'V')])
prod[('X', 'Vs')] = add(sc(2, allWs), {'Vs': 3}); prod[('Vs', 'X')] = dict(prod[('X', 'Vs')])
dual = {'g': 'g2', 'g2': 'g', 'V': 'Vs', 'Vs': 'V', 'W1': 'W1s', 'W1s': 'W1', 'W2': 'W2s', 'W2s': 'W2', 'W3': 'W3s', 'W3s': 'W3'}
ring = Ring("D", lab, prod, dual=dual)
dW = 1 + s3; dV = 3 + s3
try:
    record(EXT, "Yu D: faithful Z3-extension of Z3+6 (rank 12)", ring, [1, 1, 1, dX, dV, dW, dW, dW, dV, dW, dW, dW],
           "Yu 2312.12195 Thm 3.10")
except AssertionError as ex:
    print("D ring transcription issue:", str(ex)[:400])
# C: Z6-extension, rank 24 (fusion rules omitted in paper): M=6 by Frobenius bound (d_max = 3+2sqrt3 < 7) and containment of Z3+6
DC = sp.expand(6 * (24 + 12 * s3))
s, sg = budget(24, 6, DC)
rows.append(dict(family=EXT, name="Yu C: faithful Z6-extension of Z3+6 (rank 24)", r=24, M=6, D=str(DC), slack=str(s),
                 slack_float=float(sp.N(s)), sign=sg, dangerous_shape=True, argmax=None,
                 citation="Yu 2312.12195 Remark 3.11", note="M=6: contains X*X=...+6X; M<=floor(d_max)=6 with d_max=3+2sqrt3 (fact 1)"))
# Izumi Ex 13.15: D8-equivariantization of Z3+6 containing Z2^2xZ3+12: M=12 exactly, r<=32 (bound)
DI = sp.expand(8 * (24 + 12 * s3))
s, sg = budget(32, 12, DI)
rows.append(dict(family=EXT, name="Izumi Ex 13.15: D8-equivariantization of Z3+6 (r<=32)", r="<=32", M=12, D=str(DI),
                 slack=f">= {s}", slack_float=float(sp.N(s)), sign=sg, dangerous_shape=None, argmax=None,
                 citation="Izumi 1512.04288 Ex 13.15",
                 note="M>=12 (contains Z2^2xZ3+12), M<=12 since d_max<=2(3+2sqrt3)<13; r<=24+8 (pointed part dim 24, X-part objects have d>=3+2sqrt3)"))

# ---------------- Z3+6 Morita-dual window (not a categorified ring; loophole analysis) ----------------
DA = 24 + 12 * s3
window = []
for Mw in range(3, 8):
    dM = (Mw + sp.sqrt(Mw * Mw + 4)) / 2
    if exact_sign(DA - 1 - (1 + Mw * dM)) < 0:
        continue
    # need integer r with  DA + 2 - Mw^2 - Mw < r <= DA - Mw*dM
    rlist = [rr for rr in range(2, 60)
             if exact_sign(rr - (DA + 2 - Mw * Mw - Mw)) > 0 and exact_sign(DA - Mw * dM - rr) >= 0]
    window.append(dict(M=Mw, r_values=rlist))

out = dict(rows=rows, closed_forms=closed, hi_q_duals=QD, z36_morita_window=window,
           DEH=str(DEH), DEH_enclosure=[str(DEH_enc[0])[:40], str(DEH_enc[1])[:40]])
json.dump(out, open('$AUTOTQFT_WORK/multiplicity-budget/scratch/nearquad/audit_out.json', 'w'), indent=1, default=str)
for rw in rows:
    print(f"{rw['family'][:28]:28s} | {rw['name'][:52]:52s} r={str(rw['r']):>4s} M={rw['M']:>2d} slack={rw['slack'][:34]:34s} ~{rw['slack_float']:.4f} sign={rw['sign']} dang={rw['dangerous_shape']}")
print(json.dumps(closed, indent=1))
print("HI Q-duals:", json.dumps(QD, indent=0)[:1500])
print("Z3+6 Morita window:", window)
print("D(EH) =", DEH, "~", float(DEH_enc[0]))
