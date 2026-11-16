"""Construct a few lowest Ritz vectors directly in a selected whole-layer spin irrep."""
import argparse
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
import json
from pathlib import Path
import numpy as np
from scipy.sparse.linalg import eigsh
from bilayer import ROOT,clean
from certificate import save,sha
from full_layer_trial import orbit,integer_action
from four_row_bound import downward
from rectangular_tori import instance,layer_split,lower_supports,remap
from strip_index import orthogonal


def run(folder,old,build,threshold_cert=None,seed=None):
    if build:folder.mkdir(exist_ok=False);save(folder/'model.json',instance(3))
    base=json.loads(old.read_bytes())
    if (json.loads((folder/'model.json').read_bytes())!=instance(3) or base['model']!=sha(folder/'model.json')
        or base['conditions']!=sha(ROOT/'input/physical_conditions.json') or base['alpha']!='3/176'):
        raise ValueError('different A spin frame')
    _,z,_,_=layer_split(3,F(3,176),'3x3');hh=Counter()
    for s in lower_supports(3,'3x3'):hh.update(remap(z[0],s))
    basis=orbit(4);p,d,w=integer_action(4,clean(hh),basis,(0,0));h,eh=orthogonal(p,d,w);del p
    p,d,_=integer_action(4,{q:F(2) for q in combinations(range(12),2)},basis,(0,0))
    j2,ej=orthogonal(p,d,w);del p
    file=folder/'triplets-00.npz';n=h.shape[0]
    if build:
        # Extract a low band of the unpenalized Hamiltonian. Each chosen
        # column is identified by its own full Casimir residual below.
        if seed:
            rec=json.loads((seed/'receipt.json').read_bytes())
            if rec['parent']!=sha(old) or rec['ritz']!=sha(seed/file.name):raise ValueError('wrong Ritz seed')
            import shutil
            shutil.copyfile(seed/file.name,file)
        else:
            e,v=eigsh(h,k=22,which='SA',v0=np.random.default_rng(417).normal(size=n),tol=2e-10,ncv=64)
            perm=np.argsort(e);e=e[perm];v=v[:,perm]
            select=[i for i in range(len(e)) if np.linalg.norm(j2 @ v[:,i]+43*v[:,i])<.001]
            if len(select)<3:raise ValueError('too few spin-one vectors in the low band')
            select=select[:3];np.savez(file,values=e[select],frame=v[:,select])
    with np.load(file,allow_pickle=False) as dat:e=dat['values'];vec=dat['frame']
    fits=[]
    for val,x in zip(e,vec.T):
        v=x/np.linalg.norm(x);val=np.vdot(v,h @ v).real
        leak=(np.linalg.norm(j2 @ v+43*v)+ej+2e-8)/2
        res=(np.linalg.norm(h @ v-val*v)+eh+2e-8)/max(1e-12,1-leak)
        if leak>.001 or res>.001:raise ValueError('spin-selective Ritz residual unresolved')
        fits.append((downward(val-res-1e-9),-downward(-val-res-1e-9)))
    fs=list(map(F,base['block_lowers']['00']['1']))
    if threshold_cert:
        deep=json.loads(threshold_cert.read_bytes())
        if deep['source']!=base['source'] or deep['model']!=base['model'] or deep['alpha']!=base['alpha']:
            raise ValueError('different focused deficit')
        fs=[max(a,F(b)) for a,b in zip(fs,deep['block_lowers']['00']['1'])]
    for n in range(1,len(fits)+1):
        if any(b>=c for (_,b),(c,_) in zip(fits[:n],fits[1:n])):raise ValueError('overlapping Ritz intervals')
        if fits[n-1][1]<fs[n]:
            for j in range(n):fs[j]=max(fs[j],fits[j][0])
    rec=dict(model=base['model'],conditions=base['conditions'],shape=[3,4],alpha='3/176',source=base['source'],
             parent=sha(old),ritz=sha(file),levels=list(map(str,fs)),intervals=[[str(a),str(b)] for a,b in fits])
    if threshold_cert:rec['focused_count']=sha(threshold_cert)
    print('A(00) certified S=1 lower levels',list(map(float,fs[:3])),'inclusions',
          [float(a) for a,b in fits],flush=True)
    if build:save(folder/'construction.json',rec)
    else:
        if rec!=json.loads((folder/'construction.json').read_bytes()):raise ValueError('spin-targeted replay failed')
        save(folder/'receipt.json',rec)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=('build','verify'))
    p.add_argument('folder',type=Path);p.add_argument('old',type=Path);p.add_argument('--focused',type=Path)
    p.add_argument('--seed',type=Path);a=p.parse_args();run(a.folder,a.old,a.mode=='build',a.focused,a.seed)
