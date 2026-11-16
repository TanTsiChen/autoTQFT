"""Independent Ritz subspace for an index-counted, complete-system SOS bound."""
from pathlib import Path
from fractions import Fraction as F
import argparse,time
import numpy as np
from scipy.linalg import eigh
from tensor_physical import Bilayer
from index_coercivity import ordered_layout
from fourier_band import Band

def parent(op,file):
    q=np.load(file);x=np.empty(op.size,complex)
    for m,(sl,sh) in op.ix.items():
        p=q[sl];x[sl]=(p[:,0]+1j*p[:,1])*np.broadcast_to(np.sqrt(op.a.level[m]['norm'])[:,None],sh).ravel()
    return x/np.linalg.norm(x)

def solve(folder,prior,iterations):
    clock=time.monotonic();op=Bilayer()
    x=parent(op,prior/'parent-integer.npy')
    # The exact parent carries one space-group character. A second low-energy
    # trial is selected by a physical Ritz calculation over the full small band.
    bands=[Band(l,folder/'full-band') for l in (0,1)];a,b=bands
    q=np.load(folder/'weighted-K0.npz');E,H,cut=q['E'],q['H'],q['cut']
    en,V=eigh(np.diag(E)+H,subset_by_index=[0,5])
    layout,n=ordered_layout(bands,0,cut)
    def lift(v):
        z=np.zeros(op.size,complex);out=op.unpack(z)
        for m,k,l,i,j,e,sl in layout:
            ai,ii=np.unique(i,return_inverse=True);bi,jj=np.unique(j,return_inverse=True)
            A=a.coords(m)[1][k] @ a.basis[m,k][:,ai];B=b.coords(-m)[1][l] @ b.basis[-m,l][:,bi]
            C=np.zeros((len(ai),len(bi)),complex);C[ii,jj]=v[sl]
            out[m]+=A @ C @ B.T
        return z
    cand=[lift(V[:,j]) for j in (0,1)]
    overlap=[abs(np.vdot(x,z)) for z in cand];second=cand[int(np.argmin(overlap))]
    print('initial products',en[:2],'overlaps with parent',overlap,flush=True)
    del bands,a,b,cand
    # C4 projection accepts any fourth root, learned from the trial's exact
    # symmetry. Enforce the two independent spatial characters in the search.
    grid=np.arange(9).reshape(3,3);p=np.rot90(grid).ravel()
    perms={}
    for m in op.ix:
        out=[]
        for side,l in ((op.a,m),(op.b,-m)):
            grp=side.level[l];pp=np.searchsorted(grp['codes'],grp['digits'][:,p] @ (side.d**np.arange(8,-1,-1)))
            out.append(pp)
        perms[m]=out
    def rotate(v):
        w=np.empty_like(v);q=op.unpack(v)
        for m,M in op.unpack(w).items():
            ia,ib=perms[m];M[:]=q[m][np.ix_(ia,ib)]
        return w
    def character(v):
        q=np.vdot(v,rotate(v))/np.vdot(v,v)
        val=np.array([1,1j,-1,-1j]);return val[np.argmin(abs(val-q))]
    def project(v,c):
        z=v.copy();w=v
        for i in range(1,4):
            w=rotate(w);z+=np.conj(c**i)*w
        return z/np.linalg.norm(z)
    hx=op.action(x);xp=np.vdot(x,hx).real
    for idx,z in enumerate([x,second]):
        char=character(z);z=project(z,char)
        count=2 if idx==0 else iterations
        for it in range(count):
            X=[];M=np.zeros((18,18),complex);v=z
            for j in range(18):
                X.append(v);w=op.action(v)
                for i,u in enumerate(X):
                    coeff=np.vdot(u,w);M[i,j]=coeff;M[j,i]=coeff.conjugate()
                if j<17:
                    for i,u in enumerate(X):w-=M[i,j]*u
                    v=w/np.linalg.norm(w)
            es,U=eigh(M);z=sum(xx*c for xx,c in zip(X,U[:,0]));z=project(z,char)
            hz=op.action(z);e=np.vdot(z,hz).real;res=np.linalg.norm(hz-e*z)
            print('trial',idx,'character',char,'iteration',it,'energy',e,'residual',res,'elapsed',time.monotonic()-clock,flush=True)
            if res<7e-6:break
        # Integer rounding maintains a spatial eigencharacter after averaging.
        intvec=np.empty((op.size,2),np.int32)
        for m,(sl,sh) in op.ix.items():
            p=z[sl]/np.broadcast_to(np.sqrt(op.a.level[m]['norm'])[:,None],sh).ravel()
            q=np.rint(2**36*np.stack([p.real,p.imag],axis=1))
            if abs(q).max()>=2**30:raise ValueError('integer trial overflow')
            intvec[sl]=q.astype(np.int32)
        np.save(folder/f'trial-{idx}.npy',intvec)
        print('retained trial',idx,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('folder',type=Path);p.add_argument('prior',type=Path);p.add_argument('--iterations',type=int,default=6)
    a=p.parse_args();solve(a.folder,a.prior,a.iterations)
