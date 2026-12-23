"""Bind the clock affine permutations, the pointed input, and every supplied
centre block. The archived input was built by thread C. No fresh gauge choice.
"""
import limits
from collections import Counter
from itertools import product
from hashlib import sha256
import json
from pathlib import Path
from autotqft.verification import centre, scalar
from autotqft.backends.cyclotomic import Cyclotomic

def load(stem):
    p=Path('../C/results/r3/d4_'+stem+'.json')
    raw=p.read_bytes()
    print(p,len(raw),sha256(raw).hexdigest(),flush=True)
    return raw

# Use actual permutations of the clock. The quotient direction is the slope.
P=[tuple((j%4+(-1)**(j//4)*k)%4 for k in range(4)) for j in range(8)]
def comp(x,y):return tuple(x[j] for j in y)
def inv(x):return tuple(x.index(j) for j in range(4))
def conj(k,x):return comp(k,comp(x,inv(k)))
def sign(x):return (x[1]-x[0]+1)%4-1
pairs=[(a,b) for a,b in product(P,repeat=2) if comp(a,b)==comp(b,a)]
orbits={min((conj(k,a),conj(k,b)) for k in P) for a,b in pairs}
periods=Counter((sign(a),sign(b)) for a,b in orbits)
assert len(pairs)==40 and len(orbits)==22
assert periods=={(1,1):10,(-1,1):4,(1,-1):4,(-1,-1):4}
print('commuting pairs',len(pairs),'orbits',len(orbits),'binary periods',periods)
C=[{conj(k,P[j]) for k in P} for j in [0,2,1,4,5]]
assert [len(c) for c in C]==[1,1,2,2,2] and set.union(*C)==set(P)
print('class representatives and centralizers')
for j in [0,2,1,4,5]:
    cent=[k for k in P if comp(k,P[j])==comp(P[j],k)]
    orders=Counter(1 if k==P[0] else 2 if comp(k,k)==P[0] else 4 for k in cent)
    print(j,len(cent),orders)
    if j in [4,5]:assert orders=={1:1,2:3}
    if j==1:assert orders=={1:1,2:1,4:2}

raw=load('parent')
parent=json.loads(raw)
assert scalar.select_checked_data(parent) is not None
labels=dict(zip(P,('g'+str(i) for i in range(8))))
assert parent['labels']==list(labels.values()) and parent['unit']==labels[P[0]]
assert {tuple(row) for row in parent['N']}=={
    (labels[x],labels[y],labels[comp(x,y)],1) for x,y in product(P,repeat=2)}
assert len(parent['F'])==7**3 and all(v=={'rat':[1,1]} for v in parent['F'].values())
proof=json.loads(load('induction'))
data=proof['data']
nfr=json.loads(load('nfr'))
dim={obj['label']:len(obj['copies']) for obj in data['objects']}
assert Counter(dim.values())=={1:8,2:14}
assert sum(d**2 for d in dim.values())==64 and data['N']==nfr['N']
prod={(a,b):[] for a,b in product(dim,repeat=2)}
for a,b,c,mult in data['N']:
    assert c not in prod[a,b] and mult==1
    prod[a,b].append(c)
assert all(sum(dim[c] for c in cs)==dim[a]*dim[b] for (a,b),cs in prod.items())
keysR={(a,b,c) for (a,b),cs in prod.items() for c in cs}
keysF={(a,b,c,d) for a,b,t in keysR for c in dim for d in prod[t,c]}
for key,wanted in [('R',keysR),('F',keysF)]:
    assert {tuple(row['objects']) for row in nfr[key]}==wanted and len(nfr[key])==len(wanted)
receipt=centre.verify(raw,proof['metric'],data,proof['pairs'],nfr,workers=1)
assert receipt['claim']=='unitarizable_braided_fusion_category_with_bound_computational_coordinates'
Path('results/phys16/centre_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(receipt['claim'],receipt['computational_coordinate_binding'])
K=Cyclotomic(8)
rots=[K.power(K.w,2*j) for j in range(4)]
r={tuple(row['objects']):K.decode(row['matrix'][0][0]) for row in nfr['R']}
tw={}
for a in dim:
    y=K.decode([])
    for c in prod[a,a]:
        y+=dim[c]*r[a,a,c]
    tw[a]=next(j for j in range(4) if K.mul(rots[j],K.decode([dim[a]]))==y)
assert tw==proof['twist_i'] and Counter(tw.values())=={0:14,1:1,2:6,3:1}
assert all(K.mul(r[a,b,c],r[b,a,c])==rots[(tw[c]-tw[a]-tw[b])%4] for a,b,c in keysR)
print('positive dimensions',Counter(dim.values()),'fourth-root spin exponents',Counter(tw.values()))
print('PASS complete centre inputs and balancing, with independent affine group match')
