"""Replay a Gaussian-integer bipartite parent for the full local compatibility problem."""
import argparse
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import time

import numpy as np
from bilayer import MODEL_SHA,ROOT,cluster,matrix,physical
from certificate import sha,save


def exact_pair_matrix(x,y,m):
    """x* diag(m) y, avoiding any overflowing sum in native products."""
    x=x.astype(np.int64);y=y.astype(np.int64)
    if len(x)!=len(y) or len(x)!=len(m): raise ValueError('wrong contraction shape')
    n=x.shape[1];k=y.shape[1]
    re=np.zeros((n,k),object);im=np.zeros_like(re)
    # Bin rows by a rigorous bound derived from their actual amplitudes. This
    # avoids conflating the largest metric with a peak in a different row.
    xmax=np.max(np.abs(x),axis=(1,2))
    ymax=np.max(np.abs(y),axis=(1,2))
    costs=[2*int(a)*int(b)*abs(int(t)) for a,b,t in zip(xmax,ymax,m)]
    groups={}
    for i,cost in enumerate(costs):
        if cost: groups.setdefault(cost.bit_length(),[]).append(i)
    for bits,idx in groups.items():
        width=max(1,(2**62-1)//(1<<bits))
        for start in range(0,len(idx),width):
            ix=idx[start:start+width]
            xx=x[ix]
            if bits>=62 or max(int(ymax[j])*abs(int(m[j])) for j in ix)>=2**62:
                xx=xx.astype(object)
                yy=y[ix].astype(object)*m[ix,None,None]
            else:
                yy=y[ix]*m[ix,None,None]
            r,s=xx[:,:,0].T,xx[:,:,1].T
            u,v=yy[:,:,0],yy[:,:,1]
            re+=(r @ u+s @ v).astype(object);im+=(r @ v-s @ u).astype(object)
    return re,im


def opdata(d,local,occ):
    """Integral actions, S_z doubled and H multiplied by its exact scale."""
    ng=sum(v['co'].shape[1] for v in occ)
    shape=(ng,ng)
    def new(): return (np.zeros(shape,object),np.zeros(shape,object))
    gram,energy=new(),new()
    sz=[new() for _ in range(9)];plus=[new() for _ in range(9)]
    groups={}
    pos=0
    for block in occ:
        t=block['twice_m'];n=block['co'].shape[1]
        groups.setdefault(t,[]).append((np.arange(pos,pos+n),block['co']));pos+=n
    basis={}
    for t,items in groups.items():
        ids=np.concatenate([v[0] for v in items]);q=np.concatenate([v[1] for v in items],axis=1)
        act=matrix((d,)*9,local,t);q=q.astype(np.int64)
        dg=np.array(np.unravel_index(act.states,(d,)*9)).T
        basis[t]=(ids,q,act,dg)
        span=int(max(np.asarray((abs(act.kr)+abs(act.ki)).sum(axis=1)).ravel()))
        if span*int(abs(q).max())>=2**62: raise ValueError('Hamiltonian action overflow')
        hx=act.kr @ q[:,:,0]-act.ki @ q[:,:,1];hy=act.ki @ q[:,:,0]+act.kr @ q[:,:,1]
        for out,val in ((gram,exact_pair_matrix(q,q,act.norm)),(energy,exact_pair_matrix(q,np.stack((hx,hy),axis=-1),act.norm))):
            for o,v in zip(out,val):o[np.ix_(ids,ids)]=v
        for j in range(9):
            z=(d-1-2*dg[:,j]);val=exact_pair_matrix(q,q,act.norm*z)
            for o,v in zip(sz[j],val):o[np.ix_(ids,ids)]=v
    for t,(ids,q,act,dg) in basis.items():
        if t+2 not in basis:continue
        higher,p,up,_=basis[t+2]
        for j in range(9):
            support=dg[:,j]>0
            dest=act.states[support]-d**(8-j)
            k=np.searchsorted(up.states,dest)
            if not np.array_equal(up.states[k],dest):raise ValueError('wrong raising destinations')
            val=exact_pair_matrix(p[k],q[support],up.norm[k]*(d-dg[support,j]))
            for o,v in zip(plus[j],val):o[np.ix_(higher,ids)]=v
    return gram,energy,sz,plus,act.scale


def expectation(left,right,c):
    # Tr(C* L C R^T), all operands are exact Python integer arrays.
    yr=left[0] @ c[0]-left[1] @ c[1];yi=left[0] @ c[1]+left[1] @ c[0]
    re=yr @ right[0].T-yi @ right[1].T
    im=yr @ right[1].T+yi @ right[0].T
    return int(np.sum(c[0]*re+c[1]*im))


def verify(folder):
    now=time.monotonic()
    manifest=json.loads((folder/'parent.json').read_bytes())
    if manifest['schema']!='integral-bipartite-parent-v1' or manifest['model']!=MODEL_SHA or manifest['conditions']!=sha(ROOT/'input/physical_conditions.json'):
        raise ValueError('model or energy scope mismatch')
    sides=[]
    for l,d in enumerate((4,2)):
        items=[]
        for entry in manifest['layers'][l]:
            f=folder/entry['file']
            if f.parent!=folder or sha(f)!=entry['sha256']: raise ValueError('invalid ket binding')
            with np.load(f,allow_pickle=False) as ds:
                q=ds['co'];t=int(ds['twice_m'])
            act=matrix((d,)*9,{},t)
            if q.dtype!=np.int32 or q.ndim!=3 or q.shape[0]!=len(act.states) or q.shape[-1]!=2 or not q.shape[1]:
                raise ValueError('invalid integer layer ket')
            items.append(dict(co=q,twice_m=t))
        dims,h,_=cluster(range(l,18,2),{k:v for k,v in physical().items() if all(i%2==l for i in k)},False)
        sides.append(opdata(d,h,items))
    fa=folder/'coefficients.npz'
    if sha(fa)!=manifest['coefficients']:raise ValueError('invalid bipartite coefficient binding')
    with np.load(fa,allow_pickle=False) as source:q=source['co']
    ga,ha,za,pa,da=sides[0];gb,hb,zb,pb,db=sides[1]
    if q.dtype!=np.int32 or q.shape!=(len(ga[0]),len(gb[0]),2):raise ValueError('wrong bipartite coordinates')
    c=q[:,:,0].astype(object),q[:,:,1].astype(object)
    norm=expectation(ga,gb,c)
    if norm<=0:raise ValueError('zero or invalid parent norm')
    value=F(expectation(ha,gb,c),da)+F(expectation(ga,hb,c),db)
    # S_+^A S_-^B and its adjoint contribute identical real parts.
    def accumulate(left,right):
        yr=left[0] @ c[0]-left[1] @ c[1];yi=left[0] @ c[1]+left[1] @ c[0]
        # Contract C* L C once; the final sum contains the real part of R elementwise.
        re=c[0].T @ yr+c[1].T @ yi;im=c[0].T @ yi-c[1].T @ yr
        return int(np.sum(re*right[0]-im*right[1]))
    cross={}
    for k,coef in physical().items():
        if len(k)!=2 or k[0]%2==k[1]%2:continue
        a,b=sorted(k,key=lambda j:j%2);i,j=a//2,b//2
        cross[i,j]=coef
    for i in range(9):
        # All coupling coefficients are exact and may be accumulated on the smaller B side.
        from math import lcm
        den=lcm(*(x.denominator for (a,b),x in cross.items() if a==i))
        zz=tuple(sum(int(den*coef)*zb[j][k] for (a,j),coef in cross.items() if a==i) for k in (0,1))
        low=tuple(sum(int(den*coef)*pb[j][k].T*(1 if k==0 else -1)
                      for (a,j),coef in cross.items() if a==i) for k in (0,1))
        value+=F(accumulate(za[i],zz),4*den)+F(accumulate(pa[i],low),den)
    upper=value/norm
    receipt=dict(status='CERTIFIED_PHYSICAL_TRIAL',model_sha256=MODEL_SHA,parent_manifest_sha256=sha(folder/'parent.json'),
                 scope='global-ground-energy',value=str(upper),decimal=float(upper),
                 local_marginal_feasibility='partial traces of the same normalized physical parent',
                 gram_norm=str(norm))
    file=folder/'receipt.json'
    if file.exists() and json.loads(file.read_bytes())!=receipt:raise ValueError('physical trial replay differs')
    if not file.exists():save(file,receipt)
    print('EXACT PARENT',float(upper),'seconds',time.monotonic()-now,flush=True)
    return upper


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('folder',type=Path)
    verify(p.parse_args().folder)
