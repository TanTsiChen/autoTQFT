"""Exact arithmetic in cyclotomic fields Q(zeta_n) (power basis, Fractions).

Exploratory tooling (not machine-checked).  An element is stored by its coordinates in the
power basis 1, z, ..., z^(phi(n)-1); since Z[zeta_n] has this power basis as an integral basis,
an element is an algebraic integer iff all coordinates are integers.
"""
from fractions import Fraction as Fr
from math import gcd
import cmath

_phi_cache = {}


def poly_mul(a, b):
    r = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                r[i + j] += x * y
    return r


def poly_divexact(a, b):
    a = list(a)
    q = [0] * (len(a) - len(b) + 1)
    for i in range(len(q) - 1, -1, -1):
        c = a[i + len(b) - 1] // b[-1]
        q[i] = c
        for j, y in enumerate(b):
            a[i + j] -= c * y
    assert all(v == 0 for v in a)
    return q


def cyclotomic_poly(n):
    if n in _phi_cache:
        return _phi_cache[n]
    p = [-1] + [0] * (n - 1) + [1]  # x^n - 1
    for d in range(1, n):
        if n % d == 0:
            p = poly_divexact(p, cyclotomic_poly(d))
    _phi_cache[n] = p
    return p


def totient(n):
    return sum(1 for i in range(1, n + 1) if gcd(i, n) == 1)


class Field:
    def __init__(self, n):
        self.n = n
        self.phi = cyclotomic_poly(n)
        self.deg = len(self.phi) - 1
        # reduction table: z^e for e < n
        self.powtab = []
        for e in range(n):
            self.powtab.append(self._reduce_monomial(e))

    def _reduce_monomial(self, e):
        v = [0] * (e + 1)
        v[e] = 1
        return tuple(Fr(c) for c in self._reduce(v))

    def _reduce(self, v):
        v = list(v)
        d = self.deg
        ph = self.phi
        for i in range(len(v) - 1, d - 1, -1):
            c = v[i]
            if c:
                for j in range(d + 1):
                    v[i - d + j] -= c * ph[j]
        v = v[:d] + [0] * max(0, d - len(v))
        return v

    def zero(self):
        return El(self, [Fr(0)] * self.deg)

    def const(self, c):
        v = [Fr(0)] * self.deg
        v[0] = Fr(c)
        return El(self, v)

    def root(self, e, c=1):
        """c * zeta_n^e"""
        e %= self.n
        return El(self, [Fr(c) * x for x in self.powtab[e]])

    def from_exps(self, d):
        """sum c * zeta^e for e -> c in dict"""
        v = [Fr(0)] * self.deg
        for e, c in d.items():
            if c:
                t = self.powtab[e % self.n]
                for i in range(self.deg):
                    if t[i]:
                        v[i] += c * t[i]
        return El(self, v)

    def from_pairs(self, pairs):
        acc = {}
        for e, c in pairs:
            acc[e % self.n] = acc.get(e % self.n, 0) + c
        return self.from_exps(acc)

    def units(self):
        return [u for u in range(1, self.n) if gcd(u, self.n) == 1] or [1]


class El:
    __slots__ = ("F", "v")

    def __init__(self, F, v):
        self.F = F
        self.v = list(v)

    def _c(self, o):
        if isinstance(o, El):
            return o
        return self.F.const(o)

    def __add__(self, o):
        o = self._c(o)
        return El(self.F, [a + b for a, b in zip(self.v, o.v)])

    __radd__ = __add__

    def __neg__(self):
        return El(self.F, [-a for a in self.v])

    def __sub__(self, o):
        return self + (-self._c(o))

    def __rsub__(self, o):
        return self._c(o) - self

    def __mul__(self, o):
        if not isinstance(o, El):
            o = Fr(o)
            return El(self.F, [a * o for a in self.v])
        r = poly_mul(self.v, o.v)
        return El(self.F, self.F._reduce(r))

    __rmul__ = __mul__

    def __eq__(self, o):
        o = self._c(o)
        return all(a == b for a, b in zip(self.v, o.v))

    def __hash__(self):
        return hash(tuple(self.v))

    def galois(self, u):
        F = self.F
        r = F.zero()
        for i, c in enumerate(self.v):
            if c:
                r = r + F.root(i * u, c)
        return r

    def is_integral(self):
        return all(c.denominator == 1 for c in self.v)

    def is_rational(self):
        return all(c == 0 for c in self.v[1:])

    def rat(self):
        assert self.is_rational(), self
        return self.v[0]

    def embed(self, u=1):
        z = cmath.exp(2j * cmath.pi * u / self.F.n)
        return sum(float(c) * z ** i for i, c in enumerate(self.v))

    def conj_abs_max(self):
        return max(abs(self.embed(u)) for u in self.F.units())

    def inverse(self):
        # norm trick: product of all other conjugates
        F = self.F
        prod = F.const(1)
        for u in F.units():
            if u != 1:
                prod = prod * self.galois(u)
        nm = self * prod
        assert nm.is_rational() and nm.rat() != 0
        return prod * (1 / nm.rat())

    def __truediv__(self, o):
        if not isinstance(o, El):
            return self * (1 / Fr(o))
        return self * o.inverse()

    def __repr__(self):
        return "Cyc%d%s" % (self.F.n, [str(c) for c in self.v])


def legendre(a, p):
    a %= p
    if a == 0:
        return 0
    return 1 if pow(a, (p - 1) // 2, p) == 1 else -1


def sqrt_prime(F, p):
    """sqrt(p) (positive real) as an element of F, p prime."""
    n = F.n
    if p == 2:
        assert n % 8 == 0
        return F.root(n // 8) + F.root(-n // 8)
    assert n % p == 0
    g = F.from_exps({(n // p) * a: legendre(a, p) for a in range(1, p)})
    if p % 4 == 1:
        return g
    assert n % 4 == 0
    # g = i sqrt p
    return g * F.root(-n // 4)


def sqrt_sqfree(F, s):
    r = F.const(1)
    m = s
    p = 2
    while m > 1:
        if m % p == 0:
            r = r * sqrt_prime(F, p)
            m //= p
        p += 1
    return r
