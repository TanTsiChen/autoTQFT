"""Finite groups and degree spectra, using integer arithmetic only.

Character degrees are recovered from the central commutator-sum operator,
whose eigenvalues are |G|^2 / chi(1)^2.  No rounded character table is used.
"""
from __future__ import annotations

from collections import Counter
from functools import cached_property
from itertools import permutations, product
from math import isqrt, lcm

import numpy as np
import sympy as sp


class Group:
    def __init__(self, name, table, identity=0):
        self.name = name
        self.t = np.asarray(table, dtype=np.int64)
        self.n = len(self.t)
        self.e = identity
        assert self.t.shape == (self.n, self.n)
        assert np.array_equal(self.t[identity], np.arange(self.n))
        assert np.array_equal(self.t[:, identity], np.arange(self.n))
        self.inv = np.argmax(self.t == identity, axis=1)
        assert np.all(self.t[np.arange(self.n), self.inv] == identity)
        assert np.all(self.t[self.inv, np.arange(self.n)] == identity)

    @cached_property
    def classes(self):
        unseen = set(range(self.n))
        out = []
        while unseen:
            a = min(unseen)
            cl = sorted(set(map(int, self.t[self.t[:, a], self.inv])))
            unseen.difference_update(cl)
            out.append(cl)
        return out

    @cached_property
    def center(self):
        return tuple(map(int, np.flatnonzero(np.all(self.t == self.t.T, axis=1))))

    def centralizer(self, a, within=None):
        within = range(self.n) if within is None else within
        return tuple(x for x in within if self.t[a, x] == self.t[x, a])

    def subgroup(self, elements, name=None):
        els = sorted(elements)
        where = np.full(self.n, -1, dtype=np.int64)
        where[els] = np.arange(len(els))
        t = where[self.t[np.ix_(els, els)]]
        assert np.all(t >= 0)
        return Group(name or self.name + "_sub", t, els.index(self.e))

    def generated(self, gens):
        gens = set(gens) | {int(self.inv[x]) for x in gens}
        found = {self.e}
        todo = [self.e]
        while todo:
            a = todo.pop()
            for b in gens:
                z = int(self.t[a, b])
                if z not in found:
                    found.add(z)
                    todo.append(z)
        return frozenset(found)

    @cached_property
    def subgroups(self):
        initial = frozenset([self.e])
        found = {initial}
        todo = [initial]
        while todo:
            h = todo.pop()
            for a in range(self.n):
                if a in h:
                    continue
                k = self.generated(set(h) | {a})
                if k not in found:
                    found.add(k)
                    todo.append(k)
        return sorted(found, key=lambda h: (len(h), tuple(sorted(h))))

    def normal(self, h):
        h = set(h)
        return all(set(map(int, self.t[self.t[:, a], self.inv])) <= h for a in h)

    def quotient(self, h, name=None):
        h = sorted(h)
        assert self.normal(h)
        where = np.full(self.n, -1, dtype=np.int64)
        reps = []
        for a in range(self.n):
            if where[a] >= 0:
                continue
            where[self.t[a, h]] = len(reps)
            reps.append(a)
        return Group(name or self.name + "/N", where[self.t[np.ix_(reps, reps)]], int(where[self.e]))

    @cached_property
    def orders(self):
        out = []
        for a in range(self.n):
            x, k = a, 1
            while x != self.e:
                x, k = int(self.t[x, a]), k + 1
                assert k <= self.n
            out.append(k)
        return out

    @cached_property
    def degrees(self):
        if len(self.classes) == self.n:
            return {1: self.n}
        # K = sum_{x,y} [x,y].  Its coefficient function is conjugation invariant.
        comm = self.t[self.t[self.t, self.inv[:, None]], self.inv[None, :]]
        count = np.bincount(comm.ravel(), minlength=self.n)
        assert int(count.sum()) == self.n * self.n
        assert all(len(set(map(int, count[cl]))) == 1 for cl in self.classes)
        reps = [cl[0] for cl in self.classes]
        # Column i contains coefficients of K * sum_{x in class_i} x.
        matrix = sp.Matrix([
            [int(count[self.t[z, self.inv[cl]]].sum()) for cl in self.classes]
            for z in reps
        ])
        hist = Counter()
        for ev, multiplicity in matrix.eigenvals().items():
            square = sp.Rational(self.n * self.n, ev)
            assert square.q == 1 and square > 0
            d = isqrt(int(square))
            assert d * d == square
            hist[d] += int(multiplicity)
        assert sum(hist.values()) == len(self.classes)
        assert sum(d * d * m for d, m in hist.items()) == self.n
        return dict(sorted(hist.items()))

    @cached_property
    def double_degrees(self):
        hist = Counter()
        for cl in self.classes:
            cg = self.subgroup(self.centralizer(cl[0]))
            for d, m in cg.degrees.items():
                hist[len(cl) * d] += m
        assert sum(d * d * m for d, m in hist.items()) == self.n ** 2
        return dict(sorted(hist.items()))

    def wall_degrees(self, h):
        h = sorted(h)
        unseen = set(range(self.n))
        hist = Counter()
        while unseen:
            a = min(unseen)
            orbit = set(map(int, self.t[self.t[h, a], self.inv[h]]))
            unseen.difference_update(orbit)
            stab = self.subgroup(self.centralizer(a, h))
            for d, m in stab.degrees.items():
                hist[len(orbit) * d] += m
        assert sum(d * d * m for d, m in hist.items()) == self.n * len(h)
        return dict(sorted(hist.items()))

    def magnetic_wall_degrees(self, normal):
        normal=sorted(normal)
        q=self.quotient(normal)
        where=np.full(self.n,-1,dtype=np.int64)
        reps=[]
        for a in range(self.n):
            if where[a]>=0:
                continue
            where[self.t[a,normal]]=len(reps)
            reps.append(a)
        hist=Counter()
        for cl in q.classes:
            c=set(q.centralizer(cl[0]))
            stabilizer=self.subgroup([x for x in range(self.n) if int(where[x]) in c])
            for d,m in stabilizer.degrees.items():
                hist[len(cl)*d]+=m
        assert sum(d*d*m for d,m in hist.items()) == self.n*q.n
        return dict(sorted(hist.items()))

    def record(self, doubles=True):
        row = {"name": self.name, "order": self.n, "rank_rep": len(self.classes),
               "class_sizes": dict(sorted(Counter(map(len, self.classes)).items())),
               "degrees_rep": self.degrees, "center_order": len(self.center),
               "element_orders": dict(sorted(Counter(self.orders).items())),
               "exponent": lcm(*self.orders)}
        if doubles:
            row["degrees_double"] = self.double_degrees
            row["rank_double"] = sum(self.double_degrees.values())
        return row


def from_elements(name, elements, multiply, identity):
    els = list(elements)
    idx = {x: i for i, x in enumerate(els)}
    return Group(name, [[idx[multiply(x, y)] for y in els] for x in els], idx[identity])


def cyclic(n):
    return Group(f"C{n}", (np.arange(n)[:, None] + np.arange(n)) % n)


def abelian(factors):
    factors = tuple(factors)
    return from_elements("x".join(f"C{n}" for n in factors), product(*(range(n) for n in factors)),
                         lambda a, b: tuple((x + y) % n for x, y, n in zip(a, b, factors)),
                         (0,) * len(factors))


def metacyclic(n, m, action, carry=0, name=None):
    # a^n=1, b^m=a^carry, b a b^-1=a^action.
    assert pow(action, m, n) == 1 % n
    assert (action - 1) * carry % n == 0
    def mul(x, y):
        a, b = x
        c, d = y
        return ((a + pow(action, b, n) * c + ((b + d) // m) * carry) % n, (b + d) % m)
    return from_elements(name or f"Met({n},{m},{action},{carry})", product(range(n), range(m)), mul, (0, 0))


def dihedral(n):
    return metacyclic(n, 2, (-1) % n, name=f"Dih({2*n})")


def dicyclic(n):
    return metacyclic(2*n, 2, 2*n-1, n, name=f"Dic({4*n})")


def symmetric(n, alternating=False):
    els = list(permutations(range(n)))
    if alternating:
        els = [p for p in els if sum(p[i] > p[j] for i in range(n) for j in range(i+1, n)) % 2 == 0]
    return from_elements(("A" if alternating else "S") + str(n), els,
                         lambda a, b: tuple(a[b[i]] for i in range(n)), tuple(range(n)))


def sl2(p, projective=False):
    els = [x for x in product(range(p), repeat=4) if (x[0]*x[3] - x[1]*x[2]) % p == 1]
    def canonical(a):
        return min(a, tuple(-x % p for x in a)) if projective else a
    els = sorted(set(map(canonical, els)))
    def mul(x, y):
        a,b,c,d = x
        e,f,g,h = y
        return canonical(((a*e+b*g) % p, (a*f+b*h) % p, (c*e+d*g) % p, (c*f+d*h) % p))
    return from_elements(("PSL" if projective else "SL") + f"(2,{p})", els, mul, canonical((1,0,0,1)))


def heisenberg(p, n=1):
    # Extraspecial group of order p^(1+2n); exponent p for odd p, plus type at p=2.
    def mul(x, y):
        return tuple((x[i]+y[i]) % p for i in range(2*n)) + ((x[-1]+y[-1]+sum(x[i]*y[n+i] for i in range(n))) % p,)
    return from_elements(f"Extra({p},{n},plus)", product(range(p), repeat=2*n+1), mul, (0,)*(2*n+1))


def direct(g, h):
    t = (g.t[:, None, :, None] * h.n + h.t[None, :, None, :]).reshape(g.n*h.n, g.n*h.n)
    return Group(f"{g.name}x{h.name}", t, g.e*h.n+h.e)


def finite_field_affine(p, polynomial):
    # polynomial gives coefficients, including its monic leading coefficient.
    a = len(polynomial)-1
    q = p**a
    vectors = list(product(range(p), repeat=a))
    index = {v:i for i,v in enumerate(vectors)}
    zero, one = index[(0,)*a], index[(1,)+(0,)*(a-1)]
    def add(i,j):
        return index[tuple((x+y) % p for x,y in zip(vectors[i],vectors[j]))]
    def mul(i,j):
        c = [0]*(2*a-1)
        for u,x in enumerate(vectors[i]):
            for v,y in enumerate(vectors[j]):
                c[u+v] = (c[u+v]+x*y) % p
        for k in range(2*a-2,a-1,-1):
            v=c[k]
            for j in range(a+1):
                c[k-a+j]=(c[k-a+j]-v*polynomial[j]) % p
        return index[tuple(c[:a])]
    nonzero=[i for i in range(q) if i != zero]
    assert all({mul(i,j) for j in nonzero} == set(nonzero) for i in nonzero)
    return from_elements(f"AGL(1,{q})", product(range(q),nonzero),
                         lambda x,y:(add(x[0],mul(x[1],y[0])),mul(x[1],y[1])), (zero,one))


def hist_stats(hist):
    hist={int(d):int(m) for d,m in hist.items()}
    dim=sum(d*d*m for d,m in hist.items())
    rank=sum(hist.values())
    support=set()
    sigma=0
    for d in hist:
        ps=set(map(int,sp.factorint(d)))
        support |= ps
        sigma=max(sigma,len(ps))
    return {"dimension":dim,"rank":rank,"invertibles":hist.get(1,0),
            "ratio":str(sp.Rational(rank,dim)),"rho":sorted(support),"sigma":sigma}
