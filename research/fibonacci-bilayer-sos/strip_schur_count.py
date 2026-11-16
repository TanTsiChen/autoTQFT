"""Certified spectral counts for the complete 3x4 reference layer."""
import argparse
from fractions import Fraction as F
import json
from pathlib import Path
import numpy as np
from scipy.linalg import eigh
from bilayer import ROOT,matrix
from certificate import sha,save
from rectangular_tori import instance,layer_split
from strip_index import local_spectrum
from four_row_bound import component_rows,all_weights,audit_weight_vectors,grams,downward


def audit_dense(h):
    try:
        v,x=eigh(h,driver='evd',overwrite_a=False,check_finite=False)
    except np.linalg.LinAlgError:
        v,x=eigh(h,driver='evr',overwrite_a=False,check_finite=True)
    n=len(v)
    if not np.all(np.isfinite(v)) or not np.all(np.isfinite(x)):
        raise ValueError('nonfinite eigensystem')
    eps=np.linalg.norm(x.conj().T @ x-np.eye(n),'fro')+20*n*n*2**-53
    rho=np.linalg.norm(h @ x-x*v,'fro')+64*n*n*2**-53*(1+np.max(abs(v)))
    if eps>.01: raise ValueError('incomplete dense eigenframe')
    return v,(rho+2*max(abs(v))*eps)/(1-eps)+1e-10


def count(folder,source,build):
    alpha=F(3,176)
    if build:
        folder.mkdir(parents=True,exist_ok=False)
        save(folder/'model.json',instance(3))
    if json.loads((folder/'model.json').read_bytes())!=instance(3):
        raise ValueError('different model instance')
    seed=json.loads((source/'enriched-verify.json').read_bytes())
    if (seed['model']!=sha(folder/'model.json') or seed['conditions']!=sha(ROOT/'input/physical_conditions.json')
        or seed['alpha']!=str(alpha) or seed['cut']!=-8.45):
        raise ValueError('different reference operator')
    states,records=local_spectrum(source/'local-bands',alpha,'verify')
    for k in range(3):
        if sha(source/'local-bands'/f'local-{k}0.npz')!=seed['frame_sha256'][str(k)]:
            raise ValueError('different strip frame')
    _,terms,shift,_=layer_split(3,alpha,'3x3')
    slots=component_rows(states,records,matrix((4,)*9,terms[0]).numeric(),-8.445)
    cols=audit_weight_vectors(all_weights(states,slots),terms[0],records)
    a,b,entries,_,err=grams(cols,True)
    t=-8.45
    uncertainty=max(r[3] for r in records)
    if min(np.min(abs(r[0]-t)) for r in records)<uncertainty+1e-9:
        raise ValueError('ambiguous strip cutoff')
    levels=np.concatenate([np.full(len(u[3]),u[2]) for u in entries])
    take=levels<t
    w=t-levels[take]+uncertainty+1e-9
    root=np.sqrt(w[:,None]*w[None,:])
    p=a[np.ix_(take,take)]*root;pp=b[np.ix_(take,take)]*root
    if np.max(abs(pp-pp.conj().T))>1e-8: raise ValueError('opposite-strip Gram is not Hermitian')
    loss=4*max(w)*(2*err+err*err+len(w)*4e-11)+1e-8
    eigbounds=[]
    for k,phase in enumerate((1,1j,-1,-1j)):
        g=np.diag(w)+phase*p+phase.conjugate()*p.conj().T+(phase**2).real*(pp+pp.conj().T)/2
        vals,derr=audit_dense(g)
        lowers=4*(t-1e-10)-vals[::-1]-loss-derr
        # All coordinates outside the deficit range have H >= 4t in the comparison.
        eigbounds.append(np.minimum(4*(t-1e-10),lowers))
        print('full A counting lower bounds, vertical k',k,np.round(eigbounds[-1][:8],7),flush=True)
    floors=sorted(float(v) for ee in eigbounds for v in ee[:48])
    baseline=[str(downward(q)) for q in floors[:48]]
    record=dict(model=seed['model'],conditions=seed['conditions'],shape=[3,4],
                operator='A-layer corrected exchange and chirality, no scalar shift',
                alpha=str(alpha),scope='all total spin and lattice momentum',cut=t,
                threshold_for_omitted=str(downward(4*(t-1e-10))),overlap_error=loss,
                central_eigenvalue_lowers=baseline,
                vertical_blocks=[[str(downward(v)) for v in row[:48]] for row in eigbounds],
                source=sha(source/'enriched-verify.json'))
    if build: save(folder/'construction.json',record)
    else:
        old=json.loads((folder/'construction.json').read_bytes())
        if old['central_eigenvalue_lowers']!=baseline or old['source']!=record['source']:
            raise ValueError('spectral count disagrees on replay')
        save(folder/'receipt.json',record)
    print('first complete A lower eigenvalue bounds',baseline[:5],flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=('build','verify'));p.add_argument('folder',type=Path);p.add_argument('source',type=Path)
    a=p.parse_args();count(a.folder,a.source,a.mode=='build')
