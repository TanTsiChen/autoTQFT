"""Exact elimination on the marker matrices generated in check_words.py."""
from fractions import Fraction as F
from itertools import product
from math import prod
from check_words import graph


def eliminate(S, z, u):
    rows = [[F(v)+(z if i == j else 0) for j, v in enumerate(r)]+[F(u[i])]
            for i, r in enumerate(S)]
    pivots = []
    for j, row in enumerate(rows):
        d = row[j]
        pivots.append(d)
        assert d > 0
        rows[j] = row = [a/d for a in row]
        for i, other in enumerate(rows):
            if i != j and other[j]:
                rows[i] = [a-other[j]*b for a, b in zip(other, row)]
    return [row[-1] for row in rows], pivots


def mat(variant):
    S5, u, *_ = graph(variant, 1, -1, -1)
    return [[F(a, 5) for a in row] for row in S5], u


def dot(v, w):
    return sum(a*b for a, b in zip(v, w))


def sqnorm(v):
    return dot(v, v)


def network(S, u, z):
    a, b = [i for i, q in enumerate(u) if q]
    e = [int(k == b) for k in range(len(u))]
    return eliminate(S, z, e)[0][a]


def polynomial_check(variant, S, u):
    # Determinant and adjugate have degrees <= n and n-1. Test at n+1 integers.
    for z in range(len(u)+1):
        d = F(1)
        for p in eliminate(S, z, u)[1]:
            d *= p
        if variant == 449:
            assert d == (z+3)*(z+4)*(z**3+10*z**2+28*z+18)*(z**3+11*z**2+36*z+34)
            assert d*network(S, u, z) == (2*z+7)**2
        if variant == 450:
            assert d == z**6+20*z**5+160*z**4+652*z**3+1416*z**2+1535*z+637
            assert d*network(S, u, z) == (2*z+7)


def show(v):
    return ' '.join(str(x) for x in v)


def electric():
    # Pairs a+ib. The endpoint adjugate has diagonal 7 and off-diagonal f^2.
    def mul(s, t):
        x, y = s
        a, b = t
        return (x*a-y*b, x*b+y*a)
    for L, N, H, K in product((1, -1), repeat=4):
        f = H, -K
        y = mul(mul(f, f), (0, N))
        assert (14+2*L*y[0], y[1]) == (14+4*L*N*H*K, 0)


def moments(S, u):
    z = -F(1, 10)
    r = eliminate(S, z, u)[0]
    rr = eliminate(S, z, r)[0]
    return (dot(u, r), sqnorm(r), 2*dot(r, rr))


def ceiling(y, m):
    return -(-y*m // 1)


if __name__ == '__main__':
    electric()
    print('electric: all 16 endpoint adjugate checks pass')
    g_moms = [F(1), F(1), F(2)]
    g_moms = [j*(F(10, 9)**i+F(10, 49)**i) for i, j in enumerate(g_moms, 1)]
    for variant in (449, 450, 451):
        S, u = mat(variant)
        if variant != 451:
            polynomial_check(variant, S, u)
        r, pivots = eliminate(S, 0, u)
        rr = dot(u, r)
        print(variant, 'inverse times source', show(r))
        print('det, r, norm^2, transfer product', show([prod(pivots), rr, sqnorm(r), r[1]*r[5]]))
        if variant != 451:
            print('c(0)', network(S, u, 0))
        print('minimum pivot at -1/2', min(eliminate(S, -F(1, 2), u)[1]))
        rho = sqnorm(r)/25
        zw = (5*rr+4*F(6, 5))/25
        zg = (4*rr+5*F(6, 5))/25
        core, ports = (S, u) if variant != 451 else mat(450)
        c = network(core, ports, zw)
        print('rho W, lambda W, lambda G, cW(lambda W), cG(lambda G)', show(
              [rho, zw, zg, c, 2/((1+zg)*(3+zg)*(5+zg))]))
        assert zg <= F(9, 25)
        assert c > F(1, 320 if variant == 449 else 175)
        assert rho < (F(1, 80) if variant == 449 else F(3, 200))
        assert F(153, 100)*r[1]*r[5] < F(1, 38 if variant == 449 else 22)
        for w, g in [(5, 4), (4, 5)]:
            b0, b1, b2 = [(w*s+g*t)/25 for s, t in zip(moments(S, u), g_moms)]
            print((w, g), show([b1+b2, b0+b1]), 'ceilings in millionths',
                  ceiling(b1+b2, 10**6), ceiling(b0+b1, 10**6))
            assert max(b1+b2, b0+b1) < F(49, 50)
