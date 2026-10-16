"""Finite group tables and exact central-character degree recovery.

No floating-point eigenvectors, rounded character values, GAP, or category
classification database is used. Constructors are families, NOT an exhaustive
SmallGroups enumeration. Central CRT idempotents give character degrees.
"""
from collections import Counter, deque
from functools import lru_cache
from itertools import product, permutations
from math import isqrt
import hashlib
import random

import numpy as np
import sympy as sp


class Group:
    def __init__(self, name, elements, multiply, identity):
        self.name = name
        self.elements = list(elements)
        self.index = {x: i for i, x in enumerate(self.elements)}
        self.n = len(self.elements)
        self.e = self.index[identity]
        self.T = np.array([[self.index[multiply(a, b)] for b in self.elements]
                           for a in self.elements], dtype=np.int32)
        self._finish()

    @classmethod
    def from_table(cls, name, table, identity=0):
        g = cls.__new__(cls)
        g.name, g.T, g.e = name, np.asarray(table, dtype=np.int32), identity
        g.n = len(table)
        g.elements = list(range(g.n))
        g.index = {i: i for i in g.elements}
        g._finish()
        return g

    def _finish(self):
        assert np.array_equal(self.T[self.e], np.arange(self.n))
        assert np.array_equal(self.T[:, self.e], np.arange(self.n))
        assert np.all(np.sort(self.T, axis=0) == np.arange(self.n)[:, None])
        assert np.all(np.sort(self.T, axis=1) == np.arange(self.n)[None, :])
        self.inv = np.array([int(np.flatnonzero(self.T[i] == self.e)[0])
                             for i in range(self.n)])
        self.com = self.T == self.T.T

    def check_associativity(self):
        for a in range(self.n):
            assert np.array_equal(self.T[self.T[a], :], self.T[a, self.T])

    def conjugacy_classes(self, subset=None):
        subset = list(range(self.n)) if subset is None else sorted(subset)
        unseen = set(subset)
        out = []
        while unseen:
            a = min(unseen)
            cl = sorted(set(int(x) for x in self.T[self.T[subset, a], self.inv[subset]]))
            unseen.difference_update(cl)
            out.append(cl)
        # The CRT construction uses the identity basis vector explicitly.
        return sorted(out, key=lambda c: (self.e not in c, c[0]))

    def centralizer(self, a, subset=None):
        return [int(x) for x in (range(self.n) if subset is None else subset)
                if self.com[a, x]]

    def subgroup(self, subset, name=None):
        subset = sorted(subset)
        ix = {a: i for i, a in enumerate(subset)}
        table = [[ix[int(self.T[a, b])] for b in subset] for a in subset]
        return Group.from_table(name or self.name + ':sub', table, ix[self.e])

    def generated(self, generators):
        gens = set(generators)
        gens.update(int(self.inv[x]) for x in list(gens))
        seen, todo = {self.e}, deque([self.e])
        while todo:
            a = todo.popleft()
            for b in gens:
                c = int(self.T[a, b])
                if c not in seen:
                    seen.add(c)
                    todo.append(c)
        return frozenset(seen)

    def subgroups(self):
        unit = frozenset([self.e])
        seen, todo = {unit}, deque([unit])
        while todo:
            h = todo.popleft()
            for a in range(self.n):
                if a not in h:
                    k = self.generated(list(h) + [a])
                    if k not in seen:
                        seen.add(k)
                        todo.append(k)
        return sorted(seen, key=lambda h: (len(h), sorted(h)))

    def is_normal(self, h):
        return all(int(self.T[self.T[g, x], self.inv[g]]) in h
                   for x in h for g in range(self.n))


_degree_cache = {}


def irrep_degrees(g):
    """Recover degrees over Q, factoring a generic central class matrix.

    A rational irreducible factor of degree f collects f Galois-conjugate
    characters of equal degree d. Its CRT projector has identity coefficient
    f*d^2/|G| in Q[G]. This gives d^2 without solving for character values.
    """
    if np.all(g.com):
        return [1] * g.n
    key = hashlib.sha256(g.T.tobytes()).hexdigest()
    if key in _degree_cache:
        return _degree_cache[key]
    classes = g.conjugacy_classes()
    r = len(classes)
    where = np.empty(g.n, dtype=int)
    for i, cl in enumerate(classes):
        where[cl] = i
    sizes = np.array([len(c) for c in classes], dtype=np.int64)
    x = sp.Symbol('x')
    rng = random.Random(90371)
    for attempt in range(20):
        weights = np.array([rng.randint(-17, 17) for _ in classes], dtype=np.int64)
        mat = np.zeros((r, r), dtype=np.int64)
        for j, cl in enumerate(classes):
            cnt = np.zeros(r, dtype=np.int64)
            np.add.at(cnt, where[g.T[:, cl]].ravel(),
                      np.repeat(weights[where], len(cl)))
            assert np.all(cnt % sizes == 0)
            mat[:, j] = cnt // sizes
        a = sp.Matrix(mat.tolist())
        char = a.charpoly(x).as_poly()
        factors = sp.factor_list(char)[1]
        if any(exponent != 1 for _, exponent in factors):
            continue
        degrees = []
        for f, _ in factors:
            other = char.exquo(f)
            projector = sp.rem(other * sp.invert(other, f), char)
            v = sp.zeros(r, 1)
            for c in projector.all_coeffs():
                v = a * v
                v[0] += c
            d2 = sp.cancel(g.n * v[0] / f.degree())
            assert d2.is_Integer and d2 > 0, (g.name, d2)
            d = isqrt(int(d2))
            assert d*d == d2, (g.name, d2)
            degrees.extend([d] * f.degree())
        assert len(degrees) == r and sum(d*d for d in degrees) == g.n
        degrees.sort()
        _degree_cache[key] = degrees
        return degrees
    raise RuntimeError('Could not separate central eigenvalues: ' + g.name)


def double_data(g):
    dims, centers = [], []
    classes = g.conjugacy_classes()
    for cl in classes:
        cg = g.subgroup(g.centralizer(cl[0]))
        ds = irrep_degrees(cg)
        dims.extend(len(cl) * d for d in ds)
        centers.append({'class_size': len(cl), 'centralizer_order': cg.n,
                        'centralizer_degrees': ds})
    assert sum(d*d for d in dims) == g.n*g.n
    conjugation_fixed = sum(len(g.centralizer(a))**2 for a in range(g.n)) // g.n
    assert sum(len(g.centralizer(a))**2 for a in range(g.n)) % g.n == 0
    return {'name': g.name, 'order': g.n, 'class_number': len(classes),
            'irrep_degrees': irrep_degrees(g), 'rank_double': len(dims),
            'dimension_histogram': dict(sorted(Counter(dims).items())),
            'dimension_fourth_moment': sum(d**4 for d in dims),
            'centralizers': centers,
            'conjugation_twirl_fixed_algebra_dimension': conjugation_fixed,
            'trivial_rep_multiplicity_in_conjugation_register': len(classes)}


def wall_data(g, h):
    unseen = set(range(g.n))
    dims, orbits = [], []
    while unseen:
        a = min(unseen)
        orbit = {int(g.T[g.T[t, a], g.inv[t]]) for t in h}
        unseen.difference_update(orbit)
        stabilizer = g.centralizer(a, h)
        ds = irrep_degrees(g.subgroup(stabilizer))
        dims.extend(len(orbit) * d for d in ds)
        orbits.append({'representative': a, 'orbit_size': len(orbit),
                       'stabilizer_order': len(stabilizer), 'degrees': ds})
    assert sum(d*d for d in dims) == g.n*len(h)
    return {'group': g.name, 'subgroup_order': len(h),
            'index': g.n // len(h), 'wall_rank': len(dims),
            'wall_dimension_histogram': dict(sorted(Counter(dims).items())),
            'orbits': orbits}


def cyclic(n):
    return Group(f'C{n}', range(n), lambda a, b: (a+b) % n, 0)


def abelian(factors):
    return Group('x'.join('C'+str(n) for n in factors),
                 product(*(range(n) for n in factors)),
                 lambda a, b: tuple((x+y) % n for x, y, n in zip(a, b, factors)),
                 (0,) * len(factors))


def dihedral(m):
    return Group(f'Dih({m})', product(range(m), range(2)),
                 lambda a, b: ((a[0] + (-1)**a[1]*b[0]) % m, (a[1]+b[1]) % 2),
                 (0, 0))


def dicyclic(m):
    return Group(f'Dic({m})', product(range(2*m), range(2)),
                 lambda a, b: ((a[0] + (-1)**a[1]*b[0] + m*a[1]*b[1]) % (2*m),
                                (a[1]+b[1]) % 2), (0, 0))


def symmetric(n, alternating=False):
    def even(p):
        return sum(p[i] > p[j] for i in range(n) for j in range(i+1, n)) % 2 == 0
    els = [p for p in permutations(range(n)) if not alternating or even(p)]
    return Group(('A' if alternating else 'S')+str(n), els,
                 lambda a, b: tuple(a[b[i]] for i in range(n)), tuple(range(n)))


def semidirect(m, n, a):
    assert pow(a, n, m) == 1 % m
    return Group(f'C{m}:C{n}[{a}]', product(range(m), range(n)),
                 lambda x, y: ((x[0] + pow(a, x[1], m)*y[0]) % m,
                                (x[1]+y[1]) % n), (0, 0))


def sl2(p, projective=False):
    def canonical(x):
        return min(x, tuple((-v) % p for v in x)) if projective else x
    els = sorted({canonical(x) for x in product(range(p), repeat=4)
                  if (x[0]*x[3]-x[1]*x[2]) % p == 1})
    def mul(a, b):
        return canonical(((a[0]*b[0]+a[1]*b[2]) % p,
                          (a[0]*b[1]+a[1]*b[3]) % p,
                          (a[2]*b[0]+a[3]*b[2]) % p,
                          (a[2]*b[1]+a[3]*b[3]) % p))
    return Group(('PSL' if projective else 'SL')+f'(2,{p})', els, mul,
                 canonical((1, 0, 0, 1)))


def finite_field(q):
    if sp.isprime(q):
        return lambda a, b: (a+b) % q, lambda a, b: a*b % q
    # Moduli low coefficient first: x^2+x+1, x^3+x+1,
    # x^2+1 over F3, and x^4+x+1.
    p, modulus = {4: (2, [1,1,1]), 8: (2, [1,1,0,1]),
                  9: (3, [1,0,1]), 16: (2, [1,1,0,0,1])}[q]
    degree = len(modulus)-1
    def digits(a):
        out = []
        for _ in range(degree):
            out.append(a % p)
            a //= p
        return out
    def encode(a):
        return sum((v % p)*p**i for i, v in enumerate(a))
    def add(a, b):
        return encode([x+y for x,y in zip(digits(a), digits(b))])
    def mul(a, b):
        aa, bb = digits(a), digits(b)
        c = [0]*(2*degree-1)
        for i, x in enumerate(aa):
            for j, y in enumerate(bb):
                c[i+j] = (c[i+j]+x*y) % p
        for i in range(2*degree-2, degree-1, -1):
            v = c[i]
            for j in range(degree+1):
                c[i-degree+j] = (c[i-degree+j]-v*modulus[j]) % p
        return encode(c[:degree])
    assert all(any(mul(a,b) == 1 for b in range(1,q)) for a in range(1,q))
    return add, mul


def affine(q):
    add, mul = finite_field(q)
    return Group(f'AGL(1,{q})', product(range(q), range(1, q)),
                 lambda a, b: (add(a[0], mul(a[1], b[0])), mul(a[1], b[1])), (0, 1))


def partitions(n, minimum=1):
    if n == 0:
        yield []
    for i in range(minimum, n+1):
        for tail in partitions(n-i, i):
            yield [i] + tail


def family_corpus():
    # Exhaustive ABELIAN isomorphism types through 60 only.
    yield cyclic(1), 'abelian_exhaustion'
    for n in range(2, 61):
        pp = list(sp.factorint(n).items())
        for parts in product(*(list(partitions(e)) for p, e in pp)):
            factors = [int(p)**i for (p, e), part in zip(pp, parts) for i in part]
            yield abelian(factors), 'abelian_exhaustion'
    for m in range(3, 31):
        yield dihedral(m), 'dihedral'
    for m in range(2, 16):
        yield dicyclic(m), 'dicyclic'
    for m in range(3, 31):
        for n in range(2, 60//m + 1):
            for a in range(2, m):
                if pow(a, n, m) == 1:
                    yield semidirect(m, n, a), 'split_metacyclic_presentations'
    for n in range(2, 7):
        yield symmetric(n), 'symmetric'
    for n in [4, 5]:
        yield symmetric(n, True), 'alternating'
    yield sl2(3), 'matrix'
    yield sl2(7, True), 'matrix'
    for q in [2,3,4,5,7,8,9,11,13,16,17]:
        yield affine(q), 'affine'
