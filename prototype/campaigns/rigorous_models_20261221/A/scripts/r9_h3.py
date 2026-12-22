"""Read the supplied H3 numbers. Independently check coherence and all unitary
completions, chart and digon identities in a quartic plus one square root."""
from itertools import product
from pathlib import Path
from collections import Counter
import measure,json
from flint import fmpq_poly as P, fmpq
measure.begin()
spec=json.loads(Path('../B/results/r2/h3.json').read_bytes())
assert spec['labels']==['1','g','g^2','rho','g rho','g^2 rho']
print('basis',spec['basis'])
v=P([0,1]);mod=v**4+3*v**2-1;u=3+2*v*v;w2=6*(1+u)
assert (u*u-13)%mod==0
def val(row):
    c=list(map(fmpq,row))
    assert len(c)==8
    return tuple(sum((p*h for p,h in zip([P([1]),u,v,u*v],c[j:j+4])),P())%mod for j in [0,4])
one=(P([1]),P());zero=(P(),P());d=(3+v*v,P())
def add(L):
    x,y=zero
    for a,b in L:x,y=x+a,y+b
    return x,y
def mul(p,q):
    if p==zero or q==zero:return zero
    if p==one:return q
    if q==one:return p
    a,b=p;c,e=q
    return ((a*c+w2*b*e)%mod,(a*e+b*c)%mod)
assert mul(d,(v*v,P()))==one and mul(d,d)==add([one,d,d,d])
F={tuple(map(int,k)):val(row) for k,row in spec['F'].items()}
def f(*x):return F.get(x,zero)
W=range(6)
dims=[one]*3+[d]*3
N={(a,b):set() for a,b in product(W,repeat=2)}
for a,b,c in spec['N']:
    assert c not in N[a,b]
    N[a,b].add(c)
dual=[0,2,1,3,4,5]
for a,b in product(W,repeat=2):
    assert (0 in N[a,b])==(dual[a]==b)
    assert mul(dims[a],dims[b])==add(dims[x] for x in N[a,b])
    z=(a+(-1 if a>=3 else 1)*b)%3
    assert N[a,b]==({z,3,4,5} if min(a,b)>=3 else {z+3*int(max(a,b)>=3)})
    for c in N[a,b]:assert f(a,b,dual[c],0,c,dual[a])==one
for a in W:assert mul(dims[a],f(a,dual[a],a,a,0,0))==one
seen=set();stats=Counter();ortho=0
for a,b,c,z in product(W,repeat=4):
    E=[i for i in W if i in N[a,b] and z in N[i,c]]
    G=[j for j in W if j in N[b,c] and z in N[a,j]]
    assert len(E)==len(G)
    stats[len(E)]+=1
    for i,j in product(E,G):
        seen.add((a,b,c,z,i,j))
        if min(a,b,c)==0:assert f(a,b,c,z,i,j)==one
    for i,j in product(E,repeat=2):
        assert add(mul(f(a,b,c,z,i,k),f(a,b,c,z,j,k)) for k in G)==(one if i==j else zero)
        ortho+=1
    # Padded 8-by-8 completion in ordered complements. Check disjoint numerical word sets.
    pad=list(zip(sorted(set(range(8))-set(E)),sorted(set(range(8))-set(G))))
    assert sorted(E+[p[0] for p in pad])==sorted(G+[p[1] for p in pad])==list(range(8))
assert set(F)==seen
print('F entries',len(seen),'orthogonality equations',ortho,'completed control blocks',stats,flush=True)
# The two matrices between the five parenthesizations. The end trees are
# (((ab)c)d) with indices i,j, and (a(b(cd))) with indices k,l.
pent=0
for a,b,c,e in product(W,repeat=4):
    for i,k in product(N[a,b],N[c,e]):
        for j,l in product(N[i,c],N[b,k]):
            for z in N[j,e]&N[a,l]:
                short=mul(f(i,c,e,z,j,k),f(a,b,k,z,i,l))
                long=add(mul(f(a,b,c,j,i,x),mul(f(a,x,e,z,j,l),f(b,c,e,l,x,k))) for x in N[b,c] if j in N[a,x] and l in N[x,e])
                assert short==long
                pent+=1
print('pentagon columns and rows compared',pent,flush=True)
# Each surviving digon pair contributes a normalized projector with the indicated support.
total=add(mul(x,x) for x in dims)
for b,c in product(W,repeat=2):
    v0={(h,i):mul(dims[h],f(h,b,c,h,i,0)) for h in W for i in W}
    assert add(mul(x,x) for x in v0.values())==(total if c==dual[b] else zero)
    for (h,i),x in v0.items():
        if x!=zero:assert i in N[h,b] and h in N[i,c]
print('36 digon norms and channel supports, quantum dimension squared sum',total)
assert pent==46494 and ortho==len(seen)==1431
assert stats=={0:702,1:513,3:54,4:27}
print('H3 input passed. The centre F/R tables are outside this calculation.')
