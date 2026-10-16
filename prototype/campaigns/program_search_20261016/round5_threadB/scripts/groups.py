"""Small exact groups. No character-table rounding or SmallGroups claims."""
from __future__ import annotations

from functools import cached_property, lru_cache
from itertools import product, permutations
from math import gcd, lcm, prod
import numpy as np


class Group:
    def __init__(self, name, elements, multiply):
        self.name = name
        self.elements = list(elements)
        self.index = {x: i for i, x in enumerate(self.elements)}
        self.n = len(self.elements)
        self.T = np.array([[self.index[multiply(x, y)] for y in self.elements]
                           for x in self.elements], dtype=np.int32)
        self.e = next(i for i in range(self.n)
                      if list(self.T[i]) == list(range(self.n))
                      and list(self.T[:, i]) == list(range(self.n)))
        self.inv = [int(np.where(self.T[i] == self.e)[0][0]) for i in range(self.n)]
        self.full = frozenset(range(self.n))
        self.orders = []
        for x in range(self.n):
            y, k = self.e, 0
            while True:
                y, k = int(self.T[y, x]), k + 1
                if y == self.e:
                    break
                assert k <= self.n
            self.orders.append(k)
        self.exponent = lcm(*self.orders)

    def check(self):
        assert np.all(np.sort(self.T, axis=0) == np.arange(self.n)[:, None])
        assert np.all(np.sort(self.T, axis=1) == np.arange(self.n)[None, :])
        if self.n <= 60:
            for a in range(self.n):
                assert np.array_equal(self.T[self.T[a, :, None], np.arange(self.n)],
                                      self.T[a, self.T])

    def closure(self, generators):
        generators = tuple(generators)
        seen, todo = {self.e}, [self.e]
        while todo:
            x = todo.pop()
            for y in generators:
                z = int(self.T[x, y])
                if z not in seen:
                    seen.add(z)
                    todo.append(z)
        return frozenset(seen)

    @cached_property
    def subgroups(self):
        one = frozenset([self.e])
        found, todo = {one: ()}, [one]
        while todo:
            H = todo.pop()
            generators = found[H]
            for g in self.full - H:
                K = self.closure(generators + (g,))
                if K not in found:
                    found[K] = generators + (g,)
                    todo.append(K)
        return sorted(found, key=lambda h: (len(h), tuple(sorted(h))))

    def normal(self, H):
        return all(int(self.T[self.T[g, h], self.inv[g]]) in H
                   for g in self.full for h in H)

    def quotient_exponent(self, H, N):
        assert N <= H
        orders = []
        for g in H:
            x, k = self.e, 0
            while True:
                x, k = int(self.T[x, g]), k + 1
                if x in N:
                    orders.append(k)
                    break
                assert k <= len(H)
        return lcm(*orders)

    @lru_cache(None)
    def classes(self, H):
        unseen, out = set(H), []
        while unseen:
            x = min(unseen)
            orbit = frozenset(int(self.T[self.T[h, x], self.inv[h]]) for h in H)
            unseen -= orbit
            out.append(orbit)
        return tuple(out)

    def wall(self, H):
        """Rank of (Vec_G)^H; no fusion tensor is inferred."""
        unseen, rank, orbits = set(self.full), 0, []
        while unseen:
            g = min(unseen)
            orbit = frozenset(int(self.T[self.T[h, g], self.inv[h]]) for h in H)
            C = frozenset(h for h in H if self.T[h, g] == self.T[g, h])
            k = len(self.classes(C))
            assert len(orbit) * len(C) == len(H)
            rank += k
            orbits.append([len(orbit), len(C), k])
            unseen -= orbit
        return {"rank": rank, "FPdim": self.n * len(H), "orbit_stabilizer_classes": orbits,
                "FS_exponent": self.exponent,
                "FS_exponent_basis": "center equivalence; not computed from wall F-symbols"}

    def action_rank(self, H):
        """Number of H double cosets = rank of G on G/H."""
        unseen, out = set(self.full), 0
        while unseen:
            g = min(unseen)
            coset = {int(self.T[self.T[h, g], k]) for h in H for k in H}
            unseen -= coset
            out += 1
        return out


def abelian(factors):
    factors = tuple(factors)
    return Group("Ab(" + ",".join(map(str, factors)) + ")",
                 product(*(range(n) for n in factors)),
                 lambda a, b: tuple((x + y) % n for x, y, n in zip(a, b, factors)))


def semidirect(m, n, u):
    assert gcd(u, m) == 1 and pow(u, n, m) == 1 % m
    return Group(f"C{m}:C{n}[{u}]", product(range(m), range(n)),
                 lambda a, b: ((a[0] + pow(u, a[1], m) * b[0]) % m,
                               (a[1] + b[1]) % n))


def dihedral(m):
    G = semidirect(m, 2, m - 1)
    G.name = f"Dih({m})"
    return G


def dicyclic(m):
    return Group(f"Dic({m})", product(range(2*m), range(2)),
                 lambda a, b: ((a[0] + (-1)**a[1] * b[0]
                                 + m * a[1] * b[1]) % (2*m),
                                (a[1] + b[1]) % 2))


def symmetric(n, alternating=False):
    def sign(p):
        return sum(p[i] > p[j] for i in range(n) for j in range(i+1, n)) % 2
    return Group(("A" if alternating else "S") + str(n),
                 (p for p in permutations(range(n)) if not alternating or sign(p) == 0),
                 lambda p, q: tuple(p[q[i]] for i in range(n)))


def sl23():
    return Group("SL(2,3)",
                 (x for x in product(range(3), repeat=4) if (x[0]*x[3]-x[1]*x[2]) % 3 == 1),
                 lambda a, b: ((a[0]*b[0]+a[1]*b[2]) % 3,
                               (a[0]*b[1]+a[1]*b[3]) % 3,
                               (a[2]*b[0]+a[3]*b[2]) % 3,
                               (a[2]*b[1]+a[3]*b[3]) % 3))


def affine(q):
    if q in (4, 8):
        polynomial = {4: 0b111, 8: 0b1011}[q]
        def fm(a, b):
            out = 0
            while b:
                if b & 1:
                    out ^= a
                b >>= 1
                a <<= 1
                if a & q:
                    a ^= polynomial
            return out
        add = lambda a, b: a ^ b
    else:
        fm, add = lambda a, b: a*b % q, lambda a, b: (a+b) % q
    return Group(f"AGL(1,{q})", product(range(1, q), range(q)),
                 lambda a, b: (fm(a[0], b[0]), add(a[1], fm(a[0], b[1]))))


def partitions(n, minimum=1):
    if n == 0:
        yield ()
    for i in range(minimum, n+1):
        for rest in partitions(n-i, i):
            yield (i,) + rest


def abelian_factors(limit=60):
    from sympy import factorint
    for n in range(1, limit+1):
        choices = [[tuple(p**e for e in partition) for partition in partitions(a)]
                   for p, a in factorint(n).items()]
        for parts in product(*choices):
            yield tuple(x for part in parts for x in part)


def corpus():
    for factors in abelian_factors():
        yield "abelian", abelian(factors)
    for m in range(3, 31):
        yield "dihedral", dihedral(m)
    for m in range(2, 16):
        yield "dicyclic", dicyclic(m)
    for m in range(2, 31):
        for n in range(2, 60 // m + 1):
            for u in range(2, m):
                if gcd(u, m) == 1 and pow(u, n, m) == 1:
                    yield "split_metacyclic", semidirect(m, n, u)
    for n in (3, 4):
        yield "symmetric", symmetric(n)
    for n in (4, 5):
        yield "alternating", symmetric(n, True)
    yield "matrix", sl23()
    for q in (2, 3, 4, 5, 7, 8):
        yield "affine", affine(q)
