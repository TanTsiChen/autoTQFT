"""Exclude budget violations for ANY fusion category of a given FP dimension D in Q(sqrt c).
Shape forced by facts (1)-(2): self-dual X, N_XX^X = M >= 3 = max multiplicity.
Parameters: r = rank, g = #invertibles (pointed part), u = #noninvertible simples other than X.
Exact filters:
 (W) window:  D+2-M^2-M < r  and  1 + M*delta_M <= d_X^2 <= D - (r-1)
 (A) FPdim(C_pt)=g divides D (ENO Prop 8.15: D/g algebraic integer)
 (F) X is the unique simple of its dimension (others have d^2 <= 1+S_other < d_X^2), so every
     invertible fixes X, X (x) X* contains all g invertibles: d_X^2 >= g + M d_X
 (U) S_other := sum_{Y != 1,X}(d_Y^2-1) = D - r + 1 - d_X^2 must be >= u (each noninvertible Y has d_Y^2 >= 2)
Survivors are printed for hand analysis."""
import sympy as sp
from exact_lib import exact_sign

def alg_int_quot(D, g):
    x = sp.expand(D / g)
    p = sp.minimal_polynomial(x, sp.Symbol('y'))
    P = sp.Poly(p)
    lc = P.LC()
    return all(sp.Rational(cf, lc).q == 1 for cf in P.all_coeffs())

def survivors(D, name):
    D = sp.expand(D)
    res = []
    M = 3
    while True:
        dM = (M + sp.sqrt(M * M + 4)) / 2
        if exact_sign(D - 1 - (1 + M * dM)) < 0:
            break
        rlo = D + 2 - M * M - M
        for r in range(2, int(float(sp.N(D))) + 2):
            if exact_sign(r - rlo) <= 0:
                continue
            if exact_sign(D - (r - 1) - (1 + M * dM)) < 0:
                continue
            for u in range(0, r - 1):
                g = r - 1 - u
                if g < 1:
                    continue
                if not alg_int_quot(D, g):
                    continue
                dMg = (M + sp.sqrt(M * M + 4 * g)) / 2
                sg = sp.expand(D - r + 1 - (g + M * dMg))
                if exact_sign(sg - u) < 0:
                    continue
                res.append(dict(M=M, r=r, g=g, u=u, S_other_max=float(sp.N(sg)), dX_min=float(sp.N(dMg)),
                                dX2_max=float(sp.N(D - g - 2 * u))))
        M += 1
    print(f"{name}: D={D} ~ {float(sp.N(D)):.4f}; surviving (M,r,g,u): {len(res)}")
    for x in res[:40]:
        print("   ", x)
    return res

s3, s2, s13 = sp.sqrt(3), sp.sqrt(2), sp.sqrt(13)
survivors(24 + 12 * s3, "Z3+6 (and every category of this FP dimension, e.g. all Morita duals)")
survivors(16 + 8 * s2, "Z4+4 / Z2^2+4")
survivors(sp.Rational(39, 2) + 9 * s13 / 2, "Haagerup")
survivors(sp.expand(10 + 5 * (5 + sp.sqrt(45)) / 2), "Z5+5")
survivors(sp.Rational(21, 2) + 3 * sp.sqrt(21) / 2, "Z3+3")
