"""Lift and project without diagonalizing a Hamiltonian. Explicit permutations, Pfaffian parity by integer elimination."""
import budget
from itertools import product
from collections import Counter
from fractions import Fraction as F
from math import prod
# Decode an edge by XOR. Under its two half flips the second coordinate flips only at source.
for a,b,c,d in product(range(2),repeat=4):
    encode=lambda a,b:(a^b,a)
    z,t=encode(a,b)
    assert encode(a^c,b^d)==(z^c^d,t^c)
# Combined edge gauge group on the 4x4 torus. Each star acts on four independent halves.
L=4
V=list(product(range(L),repeat=2));N=len(V)
def plus(v,r):
    return tuple((x+(j==r))%L for j,x in enumerate(v))
vcols=[0]*N;ecols=[]
for i,v in enumerate(V):
    for r in range(2):
        a=1<<(4*i+2*r)
        vcols[i]|=a;vcols[V.index(plus(v,r))]|=2*a;ecols.append(3*a)
def rank(vs):
    basis={}
    for w in vs:
        while w:
            b=w.bit_length()
            if b in basis:w^=basis[b]
            else:basis[b]=w;break
    return len(basis)
assert rank(vcols+ecols)==3*N-1
assert sum(vcols)==sum(ecols)==(1<<(4*N))-1
print('two half flips, rank 47 of 48 on 64 endpoint bits, one global stabilizer')
# Exact framed connection group; positive i selects a lift, negative i carries a minus transport.
i=(1,2)
def at(g,x):return g[abs(x)-1]*(1 if x>0 else -1)
def mul(g,h):return tuple(at(g,x) for x in h)
def inv(g):return next(h for h in group if mul(g,h)==i)
def sw(g):return int(abs(g[0])==2)
def parity(g):return (g[0]*g[1]<0)
def pm(s):return 1 if s>0 else -1
group=[(a*(1+k),b*(2-k)) for a,b,k in product([1,-1],[1,-1],range(2))]
for g,h in product(group,repeat=2):
    j=mul(g,h)
    assert sw(j)==sw(g)^sw(h) and parity(j)==parity(g)^parity(h)
assert {g for g in group if not sw(g) and not parity(g)}=={i,(-1,-2)}
# Algebraic seam condition, with both crossing direction conventions and all independent frames.
count=0
for a,b,u,v in product(group,repeat=4):
    z=mul(mul(mul(a,v),inv(b)),inv(u))
    k=mul(mul(a,v),inv(b))
    assert (z==i)==(u==k)
    for s in (1,-1):
        w=(s,s*2)
        assert mul(mul(w,u),inv(w))==u
    count+=1
print(count,'seam words, both central gauges. A sole defect can only be -I.')
# Rational skew elimination computes only the sign of the Pfaffian.
def pf(m):
    n=len(m)
    p=1
    for k in range(0,n,2):
        j=next(l for l in range(k+1,n) if m[k][l])
        if j!=k+1:
            p*=-1
            m[k+1],m[j]=m[j],m[k+1]
            for v in m:v[k+1],v[j]=v[j],v[k+1]
        a=m[k][k+1];p*=pm(a)
        for h in range(k+2,n):
            if not m[k][h] and not m[k+1][h]:continue
            for l in range(h+1,n):
                m[h][l]+=F(m[k+1][h]*m[k][l]-m[k][h]*m[k+1][l],a)
                m[l][h]=-m[h][l]
    return p
def component(x,y,C):
    sites=list(product(V,C))
    links=[[],[]]
    for j,(v,b) in enumerate(sites):
        for r in range(2):
            c=at((x,y)[r],b) if v[r]==L-1 else b
            links[r].append((sites.index((plus(v,r),abs(c))),pm(c)))
    n=len(sites)
    def step(q,s):
        return [(q[b][0],t*q[b][1]) for b,t in s]
    def power(r,n0):
        z=list(zip(range(n),[1]*n))
        for j in range(n0):z=step(links[r],z)
        return z
    assert step(*links)==step(*links[::-1])
    for link in links:
        assert prod(s for j,s in link)==1
        assert sum(u>v for j,(u,s) in enumerate(link) for v,t in link[j+1:])%2==0
    # No real crystal momentum iff a translation word is a negative scalar.
    negate=list(zip(range(n),[-1]*n))
    nontrivial=any(step(power(0,r*L),power(1,s*L))==negate for r,s in product(range(3),repeat=2))
    if len(C)==2:
        deck=power(0 if sw(x) else 1,L)
        assert all(sites[j][0]==sites[k][0] and sites[j][1]!=sites[k][1] for j,(k,t) in enumerate(deck))
        assert all(step(deck,u)==step(u,deck) for u in links)
    for mass in (5,8,11,24):
        m=[[0]*(2*n) for _ in range(2*n)]
        def join(a,b,k):
            m[a][b]+=k;m[b][a]-=k
        for u in range(n):
            join(2*u,2*u+1,mass)
            v,s=links[0][u]
            join(2*u,2*v+1,8*s)
            v,s=links[1][u]
            for h,k in product(range(2),repeat=2):join(2*u+h,2*v+k,4*s*(-1)**h)
        assert pf(m)==(1 if (nontrivial or mass>16) else -1)
    return nontrivial
passing=Counter();orbits=Counter();deck_classes=Counter()
for x,y in product(group,repeat=2):
    if mul(x,y)!=mul(y,x):continue
    if min((mul(g,mul(x,inv(g))),mul(g,mul(y,inv(g)))) for g in group)!=(x,y):continue
    p=(sw(x),sw(y));orbits[p]+=1
    cs=[[1,2]] if any(p) else [[1],[2]]
    tests=[component(x,y,c) for c in cs]
    if all(tests):
        passing[p]+=1
        d=(int(sw(x)^parity(x)),int(sw(y)^parity(y)))
        deck_classes[d]+=1
assert sorted(orbits.values())==[4,4,4,10] and sorted(passing.values())==[3,3,3,6]
assert sorted(deck_classes.values())==[2,2,2,9]
print('simultaneous conjugacy classes',sorted(orbits.items()))
print('passing physical vacua by exchange',sorted(passing.items()),'by determinant',sorted(deck_classes.items()))
print('signed permutations, Pfaffian signs at 5/8,1,11/8,3, deck shift and absence of real momentum checked.')
