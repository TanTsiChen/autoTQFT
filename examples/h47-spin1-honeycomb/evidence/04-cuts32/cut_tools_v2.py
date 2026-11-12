"""Batching revision of cut_tools: same exact mapping and purity conventions."""
from cut_tools import *

def coefficient_block(W,ind,columns,amplitudes,region,N,q,pair_batch=262144):
 region=sorted(region);comp=[i for i in range(32) if i not in region]
 li=embed(digits(len(region),q),region);ri=embed(digits(len(comp),N-q),comp)
 F=np.empty((len(li),len(ri),W.shape[1]),np.complex128)
 rows_per_batch=max(1,pair_batch//max(1,len(ri)))
 for a in range(0,len(li),rows_per_batch):
  for b in range(0,len(ri),pair_batch):
   codes=li[a:a+rows_per_batch,None]+ri[None,b:b+pair_batch]
   ranks=np.searchsorted(ind,codes)
   assert np.all(ranks<len(ind)) and np.array_equal(ind[ranks],codes)
   cols=columns[ranks];assert np.all(cols>=0)
   F[a:a+rows_per_batch,b:b+pair_batch]=amplitudes[ranks,None]*W[cols]
 return F
