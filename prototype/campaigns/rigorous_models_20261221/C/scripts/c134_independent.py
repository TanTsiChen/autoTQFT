"""No constructor imports. Real signed holonomies, conjugacy, and integral period changes."""
import budget,json
from itertools import product,permutations
from collections import Counter,defaultdict
from pathlib import Path
from fractions import Fraction as Q
from flint import fmpq_poly as P
from functools import lru_cache
d=Path('results/r9')
unit=(1,2,3)
def act(A,j):return A[abs(j)-1]*(1 if j>0 else -1)
def mult(A,B):return tuple(act(A,j) for j in B)
def reciprocal(A):
    C=[0]*3
    for i,j in enumerate(A):C[abs(j)-1]=(1 if j>0 else -1)*(i+1)
    return tuple(C)
def advance(A,n,j):
    for _ in range(n):j=act(A,j)
    return j
def shape(A):return tuple(abs(i)-1 for i in A)
def label(A,B):
    components={};left=set(unit)
    while left:
        j=min(left);u=j;cycle=[]
        while abs(u) not in cycle:
            cycle.append(abs(u));u=act(A,u)
        alpha=int(u<0)
        v=act(B,j);m=1
        while abs(v) not in cycle:
            v=act(B,v);m+=1
        l=len(cycle)
        k=next(i for i in range(l) if abs(advance(A,i,v))==j)
        beta=int(advance(A,k,v)<0)
        if not(alpha or beta):return None
        components[j]=(alpha,beta)
        for i,t in product(range(l),range(m)):left.remove(abs(advance(A,i,advance(B,t,j))))
    return shape(A),shape(B),tuple(components.values())
def tup(a):return tuple(tup(v) for v in a) if type(a)==list else a
x=P([0,1]);mod=x**96-x**48+1
@lru_cache(None)
def z(i):return x**(i%288)%mod
def val(v):return sum((z(i)*p/q for i,p,q in v),P(0))
def rev(v):return sum((z(-i)*p/q for i,p,q in v),P(0))
def test(num):
    src=json.loads((d/f'c{num}_torus.json').read_bytes());W=list(map(tup,src['raw']))
    G=list(permutations(unit)) if num==113 else [unit,(2,3,1),(3,1,2)]
    F=[tuple(j*k for j,k in zip(g,s)) for g in G for s in product([-1,1],repeat=3)]
    rawset=Counter();orb=set();full=0
    for A,B in product(F,repeat=2):
        if mult(A,B)!=mult(B,A):continue
        full+=1
        L=label(A,B)
        if L is None:continue
        rawset[L]+=1
        orb.add(min((mult(mult(k,A),reciprocal(k)),mult(mult(k,B),reciprocal(k))) for k in F))
        r=W.index(L)
        for op,P1,P2 in [('S',reciprocal(B),A),('T',A,mult(B,reciprocal(A)))]:
            assert W[src[op+'_action'][r][0]]==label(P1,P2)
    assert len(orb)==len(src['basis']) and set(rawset)==set(W)
    print(num,'flat signed pairs,admitted,raw,orbits',full,sum(rawset.values()),len(rawset),len(orb))
    # Rebuild simultaneous actions in columns. Use sparse polynomial arithmetic with conjugation.
    U=[{i:val(v) for i,v in col} for col in src['basis']]
    V=[{i:rev(v) for i,v in col} for col in src['basis']]
    def overlap(col,row):
        return sum((col[i]*row[i] for i in col.keys()&row.keys()),P(0))%mod
    for j,u in enumerate(U):
        Y={};Z={}
        for t,c in u.items():
            s,e=src['S_action'][t];Y[s]=c*z(e)
            s,e=src['T_action'][t];Z[s]=c*z(e+18)
        for i,v in enumerate(V):
            assert overlap(u,v)==int(i==j)
            assert overlap(Y,v)==val(src['S'][i][j])
            assert overlap(Z,v)==(z(src['twist'][j]) if i==j else P(0))
    # For cyclic shifts use only the unordered projective spectrum, no assignment of a vacuum.
    fields=src['twist'];labels=src['labels']
    def order(n):
        if num==98:return 3 if n.startswith(('D1','D2')) else 1
        return dict(U=1,T=2,C=3)[n[0]]
    neutral=sum(order(n)==1 for n in labels)
    assert neutral==(17 if num==98 else 22)
    for k,l in product(range(3),range(1 if num==98 else 2)):
        altered=[(f+{1:0,2:72*l,3:32*k}[order(n)])%288 for f,n in zip(fields,labels)]
        shifts=[a for a in range(288) if Counter((b+a)%288 for b in altered)==Counter(fields)]
        assert shifts==([0] if (k,l)==(0,0) else []),(num,k,l,shifts)
    print('all basis matrix elements verified, neutral rank',neutral,'projective spectral H3 tests',3 if num==98 else 6)
    # All S^2 eigenvalues in the S3 case.
    if num==113:
        assert all(rev(v)==val(v) for row in src['S'] for v in row)
        assert all(src['S'][i][j]==src['S'][j][i] for i,j in product(range(49),repeat=2))
        print('all labels self-dual in any projective modular reading')
test(98);test(113)
# Verify Bernoulli phases and their nontrivial shift from unframed twists.
def b2(x):return x*x-x+Q(1,6)
assert [72*b2(a) for a in [0,Q(1,2)]]==[12,-6]
assert 288*Q(3,2)/24==18
print('periodic,antiperiodic and framing exponents',12,-6,18)
