"""Check the group model in affine conventions and replay the existing braided data."""
import limits
from pathlib import Path
from collections import Counter
from itertools import product
from hashlib import sha256
import json, time
from autotqft.verification import category
G=list(product(range(3),(1,-1)))
def mul(g,h):return ((g[0]+g[1]*h[0])%3,g[1]*h[1])
def inv(g):return ((-g[0]*g[1])%3,g[1])
def conj(k,g):return mul(mul(k,g),inv(k))
def comm(g,h):return mul(mul(g,h),inv(mul(h,g)))
assert all(mul(mul(a,b),c)==mul(a,mul(b,c)) for a,b,c in product(G,repeat=3))
assert set(comm(a,b) for a,b in product(G,repeat=2))=={(i,1) for i in range(3)}
assert set(comm((i,1),b) for i,b in product(range(3),G))=={(i,1) for i in range(3)}
pairs=[(a,b) for a,b in product(G,repeat=2) if mul(a,b)==mul(b,a)]
orbs={min((conj(k,a),conj(k,b)) for k in G) for a,b in pairs}
print('commuting pairs, classes',len(pairs),len(orbs),sorted(orbs))
assert len(pairs)==18 and len(orbs)==8
raw=Path('../C/results/r14/ds3.spec.json').read_bytes()
assert sha256(raw).hexdigest()=='904e23d2d9f1c49bf624e865e33bad178fa11499839818ec16b77a7f18a003d3'
data=json.loads(raw)
d=dict(zip('ABCDEFGH',(1,1,2,3,3,2,2,2)))
fp=Counter()
for a,b,c,n in data['N']:fp[a,b]+=n*d[c]
assert all(fp[a,b]==d[a]*d[b] for a,b in product(d,repeat=2))
print('C225 file, digest, dimensions',len(raw),sha256(raw).hexdigest(),d)
print('counts N,F,R',*[len(data[k]) for k in ('N','F','R')])
r=category.verify(raw,braided=True,deadline=time.monotonic()+300)
print(r.outcome,r.scope,r.runtime)
for j in r.checks: print(j)
assert str(r.outcome)=='PROVED' and r.scope=='NFR'
