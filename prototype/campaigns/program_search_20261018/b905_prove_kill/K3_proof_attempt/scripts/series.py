"""Exact truncated series in t=q^(1/2); no floating-point arithmetic here."""
from fractions import Fraction
from math import comb


def mul(a, b):
    m = min(len(a), len(b)) - 1
    out = [0] * (m + 1)
    for i, x in enumerate(a[:m + 1]):
        if x:
            for j, y in enumerate(b[:m + 1 - i]):
                if y:
                    out[i + j] += x * y
    return out


def power(a, exponent):
    out = [1] + [0] * (len(a) - 1)
    while exponent:
        if exponent & 1:
            out = mul(out, a)
        exponent >>= 1
        if exponent:
            a = mul(a, a)
    return out


def sigma(n, exponent):
    return sum(d ** exponent for d in range(1, n + 1) if n % d == 0)


def eta_inverse(c, m):
    result = [1] + [0] * m
    for j in range(1, m // 2 + 1):
        factor = [0] * (m + 1)
        for r in range(m // (2 * j) + 1):
            factor[2 * j * r] = comb(c + r - 1, r)
        result = mul(result, factor)
    return result


def basic_forms(m):
    # C=(theta_3^4+theta_4^4)/2; x=theta_2^4/16.
    c = [0] * (m + 1)
    c[0] = 1
    for r in range(1, m // 2 + 1):
        c[2 * r] = 24 * sigma(r, 1) - (48 * sigma(r // 2, 1) if r % 2 == 0 else 0)
    triangular = [0] * (m + 1)
    for r in range(m + 1):
        j = r * (r + 1)
        if j <= m:
            triangular[j] = 1
    x = [0] + power(triangular, 4)[:m]
    return c, x


def modular_bases(k, m):
    """Vacuum Gamma_0(2) basis and its S-slash, divided by eta^(8k)."""
    c, x = basic_forms(m)
    xs = [Fraction(b, 2) - Fraction(a, 16) for a, b in zip(c, x)]
    cs = [-Fraction(a, 2) - 12 * b for a, b in zip(c, x)]
    eta = eta_inverse(8 * k, m)
    v, s = [], []
    for j in range(k + 1):
        v.append(mul(mul(power(c, 2 * k - 2 * j), power(x, 2 * j)), eta))
        s.append(mul(mul(power(cs, 2 * k - 2 * j), power(xs, 2 * j)), eta))
    return v, s


def poly_mul(a, b):
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return out
