"""Lower bound for the positive interlayer remainder on the 3x4 Fibonacci torus."""
import argparse
from collections import Counter
from fractions import Fraction as F
from itertools import combinations_with_replacement,product
import json
from pathlib import Path
import numpy as np
from scipy.linalg import eigh
from bilayer import ROOT,matrix
from certificate import sha,save
from rectangular_tori import instance
from strip_index import polar_audit
from four_row_bound import downward


def dimension_pairs():
    # Three independent SU(2) spins, coupling their first two before the third.
    def triple(twice_s):
        return sorted({j+1 for two in range(0,2*twice_s+1,2)
                       for j in range(abs(two-twice_s),two+twice_s+1,2)})
    return list(product(triple(3),triple(1)))


def local_action(left,right,alpha):
    dims=(4,2,*left,*right); terms=Counter();offset=F(0)
    beta=1/(1024*alpha)
    for a,b in ((2,3),(4,5)):
        for i,j,g in ((0,a,alpha),(1,b,beta)):
            terms[i,j]+=2*g
            offset+=g*sum(F(dims[k]**2-1,4) for k in (i,j))
        for i,j in product((0,a),(1,b)):
            terms[tuple(sorted((i,j)))]+=F(1,16)
    return matrix(dims,terms),offset


def geometry():
    plaquettes=[]
    for y in range(4):
        for x in range(3):
            plaquettes.append({(x+i)%3+3*((y+j)%4) for i,j in product((0,1),repeat=2)})
    count=Counter()
    for i,p in enumerate(plaquettes):
        j=(i%3+1)%3+3*((i//3+1)%4)
        if len(p&plaquettes[j])!=1: raise ValueError('plaquettes must share exactly one rung')
        count.update((i,j))
    if count!=dict.fromkeys(range(12),2): raise ValueError('wrong plaquette multiplicities')
    return F(len(plaquettes),2)


def run(folder,build,reference_path):
    if build:
        folder.mkdir(exist_ok=False);save(folder/'model.json',instance(3))
    reference=json.loads(reference_path.read_bytes())
    if (json.loads((folder/'model.json').read_bytes())!=instance(3) or reference['model']!=sha(folder/'model.json')
         or reference['conditions']!=sha(ROOT/'input/physical_conditions.json') or reference['shape']!=[3,4]
         or reference['scope']!='global-ground-energy' or reference['units' if 'units' in reference else 'energy']!='total/J_ref'
         or reference['alpha']!='3/176'):
        raise ValueError('incorrect independent reference bound')
    coefficient=geometry();alpha=F(3,176)
    witness={} if build else json.loads((folder/'witness.json').read_bytes())
    sectors={};bounds=[]
    for count,(left,right) in enumerate(combinations_with_replacement(dimension_pairs(),2),1):
        tag='-'.join(map(str,(*left,*right)));path=folder/f'frame-{tag}.npz'
        act,offset=local_action(left,right,alpha)
        if act.ki.nnz: raise ValueError('two-plaquette operator must be real')
        h=act.numeric().real.tocsr()
        if build:
            energies,frame=eigh(h.toarray(order='F'),driver='evd',check_finite=False,overwrite_a=True)
            np.savez(path,energy=energies,frame=frame);witness[tag]=sha(path)
        if sha(path)!=witness[tag]: raise ValueError('changed pair spectral frame')
        with np.load(path,allow_pickle=False) as data:
            e=data['energy'];v=data['frame']
        n=h.shape[0]
        if (e.shape!=(n,) or v.shape!=(n,n) or not np.all(np.isfinite(e))
            or not np.all(np.isfinite(v)) or np.any(np.diff(e)<0)):
            raise ValueError('incomplete pair spectral frame')
        _,err=polar_audit(h,e,v)
        # Each physical sparse entry involves a single exact integer and a
        # positive square root of its diagonal metric ratio; the absolute
        # row sum bounds assembly in spectral norm for the Hermitian operator.
        err+=128*2**-53*max(np.asarray(abs(h).sum(axis=1)).ravel())+1e-10
        lo=downward(float(e[0])-err)+offset
        sectors[tag]=dict(dimension=n,lower=str(lo),scale=act.scale,offset=str(offset))
        bounds.append(lo)
        if count%10==0:
            print('verified two-plaquette sectors',count,flush=True)
    if set(witness)!=set(sectors): raise ValueError('wrong pair sector set')
    pair=min(bounds)
    lower=F(reference['lower'])+coefficient*pair
    receipt=dict(model=sha(folder/'model.json'),conditions=reference['conditions'],shape=[3,4],
                 scope='global-ground-energy',units='total/J_ref',alpha=str(alpha),
                 reference=sha(reference_path),reference_lower=reference['lower'],pair_lower=str(pair),
                 global_remainder=str(coefficient*pair),sectors=sectors,lower=str(lower))
    if build:
        save(folder/'witness.json',witness);save(folder/'construction.json',receipt)
    else:
        if json.loads((folder/'construction.json').read_bytes())!=receipt: raise ValueError('pair replay mismatch')
        save(folder/'receipt.json',receipt)
    print('pair',float(pair),'global correction',float(coefficient*pair),'lower',float(lower),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=('build','verify'));p.add_argument('folder',type=Path);p.add_argument('reference',type=Path)
    a=p.parse_args();run(a.folder,a.mode=='build',a.reference)
