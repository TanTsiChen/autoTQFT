"""Exact re-check of every slack value quoted in report-draft.md.
slack = D - r + 2 - M^2 - M.  Signs of a + b*sqrt(c) decided by exact squaring."""
from sympy import sqrt, Rational, simplify, nsimplify, Poly, symbols, real_roots, expand, radsimp, S
from fractions import Fraction

def sign_surd(expr):
    """exact sign of p + q*sqrt(c) (single surd), via sympy as_coeff decomposition."""
    e = radsimp(expand(expr))
    if e.is_Rational:
        return 1 if bool(e > 0) else (-1 if bool(e < 0) else 0)
    # collect rational part and one surd
    p = S(0); q = S(0); c = None
    for t in e.as_ordered_terms():
        if t.is_Rational:
            p += t
        else:
            co, rest = t.as_coeff_Mul()
            base = rest**2
            assert base.is_Rational, (t, rest)
            if c is None: c = base
            assert c == base, (c, base)
            q += co
    # sign of p + q*sqrt(c)
    sgn = lambda v: 1 if bool(v > 0) else (-1 if bool(v < 0) else 0)
    sp = sgn(p); sq = sgn(q)
    if sp >= 0 and sq >= 0: return 1 if (sp or sq) else 0
    if sp <= 0 and sq <= 0: return -1
    # opposite signs: compare p^2 and q^2 c
    diff = p**2 - q**2*c
    if diff == 0: return 0
    return sp if bool(diff > 0) else sq

def near_integral(kappa, k, M):
    d = (M + sqrt(M**2 + 4*kappa))/2
    D = 2*kappa + M*d          # = kappa + d^2
    r = k + 1
    Mg = max(1, M)             # valid when M > kappa or M in {0,1}; all uses below satisfy this
    return radsimp(expand(D - r + 2 - Mg**2 - Mg)), radsimp(expand(D))

rows = []
def ng(name, n, m, expect):
    s, D = near_integral(n, n, m)
    ok = simplify(s - expect) == 0
    rows.append((name, str(D), str(s), sign_surd(s), ok))

ng("Fibonacci R(1,1)", 1, 1, (1+sqrt(5))/2)
ng("R(1,2)", 1, 2, 2*sqrt(2)-2)
ng("R(1,3)", 1, 3, (3*sqrt(13)-11)/2)
ng("Rep S3 = Z2+1", 2, 1, 3)
ng("half-E6 Z2+2", 2, 2, 2*sqrt(3)-1)
ng("R(C2,4)", 2, 4, 4*sqrt(6)-9)
ng("R(C2,5)", 2, 5, (5*sqrt(33)-29)/2)
ng("Rep A4 = Z3+2", 3, 2, 4)
ng("Z3+3", 3, 3, (3*sqrt(21)-7)/2)
ng("Z3+6", 3, 6, 12*sqrt(3)-20)
ng("R(C3,7)", 3, 7, (7*sqrt(61)-55)/2)
ng("Z4+3 = Rep AGL(1,5)", 4, 3, 5)
ng("Z4+4 / Z2^2+4", 4, 4, 8*sqrt(2)-7)
ng("R(C4,8)", 4, 8, 16*sqrt(5)-35)
ng("R(C4,12)", 4, 12, 24*sqrt(10)-79)
ng("R(C4,16)", 4, 16, 32*sqrt(17)-139)
ng("Z5+5", 5, 5, (15*sqrt(5)-23)/2)
ng("R(C5,10)", 5, 10, 10*sqrt(30)-54)
ng("R(C5,15)", 5, 15, (105*sqrt(5)-243)/2)
ng("Z7+7", 7, 7, (7*sqrt(77)-47)/2)
ng("R(C7,14)", 7, 14, 28*sqrt(14)-104)
ng("Z2^2 x Z3 + 12 (=Z2xZ6+12)", 12, 12, 48*sqrt(3)-71)
ng("D8+2 (extra-special a=1)", 8, 2, 11)
# non-pointed K = Rep S3: kappa=6, k=3
for M, exp in [(12, 12*sqrt(42)-74), (15, (15*sqrt(249)-235)/2), (16, 16*sqrt(70)-134), (18, 18*sqrt(87)-170)]:
    s, D = near_integral(6, 3, M)
    rows.append((f"R(Rep S3,{M})", str(D), str(s), sign_surd(s), simplify(s-exp) == 0))
# k=2 family closed form and monotonicity
fam = []
for n in range(1, 13):
    s, _ = near_integral(n, n, 2*n)
    cf = 2*n*sqrt(n**2+n) - 2*n**2 - n + 1
    fam.append((n, str(radsimp(s)), simplify(s-cf) == 0, sign_surd(s - Rational(3, 4)), sign_surd(1 - s)))
# fixed-D rows: (name, D, r, M, expected)
fixed = [
 ("Ising", S(4), 3, 1, 1), ("TY(Z3)", S(6), 4, 1, 2),
 ("SU(2)_3", 5+sqrt(5), 4, 1, 1+sqrt(5)), ("SU(2)_4", S(12), 5, 1, 7), ("SU(2)_6", 16+8*sqrt(2), 7, 1, 9+8*sqrt(2)),
 ("Haagerup H1", (39+9*sqrt(13))/2, 4, 2, (23+9*sqrt(13))/2),
 ("Haagerup H3", (39+9*sqrt(13))/2, 6, 1, (27+9*sqrt(13))/2),
 ("AH1", 136+32*sqrt(17), 6, 6, 90+32*sqrt(17)),
 ("SU(3)_3", S(36), 10, 2, 22), ("SU(3)_5", 144+96*sqrt(2), 21, 2, 119+96*sqrt(2)),
 ("PSU(3)_5", 48+32*sqrt(2), 7, 2, 37+32*sqrt(2)), ("PSU(3)_7", 250+110*sqrt(5), 12, 3, 228+110*sqrt(5)),
 ("Rep(3^{1+2})", S(27), 11, 3, 6), ("Rep(A5)", S(60), 5, 2, 51),
 ("Yu Z2-ext of Z3+6", 48+24*sqrt(3), 8, 6, 24*sqrt(3)),
 ("Z3-graded ext of Z3+6 (r=12)", 72+36*sqrt(3), 12, 6, 20+36*sqrt(3)),
 ("Z(Z3+6)", (24+12*sqrt(3))**2, 27, 5, 953+576*sqrt(3)),
 ("D(S3)", S(36), 8, 1, 28), ("D(A4)", S(144), 14, 2, 126),
 ("Vec(Z2) x half-E6", 12+4*sqrt(3), 6, 2, 2+4*sqrt(3)),
 ("Yang-Lee categorical dim (warning row)", (5-sqrt(5))/2, 2, 1, (1-sqrt(5))/2),
 ("Galois conj of Z3+6 categorical dim (warning row)", 24-12*sqrt(3), 4, 6, -20-12*sqrt(3)),
]
for name, D, r, M, exp in fixed:
    s = radsimp(expand(D - r + 2 - M**2 - M))
    rows.append((name, str(radsimp(expand(D))), str(s), sign_surd(s), simplify(s-exp) == 0))
for row in rows: print(row)
print("k=2 family (n, slack, closed-form ok, sign(slack-3/4), sign(1-slack)):")
for f in fam: print(f)
# strict decrease of k=2 family, exact
# monotonicity is proved analytically (slack = 1 - 1/(1+sqrt(1+1/n))^2); here only a 50-digit display check
vals = [near_integral(n, n, 2*n)[0].evalf(50) for n in range(1, 13)]
print("k=2 family decreasing (50-digit display, proof is analytic):", all(vals[i] > vals[i+1] for i in range(11)))
# identity check of the closed form 1 - 1/(1+sqrt(1+1/n))^2
print("k=2 closed form identity:", all(simplify(near_integral(n, n, 2*n)[0] - (1 - 1/(1+sqrt(1+Rational(1, n)))**2)) == 0 for n in range(1, 13)))
# cubic minimal polynomials (sign certificates for SU(3)_4 etc.)
x = symbols('x')
for name, p, approx in [("SU(3)_4 slack", x**3-69*x**2-1500*x-5993, 87.03), ("PSU(3)_4 slack", x**3-15*x**2-268*x-811, 26.34),
                        ("SU(3)_6 slack", x**3-615*x**2-11706*x-33337, 633.56), ("E8-even D", x**4-45*x**3+375*x**2-1125*x+1125, 35.2385)]:
    rr = [float(t) for t in real_roots(Poly(p, x))]
    print(name, "real roots:", [round(t, 4) for t in rr])
# EH slack with t = largest root of t^3-8t^2+17t-5
t = symbols('t'); rt = max(real_roots(Poly(t**3-8*t**2+17*t-5, t)), key=float)
print("EH D ~", float(125*rt**2-450*rt+145), " EH3 slack ~", float(125*rt**2-450*rt+83))
print("ALL ROWS MATCH:", all(r[4] for r in rows))
