# Exact checks of the budget inequality M^2+M <= D - r + 2 on near-group rings R(G, k|G|), n=|G|.
# slack(n,k) = n + m*d + 1 - (m^2+m), m=k*n, d=(m+sqrt(m^2+4n))/2.
from sympy import sqrt, Rational, simplify, nsimplify, expand, Symbol
def slack(n,k):
    m=k*n; d=(m+sqrt(m*m+4*n))/2
    return expand(n + m*d + 1 - (m*m+m))
def sign_exact(e):
    # e = a + b*sqrt(c) with a,b rational; decide sign exactly
    e = expand(e)
    a = e.subs({s:0 for s in e.atoms(sqrt)}) if False else None
    from sympy import Poly, minimal_polynomial
    # use comparison of squares
    from sympy import Add
    rat = sum(t for t in Add.make_args(e) if t.is_Rational)
    irr = expand(e - rat)
    # irr = b*sqrt(c) with b>0 or <0
    if irr == 0: return (rat>0) - (rat<0)
    b_sign = 1 if irr.evalf(50) > 0 else -1  # sign of single surd term b*sqrt(c) is sign(b), exact since sqrt(c)>0
    irr2 = expand(irr**2)
    if rat >= 0 and b_sign > 0: return 1 if (rat>0 or irr2>0) else 0
    if rat <= 0 and b_sign < 0: return -1
    # opposite signs: compare rat^2 with irr^2
    if rat > 0:  # irr negative
        return 1 if rat**2 > irr2 else (-1 if rat**2 < irr2 else 0)
    else:        # rat<0, irr positive
        return 1 if irr2 > rat**2 else (-1 if irr2 < rat**2 else 0)
bad=[]
for n in range(1,61):
    s2 = slack(n,2); s3 = slack(n,3)
    assert sign_exact(s2) == 1, (n,2,s2)
    assert sign_exact(s3) == -1, (n,3,s3)
    # k=2 slack in (3/4, 1)
    assert sign_exact(s2 - Rational(3,4)) == 1 and sign_exact(1 - s2) == 1, (n, s2)
print("k=2 holds with slack in (3/4,1) and k=3 fails, exactly, for n=1..60")
for n in (1,3,7,11,19): print(n, slack(n,2), float(slack(n,2)))
