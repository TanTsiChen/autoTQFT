"""Finite-MPS variational survey of the complete periodic 3 x 4 physical bilayer."""
import argparse
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import pickle
import time
import numpy as np
from tenpy.algorithms import dmrg
from tenpy.models.lattice import TrivialLattice
from tenpy.models.model import MPOModel
from tenpy.networks.mpo import MPOGraph
from tenpy.networks.mps import MPS
from tenpy.networks.site import SpinSite
from tenpy.networks.terms import TermList
from bilayer import ROOT,components,periodic_terms
from certificate import save,sha
from rectangular_tori import instance


def spin_strings(terms):
    # Exact Cartesian to ladder-operator conversion. Keep both rational
    # quadratures until the equal and opposite strings have been combined.
    ladders={'o2':(('Sp',F(1,2),0),('Sm',F(1,2),0)),
             'o3':(('Sp',F(1,2),3),('Sm',F(1,2),1)),
             'o4':(('Sz',F(1),0),)}
    totals=defaultdict(lambda:[F(0),F(0)])
    for sites,value in terms.items():
        for cart,sign in components(len(sites)):
            for seq in product(*(ladders[s] for s in cart)):
                phase=sum(s[2] for s in seq)%4
                coeff=value*sign*(-1 if phase>=2 else 1)
                for _,scale,_ in seq:coeff*=scale
                word=tuple((op,i) for i,(op,_,_) in zip(sites,seq))
                totals[word][phase%2]+=coeff
    totals={k:v for k,v in totals.items() if any(v)}
    for word,(re,im) in totals.items():
        if sum({'Sp':1,'Sm':-1,'Sz':0}[o] for o,_ in word):
            raise ValueError('unbalanced spin charge')
        adj=tuple(({'Sp':'Sm','Sm':'Sp','Sz':'Sz'}[o],i) for o,i in word)
        if totals[adj]!=[re,-im]:raise ValueError('non-Hermitian spin string sum')
    return totals


def exact_layer_seed(source,order,sites):
    from full_layer_trial import orbit
    from tenpy.linalg import np_conserved as npc
    import math
    base=json.loads((source/'receipt.json').read_bytes());payload=json.loads((source/'witness.json').read_bytes())
    if base['conditions']!=sha(ROOT/'input/physical_conditions.json'):raise ValueError('different seed conditions')
    states=[]
    for n,(tag,d) in enumerate(zip('AB',(4,2))):
        part=order[12*n:12*(n+1)]
        if any(i%2!=n for i in part):raise ValueError('full-layer seed requires contiguous layers')
        path=source/f'{tag}.npy'
        if sha(path)!=payload[tag]:raise ValueError('different bare-layer trial vector')
        q=np.load(path,allow_pickle=False);basis=orbit(d);active=np.flatnonzero(basis[3]>=0)
        digits=basis[1];metric=np.prod(np.array([[math.comb(d-1,int(j)) for j in row] for row in digits]),axis=1)
        norm=int(base['layers'][tag]['norm'])
        val=(q[:,0]+1j*q[:,1])*np.sqrt(metric)/math.sqrt(norm)
        z=np.zeros(d**12,complex);z[active]=val[basis[3][active]]
        if abs(np.vdot(z,z)-1)>1e-10:raise ValueError('incorrect full-layer seed normalization')
        # The certificate digits descend from +S. TeNPy sorts its physical
        # legs by increasing Sz. Put each axis into the same site basis.
        tensor=np.flip(z.reshape((d,)*12)).transpose([i//2 for i in part])
        ss=sites[12*n:12*(n+1)]
        ket=npc.Array.from_ndarray(tensor,[s.leg for s in ss],qtotal=[0],cutoff=0.,
                                   labels=[f'p{i}' for i in range(12)])
        states.append(MPS.from_full(ss,ket,form='B',cutoff=2e-13,unit_cell_width=12))
        print('full bare-layer seed',tag,'peak bond',max(states[-1].chi),flush=True)
    matrices=[st.get_B(i,form='B',copy=True) for st in states for i in range(12)]
    singular=[st.get_SL(i).copy() for st in states for i in range(12)]+[np.ones(1)]
    return MPS(sites,matrices,singular,bc='finite',form='B',unit_cell_width=24),base


def run(folder,bonds,sweeps,layout,seed_from=None):
    folder.mkdir(exist_ok=True)
    model=instance(3)
    if not (folder/'model.json').exists():save(folder/'model.json',model)
    if json.loads((folder/'model.json').read_bytes())!=model:raise ValueError('different physical model')
    terms=periodic_terms(model)
    strings=spin_strings(terms)
    snake=[x+3*y for y in range(4) for x in (range(3) if y%2==0 else reversed(range(3)))]
    order=([2*k+t for k in snake for t in range(2)] if layout=='rungs'
           else [2*k for k in snake]+[2*k+1 for k in reversed(snake)])
    where=np.argsort(order)
    site_types=(SpinSite(1.5,conserve='Sz'),SpinSite(.5,conserve='Sz'))
    sites=[site_types[k%2] for k in order]
    zz=TermList([[ (op,int(where[i])) for op,i in word] for word in strings],
                [complex(float(re),float(im)) for re,im in strings.values()])
    mpo=MPOGraph.from_term_list(zz,sites,'finite',unit_cell_width=24).build_MPO()
    lattice=TrivialLattice(sites,bc_MPS='finite')
    phys=MPOModel(lattice,mpo)
    seed=['up' if ((k//2)%3+(k//2)//3+k%2)%2==0 else 'down' for k in order]
    psi=MPS.from_product_state(sites,seed,bc='finite',dtype=complex,unit_cell_width=24)
    energy=mpo.expectation_value(psi)
    mag={k: (1 if s=='up' else -1)*F(3 if k%2==0 else 1,2) for k,s in zip(order,seed)}
    seed_exact=sum(v*mag[a[0]]*mag[a[1]] for a,v in terms.items() if len(a)==2)
    if sum(mag.values()) or abs(energy-float(seed_exact))>1e-9:raise ValueError('MPO seed test failed')
    record=dict(model=sha(folder/'model.json'),conditions=sha(ROOT/'input/physical_conditions.json'),
                shape=[3,4],grade='NUMERICAL',quantity='physical variational energy',units='total/J_ref',
                spin_weight=0,order=order,mpo_dimensions=mpo.chi,strings=len(strings),layers=len(sites),runs=[])
    if (folder/'survey.json').exists():
        prev=json.loads((folder/'survey.json').read_bytes());record['runs']=prev['runs']
        if record!=prev or not record['runs']:raise ValueError('different existing MPS survey')
        last=record['runs'][-1]
        if last['state']!=sha(folder/last['file']):raise ValueError('incorrect MPS checkpoint')
        with (folder/last['file']).open('rb') as stream:psi=pickle.load(stream)
    elif seed_from:
        psi,base=exact_layer_seed(seed_from,order,sites)
        # The integral ket is nearly a singlet, before independent averaging.
        raw=mpo.expectation_value(psi)
        if abs(raw-float(F(base['product'])))>2e-6:raise ValueError('bare-layer seed fails the physical MPO energy check')
        print('physical MPO energy on two exact layer trials',raw,flush=True)
        psi.compress_svd({'chi_max':bonds[0],'svd_min':1e-12});psi.canonical_form()
        psi.norm=1.
    print('physical MPO',len(strings),'strings, peak dimension',max(mpo.chi),flush=True)
    for b in bonds:
        if record['runs'] and b<=record['runs'][-1]['bond']:continue
        tick=time.monotonic()
        options={'trunc_params':{'chi_max':b,'svd_min':2e-12},'max_sweeps':sweeps,
                 'min_sweeps':3,'max_E_err':2e-9,'max_S_err':3e-6,'mixer':True,
                 'lanczos_params':{'N_min':3,'N_max':24,'P_tol':3e-11},'combine':True,
                 'max_N_sites_per_ring':24,'max_trunc_err':1.}
        engine=dmrg.TwoSiteDMRGEngine(psi,phys,options)
        val,psi=engine.run();psi.canonical_form();psi.norm=1.
        ray=mpo.expectation_value(psi)
        norm=psi.overlap(psi)
        if abs(ray.imag)>1e-9 or abs(norm-1)>2e-8:raise ValueError(f'invalid MPS norm {norm} or Rayleigh quotient {ray}')
        name=f'state-{b}.pkl'
        with (folder/name).open('wb') as stream:pickle.dump(psi,stream,protocol=5)
        entry=dict(bond=b,sweeps=engine.sweeps,variational_energy=float(ray.real),sweep_value=float(val),
                   max_truncation_error=float(max(engine.trunc_err_list,default=0)),seconds=time.monotonic()-tick,
                   file=name,state=sha(folder/name))
        record['runs'].append(entry);save(folder/'survey.json',record)
        print('bond',b,'Rayleigh',ray,'sweeps',engine.sweeps,'seconds',entry['seconds'],flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path);p.add_argument('--bonds',type=int,nargs='+',default=[24,48,96])
    p.add_argument('--sweeps',type=int,default=7)
    p.add_argument('--layout',choices=('rungs','layers'),default='layers')
    p.add_argument('--seed-from',type=Path)
    a=p.parse_args();run(a.folder,a.bonds,a.sweeps,a.layout,a.seed_from)
