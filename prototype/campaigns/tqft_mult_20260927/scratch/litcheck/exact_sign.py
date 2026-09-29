import sympy as sp
def sign_quadratic(x):
    """Exact sign of an element of Q(sqrt(c)) written as p + q*sqrt(c)."""
    x = sp.radsimp(sp.nsimplify(sp.expand(sp.radsimp(x))))
    x = sp.expand(x)
    surds = [a for a in x.atoms(sp.Pow) if a.exp == sp.Rational(1,2)]
    assert len(surds) <= 1, (x, surds)
    if not surds:
        return sp.sign(x), x
    s = surds[0]
    p = x.subs(s, 0); q = sp.expand((x - p)/s)
    assert p.is_Rational and q.is_Rational, (x, p, q)
    c = s**2
    # sign(p + q sqrt c)
    if p >= 0 and q >= 0: sg = 0 if (p == 0 and q == 0) else 1
    elif p <= 0 and q <= 0: sg = -1
    else:
        # opposite signs: compare p^2 vs q^2 c
        t = p*p - q*q*c
        sg = int(sp.sign(p)) if t > 0 else (-int(sp.sign(p)) if t < 0 else 0)
    return sg, x
def ng(n, m):
    s = sp.sqrt(m*m + 4*n)
    d = (m + s)/2; dm = (m - s)/2
    D = sp.expand(2*n + m*d)
    fp = D; fm = sp.expand(2*n + m*dm)
    lhs = sp.Rational(n-1, n*n) + 1/fp**2 + 1/fm**2
    rhs = (1 + 1/D)/2
    M = max(m, 1); r = n + 1
    return sign_quadratic(rhs - lhs), sign_quadratic(D - r + 2 - (M*M + M))
for n, m in [(1,1),(1,2),(1,3),(2,2),(2,4),(2,6),(3,6),(3,9),(4,8),(4,12),(3,12)]:
    (spu, xpu), (sb, xb) = ng(n, m)
    print(f"R(C{n},{m}): PU slack sign {spu:+d} ; budget slack sign {sb:+d} ; budget slack = {xb}")
