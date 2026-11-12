from honeycomb_tools import *
from equal_ladder_fast import action
from itertools import product
rng=np.random.default_rng(74105);out=[]
for L,N,ks in [((2,2),4,list(product(range(2),range(2)))),((3,2),6,[(0,0),(1,1)]),((3,3),6,[(0,0),(1,2)])]:
    d=definition(L=L);H=Hamiltonian(interpret(d));M=2*L[0]*L[1];space=H.translations([0,1],charges=[[0,1,2]]*M,target=[N])
    _,_,T,_=literal(d);discard_bound=float(np.sum(abs(T[(abs(T)>0)&(abs(T)<=1e-15)])))
    for k in ks:
      native,c=space.sector(k);fast=action(d,c,N);V=rng.normal(size=(fast.shape[0],3))+1j*rng.normal(size=(fast.shape[0],3));V/=np.linalg.norm(V,axis=0);err=np.linalg.norm(fast @ V-native @ V);assert err<1e-10
      timings=[]
      for op in [native,fast]:
        op @ V[:,0];t=time.perf_counter()
        for _ in range(10):op @ V[:,0]
        timings.append((time.perf_counter()-t)/10)
      hdef=abs(np.vdot(V[:,0],fast @ V[:,1])-np.vdot(fast @ V[:,0],V[:,1]));out.append({'L':L,'N':N,'k':k,'dimension':fast.shape[0],'native_fast_error':err,'Hermitian_bilinear_error':hdef,'native_seconds_per_action':timings[0],'fast_seconds_per_action':timings[1],'ratio':timings[0]/timings[1],'coefficient_entry_roundoff_bound_if_thresholded':discard_bound})
      print('AUDIT',out[-1],flush=True)
dump('fast_action_audit.json',{'scope':'No eigensolve; native action and physical orbit coordinates retained. Tiny folded coefficient roundoff, if any, bounded explicitly.','checks':out})
