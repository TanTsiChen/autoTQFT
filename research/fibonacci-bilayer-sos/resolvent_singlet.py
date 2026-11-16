"""Momentum-weighted complementary resolvent for products of two isolated layer singlets."""
import argparse
from collections import Counter
from fractions import Fraction as F
import json
from pathlib import Path
import numpy as np
from bilayer import ROOT
from certificate import save,sha
from full_layer_trial import bare_layers,orbit
from low_product_lift import sqrt_upper
from rectangular_tori import instance,layer_split
from sector_schur import bblocks,read_spin
from triplet_schur import b_singlet


def real_phase(tag,i):
    x,y=map(int,tag);idx=(4*x*(i%3)+3*y*(i//3))%12
    from rectangular_tori import _COS_R,_COS_S
    return F(int(_COS_R[idx]),2),F(int(_COS_S[idx]),2)


def modes(corr):
    # Opposite displacements have equal spin correlations. Return the real
    # Fourier values in the exact field Q(sqrt(3)).
    out={}
    for x in range(3):
        for y in range(4):
            k=f'{x}{y}'
            ar,br=zip(*(real_phase(k,i) for i in range(12)))
            out[k]=(sum(a*b for a,b in zip(ar,corr)),sum(a*b for a,b in zip(br,corr)))
    return out


def run(folder,prev_path,blocks,sp,band,source,build,spin_count=None):
    if build:folder.mkdir(exist_ok=False);save(folder/'model.json',instance(3))
    prev=json.loads(prev_path.read_bytes());old=json.loads(blocks.read_bytes())
    spec=json.loads(sp.read_bytes());mom=json.loads(band.read_bytes());a=mom['sectors']['00']
    rem=json.loads((source/'interlayer-pairs/receipt.json').read_bytes())
    if (json.loads((folder/'model.json').read_bytes())!=instance(3) or prev['model']!=sha(folder/'model.json')
        or prev['prior']!=sha(blocks) or prev['count']!=sha(sp) or prev['band']!=sha(band)
        or old['remainder']!=sha(source/'interlayer-pairs/receipt.json')
        or prev['conditions']!=sha(ROOT/'input/physical_conditions.json')):
        raise ValueError('different joint witnesses')
    from sector_schur import spin_parts
    from itertools import combinations
    alpha=F(3,176);_,ref,shift,_=layer_split(3,alpha,'3x3');d=F(rem['global_remainder'])
    delta=Counter(bare_layers()[1]);delta.subtract(ref[1]);delta={k:v for k,v in delta.items() if v}
    basis=orbit(2);B=spin_parts(bblocks(ref[1]),bblocks({p:F(2) for p in combinations(range(12),2)}))
    states={t:b_singlet(folder,t,basis,ref[1],delta,build,B[t][0] if spin_count else None)
            for t in ('00','02')}
    from whole_layer_upper import transfer
    kernel=modes(transfer()[0]);sa=modes(list(map(F,a['correlations'])))
    aa=F(a['ket_error']);ea=F(a['energy_low']);amean=F(a['delta_energy']);avar=F(a['delta_variance'])
    ra=12*alpha*42;rb=12*6/(1024*alpha)
    levels={k:list(map(F,v)) for k,v in spec['block_lowers'].items()}
    fine=read_spin(spin_count,spec)
    if spin_count and prev.get('spin_count')!=sha(spin_count):raise ValueError('unlinked spin count')
    floors=dict(prev['sectors']);detail={}
    for kb,b in states.items():
        key=kb+':0';sb=modes(b['correlations']);xx,yy=map(int,kb)
        e0=ea+b['lower']+shift+d;ef=F(old['complementary_floors'][key])
        # The complement used in the preceding whole-B elimination excluded
        # every state with A in this singlet. Restore all B states here except
        # the single selected B ket in total spin and momentum.
        bsecond=b['second']
        ef=min(ef,ea+bsecond+shift+d)
        k=amean+b['delta']-shift-d-2*(ra*aa+rb*b['angle'])
        bandA=levels['00'][1]+b['lower']+shift+d
        if fine:bandA=max(bandA,fine['00']['0'][1]+b['lower']+shift+d)
        bandB=ea+b['second']+shift+d
        va=(sqrt_upper(avar)+ra*aa)**2;vb=(sqrt_upper(b['variance'])+rb*b['angle'])**2
        spectrum=[]
        for q,(u,v) in kernel.items():
            if v:raise ValueError('irrational interlayer Fourier eigenvalue')
            if q=='00' or not u:continue
            sx,sy=map(int,q);btag=f'{(xx-sx)%3}{(yy-sy)%4}'
            # A spin-one and B spin-one output in total S=0. States at
            # different layer momenta are orthogonal and H_ref is block diagonal.
            lo=levels[q][0]+B[btag][1][2]+shift+d
            if fine:lo=max(lo,fine[q]['1'][0]+B[btag][1][2]+shift+d)
            ar,ai=sa[q];br,bi=sb[q]
            rr=ar*br+3*ai*bi;ss=ar*bi+ai*br
            den=1<<64
            from math import isqrt
            rt=isqrt(3*den**2)
            v2=u*u*(rr+ss*F(rt+int(ss>0),den))/3
            if v2<0:raise ValueError('negative spin structure factor')
            spectrum.append((lo,v2))
        # A rotated product trial is within aa+b.angle of the exact product.
        # The Fourier components partition its squared norm. The discarded
        # q=0 term annihilates the exact singlet. All nonzero components of
        # the true vector and their errors stay in the same momentum blocks.
        # Use the weakest denominator for the vector error (its spin need not
        # be one). Its weighted norm is taken in the spin-one reference
        # channels after projection, which is contractive.
        lo=e0;hi=ef
        for _ in range(54):
            z=(lo+hi)/2
            base=sum(v/(f-z) for f,v in spectrum)
            min_gap=min(f-z for f,v in spectrum)
            weighted=(sqrt_upper(base)+15*(aa+b['angle'])*sqrt_upper(1/min_gap))**2
            g=va/(bandA-z)+vb/(bandB-z)+weighted
            f=e0-z+k*k/(k+g)
            if f>=0:lo=z
            else:hi=z
        low=F((lo.numerator*10**10)//lo.denominator,10**10)
        floors[key]=str(max(F(floors[key]),low))
        detail[key]=dict(complement=str(ef),A_scalar_floor=str(bandA),B_scalar_floor=str(bandB),
                         vector_channels=[[str(f),str(v)] for f,v in spectrum],lower=str(low))
        print('singlet Schur by momentum',key,float(low),'complement',float(ef),flush=True)
    lower=min(map(F,floors.values()));order=sorted(floors,key=lambda kk:F(floors[kk]))
    rec=dict(model=prev['model'],conditions=prev['conditions'],shape=[3,4],units='total/J_ref',scope='global-ground-energy',
             lower=str(lower),sectors=floors,products=detail,prior=sha(prev_path))
    if spin_count:rec['spin_count']=sha(spin_count)
    if build:save(folder/'construction.json',rec)
    else:
        if json.loads((folder/'construction.json').read_bytes())!=rec:raise ValueError('resolvent replay failed')
        save(folder/'receipt.json',rec)
    print('all-spin lower after resolving transfer momentum',float(lower),order[:5],flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=('build','verify'))
    for f in ('folder','prev','blocks','count','band','source'):p.add_argument(f,type=Path)
    p.add_argument('--spin-count',type=Path)
    a=p.parse_args();run(a.folder,a.prev,a.blocks,a.count,a.band,a.source,a.mode=='build',a.spin_count)
