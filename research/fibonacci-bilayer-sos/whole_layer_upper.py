"""Exact variational energy of a translation-invariant two-layer state and its first Krylov correction."""
import argparse
from fractions import Fraction as F
import json
import math
from pathlib import Path
import numpy as np
from scipy.sparse.linalg import eigsh

from bilayer import ROOT,periodic_terms
from certificate import sha,save
from full_layer_trial import orbit,integer_action,numeric,bare_layers,integer_matvec
from rectangular_tori import instance


def product_quotient(parts,den,metric,q):
    if parts[1].nnz or parts[3].nnz:
        raise ValueError('trial momenta must have real characters')
    x,y=q[:,0],q[:,1]
    h,i=integer_matvec((parts[0],parts[2]),q)
    z=sum((int(a)**2+int(b)**2)*int(w) for a,b,w in zip(x,y,metric))
    e=sum(int(a)*int(b)+int(c)*int(d) for a,b,c,d in zip(x,h,y,i))
    return F(e,den*z),z


def prepare(d,h,basis):
    parts,den,metric=integer_action(d,h,basis,(0,0))
    hh=numeric(parts,den,metric)
    rng=np.random.default_rng(903)
    e,v=eigsh(hh,k=1,v0=rng.standard_normal(len(metric)),which='SA',tol=4e-13)
    v=v[:,0]/np.sqrt(metric)
    q=np.rint(np.column_stack((v.real,v.imag))*(2**29/np.max(abs(v)))).astype(np.int32)
    return q


def spin_correlators(d,basis,q,scale,momentum=(0,0)):
    """Exact translation-averaged spin correlations in a central-weight trial.

    Correlator matrices use <u|J_i^mu J_j^nu|u>. Independent global rotation
    averages make them isotropic: delta(mu,nu) times <J_i . J_j>/3.
    """
    vals=[]
    for z in range(12):
        dx,dy=z%3,z//3
        if z==0:
            vals.append(F(d*d-1,4))
            continue
        h={}
        for x in range(3):
            for y in range(4):
                a=x+3*y;b=(x+dx)%3+3*((y+dy)%4)
                key=tuple(sorted((a,b)))
                h[key]=h.get(key,F(0))+F(1,12)
        parts,den,w=integer_action(d,h,basis,momentum)
        e,zq=product_quotient(parts,den,w,q)
        if zq!=scale: raise ValueError('different norm in a spin correlation')
        vals.append(e)
    return vals


def interaction_energy(d,basis,q,h0,correlations,c,side):
    """Half the expectation of [V,[H_layer,V]] on the twirled product trial."""
    def weight(i,j):
        ci,cj=(c[i],c[j]) if side==0 else ([v[i] for v in c],[v[j] for v in c])
        v=[a-b for a,b in zip(ci,cj)]
        return sum(v[u]*v[w]*correlations[relative(u,w)] for u in range(12)
                   for w in range(12))/3
    pairs={tuple(sorted((i,j))):weight(i,j) for i in range(12) for j in range(i+1,12)}
    # Correlations are large rational quotients. Keep these coefficients
    # outside the integer matrix builder by taking each translation orbit
    # separately and combining its rational expectation afterwards.
    terms={}
    for key,a in h0.items():
        diff=sum(pairs[i,j] for idx,i in enumerate(key) for j in key[idx+1:])
        terms[key]=-a*diff*(1 if len(key)==2 else F(1,2))
    from rectangular_tori import remap
    maps=[[(j%3+x)%3+3*((j//3+y)%4) for j in range(12)] for x in range(3) for y in range(4)]
    value=F(0)
    while terms:
        k=next(iter(terms));coef=terms[k]
        orbit_terms={}
        for mapping in maps:
            part=remap({k:F(1)},mapping)
            for pair,sgn in part.items():
                if pair in orbit_terms and orbit_terms[pair]!=sgn:
                    raise ValueError('inconsistent orientation under translations')
                orbit_terms[pair]=sgn
        for key,sgn in orbit_terms.items():
            if terms.pop(key)!=sgn*coef: raise ValueError('noninvariant double commutator')
        if coef:
            parts,den,w=integer_action(d,orbit_terms,basis,(0,0))
            expectation,_=product_quotient(parts,den,w,q)
            value+=coef*expectation
    return value


def layer_residual(d,h,basis,q):
    parts,den,w=integer_action(d,h,basis,(0,0))
    e,z=product_quotient(parts,den,w,q)
    hr,hi=integer_matvec((parts[0],parts[2]),q)
    # Every metric is a product of 2, 3 and orbit factors, so the common
    # integer multiple permits an exact norm of the residual without per-site Fractions.
    cm=math.lcm(*map(int,np.unique(w)))
    sum2=sum((int(a)**2+int(b)**2)*(cm//int(s)) for a,b,s in zip(hr,hi,w))
    variance=F(sum2,den**2*z*cm)-e**2
    if variance<0: raise ValueError('negative exact variance')
    up=math.isqrt((variance.numerator<<120)//variance.denominator)+1
    return F(up,1<<60)


def transfer():
    h=periodic_terms(instance(3))
    mat=[[F(h.get(tuple(sorted((2*i,2*j+1))),0)) for j in range(12)] for i in range(12)]
    if any(sum(row)!=1 or min(row)<0 for row in mat):
        raise ValueError('wrong interlayer transfer')
    return mat


def relative(i,j):
    return (j%3-i%3)%3+3*((j//3-i//3)%4)


def energy_upper(folder,build):
    # The variational state rho in the product algebra is the tensor product of
    # independently twirled layer kets. The second trial direction V rho^(1/2)
    # has norm squared Tr(rho V^2) and overlaps H rho^(1/2) by precisely that
    # amount. Terms from H_A and H_B contain one spin expectation on the other layer.
    if build:
        folder.mkdir(exist_ok=False)
        save(folder/'model.json',instance(3))
    if json.loads((folder/'model.json').read_bytes())!=instance(3):
        raise ValueError('wrong Hamiltonian')
    cert={} if build else json.loads((folder/'witness.json').read_bytes())
    corr=[];total=F(0)
    details={}
    for name,d,h in zip(('A','B'),(4,2),bare_layers()):
        basis=orbit(d)
        path=folder/f'{name}.npy'
        if build:
            np.save(path,prepare(d,h,basis));cert[name]=sha(path)
        if sha(path)!=cert[name]: raise ValueError('changed trial')
        q=np.load(path,allow_pickle=False)
        if q.dtype!=np.int32 or q.shape!=(len(basis[0]),2): raise ValueError('bad trial')
        parts,den,metric=integer_action(d,h,basis,(0,0))
        e,n=product_quotient(parts,den,metric,q)
        v=spin_correlators(d,basis,q,n)
        details[name]=dict(energy=str(e),norm=str(n),correlations=list(map(str,v)))
        corr.append(v);total+=e
        print(f'{name} exact Rayleigh {float(e):.12f}',flush=True)
    c=transfer()
    v2=sum(c[i][j]*c[p][q]*corr[0][relative(i,p)]*corr[1][relative(j,q)]
           for i in range(12) for j in range(12) for p in range(12) for q in range(12))/3
    if v2<=0: raise ValueError('vanishing interlayer correction')
    # For an exchange of spin 3/2 with spin 1/2 the endpoints are -5/4 and
    # 3/4. The nonnegative coefficients of V sum to 12. Thus V^3 <= 9 V^2
    # and ||V|| <= 15. Twirling leaves H_A,H_B and their residual norms invariant.
    comm=F(0);res=F(0)
    for idx,(d,name,h) in enumerate(zip((4,2),('A','B'),bare_layers())):
        basis=orbit(d);q=np.load(folder/f'{name}.npy',allow_pickle=False)
        comm+=interaction_energy(d,basis,q,h,corr[1-idx],c,idx)
        res+=layer_residual(d,h,basis,q)
    # Tr(rho V H0 V) = e <V²> + <[V,[H0,V]]>/2 + Re <V² (H0-e)>.
    # Cauchy-Schwarz bounds the last term by 15 sqrt(<V²>) res.
    sqrt_v=F(math.isqrt((v2.numerator<<120)//v2.denominator)+1,1<<60)
    cap=total+9+(comm+15*sqrt_v*res)/v2
    # rho^(1/2) and V rho^(1/2) are orthogonal. Minimize the Rayleigh form
    # on rho^(1/2)+a V rho^(1/2) with an explicit rational a for replay.
    guess=-(2/(float(cap-total)+math.sqrt(float(cap-total)**2+4*float(v2))))
    a=F(guess).limit_denominator(10**9)
    upper=(total+2*a*v2+a*a*v2*cap)/(1+a*a*v2)
    rec=dict(model=sha(folder/'model.json'),conditions=sha(ROOT/'input/physical_conditions.json'),
             scope='global-ground-energy',shape=[3,4],units='total/J_ref',
             layers=details,product=str(total),v_squared=str(v2),second_upper=str(cap),
             half_double_commutator=str(comm),product_residual_upper=str(res),
             coefficient=str(a),upper=str(upper))
    if build:
        save(folder/'witness.json',cert);save(folder/'proposal.json',rec)
    else:
        if rec!=json.loads((folder/'proposal.json').read_bytes()): raise ValueError('replay mismatch')
        save(folder/'receipt.json',rec)
    print('product',float(total),'variance of V',float(v2),'corrected upper',float(upper),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=('build','verify'));p.add_argument('folder',type=Path)
    a=p.parse_args();energy_upper(a.folder,a.mode=='build')
