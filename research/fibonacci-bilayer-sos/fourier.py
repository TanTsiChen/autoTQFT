"""Fourier-mode interlayer squares with independently chosen positive weights."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
import math
import numpy as np
from scipy.optimize import minimize
from scipy.sparse.linalg import eigsh
from bilayer import cluster, clean, matrix, physical, site

STARS=[[(0,0)],[(1,0),(2,0),(0,1),(0,2)],[(1,1),(1,2),(2,1),(2,2)]]
TRANSFER=(F(1),F(1,4),F(1,16))

def quadratic(layer,star):
    """Ordered J_i.J_j Fourier Gram, including its same-site constant."""
    s=F(1,2) if layer else F(3,2)
    terms=Counter()
    shift=F(0)
    for x,y in product(range(3),repeat=2):
        for u,v in product(range(3),repeat=2):
            c=sum(F(1) if (kx*(u-x)+ky*(v-y))%3==0 else F(-1,2)
                  for kx,ky in STARS[star])/9
            if (x,y)==(u,v):
                shift+=c*s*(s+1)
            else:
                key=tuple(sorted([site(x,y,layer),site(u,v,layer)]))
                terms[key]+=c
    return clean(terms),shift

def validate_transfer():
    terms=physical()
    couples={k:c for k,c in terms.items() if len(set(i%2 for i in k))==2}
    xmap={}
    for x,y,u,v in product(range(3),repeat=4):
        c=F(0)
        for f,star in zip(TRANSFER,STARS):
            c+=f*sum(F(1) if (kx*(u-x)+ky*(v-y))%3==0 else F(-1,2) for kx,ky in star)/9
        if c:
            xmap[tuple(sorted([site(x,y,0),site(u,v,1)]))]=c
    if xmap!=couples:
        raise ValueError('Fourier transfer does not reconstruct every physical cross bond')

def split(weights):
    validate_transfer()
    if len(weights)!=3 or any(not isinstance(w,F) or w<=0 for w in weights):
        raise ValueError('three positive rational mode weights required')
    h=physical();parts=[];shift=F(0)
    for l in (0,1):
        terms=Counter({k:c for k,c in h.items() if all(i%2==l for i in k)})
        for star,(w,f) in enumerate(zip(weights,TRANSFER)):
            alpha=w if l==0 else f*f/(4*w)
            q,offset=quadratic(l,star)
            for k,c in q.items():
                terms[k]-=alpha*c
            shift-=alpha*offset
        parts.append(cluster(range(l,18,2),clean(terms),False))
    return parts,shift

def layer_spin(layer):
    terms,offset=quadratic(layer,0)
    return {k:9*c for k,c in terms.items()},9*offset

def collective(weights):
    # Resolve the nine layer momenta first. A separate SU(2) coupling handles
    # the uniform mode, and permits compensation for the different spin sectors.
    validate_transfer()
    if len(weights)!=2 or any(not isinstance(w,F) or w<=0 for w in weights):
        raise ValueError('two positive nonuniform-mode weights required')
    h=physical()
    parts=[]
    shift=F(0)
    for l in (0,1):
        terms=Counter({k:c for k,c in h.items() if all(i%2==l for i in k)})
        for star,w in enumerate(weights,1):
            f=TRANSFER[star]
            alpha=w if l==0 else f*f/(4*w)
            q,offset=quadratic(l,star)
            for k,c in q.items():
                terms[k]-=alpha*c
            shift-=alpha*offset
        parts.append(cluster(range(l,18,2),clean(terms),False))
    return parts,shift

def optimize():
    h=physical()
    hs=[];ops=[];offsets=[]
    for layer in (0,1):
        support=range(layer,18,2)
        d,t,_=cluster(support,{k:c for k,c in h.items() if all(i%2==layer for i in k)},False)
        hs.append(matrix(d,t).numeric())
        qs=[];cs=[]
        for j in range(3):
            q,c=quadratic(layer,j)
            d,t,_=cluster(support,q,False)
            qs.append(matrix(d,t).numeric());cs.append(float(c))
        ops.append(qs);offsets.append(cs)
    vs=[np.random.default_rng(361).normal(size=h.shape[0]) for h in hs]
    count=0
    def obj(x):
        nonlocal count
        count+=1
        aa=(np.exp(x),np.array(TRANSFER,dtype=float)**2/(4*np.exp(x)))
        value=0.
        grad=np.zeros(3)
        for l,(h,cs,ops_l,a) in enumerate(zip(hs,offsets,ops,aa)):
            work=h-sum(m*v for m,v in zip(a,ops_l))
            # An independent starting vector at every step permits spin/momentum switches.
            en,vec=eigsh(work,k=1,v0=vs[l],which='SA',tol=3e-10)
            v=vec[:,0]
            value+=en[0]-np.dot(a,cs)
            exp=np.array([v.conj() @ (op @ v) for op in ops_l]).real+cs
            grad+=(-1 if l==0 else 1)*a*exp
        print(f'{count}: {value:.10f}  weights {aa[0]}',flush=True)
        return -value,-grad
    seed=np.log(np.array(TRANSFER,dtype=float)*.255)
    res=minimize(obj,seed,method='L-BFGS-B',jac=True,bounds=[(-5.,2.),(-7.,1.),(-9.,-1.)],
                 options=dict(maxiter=45,maxls=12,ftol=1e-10,gtol=5e-6))
    print(res.message, np.exp(res.x),res.fun,flush=True)

if __name__=='__main__':
    optimize()
