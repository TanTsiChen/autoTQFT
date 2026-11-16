"""Identify low SU(2) multiplets by certified Ritz residuals on the complete A layer."""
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
from rectangular_tori import instance,layer_split,lower_supports,remap
from strip_index import orthogonal
from four_row_bound import downward


def ritz_count(folder,source,cert,base,build):
    spec=json.loads(cert.read_bytes());ref=json.loads(base.read_bytes())
    if build:folder.mkdir(exist_ok=False);save(folder/'model.json',instance(3))
    if (json.loads((folder/'model.json').read_bytes())!=instance(3) or spec['model']!=sha(folder/'model.json')
        or spec['conditions']!=sha(ROOT/'input/physical_conditions.json') or ref['source']!=spec['source']
        or ref['model']!=spec['model'] or spec['alpha']!='3/176' or ref['alpha']!=spec['alpha']):
        raise ValueError('different reference layer')
    _,z,_,_=layer_split(3,F(3,176),'3x3');terms=Counter()
    for support in lower_supports(3,'3x3'):terms.update(remap(z[0],support))
    basis=orbit(4);floors=spec['block_lowers'];witnesses={}
    # pi rotations pair k with -k. Each currently used complex sector is
    # audited individually so the result does not rely on any reflection symmetry.
    for tag in sorted(floors):
        k=tuple(map(int,tag));p,den,w=integer_action(4,clean(terms),basis,k)
        h,ha=orthogonal(p,den,w);del p
        out=folder/f'ritz-{tag}.npz'
        if build:
            v,x=eigsh(h,k=4,v0=np.random.default_rng(420+int(tag)).normal(size=len(w)),which='SA',tol=3e-12,ncv=32)
            perm=np.argsort(v);np.savez(out,values=v[perm],frame=x[:,perm])
        with np.load(out,allow_pickle=False) as zq:
            vals=zq['values'];vec=zq['frame']
        if (vals.shape!=(4,) or vec.shape!=(len(w),4) or not np.all(np.isfinite(vec))
            or not np.all(np.isfinite(vals)) or np.any(np.diff(vals)<=0)):raise ValueError('invalid Ritz data')
        # A layer of twelve spin-3/2 sites has sum_i S_i^2 = 45 I.
        p,den,jw=integer_action(4,{s:F(2) for s in combinations(range(12),2)},basis,k)
        j,ja=orthogonal(p,den,jw);del p
        if not np.array_equal(w,jw):raise ValueError('different spin and energy metrics')
        eiginfo=[]
        for val,x in zip(vals,vec.T):
            x=x/np.linalg.norm(x)
            s2=np.vdot(x,j @ x).real+45
            spin=int(np.rint((np.sqrt(max(0,4*s2+1))-1)/2));target=spin*(spin+1)
            if not 0<=spin<=18:raise ValueError('outside spin range')
            gap=min(abs(target-s*(s+1)) for s in range(19) if s!=spin)
            leak=(np.linalg.norm(j @ x+(45-target)*x)+ja+2e-8)/gap
            res=np.linalg.norm(h @ x-val*x)+ha+2e-8
            if leak>.001 or res>.001:continue
            # On projecting onto this exact Casimir eigenspace the residual
            # can only decrease, and the projected norm is at least 1-leak.
            er=res/(1-leak)+1e-9
            left=downward(val-er);right=-downward(-val-er)
            eiginfo.append((spin,left,right))
        for s in range(19):
            ints=sorted((a,b) for ss,a,b in eiginfo if ss==s);fs=list(map(F,floors[tag][str(s)]))
            if any(b>=c for (_,b),(c,_) in zip(ints,ints[1:])):raise ValueError('overlapping Ritz enclosures')
            for n in range(1,len(ints)+1):
                # n disjoint enclosed levels lie below a lower bound on
                # lambda_(n+1), so together they exhaust the lowest n levels.
                if ints[n-1][1]<fs[n]:
                    for i in range(n):fs[i]=max(fs[i],ints[i][0])
            floors[tag][str(s)]=list(map(str,fs))
        witnesses[tag]=dict(state=sha(out),intervals=[[s,str(a),str(b)] for s,a,b in eiginfo])
        print('A Ritz inclusion',tag,[(s,round(float(a),6)) for s,a,b in eiginfo],flush=True)
    rec=dict(model=spec['model'],conditions=spec['conditions'],alpha=spec['alpha'],shape=[3,4],
             source=spec['source'],spin_deficit=sha(cert),base=sha(base),block_lowers=floors,states=witnesses)
    if build:save(folder/'construction.json',rec)
    else:
        if json.loads((folder/'construction.json').read_bytes())!=rec:raise ValueError('Ritz intervals changed')
        save(folder/'receipt.json',rec)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=('build','verify'))
    for f in ('folder','source','spin_count','base'):p.add_argument(f,type=Path)
    a=p.parse_args();ritz_count(a.folder,a.source,a.spin_count,a.base,a.mode=='build')
