"""Exact checks of family rings: m-fold Haagerup-Izumi rings, Rep(S3)-near-integral rings,
quadratic (single-orbit) rings.  Fusion ring axioms verified with integer arithmetic;
budget decided exactly with sympy algebraic numbers."""
import itertools, numpy as np, sympy as sp

def check_fusion_ring(N, dual):
    r = N.shape[0]
    for a in range(r):
        for b in range(r):
            assert N[0, a, b] == (a == b) and N[a, 0, b] == (a == b)
            assert N[a, b, 0] == (b == dual[a])
            for c in range(r):
                assert N[a, b, c] == N[dual[a], c, b] == N[c, dual[b], a], (a, b, c)
    # associativity: sum_e N_ab^e N_ec^f = sum_e N_bc^e N_ae^f
    lhs = np.einsum('abe,ecf->abcf', N, N); rhs = np.einsum('bce,aef->abcf', N, N)
    assert (lhs == rhs).all()

def exact_slack(N):
    r = N.shape[0]; x = sp.symbols('x')
    S = sum(N[a].astype(float) for a in range(r)); w, V = np.linalg.eig(S)
    v = np.abs(V[:, np.argmax(w.real)].real); v = v / v[0]
    ds = []
    for a in range(r):
        rts = sp.real_roots(sp.Poly(sp.Matrix(N[a].tolist()).charpoly(x).as_expr(), x))
        ds.append(min(rts, key=lambda z: abs(float(z) - v[a])))
    M = int(N.max())
    e = sum(d**2 - 1 for d in ds) - (M - 1)*(M + 2)
    e = sp.nsimplify(sp.radsimp(sp.simplify(e)))
    return M, e

def HI_ring(n, m):
    # basis: 0..n-1 = group Z_n ; n..2n-1 = g rho ; rho g = g^{-1} rho ; rho^2 = 1 + m sum_k k rho
    r = 2*n; N = np.zeros((r, r, r), dtype=np.int64)
    def mul(a, b):  # returns dict basis->coeff
        out = {}
        if a < n and b < n: out[(a+b) % n] = 1
        elif a < n: out[n + (a + b - n) % n] = 1
        elif b < n: out[n + ((a - n) - b) % n] = 1          # (g rho) h = g h^{-1} rho
        else:
            g, h = a - n, b - n                              # (g rho)(h rho) = g h^{-1} rho^2
            gh = (g - h) % n
            out[gh] = out.get(gh, 0) + 1
            for k in range(n): out[n + (gh + k) % n] = out.get(n + (gh + k) % n, 0) + m
        return out
    for a in range(r):
        for b in range(r):
            for c, v in mul(a, b).items(): N[a, b, c] = v
    dual = [(-a) % n for a in range(n)] + [n + g for g in range(n)]
    return N, dual

print("m-fold Haagerup-Izumi rings rho^2 = 1 + m sum g rho (G = Z_n):")
for n in range(1, 8):
    for m in range(0, 6):
        N, dual = HI_ring(n, m)
        check_fusion_ring(N, dual)
        M, e = exact_slack(N)
        holds = sp.N(e, 50) >= 0 if e != 0 else True
        expect = (m <= 2) if n == 1 else True
        assert bool(holds) == expect, (n, m, e)
    print(f"  n={n}: fusion-ring axioms OK for m<=5; budget holds for all m" + (" iff m<=2 (this is R(1,m))" if n == 1 else ""))

def repS3_ring(kappa):
    # basis 0=1, 1=s (sign), 2=rho (dim 2), 3=X
    N = np.zeros((4, 4, 4), dtype=np.int64)
    prod = {(1,1):{0:1},(1,2):{2:1},(2,1):{2:1},(2,2):{0:1,1:1,2:1},
            (1,3):{3:1},(3,1):{3:1},(2,3):{3:2},(3,2):{3:2},(3,3):{0:1,1:1,2:2,3:kappa}}
    for a in range(4):
        N[0,a,a] = 1; N[a,0,a] = 1
    for (a,b), dct in prod.items():
        for c, v in dct.items(): N[a,b,c] = v
    return N, [0,1,2,3]
viol = []
for kappa in range(0, 41):
    N, dual = repS3_ring(kappa); check_fusion_ring(N, dual)
    M, e = exact_slack(N)
    if kappa >= 3:
        assert M == kappa
    if e != 0 and sp.N(e, 50) < 0: viol.append(kappa)
print("Rep(S3)-near-integral ring X^2 = 1+s+2rho+kX: axioms OK k<=40; violators k =", viol[:3], "...", viol[-1], "count", len(viol))
assert viol == list(range(16, 41))

# quadratic single-orbit ring with stabilizer H != G: G = Z_4, H = {0,2}, X_c for c in G/H (2 elements)
# X^2 = sum_{h in H} h + m0 X_0 + m1 X_1 ; need m1 = m_{c^{-1}} = m1 (c = c^{-1} in Z4/H = Z2)
def quad_ring(m0, m1):
    n = 4; r = 6  # 0..3 group, 4 = X_0 = X, 5 = X_1 = g X (g=1)
    N = np.zeros((r, r, r), dtype=np.int64)
    def coset(g): return g % 2
    def mul(a, b):
        out = {}
        if a < 4 and b < 4: out[(a+b) % 4] = 1
        elif a < 4: out[4 + (coset(a) + (b-4)) % 2] = 1
        elif b < 4: out[4 + ((a-4) + coset(b)) % 2] = 1
        else:
            c = ((a-4) + (b-4)) % 2   # X_c X_c' = g_c g_c' X^2
            # X^2 = 0 + 2 + m0 X_0 + m1 X_1 ; multiply by coset rep g with coset c
            for h in (0, 2): out[(h + c) % 4] = out.get((h + c) % 4, 0) + 1
            out[4 + c] = out.get(4 + c, 0) + m0
            out[4 + (1 + c) % 2] = out.get(4 + (1 + c) % 2, 0) + m1
        return out
    for a in range(r):
        for b in range(r):
            for c, v in mul(a, b).items(): N[a, b, c] = v
    dual = [0, 3, 2, 1, 4, 5]
    return N, dual
cnt = 0
for m0 in range(0, 6):
    for m1 in range(0, 6):
        N, dual = quad_ring(m0, m1)
        try:
            check_fusion_ring(N, dual)
        except AssertionError:
            continue
        M, e = exact_slack(N); cnt += 1
        assert e == 0 or sp.N(e, 50) > 0, (m0, m1, e)
print("single-orbit quadratic rings over Z4 with stabilizer Z2 (orbit size 2): valid rings checked =", cnt, "; all satisfy the budget")
