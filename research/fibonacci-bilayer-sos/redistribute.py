"""Probe exact rational decompositions into two full-layer margins and residue regions."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
import numpy as np
from scipy.sparse.linalg import eigsh
from scipy.optimize import minimize
from bilayer import site, physical, clean, cluster, matrix

def family(k):
    if len(k)==3:
        return 2 if k[0]%2==0 else 4
    a,b=k
    if a%2!=b%2:
        return 5
    if a%2:
        return 3
    ya,xa=divmod(a//2,3);yb,xb=divmod(b//2,3)
    return int(xa!=xb and ya!=yb)

def partition(weights,width=2):
    # Signed terms can be redistributed. Exact reconstruction holds also
    # outside [0,1], provided every residual cluster Gram is certified.
    if len(weights)!=5:
        raise ValueError('expected five rational fractions')
    h=physical()
    coeff=[*weights,F(1)]
    residual=clean({k:c*coeff[family(k)] for k,c in h.items()})
    hleft=clean({k:c-residual.get(k,0) for k,c in h.items()})
    parts=[cluster(range(l,18,2),{k:c for k,c in hleft.items() if all(i%2==l for i in k)},False)
           for l in (0,1)]
    region=[site(x,y,l) for x,y,l in product(range(width),range(2),range(2))]
    parts.append(cluster(region,residual))
    return parts,F(0)

def optimize(width):
    # All affine matrices follow from the same exact integer coefficient map.
    def make(p):
        parts,_=partition(p,width)
        return [(matrix(d,t).numeric(),n) for d,t,n in parts]
    zero=[F(0)]*5
    base=make(zero)
    ops=[]
    for i in range(5):
        coeff=zero.copy();coeff[i]=F(1)
        ops.append([x-b for (x,_),(b,_) in zip(make(coeff),base)])
    v0=[np.random.default_rng(378).normal(size=h.shape[0]) for h,_ in base]
    def f(x):
        value=0.;gradient=np.zeros(5)
        for j,(h,n) in enumerate(base):
            op=h+sum(x[k]*ops[k][j] for k in range(5) if ops[k][j].nnz)
            e,v=eigsh(op,k=1,which='SA',v0=v0[j],tol=5e-10)
            val=v[:,0]
            value+=n*e[0]
            gradient+=n*np.array([(val.conj() @ (axes[j] @ val)).real for axes in ops])
        print(f'{value:.10f}  ' + ' '.join(f'{t:.8f}' for t in x),flush=True)
        return -value,-gradient
    initial=[.09,.085,.01,.18,.10] if width==3 else [.05,.05,.02,.10,.05]
    ans=minimize(f,initial,method='L-BFGS-B',jac=True,
                 bounds=[(-.25,.8)]*5,options={'maxiter':35,'ftol':2e-7,'maxls':12})
    print(ans.message,ans.fun,ans.x)
if __name__=='__main__':
    import sys
    optimize(int(sys.argv[1]))
