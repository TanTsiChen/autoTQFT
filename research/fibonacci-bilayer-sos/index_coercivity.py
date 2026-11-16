"""Birman--Schwinger index certificate for the Fourier-square bilayer bridge.

A complete product eigenframe bounds the complement of each explicitly
updated low-energy subspace. All momentum sectors belong to the result.
"""
from pathlib import Path
import argparse,time
import numpy as np
from scipy.linalg import eigh,solve
from scipy.sparse import diags
from fourier_band import Band
from bilayer import matrix

def add(k,q):
    return (k//3+q//3)%3*3+(k%3+q%3)%3

def sub(k,q):
    return (k//3-q//3)%3*3+(k%3-q%3)%3

def ordered_layout(bands,K,cut):
    a,b=bands;out=[];start=0
    for m in range(-9,10,2):
        for k in range(9):
            l=sub(K,k);ea=a.E[m,k];eb=b.E[-m,l]
            energy=ea[:,None]+eb+a.offset
            i,j=np.nonzero(energy<cut)
            if len(i):
                sl=slice(start,start+len(i));start=sl.stop
                out.append((m,k,l,i,j,energy[i,j],sl))
    return out,start

class Transfers:
    def __init__(self,band):
        self.band=band;self.store={};self.max_compressed_row=0
    def row_bound(self,matrix):
        count=int(max(np.diff(matrix.tocsr().indptr),default=0))
        if count>180:raise ValueError('sparse transfer error budget exceeded')
        self.max_compressed_row=max(self.max_compressed_row,count)
    def get(self,m,k,n,l,ids):
        key=(m,k,n,l,tuple(ids))
        if key in self.store:return self.store[key]
        band=self.band;d=band.d;states,fr=band.coords(m);dest,ff=band.coords(n)
        V=band.basis[m,k][:,ids]
        if not len(dest) or not V.size:return None
        if n==m:
            digit=(states//d**8)%d
            op=ff[l].conj().T @ diags((d-1)/2-digit) @ fr[k]
        elif n==m+2:op=band.upone(m,k,l,0)
        elif n==m-2:op=band.upone(n,l,k,0).conj().T
        else:raise ValueError('invalid spin component')
        self.row_bound(op)
        out=band.basis[n,l].conj().T @ (op @ V)
        self.store[key]=out
        return out
    def local(self,m,k,ids):
        band=self.band;key=('local',m,k,tuple(ids))
        if key not in self.store:
            s,f=band.coords(m)
            mat=matrix(band.ds,band.hh,m).numeric()
            self.row_bound(mat)
            term=f[k].conj().T @ mat @ f[k]
            self.row_bound(term)
            V=band.basis[m,k]
            self.store[key]=V.conj().T @ (term @ V[:,ids])
        return self.store[key]

def transfer(q):
    if not q:return 1.
    return .25 if q//3==0 or q%3==0 else .0625

def assemble(bands,K,level,cut,outfolder):
    a,b=bands
    ops=[Transfers(a),Transfers(b)]
    layout,size=ordered_layout(bands,K,cut)
    if not size:raise ValueError('empty update')
    E=np.concatenate([x[5] for x in layout]);H=np.zeros((size,size),complex);G=np.zeros_like(H);raw=np.zeros_like(H)
    coords={(m,k): (i,j,sl) for m,k,l,i,j,e,sl in layout}
    start=time.monotonic();weighted_frob2=0.;gram_errors=[];output_blocks=0
    for n in range(-9,10,2):
        if not any(abs(m-n)<=2 for m,*_ in layout):continue
        for kp in range(9):
            lp=sub(K,kp);ea=a.E[n,kp];eb=b.E[-n,lp];rows=len(ea)*len(eb)
            if not rows:continue
            B=np.zeros((rows,size),complex,order='F')
            for m,k,l,i,j,e,sl in layout:
                if abs(m-n)>2:continue
                ai,ii=np.unique(i,return_inverse=True);bi,jj=np.unique(j,return_inverse=True)
                L=ops[0].get(m,k,n,kp,ai);R=ops[1].get(-m,l,-n,lp,bi)
                if L is None or R is None:continue
                c=9*transfer(sub(kp,k))*(1 if m==n else .5)
                # Keep the temporary tensor for at most eight columns at once.
                for v in range(0,len(i),8):
                    s=slice(v,min(len(i),v+8));cols=slice(sl.start+v,sl.start+s.stop)
                    B[:,cols]=c*(L[:,None,ii[s]]*R[None,:,jj[s]]).reshape(rows,-1)
                if m==n and k==kp:
                    hl=ops[0].local(m,k,ai);hr=ops[1].local(-m,l,bi)
                    ll=np.arange(len(ea))[:,None]*len(eb)+j
                    rr=np.arange(len(eb))[:,None]+len(eb)*i
                    col=np.arange(sl.start,sl.stop)
                    B[ll,col]+=hl[:,ii];B[rr,col]+=hr[:,jj]
                    B[i*len(eb)+j,col]-=e
            ec=(ea[:,None]+eb+a.offset).ravel()
            high=ec>=cut
            if (n,kp) in coords:
                i,j,sl=coords[n,kp];p=i*len(eb)+j
                H[sl]=B[p]
                if np.any(high[p]) or sum(~high)!=len(i):raise ValueError('cut consistency')
            if rows<=100000:
                raw+=B.conj().T @ B
            else:raise ValueError('unexpected large momentum block')
            # The complete complement contributes to the Schur bound; levels
            # with zero update amplitude still belong to the verified frame.
            Q=B[high]/np.sqrt(ec[high,None]-level)
            G+=Q.conj().T @ Q
            qnorm=float(np.linalg.norm(Q.ravel()))
            weighted_frob2+=qnorm*qnorm
            gram_errors.append((8*Q.shape[0]+40)*2**-53*qnorm*qnorm)
            output_blocks+=rows
        print('assembled',K,'magnetic block',n,'seconds',time.monotonic()-start,flush=True)
    err=np.linalg.norm(H-H.conj().T)
    if err>1e-7:raise ValueError(('asymmetric D',err))
    H=(H+H.conj().T)/2;G=(G+G.conj().T)/2
    of=outfolder/f'weighted-K{K}.npz'
    np.savez(of,E=E,H=H,G=G,raw=raw,cut=cut,level=level,weighted_frob2=weighted_frob2,gram_error=sum(gram_errors),touched_rows=output_blocks,source_hermiticity_error=err,maximum_transfer_row=max(op.max_compressed_row for op in ops),physical_dimension=sum(len(a.E[m,k])*len(b.E[-m,sub(K,k)]) for m in range(-9,10,2) for k in range(9)))
    reduced=np.diag(E-level)+H @ solve(H+G,H,assume_a='her')
    en=eigh(reduced,eigvals_only=True,subset_by_index=[0,min(9,size-1)])
    print('weighted K',K,'margins',en,'size',size,'seconds',time.monotonic()-start,flush=True)
    return en
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('bands',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--level',type=float,default=-29.445);p.add_argument('--cut',type=float,default=-28.7);p.add_argument('--k',type=int,nargs='+',default=[0,1,4])
    a=p.parse_args();bands=[Band(i,a.bands) for i in (0,1)]
    print('loaded complete reference frames',flush=True)
    for k in a.k:assemble(bands,k,a.level,a.cut,a.output)
