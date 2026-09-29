"""Exact near-group / rank-one-extension slack computations for the multiplicity budget.

slack(R) := D - r + 2 - M^2 - M.
For the ring  K u {X},  X X = M X + reg(K),  K X = X K scalar,  FPdim K = k, rank K = rK:
    d = (M + sqrt(M^2 + 4k))/2,   slack = (k - rK) + s(k, M),   s(k, M) = k + 1 - M + M k / d.
Near-group R(G, m): k = rK = n = |G|, M = m (m >= 1).
All sign decisions below are exact (sympy on Q(sqrt(.)) numbers via squaring certificates).
"""
import sympy as sp

k, M, n, m = sp.symbols('k M n m', positive=True)


def d_of(kk, MM):
    return (MM + sp.sqrt(MM**2 + 4*kk)) / 2


def s_of(kk, MM):
    """near-group-type slack without the (k - rK) term"""
    dd = d_of(kk, MM)
    return sp.nsimplify(kk + 1 + MM*dd - MM**2 - MM)


def sign_quadratic(expr):
    """exact sign of an element a + b*sqrt(c) (a,b rational, c squarefree integer)"""
    expr = sp.expand(expr)
    a, b, c = sp.Rational(0), sp.Rational(0), None
    for term in sp.Add.make_args(expr):
        coeff, rest = term.as_coeff_Mul()
        if rest == 1:
            a += coeff
        else:
            # rest is sqrt(c) possibly times rational
            base = rest
            if base.is_Pow and base.exp == sp.Rational(1, 2):
                if c is None:
                    c = base.base
                assert c == base.base, (expr, c, base)
                b += coeff
            else:
                raise ValueError(expr)
    # sign of a + b sqrt(c), exact
    if b == 0:
        return sp.sign(a)
    if a == 0:
        return sp.sign(b)
    if a > 0 and b > 0:
        return 1
    if a < 0 and b < 0:
        return -1
    # opposite signs: compare a^2 with b^2 c
    lhs, rhs = a*a, b*b*c
    if lhs == rhs:
        return 0
    if a > 0:
        return 1 if lhs > rhs else -1
    return 1 if rhs > lhs else -1


def symbolic_checks():
    out = {}
    # (i) slack identity  s = n + 1 - m + m n / d  (d^2 = m d + n)
    dd = d_of(n, m)
    s1 = n + 1 + m*dd - m**2 - m
    s2 = n + 1 - m + m*n/dd
    out['identity_s_equals_n+1-m+mn/d'] = sp.simplify(sp.radsimp(s1 - s2)) == 0
    # (ii) squared criterion: when RHS := m^2+2m-2n-2 >= 0,  s>=0  <=>  m^2(2n+1-m) >= (m-n-1)^2
    lhs = (m*sp.sqrt(m**2 + 4*n))**2
    rhs = (m**2 + 2*m - 2*n - 2)**2
    out['squared_difference'] = sp.factor(sp.expand(lhs - rhs))
    out['target_form'] = sp.expand(4*(m**2*(2*n + 1 - m) - (m - n - 1)**2))
    out['squared_matches_target'] = sp.expand(lhs - rhs - 4*(m**2*(2*n + 1 - m) - (m - n - 1)**2)) == 0
    # operator's m = k n form
    kk = sp.symbols('kk', positive=True)
    op = sp.expand((m**2*(2*n + 1 - m) - (m - n - 1)**2).subs(m, kk*n))
    operator = sp.expand(-(4*kk**2*n**3*(kk - 2) - (8*kk*n**2 + 8*kk*n - 4*n**2 - 8*n - 4))/4)
    out['operator_kn_form_matches'] = sp.expand(op - operator) == 0
    # (iii) concavity: s''(m) = -1 + (m^3 + 6 n m)/(m^2+4n)^(3/2), and (m^2+4n)^3 - m^2 (m^2+6n)^2 = 12 m^2 n^2 + 64 n^3 > 0
    s_m = n + 1 - m - m**2/2 + m*sp.sqrt(m**2 + 4*n)/2
    s2m = sp.simplify(sp.diff(s_m, m, 2))
    out['s_second_derivative'] = s2m
    out['s2_check'] = sp.simplify(s2m - (-1 + (m**3 + 6*n*m)/(m**2 + 4*n)**sp.Rational(3, 2))) == 0
    out['concavity_polynomial'] = sp.factor(sp.expand((m**2 + 4*n)**3 - m**2*(m**2 + 6*n)**2))
    # (iv) s(n,2n) - 3/4 > 0:  4n^2(n^2+n) - (2n^2+n-1/4)^2 = n/2 - 1/16
    out['m=2n_gap_poly'] = sp.expand(4*n**2*(n**2 + n) - (2*n**2 + n - sp.Rational(1, 4))**2)
    # s(n,2n) in closed form
    out['s(n,2n)'] = sp.simplify(n + 1 + 2*n*d_of(n, 2*n) - 4*n**2 - 2*n)
    return out


def table():
    rows = []
    def add(name, kk, rK, MM, note):
        dd = d_of(kk, MM)
        slack = sp.expand((kk - rK) + kk + 1 + MM*dd - MM**2 - MM)
        rows.append((name, kk, rK, MM, sp.nsimplify(dd), slack, sign_quadratic(slack), note))
    # rank 2 R(1,l)
    for l in range(1, 5):
        add(f'R(C1,{l})', 1, 1, l, 'categorifiable iff l<=1 (Ostrik 2003)')
    for l in range(1, 7):
        add(f'R(C2,{l})', 2, 2, l, 'categorifiable iff l<=2 (Ostrik rank 3 + pseudo-unitarity)')
    for l in [2, 3, 6, 7, 9]:
        add(f'R(C3,{l})', 3, 3, l, 'categorifiable iff l in {0,2,3,6} (Larson)')
    for (G, l) in [('C4', 4), ('C2^2', 4), ('C4', 8), ('C2^2', 8), ('C4', 12), ('C5', 5), ('C5', 10), ('C5', 15),
                   ('C6', 12), ('C6', 18), ('C7', 7), ('C7', 14), ('C7', 21), ('C7', 42)]:
        nn = int(G[1:]) if '^' not in G else 4
        add(f'R({G},{l})', nn, nn, l, '')
    return rows


def m2n_family(N=12):
    res = []
    for nn in range(1, N + 1):
        s = sp.expand(nn + 1 + 2*nn*d_of(nn, 2*nn) - 4*nn**2 - 2*nn)
        # exact: s > 3/4 ?
        res.append((nn, s, sign_quadratic(sp.expand(s - sp.Rational(3, 4))), float(s)))
    # monotone decreasing check (exact pairwise)
    dec = all(sign_quadratic_general(res[i][1] - res[i + 1][1]) == 1 for i in range(len(res) - 1))
    return res, dec


def sign_quadratic_general(expr):
    """exact sign for sums of two square roots and a rational via minimal polynomial isolation."""
    expr = sp.expand(expr)
    x = sp.Symbol('x')
    p = sp.Poly(sp.minimal_polynomial(expr, x), x)
    val = sp.N(expr, 60)
    ivs = p.intervals(eps=sp.Rational(1, 10**30))
    hits = [(a, b) for (a, b), mult in ivs if a <= val <= b]
    assert len(hits) == 1, (expr, hits)
    a, b = hits[0]
    if a > 0:
        return 1
    if b < 0:
        return -1
    if a == b == 0:
        return 0
    raise ValueError('interval straddles zero', expr)


if __name__ == '__main__':
    for kk, v in symbolic_checks().items():
        print(kk, ':', v)
    print('\n name | k | rK | M | d | slack | sign | note')
    for r in table():
        print(r[0], '|', r[1], '|', r[2], '|', r[3], '|', r[4], '|', r[5], '|', r[6], '|', float(r[5]), '|', r[7])
    fam, dec = m2n_family()
    print('\n m=2n family (n, exact slack, sign(slack-3/4), float):')
    for f in fam:
        print(f)
    print('strictly decreasing (exact pairwise):', dec)
