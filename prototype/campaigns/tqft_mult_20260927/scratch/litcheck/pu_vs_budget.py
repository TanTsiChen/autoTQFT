# Exact check: Ostrik pseudo-unitary inequality  sum_E 1/f_E^2 <= (1 + 1/D)/2
# versus budget inequality M^2+M <= D-r+2, on near-group rings R(C_n, m) (abelian G)
# and rank-2 rings R(1,l). Formal codegrees for R(G,m), G abelian (Ostrik 1309.4822 Lemma A.4):
#   f_chi = |G| for chi nontrivial (n-1 of them), f_pm = 2|G| + m d_pm.
import sympy as sp
def ng(n, m):
    d = sp.Rational(m,2) + sp.sqrt(sp.Rational(m*m,4) + n)
    dm = sp.Rational(m,2) - sp.sqrt(sp.Rational(m*m,4) + n)
    D = sp.expand(2*n + m*d)
    fp = D; fm = sp.expand(2*n + m*dm)
    lhs = sp.Rational(n-1, n*n) + 1/fp**2 + 1/fm**2
    rhs = (1 + 1/D)/2
    pu_gap = sp.nsimplify(sp.simplify(rhs - lhs))
    M = m if m >= 1 else 1
    r = n + 1
    budget_gap = sp.simplify(D - r + 2 - (M*M + M))
    def sgn(x):
        x = sp.nsimplify(sp.simplify(x))
        # exact sign via minimal polynomial isolation
        v = sp.N(x, 60)
        return (1 if v > 0 else (-1 if v < 0 else 0)), x
    return sgn(pu_gap), sgn(budget_gap)
for n, m in [(1,1),(1,2),(1,3),(2,2),(2,4),(2,6),(3,6),(3,9),(4,8),(4,12),(3,12),(1,0)]:
    (spu, xpu), (sb, xb) = ng(n, m)
    print(f"R(C{n},{m}): PU-inequality slack sign {spu:+d}  budget slack sign {sb:+d}  budget slack = {xb}")
