"""Ordinary group holonomy and complete frozen N/F/R verification."""
import budget
from itertools import product
from collections import Counter
from math import prod
from pathlib import Path
import hashlib, json, time
from autotqft.verification import category
signs=(-1,1)
trits=range(3)
G=list(product(trits,signs))
def times(x,y):
    a,b=x;c,d=y
    return ((a+b*c)%3,b*d)
def inv(x):
    a,b=x
    return (-a*b%3,b)
def conj(s,x):
    return times(times(s,x),inv(s))
assert all(times(times(i,j),k)==times(i,times(j,k)) for i,j,k in product(G,repeat=3))
pairs=[(i,j) for i,j in product(G,G) if times(i,j)==times(j,i)]
classes={min((conj(g,i),conj(g,j)) for g in G) for i,j in pairs}
hist=Counter((x[1],y[1]) for x,y in classes)
assert len(pairs)==18 and len(classes)==8 and hist[1,1]==5
print('commuting pairs and periods',len(pairs),hist)
# Odd plaquette corner signs after Fourier on odd trits are - + + -.
# Test action on orientations, including the spare bit.
def change(u,r,h):return ((r*u%3,r*h),r)
assert len({change(u,r,h) for (u,r,h) in product(trits,signs,signs)})==12
for u,r,h in product(trits,signs,signs):
    old,bit=change(u,r,h)
    assert change(-u,-r,-h)==(old,-bit)
    assert change(u,-r,h)==(times((0,-1),old),-bit)
    assert change(u,r,-h)==(times(old,(0,-1)),bit)
    assert change(u+r,r,h)==(times((1,1),old),bit)
    assert change(u-h,r,h)==(times(old,(2,1)),bit)
# Even face traversal 0->1->2->3 for the four rotated edges centered at the
# four trits. First odd vertex on the left, so bottom-left goes L->B.
# At B the two neighboring trits occur in order 3,2, at R as 0,3,
# at T as 1,0, and at L as 2,1. Thus edge 0 actually points L->B,
# edge 1 B->R, edge 2 T->R, edge 3 L->T.
counts=Counter()
eps=(1,1,-1,-1)
for ell in product(signs,repeat=8):
    start=ell[::2];end=ell[1::2]
    link=[end[i]*start[(i+1)%4] for i in range(4)]
    a,c,d,b=link
    for u in product(trits,repeat=4):
        w=(0,1)
        for j in range(4):
            s,t=start[j],end[j]
            word=change(u[j],s,t)[0] if eps[j]==1 else inv(change(u[j],t,s)[0])
            w=times(w,word)
        assert w[1]==a*b*c*d
        if w[1]==1:
            test=(a*u[0]+u[1]-c*u[2]-a*b*u[3])%3
            assert w[0]==a*start[0]*test%3
        counts[w]+=1
assert counts==Counter({g:3456 for g in G})
print('spoke count',sum(counts.values()),counts)
# The rank alone does not identify the category. Check the existing complete
# graded-coordinate specification, using only the scalar Python predicates.
data=Path('results/r14/ds3.spec.json').read_bytes()
digest=hashlib.sha256(data).hexdigest()
assert digest=='904e23d2d9f1c49bf624e865e33bad178fa11499839818ec16b77a7f18a003d3'
spec=json.loads(data)
print('C225 input',digest,[len(spec[i]) for i in ('N','F','R')])
dims=dict(zip('ABCDEFGH',(1,1,2,3,3,2,2,2)))
fs=Counter()
for a,b,c,n in spec['N']:fs[a,b]+=n*dims[c]
assert all(fs[a,b]==dims[a]*dims[b] for a,b in product(dims,repeat=2))
def scalar_only(*args,**kwargs):
    raise RuntimeError('Out-of-process predicates disabled for bounded memory.')
r=category.verify(data,braided=True,native_check=scalar_only,deadline=time.monotonic()+480)
print(r.outcome,r.scope,r.runtime)
for c in r.checks:print(c)
assert r.scope=='NFR' and r.outcome=='PROVED' and r.runtime['backend']=='python'
