"""Certified low corrected A-layer energies in the two self-conjugate momenta."""
import argparse
from collections import Counter
from fractions import Fraction as F
import json
from pathlib import Path
import numpy as np
from scipy.sparse.linalg import eigsh
from bilayer import ROOT,clean
from certificate import sha,save
from full_layer_trial import orbit,integer_action,numeric
from rectangular_tori import instance,layer_split,remap,lower_supports
from low_product_lift import variance_from_action


def run(folder,count,build):
    spec=json.loads(count.read_bytes())
    if build:
        folder.mkdir(exist_ok=False);save(folder/'model.json',instance(3))
    if (json.loads((folder/'model.json').read_bytes())!=instance(3) or spec['model']!=sha(folder/'model.json')
        or spec['conditions']!=sha(ROOT/'input/physical_conditions.json') or spec['alpha']!='3/176'):
        raise ValueError('different reference spectrum')
    prev={k:list(map(F,v)) for k,v in spec['block_lowers'].items()}
    _,parts,shift,_=layer_split(3,F(spec['alpha']),'3x3');a=Counter()
    for s in lower_supports(3,'3x3'): a.update(remap(parts[0],s))
    basis=orbit(4);results={}
    for tag in ('00','02'):
        h,den,w=integer_action(4,clean(a),basis,tuple(map(int,tag)))
        if h[1].nnz or h[3].nnz: raise ValueError('expected a real character')
        path=folder/f'A-{tag}.npy'
        if build:
            hh=numeric(h,den,w)
            eig,v=eigsh(hh,k=2,v0=np.random.default_rng(915).normal(size=len(w)),which='SA',tol=1e-12)
            v=v[:,np.argsort(eig)]/np.sqrt(w[:,None])
            q=v*(2**29/np.max(abs(v),axis=0))
            np.save(path,np.rint(np.stack((q.real,q.imag),axis=-1)).astype(np.int32))
        qs=np.load(path,allow_pickle=False)
        if qs.shape!=(len(w),2,2) or qs.dtype!=np.int32: raise ValueError('wrong trial vectors')
        energies=[];variances=[]
        for j in range(2):
            e,v,_=variance_from_action(h,den,w,qs[:,j,:]);energies.append(e);variances.append(v)
        level1,level2=energies;v1,v2=variances
        if level1>=prev[tag][1]:raise ValueError('ground is not isolated')
        lo1=max(prev[tag][0],level1-v1/(prev[tag][1]-level1))
        # Kato--Temple between level 1 (at most its Ritz quotient) and level 3.
        # A residual interval proves existence in the open interval, which has
        # room for at most level 2 by the certified first and third bounds.
        a1=level1;b3=prev[tag][2]
        lo2=prev[tag][1]
        if a1<level2<b3 and v2<(level2-a1)*(b3-level2):
            lo2=max(lo2,level2-v2/(b3-level2))
        prev[tag][:2]=[lo1,lo2]
        results[tag]=dict(energy=list(map(str,energies)),variance=list(map(str,variances)),state=sha(path))
        print('certified first two A states',tag,float(lo1),float(lo2),flush=True)
    rec=dict(model=spec['model'],conditions=spec['conditions'],shape=[3,4],alpha=spec['alpha'],
             counts=sha(count),source=spec['source'],trials=results,
             block_lowers={k:list(map(str,v)) for k,v in prev.items()},
             central_eigenvalue_lowers=list(map(str,sorted(p for v in prev.values() for p in v)[:24])))
    if build:save(folder/'construction.json',rec)
    else:
        if json.loads((folder/'construction.json').read_bytes())!=rec:raise ValueError('sector moment replay failed')
        save(folder/'receipt.json',rec)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=('build','verify'));p.add_argument('folder',type=Path);p.add_argument('count',type=Path)
    a=p.parse_args();run(a.folder,a.count,a.mode=='build')
