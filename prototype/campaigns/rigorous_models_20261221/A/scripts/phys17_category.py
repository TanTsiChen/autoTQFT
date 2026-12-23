"""Identify ordinary S3 using explicit permutations. Reuse C225 exact F and R as a consistency check."""
import measure
measure.begin()
from pathlib import Path
from itertools import product,permutations
from collections import Counter
import time,json,hashlib
from autotqft.verification import category

T=(0,1,2); B=(1,-1); S=list(permutations(T)); I=T
def mul(*seq):
    p=I
    for q in seq:
        p=tuple(p[q[i]] for i in T)
    return p
def inv(p):
    return tuple(p.index(i) for i in T)
def g(t,u,v):
    return tuple(u*(t+v*i)%3 for i in T)
assert len({(g(t,u,v),u) for t,u,v in product(T,B,B)})==12
neg=g(0,1,-1); tr=g(1,1,1)
for t,u,v in product(T,B,B):
    h=g(t,u,v)
    assert g(-t,-u,-v)==h
    assert g(t,-u,v)==mul(neg,h)
    assert g(t,u,-v)==mul(h,neg)
    assert g(t+u,u,v)==mul(tr,h)
    assert g(t-v,u,v)==mul(h,inv(tr))
counts=Counter()
# Walk left -> bottom -> right -> top -> left. Reverse the last two oriented edges.
for b0,e0,b1,e1,b2,e2,b3,e3 in product(B,repeat=8):
    a,c,d,b=e0*b1,e1*b2,e2*b3,e3*b0
    for t0,t1,t2,t3 in product(T,repeat=4):
        h=mul(g(t0,b0,e0),g(t1,b1,e1),inv(g(t2,e2,b2)),inv(g(t3,e3,b3)))
        counts[h]+=1
        assert (h[1]-h[0])%3==(a*b*c*d)%3
        if a*b*c*d==1:
            assert h[0]==a*b0*(a*t0+t1-c*t2-a*b*t3)%3
assert counts==Counter({h:3456 for h in S})
print('edge table 12 states, all',sum(counts.values()),'oriented faces give',sorted(counts.items()))
flat=[(x,y) for x,y in product(S,repeat=2) if mul(x,y)==mul(y,x)]
def sign(p):
    return 1 if (p[1]-p[0])%3==1 else -1
cl={min((mul(h,x,inv(h)),mul(h,y,inv(h))) for h in S) for x,y in flat}
hist=Counter((sign(x),sign(y)) for x,y in cl)
assert sorted(hist.values())==[1,1,1,5] and hist[1,1]==5 and len(flat)==18
print('commuting pairs',len(flat),'orbits',len(cl),'period ranks',sorted(hist.items()))
data=Path('../C/results/r14/ds3.spec.json').read_bytes()
digest=hashlib.sha256(data).hexdigest()
assert digest=='904e23d2d9f1c49bf624e865e33bad178fa11499839818ec16b77a7f18a003d3'
ob=json.loads(data)
dims=dict(zip('ABCDEFGH',[1,1,2,3,3,2,2,2]))
assert sum(i*i for i in dims.values())==36
for x,y in product(dims,repeat=2):
    assert sum(n*dims[t] for a,b,t,n in ob['N'] if (a,b)==(x,y))==dims[x]*dims[y]
print('C225',digest,'entries',*[len(ob[k]) for k in ('N','F','R')])
def inprocess(*args,**kwargs):
    raise RuntimeError('Only the in-process exact backend is requested.')
result=category.verify(data,braided=True,native_check=inprocess,deadline=time.monotonic()+500)
print(result.outcome,result.scope,result.runtime)
for c in result.checks:
    print(c)
assert result.outcome=='PROVED' and result.scope=='NFR' and result.runtime['backend']=='python'
