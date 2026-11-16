"""Numerical dual search in layer-strip scalar directions. Acceptance uses the Gram verifier."""
import argparse
from fractions import Fraction as F
import json
from pathlib import Path
import time
import numpy as np
from scipy.optimize import linprog
from scipy.sparse.linalg import eigsh

from bilayer import matrix
from layer_marginal import multiplier_orbits,shape


def search(folder,seed,iterations):
    folder.mkdir(parents=True,exist_ok=False)
    begin=time.monotonic()
    n=len(seed)
    pars=list(map(F,seed))
    parts,_=shape(pars)
    base=[matrix(d,h).numeric() for d,h,_ in parts]
    delta=[[] for _ in base]
    # Parameterize only directions independent as exact operator coefficient maps.
    maps=[]
    zero,_=shape([F(0)]*n)
    for k in range(n):
        w=[F(0)]*n;w[k]=F(1)
        std,_=shape(w)
        coeff={(i,idx):v-z.get(idx,0) for i,((_,s,_),(_,z,_)) in enumerate(zip(std,zero))
               for idx in set(s)|set(z) if (v:=s.get(idx,0))!=z.get(idx,0)}
        maps.append(coeff)
    keys=sorted(set().union(*maps))
    pivots={};independent=[]
    for i,data in enumerate(maps):
        col=dict(data)
        for key in keys:
            if key not in col: continue
            v=col[key]
            if key not in pivots:
                pivots[key]={j:a/v for j,a in col.items()}
                independent.append(i)
                break
            for j,a in pivots[key].items():
                col[j]=col.get(j,0)-v*a
                if not col[j]: del col[j]
    for k in independent:
        for j,(d,_,_) in enumerate(parts):
            coeff={idx:v for (i,idx),v in maps[k].items() if i==j}
            delta[j].append(matrix(d,coeff).numeric() if coeff else None)
    rng=np.random.default_rng(513889)
    starts=[rng.normal(size=h.shape[0])+1j*rng.normal(size=h.shape[0]) for h in base]
    # Scale coordinates by a row-sum bound on the combined component changes.
    scale=np.array([1/max(1,sum(mult*float(np.max(np.asarray(abs(ds[k]).sum(axis=1))))
                                for mult,ds in zip((1,1,9),delta) if ds[k] is not None))
                    for k in range(len(independent))])
    k=len(independent); records=[];best=-np.inf
    x=np.zeros(k);bestx=x.copy()
    print('independent affine coordinates',independent,'of',n,flush=True)
    for it in range(iterations):
        val=0;gradient=np.zeros(k)
        for mult,h,ds,v0 in zip((1,1,9),base,delta,starts):
            op=h.copy()
            for u,d in zip(x*scale,ds):
                if d is not None and u: op+=u*d
            e,v=eigsh(op,k=1,which='SA',tol=1e-9,v0=v0)
            v=v[:,0];val+=mult*e[0]
            gradient+=mult*scale*np.array([np.vdot(v,d @ v).real if d is not None else 0 for d in ds])
        records.append(np.r_[val-gradient @ x,gradient])
        if val>best:
            best=float(val);bestx=x.copy()
            w=np.array(list(map(float,pars))); w[independent]+=x*scale
            (folder/'best.json').write_text(json.dumps(dict(value=best,weights=w.tolist(),iteration=it),indent=2)+'\n')
        if it%5==0:print(it,'proposal',val,'best',best,'elapsed',time.monotonic()-begin,flush=True)
        cuts=np.array(records)
        # Proximal bundle model, solved as a box-stabilized linear program.
        radius=1.0 if it<25 else .6 if it<70 else .35
        lin=linprog([0.]*k+[-1],A_ub=np.c_[-cuts[:,1:],np.ones(len(cuts))],
                    b_ub=cuts[:,0]+cuts[:,1:] @ bestx,bounds=[(-radius,radius)]*k+[(None,None)])
        if not lin.success: raise ValueError(lin.message)
        x=bestx+lin.x[:-1]*(.65 if it%5 else 1.)
    print('Finished',best,'elapsed',time.monotonic()-begin,flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('output',type=Path);p.add_argument('seed',type=Path);p.add_argument('--iterations',type=int,default=140)
    args=p.parse_args()
    seed=list(map(F,args.seed.read_text().strip().split(',')))
    if len(seed)==16: seed+=[F(0)]*(len(multiplier_orbits())-6)
    elif len(seed)==32: seed+=[F(0)]*6
    search(args.output,seed,args.iterations)
