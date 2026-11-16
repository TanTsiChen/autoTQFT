"""Certified backward-error enclosures for the complete product reference frame.

Binary64 inputs are interpreted exactly. Matrix product error bounds use
absolute sums and the standard gamma_n bound, with outward scalar margins.
"""
import argparse,json,time
from pathlib import Path
from fractions import Fraction as F
import numpy as np
from scipy.sparse import diags
from bilayer import matrix,physical,transform,MODEL_SHA
from gram import characters
from fourier_band import Band
from layer_product import WEIGHTS
from fourier import split
from tangent_certificate import digest

def gamma(n):
    u=2.**-53
    if n*u>=.01:raise ValueError('dot too long for declared error bound')
    return n*u/(1-n*u)

def up(a):
    # Scalar arithmetic and reductions of nonnegative terms are covered by
    # the explicit margins in their callers. Include a final outward slack.
    return float(np.nextafter(float(a)*(1+2e-11)+1e-21,np.inf))

def fro(a):
    if not a.size:return 0.
    return up(float(np.linalg.norm(a.ravel()))*(1+gamma(8*a.size)))

def matrix_bound(a):
    if not a.size:return 0.
    return up(np.sqrt(np.max(abs(a).sum(axis=1))*np.max(abs(a).sum(axis=0)))*(1+gamma(8*max(a.shape))))

def audit(side,folder):
    start=time.monotonic();band=Band(side,folder);tot=0;logs=[]
    for m in range(-9,10,2):
        act=matrix(band.ds,band.ref,m);states,frames=band.coords(m)
        pmat=act.numeric()
        # Act.normalized entries use the exact integer coefficients and
        # positive square roots of the diagonal metric. The each-entry
        # relative error is covered by gamma_32 on real and imaginary parts.
        absrows=np.asarray(abs(pmat).sum(axis=1)).ravel();L=up(max(absrows,default=0.)*(1+gamma(32)))
        rows=max(np.diff(pmat.indptr),default=0)
        for k in range(9):
            V=band.basis[m,k];e=band.E[m,k];n=len(e);f=frames[k]
            if V.shape!=(n,n) or f.shape[1]!=n or not np.all(np.isfinite(V)) or not np.all(np.isfinite(e)):
                raise ValueError('incomplete or nonfinite frame')
            tot+=n
            if not n:continue
            # Momentum frames have disjoint column supports and at most nine
            # unit phases per column. Check the defining exact labels rather
            # than trusting trigonometric calls at certificate verification.
            if max(np.diff(f.indptr),default=0)>9:raise ValueError('orbit too long')
            h=(f.conj().T @ pmat @ f).tocsr()
            rown=max(np.diff(h.indptr),default=0)
            a=matrix_bound(V);normV=fro(V)
            C=V.conj().T @ V
            C.flat[::n+1]-=1
            # gamma times || |V| ||_2 * ||V||_F bounds the Frobenius error
            # in each full Gram matrix, without summing n^2 absolute errors.
            orth=up(fro(C)+gamma(8*n+8)*a*normV)
            # Coefficient and Fourier multiplication error in the complete
            # compressed operator, then sparse matrix times the dense frame.
            herr=up(9*max(1,L)*gamma(8*9*max(rows,1)+160))
            residual=up(fro(h @ V-V*e)+herr*normV+
                        (9*max(1,L)*gamma(8*rown+20)+max(abs(e))*gamma(12))*normV)
            if orth>=1e-6 or residual>=.00002:raise ValueError(('reference frame failed',side,m,k,orth,residual))
            logs.append(dict(m=m,k=k,n=n,orth=orth,residual=residual,max_abs_energy=up(max(abs(e))),
                             file=digest(folder/f'{band.prefix}-{m}-{k}.npz')))
        print('verified reference',side,m,'blocks',len(logs),'seconds',time.monotonic()-start,flush=True)
    expected=sum(len(matrix(band.ds,{},m).states) for m in range(-9,10,2))
    if tot!=expected:raise ValueError('incomplete magnetic space')
    # The exact orthonormal polar factor lies within orth of the given V.
    # Reference diagonalization via HV-VE costs residual + 2 Emax*orth,
    # with a factor (1-orth)^(-1/2) for V inverse.
    orth=max(q['orth'] for q in logs);res=max(q['residual'] for q in logs)
    emax=max(q['max_abs_energy'] for q in logs)
    dH=up((res+2*emax*orth)/(1-orth))
    return dict(side=side,coordinates=tot,orth=orth,residual=res,max_abs_energy=emax,
                reference_error=dH,blocks=logs)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('folder',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
    result=[audit(j,a.folder) for j in (0,1)]
    z=dict(model=MODEL_SHA,weights=list(map(str,WEIGHTS)),sides=result)
    dest=a.output/'band-audit.json'
    dest.write_text(json.dumps(z,indent=2)+'\n')
    print('reference operator errors',[q['reference_error'] for q in result],flush=True)
