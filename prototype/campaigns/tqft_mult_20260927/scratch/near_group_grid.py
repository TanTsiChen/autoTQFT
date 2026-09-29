# Exact integer sign decisions on the near-group and R(K,M) families.
import sympy as sp
from math import isqrt

def sign_A_plus_m_sqrt(A, m, Delta):
    """exact sign of A + m*sqrt(Delta), m >= 0, Delta >= 0 integers"""
    if m == 0 or Delta == 0:
        return (A > 0) - (A < 0)
    if A >= 0:
        return 1
    lhs, rhs = m * m * Delta, A * A
    return (lhs > rhs) - (lhs < rhs)

bad = 0; cnt = 0
# R(K,M): 2f = 4kappa - 2k + 2 - M^2 - 2M + M sqrt(M^2 + 4 kappa)
for kappa in range(1, 81):
    for k in range(1, kappa + 1):
        for M in range(0, 3 * kappa - k + 8):
            A = 4 * kappa - 2 * k + 2 - M * M - 2 * M
            s = sign_A_plus_m_sqrt(A, M, M * M + 4 * kappa)
            cnt += 1
            if (s < 0) != (M >= 3 * kappa - k + 1) or s == 0:
                bad += 1; print('bad', kappa, k, M, s)
print('R(K,M) grid (kappa<=80, all k<=kappa): cases', cnt, 'mismatches/zeros', bad)

# near-group n = kappa = k: violation <=> m >= 2n+1
print('near-group check is the k=kappa slice of the grid above')

# operator's claim (4) for m = k n
n, kk = sp.symbols('n k', positive=True)
m = kk * n
diff = sp.expand((m**2 + 2*m - 2*n - 2)**2 - m**2*(m**2 + 4*n))
claim = sp.expand(4*kk**2*n**3*(kk - 2) - (8*kk*n**2 + 8*kk*n - 4*n**2 - 8*n - 4))
print('operator (4) polynomial equals squared form:', sp.simplify(diff - claim) == 0)
# exact slack of Z3+6 : f = 2n+1-m + m d with... direct: D-r+2-M^2-M
d = (6 + sp.sqrt(36 + 12)) / 2
print('Z3+6 slack:', sp.nsimplify(sp.expand(3 + 6*d + 1 - 36 - 6)), ' =? 12 sqrt3 - 20')
