"""Complete single-layer Fourier eigensystems, with physical-action transfer matrices.

Uses C4 for the nine momenta and SU(2) to transport each complete spin
multiplet to every A/B weight required by the global central sector.
"""
from pathlib import Path
import argparse,time
from fractions import Fraction as F
from itertools import product
import numpy as np
from scipy.linalg import eigh
from scipy.sparse import coo_matrix,csr_matrix,diags
from bilayer import matrix,transform,physical,cluster
from layer_product import WEIGHTS,momentum_frames
from fourier import split

class Band:
    def __init__(self,side,folder,make=False):
        self.l=side;self.d=(4,2)[side];self.folder=folder;self.prefix=f'band-{side}'
        self.ds=(self.d,)*9;parts,off=split(WEIGHTS);self.offset=float(off);self.ref=parts[side][1]
        self.hh=cluster(range(side,18,2),{k:c for k,c in physical().items() if all(i%2==side for i in k)},False)[1]
        self.grids={};self.frames={};self.E={};self.basis={}
        if make:self.build()
        else:
            for m in range(-9,10,2):
                for k in range(9):
                    filename=self.folder/f'{self.prefix}-{m}-{k}.npz'
                    if filename.exists():
                        D=np.load(filename);self.E[m,k]=D['E'];self.basis[m,k]=D['V']
    def coords(self,m):
        if m not in self.grids:
            v=matrix(self.ds,{},m);self.grids[m]=v.states
            self.frames[m]=momentum_frames(self.d,v.states)
        return self.grids[m],self.frames[m]
    def upone(self,m,src,dst,i):
        old,f=self.coords(m);high,g=self.coords(m+2)
        d=self.d;b=(old//d**(8-i))%d
        keep=np.flatnonzero(b>0);j=np.searchsorted(high,old[keep]-d**(8-i))
        h=csr_matrix((np.sqrt(b[keep]*(d-b[keep])),(j,keep)),shape=(len(high),len(old)))
        return g[dst].conj().T @ h @ f[src]
    def build(self):
        from scipy.linalg import eigvalsh
        start=time.monotonic();old=self.coords(1)[0];f=self.frames[1];act=matrix(self.ds,self.ref,1);h=act.numeric()
        maxm=9*(self.d-1)
        # Sz lift: the highest-weight label is measured in the complete M=1/2
        # block. J^2 commutes with the reference, including at degeneracies.
        candidates={};grid=np.arange(9).reshape(3,3);powr=self.d**np.arange(8,-1,-1)
        digits=np.array(np.unravel_index(old,self.ds)).T
        perm=np.searchsorted(old,digits[:,np.rot90(grid).ravel()] @ powr)
        for rep in (0,1,4):
            u=f[rep];h1=(u.conj().T @ h @ u).toarray()
            raised=sum(self.upone(1,rep,rep,i) for i in range(9))
            jj=(raised.conj().T @ raised).toarray()+.75*np.eye(h1.shape[0])
            # A small Casimir multiple separates spin labels in degenerate energy clusters.
            Hm=h1+2**-12*jj
            e,V=eigh(Hm,driver='evr',overwrite_a=True,check_finite=False)
            jdiag=np.einsum('ij,ij->j',V.conj(),jj @ V).real
            tw=np.rint(np.sqrt(1+4*jdiag)-1).astype(int)
            if np.max(abs(jdiag-tw*(tw+2)/4))>2e-6:raise ValueError('unclear total spin')
            e=e-2**-12*tw*(tw+2)/4
            order=np.argsort(e);e=e[order];tw=tw[order];V=V[:,order]
            error=np.linalg.norm(h1 @ V-V*e)
            ortho=np.linalg.norm(V.conj().T @ V-np.eye(len(e)))
            if error>1e-7 or ortho>1e-8:raise ValueError('inaccurate full eigensystem')
            U=V
            for t in range(1 if rep==0 else 4):
                expected=None
                if t==0:k=rep
                else:
                    g=f[prev];tests=[(w.conj().T @ g[perm]).tocsr() for w in f]
                    sizes=[np.sum(abs(x.data)**2) for x in tests];k=int(np.argmax(sizes))
                    if abs(sizes[k]-g.shape[1])>1e-7:raise ValueError('rotation does not preserve one momentum')
                    Q=tests[k];U=Q @ U
                if k in candidates:raise ValueError('duplicate rotated momentum')
                candidates[k]=(e,tw,U);prev=k
            print('central reference layer',self.l,'k',rep,'dim',len(e),'Frobenius residual',error,'seconds',time.monotonic()-start,flush=True)
        if set(candidates)!=set(range(9)):raise ValueError('momentum coverage')
        for k,(e,tw,base) in sorted(candidates.items()):
            V=base;en=e;sp=tw
            for m in range(1,10,2):
                old,frame=self.coords(m)
                if not len(old):continue
                if m>1:
                    keep=sp>=m
                    lowp=sum(self.upone(m-2,k,k,i) for i in range(9))
                    V=(lowp @ V[:,keep])/np.sqrt((sp[keep]-(m-2))*(sp[keep]+m)/4)
                    en=en[keep];sp=sp[keep]
                if V.shape[0]!=V.shape[1]:raise ValueError(('incomplete spin lift',m,k,V.shape))
                for sg in (1,-1):
                    use=V
                    if sg<0:
                        _,other=self.coords(-m)
                        flip=(other[k].conj().T @ frame[k][::-1]).tocsr()
                        use=((-1)**((9*(self.d-1)-m)//2))*(flip @ V)
                    self.E[sg*m,k]=en
                    np.savez(self.folder/f'{self.prefix}-{sg*m}-{k}.npz',E=en,V=use,J=sp)
            print('transported layer',self.l,'k',k,'seconds',time.monotonic()-start,flush=True)

def parse():
    p=argparse.ArgumentParser();p.add_argument('folder',type=Path);p.add_argument('--side',type=int,required=True);return p.parse_args()
if __name__=='__main__':
    a=parse();Band(a.side,a.folder,True)
