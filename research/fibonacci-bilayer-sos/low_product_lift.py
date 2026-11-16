"""Coupled lower comparison using one approximately invariant low reference product."""
import argparse
from collections import Counter
from fractions import Fraction as F
import json
import math
from pathlib import Path
import numpy as np
from scipy.linalg import eigh
from bilayer import ROOT,clean
from certificate import save,sha
from full_layer_trial import bare_layers,orbit,integer_action,integer_matvec
from rectangular_tori import instance,remap,layer_split,lower_supports,component,momentum_blocks
from strip_index import orthogonal,polar_audit
from whole_layer_upper import product_quotient,spin_correlators,relative,transfer
from four_row_bound import downward


def sqrt_upper(v):
    if v<0: raise ValueError('negative squared norm')
    return F(math.isqrt((v.numerator<<120)//v.denominator)+1,1<<60) if v else F(0)


def sqrt_lower(v):
    if v<0: raise ValueError('negative radicand')
    return F(math.isqrt((v.numerator<<120)//v.denominator),1<<60)


def variance(d,h,basis,q):
    pp,den,w=integer_action(d,h,basis,(0,0))
    return variance_from_action(pp,den,w,q)


def variance_from_action(pp,den,w,q):
    if pp[1].nnz or pp[3].nnz: raise ValueError('expected real translation character')
    e,n=product_quotient(pp,den,w,q)
    hr,hi=integer_matvec((pp[0],pp[2]),q)
    cm=math.lcm(*map(int,np.unique(w)))
    n2=sum((int(a)**2+int(b)**2)*(cm//int(c)) for a,b,c in zip(hr,hi,w))
    var=F(n2,den**2*n*cm)-e*e
    if var<0: raise ValueError('negative exact variance')
    return e,var,n


def twirled_fluctuation(c,sa,sb):
    return sum(c[i][j]*c[k][l]*sa[relative(i,k)]*sb[relative(j,l)]
               for i in range(12) for j in range(12) for k in range(12) for l in range(12))/3


def layer_moments(folder,source,build):
    if build:
        folder.mkdir(exist_ok=False)
        save(folder/'model.json',instance(3))
    if json.loads((folder/'model.json').read_bytes())!=instance(3): raise ValueError('model mismatch')
    reference=json.loads((source/'reference-cap/receipt.json').read_bytes())
    alpha=F(reference['alpha'])
    if (alpha!=F(3,176) or reference['model']!=sha(folder/'model.json')
        or reference['conditions']!=sha(ROOT/'input/physical_conditions.json')
        or reference['scope']!='reference-operator-ground-energy'):
        raise ValueError('wrong reference witness')
    _,z,shift,_=layer_split(3,alpha,'3x3')
    A=Counter()
    for s in lower_supports(3,'3x3'): A.update(remap(z[0],s))
    data={};corr=[]
    for name,d,h,hbare in zip('AB',(4,2),(clean(A),z[1]),bare_layers()):
        path=source/'reference-cap'/f'{name}.npy'
        q=np.load(path,allow_pickle=False)
        if q.dtype!=np.int32 or sha(path)!=reference['layers'][name]['state']:
            raise ValueError('incorrect layer ket')
        basis=orbit(d)
        if q.shape!=(len(basis[0]),2): raise ValueError('wrong layer norm')
        e,v,n=variance(d,h,basis,q)
        if e!=F(reference['layers'][name]['energy']): raise ValueError('reference Rayleigh mismatch')
        diff=Counter(hbare);diff.subtract(h)
        ea,va,_=variance(d,clean(diff),basis,q)
        correlations=spin_correlators(d,basis,q,n);corr.append(correlations)
        # <S_tot^2> is an exact upper bound on twice the non-singlet probability.
        spin2=12*sum(correlations)
        if not 0<=spin2<1: raise ValueError('reference trial is not nearly spin zero')
        data[name]=dict(energy=str(e),variance=str(v),delta_energy=str(ea),delta_variance=str(va),
                        spin_squared=str(spin2),state=sha(path))
    # The B spectrum is small enough to certify entirely on the central weight.
    act,g=component(3,'B',z[1]);bb=[]
    for _,p,d,w in momentum_blocks(act,*g):
        h,rounding=orthogonal(p,d,w)
        e,x=eigh(h.toarray(),check_finite=False);_,er=polar_audit(h,e,x)
        bb.extend(downward(v-er-rounding-1e-9) for v in e)
    bb.sort()
    rec=dict(model=reference['model'],conditions=reference['conditions'],shape=[3,4],alpha=str(alpha),
             layers=data,reference=sha(source/'reference-cap/receipt.json'),shift=str(shift),
             V2_twirled=str(twirled_fluctuation(transfer(),*corr)),B_levels=list(map(str,bb[:12])))
    print('reference moments',[(k,float(F(v['variance'])),float(F(v['spin_squared']))) for k,v in data.items()],
          'V2',float(F(rec['V2_twirled'])),'B2',float(bb[1]),flush=True)
    if build: save(folder/'construction.json',rec)
    else:
        if rec!=json.loads((folder/'construction.json').read_bytes()): raise ValueError('layer moments replay failed')
        save(folder/'receipt.json',rec)
    return rec


def coupled(folder,source,count,moment_path,build):
    if build:
        folder.mkdir(exist_ok=False);save(folder/'model.json',instance(3))
    moments=json.loads(moment_path.read_bytes());spec=json.loads(count.read_bytes())
    drec=json.loads((source/'interlayer-pairs/receipt.json').read_bytes())
    if (json.loads((folder/'model.json').read_bytes())!=instance(3)
        or not all(x['model']==sha(folder/'model.json') and x['conditions']==sha(ROOT/'input/physical_conditions.json')
                   and x['alpha']=='3/176' and x['shape']==[3,4] for x in (moments,spec,drec))
        or spec['source']!=sha(source/'enriched-verify.json') or drec['reference']!=spec['source']):
        raise ValueError('count and layer witnesses are incompatible')
    data=moments['layers'];twice={}
    refground=[];intervals=[];ket_errors=[]
    for name,floors in (('A',spec['central_eigenvalue_lowers']),('B',moments['B_levels'])):
        e=F(data[name]['energy']);v=F(data[name]['variance']);second=F(floors[1]);s=F(data[name]['spin_squared'])
        if e>=second: raise ValueError('reference excitation is not isolated')
        lo=max(F(floors[0]),e-v/(second-e))
        # The isolated eigenstate in M=0 is a joint spin/momentum eigenvector.
        # The non-singlet probability of the trial is at most <J²>/2.
        # Its squared ground overlap is at least 1 - v/(second-e)^2.
        excited=v/(second-e)**2
        if 1-excited<=s/2: raise ValueError('singlet character is ambiguous')
        angle=sqrt_upper(2*excited)
        refground.append(lo);intervals.append((lo,e,second));ket_errors.append(angle)
    shift=F(moments['shift']);d=F(drec['global_remainder'])
    e0=sum(refground)+shift
    e1=min(intervals[0][2]+intervals[1][0],intervals[0][0]+intervals[1][2])+shift
    # Twirling each trial preserves its pure singlet component. The exact
    # reference ground singlet product differs in purified Hilbert-space norm
    # by at most the sum of the two normalized-vector error bounds. A direct
    # pure-ket comparison suffices for scalar expectations of the subtracted
    # layer terms; V² is compared after independent rotation averaging.
    err=sum(ket_errors)
    EA=F(data['A']['delta_energy']);EB=F(data['B']['delta_energy'])
    # H-H0 consists of the positive A and B self-energies R plus V.
    # Bounds on each self-energy: 12 alpha * 6*7 and 12 beta * 2*3.
    alpha=F(3,176)
    norms=[12*alpha*42,12*6/(1024*alpha)]
    scal=EA+EB-shift
    kerr=sum(2*R*u for R,u in zip(norms,ket_errors))
    k=max(F(0),scal-d-kerr)
    if k<=0: raise ValueError('positive compression is unavailable')
    # The transfer V sends the product of two exact singlets to spin 1
    # in both layers, orthogonal to the two layer-only fluctuation vectors.
    # For Vq compare vector norms directly after twirling; ||V|| <= 15.
    vnorm=sqrt_upper(F(moments['V2_twirled']))+15*err
    variance_hi=vnorm**2
    for label,R,u in zip('AB',norms,ket_errors):
        # Center each scalar self-energy at its trial mean. Its fluctuation
        # on the true state is at most the trial fluctuation plus R ||error||.
        variance_hi+=(sqrt_upper(F(data[label]['delta_variance']))+R*u)**2
    # For K=(D-d)>=0, Cauchy-Schwarz in the K seminorm gives
    # K >= K|g><g|K/<g|K|g>. Decompose its right-hand side along g and its
    # orthogonal complement. The Schur comparison at trial energy z is
    # e0+d-z + k^2/(k+variance_hi/(e1+d-z)) >= 0.
    low=e0+d;high=e1+d
    for _ in range(55):
        z=(low+high)/2;gap=e1+d-z
        schur=e0+d-z+k*k/(k+variance_hi/gap)
        if schur>=0: low=z
        else: high=z
    lower=F((low.numerator*10**11)//low.denominator,10**11)
    record=dict(model=moments['model'],conditions=moments['conditions'],shape=[3,4],
                scope='global-ground-energy',units='total/J_ref',lower=str(lower),
                count=sha(count),moments=sha(moment_path),remainder=sha(source/'interlayer-pairs/receipt.json'),
                reference_lower=str(e0),reference_second_lower=str(e1),positive_shift=str(d),
                ground_compression_lower=str(k),excited_coupling_squared_upper=str(variance_hi),
                layer_ground_intervals=[[str(a),str(b)] for a,b,c in intervals],
                layer_vector_errors=list(map(str,ket_errors)))
    if build: save(folder/'construction.json',record)
    else:
        if record!=json.loads((folder/'construction.json').read_bytes()): raise ValueError('Schur replay failed')
        save(folder/'receipt.json',record)
    print('coupled lower',float(lower),'ref',float(e0),'ref second',float(e1),
          'compression',float(k),'fluctuation',float(variance_hi),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('operation',choices=('moments','coupled'));p.add_argument('mode',choices=('build','verify'))
    p.add_argument('folder',type=Path);p.add_argument('source',type=Path)
    p.add_argument('--count',type=Path);p.add_argument('--moments',type=Path)
    a=p.parse_args()
    if a.operation=='moments': layer_moments(a.folder,a.source,a.mode=='build')
    elif a.count and a.moments: coupled(a.folder,a.source,a.count,a.moments,a.mode=='build')
    else: p.error('coupled calculation requires count and moments')
