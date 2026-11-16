"""Variational Rayleigh energies on the complete A and B layers of the 3x4 torus."""
import argparse
from fractions import Fraction as F
from itertools import product
import json
import math
from pathlib import Path
import time

import numpy as np
from scipy.sparse import coo_matrix,diags
from scipy.sparse.linalg import eigsh

from bilayer import ROOT, periodic_terms
from certificate import sha,save
from rectangular_tori import instance,remap,_COS_R,_COS_S,_SIN_R,_SIN_S


def orbit(d, magnetic=0):
    """Generate a complete magnetic weight from two six-site halves."""
    n=12
    powers=np.array([d**j for j in range(n-1,-1,-1)],dtype=np.int32)
    half=np.arange(d**6,dtype=np.int32)
    weight=sum((half//(d**j))%d for j in range(6))
    sets=[half[weight==j] for j in range(6*(d-1)+1)]
    target=6*(d-1)-magnetic
    if not 0 <= target <= 12*(d-1):
        raise ValueError('magnetic weight outside the layer')
    states=np.sort(np.concatenate([(a[:,None]*d**6+sets[target-j]).ravel()
                    for j,a in enumerate(sets) if 0 <= target-j < len(sets)]))
    digits=np.column_stack([(states//p)%d for p in powers]).astype(np.int8)
    group=list(product(range(3),range(4)))
    moved=[]
    for x,y in group:
        dst=[(j%3+x)%3+3*((j//3+y)%4) for j in range(n)]
        moved.append(digits @ powers[dst])
    moved=np.array(moved)
    reps=np.flatnonzero(moved.min(axis=0)==states)
    pos=np.full(d**12,-1,np.int32)
    arg=np.full(d**12,-1,np.int8)
    for t in reversed(range(12)):
        dest=moved[t,reps]
        pos[dest]=np.arange(len(reps),dtype=np.int32)
        arg[dest]=t
    if np.any(pos[states]<0) or not np.array_equal(moved[arg[states],reps[pos[states]]],states):
        raise ValueError('incomplete translation orbits')
    stabilizer=moved[:,reps]==states[reps]
    size=12//stabilizer.sum(axis=0)
    if sum(size)!=len(states):
        raise ValueError('incorrect orbit normalization')
    return states[reps],digits[reps].astype(np.int64),powers,pos,arg,stabilizer,size


def integer_action(d, terms, basis, k):
    """Compute H from one representative per orbit in the divided-power basis.

    For a transition from r to g(t), the orbit normalization contributes
    |orbit(r)| D(t) to the Gram entry, and its phase is the conjugate character of g.
    """
    reps,ds,powers,pos,arg,stab,size=basis
    group=list(product(range(3),range(4)))
    maps=[[(j%3+x)%3+3*((j//3+y)%4) for j in range(12)] for x,y in group]
    if any(remap(terms,t)!=terms for t in (maps[1],maps[4])):
        raise ValueError('Hamiltonian violates translation symmetry')
    phases=np.array([(k[0]*x*4+k[1]*y*3)%12 for x,y in group])
    keep=~np.any(stab&(phases[:,None]!=0),axis=0)
    lookup=np.full(len(reps),-1,np.int32)
    lookup[keep]=np.arange(sum(keep),dtype=np.int32)
    reps,ds=reps[keep],ds[keep]
    size=size[keep]
    dim=len(reps)
    norms=np.prod(np.array([[math.comb(d-1,int(a)) for a in row] for row in ds]),axis=1)
    metric=norms*size
    den=4*math.lcm(*(c.denominator for c in terms.values()))
    pair={}; signed={}
    diag=np.zeros(dim,np.int64)
    for key,coef in terms.items():
        u=int(coef*den/4)
        if len(key)==2:
            i,j=key
            pair[i,j]=u
            diag+=u*(d-1-2*ds[:,i])*(d-1-2*ds[:,j])
        else:
            i,j,l=key
            for a,b,c in ((i,j,l),(j,l,i),(l,i,j)):
                q=(min(a,b),max(a,b))
                signed.setdefault(q,[]).append((c,u if a<b else -u))
    cols=np.arange(dim,dtype=np.int32)
    rr=[cols]; cc=[cols];real=[diag*metric];imag=[np.zeros_like(diag)];angle=[np.zeros(dim,np.int8)]
    for i,j in sorted(set(pair)|set(signed)):
        chi=sum((u*(d-1-2*ds[:,l]) for l,u in signed.get((i,j),[])),np.zeros(dim,np.int64))
        for a,b,sgn in ((i,j,1),(j,i,-1)):
            use=(ds[:,a]>0)&(ds[:,b]<d-1)
            source=cols[use]
            dest=reps[use]-powers[a]+powers[b]
            tg=lookup[pos[dest]]
            if np.any(pos[dest]<0):
                raise ValueError('outside magnetic weight')
            allowed=tg>=0
            source=source[allowed]; dest=dest[allowed]; tg=tg[allowed]
            # D(dest) (d-m_a)(m_b+1) = D(src) m_a(d-1-m_b).
            amp=ds[source,a]*(d-1-ds[source,b])*metric[source]
            rr.append(tg);cc.append(source);real.append(amp*(2*pair.get((i,j),0)))
            imag.append(amp*sgn*chi[source]);angle.append((-phases[arg[dest]]%12).astype(np.int8))
    ij=(np.concatenate(rr),np.concatenate(cc))
    re,im,t=np.concatenate(real),np.concatenate(imag),np.concatenate(angle)
    del rr,cc,real,imag,angle
    def csr(values):
        m=coo_matrix((values,ij),shape=(dim,dim)).tocsr()
        m.eliminate_zeros()
        return m
    parts=[csr(re*_COS_R[t]-im*_SIN_R[t]),csr(re*_COS_S[t]-im*_SIN_S[t]),
           csr(im*_COS_R[t]+re*_SIN_R[t]),csr(im*_COS_S[t]+re*_SIN_S[t])]
    for j,m in enumerate(parts):
        if (m-((1 if j<2 else -1)*m.T)).nnz:
            raise ValueError('unnormalized orbit Gram violates exact Hermiticity')
    return parts,2*den,metric


def integer_matvec(parts, q):
    """Apply the two integral quadratures, splitting the ket when a product exceeds int64."""
    a,b=parts
    r,i=q[:,0].astype(np.int64),q[:,1].astype(np.int64)
    cap=max(int(np.max(abs(r))),int(np.max(abs(i))))
    rows=np.asarray((abs(a)+abs(b)).sum(axis=1)).ravel()
    normrow=int(max(rows))
    if normrow*cap<2**62:
        return a @ r-b @ i,a @ i+b @ r
    base=(1<<60)//max(1,normrow)
    if base<2 or cap//base*normrow>=2**62:
        raise ValueError('integer witness exceeds two-limb range')
    rh,rl=np.divmod(r,base); ih,il=np.divmod(i,base)
    return ((a @ rh-b @ ih).astype(object)*base+(a @ rl-b @ il),
            (a @ ih+b @ rh).astype(object)*base+(a @ il+b @ rl))


def exact_energy(parts,den,metric,q):
    if q.dtype!=np.int32 or q.shape!=(len(metric),2):
        raise ValueError('incorrect integral trial')
    r,i=q[:,0].astype(np.int64),q[:,1].astype(np.int64)
    out=[]
    for a,b in ((parts[0],parts[2]),(parts[1],parts[3])):
        hr,hi=integer_matvec((a,b),q)
        out.append(sum(int(x)*int(u)+int(y)*int(v) for x,y,u,v in zip(r,i,hr,hi)))
    norm=sum((int(a)**2+int(b)**2)*int(w) for a,b,w in zip(r,i,metric))
    root=math.isqrt(3<<160)
    if norm<=0:
        raise ValueError('zero trial')
    upper=F(out[0]*(1<<80)+out[1]*(root+(out[1]>0)),den*norm*(1<<80))
    return upper,dict(norm=str(norm),rational=str(out[0]),radical=str(out[1]),denominator=den)


def numeric(parts,den,metric):
    d=diags(1/np.sqrt(metric))
    return (d @ ((parts[0]+1j*parts[2])+np.sqrt(3.)*(parts[1]+1j*parts[3])) @ d/den).tocsr()


def bare_layers():
    h=periodic_terms(instance(3))
    return [{tuple(j//2 for j in k):v for k,v in h.items() if all(j%2==l for j in k)}
            for l in (0,1)]


def run(folder,build,tag):
    folder.mkdir(parents=True,exist_ok=True)
    model=folder/'model.json'
    if build and not model.exists():
        save(model,instance(3))
    if json.loads(model.read_bytes())!=instance(3):
        raise ValueError('different model')
    k=tuple(map(int,tag))
    if k not in list(product(range(3),range(4))):
        raise ValueError('wrong momentum')
    rec=dict(model=sha(model),conditions=sha(ROOT/'input/physical_conditions.json'),
             shape=[3,4],scope='global-ground-energy',energy='total/J_ref',trial={})
    upper=F(0)
    for name,d,terms,sector in zip(('A','B'),(4,2),bare_layers(),(k,(0,0))):
        begin=time.monotonic()
        basis=orbit(d)
        print(f'{name}: complete weight, {len(basis[0])} orbits',flush=True)
        parts,den,metric=integer_action(d,terms,basis,sector)
        del basis
        key=f'{name}-{sector[0]}{sector[1]}'
        path=folder/f'{key}.npy'
        if build and (name=='A' or not path.exists()):
            h=numeric(parts,den,metric)
            init=np.random.default_rng(20261114).standard_normal(len(metric))
            e,v=eigsh(h,k=1,which='SA',v0=init,tol=5e-11,return_eigenvectors=True)
            print(f'{key} Rayleigh proposal {e[0]:.12f}, residual {np.linalg.norm(h @ v[:,0]-e[0]*v[:,0]):.3g}',flush=True)
            v=v[:,0]/np.sqrt(metric)
            v=v/np.max(abs(v))*(1<<22)
            np.save(path,np.rint(np.column_stack((v.real,v.imag))).astype(np.int32))
        q=np.load(path,allow_pickle=False)
        e,record=exact_energy(parts,den,metric,q)
        upper+=e
        rec['trial'][name]=dict(momentum=sector,vector=sha(path),upper=str(e),**record)
        print(f'{key} d={len(metric)}, upper {float(e):.12f}, {time.monotonic()-begin:.1f}s',flush=True)
    rec['upper']=str(upper)
    f=folder/f'product-{tag}.json'
    if build: save(f,rec)
    else:
        if json.loads(f.read_bytes())!=json.loads(json.dumps(rec)):
            raise ValueError('trial replay mismatch')
        save(folder/f'product-{tag}-replay.json',rec)
    print('product upper',float(upper),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=('build','verify'));p.add_argument('folder',type=Path)
    p.add_argument('--momentum',default='00')
    a=p.parse_args();run(a.folder,a.mode=='build',a.momentum)
