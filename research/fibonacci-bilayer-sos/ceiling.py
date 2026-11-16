"""Dual upper certificate on the entire five-weight strip SOS relaxation.

Each row is the affine Rayleigh energy of a product of three independent
component trial states, here stored as Gaussian integers in the integral basis.
A positive combination with zero slope bounds the relaxation for all weights.
"""
import argparse
from fractions import Fraction as F
import json
from pathlib import Path
import time
import numpy as np
from scipy.optimize import linprog
from scipy.sparse.linalg import eigsh
from bilayer import matrix
from certificate import save,sha
from redistribute import partition

def prepare(family):
    count=5 if family=='strip-layers' else 8
    from rotated import split
    h=[]
    for j in range(count+1):
        x=[F(0)]*count
        if j: x[j-1]=F(1)
        parts,_=partition(x,3) if family=='strip-layers' else split(x)
        h.append([matrix(d,t) for d,t,n in parts])
    return h

def rq(act,coord):
    x,y=coord.T.astype(np.int64)
    # Integer matvecs use signed int64 only after an explicit per-row bound.
    size=max(1,int(np.abs(coord).max()))
    s=int(max((abs(act.kr)+abs(act.ki)).sum(axis=1).A.ravel()))
    if s*size>=2**63 or size*size*int(max(act.norm))*2>=2**63:
        raise ValueError('coordinate exceeds finite integer action bounds')
    hx=act.kr @ x-act.ki @ y
    hy=act.ki @ x+act.kr @ y
    denom=sum(map(int,(x*x+y*y)*act.norm))
    # Final reductions are arbitrary-precision Python integers.
    num=sum(int(n)*(int(a)*int(u)+int(b)*int(v))
            for n,a,b,u,v in zip(act.norm,x,y,hx,hy))
    return F(num,int(act.scale)*denom)

def coefficients(acts, trial):
    values=[]
    for row in acts:
        values.append(sum(n*rq(a,coord) for n,a,coord in zip((1,1,9),row,trial)))
    return [values[0],*(v-values[0] for v in values[1:])]

def combine(rows):
    # Exactly solve [one; five slopes] weights = [one; zero].
    n=len(rows)
    if not rows or n!=len(rows[0]): raise ValueError('incomplete basic solution')
    mat=[[F(1)]*n+[F(1)]]+[[r[j] for r in rows]+[F(0)] for j in range(1,n)]
    for col in range(n):
        pivot=next((i for i in range(col,n) if mat[i][col]),None)
        if pivot is None: raise ValueError('dependent affine cuts')
        mat[pivot],mat[col]=mat[col],mat[pivot]
        v=mat[col][col]
        mat[col]=[w/v for w in mat[col]]
        for i in range(n):
            if i==col: continue
            t=mat[i][col];mat[i]=[a-t*b for a,b in zip(mat[i],mat[col])]
    weights=[x[-1] for x in mat]
    if min(weights)<0 or sum(weights)!=1 or any(sum(q*r[j] for q,r in zip(weights,rows)) for j in range(1,n)):
        raise ValueError('the exact mixture fails to cancel every slope')
    return weights,sum(q*r[0] for q,r in zip(weights,rows))

def integer_state(a,v):
    z=v/np.sqrt(a.norm)  # physical coordinates -> integral basis
    s=1e6/np.max(np.abs(z))
    return np.rint(np.stack((z.real,z.imag),axis=1)*s).astype(np.int32)

def build(folder,family,seed,ceiling_tolerance=.045):
    start=time.monotonic();folder.mkdir(parents=True,exist_ok=False)
    nvar=len(seed)
    acts=prepare(family)
    hs=[[a.numeric() for a in row] for row in acts]
    deltas=[[hs[j][p]-hs[0][p] for p in range(3)] for j in range(1,nvar+1)]
    states=[];numeric_rows=[];points=[];best=-np.inf
    x=seed.copy();c0=np.array([0.]*nvar+[-1.])
    rng=np.random.default_rng(155)
    v0=[rng.normal(size=h.shape[0]) for h in hs[0]]
    best_point=None
    for it in range(98):
        trial=[];row=np.zeros(nvar+1);current=0.
        for p,(base,n) in enumerate(zip(hs[0],(1,1,9))):
            h=base+sum(x[j]*deltas[j][p] for j in range(nvar) if deltas[j][p].nnz)
            e,v=eigsh(h,k=1,which='SA',v0=v0[p],tol=1e-9)
            v=v[:,0];current+=n*e[0]
            coord=integer_state(acts[0][p],v);trial.append(coord)
            v=(coord[:,0]+1j*coord[:,1])*np.sqrt(acts[0][p].norm);v/=np.linalg.norm(v)
            row+=n*np.array([np.vdot(v,m @ v).real for m in [base,*(ds[p] for ds in deltas)]])
        if current>best:
            best_point=x.copy()
        best=max(best,current)
        numeric_rows.append(row);points.append(x.tolist());states.append(trial)
        ary=np.array(numeric_rows)
        # This bounded primal only proposes the next weights. Final acceptance always
        # requires an exactly feasible dual for the unbounded family.
        lp=linprog(c0,A_ub=np.c_[-ary[:,1:],np.ones(len(ary))],b_ub=ary[:,0],
                   bounds=[(v-.07,v+.07) for v in seed]+[(None,None)],method='highs')
        if not lp.success: raise ValueError(lp.message)
        dual=linprog(ary[:,0],A_eq=np.vstack([np.ones(len(ary)),ary[:,1:].T]),
                     b_eq=[1]+[0]*nvar,method='highs')
        print(it,'value',current,'best',best,'master',lp.x[-1],'dual',dual.fun if dual.success else None,flush=True)
        if dual.success and (dual.fun-best<ceiling_tolerance or it==97):
            keep=np.flatnonzero(dual.x>1e-9)
            if len(keep)==nvar+1:
                rows=[coefficients(acts,states[j]) for j in keep]
                try:
                    weights,ub=combine(rows)
                except ValueError:
                    pass
                else:
                    out=[]
                    for j,r,q in zip(keep,rows,weights):
                        name=f'cut-{j:02d}.npz'
                        np.savez_compressed(folder/name,**dict(zip(('A','B','T'),states[j])))
                        out.append(dict(file=name,sha256=sha(folder/name),weight=str(q),
                                        affine=[str(y) for y in r],point=points[j]))
                    save(folder/'ceiling.json',dict(ceiling=str(ub),decimal=float(ub),cuts=out,family=family,
                         model=sha(Path(__file__).resolve().parent/'input/model.json'),
                         seconds=time.monotonic()-start,best_proposal=best,best_point=best_point.tolist()))
                    print('EXACT CEILING',float(ub),flush=True)
                    return
        x=lp.x[:nvar]
        if not dual.success and it>=12 and it%3!=0:
            # Independent, bounded moment witnesses already dominate F(g) globally.
            # Extreme support directions supply missing dual slopes from outside
            # the local search box without using a physical reference energy.
            q=linprog(np.r_[np.zeros(nvar),-1.],
                      A_ub=np.c_[-ary[:,1:],np.ones(len(ary))],b_ub=np.zeros(len(ary)),
                      bounds=[(-1.,1.)]*nvar+[(None,None)],method='highs')
            if q.success and q.x[-1]>1e-7:
                x=seed+0.8*q.x[:nvar]
    raise ValueError('no sufficient exact relaxation ceiling found')

def replay(folder):
    from bilayer import MODEL_SHA
    data=json.loads((folder/'ceiling.json').read_bytes())
    if data['model']!=MODEL_SHA: raise ValueError('wrong model')
    acts=prepare(data.get('family','strip-layers'));rows=[]
    for cut in data['cuts']:
        file=folder/cut['file']
        if sha(file)!=cut['sha256']: raise ValueError('wrong cut binding')
        with np.load(file,allow_pickle=False) as src:
            cs=[src[k] for k in ('A','B','T')]
        for a,c in zip(acts[0],cs):
            if c.dtype!=np.int32 or c.shape!=(len(a.norm),2):
                raise ValueError('invalid trial-state coordinates')
        r=coefficients(acts,cs);rows.append(r)
        if r!=list(map(F,cut['affine'])): raise ValueError('incorrect affine coefficients')
    weights,ub=combine(rows)
    if weights!=[F(c['weight']) for c in data['cuts']] or F(data['ceiling'])!=ub:
        raise ValueError('incorrect dual certificate')
    print('REPLAYED RELAXATION CEILING',float(ub),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['build','verify']);p.add_argument('folder',type=Path)
    p.add_argument('--family',choices=['strip-layers','rotation-strips'],default='strip-layers')
    p.add_argument('--ceiling-tolerance',type=float,default=.045)
    p.add_argument('--seed',type=lambda s:np.array([float(x) for x in s.split(',')]))
    a=p.parse_args()
    if a.action=='build':
        if a.seed is None or len(a.seed)!=(5 if a.family=='strip-layers' else 8):
            p.error('supply one starting weight per free direction')
        build(a.folder,a.family,a.seed,a.ceiling_tolerance)
    else:
        replay(a.folder)
