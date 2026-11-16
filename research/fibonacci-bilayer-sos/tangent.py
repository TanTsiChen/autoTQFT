"""Find an unrestricted full-matrix consensus-null strip tangent of a physical trial.

The transition ket varies the strip while controlling its full partial
traces. The conjugate-gradient search uses the parent's Schmidt row
spaces. Exact certification checks the surviving entries without a rank cutoff.
"""
import argparse
import time
from pathlib import Path
import numpy as np
from scipy.linalg import eigh
from tensor_physical import Bilayer
from fractions import Fraction as F
from rotated import split

def cross_matrices():
 ans=[]
 for theta in (0,1):
  local=split([F(0)]*7+[F(theta)])[0][2][1]
  c=np.zeros((9,9))
  for term,val in local.items():
   if len(term)==2 and term[0]%2!=term[1]%2:
    i,j=sorted(term,key=lambda s:s%2);c[i//2,j//2]=float(val)
  ans.append(c)
 return ans[0],ans[1]-ans[0]

def cross_vec(op,c,x):
 op.build_cross(c);b=op.unpack(x);y=np.zeros_like(x);a=op.unpack(y)
 for m,v in b.items():a[m][:]=op.zz[m]*v
 for m in range(-9,9,2):
  v=b[m];w=b[m+2]
  for p,q in zip(op.a.plus[m],op.flip[m]):
   if q is not None:
    a[m+2]+=p @ (v @ q)
    a[m]+=(p.T @ w) @ q.T
 return y

def spatial_codes(dims,ids):
 dims=np.array(dims);strides=np.cumprod(np.r_[1,dims[::-1][:-1]])[::-1]
 ds=dims[ids];coords=np.unravel_index(np.arange(np.prod(ds)),ds)
 return (np.array(coords).T @ strides[ids]).astype(np.int32),sum(ds-1)-2*np.sum(coords,axis=0)

class Marginal:
 def __init__(self,dims,ids,lookup,x,cut):
  self.groups=[];self.size=0;self.shape=[]
  local,ms=spatial_codes(dims,ids)
  env,es=spatial_codes(dims,[i for i in range(len(dims)) if i not in ids])
  for m in np.unique(ms):
   ii=local[ms==m];jj=env[es==-m]
   if not len(jj):continue
   idx=lookup[ii[:,None]+jj].copy()
   if np.any(idx<0):raise ValueError('magnetic ordering mismatch')
   mat=x[idx];s,u=eigh(mat @ mat.conj().T)
   keep=s>cut**2
   V=(u[:,keep].conj().T @ mat)/np.sqrt(s[keep])[:,None]
   # Whiten again. MGS in the tiny Schmidt eigenspaces would otherwise distort
   # the projection when the first Gram matrix has eigenvalues near roundoff.
   if len(V):
    e,U=eigh(V @ V.conj().T);V=(U.conj().T @ V)/np.sqrt(e)[:,None]
   sh=(len(ii),len(V));sl=slice(self.size,self.size+np.prod(sh))
   self.size+=np.prod(sh)
   self.groups.append((idx,V,sl,sh));self.shape.append((len(ii),len(jj),len(V)))
 def take(self,w):
  y=np.empty(self.size,complex)
  for idx,V,sl,sh in self.groups:y[sl]=(w[idx] @ V.conj().T).ravel()
  return y
 def put(self,y,out,alpha=1):
  for idx,V,sl,sh in self.groups:
   out[idx]+=alpha*(y[sl].reshape(sh) @ V)
 def remove(self,w):
  for idx,V,sl,sh in self.groups:
   q=w[idx];w[idx]=q-(q @ V.conj().T) @ V
  return w

def run(folder,it,cut):
 t=time.monotonic();op=Bilayer();x=np.load(folder/'parent-vector.npy')
 x/=np.linalg.norm(x)
 cx,ax=cross_matrices();h=cross_vec(op,cx,x);ax=cross_vec(op,ax,x)
 lookup=np.full(4**9*2**9,-1,np.int32)
 for m,(sl,sh) in op.ix.items():
  ac=op.a.level[m]['codes'].astype(np.int32);bc=op.b.level[-m]['codes'].astype(np.int32)
  lookup[ac[:,None]*512+bc]=np.arange(sl.start,sl.stop,dtype=np.int32).reshape(sh)
 dims=[4]*9+[2]*9
 def make(ids,name):
  p=Marginal(dims,ids,lookup,x,cut)
  print(name,p.size,'ranks',p.shape,'time',time.monotonic()-t,flush=True);return p
 a=make(list(range(6)),'A');rest=[make(list(range(9,15)),'B'),
    make([0,1,2,9,10,11],'first'), make([3,4,5,12,13,14],'second')]
 del lookup
 # All four Hermitian observables, including their imaginary coherences, are
 # covered by imposing both complex transition amplitudes. The fixed axial
 # scalar is appended to the smaller dual after projecting out the A six-spin RDM.
 ax=a.remove(ax);ax/=np.linalg.norm(ax)
 n=sum(k.size for k in rest)+1
 offsets=np.cumsum([0]+[p.size for p in rest])
 def take(w):
  return np.concatenate([p.take(w) for p in rest]+[np.array([np.vdot(ax,w)])])
 def put(v):
  w=v[-1]*ax
  for p,l,r in zip(rest,offsets,offsets[1:]):p.put(v[l:r],w)
  return w
 h=a.remove(h);g=take(h);print('setup',n,'norm',np.linalg.norm(h),np.linalg.norm(g),'seconds',time.monotonic()-t,flush=True)
 def act(v):return take(a.remove(put(v)))
 y=np.zeros_like(g);res=g.copy();pp=res.copy();r0=rr=np.vdot(res,res).real
 for k in range(it):
  q=act(pp);d=np.vdot(pp,q).real;al=rr/d;y+=al*pp;res-=al*q
  rn=np.vdot(res,res).real
  if k%10==0 or k==it-1:
   w=h-a.remove(put(y));score=np.vdot(w,h).real
   print('CG',k,'rr',np.sqrt(rn),'norm',np.linalg.norm(w),'score',score,'sec',time.monotonic()-t,flush=True)
   tmp=folder/'tangent-writing.npy';np.save(tmp,w);tmp.replace(folder/'tangent-vector.npy')
  if rn<1e-25:break
  pp=res+(rn/rr)*pp;rr=rn

if __name__=='__main__':
 q=argparse.ArgumentParser();q.add_argument('folder',type=Path);q.add_argument('--iterations',type=int,default=220);q.add_argument('--cut',type=float,default=2e-9)
 a=q.parse_args();run(a.folder,a.iterations,a.cut)
