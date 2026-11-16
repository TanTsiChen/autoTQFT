"""Upper certificate for the specified scalar-multiplier subspace, including quartics."""
import argparse
from fractions import Fraction as F
import json
from pathlib import Path
import time
import numpy as np
from scipy.optimize import linprog
from scipy.sparse.linalg import eigsh

from bilayer import MODEL_SHA,matrix
from certificate import sha,save
from ceiling import combine,integer_state,rq
from layer_marginal import shape,multiplier_orbits


def affine_actions():
    n=16+len(multiplier_orbits());zero=[F(0)]*n
    base,_=shape(zero);pivots={};indices=[];acts=[]
    for j in range(n):
        w=zero.copy();w[j]=F(1);basis,_=shape(w)
        col={(i,k):v for i,((_,s,_),(_,z,_)) in enumerate(zip(basis,base))
             for k in set(s)|set(z) if (v:=s.get(k,0)-z.get(k,0))}
        reduced=dict(col)
        for p in sorted(pivots):
            if p in reduced:
                v=reduced[p]
                for i,b in pivots[p].items():
                    reduced[i]=reduced.get(i,0)-v*b
                    if not reduced[i]:del reduced[i]
        if not reduced:continue
        pivot=min(reduced);pivots[pivot]={i:b/reduced[pivot] for i,b in reduced.items()}
        indices.append(j);terms=[{k:v for (ii,k),v in col.items() if ii==i} for i in range(3)]
        acts.append([matrix(d,t) if t else None for (d,_,_),t in zip(base,terms)])
    return indices,[[matrix(d,t) for d,t,_ in base],*acts]


def line(acts,st):
    return [sum(mult*rq(a,s) for a,s,mult in zip(row,st,(1,1,9)) if a is not None) for row in acts]


def build(folder,weights):
    folder.mkdir(parents=True,exist_ok=False);start=time.monotonic()
    indices,acts=affine_actions();n=len(indices)
    # Work in independent coordinates shifted at the given 38-weight certificate.
    raw=list(map(F,weights.read_text().strip().split(',')));parts,_=shape(raw)
    centers=[matrix(d,h).numeric() for d,h,_ in parts]
    ops=[[row[j].numeric() if row[j] else None for row in acts[1:]] for j in range(3)]
    norms=np.array([1/max(1,sum(mult*np.max(np.asarray(abs(qs[k]).sum(axis=1))) for mult,qs in zip((1,1,9),ops) if qs[k] is not None)) for k in range(n)])
    rng=np.random.default_rng(675);initial=[rng.normal(size=h.shape[0])+1j*rng.normal(size=h.shape[0]) for h in centers]
    x=np.zeros(n);rows=[];trials=[];best=-np.inf;anchor=x.copy()
    for it in range(230):
        en=0;g=np.zeros(n);st=[]
        for H,D,v0,act,mult in zip(centers,ops,initial,acts[0],(1,1,9)):
            q=H.copy()
            for u,dd in zip(x*norms,D):
                if dd is not None and u:q+=u*dd
            _,u=eigsh(q,k=1,which='SA',v0=v0,tol=8e-9);c=integer_state(act,u[:,0]);st.append(c)
            v=(c[:,0]+1j*c[:,1])*np.sqrt(act.norm);v/=np.linalg.norm(v)
            en+=mult*np.vdot(v,q @ v).real
            g+=mult*norms*np.array([0. if dd is None else np.vdot(v,dd @ v).real for dd in D])
        trials.append(st);rows.append(np.r_[en-g @ x,g])
        if en>best:best=en;anchor=x.copy()
        a=np.array(rows);A=a[:,1:];b=a[:,0]
        dual=linprog(b,A_eq=np.vstack((np.ones(len(rows)),A.T)),b_eq=np.r_[1.,np.zeros(n)],method='highs')
        if it%5==0:print('trial',it,'best',best,'upper',dual.fun if dual.success else None,flush=True)
        if dual.success and (dual.fun-best<.49 or it==229):
            ids=np.flatnonzero(dual.x>1e-11)
            if len(ids)==n+1:
                exact=[line(acts,trials[j]) for j in ids]
                try: w,upper=combine(exact)
                except ValueError:pass
                else:
                    rec=[]
                    for i,weight in zip(ids,w):
                        p=folder/f'trial-{i:03}.npz';np.savez_compressed(p,**dict(zip(('A','B','T'),trials[i])))
                        rec.append(dict(file=p.name,sha256=sha(p),weight=str(weight)))
                    save(folder/'ceiling.json',dict(schema='layer-scalar-slope-certificate-v1',model=MODEL_SHA,
                         coordinates=indices,cuts=rec,value=str(upper),decimal=float(upper),seconds=time.monotonic()-start))
                    print('EXACT SCALAR CEILING',float(upper),flush=True);return
        if dual.success:
            if it%3==0:
                x=-dual.eqlin.marginals[1:]
            else:
                local=linprog(np.r_[np.zeros(n),-1],A_ub=np.c_[-A,np.ones(len(rows))],
                    b_ub=b+A @ anchor,bounds=[(-2,2)]*n+[(None,None)],method='highs')
                x=anchor+local.x[:-1]
        else:
            sep=linprog(np.r_[np.zeros(n),-1],A_ub=np.c_[-A,np.ones(len(rows))],b_ub=np.zeros(len(rows)),
                        bounds=[(-1,1)]*n+[(None,None)],method='highs')
            if sep.success and sep.x[-1]>1e-10 and it>=n//2:
                x=anchor+(6 if it%4 else 25)*sep.x[:-1]
            else:
                lp=linprog(np.r_[np.zeros(n),-1],A_ub=np.c_[-A,np.ones(len(rows))],
                      b_ub=b+A @ anchor,bounds=[(-1,1)]*n+[(None,None)],method='highs')
                x=anchor+lp.x[:-1]
    raise RuntimeError('no balanced upper certificate within the trial budget')


def verify(folder):
    start=time.monotonic();rec=json.loads((folder/'ceiling.json').read_bytes())
    ix,acts=affine_actions()
    if rec['model']!=MODEL_SHA or rec['schema']!='layer-scalar-slope-certificate-v1' or rec['coordinates']!=ix or len(rec['cuts'])!=len(ix)+1:raise ValueError('wrong scalar scope')
    rows=[];weights=[]
    for cut in rec['cuts']:
        f=folder/cut['file']
        if f.parent!=folder or sha(f)!=cut['sha256']:raise ValueError('cut binding mismatch')
        with np.load(f,allow_pickle=False) as src: st=[src[k] for k in ('A','B','T')]
        if any(c.dtype!=np.int32 or c.shape!=(len(a.states),2) for c,a in zip(st,acts[0])):raise ValueError('invalid trial')
        rows.append(line(acts,st));weights.append(F(cut['weight']))
    w,ub=combine(rows)
    if w!=weights or F(rec['value'])!=ub:raise ValueError('unbalanced scalar slopes')
    receipt=dict(status='CERTIFIED_SCALAR_FAMILY_CEILING',model=MODEL_SHA,manifest=sha(folder/'ceiling.json'),
                 count=len(ix),value=str(ub),decimal=float(ub))
    dest=folder/'receipt.json'
    if dest.exists() and json.loads(dest.read_bytes())!=receipt:raise ValueError('receipt mismatch')
    if not dest.exists():save(dest,receipt)
    print('REPLAYED SCALAR CEILING',float(ub),'seconds',time.monotonic()-start,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=('build','verify'));p.add_argument('folder',type=Path);p.add_argument('--weights',type=Path)
    a=p.parse_args()
    if a.action=='build': build(a.folder,a.weights)
    else: verify(a.folder)
