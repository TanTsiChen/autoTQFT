# Independent referee recomputation (exact). slack = D - r + 2 - M^2 - M.
from sympy import sqrt, symbols, minimal_polynomial, Poly, real_roots, expand, simplify, Rational, factor, solve, S, nsimplify, sign
x = symbols('x')
def exact_sign(e):
    e = nsimplify(expand(e))
    if e == 0: return 0
    if e.is_Rational: return 1 if e > 0 else -1
    p = minimal_polynomial(e, x)
    rts = real_roots(Poly(p, x))
    # identify which root e is by isolating intervals (exact rational isolation from sympy)
    cand = [r for r in rts if abs((r - e).evalf(80)) < S(10)**-50]
    assert len(cand) == 1
    r = cand[0]
    # sign of an isolated real algebraic number: compare with 0 exactly
    return 1 if r > 0 else -1
def near_group(n, m):
    d = (m + sqrt(m*m + 4*n))/2
    D = n + d**2
    r = n + 1
    M = max(m, 1)
    return expand(D), expand(D - r + 2 - M*M - M), d
for name, n, m in [("Z3+6", 3, 6), ("half E6 = Z2+2", 2, 2), ("C3+3", 3, 3), ("R(1,1)", 1, 1), ("R(1,2)", 1, 2), ("R(1,3)", 1, 3), ("R(1,4)", 1, 4)]:
    D, s, d = near_group(n, m)
    print(name, "d =", simplify(d), " D =", simplify(D), " slack =", simplify(s), " ~", float(s), " sign", exact_sign(s), " minpoly", minimal_polynomial(s, x))
# rank-2 threshold: slack(l) < 3 - l for all l >= 1 (analytic), exact sign for l = 1..40
print("rank2 signs l=1..40:", [exact_sign(near_group(1, l)[1]) for l in range(1, 41)])
# near-group k-equivalence: polynomial form
n, k = symbols('n k', positive=True)
m = k*n
lhs_poly = 4*k**2*n**3*(k-2)
rhs_poly = 8*k*n**2 + 8*k*n - 4*n**2 - 8*n - 4
# derive: budget <=> k n s >= k^2 n^2 + 2kn - 2n - 2 with s = sqrt(k^2 n^2 + 4 n)
A = k**2*n**2 + 2*k*n - 2*n - 2
diff = expand((k*n)**2*(k**2*n**2 + 4*n) - A**2)
print("LHS^2-RHS^2 - (rhs_poly - lhs_poly) =", simplify(diff - (rhs_poly - lhs_poly)))
# integer k: check exact sign of slack for k=1..6, n=1..40 and compare with poly criterion
bad = []
for kk in range(1, 7):
    for nn in range(1, 41):
        D, s, d = near_group(nn, kk*nn)
        sg = exact_sign(s)
        crit = (lhs_poly - rhs_poly).subs({k: kk, n: nn})
        pred = 1 if crit < 0 else (0 if crit == 0 else -1)
        if (sg >= 0) != (pred >= 0) or (sg >= 0) != (kk <= 2): bad.append((kk, nn, sg, pred))
print("near-group k-criterion mismatches:", bad)
# general m (not multiple of n): budget <=> m <= 2n, for n = 1..30, m = 2..3n
bad2 = []
for nn in range(1, 31):
    for mm in range(2, 3*nn + 3):
        sg = exact_sign(near_group(nn, mm)[1])
        if (sg >= 0) != (mm <= 2*nn): bad2.append((nn, mm, sg))
print("general-m criterion (budget <=> m <= 2n) mismatches:", bad2)
# self-dual (X,X,X) threshold: minimal d = (M+sqrt(M^2+4))/2; budget needs d^2-1 >= M^2+M-2 i.e. Md >= M^2+M-2
for MM in range(1, 8):
    d = (MM + sqrt(MM**2 + 4))/2
    print("M", MM, "sign(M d - (M^2+M-2)) =", exact_sign(MM*d - (MM**2 + MM - 2)))
