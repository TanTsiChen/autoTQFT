"""Exact helpers: fusion-ring checks, exact FP-dimension verification, exact sign decisions.

Sign decisions use rational interval arithmetic (integer square roots at growing
precision) and never floating point.  Floats are only used for display.
"""
from fractions import Fraction as Fr
from math import isqrt
import itertools
import sympy as sp


# ---------- rational interval enclosure of sympy expressions ----------
def _sqrt_interval(lo, hi, prec):
    # rational enclosure of sqrt on [lo,hi], lo>=0
    S = 10 ** prec
    def lower(q):
        q = Fr(q)
        if q <= 0:
            return Fr(0)
        # floor(sqrt(q*S^2))/S <= sqrt(q)
        num = q.numerator * S * S
        return Fr(isqrt(num // q.denominator), S)
    def upper(q):
        q = Fr(q)
        num = -(-q.numerator * S * S // q.denominator)  # ceil
        r = isqrt(num)
        if r * r < num:
            r += 1
        return Fr(r, S)
    return lower(lo), upper(hi)


def enclose(expr, prec=60, env=None):
    """Return rational (lo, hi) with lo <= value <= hi, exactly."""
    env = env or {}
    e = sp.sympify(expr)
    if e in env:
        return env[e]
    if e.is_Rational:
        q = Fr(int(e.p), int(e.q))
        return q, q
    if e.is_Add:
        lo = hi = Fr(0)
        for a in e.args:
            l, h = enclose(a, prec, env)
            lo += l; hi += h
        return lo, hi
    if e.is_Mul:
        lo = hi = Fr(1)
        for a in e.args:
            l, h = enclose(a, prec, env)
            c = [lo * l, lo * h, hi * l, hi * h]
            lo, hi = min(c), max(c)
        return lo, hi
    if e.is_Pow:
        b, x = e.args
        if x == sp.Rational(1, 2):
            l, h = enclose(b, prec, env)
            assert l >= 0
            return _sqrt_interval(l, h, prec)
        if x.is_Integer and x > 0:
            l, h = enclose(b, prec, env)
            c = [l ** int(x), h ** int(x)]
            if l <= 0 <= h and int(x) % 2 == 0:
                return Fr(0), max(c)
            return min(c), max(c)
        if x.is_Integer and x < 0:
            l, h = enclose(b, prec, env)
            assert l > 0 or h < 0, "division by interval containing 0"
            l2, h2 = enclose(b ** (-x), prec, env)
            return 1 / h2, 1 / l2
        if x == sp.Rational(-1, 2):
            l, h = enclose(sp.sqrt(b), prec, env)
            return 1 / h, 1 / l
    raise ValueError(f"cannot enclose {e!r}")


def exact_sign(expr, env=None):
    e = sp.expand(sp.sympify(expr))
    if e == 0:
        return 0
    for prec in (30, 60, 120, 240, 480):
        lo, hi = enclose(e, prec, env)
        if lo > 0:
            return 1
        if hi < 0:
            return -1
    raise RuntimeError(f"sign undecided for {e}")


# ---------- fusion rings ----------
class Ring:
    def __init__(self, name, labels, prod, dual=None):
        """prod: dict (a,b) -> dict c->mult for non-unit a,b; unit is labels[0]."""
        self.name = name
        self.L = list(labels)
        self.r = len(self.L)
        idx = {x: i for i, x in enumerate(self.L)}
        self.idx = idx
        r = self.r
        N = [[[0] * r for _ in range(r)] for _ in range(r)]
        for i in range(r):
            N[0][i][i] = 1
            N[i][0][i] = 1
        for (a, b), res in prod.items():
            ia, ib = idx[a], idx[b]
            for c, m in res.items():
                N[ia][ib][idx[c]] += m
        self.N = N
        self.dual = [idx[(dual or {}).get(x, x)] for x in self.L]

    def check(self):
        r, N, du = self.r, self.N, self.dual
        errs = []
        for a in range(r):
            for b in range(r):
                s = sum(N[a][b])
                if s == 0:
                    errs.append(f"empty product {self.L[a]}*{self.L[b]}")
        # associativity
        for a, b, c, e in itertools.product(range(r), repeat=4):
            lhs = sum(N[a][b][x] * N[x][c][e] for x in range(r))
            rhs = sum(N[b][c][x] * N[a][x][e] for x in range(r))
            if lhs != rhs:
                errs.append(f"assoc {self.L[a]},{self.L[b]},{self.L[c]}->{self.L[e]}: {lhs}!={rhs}")
                if len(errs) > 5:
                    return errs
        # Frobenius reciprocity  N_ab^c = N_{a* c}^b = N_{c b*}^a, N_ab^1 = delta
        for a, b, c in itertools.product(range(r), repeat=3):
            if not (N[a][b][c] == N[du[a]][c][b] == N[c][du[b]][a]):
                errs.append(f"FR {self.L[a]},{self.L[b]},{self.L[c]}")
                if len(errs) > 5:
                    return errs
        for a in range(r):
            for b in range(r):
                if N[a][b][0] != (1 if b == du[a] else 0):
                    errs.append(f"unit {self.L[a]},{self.L[b]}")
        return errs

    def M(self):
        return max(self.N[a][b][c] for a in range(self.r) for b in range(self.r) for c in range(self.r))

    def argmax(self):
        M = self.M()
        return [(self.L[a], self.L[b], self.L[c]) for a in range(self.r) for b in range(self.r)
                for c in range(self.r) if self.N[a][b][c] == M]

    def verify_dims(self, d, reduce=sp.expand):
        """d: list of sympy exprs (positive). Check d_a d_b = sum N_ab^c d_c exactly."""
        for a in range(self.r):
            for b in range(self.r):
                lhs = reduce(d[a] * d[b] - sum(self.N[a][b][c] * d[c] for c in range(self.r)))
                if lhs != 0:
                    return f"dim relation fails at {self.L[a]}*{self.L[b]}: {lhs}"
        for x in d:
            if exact_sign(x) <= 0:
                return "nonpositive dim"
        return None


def budget(r, M, D):
    D = sp.nsimplify(sp.expand(D)) if False else sp.expand(D)
    slack = sp.expand(D - r + 2 - M * M - M)
    return slack, exact_sign(slack)
