"""For a given FP dimension D, list (M, r) pairs for which a fusion category of
dimension D could violate M^2+M <= D-r+2 (necessarily in the self-dual (X,X,X) shape):
   d_X >= delta_M = (M+sqrt(M^2+4))/2,  D + 2 - M^2 - M < r <= D - M*delta_M  (others have d>=1).
Also reports S_other upper bound  D - r + 1 - delta_M^2."""
import sympy as sp
from exact_lib import exact_sign, enclose

def windows(D, Mmax=200, rmax=4000):
    out = []
    for M in range(3, Mmax):
        dM = (M + sp.sqrt(M * M + 4)) / 2
        if exact_sign(D - 1 - (1 + M * dM)) < 0:
            break
        lo = D + 2 - M * M - M
        hi = D - M * dM
        rl = [r for r in range(max(2, int(float(sp.N(lo))) - 1), int(float(sp.N(hi))) + 2)
              if exact_sign(r - lo) > 0 and exact_sign(hi - r) >= 0]
        for r in rl:
            Sb = sp.expand(D - r + 1 - (1 + M * dM))
            out.append((M, r, float(sp.N(Sb))))
    return out

s3, s2, s5, s13, s17, s21 = map(sp.sqrt, (3, 2, 5, 13, 17, 21))
cases = {
    "Z3+6": 24 + 12 * s3,
    "Z3+3": sp.Rational(21, 2) + 3 * s21 / 2,
    "Z4+4 / Z2^2+4": 16 + 8 * s2,
    "Z2+2 (half-E6)": 6 + 2 * s3,
    "Z5+5": sp.expand(10 + 5 * (5 + sp.sqrt(45)) / 2),
    "Z2xZ4+8": sp.expand(16 + 8 * (4 + sp.sqrt(24))),
    "Z2^2xZ3+12": sp.expand(24 + 12 * (6 + sp.sqrt(48))),
    "Haagerup": sp.Rational(39, 2) + 9 * s13 / 2,
    "AH": 136 + 32 * s17,
    "Fibonacci": sp.Rational(5, 2) + s5 / 2,
}
for k, D in cases.items():
    w = windows(sp.expand(D))
    print(f"{k:18s} D~{float(sp.N(D)):9.3f}  violating windows (M, r, S_other_max):", w[:12], "..." if len(w) > 12 else "")
