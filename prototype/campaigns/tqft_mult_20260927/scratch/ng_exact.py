"""Exact checks for the near-group / generalized near-group multiplicity budget.
All inequality decisions are exact (sympy / exact sign of a + b*sqrt(c))."""
import sympy as sp
from fractions import Fraction as Fr
from math import isqrt

m, n, k, t, u, M = sp.symbols('m n k t u M', positive=True)

# ---------- symbolic identities ----------
P = m**3 - 2*n*m**2 - 2*(n+1)*m + (n+1)**2
assert sp.expand(P - (m**2*(m-2*n-1) + (m-n-1)**2)) == 0
L = m**2 + 2*m - 2*n - 2
s2 = m**2 + 4*n
assert sp.expand(L**2 - m**2*s2 - 4*P) == 0
# m = k n specialization
lhs = 4*k**2*n**3*(k-2); rhs = 8*k*n**2 + 8*k*n - 4*n**2 - 8*n - 4
assert sp.expand(4*P.subs(m, k*n) - (lhs - rhs)) == 0
assert sp.expand(rhs - 4*(n+1)*((2*k-1)*n - 1)) == 0
# generalized: t = FPdim(A), u = 2t - r_A
Pp = M**3 - (t+u)*M**2 - 2*(1+u)*M + (1+u)**2
Lp = M**2 + 2*M - 2 - 2*u
assert sp.expand(Lp**2 - M**2*(M**2+4*t) - 4*Pp) == 0
assert sp.expand(Pp - (M**2*(M-(t+u)-1) + (M-1-u)**2)) == 0
assert sp.expand(Pp.subs({t: n, u: n}) - P.subs(m, M)) == 0
# M*theta_M > M^2+1-1/M^2  <=>  M^2(M^2+4) - (M^2+2-2/M^2)^2 = (8M^2-4)/M^4
assert sp.simplify(M**2*(M**2+4) - (M**2+2-2/M**2)**2 - (8*M**2-4)/M**4) == 0
# slack identity for near-group: n + m d + 1 - m^2 - m == d^2 + 1 - m^2 - m
d = (m + sp.sqrt(m**2+4*n))/2
assert sp.simplify(d**2 - (n + m*d)) == 0
# k-family closed form slack
dk = (k*n + sp.sqrt(k**2*n**2 + 4*n))/2
slack_k = n + k*n*dk + 1 - k**2*n**2 - k*n
closed = (2-k)*n + 1 - 2/(k**2 + 2/n + k*sp.sqrt(k**2 + 4/n))
for kv in range(1, 6):
    for nv in range(1, 40):
        a = sp.nsimplify(slack_k.subs({k: kv, n: nv}))
        b = sp.nsimplify(closed.subs({k: kv, n: nv}))
        assert sp.simplify(sp.radsimp(a - b)) == 0, (kv, nv)
# k=2 closed form 1 - 1/(1+sqrt(1+1/n))^2
for nv in range(1, 60):
    a = slack_k.subs({k: 2, n: nv})
    b = 1 - 1/(1 + sp.sqrt(1 + sp.Rational(1, nv)))**2
    assert sp.simplify(sp.radsimp(a - b)) == 0
print("symbolic identities OK")

# ---------- exact sign of a + b*sqrt(c) (a,b rational, c>=0 integer) ----------
def sign_surd(a, b, c):
    a, b = Fr(a), Fr(b)
    r = isqrt(c)
    if r*r == c:
        v = a + b*r
        return (v > 0) - (v < 0)
    if b == 0:
        return (a > 0) - (a < 0)
    if a >= 0 and b >= 0: return 1 if (a > 0 or b > 0) else 0
    if a <= 0 and b <= 0: return -1
    # opposite signs: compare a^2 with b^2 c
    diff = a*a - b*b*c
    if a > 0:  # a>0,b<0
        return (diff > 0) - (diff < 0)
    else:      # a<0,b>0
        return (diff < 0) - (diff > 0)

def ng_slack(nv, mv):
    """slack = D - r + 2 - M^2 - M for R(G,m), |G|=nv, as (a,b,c) meaning a + b sqrt(c)."""
    if mv == 0:
        return (Fr(nv - 1), Fr(0), 0)          # M=1, D=2n, r=n+1
    # d = (m + sqrt(m^2+4n))/2 ; slack = d^2 + 1 - m^2 - m ; d^2 = n + m d
    c = mv*mv + 4*nv
    # d^2 = n + m*(m/2) + (m/2) sqrt(c)
    a = Fr(nv) + Fr(mv*mv, 2) + 1 - mv*mv - mv
    b = Fr(mv, 2)
    return (a, b, c)

# exhaustive exact check: holds iff m <= 2n
bad = []
for nv in range(1, 401):
    for mv in range(0, 3*nv + 6):
        sg = sign_surd(*ng_slack(nv, mv))
        holds = sg >= 0
        if holds != (mv <= 2*nv):
            bad.append((nv, mv, sg))
        if sg == 0 and mv > 0:
            bad.append(('tight', nv, mv))
print("near-group threshold m<=2n exact check n<=400, m<=3n+5: mismatches =", bad[:5], len(bad))

# largest real root of P_n lies in (2n, 2n+1): exact via sympy real_roots for small n
for nv in range(1, 30):
    poly = sp.Poly(P.subs(n, nv), m)
    rr = [r for r in sp.real_roots(poly)]
    top = max(rr)
    assert 2*nv < top < 2*nv + 1
    assert len(rr) == 3 and min(rr) < 0 and 0 < sorted(rr)[1] < sp.Rational(nv+1, 2)
print("root location OK for n<30")

# generalized near-integral threshold: holds iff M <= t+u = 3N - r
def gen_slack(N, r, K):
    # d = (K + sqrt(K^2+4N))/2, D = 2N + K d, rank = r+1 ; slack = D - (r+1) + 2 - K^2 - K
    c = K*K + 4*N
    a = Fr(2*N) + Fr(K*K, 2) - (r + 1) + 2 - K*K - K
    b = Fr(K, 2)
    return (a, b, c)
bad = []
for N in range(1, 120):
    for r in range(1, N+1):
        for K in range(3, 3*N + 4):
            holds = sign_surd(*gen_slack(N, r, K)) >= 0
            if holds != (K <= 3*N - r):
                bad.append((N, r, K))
print("generalized threshold K <= 3N - r check (N<120): mismatches", len(bad), bad[:5])

# exact slacks of named near-groups
def show(name, nv, mv):
    a, b, c = ng_slack(nv, mv)
    expr = sp.nsimplify(a) + sp.nsimplify(b)*sp.sqrt(c)
    print(f"{name:28s} n={nv:3d} m={mv:3d} slack = {sp.simplify(expr)}  ~ {float(expr):.6f}")
for nm, nv, mv in [("C1+0 (Z2 pointed)",1,0),("C1+1 Fibonacci",1,1),("C1+2 (not categorifiable)",1,2),
                   ("C1+3 (violates)",1,3),("C2+0 Ising",2,0),("C2+1 Rep S3",2,1),("C2+2 half E6",2,2),
                   ("C3+2 Rep A4",3,2),("C3+3",3,3),("C3+6",3,6),("C2^2+4",4,4),("Z4+4",4,4),
                   ("Z5+5",5,5),("Z2+4 (excluded, k=2)",2,4),("C3+7 (would violate)",3,7),("C3+9 (k=3)",3,9)]:
    show(nm, nv, mv)
for a_ in range(0, 6):
    nv, mv = 2**(2*a_+1), 2**a_
    a, b, c = ng_slack(nv, mv)
    val = sp.nsimplify(a) + sp.nsimplify(b)*sp.sqrt(c)
    assert sp.simplify(val - (3*4**a_ + 1 - 2**a_)) == 0
print("extraspecial slack 3*4^a+1-2^a OK a<=5")
for q in [3,4,5,7,8,9,11,13,16,17,19,23,25,27,29,31,32]:
    a, b, c = ng_slack(q-1, q-2)
    val = sp.nsimplify(a) + sp.nsimplify(b)*sp.sqrt(c)
    assert sp.simplify(val - q) == 0
print("AGL(1,q) slack = q OK")
# k=2 monotone decreasing, >3/4
vals = [1 - 1/(1 + sp.sqrt(1 + sp.Rational(1, nv)))**2 for nv in range(1, 50)]
for i in range(len(vals)-1):
    assert sp.simplify(vals[i] - vals[i+1]) > 0
    assert vals[i] > sp.Rational(3, 4)
print("k=2 slack strictly decreasing and > 3/4 (n<50) OK; s(1) =", sp.simplify(vals[0]))
# rank 2: R(1,l)
for l in range(0, 50):
    holds = sign_surd(*ng_slack(1, l)) >= 0
    assert holds == (l <= 2)
print("rank 2 threshold l<=2 OK (l<50)")
# n_min(m) closed form consistency: integer n >= n_min(m) iff m <= 2n
for mv in range(2, 300):
    delta = sp.sqrt(mv*mv + mv - 1)
    nmin = mv*mv + mv - 1 - mv*delta
    for nv in range(max(1, mv//2 - 3), mv//2 + 4):
        lhs_ = sp.nsimplify(nv - nmin)
        sg = sign_surd(nv - (mv*mv + mv - 1), mv, mv*mv + mv - 1)
        assert (sg >= 0) == (mv <= 2*nv), (mv, nv)
print("n_min(m) closed form consistent with m<=2n OK")
