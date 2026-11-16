"""Exact spin correlations and self-energy moments of the two low A-layer trial kets."""
import argparse
from collections import Counter
from fractions import Fraction as F
import json
from pathlib import Path
import numpy as np
from bilayer import ROOT,clean
from certificate import save,sha
from full_layer_trial import orbit,integer_action,bare_layers
from whole_layer_upper import spin_correlators
from rectangular_tori import instance,remap,layer_split,lower_supports
from low_product_lift import variance_from_action,sqrt_upper


def run(folder,sc,build):
    spec=json.loads((sc/'receipt.json').read_bytes())
    if build:
        folder.mkdir(exist_ok=False);save(folder/'model.json',instance(3))
    if (json.loads((folder/'model.json').read_bytes())!=instance(3) or spec['model']!=sha(folder/'model.json')
        or spec['conditions']!=sha(ROOT/'input/physical_conditions.json') or spec['alpha']!='3/176'):
        raise ValueError('different corrected layers')
    _,z,shift,_=layer_split(3,F(spec['alpha']),'3x3');delta=Counter(bare_layers()[0])
    for support in lower_supports(3,'3x3'):delta.subtract(remap(z[0],support))
    basis=orbit(4);data={}
    for tag,tr in spec['trials'].items():
        path=sc/f'A-{tag}.npy'
        if sha(path)!=tr['state']:raise ValueError('different sector trial')
        q=np.load(path,allow_pickle=False)[:,0,:];k=tuple(map(int,tag))
        h,den,w=integer_action(4,clean(delta),basis,k)
        mean,var,n=variance_from_action(h,den,w,q)
        corr=spin_correlators(4,basis,q,n,k);s=12*sum(corr)
        e=F(tr['energy'][0]);v=F(tr['variance'][0]);exc=F(spec['block_lowers'][tag][1])
        overlap_loss=v/(exc-e)**2
        singlet=e<exc and 1-overlap_loss>s/2
        data[tag]=dict(state=tr['state'],energy=str(e),energy_low=spec['block_lowers'][tag][0],
                       singlet=singlet,ket_error=str(sqrt_upper(2*overlap_loss)),spin_squared=str(s),
                       correlations=list(map(str,corr)),delta_energy=str(mean),delta_variance=str(var))
        print('low sector',tag,'spin squared',float(s),'ket error',float(sqrt_upper(2*overlap_loss)),flush=True)
    rec=dict(model=spec['model'],conditions=spec['conditions'],shape=[3,4],alpha=spec['alpha'],
             count=sha(sc/'receipt.json'),shift=str(shift),sectors=data)
    if build:save(folder/'construction.json',rec)
    else:
        if json.loads((folder/'construction.json').read_bytes())!=rec:raise ValueError('band moments replay failed')
        save(folder/'receipt.json',rec)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=('build','verify'))
    p.add_argument('folder',type=Path);p.add_argument('count',type=Path)
    a=p.parse_args();run(a.folder,a.count,a.mode=='build')
