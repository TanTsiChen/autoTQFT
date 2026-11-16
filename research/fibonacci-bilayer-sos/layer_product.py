"""Translation-resolved reference-layer bases for complete bilayer certificates."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import argparse
import time
import numpy as np
from scipy.sparse import csc_matrix
from scipy.linalg import eigh,qr
from scipy.sparse.linalg import eigsh
from bilayer import matrix,transform
from fourier import split

WEIGHTS=(F(1,2),F(9,130),F(4,313))

def momentum_frames(d,states):
    digits=np.array(np.unravel_index(states,(d,)*9)).T
    powers=d**np.arange(8,-1,-1);ts=list(product(range(3),repeat=2))
    perm=np.array([np.searchsorted(states,digits @ powers[[transform(2*j,t)//2 for j in range(9)]]) for t in ts])
    reps=np.flatnonzero(perm.min(axis=0)==np.arange(len(states)))
    arg=np.zeros(len(states),int);orbit=np.zeros(len(states),int);length=[]
    for o,i in enumerate(reps):
        ids,p=np.unique(perm[:,i],return_index=True)
        orbit[ids]=o;arg[ids]=p;length.append(len(ids))
    length=np.array(length)
    result=[]
    for k in ts:
        phases=np.array([(k[0]*x+k[1]*y)%3 for x,y in ts])
        keep=~np.any((perm[:,reps]==reps)&(phases[:,None]!=0),axis=0)
        slot=np.cumsum(keep)-1;ii=np.flatnonzero(keep[orbit])
        roots=np.array([1.+0j,-.5+1j*np.sqrt(3.)/2,-.5-1j*np.sqrt(3.)/2])
        u=roots[phases[arg[ii]]]/np.sqrt(length[orbit[ii]])
        result.append(csc_matrix((u,(ii,slot[orbit[ii]])),shape=(len(states),int(keep.sum()))))
    if sum(t.shape[1] for t in result)!=len(states):raise ValueError('translation decomposition incomplete')
    return result

def make(folder,side,cut):
    d=(4,2)[side];parts,shift=split(WEIGHTS);dims,h,_=parts[side]
    rng=np.random.default_rng(836246+side);begin=time.monotonic()
    for m in range(1,10,2):
        act=matrix(dims,h,m);op=act.numeric();allv=[];allk=[];alle=[]
        for k,f in enumerate(momentum_frames(d,act.states)):
            n=f.shape[1]
            if not n:continue
            a=(f.conj().T @ op @ f).tocsr()
            if n<240:
                ev,U=eigh(a.toarray())
            else:
                count=20
                while True:
                    ev,U=eigsh(a,k=count,which='SA',tol=3e-12,v0=rng.normal(size=n)+1j*rng.normal(size=n))
                    o=np.argsort(ev);ev=ev[o];U=U[:,o]
                    if ev[-1]>cut+.03:break
                    count=2*count
            keep=ev<=cut
            if np.any(keep):
                Q=qr(U[:,keep],mode='economic')[0]
                small=Q.conj().T @ (a @ Q)
                e,z=eigh(small)
                residual=np.max(np.linalg.norm(a @ (Q @ z)-(Q @ z)*e,axis=0))
                if residual>8e-8:raise ValueError(('large residual',residual,m,k))
                allv.append(f @ (Q @ z));allk.extend([k]*len(e));alle.extend(e)
        full=np.column_stack(allv) if allv else np.zeros((len(act.states),0),complex)
        header=dict(E=np.array(alle),k=np.array(allk,dtype=int),states=act.states,cut=cut,d=d)
        np.savez(folder/f'ref-{side}-{m}.npz',V=full,**header)
        # A rotation by pi around y exchanges spin weights, preserving all
        # scalar Hamiltonian terms including chiralities. This is unitary.
        down=matrix(dims,{},-m)
        digit_down=(sum(u-1 for u in dims)-m)//2
        header['states']=down.states
        np.savez(folder/f'ref-{side}-{-m}.npz',V=(-1)**digit_down*full[::-1],**header)
        print('side',side,'m',m,'dimension',len(act.states),'retained',full.shape[1],'seconds',time.monotonic()-begin,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('folder',type=Path);p.add_argument('--side',type=int,required=True)
    p.add_argument('--cut',type=float,required=True)
    args=p.parse_args();make(args.folder,args.side,args.cut)
