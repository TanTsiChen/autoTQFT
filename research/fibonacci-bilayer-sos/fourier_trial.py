"""Exact variational moments of independent translation-transfer directions on the physical 3 x 4 torus."""
import argparse
from fractions import Fraction as F
import json
from pathlib import Path
import numpy as np
from scipy.linalg import eigh
from bilayer import ROOT
from certificate import save,sha
from full_layer_trial import bare_layers,orbit
from whole_layer_upper import interaction_energy,transfer,relative
from strong_residual import ordered_tensor
from low_product_lift import twirled_fluctuation,sqrt_upper
from rectangular_tori import instance


def directions():
    output=[]
    for axis in ('x','y','xy'):
        out=[]
        for i in range(12):
            row=[]
            for j in range(12):
                dx,dy=relative(i,j)%3,relative(i,j)//3
                sx=(2,-1,-1)[dx];sy=(2,0,-2,0)[dy]
                row.append(F({'x':sx,'y':sy,'xy':sx*sy}[axis],12))
            out.append(row)
        output.append(out)
    return output


def cubic(left,mid,right,ta,tb):
    ar,ai,da=ta;br,bi,db=tb
    def contract(x):
        for mat in (left,mid,right):
            x=np.tensordot(mat,x,axes=(1,0)).transpose(1,2,0)
        return x
    cr,ci=contract(br),contract(bi)
    # The off-diagonal cubic expectation can be complex. Real coefficients
    # in the trial use only the real part of the Hermitian quadratic form.
    return F(((ar*cr-ai*ci).sum()),6*da*db)


def run(folder,source,build):
    if build:folder.mkdir(exist_ok=False);save(folder/'model.json',instance(3))
    base=json.loads((source/'receipt.json').read_bytes())
    if (json.loads((folder/'model.json').read_bytes())!=instance(3) or base['model']!=sha(folder/'model.json')
        or base['conditions']!=sha(ROOT/'input/physical_conditions.json') or base['scope']!='global-ground-energy'):
        raise ValueError('different physical instance')
    c=transfer();mats=directions();e=F(base['product']);res=F(base['product_residual_upper'])
    corr=[list(map(F,base['layers'][s]['correlations'])) for s in 'AB']
    # All directions carry nonzero disjoint layer translation characters.
    # Verify their Gram and the couplings by polarization in the exact spin correlations.
    def covariance(x,y):
        z=[[a+b for a,b in zip(u,v)] for u,v in zip(x,y)]
        return (twirled_fluctuation(z,*corr)-twirled_fluctuation(x,*corr)-twirled_fluctuation(y,*corr))/2
    norms=[twirled_fluctuation(m,*corr) for m in mats];linear=[covariance(m,c) for m in mats]
    if min(norms)<=0 or any(covariance(m,n) for i,m in enumerate(mats) for n in mats[:i]):
        raise ValueError('translation directions are not orthogonal')
    # The translation-invariant layer Hamiltonians also give vanishing mixed
    # double commutators between distinct transfer momenta.
    comm=[F(0)]*len(mats);tt=[]
    witness=json.loads((source/'witness.json').read_bytes())
    for i,(tag,d,h) in enumerate(zip('AB',(4,2),bare_layers())):
        p=source/f'{tag}.npy'
        if sha(p)!=witness[tag]:raise ValueError('different variational ket')
        q=np.load(p,allow_pickle=False);basis=orbit(d)
        for j,m in enumerate(mats):comm[j]+=interaction_energy(d,basis,q,h,corr[1-i],m,i)
        tt.append(ordered_tensor(d,q,corr[i]))
        print('exact Fourier transfer moments',tag,flush=True)
    def asint(mat,den):
        if any((t*den).denominator!=1 for row in mat for t in row):raise ValueError('nonintegral transfer scale')
        return np.array([[int(x*den) for x in row] for row in mat],dtype=object)
    ms=[asint(m,12) for m in mats];mc=asint(c,16)
    h=[[cubic(u,mc,v,*tt)/(12**2*16) for v in ms] for u in ms]
    if any(h[i][j]!=h[j][i] for i in range(3) for j in range(3)):raise ValueError('non-Hermitian cubic')
    mat=np.zeros((4,4));mat[0,1:]=mat[1:,0]=list(map(float,linear))
    mat[1:,1:]=np.array(h,float)+np.diag(list(map(float,comm)))
    _,v=eigh(mat,np.diag([1]+list(map(float,norms))))
    coeff=[F(float(x/v[0,0])).limit_denominator(10**7) for x in v[1:,0]]
    norm=sum(a*a*b for a,b in zip(coeff,norms))
    linear_energy=sum(a*b for a,b in zip(coeff,linear))
    double=sum(a*a*b for a,b in zip(coeff,comm))
    cubic_term=sum(a*b*h[i][j] for i,a in enumerate(coeff) for j,b in enumerate(coeff))
    op=F(5,4)*sum(abs(sum(coeff[k]*mats[k][i][j] for k in range(3))) for i in range(12) for j in range(12))
    resid=op*sqrt_upper(norm)*res
    upper=e+(2*linear_energy+double+cubic_term+resid)/(1+norm)
    rec=dict(model=base['model'],conditions=base['conditions'],source=sha(source/'receipt.json'),
             shape=[3,4],units='total/J_ref',scope='global-ground-energy',upper=str(upper),
             trial_coefficients=list(map(str,coeff)),norms=list(map(str,norms)),couplings=list(map(str,linear)),
             double_commutators=list(map(str,comm)),cubic=[[str(t) for t in row] for row in h],
             residual_allowance=str(resid))
    if build:save(folder/'construction.json',rec)
    else:
        if json.loads((folder/'construction.json').read_bytes())!=rec:raise ValueError('variational Fourier replay failed')
        save(folder/'receipt.json',rec)
    print('physical Fourier upper',float(upper),'coefficients',list(map(float,coeff)),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=('build','verify'))
    p.add_argument('folder',type=Path);p.add_argument('source',type=Path)
    a=p.parse_args();run(a.folder,a.source,a.mode=='build')
