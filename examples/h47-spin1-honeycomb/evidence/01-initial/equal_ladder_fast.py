"""Specialized matrix-free unit-ladder action; qualified coordinates and native ED unchanged.

No transition matrix is cached. Fixed-charge ternary rank differences are evaluated
from O(M) temporary prefix sums for each output representative on every action.
"""
import numpy as np
from numba import njit,prange
from scipy.sparse.linalg import LinearOperator
from honeycomb_tools import literal,digits

@njit(cache=True,inline='always')
def ways(C,m,n):
    if n<0 or n>2*m:return 0
    return C[m,n]

@njit(cache=True,inline='always')
def term(C,m,n,d):
    if d==0:return 0
    if d==1:return ways(C,m,n)
    return ways(C,m,n)+ways(C,m,n-1)

@njit(cache=True,parallel=True)
def apply_rows(v,occ,base,columns,amplitudes,scale,C,N,targets,sources,coefs):
    M=occ.shape[1];out=np.zeros((len(base),v.shape[1]),np.complex128)
    for q in prange(len(base)):
      rem=np.empty(M,np.int64);plus=np.zeros(M+1,np.int64);minus=np.zeros(M+1,np.int64);charge=N
      for i in range(M):
        d=int(occ[q,i]);rem[i]=charge;m=M-i-1;t=term(C,m,charge,d)
        plus[i+1]=plus[i]+term(C,m,charge+1,d)-t
        minus[i+1]=minus[i]+term(C,m,charge-1,d)-t
        charge-=d
      for z in range(len(coefs)):
        i=targets[z];j=sources[z]
        if occ[q,i]==0 or occ[q,j]==2:continue
        if i<j:a,b,da=i,j,-1
        else:a,b,da=j,i,1
        x=int(occ[q,a]);y=int(occ[q,b]);ra=rem[a];rb=rem[b]
        change=term(C,M-a-1,ra,x+da)-term(C,M-a-1,ra,x)
        if da==1:change+=minus[b]-minus[a+1]
        else:change+=plus[b]-plus[a+1]
        change+=term(C,M-b-1,rb-da,y-da)-term(C,M-b-1,rb,y)
        rank=base[q]+change;col=columns[rank]
        if col>=0:
          w=scale[q]*coefs[z]*amplitudes[rank]
          for k in range(v.shape[1]):out[q,k]+=w*v[col,k]
    return out

def action(d,coordinates,N):
    edges,dens,T,p=literal(d);M=len(T)
    assert p['p4']==p['p5']==p['p6']==0 and np.max(abs(np.diag(T)))==0
    i,j=np.nonzero(abs(T)>1e-15);coef=np.asarray(T[i,j],np.complex128)
    C=np.zeros((M+1,2*M+1),np.int64);C[0,0]=1
    for m in range(1,M+1):
      for n in range(2*m+1):C[m,n]=sum(C[m-1,n-s] for s in range(3) if 0<=n-s<=2*(m-1))
    occ=digits(coordinates.representatives,M).astype(np.int8);base=np.searchsorted(coordinates.indices,coordinates.representatives);scale=np.sqrt(coordinates.sizes.astype(np.float64));cols=coordinates.columns;amps=np.asarray(coordinates.amplitudes,np.complex128)
    def apply(v):
      v=np.asarray(v,dtype=np.complex128);shape=v.shape
      return apply_rows(v.reshape(len(base),-1),occ,base,cols,amps,scale,C,N,i,j,coef).reshape(shape)
    return LinearOperator((len(base),len(base)),matvec=apply,matmat=apply,dtype=np.complex128)
