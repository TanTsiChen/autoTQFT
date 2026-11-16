"""Rigorous block PSD by integer Cholesky residual, with layer translation characters."""
import ctypes
import math
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import numpy as np
from scipy.linalg import cholesky
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import eigsh
from bilayer import transform, ROOT

def characters(act):
    """Represent momentum by an unnormalised orbit sum in Q(zeta_3).
    Each configuration is stored once, with its exact translation and stabilizer.
    """
    states=act.states
    n=len(states)
    dims=act.dims
    strip=dims==(4,2)*6
    if not strip and (len(dims)!=9 or len(set(dims))!=1):
        raise ValueError('unrecognized translational cluster')
    powers=np.array([math.prod(dims[j+1:]) for j in range(len(dims))],dtype=np.int64)
    digits=states[:,None]//powers%np.array(dims)
    trans=[(dx,0) for dx in range(3)] if strip else list(product(range(3),repeat=2))
    perm=[]
    for t in trans:
        if strip:
            dst=[6*(j//6)+2*((j//2+t[0])%3)+j%2 for j in range(12)]
        else:
            dst=[transform(2*j,t)//2 for j in range(9)]
        moved=digits @ powers[dst]
        indices=np.searchsorted(states,moved)
        if not np.array_equal(states[indices],moved):
            raise ValueError('translation leaves the selected weight space')
        perm.append(indices)
    perm=np.array(perm)
    if not np.all(perm[0]==np.arange(n)):
        raise ValueError('identity permutation')
    for a,t in enumerate(trans):
        for b,u in enumerate(trans):
            c=trans.index(tuple((i+j)%3 for i,j in zip(t,u)))
            if not np.array_equal(perm[a,perm[b]],perm[c]):
                raise ValueError('incorrect permutation action')
    for p in ([perm[1]] if strip else [perm[1],perm[3]]):
        if (act.kr[p][:,p]-act.kr).nnz or (act.ki[p][:,p]-act.ki).nnz:
            raise ValueError('layer translations do not commute with the exact operator')
    reps=np.flatnonzero(perm.min(axis=0)==np.arange(n))
    orbit=np.empty(n,dtype=int)
    arg=np.empty(n,dtype=int)
    sizes=[]
    for o,rep in enumerate(reps):
        members,indices=np.unique(perm[:,rep],return_index=True)
        sizes.append(len(members))
        orbit[members]=o
        arg[members]=indices
    sizes=np.array(sizes)
    counts=0
    for kx,ky in trans:
        phases=np.array([(kx*x+ky*y)%3 for x,y in trans])
        keep=~np.any((perm[:,reps]==reps[None,:])&(phases[:,None]!=0),axis=0)
        lookup=np.full(len(reps),-1)
        lookup[keep]=np.arange(sum(keep))
        idx=lookup[orbit]
        selected=reps[keep]
        m=len(selected)
        counts+=m
        re,im=[],[]
        # U has entries omega^phase, with D giving the product-basis metric.
        # Store a+b*sqrt(3) for each real/imaginary component, with scale 2.
        phase=phases[arg]
        for mat in (act.kr,act.ki):
            g=mat.multiply(act.norm[:,None]).tocoo()
            use=(idx[g.row]>=0)&(idx[g.col]>=0)
            rr,cc=g.row[use],g.col[use]
            pq=(idx[rr],idx[cc])
            z=g.data[use]
            dp=(phase[cc]-phase[rr])%3
            re.append(coo_matrix((z*np.where(dp==0,2,-1),pq),shape=(m,m)).tocsr())
            im.append(coo_matrix((z*np.where(dp==0,0,np.where(dp==1,1,-1)),pq),shape=(m,m)).tocsr())
        yield (kx,ky), (re[0],-im[1],re[1],im[0]), 2*act.scale,act.norm[selected]*sizes[keep]
    if counts!=n:
        raise ValueError('translation characters are incomplete')

def blocks(act,layer):
    if layer:
        yield from characters(act)
    else:
        yield (0,0),(act.kr.multiply(act.norm[:,None]).tocsr(),None,
                     act.ki.multiply(act.norm[:,None]).tocsr(),None),act.scale,act.norm

def center(act):
    h=act.numeric()
    v0=np.random.default_rng(433).standard_normal(h.shape[0])
    return eigsh(h,k=1,which='SA',return_eigenvectors=False,tol=1e-11,v0=v0)[0]

def approx(parts):
    a,b,c,d=parts
    out=(a+1j*c).astype(complex)
    if b is not None:
        out+=(b+1j*d)*np.sqrt(3.)
    return out

def dyadic(parts,den,w,e,bits):
    """Exact floors of scaled entries; input and eigenvalue shift remain rational."""
    m=len(w)
    q=1<<bits
    # Positive rational diagonal congruence normalizes the unnormalized orbit Gram.
    div=np.array([1<<((int(n).bit_length()-1)//2) for n in w])
    # Gershgorin budget for directed rounding of both complex components.
    # We only round lower-triangle entries and reflect them.
    out=np.zeros((m,m,2),np.int64)
    counts=np.zeros(m,np.int64)
    root=math.isqrt(3<<160)
    a,b,c,d=parts
    for j,(u,v) in enumerate([(a,b),(c,d)]):
        if v is not None and (v-((-1)**j)*v.T).nnz:
            raise ValueError('radical part violates Hermiticity')
        if (u-((-1)**j)*u.T).nnz:
            raise ValueError('rational part violates Hermiticity')
        u=u.tocoo()
        vv={}
        if v is not None:
            co=v.tocoo()
            vv={(int(i),int(k)):int(z) for i,k,z in zip(co.row,co.col,co.data) if i>=k and z}
        uu={(int(i),int(k)):int(z) for i,k,z in zip(u.row,u.col,u.data) if i>=k and z}
        keys=set(uu)|set(vv)
        if j==0:
            keys.update((i,i) for i in range(m))
        for i,k in keys:
            p,r=uu.get((i,k),0),vv.get((i,k),0)
            # sqrt(3) in [root,root+1]/2^80. Include the lower endpoint.
            divik=int(div[i])*int(div[k])
            low=(p*(1<<80)+r*(root+(r<0)))*e.denominator
            high=low+abs(r)*e.denominator
            if i==k and j==0:
                low-=int(w[i])*e.numerator*den*(1<<80)
                high-=int(w[i])*e.numerator*den*(1<<80)
            base=den*divik*e.denominator*(1<<80)
            z=(low*q)//base
            spread=(high*q-z*base+base-1)//base
            if abs(z)>=2**62:
                raise ValueError('dyadic target exceeds integer capacity')
            out[i,k,j]=z
            out[k,i,j]=z*((-1)**j)
            counts[i]+=spread
            if i!=k:
                counts[k]+=spread
    return out,counts,div

def verify_factor(parts,den,w,trial,b,library,packed):
    target,unc,div=dyadic(parts,den,w,trial,2*b)
    n=len(w)
    if packed.dtype not in [np.dtype('int32'),np.dtype('int64')] or packed.shape!=(n*(n+1)//2,2):
        raise ValueError('incomplete Gaussian integer triangular witness')
    lower=np.zeros((n,n,2),dtype=np.int64)
    lower[np.tril_indices(n)]=packed
    res=library(n,target.ctypes.data,lower.ctypes.data)
    if res<0:
        raise ValueError('integer residual exceeds checked range')
    residual=F(int(res)+int(np.max(unc)),1<<(2*b))
    metric=min(F(int(n),int(f)**2) for n,f in zip(w,div))
    eff=trial-residual/metric
    return eff,dict(dimension=n,bits=b,integer_residual=int(res),
                    enclosure_units=int(np.max(unc)),norm_floor=str(metric),
                    trial=str(trial),effective=str(eff))

def propose_factor(parts,den,w,trial,b=27):
    target,_,_=dyadic(parts,den,w,trial,2*b)
    numeric=(target[:,:,0]+1j*target[:,:,1])/(1<<(2*b))
    factor=cholesky(numeric,lower=True,check_finite=False)[np.tril_indices(len(w))]
    values=np.stack([np.rint(factor.real*(1<<b)),np.rint(factor.imag*(1<<b))],axis=1)
    if np.max(np.abs(values))>=2**46:
        raise ValueError('proposed witness exceeds available integer range')
    return values.astype(np.int32 if np.max(np.abs(values))<2**31 else np.int64)

def load_kernel(path):
    lib=ctypes.CDLL(str(Path(path).resolve()))
    f=lib.exact_residual
    f.argtypes=[ctypes.c_int,ctypes.c_void_p,ctypes.c_void_p]
    f.restype=ctypes.c_double
    return f
