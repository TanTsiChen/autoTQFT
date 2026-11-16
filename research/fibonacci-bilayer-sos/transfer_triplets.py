"""Reference-resolvent bounds for the physical triplets using each interlayer momentum separately."""
import argparse
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
import json
from pathlib import Path
from bilayer import ROOT,clean
from certificate import sha,save
from full_layer_trial import orbit,bare_layers
from low_product_lift import sqrt_upper
from rectangular_tori import instance,layer_split
from resolvent_singlet import modes
from sector_schur import bblocks,spin_parts
from triplet_schur import b_singlet
from whole_layer_upper import transfer


def run(folder,prior,trip,band,spin,remainder,build,additional=None):
    if build:folder.mkdir(exist_ok=False);save(folder/'model.json',instance(3))
    old=json.loads(prior.read_bytes());tt=json.loads(trip.read_bytes());a=json.loads(band.read_bytes())['sectors']['02']
    rc=json.loads(spin.read_bytes());dd=json.loads(remainder.read_bytes())
    if (json.loads((folder/'model.json').read_bytes())!=instance(3) or old['model']!=sha(folder/'model.json')
        or old['conditions']!=sha(ROOT/'input/physical_conditions.json') or rc['source']!=dd['reference']
        or any(r['spin_count']!=sha(spin) for r in (tt,old)) or tt['band']!=sha(band)):
        raise ValueError('different physical reference')
    alpha=F(3,176);_,h0,shift,_=layer_split(3,alpha,'3x3');d=F(dd['global_remainder'])
    rb=12*6/(1024*alpha);ra=12*alpha*42
    delta=Counter(bare_layers()[1]);delta.subtract(h0[1]);bbase=orbit(2)
    bp=spin_parts(bblocks(h0[1]),bblocks({q:F(2) for q in combinations(range(12),2)}))
    ca=modes(list(map(F,a['correlations'])));kernel=modes(transfer()[0])
    fl=rc['block_lowers'];floors=dict(old['sectors']);rows={}
    if additional:
        adj=json.loads(additional.read_bytes())
        if adj['parent']!=sha(spin) or adj['model']!=rc['model']:raise ValueError('different selective triplet count')
        fl['00']['1']=adj['levels']
    for kb in ('00','02'):
        b=b_singlet(folder,kb,bbase,h0[1],clean(delta),build,bp[kb][0])
        key=f'0{(2+int(kb[1]))%4}:1';src=tt['products'][key]
        e0=F(src['reference_floor']);e1=F(src['complement_floor']);k=F(src['compression'])
        if additional:
            from sector_schur import compatible
            exc=[]
            for ka,states in fl.items():
                ax,ay=map(int,ka);outb=f'{(-ax)%3}{((2+int(kb[1]))-ay)%4}'
                for spin_a,fs in states.items():
                    for spin_b,(_,_,lb) in bp[outb].items():
                        if not compatible(int(spin_a),spin_b,1):continue
                        if (ka,int(spin_a),outb,spin_b)==('02',1,kb,0):
                            exc.extend((F(fs[1])+lb,F(fs[0])+b['second']))
                        else:exc.append(F(fs[0])+lb)
            e1=max(e1,min(exc)+shift+d)
        aa=F(a['ket_error']);ba=b['angle'];sa=F(fl['02']['1'][1])+b['lower']+shift+d
        sb=F(a['energy_low'])+b['second']+shift+d
        va=(sqrt_upper(F(a['delta_variance']))+ra*aa)**2
        vb=(sqrt_upper(b['variance'])+rb*ba)**2
        cb=modes(b['correlations']);channels=[]
        for q,(u,irr) in kernel.items():
            if irr:raise ValueError('invalid Fourier coefficient')
            if q=='00' or not u:continue
            x,y=map(int,q);ka=f'{x}{(2+y)%4}';outb=f'{(-x)%3}{(int(kb[1])-y)%4}'
            af=min(F(fl[ka][str(s)][0]) for s in (0,1,2))
            floor=af+bp[outb][1][2]+shift+d
            ar,ai=ca[q];br,bi=cb[q];rad=ar*bi+ai*br
            import math
            den=1<<64;root=F(math.isqrt(3*den**2)+int(rad>0),den)
            v=u*u*(ar*br+3*ai*bi+rad*root)/3
            if v<0:raise ValueError('negative channel norm')
            channels.append((floor,v))
        lo=e0;hi=e1
        for _ in range(55):
            z=(lo+hi)/2
            if min([sa,sb]+[f for f,v in channels])<=z:hi=z;continue
            base=sum(v/(f-z) for f,v in channels);gw=min(f-z for f,v in channels)
            work=(sqrt_upper(base)+15*(aa+ba)*sqrt_upper(1/gw))**2+va/(sa-z)+vb/(sb-z)
            if e0-z+k*k/(k+work)>=0:lo=z
            else:hi=z
        val=F((lo.numerator*10**10)//lo.denominator,10**10);floors[key]=str(max(val,F(floors[key])))
        rows[key]=dict(floor=str(val),complement=str(e1))
        print('weighted physical triplet',key,float(val),flush=True)
    rec=dict(model=old['model'],conditions=old['conditions'],shape=[3,4],scope='global-ground-energy',units='total/J_ref',
             lower=str(min(map(F,floors.values()))),sectors=floors,results=rows,prior=sha(prior),spin_count=sha(spin))
    if additional:rec['selective_count']=sha(additional)
    if build:save(folder/'construction.json',rec)
    else:
        if json.loads((folder/'construction.json').read_bytes())!=rec:raise ValueError('weighted triplet replay failed')
        save(folder/'receipt.json',rec)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=('build','verify'))
    for f in ('folder','prior','trip','band','spin','remainder'):p.add_argument(f,type=Path)
    p.add_argument('--selective-count',type=Path)
    a=p.parse_args();run(a.folder,a.prior,a.trip,a.band,a.spin,a.remainder,a.mode=='build',a.selective_count)
