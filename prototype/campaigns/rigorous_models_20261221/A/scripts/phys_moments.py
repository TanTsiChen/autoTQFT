"""Exact rooted walks. A 2x2 square with a single flux in each tile.
No finite-system eigensolver. Each moment is a sum of squared integer amplitudes."""
import measure
measure.begin()
from fractions import Fraction as Q
from math import comb
from itertools import product
import json
from pathlib import Path

K=32

def apply(v):
    out={}
    def bump(t,a,b):
        r,s=out.get(t,(0,0))
        out[t]=(r+a,s+b)
    for (x,y),(c,d) in v.items():
        if c==d==0:continue
        # 2A has onsite 2E, +x block [[0,2],[0,0]], +y block (1,-1)^T(1,1).
        bump((x,y),2*d,-2*c)
        bump((x-1,y),2*d,0)
        bump((x+1,y),0,-2*c)
        s=-1 if x%4 in (1,2) else 1
        a=(c+d)*(s if y%2 else 1)
        b=(d-c)*(1 if y%2 else s)
        bump((x,y-1),a,-a)
        bump((x,y+1),b,b)
    return out

def walk(x,y):
    out=[0]*(K+1)
    for v0 in [(1,0),(0,1)]:
        v={(x,y):v0}
        for n in range(K+1):
            out[n]+=sum(a*a+b*b for a,b in v.values())
            if n<K:v=apply(v)
    return out

rows=[walk(*r) for r in product(range(4),range(2))]
assert all(r==rows[0] for r in rows)
# Uniform positive flux at m=1. lambda=1+2(1+cos x)(1+cos y).
flat=[sum(comb(n,k)*comb(2*k,k)**2*2**(2*n-k) for k in range(n+1)) for n in range(K+1)]
flux=[v//2 for v in rows[0]]
assert all(s==2*t for s,t in zip(rows[0],flux))
assert flat[:2]==flux[:2]==[1,12] and flux[2]-flat[2]==8
def scaled(seq,n):
    return sum(comb(n,k)*(-1)**k*Q(seq[k],36**k) for k in range(n+1))
def bound(n):
    w=[Q(comb(2*j,j),(2*j-1)*4**j) for j in range(1,n+1)]
    gap=3*sum(a*(scaled(flux,j)-scaled(flat,j)) for j,a in enumerate(w,1))
    tail=3*(1-sum(w))*Q(8,9)**(n+1)
    return gap,tail,gap-tail
for n in (4,8,12,16,20,24,28,32):
    g,t,d=bound(n)
    print('order',n,'flat minus marked, polynomial',str(g),'flat tail <=',str(t),'lower bound (millionths)',10**6*d//1)
data={'order':K,'flat':flat,'marked':flux,'per_site':str(bound(K)[-1])}
Path('results/phys_moments.json').write_text(json.dumps(data,indent=1)+'\n')
