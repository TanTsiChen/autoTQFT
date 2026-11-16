"""Exact physical ceiling on the single-weight Fourier-square reference energy."""
import argparse
from collections import Counter
from fractions import Fraction as F
import json
from pathlib import Path
import numpy as np
from scipy.sparse.linalg import eigsh

from bilayer import ROOT,clean,matrix
from certificate import save,sha
from full_layer_trial import orbit,integer_action,numeric
from rectangular_tori import layer_split,lower_supports,remap,instance,integer_trial,rayleigh
from whole_layer_upper import product_quotient


def verify(folder,build):
    alpha=F(3,176)
    if build:
        folder.mkdir(exist_ok=False);save(folder/'model.json',instance(3))
    if json.loads((folder/'model.json').read_bytes())!=instance(3):
        raise ValueError('different physical model')
    _,terms,constant,_=layer_split(3,alpha,'3x3')
    A=Counter()
    for s in lower_supports(3,'3x3'):
        A.update(remap(terms[0],s))
    total=constant;result={}
    for side,d,term in zip(('A','B'),(4,2),(clean(A),terms[1])):
        basis=orbit(d)
        parts,den,w=integer_action(d,term,basis,(0,0))
        path=folder/f'{side}.npy'
        if build:
            hh=numeric(parts,den,w)
            e,v=eigsh(hh,k=1,v0=np.random.default_rng(3114).normal(size=len(w)),
                       which='SA',tol=8e-13)
            v=v[:,0]/np.sqrt(w)
            v*=2**29/np.max(abs(v))
            np.save(path,np.rint(np.column_stack((v.real,v.imag))).astype(np.int32))
        q=np.load(path,allow_pickle=False)
        if q.dtype!=np.int32 or q.shape!=(len(w),2): raise ValueError('invalid trial')
        energy,n=product_quotient(parts,den,w,q)
        total+=energy
        result[side]=dict(state=sha(path),energy=str(energy),norm=str(n))
    receipt=dict(model=sha(folder/'model.json'),conditions=sha(ROOT/'input/physical_conditions.json'),
        alpha=str(alpha),shape=[3,4],units='total/J_ref',scope='reference-operator-ground-energy',
        constant=str(constant),layers=result,reference_upper=str(total))
    if build: save(folder/'construction.json',receipt)
    else:
        if receipt!=json.loads((folder/'construction.json').read_bytes()):
            raise ValueError('reference ceiling replay failed')
        save(folder/'receipt.json',receipt)
    print('reference ceiling',float(total),flush=True)


def separated_ceiling(folder,reference,build):
    """Three equal twirled column states bound the minimum of D from above."""
    r=json.loads((reference/'receipt.json').read_bytes())
    if build:
        folder.mkdir(exist_ok=False);save(folder/'model.json',instance(3))
    if (json.loads((folder/'model.json').read_bytes())!=instance(3) or r['model']!=sha(folder/'model.json') or
        r['conditions']!=sha(ROOT/'input/physical_conditions.json') or r['shape']!=[3,4] or
        r['scope']!='reference-operator-ground-energy' or r['alpha']!='3/176'):
        raise ValueError('wrong reference ceiling')
    alpha=F(r['alpha']);terms=Counter();shift=F(0)
    for y in range(4):
        yy=(y+1)%4
        for d,g,s in ((0,alpha,F(3,2)),(1,1/(1024*alpha),F(1,2))):
            terms[tuple(sorted((2*y+d,2*yy+d)))]+=2*g
            shift+=2*g*s*(s+1)
        for i in (y,yy):
            for j in (y,yy):
                terms[tuple(sorted((2*i,2*j+1)))]+=F(1,16)
    act=matrix((4,2)*4,terms)
    path=folder/'column.npy'
    if build: np.save(path,integer_trial(act))
    # Each plaquette is the union of two vertical adjacent-site segments.
    # Different columns are independent SU(2) twirls, so their cross terms vanish.
    d_upper=6*(shift+rayleigh(act,np.load(path,allow_pickle=False)))
    cap=F(r['reference_upper'])+d_upper
    res=dict(model=r['model'],conditions=r['conditions'],shape=[3,4],units='total/J_ref',
             scope='separately-minimized-reference-and-remainder',alpha=r['alpha'],
             vector=sha(path),reference_upper=r['reference_upper'],reference_receipt=sha(reference/'receipt.json'),
             remainder_upper=str(d_upper),ceiling=str(cap))
    if build: save(folder/'construction.json',res)
    else:
        if res!=json.loads((folder/'construction.json').read_bytes()): raise ValueError('separate ceiling replay mismatch')
        save(folder/'receipt.json',res)
    print('remainder ceiling',float(d_upper),'separately minimized ceiling',float(cap),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=('build','verify'));p.add_argument('folder',type=Path)
    p.add_argument('--separated',type=Path)
    a=p.parse_args()
    if a.separated: separated_ceiling(a.folder,a.separated,a.mode=='build')
    else: verify(a.folder,a.mode=='build')
