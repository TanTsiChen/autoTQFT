"""Kelley cuts for lower-bound proposals. Only the exact Gram replay certifies an energy."""
import argparse
from fractions import Fraction as F
import json
from pathlib import Path
import time
import numpy as np
from scipy.optimize import linprog
from scipy.sparse.linalg import eigsh
from bilayer import matrix
from overlap import row_chiralities, shape


def optimize(folder,seed,iterations=70):
    folder.mkdir(exist_ok=False,parents=True)
    t0=time.monotonic()
    # The block solver applies exactly the same linear map to each affine direction.
    # The initial numeric support fraction controls proposals only.
    n=8+len(row_chiralities())
    zero=[F(0)]*n
    base=[matrix(d,t) for d,t,_ in shape(zero)[0]]
    hs=[q.numeric() for q in base]
    ops=[[h] for h in hs]
    for k in range(n):
        pars=zero.copy();pars[k]=F(1)
        for j,(dims,t,_) in enumerate(shape(pars)[0]):
            if k>=8 and j<2:
                ops[j].append(None)
            else:
                q=matrix(dims,t).numeric()-hs[j];q.eliminate_zeros()
                ops[j].append(q if q.nnz else None)
    rng=np.random.default_rng(11137)
    initial=[rng.normal(size=h.shape[0])+1j*rng.normal(size=h.shape[0]) for h in hs]
    records=[];best=-np.inf
    seed=np.array(seed)
    # Chiralities are extensive row operators; reparametrise to condition the LP.
    units=np.r_[np.ones(8),np.array([.05,.05,.05,.05,.009,.05,.05,.03])]
    radius=np.r_[np.full(8,.09),np.full(n-8,.3)]
    bestx=seed.copy();x=seed.copy()
    for it in range(iterations):
        line=np.zeros(n+1);value=0.
        for j,mult in enumerate((1,1,9)):
            h=ops[j][0].copy()
            for u,q in zip(x,ops[j][1:]):
                if q is not None and u: h+=u*q
            # A deterministic random complex start spans every momentum and spin in weight M.
            e,v=eigsh(h,k=1,which='SA',v0=initial[j],tol=5e-9)
            v=v[:,0]
            value+=mult*e[0]
            line+=mult*np.array([0 if q is None else np.vdot(v,q @ v).real for q in ops[j]])
        records.append(line)
        if value>best:
            best=value;bestx=x.copy()
            tmp=folder/'best.tmp'
            tmp.write_text(json.dumps(dict(value=float(best),weights=bestx.tolist(),iteration=it),indent=2))
            tmp.replace(folder/'best.json')
        print(it,'candidate',value,'best',best,flush=True)
        rows=np.array(records)
        # z is a dimensionless displacement around the best current numerical point.
        b=rows[:,0]+rows[:,1:] @ bestx
        master=linprog([0.]*n+[-1.],A_ub=np.c_[-rows[:,1:]*units,np.ones(len(rows))],
                       b_ub=b,bounds=[(-r,r) for r in radius]+[(None,None)],method='highs')
        if not master.success: raise ValueError(master.message)
        z=master.x[:n]
        if master.x[-1]-best<.0007 and it>40:break
        if it<25:
            x=bestx+units*z*(.35 if it%3 else .8)
        else:
            x=bestx+units*z*(.7 if it%5 else 1.)
        if it in (22,52):
            radius*=.65
    print('retained',best,bestx.tolist(),'seconds',time.monotonic()-t0,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('folder',type=Path);p.add_argument('seed',type=Path)
    p.add_argument('--iterations',type=int,default=80);a=p.parse_args()
    seed=[float(F(s)) for s in a.seed.read_text().strip().split(',')]+[0.]*8
    optimize(a.folder,seed,a.iterations)
