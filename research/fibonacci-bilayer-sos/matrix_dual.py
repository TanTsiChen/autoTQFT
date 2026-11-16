"""Bundle directions in the unrestricted Hermitian row and six-spin dual spaces."""
import argparse
from fractions import Fraction as F
from pathlib import Path
from itertools import product
from math import prod
import time
import numpy as np
from scipy.sparse.linalg import LinearOperator,eigsh
from bilayer import matrix,transform
from layer_marginal import shape

class Support:
    def __init__(self,dims,keep,states):
        self.regions=[];self.groups=[];self.local=tuple(dims[j] for j in keep)
        rest=[j for j in range(len(dims)) if j not in keep]
        strides=np.cumprod([1]+list(dims[:0:-1]))[::-1];down=sum(d-1 for d in dims)//2
        def codes(ids):
            size=prod(dims[i] for i in ids)
            a=np.array(np.unravel_index(np.arange(size),tuple(dims[i] for i in ids))).T
            return a @ strides[ids],a.sum(axis=1)
        lc,ls=codes(keep);rc,rs=codes(rest)
        for m in range(sum(d-1 for d in self.local)+1):
            idx=np.flatnonzero(ls==m);self.groups.append(idx)
            global_codes=lc[idx,None]+rc[rs==down-m]
            a=np.searchsorted(states,global_codes)
            if not np.array_equal(states[a],global_codes):raise ValueError('bad partial trace embedding')
            self.regions.append(a)
    def rho(self,x):
        return [x[g] @ x[g].conj().T for g in self.regions]
    def apply(self,M,x,y,factor):
        for q,g in zip(M,self.regions):
            if g.size:y[g]+=factor*(q @ x[g])

def actions(dims,terms):
    a=matrix(dims,terms);return a.states,a.numeric()

def spin_twirl(G,reg):
    ds=reg.local
    for k,d in enumerate(ds):
        if d not in (4,2):raise ValueError('unsupported spin')
    S=[];elements=reg.groups;digits=np.array(np.unravel_index(np.arange(prod(ds)),ds)).T
    st=np.cumprod([1]+list(ds[:0:-1]))[::-1]
    for q in range(1,len(elements)):
        v=elements[q];u=elements[q-1];J=np.zeros((len(u),len(v)))
        for j,d in enumerate(ds):
            t=digits[v,j];i=np.flatnonzero(t>0);J[np.searchsorted(u,v[i]-st[j]),i]+=np.sqrt(t[i]*(d-t[i]))
        S.append(J)
    ans=[np.zeros_like(v) for v in G]
    for k in range((len(elements)-1)//2+1):
        tw=len(elements)-1-2*k
        if k==0:V=np.eye(len(elements[k]))
        else:
            # Identify the exact-dimensional highest-weight space of J_+.
            from scipy.linalg import qr
            Q,_=qr(S[k-1].T,mode='full');V=Q[:,S[k-1].shape[0]:]
        if V.shape[1]==0:continue
        W=[V]
        for n in range(tw):
            V=(S[k+n].T @ V)/np.sqrt((n+1)*(tw-n));W.append(V)
        block=sum(U.conj().T @ G[k+n] @ U for n,U in enumerate(W))/(tw+1)
        for n,U in enumerate(W):ans[k+n]+=U @ block @ U.conj().T
    return ans

def load_local(weightfile):
    w=list(map(F,weightfile.read_text().strip().split(',')));parts,_=shape(w)
    old=[actions(d,h) for d,h,_ in parts];ca,cb,ct=[s for s,h in old]
    A=Support((4,)*9,list(range(6)),ca);B=Support((2,)*9,list(range(6)),cb)
    dims=(4,2)*6
    reps=([Support(dims,list(range(6)),ct),Support(dims,list(range(6,12)),ct)],
          [Support(dims,list(range(0,12,2)),ct),A],[Support(dims,list(range(1,12,2)),ct),B])
    return old,reps

def orbit(v,d):
    t=v.reshape((d,)*9);grid=np.arange(9).reshape(3,3)
    for k,i,j in product(range(4),range(3),range(3)):
        yield t.transpose(np.roll(np.rot90(grid,k),(i,j),(0,1)).ravel()).ravel()

def shared_sym(M,reg,kind):
    # Project onto translation symmetry along a strip and, for layer
    # multipliers, its half turn. Row multipliers use odd row reflection.
    ds=reg.local;sp=len(ds)//3 if kind=='row' else len(ds)//6
    sites=np.arange(len(ds)).reshape(-1,3,sp)
    grids=[(np.roll(sites,x,axis=1),1) for x in range(3)]
    fl=sites[:,::-1] if kind=='row' else sites[::-1,::-1]
    grids +=[(np.roll(fl,x,axis=1),(-1 if kind=='row' else 1)) for x in range(3)]
    order=np.arange(prod(ds)).reshape(ds)
    out=[]
    for ix,m in zip(reg.groups,M):
        a=0
        for h,sign in grids:
            q=np.searchsorted(ix,order.transpose(h.ravel()).ravel()[ix]);a+=sign*m[np.ix_(q,q)]
        out.append(a/6)
    return out

def layer_op(d,states):
    # Each chosen layer multiplier has already been averaged on the strip
    # under its six stabilizers, leaving six placements with factor -3/2.
    grid=np.arange(9).reshape(3,3)
    return [Support((d,)*9,list(np.roll(np.rot90(grid,k),(i if k==0 else 0,i if k else 0),(0,1)).ravel()[:6]),states)
            for k,i in product(range(2),range(3))]

def oracle(op,prev,tol,seed):
    n=op.shape[0]
    if n<280:
        eye=np.eye(n, dtype=complex);q=np.stack([op @ v for v in eye],axis=1)
        e,V=np.linalg.eigh(q)
        return float(e[0]),V[:,0]
    rng=np.random.default_rng(seed)
    x=rng.normal(size=n)+1j*rng.normal(size=n)
    if prev is not None:x+=np.sqrt(n)*prev
    e,q=eigsh(op,k=1,which='SA',v0=x,tol=tol,ncv=23)
    return float(e[0]),q[:,0]

def run(folder,weightfile,iterations):
    from scipy.optimize import minimize
    folder.mkdir(parents=True,exist_ok=True)
    out=folder/'best-full-matrix.npz'
    if out.exists():raise ValueError('choose a new output folder for a new numerical search')
    start=time.monotonic()
    base,reps=load_local(weightfile)
    h0=[q[1] for q in base]
    placements=[layer_op(d,base[i][0]) for i,d in enumerate((4,2))]
    sizes=[[len(v) for v in p.groups] for p,q in reps]

    def expand(vector):
        matrices=[];offset=0
        for side in sizes:
            blocks=[]
            for size in side:
                end=offset+size*size
                blocks.append(vector[offset:end].reshape(size,size));offset=end
            matrices.append(blocks)
        return matrices

    def systems(groups):
        def make(j):
            def mv(x):
                y=h0[j] @ x
                if j<2:
                    for r in placements[j]:r.apply(groups[j+1],x,y,-1.5)
                else:
                    reps[0][0].apply(groups[0],x,y,1)
                    reps[0][1].apply(groups[0],x,y,-1)
                    for k in (1,2):reps[k][0].apply(groups[k],x,y,1)
                return y
            return LinearOperator(h0[j].shape,matvec=mv,dtype=complex)
        return [make(j) for j in range(3)]

    def gradient(states):
        fields=[]
        for k,(p,q) in enumerate(reps):
            g=p.rho(states[2])
            if k==0:reference=q.rho(states[2])
            else:
                d=(4,2)[k-1];codes=base[k-1][0]
                v=np.zeros(d**9,complex);v[codes]=states[k-1]
                reference=[sum(items)/36 for items in zip(*(q.rho(vv[codes]) for vv in orbit(v,d)))]
            delta=spin_twirl([a-b for a,b in zip(g,reference)],p)
            fields.extend(shared_sym(delta,p,'row' if k==0 else 'layer'))
        return 9*np.concatenate([block.ravel() for block in fields])

    x=np.zeros(sum(s*s for side in sizes for s in side),complex)
    best=-np.inf;states=[None]*3;cuts=[];intercepts=[]
    for it in range(iterations):
        ops=systems(expand(x)) if it else h0
        values=[]
        for j in range(3):
            e,v=oracle(ops[j],states[j],1e-8,993+j*29+it)
            states[j]=v;values.append(e)
        val=values[0]+values[1]+9*values[2];g=gradient(states)
        if val>best:
            best=val;center=x.copy()
            np.savez(out,**{f'{k}-{j}':a for k,side in enumerate(expand(center)) for j,a in enumerate(side)})
        print('iteration',it,'objective',val,'best',best,'seconds',time.monotonic()-start,flush=True)
        cuts.append(g);intercepts.append(val-np.vdot(g,x).real)
        G=np.array(cuts);gram=(G.conj() @ G.T).real;b=np.array(intercepts)+(G.conj() @ center).real
        eta=.006 if it<8 else .012
        def model(p):return float(b @ p+.5*eta*p @ gram @ p),b+eta*gram @ p
        result=minimize(model,np.ones(len(b))/len(b),method='SLSQP',jac=True,bounds=[(0,1)]*len(b),
                        constraints=[dict(type='eq',fun=lambda p:p.sum()-1,jac=lambda p:np.ones_like(p))],
                        options=dict(ftol=1e-12,maxiter=250))
        if not result.success:raise ValueError(result.message)
        x=center+eta*result.x @ G

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('folder',type=Path);p.add_argument('seed',type=Path)
    p.add_argument('--iterations',type=int,default=17)
    args=p.parse_args();run(args.folder,args.seed,args.iterations)
