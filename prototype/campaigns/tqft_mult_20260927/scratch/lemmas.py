# Exact symbolic checks of the scalar lemmas used in the ring-level proofs.
import sympy as sp
M, t, d, s, T, e, kap, k = sp.symbols('M t d s T e kappa k', real=True)

# (A) Theorem B margin: 2(M^2-1) - (M-1)(M+2) = M(M-1)
print('B margin:', sp.factor(2*(M**2-1) - (M-1)*(M+2)))
# (C) integral: (M+1)^2-1 - (M-1)(M+2) = M+2
print('C margin:', sp.expand((M+1)**2-1 - (M-1)*(M+2)))

# (G) slack identity in the self-dual case.  d^2 = 1 + s + M d, e = d - M, sigma = 1+s.
sigma = 1 + s
# Sum_i (d_i^2-1) = d^2 - 1 + T; substitute d^2 -> 1+s+M d.
lhs = (1 + s + M*d) - 1 + T - (M-1)*(M+2)
# claim 1: slack = 2 sigma + T + 1 - M - sigma^2/d^2  (using d^2 = sigma + M d)
claim1 = 2*sigma + T + 1 - M - sigma**2/d**2
# check claim1 - lhs vanishes modulo d^2 - sigma - M d: rewrite sigma = d^2 - M d
sub = {s: d**2 - M*d - 1}
print('slack identity 1:', sp.simplify((claim1 - lhs).subs(sub)))
# claim 2: slack = M(2e-1) + e^2 + T + 1 with e = d - M
claim2 = M*(2*(d-M)-1) + (d-M)**2 + T + 1
print('slack identity 2:', sp.simplify((claim2 - lhs).subs(sub)))

# (K) generalized near-group: d^2 = kappa + M d, f = 2kappa - k + 1 + M d - M^2 - M
f = 2*kap - k + 1 + M*d - M**2 - M
claimK = 3*kap - k + 1 - M - kap**2/d**2
print('R(K,M) identity:', sp.simplify((claimK - f).subs({kap: d**2 - M*d})))

# window cubic: M^3-2M^2-4M+4 at M=3+t has positive coefficients
print('cubic at 3+t:', sp.Poly(sp.expand(((3+t)**3 - 2*(3+t)**2 - 4*(3+t) + 4)), t).all_coeffs())
# tau(M) < M-3+1/M^2 : M^2(M^2+4) - (M^2+2-2/M^2)^2 = 4(2M^2-1)/M^4
print('tau lemma:', sp.simplify(M**2*(M**2+4) - (M**2+2-2/M**2)**2 - 4*(2*M**2-1)/M**4))
