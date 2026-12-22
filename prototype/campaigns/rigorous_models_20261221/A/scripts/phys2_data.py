"""Read the rank-15 NFR target independently of the splitting algorithm and verifier."""
import measure
measure.begin()
from flint import fmpq_poly as P,fmpq
from collections import defaultdict,Counter
from itertools import product
from functools import lru_cache
from pathlib import Path
import json
A=json.loads(Path('results/phys2_swap.spec.json').read_bytes())
assert A['coefficient_field']==dict(coeffs=[1]+[0]*31+[1],root_index=32,root_order='real_imag_lex_exact@v1')
z=P([0,1]); mod=z**32+1; zero=P([]); one=P([1])
@lru_cache(None)
def w(i):return z**(i%64)%mod
def coord(v):
    return tuple(tuple(r) for r in (v['coordinates'] if 'coordinates' in v else [v['rat']]))
@lru_cache(None)
def pair(v):
    return P([fmpq(*x) for x in v]),sum((fmpq(*a)*w(-j) for j,a in enumerate(v)),zero)%mod
def table(name):return {tuple(k.split('|')):pair(coord(t)) for k,t in A[name].items()}
U=A['labels']
assert U==list('IJKL')+['Y'+str(k) for k in range(1,8)]+list('DEPQ')
N=defaultdict(set)
for a,b,c,x in A['N']:
    assert x==1 and c not in N[a,b]
    N[a,b].add(c)
R=table('R'); H=table('F')
assert len(R)==371 and len(H)==17276
for a in U:R[a,'I',a]=R['I',a,a]=one,one
print('N F R',len(A['N']),len(H),len(A['R']),'zeros',sum(x==0 for x,_ in H.values()))
def prodR(a,b,c):return R[a,b,c][0]*R[b,a,c][0]%mod
sq=w(8)+w(-8)
def dim(a):return 2*sq if a in 'DEPQ' else 2*one if a.startswith('Y') else one
def phase(a):
    if a.startswith('Y'):return 2*int(a[1:])**2%64
    return 4 if a in 'DP' else 36 if a in 'EQ' else 0
assert sum((dim(a)**2 for a in U),zero)%mod==64
S={}; commute=defaultdict(set)
for a,b in product(U,repeat=2):
    assert ('I' in N[a,b])==(a==b)
    assert sum((dim(c) for c in N[a,b]),zero)%mod==dim(a)*dim(b)%mod
    for c in N[a,b]:
        p,q=R[a,b,c]
        assert p*q%mod==1 and prodR(a,b,c)==w(phase(c)-phase(a)-phase(b))
    S[a,b]=sum((prodR(a,b,c)*dim(c) for c in N[a,b]),zero)%mod/8
    if all(prodR(a,b,c)==1 for c in N[a,b]):commute[a].add(b)
for a in U:
    assert sum((R[a,a,c][0]*dim(c) for c in N[a,a]),zero)%mod==w(phase(a))*dim(a)%mod
for a,b in product(U,repeat=2):
    assert sum((S[a,c]*S[c,b] for c in U),zero)%mod==int(a==b)
assert sum((w(phase(a))*dim(a)**2 for a in U),zero)%mod==8*w(8)
print('ribbon trace, balancing, S^2=1, Gauss phase z^8, c=1 mod 8')
blocks=defaultdict(dict)
for (a,b,c,d,e,f),u in H.items():blocks[a,b,c,d][e,f]=u
for (a,b,c,d),block in blocks.items():
    l={e for e in N[a,b] if d in N[e,c]}
    r={f for f in N[b,c] if d in N[a,f]}
    assert set(block)==set(product(l,r))
    for i,j in product(l,repeat=2):
        assert sum((block[i,k][0]*block[j,k][1] for k in r),zero)%mod==int(i==j)
print(len(blocks),'unitary nonunit F blocks')
assert commute['K']==set('IJKLDE')|{'Y2','Y4','Y6'}
assert [i for i in U if i in N[i,'K']]==['Y4','D','E']
assert N['J','D']=={'E'} and N['K','K']=={'I'}
# Twisted sectors in units z=exp(pi i/32).
target=Counter((d,h%64) for d,k in [(4,2),(4,18),(8,4)] for h in (k,k+32))
obs=Counter((int((dim(a)**2%mod)[0]),phase(a)) for a in set(U)-commute['K'])
assert obs==target
print('K odd squared dimensions and twist exponents',sorted(obs))
# Generate the whole lattice of fusion subcategories.
def gen(T):
    while True:
        V=T.union(*(N[a,b] for a,b in product(T,repeat=2)))
        if V==T:return V
        T=V
known={frozenset('I')}; todo=list(known)
while todo:
    T=todo.pop()
    for x in set(U)-T:
        V=gen(T.union([x]))
        if V not in known:known.add(V);todo.append(V)
ranks=Counter()
for T in known:
    center=sorted(a for a in T if T<=commute[a])
    assert (center==['I'])==(len(T) in (1,15))
    ranks[len(T)]+=1
print('fusion subcategories',len(known),'by rank',sorted(ranks.items()),'no proper nontrivial modular factor')
for k in 'JKL':
    f=sorted(a for a in 'DEPQ' if a in N[k,a])
    assert f==dict(J=[],K=['D','E'],L=['P','Q'])[k]
    print(k,'fixed dimension sqrt8',f)
