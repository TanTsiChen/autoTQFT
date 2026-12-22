"""Category invariants from R and N, independently of the permutation/orbifold dictionary."""
import budget,json
from pathlib import Path
from itertools import product
from collections import Counter
from flint import fmpq, fmpq_poly as Pol
from functools import lru_cache
a=json.loads(Path('../A/results/phys2_swap.spec.json').read_text())
assert a['coefficient_field']==dict(coeffs=[1]+31*[0]+[1],root_index=32,root_order='real_imag_lex_exact@v1')
labels=a['labels']
assert labels==list('IJKL')+['Y'+str(j) for j in range(1,8)]+list('DEPQ')
z=Pol([0,1]);p=z**32+1
u=Pol([1]);zero=Pol([])
powz=[(z**j)%p for j in range(64)]
sq2=powz[8]+powz[-8]
def literal(q):return Pol([fmpq(*t) for t in q.get('coordinates',[q.get('rat')])])
N={(b,c):set() for b,c in product(labels,repeat=2)}
R={}
for b,c,d,m in a['N']:
    assert m==1 and d not in N[b,c]
    N[b,c].add(d)
    R[b,c,d]=u if 'I' in (b,c) else literal(a['R']['|'.join((b,c,d))])
# Solve for the unique positive dimension with d=1 on the four simple currents.
d={b:(u if b in 'IJKL' else 2*sq2 if b in 'DEPQ' else 2*u) for b in labels}
def prod(xs):return sum(xs,zero)%p
assert prod(d[x]**2 for x in labels)==64
for b,c in N:
    assert ('I' in N[b,c])==(b==c)
    assert d[b]*d[c]%p==prod(d[x] for x in N[b,c])
# Canonical twist is (sum_k d[k] tr R^k_aa)/d[a] in the positive structure.
t={}
for b in labels:
    trace=prod(d[w]*R[b,b,w] for w in N[b,b])
    t[b]=next(i for i in range(64) if powz[i]*d[b]%p==trace)
assert [t[x] for x in labels]==[0]*4+[2*j*j%64 for j in range(1,8)]+[4,36,4,36]
assert prod(powz[t[x]]*d[x]**2 for x in labels)==8*powz[8]
central={}
S={}
for b,c in N:
    double={w:R[b,c,w]*R[c,b,w]%p for w in N[b,c]}
    assert all(v==powz[(t[w]-t[b]-t[c])%64] for w,v in double.items())
    central[b,c]=all(v==u for v in double.values())
    S[b,c]=prod(v*d[w] for w,v in double.items())
for b,c in N:assert prod(S[b,h]*S[h,c] for h in labels)==64*int(b==c)
# All labels self-dual. Exhaust 2^14 possible subsets containing I.
sub=[]
for mask in range(1,1<<len(labels),2):
    v={b for j,b in enumerate(labels) if mask>>j&1}
    if all(N[b,c]<=v for b,c in product(v,repeat=2)):
        center={b for b in v if all(central[b,c] for c in v)}
        assert (center=={'I'})==(len(v) in (1,15))
        sub.append((v,center))
assert len(sub)==11
assert {x for x in labels if central['K',x]}==set(['I','J','K','L','Y2','Y4','Y6','D','E'])
for b in 'JKL':
    print(b,'fixes among the four largest simples',[x for x in 'DEPQ' if N[b,x]=={x}])
assert [N['K',x] for x in ['J','Y2','D','E','Y4']]==[{'L'},{'Y6'},{'D'},{'E'},{'Y4'}]
assert N['J','D']=={'E'} and N['J','P']=={'Q'}
print('rank',len(labels),'twists in units 1/64',t,'FP dimension 64, Gauss sum 8*z^8, S^2=I')
print('fusion subcategories by rank',sorted(Counter(len(v) for v,_ in sub).items()),'modular only 1,15')
print('K-odd squared dimensions and spin exponents',sorted((int((d[x]**2%p)[0]),t[x]) for x in labels if not central['K',x]))
