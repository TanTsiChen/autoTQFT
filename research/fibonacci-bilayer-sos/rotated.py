"""Rotation-averaged strips with independent horizontal/vertical correlations."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
import numpy as np
from scipy.optimize import minimize
from scipy.sparse.linalg import eigsh
from bilayer import clean,cluster, matrix, moved, physical,site
from redistribute import family

def shape_part(k):
    if len(k)!=2:
        return None,0
    i,j=k
    ya,xa=divmod(i//2,3);yb,xb=divmod(j//2,3)
    horizontal=ya==yb and xa!=xb
    vertical=xa==xb and ya!=yb
    if not (horizontal or vertical):
        return None,0
    group=2 if i%2!=j%2 else i%2
    return group,1 if horizontal else -1

def split(params):
    if len(params)!=8 or any(not isinstance(v,F) for v in params):
        raise ValueError('need five isotropic fractions and three signed axial weights')
    h=physical()
    fraction=[*params[:5],F(1)]
    iso={k:c*fraction[family(k)] for k,c in h.items()}
    extra=Counter()
    for k in h:
        j,sgn=shape_part(k)
        if j is not None: extra[k]=params[5+j]*sgn
    anti=clean(extra)
    acc=Counter()
    for angle in range(4):
        acc.update(moved(anti,rotate=angle))
    if clean(acc):
        raise ValueError('axial perturbation does not cancel in the rotation average')
    hrem=clean({k:c-iso[k] for k,c in h.items()})
    parts=[cluster(range(l,18,2),{k:c for k,c in hrem.items() if all(i%2==l for i in k)},False)
           for l in (0,1)]
    oriented=Counter(iso)
    oriented.update(extra)
    sup=[site(x,y,l) for x,y,l in product(range(3),range(2),range(2))]
    parts.append(cluster(sup,clean(oriented)))
    # Average four rotations of every translated strip. Each rotation has
    # the same ground energy, and the average contains nine strips in total.
    return parts,F(0)

def opt():
    zero=[F(0)]*8
    def make(xs):
        parts,_=split(xs)
        return [matrix(d,t).numeric() for d,t,_ in parts]
    base=make(zero)
    ds=[]
    for i in range(8):
        x=zero.copy();x[i]=F(1)
        ds.append([u-v for u,v in zip(make(x),base)])
    v0=[np.random.default_rng(792).normal(size=h.shape[0]) for h in base]
    def f(x):
        val=0.;g=np.zeros(8)
        for j,(h,n) in enumerate(zip(base,(1,1,9))):
            op=h+sum(x[i]*m[j] for i,m in enumerate(ds) if m[j].nnz)
            e,v=eigsh(op,k=1,which='SA',tol=8e-10,v0=v0[j]);v=v[:,0]
            val+=n*e[0];g+=n*np.array([np.vdot(v,m[j] @ v).real for m in ds])
        print(f'{val:.10f}  '+' '.join(f'{z:.8f}' for z in x),flush=True)
        return -val,-g
    seed=np.array([.0513,.0498,.0217,.2588,.2031,0.,0.,0.])
    res=minimize(f,seed,method='L-BFGS-B',jac=True,
                 bounds=[(-.25,1)]*5+[(-.3,.3)]*3,
                 options=dict(maxiter=38,maxls=12,ftol=1e-8))
    print(res.message,res.fun,res.x,flush=True)

if __name__=='__main__': opt()
