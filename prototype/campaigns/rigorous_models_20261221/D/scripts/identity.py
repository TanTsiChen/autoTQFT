"""Independent exact open-tensor certificate. No construction code, no ED."""
import budget
from collections import Counter, defaultdict
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
import json

# Formal extension: r^2=13, v^2=(r-3)/2, w^2=6+6r.
# Evaluate even in this presentation, without requiring independence.
raw = json.load(open('../B/results/r2/h3.json'))
L = range(6)
dual = (0, 2, 1, 3, 4, 5)
N = set(map(tuple, raw['N']))
out = {(a,b):tuple(j for j in L if (a,b,j) in N) for a,b in product(L,repeat=2)}
F = {tuple(map(int,key)):tuple(map(Q,val)) for key,val in raw['F'].items()}
O,I = [(n,0,0,0,0,0,0,0) for n in (0,1)]
d = (Q(3,2),Q(1,2),0,0,0,0,0,0)
D = (I,)*3+(d,)*3

@lru_cache(4096)
def add(a,b):
    if a == O: return b
    if b == O: return a
    return tuple(x+y for x,y in zip(a,b))

def basis(i,j):
    p = {i^j:Q(1)}
    for k,lo,hi in [(2,Q(-3,2),Q(1,2)),(4,6,6)]:
        if i&j&k:
            new = Counter()
            for l,x in p.items():
                new[l] += lo*x
                new[l^1] += hi*(13 if l&1 else 1)*x
            p = new
    return [(l,x*(13 if i&j&1 else 1)) for l,x in p.items()]

pair = [[basis(i,j) for j in range(8)] for i in range(8)]

@lru_cache(16384)
def mul(a,b):
    if a == O or b == O: return O
    if a == I: return b
    if b == I: return a
    c = [0]*8
    for i,x in enumerate(a):
        if x:
            for j,y in enumerate(b):
                if y:
                    for k,s in pair[i][j]:
                        c[k] += x*y*s
    return tuple(c)

def total(vals):
    s = O
    for v in vals: s = add(s,v)
    return s

def gauge(x,i,j):
    return 3*(x>=3)+(i+x+(j if x>=3 else -j))%3

def unitary():
    n = ng = 0
    for a,b in product(L,repeat=2):
        assert mul(D[a],D[b]) == total(D[c] for c in out[a,b])
        assert (0 in out[a,b]) == (dual[a]==b)
        for c in out[a,b]:
            assert (b,dual[c],dual[a]) in N
            assert (dual[b],dual[a],dual[c]) in N
            # Trivalent vertex bends are positive normalized cups.
            bend = F[a,b,dual[c],0,c,dual[a]]
            assert bend == I
    for a,b,c,h in product(L,repeat=4):
        left = [e for e in out[a,b] if h in out[e,c]]
        right = [f for f in out[b,c] if h in out[a,f]]
        assert len(left)==len(right)
        for e,g in product(left,repeat=2):
            assert total(mul(F[a,b,c,h,e,f],F[a,b,c,h,g,f]) for f in right) == (I if e==g else O)
            n += 1
        for e,f in product(left,right):
            for t in product(range(3),repeat=4):
                i,j,k,l = t
                key = (gauge(a,i,j),gauge(b,j,k),gauge(c,k,l),gauge(h,i,l),
                       gauge(e,i,k),gauge(f,j,l))
                assert F[key] == F[a,b,c,h,e,f]
                ng += 1
    assert n == len(F)
    print('unitary and complete:',n,'four-frame covariance:',ng)

def slide():
    # Fix even the two ends of the inserted string. Compare "insert then
    # merge" to "merge then insert", allowing all sums on shared channels.
    n = 0
    for s,a,b,c in product(L,repeat=4):
        for A,e,f in product(out[s,a],out[a,b],out[b,c]):
            for z in out[e,c]:
                for Z in set(out[s,z]).intersection(out[A,f]):
                    lhs = total(mul(mul(F.get((s,a,b,E,A,e),O),
                                        F.get((s,e,c,Z,E,z),O)),
                                    F.get((A,b,c,Z,E,f),O)) for E in out[A,b])
                    rhs = mul(F.get((a,b,c,z,e,f),O),F.get((s,a,f,Z,A,z),O))
                    assert lhs == rhs, (s,a,b,c,A,e,f,z,Z)
                    n += 1
    print('open slides (pentagon, including zero extensions):',n)
    n = 0
    for a,A,f in product(L,repeat=3):
        val = total(mul(D[s],F.get((s,a,f,A,A,a),O)) for s in L)
        assert val == (mul(D[a],D[A]) if f==0 else O)
        n += 1
    print('one-sided loop closure with tail:',n)

@lru_cache(None)
def act(s,word):
    x,b,y,c,z = word
    terms = []
    for X,Y,Z in product(out[s,x],out[s,y],out[s,z]):
        l = F.get((s,x,b,Y,X,y))
        r = F.get((s,y,c,Z,Y,z))
        if l and r:
            terms.append(((X,b,Y,c,Z),mul(l,r)))
    return terms

def opp(t,word):
    x,b,y,c,z = word
    for (C,_,Yd,_,Bd),amt in act(t,(c,dual[z],dual[y],x,dual[b])):
        yield (x,dual[Bd],dual[Yd],C,z),amt

def adjacent():
    cases = entries = 0
    for x,b,c in product(L,repeat=3):
        for y in out[x,b]:
            for z in out[y,c]:
                word = x,b,y,c,z
                for s,t in product(L,repeat=2):
                    both = [defaultdict(lambda:O),defaultdict(lambda:O)]
                    for mid,u in act(s,word):
                        for end,v in opp(t,mid):
                            both[0][end] = add(both[0][end],mul(u,v))
                    for mid,u in opp(t,word):
                        for end,v in act(s,mid):
                            both[1][end] = add(both[1][end],mul(u,v))
                    for k in set(both[0]) | set(both[1]):
                        assert both[0][k] == both[1][k], (s,t,word,k,both[0][k],both[1][k])
                        entries += 1
                    cases += 1
    print('adjacent arbitrary strings: inputs',cases,'output comparisons',entries)

if __name__ == '__main__':
    unitary()
    slide()
    adjacent()
