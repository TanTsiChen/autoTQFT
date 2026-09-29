"""Exact checks of the equivalent forms and of the rank-one-extension slack identity."""
import sympy as sp
import numpy as np
import itertools
from residual import exact_sign

k, M, e = sp.symbols('k M e', positive=True)
d = (M + sp.sqrt(M**2 + 4*k))/2
# 1) slack identity for K u {X}:  e + k + 1 + M d - M^2 - M  ==  e + 2k + 1 - M - (k/d)^2
lhs = e + k + 1 + M*d - M**2 - M
rhs = e + 2*k + 1 - M - (k/d)**2
print('rank-one-extension slack identity:', sp.simplify(sp.radsimp(lhs - rhs)) == 0)
# 2) Budget(S) <=> M <= 3k - rK  (e = k - rK), exhaustive exact check
bad = []
for kk in range(1, 31):
    for ee in ([0] + list(range(3, 3*kk))):          # e = 0 (pointed) or e >= 3
        for MM in range(1, 3*kk + 12):
            sl = sp.expand(ee + kk + 1 + MM*(MM + sp.sqrt(MM**2 + 4*kk))/2 - MM**2 - MM)
            if (exact_sign(sl) >= 0) != (MM <= 3*kk - (kk - ee)):
                bad.append((kk, ee, MM))
print('Budget(K u X) <=> M <= 3k - rK exceptions (k<=30):', bad[:10], len(bad))
# 3) m = 2n: slack = 1 - (n/d)^2 in (3/4, 1)
n = sp.symbols('n', positive=True)
dn = n + sp.sqrt(n**2 + n)
print('m=2n slack - (1-(n/d)^2):', sp.simplify(sp.radsimp((n + 1 + 2*n*dn - 4*n**2 - 2*n) - (1 - (n/dn)**2))))
# 4) trace form  D - r = sum_{c != 1} d_c tr(N_c)  on near-group R(Z3,6) and Rep(S3)-extension M=16 (exact)
def ng_ring(nn, mm):
    r = nn + 1; X = nn
    N = np.zeros((r, r, r), dtype=np.int64)
    for g in range(nn):
        for h in range(nn):
            N[g, h, (g + h) % nn] = 1
        N[g, X, X] = N[X, g, X] = N[X, X, g] = 1
    N[X, X, X] = mm
    return N
def trace_form_check(N, dims):
    r = N.shape[0]
    D = sum(x**2 for x in dims)
    tf = sum(dims[c]*sum(int(N[c, i, i]) for i in range(r)) for c in range(1, r))
    return sp.simplify(sp.radsimp(D - r - tf)) == 0, sp.expand(D - r)
dZ = 3 + 2*sp.sqrt(3)
print('trace form Z3+6:', trace_form_check(ng_ring(3, 6), [1, 1, 1, dZ]))
from knear import ring_from, S3
dS = 8 + sp.sqrt(70)
print('trace form Rep(S3)-ext M=16:', trace_form_check(ring_from(S3, [1, 1, 2], 16), [1, 1, 2, dS]))
# 5) Drinfeld-centre form D - r = sum_Y n_Y (d_Y - n_Y), L = I(1)
# Rep(S3): Z = D(S3); I(1) = (e,triv)+(C3,triv)+(C2,triv) with dims 1,2,3
print('Rep(S3):', (1*(1 - 1) + 1*(2 - 1) + 1*(3 - 1)), '== D - r =', 6 - 3)
# Vec(S3): I(1) = (e,1) + (e,sgn) + 2(e,std): n_Y = d_Y
print('Vec(S3):', 1*(1 - 1) + 1*(1 - 1) + 2*(2 - 2), '== D - r =', 6 - 6)
# 6) categorical-dimension version fails for Galois conjugates (Yang-Lee, conjugate Z3+6)
dimYL = 1 + ((1 - sp.sqrt(5))/2)**2
print('Yang-Lee: dim - r + 2 - (M^2+M) =', sp.expand(dimYL - 2 + 2 - 2), 'sign', exact_sign(sp.expand(dimYL - 2)))
dimZc = 24 - 12*sp.sqrt(3)
print('conj Z3+6: dim - r + 2 - 42 =', sp.expand(dimZc - 4 + 2 - 42), 'sign', exact_sign(sp.expand(dimZc - 44)))
# 7) Heisenberg 3^{1+2}: two-distinct extremal slack M^2 - M
print('Rep(3^{1+2}): D - r + 2 - M^2 - M =', 27 - 11 + 2 - 12, ' = M^2 - M =', 9 - 3)
# 8) SU(2)_k slack (M = 1): exact values k=1..6
for kk in range(1, 7):
    D2 = sp.nsimplify(sp.simplify((kk + 2)/(2*sp.sin(sp.pi/(kk + 2))**2)))
    print('SU(2)_%d: D =' % kk, D2, ' slack = D - r =', sp.simplify(D2 - (kk + 1)))
# 9) Haagerup H3 (rank 6, M = 1): slack = 3(d^2 - 1) = 9 d
dH = (3 + sp.sqrt(13))/2
print('Haagerup H3 slack =', sp.expand(3*(dH**2 - 1)), '=', sp.expand(9*dH))
