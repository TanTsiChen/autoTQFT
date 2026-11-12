"""Small exact cyclotomic matrices, with certified physical-embedding signs.

Thin FLINT arithmetic adapter for braid/control certificates. Coefficients are
rationals in ascending powers of exp(2*pi*i/conductor); no expression eval,
floating equality, assumed unitarity or category-validity authority.
"""
from functools import lru_cache
from math import gcd
import re

from flint import acb, arb, ctx, fmpq, fmpq_poly
import sympy


class UndecidedArithmetic(RuntimeError):
    pass


@lru_cache(maxsize=32)
def _polynomial(n):
    x = sympy.Symbol('x')
    return tuple(int(c) for c in reversed(sympy.Poly(sympy.cyclotomic_poly(n, x), x).all_coeffs()))


class Cyclotomic:
    def __init__(self, conductor):
        if type(conductor) is not int or conductor < 1:
            raise ValueError('conductor must be a positive integer')
        self.n = conductor
        self.mod = fmpq_poly(list(_polynomial(conductor)))
        self.degree = self.mod.degree()
        self.zero, self.one = fmpq_poly([]), fmpq_poly([1])
        self.w = fmpq_poly([0, 1]) % self.mod
        # Q(zeta_n) contains -zeta_n: for odd n its roots of unity have
        # order 2n, even when the supplied field generator has order n.
        self.torsion_order = conductor if conductor % 2 == 0 else 2*conductor
        self.torsion_root = self.w if conductor % 2 == 0 else -self.power(self.w,(conductor+1)//2)

    def spectral_root(self, order):
        if type(order) is not int or order not in (self.n,self.torsion_order):
            raise ValueError('exchange spectrum must use the declared field root or its full torsion root')
        return self.w if order == self.n else self.torsion_root

    def decode(self, raw):
        if not isinstance(raw, list) or len(raw) > self.degree:
            raise ValueError('expected exact power coordinates of degree below the conductor polynomial')
        if any(type(x) is not int and (type(x) is not str or not re.fullmatch(r'-?\d+(?:/\d+)?', x)) for x in raw):
            raise ValueError('coefficients must be integers or rational strings, never floats or booleans')
        return fmpq_poly([fmpq(x) for x in raw])

    def encode(self, x):
        return [str(x[i]) for i in range(len(x))]

    def mul(self, a, b):
        return (a*b) % self.mod

    def inv(self, a):
        if not a:
            raise ZeroDivisionError('zero algebraic denominator')
        g, s, _ = a.xgcd(self.mod)
        if g.degree() != 0:
            raise ValueError('noninvertible field element')
        return (s/g[0]) % self.mod

    def power(self, a, exponent):
        if type(exponent) is not int:
            raise ValueError('integer exponent required')
        if exponent < 0:
            return self.power(self.inv(a), -exponent)
        out = self.one
        while exponent:
            if exponent & 1:
                out = self.mul(out, a)
            a = self.mul(a, a)
            exponent //= 2
        return out

    def automorphism(self, a, k):
        if type(k) is not int or gcd(k, self.n) != 1:
            raise ValueError('invalid cyclotomic automorphism')
        root, out = self.power(self.w, k % self.n), self.zero
        for i in reversed(range(len(a))):
            out = self.mul(out, root) + a[i]
        return out

    def conj(self, a):
        return self.automorphism(a, -1)

    def positive(self, a, *, bits=256):
        # scientific-ref:Python_FLINT_certified_balls@0.9.0
        # A strict certified interval sign only; finite precision may abstain.
        if a != self.conj(a):
            raise ValueError('positivity requires an exactly real number')
        if not a:
            return False
        with ctx.workprec(bits):
            root = (acb(0, 1)*arb.pi()*2/self.n).exp()
            value = acb(0)
            for i in reversed(range(len(a))):
                value = value*root + acb(a[i])
            if value.real > 0:
                return True
            if value.real < 0:
                return False
        raise UndecidedArithmetic('sign interval straddles zero; no acceptance or refutation')

    def matrix(self, raw):
        if not isinstance(raw, list) or not raw or not isinstance(raw[0], list) or not raw[0]:
            raise ValueError('nonempty matrix required')
        width = len(raw[0])
        if any(not isinstance(row, list) or len(row) != width for row in raw):
            raise ValueError('ragged matrix')
        return [[self.decode(x) for x in row] for row in raw]

    def encode_matrix(self, a):
        return [[self.encode(x) for x in row] for row in a]

    def eye(self, n):
        return [[self.one if i == j else self.zero for j in range(n)] for i in range(n)]

    def mm(self, a, b):
        if len(a[0]) != len(b):
            raise ValueError('matrix dimensions disagree')
        return [[sum((self.mul(x, b[k][j]) for k, x in enumerate(row) if x), self.zero)
                 for j in range(len(b[0]))] for row in a]

    def adj(self, a):
        return [[self.conj(a[j][i]) for j in range(len(a))] for i in range(len(a[0]))]

    def scale(self, a, s):
        return [[self.mul(x, s) for x in row] for row in a]

    def sub(self, a, b):
        return [[x-y for x, y in zip(row, other)] for row, other in zip(a, b)]

    def trace(self, a):
        return sum((a[i][i] for i in range(len(a))), self.zero)

    def rref(self, rows, width):
        rows = [list(row) for row in rows]
        pivots = []
        for col in range(width):
            start = len(pivots)
            match = next((i for i in range(start, len(rows)) if rows[i][col]), None)
            if match is None:
                continue
            rows[start], rows[match] = rows[match], rows[start]
            inverse_pivot = self.inv(rows[start][col])
            rows[start] = [self.mul(x, inverse_pivot) for x in rows[start]]
            for i in range(len(rows)):
                if i != start and rows[i][col]:
                    factor = rows[i][col]
                    rows[i] = [x-self.mul(factor, y) for x, y in zip(rows[i], rows[start])]
            pivots.append(col)
        return rows, pivots

    def inverse(self, a):
        n = len(a)
        if len(a[0]) != n:
            raise ValueError('square matrix required')
        rows, pivots = self.rref([row+eye for row, eye in zip(a, self.eye(n))], n)
        if len(pivots) != n:
            raise ValueError('singular matrix')
        return [row[n:] for row in rows]

    def nullspace(self, rows, width):
        reduced, pivots = self.rref(rows, width)
        basis = []
        for j in range(width):
            if j in pivots:
                continue
            vector = [self.zero]*width
            vector[j] = self.one
            for i, pivot in enumerate(pivots):
                vector[pivot] = -reduced[i][j]
            basis.append(vector)
        return basis

    def mpow(self, a, exponent):
        if type(exponent) is not int:
            raise ValueError('integer matrix exponent required')
        if exponent < 0:
            return self.mpow(self.inverse(a), -exponent)
        result = self.eye(len(a))
        while exponent:
            if exponent & 1:
                result = self.mm(result, a)
            a = self.mm(a, a)
            exponent //= 2
        return result

    def positive_gram(self, q, *, bits=256):
        n = len(q)
        if len(q[0]) != n or q != self.adj(q):
            raise ValueError('Gram matrix must be Hermitian')
        # Exact Hermitian Schur complements; certified positive real pivots.
        a = [row.copy() for row in q]
        for k in range(n):
            pivot = a[k][k]
            if not self.positive(pivot, bits=bits):
                raise ValueError('Gram matrix is not positive definite')
            pi = self.inv(pivot)
            for i in range(k+1, n):
                for j in range(k+1, n):
                    a[i][j] -= self.mul(self.mul(a[i][k], pi), a[k][j])

    def word(self, generators, word):
        if not isinstance(word, list):
            raise ValueError('finite signed-generator word required')
        result, inverses = self.eye(len(generators[0])), {}
        for letter in word:
            if type(letter) is not int or not 1 <= abs(letter) <= len(generators):
                raise ValueError('word uses an unavailable generator')
            g = generators[abs(letter)-1]
            if letter < 0:
                if letter not in inverses:
                    inverses[letter] = self.inverse(g)
                g = inverses[letter]
            result = self.mm(result, g)
        return result

    def projective_key(self, a):
        lead = next((x for row in a for x in row if x), None)
        if lead is None:
            raise ValueError('zero matrix has no projective class')
        return tuple(tuple(str(c) for c in self.encode(x)) for row in self.scale(a, self.inv(lead)) for x in row)
