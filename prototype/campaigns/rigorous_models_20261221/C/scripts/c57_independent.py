"""No construction import. Audit the full N/F/R using a group algebra over Q."""
import budget
from pathlib import Path
from collections import defaultdict, Counter
from functools import lru_cache
from fractions import Fraction as Q
from itertools import product
from hashlib import sha256
import json
root=Path('results/r4')
raw=(root/'c57_nfr.json').read_bytes()
d=json.loads(raw)
assert d['coefficient_field']==dict(coeffs=[1]+[0]*31+[1],root_order='real_imag_lex_exact@v1',root_index=32)
assert d['indexing']=='scalar@v1' and d['unit']=='I' and d['multiplicity_free']
# sparse dyadic group ring, z^32 = -1
def canon(row):
    co=defaultdict(int)
    for k,v in row: co[k%32]+=v if k%64<32 else -v
    return tuple(sorted((k,v) for k,v in co.items() if v))
def ph(k): return canon([(k,1)])
Z=(); I=ph(0)
@lru_cache(None)
def times(x,y): return canon((i+j,a*b) for i,a in x for j,b in y)
@lru_cache(None)
def plus(x,y): return canon(x+y)
@lru_cache(None)
def bar(x):return canon((-k,v) for k,v in x)
def decode(v):
    if 'rat' in v: return canon([(0,Q(*v['rat']))])
    return canon(enumerate(Q(*p) for p in v['coordinates']))
L=d['labels']; assert len(set(L))==len(L)==15
T=dict(I=0,J=0,K=0,L=0,D=4,E=36,P=4,Q=36)
T.update({'Y'+str(i):2*i*i%64 for i in range(1,8)})
variant=globals().get("opposite_extension",False)
def odd(a):return a in {"Y1","Y3","Y5","Y7","P","Q"}
if variant:
    print("Testing other H^3 choice, same neutral subtheory")
    T={a:(i+16*odd(a))%64 for a,i in T.items()}
dim={a:1 if a in 'IJKL' else 8 if a in 'DEPQ' else 4 for a in L}
assert sum(dim.values())==64
# independent fusion predictions via Verlinde check using balancing and dimensions
N={(a,b):[] for a,b in product(L,repeat=2)}
for a,b,c,k in d['N']:
    assert k==1 and c not in N[a,b]
    N[a,b].append(c)
sqrt8=canon([(8,2),(-8,2)])
D={a:sqrt8 if n==8 else canon([(0,1 if n==1 else 2)]) for a,n in dim.items()}
def add(seq):
    y=Z
    for v in seq: y=plus(y,v)
    return y
S={}
for a,b in N:
    assert set(N[a,b])==set(N[b,a]) and ('I' in N[a,b])==(a==b)
    assert add(D[c] for c in N[a,b])==times(D[a],D[b])
    S[a,b]=add(times(D[c],ph(T[c]-T[a]-T[b])) for c in N[a,b])
for a,b in N:
    assert add(times(S[a,x],bar(S[b,x])) for x in L)==(((0,64),) if a==b else Z)
    for x in L:
        assert times(S[a,x],S[b,x])==times(D[x],add(S[c,x] for c in N[a,b]))
assert add(times(ph(T[a]),((0,dim[a]),)) for a in L)==times(((0,8),),ph(8))
F={tuple(k.split('|')):decode(v) for k,v in d['F'].items()}
R={tuple(k.split('|')):decode(v) for k,v in d['R'].items()}
if variant:
    assert all((odd(a)^odd(b))==odd(c) for a,b in N for c in N[a,b])
    F={key:times(ph(32),v) if all(map(odd,key[:3])) else v for key,v in F.items()}
    R={key:times(ph(16),v) if all(map(odd,key[:2])) else v for key,v in R.items()}
used=0
for a,b in N:
    for c in N[a,b]:
        if 'I' in (a,b): R[a,b,c]=R[b,a,c]=I
        else:used+=1
        assert times(R[a,b,c],bar(R[a,b,c]))==I
        assert times(R[a,b,c],R[b,a,c])==ph(T[c]-T[a]-T[b])
assert used==len(d['R'])
for a in L:
    assert add(times(D[t],R[a,a,t]) for t in N[a,a])==times(D[a],ph(T[a]))
# Check unitarity of every block and expand implicit strict units.
n=0; blocks=Counter()
for a,b,c in product(L,repeat=3):
    for r in L:
        left=[e for e in N[a,b] if r in N[e,c]]
        right=[f for f in N[b,c] if r in N[a,f]]
        assert len(left)==len(right)
        if not left:continue
        blocks[len(left)]+=1
        for e,f in product(left,right):
            if 'I' in (a,b,c):F[a,b,c,r,e,f]=I
            else:n+=1
        for e,h in product(left,repeat=2):
            assert add(times(F[a,b,c,r,e,f],bar(F[a,b,c,r,h,f])) for f in right)==(I if e==h else Z)
assert n==len(d['F'])
# All F rows for the hexagons, positive and reverse, in the two crossing directions.
for (a,c,b,r,e,g),mid in F.items():
    for rev in (0,1):
        def cross(x,y,v):return bar(R[y,x,v]) if rev else R[x,y,v]
        assert times(times(cross(c,a,e),mid),cross(c,b,g))==add(
            times(times(F[c,a,b,r,e,f],F[a,b,c,r,f,g]),cross(c,f,r))
            for f in N[a,b] if r in N[c,f])
print('unitary blocks including units',sorted(blocks.items()),'hexagons',2*len(F),flush=True)
# Enumerate pairs of fusion paths between extreme bracketings with common output.
n=0
for a,b,c,r in product(L,repeat=4):
    right=defaultdict(list)
    for l in N[c,r]:
        for k in N[b,l]:
            for out in N[a,k]: right[out].append((k,l))
    for f in N[a,b]:
        for g in N[f,c]:
            middle=[h for h in N[b,c] if g in N[a,h]]
            for out in N[g,r]:
                for k,l in right[out]:
                    lhs=times(F[f,c,r,out,g,l],F[a,b,l,out,f,k]) if out in N[f,l] else Z
                    rhs=Z
                    for h in middle:
                        if k in N[h,r]:
                            rhs=plus(rhs,times(times(F[a,b,c,g,f,h],F[a,h,r,out,g,k]),F[b,c,r,k,h,l]))
                    assert lhs==rhs,(a,b,c,r,out,f,g,k,l)
                    n+=1
print('pentagon path pairs',n,'S S*=64 I, Verlinde and Gauss sum 8 exp(2 pi i/8)')
assert N['K','K']==['I'] and R['K','K','I']==I
neutral={a for a in L if times(R['K',a,N['K',a][0]],R[a,'K',N['K',a][0]])==I}
assert neutral=={'I','K','J','L','Y2','Y4','Y6','D','E'} and N['J','D']==['E']
print('centralizer of K',sorted(neutral))
for charge,expected in [('J',''),('K','DE'),('L','PQ')]:
    fix=''.join(a for a in 'DEPQ' if a in N[charge,a])
    assert fix==expected
    print(charge,'fixed large objects',fix or 'none','twist squares modulo 64',
          [2*T[a]%64 for a in fix],'H3 alternative',[(2*T[a]+32*(a not in neutral))%64 for a in fix])
assert sha256(raw).hexdigest()==json.loads((root/'c57_verify.txt').read_text())['sha256']
print('base bytes match category.verify',sha256(raw).hexdigest())

