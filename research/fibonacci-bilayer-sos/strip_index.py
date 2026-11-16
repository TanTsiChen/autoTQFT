"""Complete three-row strip spectra and magnetic-weight coordinates on the 3x4 torus."""
from itertools import product
import math
import time

import numpy as np
from scipy.linalg import eigh
from scipy.sparse import diags

from bilayer import matrix
from gram import approx
from rectangular_tori import (layer_split, momentum_blocks,
                              _COS_R, _COS_S, _SIN_R, _SIN_S)


def polar_audit(ham, values, vec):
    """Backward errors for the complete frame of an orthonormal sparse block."""
    n=len(values)
    vmax=float(np.max(abs(values)))
    u=2**-53
    # Classical componentwise complex dot bound; Frobenius dominates the spectral norm.
    # || |V|^T |V| ||_F <= ||V||_F^2.
    gamma=(8*n+32)*u/(1-(8*n+32)*u)
    gg=vec.conj().T @ vec
    gg.flat[::n+1]-=1
    vn=np.linalg.norm(vec,'fro')*(1+gamma)
    eps=(np.linalg.norm(gg,'fro')+gamma*vn**2+8*u*n)*(1+gamma)
    if eps>=1.e-3:
        raise ValueError('poor layer eigenframe')
    rows=max(np.diff(ham.indptr),default=0)
    dg=(8*rows+32)*u/(1-(8*rows+32)*u)
    hmax=float(np.max(np.asarray(abs(ham).sum(axis=1))))
    resid=ham @ vec-vec*values
    # The normalized Fourier entries use at most 16 binary64 operations after
    # exact integer coalescing. This also covers cancellation between Q(sqrt(3)) terms.
    rho=(np.linalg.norm(resid,'fro')+dg*(hmax+vmax)*vn)*(1+gamma)
    return eps,(rho+2*vmax*eps)/(1-eps)


def orthogonal(parts,den,w):
    # Exact rational/integer coefficients in a+b sqrt(3). Bound assembly in
    # a cancellation-safe absolute row sum before using Hermitian norms.
    a,b,c,d=parts
    norm=diags(1/np.sqrt(w))
    cap=norm @ (abs(a)+2*abs(b)+abs(c)+2*abs(d)) @ norm/den
    error=64*2**-53*float(np.max(np.asarray(cap.sum(axis=1))))+1e-13
    return (norm @ approx(parts) @ norm/den).tocsr(),error


def orbit_frame(states,d,nsites,nx,ny):
    # Site maps act on the positions of digits, with the most significant site first.
    dims=(d,)*nsites
    strides=np.array([math.prod(dims[j+1:]) for j in range(nsites)],dtype=np.int64)
    digits=states[:,None]//strides%np.array(dims)
    g=list(product(range(nx),range(ny)))
    perm=[]
    for x,y in g:
        dst=[(j%3+x)%3+3*((j//3+y)%(nsites//3)) for j in range(nsites)]
        dest=digits @ strides[dst]
        ix=np.searchsorted(states,dest)
        if np.any(ix>=len(states)) or not np.array_equal(states[ix],dest):
            raise ValueError('invalid translation in the chosen weight')
        perm.append(ix)
    perm=np.array(perm)
    reps=np.flatnonzero(perm.min(axis=0)==np.arange(len(states)))
    orbit=np.empty(len(states),int);shift=np.empty(len(states),int)
    size=[]
    for o,rep in enumerate(reps):
        members,phase=np.unique(perm[:,rep],return_index=True)
        size.append(len(members));orbit[members]=o;shift[members]=phase
    return g,perm,reps,orbit,shift,np.array(size)


def expand_frame(data,k,v):
    g,perm,reps,orbit,shift,size=data
    nx,ny=max(t[0] for t in g)+1,max(t[1] for t in g)+1
    p=np.array([(k[0]*x*(12//nx)+k[1]*y*(12//ny))%12 for x,y in g])
    keep=~np.any((perm[:,reps]==reps)&(p[:,None]!=0),axis=0)
    lookup=np.full(len(reps),-1);lookup[keep]=np.arange(sum(keep))
    idx=lookup[orbit]; use=idx>=0
    if sum(keep)!=v.shape[0]:
        raise ValueError('different momentum basis')
    t=p[shift[use]]
    ph=(_COS_R[t]+np.sqrt(3.)*_COS_S[t]+1j*(_SIN_R[t]+np.sqrt(3.)*_SIN_S[t]))/2
    out=np.zeros((len(orbit),v.shape[1]),complex)
    out[use]=ph[:,None]*v[idx[use]]/np.sqrt(size[orbit[use]])[:,None]
    return out


def next_weight(d,nsites,m2):
    total=d**nsites
    codes=np.arange(total,dtype=np.int32)
    strides=np.array([d**j for j in range(nsites-1,-1,-1)],dtype=np.int64)
    return codes[sum((codes//p)%d for p in strides)==(nsites*(d-1)-m2)//2]


def ladder(d,nsites,states,vec,up):
    destm=1 if up else -1
    strides=np.array([d**j for j in range(nsites-1,-1,-1)])
    digits=(states[:,None]//strides)%d
    m2=int(nsites*(d-1)-2*sum(digits[0]))
    dst=next_weight(d,nsites,m2+2*destm)
    out=np.zeros((len(dst),vec.shape[1]),complex)
    for j,a in enumerate(strides):
        z=digits[:,j]
        use=(z>0) if up else (z<d-1)
        target=states[use]-destm*a
        ix=np.searchsorted(dst,target)
        if not np.array_equal(dst[ix],target):
            raise ValueError('invalid spin ladder destination')
        amp=np.sqrt(z[use]*(d-z[use]) if up else (z[use]+1)*(d-1-z[use]))
        out[ix]+=amp[:,None]*vec[use]
    return dst,out


def local_spectrum(folder,alpha,mode,columns=40):
    _,terms,_,_=layer_split(3,alpha,'3x3')
    act=matrix((4,)*9,terms[0])
    maps=[[3*(j//3)+(j%3+t)%3 for j in range(9)] for t in range(3)]
    orbit=orbit_frame(act.states,4,9,3,1)
    records=[]
    for tag,parts,den,w in momentum_blocks(act,3,1,maps):
        path=folder/f'local-{tag}.npz'
        ham,assembly=orthogonal(parts,den,w)
        if mode=='build':
            tick=time.monotonic()
            print(f'diagonalizing strip k={tag}, d={len(w)}',flush=True)
            e,v=eigh(ham.toarray(order='F'),driver='evd',overwrite_a=True,check_finite=False)
            print(f'strip diagonalization k={tag} returned in {time.monotonic()-tick:.1f}s',flush=True)
            # A complete frame is audited before selecting its first bands.
            eps,err=polar_audit(ham,e,v)
            np.savez(path,values=e,frame=v,eps=eps,err=err+assembly)
        else:
            with np.load(path) as data:
                e=data['values'];v=data['frame']
            if (e.shape!=(len(w),) or v.shape!=(len(w),len(w)) or
                    not np.all(np.isfinite(e)) or not np.all(np.isfinite(v)) or np.any(np.diff(e)<0)):
                raise ValueError('incomplete or unsorted spectral frame')
            eps,err=polar_audit(ham,e,v);err+=assembly
            with np.load(path) as data:
                if eps>float(data['eps'])*(1+1e-6)+1e-12 or err>float(data['err'])*(1+1e-6)+1e-12:
                    raise ValueError('replay of the frame failed')
        if mode=='build':
            err+=assembly
        k=(int(tag[0]),int(tag[1]))
        records.append((e,expand_frame(orbit,k,v[:,:columns]),eps,err))
        del v, ham
    return act.states,records
