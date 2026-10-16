"""Finite groups from explicit laws; no floating-point character tables."""
from itertools import permutations, product
from math import gcd
import numpy as np


class Group:
    def __init__(self, name, elements, mul, identity):
        self.name = name
        self.elements = list(elements)
        self.index = {x: i for i, x in enumerate(self.elements)}
        self.e = self.index[identity]
        self.n = len(self.elements)
        self.T = np.array([[self.index[mul(x, y)] for y in self.elements]
                           for x in self.elements], dtype=np.int32)
        self.inv = np.array([next(j for j in range(self.n)
                                 if self.T[i, j] == self.e and self.T[j, i] == self.e)
                             for i in range(self.n)], dtype=np.int32)
        self.conj = self.T[self.T, self.inv[:, None]]  # conj[h,g] = h*g*h^-1
        self._classes = {}
        assert np.array_equal(self.T[self.e], np.arange(self.n))
        assert np.array_equal(self.T[:, self.e], np.arange(self.n))
        # Exhaustive associativity, one fixed left factor at a time.
        for a in range(self.n):
            assert np.array_equal(self.T[self.T[a]], self.T[a, self.T])

    def classes(self, subgroup=None):
        key = tuple(range(self.n)) if subgroup is None else tuple(sorted(subgroup))
        if key not in self._classes:
            remaining = set(key)
            classes = []
            while remaining:
                a = min(remaining)
                cl = frozenset(map(int, self.conj[list(key), a]))
                assert cl <= remaining
                classes.append(cl)
                remaining -= cl
            self._classes[key] = classes
        return self._classes[key]

    def centralizer(self, a, subgroup=None):
        sub = range(self.n) if subgroup is None else subgroup
        return frozenset(h for h in sub if self.T[a, h] == self.T[h, a])

    def double_rank(self):
        return sum(len(self.classes(self.centralizer(min(c)))) for c in self.classes())

    def subgroup_generated(self, generators):
        generators = tuple(set(generators))
        found, todo = {self.e}, [self.e]
        while todo:
            a = todo.pop()
            for g in generators:
                x = int(self.T[a, g])
                if x not in found:
                    found.add(x)
                    todo.append(x)
        return frozenset(found)

    def subgroups(self):
        one = frozenset([self.e])
        found, todo = {one}, [(one, ())]
        while todo:
            h, gens = todo.pop()
            for a in range(self.n):
                if a in h:
                    continue
                k = self.subgroup_generated(gens + (a,))
                if k not in found:
                    found.add(k)
                    todo.append((k, gens + (a,)))
        return sorted(found, key=lambda h: (len(h), tuple(sorted(h))))

    def wall_rank(self, subgroup):
        """Rank of (Vec_G)^H, for the conjugation action."""
        remaining = set(range(self.n))
        rank, orbit_sizes = 0, []
        while remaining:
            a = min(remaining)
            orbit = set(map(int, self.conj[list(subgroup), a]))
            stab = self.centralizer(a, subgroup)
            assert len(orbit) * len(stab) == len(subgroup)
            rank += len(self.classes(stab))
            orbit_sizes.append(len(orbit))
            remaining -= orbit
        return rank, sorted(orbit_sizes)

    def normal(self, subgroup):
        return all(set(map(int, self.conj[g, list(subgroup)])) == set(subgroup)
                   for g in range(self.n))

    def magnetic_wall_rank(self, normal):
        """Rank of (Vec_(G/N))^G; N must be normal."""
        assert self.normal(normal)
        cosets, lookup = [], {}
        for a in range(self.n):
            if a not in lookup:
                c = frozenset(map(int, self.T[a, list(normal)]))
                i = len(cosets)
                cosets.append(c)
                for x in c:
                    lookup[x] = i
        remaining, rank = set(range(len(cosets))), 0
        while remaining:
            c = min(remaining)
            a = min(cosets[c])
            orbit = {lookup[int(self.conj[g, a])] for g in range(self.n)}
            stab = frozenset(g for g in range(self.n)
                             if lookup[int(self.conj[g, a])] == c)
            rank += len(self.classes(stab))
            remaining -= orbit
        return rank


def cyclic(n):
    return Group(f'C{n}', range(n), lambda a, b: (a + b) % n, 0)


def abelian(moduli):
    return Group('x'.join(f'C{m}' for m in moduli),
                 product(*(range(m) for m in moduli)),
                 lambda a, b: tuple((x + y) % m for x, y, m in zip(a, b, moduli)),
                 (0,) * len(moduli))


def dihedral(m):
    return Group(f'D_order_{2*m}', product(range(m), range(2)),
                 lambda a, b: ((a[0] + (-1 if a[1] else 1) * b[0]) % m,
                               (a[1] + b[1]) % 2), (0, 0))


def dicyclic(m):
    return Group(f'Dic{m}_order_{4*m}', product(range(2*m), range(2)),
                 lambda a, b: ((a[0] + (-1 if a[1] else 1)*b[0]
                                + m*a[1]*b[1]) % (2*m),
                               (a[1] + b[1]) % 2), (0, 0))


def symmetric(n, alternating=False):
    els = list(permutations(range(n)))
    if alternating:
        els = [p for p in els if sum(p[i] > p[j] for i in range(n)
                                    for j in range(i+1, n)) % 2 == 0]
    return Group(('A' if alternating else 'S') + str(n), els,
                 lambda a, b: tuple(a[b[i]] for i in range(n)), tuple(range(n)))


def sl2(p, projective=False):
    def canon(a):
        return min(a, tuple(-x % p for x in a)) if projective else a

    els = sorted({canon(a) for a in product(range(p), repeat=4)
                  if (a[0]*a[3] - a[1]*a[2]) % p == 1})

    def mul(a, b):
        return canon(((a[0]*b[0] + a[1]*b[2]) % p,
                      (a[0]*b[1] + a[1]*b[3]) % p,
                      (a[2]*b[0] + a[3]*b[2]) % p,
                      (a[2]*b[1] + a[3]*b[3]) % p))
    return Group(('PSL' if projective else 'SL') + f'(2,{p})', els, mul,
                 canon((1, 0, 0, 1)))


def agl_prime(p):
    return Group(f'AGL(1,{p})', product(range(1, p), range(p)),
                 lambda a, b: (a[0]*b[0] % p, (a[1] + a[0]*b[1]) % p), (1, 0))


def agl_binary(degree, polynomial):
    q = 2**degree
    def multiply(a, b):
        value = 0
        while b:
            if b & 1:
                value ^= a
            b >>= 1
            a <<= 1
            if a & q:
                a ^= polynomial
        return value
    assert all(any(multiply(a, b) == 1 for b in range(1, q)) for a in range(1, q))
    return Group(f'AGL(1,{q})', product(range(1, q), range(q)),
                 lambda a, b: (multiply(a[0], b[0]), a[1] ^ multiply(a[0], b[1])),
                 (1, 0))
