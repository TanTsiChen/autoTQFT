"""Exact ADE/conformal-embedding tests, including fresh G2 quantum Weyl data."""
from pathlib import Path
import json
from math import gcd
from spectra import Cyclo, spectrum, record
from exact import su2,su3

out=[];controls=[]
def emit(name,family,F,ds,dl,a,source,**kw):
    D=sum((d*d for d in ds),F.K.zero);E=sum((d*d for d in dl),F.K.zero)
    assert D==a*a*E
    r=record(name,family,spectrum(F,[d*d for d in ds]),spectrum(F,[d*d for d in dl]),F,
             algebra_dimension=F.text(a),parent_dimensions=[F.text(d) for d in ds],child_dimensions=[F.text(d) for d in dl],
             global_parent=F.text(D),global_child=F.text(E),source=source,
             evidence='Realized unitary category and standard algebra; F/R not reconstructed',**kw)
    out.append(r);print(name,r['certificate']['status'],r['certificate'].get('tail_T'),flush=True)
    # Galois controls are genuine conjugate modular data, not positive FP dimensions.
    if name in ['E6_SU2_10','E8_SU2_28','G2_3_E6_1']:
        for p in range(1,F.n):
            if gcd(p,F.n)!=1 or p>F.n//2:continue
            P=spectrum(F,[F.galois(d*d,p) for d in ds]);Q=spectrum(F,[F.galois(d*d,p) for d in dl])
            rr=record(name+'_galois_'+str(p),'Galois categorical-dimension control',P,Q,F,
                      exponent=p,source_operation=name,evidence='Conjugate categorical dimensions; unitarity not asserted')
            assert rr['Z_parent']==r['Z_parent'] and rr['Z_child']==r['Z_child']
            controls.append(rr)

for k in [4,8,12,16,20,24,28,32,36,40,48,60,80,100]:
    F=Cyclo(2*(k+2));ds=[F.qint(j+1,k+2) for j in range(k+1)]
    dl=[ds[j] for j in range(0,k//2,2)]+[ds[k//2]/2]*2
    emit('D_SU2_'+str(k),'ADE D series',F,ds,dl,F.K.convert(2),'SU(2) simple-current algebra 0+k, k divisible by four',
         recheck=k<=32)
for k,blocks in [(10,[[0,6],[3,7],[4,10]]),(28,[[0,10,18,28],[6,12,16,22]])]:
    F,ds,ts,D,z=su2(k,1);a=sum((ds[i] for i in blocks[0]),F.K.zero)
    dl=[sum((ds[i] for i in block),F.K.zero)/a for block in blocks]
    assert all(ts[i]==ts[block[0]] for block in blocks for i in block)
    # B^T d = a delta and B delta <= d (free-module dimensions).
    B=[[int(i in block) for block in blocks] for i in range(k+1)]
    from real_cyclo import OrderedReal
    O=OrderedReal(F)
    assert all(O.sign(ds[i]-sum((B[i][j]*dl[j] for j in range(len(dl))),F.K.zero))>=0 for i in range(k+1))
    emit('E6_SU2_10' if k==10 else 'E8_SU2_28','exceptional ADE and conformal embedding',F,ds,dl,a,
         'SU(2)_10 in Sp(4)_1' if k==10 else 'SU(2)_28 in G2_1',branching_blocks=blocks,recheck=True)
for k,child_rank,alg in [(3,4,[(0,0),(3,0),(0,3)]),(5,6,[(0,0),(2,2)]),
                         (9,3,[(0,0),(9,0),(0,9),(4,1),(1,4),(4,4)]),
                         (21,2,[(0,0),(21,0),(0,21),(4,4),(13,4),(4,13),(6,6),(9,6),(6,9),(10,1),(1,10),(10,10)])]:
    F,labels,ds,ts,D,z=su3(k,1);a=sum((ds[labels.index(l)] for l in alg),F.K.zero)
    assert all(ts[labels.index(l)]==F.K.one for l in alg)
    emit('SU3_'+str(k)+'_embedding','conformal embedding',F,ds,[F.K.one]*child_rank,a,
         {3:'SU(3)_3 in Spin(8)_1',5:'SU(3)_5 in SU(6)_1',9:'SU(3)_9 in E6_1',21:'SU(3)_21 in E7_1'}[k],
         algebra_labels=alg,recheck=k!=21)
# G2: short alpha1 has squared length 2/3, long alpha2 squared length 2.
k=3;F=Cyclo(6*(k+4));labels=[(a,b) for b in range(k//2+1) for a in range(k-2*b+1)]
roots=[(1,0),(0,1),(1,1),(2,1),(3,1),(3,2)];ds=[]
for a,b in labels:
    d=F.K.one
    for m,n in roots:d*=F.qint(m*(a+1)+3*n*(b+1),3*(k+4))/F.qint(m+3*n,3*(k+4))
    ds.append(d)
a=F.K.one+ds[labels.index((1,1))]
# h_(1,1)=1, so the 64-dimensional classical highest weight is bosonic.
assert (1+3+3+5+9)==3*(k+4)
emit('G2_3_E6_1','exceptional conformal embedding',F,ds,[F.K.one]*3,a,
     'G2_3 in E6_1, connected algebra 1+(1,1)',labels=labels,algebra_labels=[(0,0),(1,1)],recheck=False)
Path('results/exceptional.json').write_text(json.dumps(out,indent=2)+'\n')
Path('results/galois_controls.json').write_text(json.dumps(controls,indent=2)+'\n')
