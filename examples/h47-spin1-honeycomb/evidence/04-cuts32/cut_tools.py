"""Streamed, untruncated charge-block spatial purity at fixed N.
Specialization avoids generic full-support graph/sort construction at 49.7M rows.
It is qualified against public vectors.schmidt_blocks and entropy on N=2 random
full-C3 states on the SAME 32 sites; it does not solve a different spectrum.
"""
import json, time, gc
from pathlib import Path
from functools import lru_cache
import numpy as np
from autotqft.numerical import records
OLD=Path('data/03-charge32')
def dump(path,value):
 with Path(path).open('x') as f:json.dump(records.json_values(value),f,indent=2,allow_nan=False);f.write('\n')
def unpack(x):
 if isinstance(x,dict):
  if set(x)=={'real','imag'}:return complex(x['real'],x['imag'])
  return {k:unpack(v) for k,v in x.items()}
 if isinstance(x,list):return [unpack(v) for v in x]
 return x
def read(path):return unpack(json.loads(Path(path).read_text()))
@lru_cache(None)
def digits(m,n):
 if n<0 or n>2*m:return np.empty(0,np.int64)
 if m==0:return np.array([0],np.int64)
 return np.concatenate([d*3**(m-1)+digits(m-1,n-d) for d in range(3)])
def embed(codes,sites,M=32):
 ans=np.zeros(len(codes),np.int64)
 for k,i in enumerate(sites):ans+=((codes//3**(len(sites)-1-k))%3)*3**(M-1-i)
 return ans
def coefficient_block(W,ind,columns,amplitudes,region,N,q,pair_batch=262144):
 region=sorted(region);comp=[i for i in range(32) if i not in region]
 li=embed(digits(len(region),q),region);ri=embed(digits(len(comp),N-q),comp)
 F=np.empty((len(li),len(ri),W.shape[1]),np.complex128)
 # Each (left,right) product occurs once, irrespective of the state amplitudes.
 # Chunk Cartesian rows, also when the complement is longer than pair_batch.
 for a in range(len(li)):
  for b in range(0,len(ri),pair_batch):
   codes=li[a]+ri[b:b+pair_batch];ranks=np.searchsorted(ind,codes)
   assert np.all(ranks<len(ind)) and np.array_equal(ind[ranks],codes)
   cols=columns[ranks];assert np.all(cols>=0)
   F[a,b:b+pair_batch]=amplitudes[ranks,None]*W[cols]
 return F

def tensor(F):
 A=np.ascontiguousarray(F[:,:,0]);B=np.ascontiguousarray(F[:,:,1]);nl,nr=A.shape
 if nl<=nr:
  D={(0,0):A @ A.conj().T,(0,1):A @ B.conj().T,(1,1):B @ B.conj().T};D[1,0]=D[0,1].conj().T
  entry=lambda a,b,c,d:np.einsum('ij,ji->',D[a,b],D[c,d])
 else:
  D={(0,0):A.conj().T @ A,(0,1):A.conj().T @ B,(1,1):B.conj().T @ B};D[1,0]=D[0,1].conj().T
  entry=lambda a,b,c,d:np.einsum('ij,ji->',D[b,c],D[d,a])
 T=np.empty((2,2,2,2),complex)
 for a,b,c,d in np.ndindex(T.shape):T[a,b,c,d]=entry(a,b,c,d)
 return T

def contract(T,c):return np.einsum('a,b,c,d,abcd->',c,c.conj(),c,c.conj(),T)
def direct_purity(F,c):
 M=np.einsum('ijq,q->ij',F,c);R=M @ M.conj().T if M.shape[0]<=M.shape[1] else M.conj().T @ M
 return float(np.vdot(R,R).real)
