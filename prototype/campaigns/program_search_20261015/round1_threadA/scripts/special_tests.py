"""Exact counterexamples and small combinatorial boundary checks."""
from pathlib import Path
from itertools import product
import json
from exact import Cyclo,su2

out={}
# Lagrangian subgroups of the quadratic space q(x,y)=x.y over F2.
boundary=[]
for n in range(1,5):
    mask=(1<<n)-1
    def q(v):return ((v&mask)&(v>>n)).bit_count()%2
    spaces={frozenset([0])}
    layers=[1]
    singular=[v for v in range(1,1<<(2*n)) if q(v)==0]
    for dim in range(n):
        nxt=set()
        for H in spaces:
            for v in singular:
                if v in H:continue
                if any(q(v^h) for h in H):continue
                nxt.add(H|frozenset(v^h for h in H))
        spaces=nxt;layers.append(len(spaces))
    expected=2
    for j in range(1,n):expected*=2**j+1
    assert len(spaces)==expected
    boundary.append(dict(n=n,rank=4**n,boundaries=len(spaces),isotropic_subspace_counts=layers,
         evidence='Exact maximal totally singular subspace enumeration; pointed braided algebras'))
out['toric_boundaries']=boundary

# Ordinary central charge alone: anisotropic pointed Z5 with q(a)=zeta_5^(a²).
F=Cyclo(5);tau=sum((F.root(a*a) for a in range(5)),F.K.zero)
assert tau*tau==F.K.convert(5)
out['pointed_Z5']=dict(order=5,twists=[F.text(F.root(a*a)) for a in range(5)],
    tau1=F.text(tau),tau1_squared='5',positive_embedding='sqrt(5)',
    central_charge_mod8=0,bosons=1,lagrangian=False,
    no_go='Pointed algebra dimensions are integers, whereas a Lagrangian would have dimension sqrt(5).')

# A type-III 3-cocycle on (Z3)^3: every cyclic restriction is a coboundary,
# but the alternating invariant on e1,e2,e3 is nontrivial.
p=3;V=list(product(range(p),repeat=3))
def plus(a,b):return tuple((x+y)%p for x,y in zip(a,b))
def w(a,b,c):return a[0]*b[1]*c[2]%p
checks=0
for a,b,c,d in product(V,repeat=4):
    assert (w(b,c,d)+w(a,plus(b,c),d)+w(a,b,c)-w(plus(a,b),c,d)-w(a,b,plus(c,d)))%p==0
    checks+=1
restr=[]
for v in V:
    if v==(0,0,0):continue
    inv=sum(w(v,tuple(j*x%p for x in v),v) for j in range(p))%p
    assert inv==0
    restr.append(dict(generator=v,cyclic_obstruction=inv))
e1,e2,e3=(1,0,0),(0,1,0),(0,0,1)
alt=(w(e1,e2,e3)+w(e2,e3,e1)+w(e3,e1,e2)-w(e1,e3,e2)-w(e3,e2,e1)-w(e2,e1,e3))%p
assert alt==1
out['typeIII']=dict(group='(Z3)^3',omega_exponent='a1*b2*c3 mod 3',pentagon_checks=checks,
    cyclic_restrictions=restr,alternating_obstruction=alt,
    verdict='All cyclic restrictions trivial, but no full rank-one module/fibre functor.')

F,ds,ts,D,z=su2(13)
assert ts[10]==F.K.one
out['uncondensable_boson']=dict(category='SU(2)_13',label=10,twist=F.text(ts[10]),
    dimension=F.text(ds[10]),cyclotomic_order=F.n,
    obstruction='ADE: at level 13 only the trivial connected étale algebra exists.',
    limitation='The no-algebra statement uses the known ADE classification, not a pentagon search.')

# Minimal modular extensions of sVec: Ising, toric code, Z4 metric category.
out['minimal_extensions']=[dict(base='sVec',base_dimension=2,extension=x,dimension=4,ratio=2,
    evidence='Known realized minimal extension') for x in ['Ising_nu1','toric code','Z4 q(a)=exp(pi*i*a*a/4)']]
Path('results/special_tests.json').write_text(json.dumps(out,indent=2)+'\n')
print('Special tests passed; toric boundary counts:',[r['boundaries'] for r in boundary])
