"""Additional exact WZW simple-current and permutation gauging stress tests."""
from itertools import product
from math import gcd,lcm
from pathlib import Path
import json
from exact import Cyclo

def weights(n,k,prefix=()):
    if n==1:
        yield prefix+(k,);return
    for j in range(k+1):yield from weights(n-1,k-j,prefix+(j,))

records=[]
for n,k in [(3,6),(4,2),(4,4),(4,6),(4,8),(5,5),(6,2),(6,3),(6,4),(7,7),(8,2),(8,3),(8,4)]:
    F=Cyclo(2*(n+k));one=F.K.one;zero=F.K.zero
    labels=list(weights(n,k));index={l:i for i,l in enumerate(labels)}
    dims=[]
    for aff in labels:
        a=aff[1:];v=one
        for i in range(n-1):
            for j in range(i+1,n):
                v*=F.qint(sum(a[i:j])+j-i,n+k)/F.qint(j-i,n+k)
        dims.append(v)
    D=sum((v*v for v in dims),zero)
    gp=[F.integer(D**(g-1)*sum((v**(2-2*g) for v in dims),zero)) for g in range(1,7)]
    for d in range(2,n+1):
        if n%d:continue
        shift=n//d
        if k*shift*(n-shift)%(2*n):continue
        seen=set();local=[];conf=[]
        for label in labels:
            if label in seen:continue
            orbit={label[(t*shift)%n:]+label[:(t*shift)%n] for t in range(d)}
            seen |= orbit;stab=d//len(orbit)
            b=sum(i*label[i] for i in range(1,n))
            sector=local if b%d==0 else conf
            sector.extend([dims[index[label]]/stab]*stab)
        assert sum((v*v for v in local+conf),zero)==D/d
        Dl=D/d**2;assert sum((v*v for v in local),zero)==Dl
        gl=[F.integer(Dl**(g-1)*sum((v**(2-2*g) for v in local),zero)) for g in range(1,7)]
        residual=[gp[g+1]*gl[g]-gp[g]*gl[g+1] for g in range(5)]
        records.append(dict(name=f'SU({n})_{k}/Z{d}',parent=f'SU({n})_{k}',child=f'local Z{d} quotient',
             algebra_dimension=str(d),parent_rank=len(dims),local_rank=len(local),module_rank=len(local)+len(conf),
             confined_rank=len(conf),parent_FPdim=F.text(D),local_FPdim=F.text(Dl),
             cyclotomic_order=F.n,parent_gsd=gp,local_gsd=gl,growth_cross_products=residual,
             parent_dimension_squares=[F.text(v*v) for v in dims],
             local_dimensions=[F.text(v) for v in local],confined_dimensions=[F.text(v) for v in conf],
             source='WZW quantum Weyl dimensions; cyclic affine-Dynkin action and fixed-point resolution',
             evidence='realized standard simple-current condensation; exact dimension and genus checks'))
        print(records[-1]['name'],len(dims),len(local),'ratio pass',all(v>=0 for v in residual),flush=True)

# C ⊠ C with the transposition symmetry gauged. No floating-point roots needed:
# Z_g(gauged) = [Z_g(C)^2-Z_(2g-1)(C)]/2 + 2*4^(g-1)[Z_(2g-1)(C)+Z_g(C)].
from exact import su2,su3
for family,levels in [('SU2',[1,2,3,4,5,7,10,16,28]),('SU3',[1,2,3,5,9])]:
    for k in levels:
        data=su2(k,11) if family=='SU2' else su3(k,11)
        F=data[0];ds=data[1] if family=='SU2' else data[2];D=data[-2];z=data[-1]
        gp=[(z[g-1]**2-z[2*g-2])//2+2*4**(g-1)*(z[2*g-2]+z[g-1]) for g in range(1,7)]
        gl=[v*v for v in z[:6]];r=len(ds)
        records.append(dict(name=f'permutation_{family}_{k}',parent=f'Z2 gauging of {family}_{k} squared',
             child=f'{family}_{k} squared',algebra_dimension='2',parent_rank=gp[0],local_rank=r*r,
             module_rank=r*r+r,confined_rank=r,parent_FPdim=F.text(4*D*D),local_FPdim=F.text(D*D),
             cyclotomic_order=F.n,
             parent_dimension_squares=([F.text(v**4) for v in ds for _ in range(2)]+
                 [F.text(4*ds[i]**2*ds[j]**2) for i in range(r) for j in range(i+1,r)]+
                 [F.text(D*v*v) for v in ds for _ in range(2)]),
             local_dimension_squares=[F.text(u*u*v*v) for u in ds for v in ds],
             parent_gsd=gp,local_gsd=gl,
             growth_cross_products=[gp[g+1]*gl[g]-gp[g]*gl[g+1] for g in range(5)],
             source='Canonical transposition permutation gauging; exact standard dimension formula',
             evidence='Realized permutation gauging dimensions, not a reconstructed G-crossed associator'))
Path('results/stress_condensations.json').write_text(json.dumps(records,indent=2)+'\n')
print('Stress operations:',len(records),'failures:',sum(any(v<0 for v in o['growth_cross_products']) for o in records))
