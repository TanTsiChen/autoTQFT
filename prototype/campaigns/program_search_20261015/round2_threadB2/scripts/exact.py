"""Small exact arithmetic and fusion-ring routines; no floating point decisions."""
from collections import Counter
from functools import lru_cache
from fractions import Fraction
import sympy as sp
import numpy as np


class Cyclotomic:
    def __init__(self, order):
        self.order = order
        x = sp.Symbol('x')
        self.mod = sp.Poly(sp.cyclotomic_poly(order, x), x)
        self.degree = self.mod.degree()
        self.relation = tuple(int(self.mod.nth(i)) for i in range(self.degree))
        self.zero = (0,) * self.degree
        self.one = (1,) + (0,) * (self.degree - 1)
        self.powers = [self.reduce([0] * j + [1]) for j in range(order)]

    def reduce(self, a):
        a = list(a)
        a += [0] * max(0, self.degree - len(a))
        for j in range(len(a) - 1, self.degree - 1, -1):
            if a[j]:
                c = a[j]
                for i, v in enumerate(self.relation):
                    a[j - self.degree + i] -= c * v
        return tuple(a[:self.degree])

    def scalar(self, a):
        return (a,) + self.zero[1:]

    def z(self, exponent):
        return self.powers[exponent % self.order]

    def add(self, a, b):
        return tuple(x + y for x, y in zip(a, b))

    def sub(self, a, b):
        return tuple(x - y for x, y in zip(a, b))

    def scale(self, a, c):
        return tuple(c * x for x in a)

    def mul(self, a, b):
        c = [0] * (2 * self.degree - 1)
        for i, v in enumerate(a):
            if v:
                for j, w in enumerate(b):
                    if w:
                        c[i+j] += v*w
        return self.reduce(c)

    @lru_cache(None)
    def inv(self, a):
        x = self.mod.gen
        p = sp.Poly(sum(sp.Rational(v) * x**i for i, v in enumerate(a)), x)
        q = sp.invert(p, self.mod)
        return tuple(Fraction(q.nth(i)) for i in range(self.degree))

    def div(self, a, b):
        return self.mul(a, self.inv(b))

    def sum(self, items):
        out = self.zero
        for a in items:
            out = self.add(out, a)
        return out

    def qinteger(self, n, step):
        return self.sum(self.z(step * j) for j in range(n-1, -n, -2))

    def text(self, a):
        z = sp.Symbol('z')
        return str(sum(sp.Rational(x)*z**i for i, x in enumerate(a)))

    def coordinates(self, a):
        return [str(v) for v in a]


def su2_fusion(k):
    n = np.zeros((k+1, k+1, k+1), dtype=np.int64)
    for a in range(k+1):
        for b in range(k+1):
            for c in range(abs(a-b), min(a+b, 2*k-a-b)+1, 2):
                n[a,b,c] = 1
    return n


def su2_data(k):
    f = Cyclotomic(4*(k+2))
    d = [f.qinteger(j+1, 2) for j in range(k+1)]
    h = [Fraction(j*(j+2), 4*(k+2)) % 1 for j in range(k+1)]
    return f, d, h


def su3_labels(k):
    return [(a,b) for a in range(k+1) for b in range(k+1-a)]


@lru_cache(None)
def su3_weights(a,b):
    """Gelfand--Tsetlin weights of the ordinary SU(3) representation."""
    out = Counter()
    for u in range(b, a+b+1):
        for v in range(b+1):
            for w in range(v, u+1):
                t = (w, u+v-w, a+2*b-u-v)
                out[(t[0]-t[1],t[1]-t[2])] += 1
    assert sum(out.values()) == (a+1)*(b+1)*(a+b+2)//2
    return out


def affine_fold(x,y,level):
    height = level+3
    sign = 1
    for _ in range(100):
        if x == 0 or y == 0 or x+y == height:
            return None,0
        if x < 0:
            x,y = -x,x+y
        elif y < 0:
            x,y = x+y,-y
        elif x+y > height:
            x,y = height-y,height-x
        else:
            return (x-1,y-1),sign
        sign = -sign
    raise AssertionError('affine fold did not terminate')


def su3_fusion(k):
    labels = su3_labels(k)
    pos = {x:i for i,x in enumerate(labels)}
    n = np.zeros((len(labels),)*3, dtype=np.int64)
    for i,(a,b) in enumerate(labels):
        for j,(c,d) in enumerate(labels):
            for (u,v),m in su3_weights(c,d).items():
                w,s = affine_fold(a+1+u,b+1+v,k)
                if s:
                    n[i,j,pos[w]] += s*m
    assert n.min() == 0
    assert np.array_equal(n,n.transpose(1,0,2))
    assert np.array_equal(n[0],np.eye(len(labels),dtype=np.int64))
    # Independent Pieri rule for the fundamental representation.
    p = pos[(1,0)]
    for i,(a,b) in enumerate(labels):
        row = np.zeros(len(labels),dtype=np.int64)
        for w in [(a+1,b),(a-1,b+1),(a,b-1)]:
            if w in pos:
                row[pos[w]] += 1
        assert np.array_equal(row,n[p,i])
    # Associativity with generators; the SU(3) representation ring is generated
    # by the two fundamental representations. Also check all pairs at k<=3.
    generators = [pos[(1,0)],pos[(0,1)]]
    if k <= 3:
        generators = range(len(labels))
    for i in generators:
        for j in range(len(labels)):
            assert np.array_equal(n[j] @ n[i],np.tensordot(n[i,j],n,axes=1))
    return labels,n


def su3_data(k):
    f = Cyclotomic(6*(k+3))
    labels = su3_labels(k)
    den = f.qinteger(2,3)
    d = [f.div(f.mul(f.mul(f.qinteger(a+1,3),f.qinteger(b+1,3)),
                            f.qinteger(a+b+2,3)),den) for a,b in labels]
    h = [Fraction(a*a+b*b+a*b+3*a+3*b,3*(k+3)) % 1 for a,b in labels]
    return f,labels,d,h


def audit_fusion(n, dual=None):
    r = len(n)
    assert n.min() >= 0
    assert np.array_equal(n[0],np.eye(r,dtype=np.int64))
    assert np.array_equal(n[:,0,:],np.eye(r,dtype=np.int64))
    if dual is None:
        dual = [int(np.argmax(n[i,:,0])) for i in range(r)]
    for i in range(r):
        for j in range(r):
            assert n[i,j,0] == (j == dual[i])
            # Rows are input labels, so these are transposed left-multiplication
            # matrices. This order matters for the noncommutative canon rings.
            assert np.array_equal(n[j] @ n[i],np.tensordot(n[i,j],n,axes=1))
            for k in range(r):
                assert n[i,j,k] == n[dual[i],k,j]
    return True


def ty_fusion(order):
    n = np.zeros((order+1,)*3,dtype=np.int64)
    for a in range(order):
        for b in range(order):
            n[a,b,(a+b)%order] = 1
        n[a,order,order] = n[order,a,order] = n[order,order,a] = 1
    audit_fusion(n)
    return n
