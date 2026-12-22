"""Recover exact dressed Wilson loops from the pair manifest and count their low-band labels."""
import measure
measure.begin()
from collections import Counter
from fractions import Fraction as F
from itertools import product,combinations
import json
from pathlib import Path
import sympy as s

raw=json.loads(Path('results/phys2_pairs.json').read_bytes())
X=s.Matrix([[0,1],[1,0]])
Y=s.Matrix([[0,-s.I],[s.I,0]])
Z=s.diag(1,-1)
I=s.eye(2)
G=[s.kronecker_product(a,b) for a,b in [(X,I),(Y,I),(Z,X),(Z,Y)]]
for U,p in [(s.diag(1,-s.I,-1,-s.I),[1,0,2,3]),(s.diag(1,s.I,1,s.I),[0,1,3,2])]:
    for a,b in combinations(range(4),2):
        C=U*(G[a]*G[b]).conjugate()*U.H
        A=G[p[a]]*G[p[b]]
        assert C==A or C==-A
print('physical reflections preserve all doubled turns')

def rank(words):
    pivots={}
    for u in words:
        while u:
            h=u.bit_length()-1
            if h not in pivots:
                pivots[h]=u
                break
            u^=pivots[h]
    return len(pivots)
def anticommute(a,b):
    return (((a&mask)&(b>>n)).bit_count()+((a>>n)&b&mask).bit_count())&1
for L in (4,8):
    N=L*L
    n=2*N*len(raw['sites'])
    mask=(1<<n)-1
    def word(site,x,y,p):
        first=2*(N*raw['sites'].index(site)+x%L+L*(y%L))
        return sum((int(a in 'XY')<<i)+(int(a in 'YZ')<<(i+n)) for i,a in enumerate(p,first))
    V=list(product(range(L),repeat=2))
    def step(v,d):
        return tuple((u+(i==d))%L for i,u in enumerate(v))
    E=[(v,d) for v in V for d in (0,1)]
    def link(v,d):
        p=word('hv'[d],*v,'IZ')
        for site in ('q0','q1'):
            p^=word(site,*v,('XI','ZX')[d])
            p^=word(site,*step(v,d),('YI','ZY')[d])
        return p
    edges={(v,d):link(v,d) for v,d in E}
    faces=[edges[v,0]^edges[v,1]^edges[step(v,0),1]^edges[step(v,1),0] for v in V]
    handles=[]
    for d in (0,1):
        p=0
        v=(0,0)
        for _ in range(L):
            p^=edges[v,d]
            v=step(v,d)
        handles.append(p)
    loops=faces+handles
    assert rank(faces)==N-1 and rank(loops)==N+1
    assert all(not anticommute(a,b) for a,b in combinations(loops,2))
    # Every monomial of every translated physical term, including the selective flip.
    rows=[]
    for i,j in V:
        for _,_,*factors in raw['rows']:
            r=[0]
            for site,x,y,key in factors:
                r=[p^word(site,i+x,j+y,q) for p in r for _,q in raw['axes'][key]['words']]
            rows.extend(r)
    assert all(not anticommute(a,b) for a in rows for b in loops)
    # The comparison transports, including both switch projectors, commute too.
    for (v,d) in E:
        for a,b in product(('q0','q1'),repeat=2):
            for _,p in raw['axes'][str(2*d+1)]['words']:
                for _,q in raw['axes'][str(2*d+2)]['words']:
                    base=word(a,*v,p)^word(b,*step(v,d),q)
                    for z in (0,word('hv'[d],*v,'ZI')):
                        assert all(not anticommute(base^z,B) for B in loops)
    print('L',L,'physical Pauli terms',len(rows),'checks',len(rows)*len(loops),
          'independent face and total ranks',rank(faces),rank(loops))

# Signed commutative holonomies, up to separate sheet signs and relabeling.
# Drop the vacuum for a component if its sign transport is trivial on its stabilizer.
mats=[a*B for a in (1,-1) for B in (I,X,Z,X*Z)]
def tup(M):return tuple(map(int,M))
def passes(A,B):
    px,py=[not M[0,0] for M in (A,B)]
    if not (px or py):
        return all((A[i,i],B[i,i])!=(1,1) for i in (0,1))
    # Generators of the index-two lattice of loops returning to their starting sheet.
    basis=([A*A,A.T*B if py else B] if px else [A,B*B])
    assert all(M==I or M==-I for M in basis)
    return any(M==-I for M in basis)
sectors=Counter()
seen=set()
for A,B in product(mats,repeat=2):
    if A*B!=B*A or not passes(A,B):continue
    orbit=min((tup(M*A*M.T),tup(M*B*M.T)) for M in mats)
    if orbit in seen:continue
    seen.add(orbit)
    p=tuple(int(not M[0,0]) for M in (A,B))
    d=tuple(int(M.det()==-1) for M in (A,B))
    sectors[p,d]+=1
for p in product((0,1),repeat=2):
    print('switch',p,'determinant counts 00 01 10 11',[sectors[p,d] for d in product((0,1),repeat=2)])
assert [sum(sectors[p,d] for p in product((0,1),repeat=2)) for d in product((0,1),repeat=2)]==[9,2,2,2]
assert sum(sectors.values())==15
assert F(1,100)-F(10088834,2*10**10)>F(1,110)
print('dressed Wilson multiplicities 9 2 2 2 and K=2 loop cost > Jr/110 per negative face')
