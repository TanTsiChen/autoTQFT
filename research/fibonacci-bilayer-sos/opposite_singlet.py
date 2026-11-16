"""Retain the first singlet of the (0,pi) A layer in both low physical singlet sectors."""
import argparse
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
import json
from pathlib import Path
import numpy as np
from bilayer import ROOT,clean
from certificate import save,sha
from full_layer_trial import orbit,integer_action,bare_layers
from low_product_lift import variance_from_action,sqrt_upper
from rectangular_tori import instance,layer_split,remap,lower_supports
from sector_schur import bblocks,spin_parts
from triplet_schur import b_singlet
from resolvent_singlet import modes
from whole_layer_upper import spin_correlators,transfer


def run(folder,prior,spin,count,deep,band,rem,build):
    if build:folder.mkdir(exist_ok=False);save(folder/'model.json',instance(3))
    base=json.loads(prior.read_bytes());counts=json.loads((count/'receipt.json').read_bytes())
    rc=json.loads(spin.read_bytes());deficit=json.loads(deep.read_bytes());mom=json.loads(band.read_bytes())
    dr=json.loads(rem.read_bytes())
    if (json.loads((folder/'model.json').read_bytes())!=instance(3) or base['model']!=sha(folder/'model.json')
        or base['conditions']!=sha(ROOT/'input/physical_conditions.json') or rc['source']!=dr['reference']
        or rc['base']!=sha(count/'receipt.json') or mom['count']!=sha(count/'receipt.json')
        or base['spin_count']!=sha(spin)):raise ValueError('incompatible retained singlets')
    alpha=F(3,176);_,h,shift,_=layer_split(3,alpha,'3x3');d=F(dr['global_remainder']);offset=shift+d
    sf=rc['block_lowers'];fa=Counter()
    for ss in lower_supports(3,'3x3'):fa.update(remap(h[0],ss))
    for k,by in deficit['block_lowers'].items():
        for s,zz in by.items():sf[k][s]=[str(max(F(x),F(y))) for x,y in zip(sf[k][s],zz)]
    ba=orbit(4);ar=counts['trials']['02'];file=count/'A-02.npy'
    if sha(file)!=ar['state']:raise ValueError('different A(02) trial')
    q=np.load(file,allow_pickle=False)[:,1,:];aE=F(ar['energy'][1]);v=F(ar['variance'][1])
    # Isolate the singlet inside its exact spin space. Projected leakage
    # is bounded directly by its measured Casimir residual and scalar mean.
    p,den,w=integer_action(4,clean(fa),ba,(0,2));_,_,n=variance_from_action(p,den,w,q)
    cor=spin_correlators(4,ba,q,n,(0,2));s2=12*sum(cor)
    outside=sqrt_upper(s2/2);sec=F(sf['02']['0'][1])
    if sec<=aE or outside>=F(1,100):raise ValueError('unidentified A singlet')
    aa=2*outside+2*sqrt_upper(v)/(sec-aE)
    da=Counter(bare_layers()[0]);da.subtract(fa)
    p,den,w=integer_action(4,clean(da),ba,(0,2));de,dv,_=variance_from_action(p,den,w,q)
    db=Counter(bare_layers()[1]);db.subtract(h[1]);bb=orbit(2)
    bp=spin_parts(bblocks(h[1]),bblocks({k:F(2) for k in combinations(range(12),2)}))
    import math
    ra=12*alpha*42;rb=12*6/(1024*alpha)
    kernel=modes(transfer()[0]);floors=dict(base['sectors']);out={}
    ag=mom['sectors']['00']
    A={'00':dict(floor=F(sf['00']['0'][0]),exc=F(sf['00']['0'][1]),mean=F(ag['delta_energy']),
                 variance=F(ag['delta_variance']),angle=F(ag['ket_error']),cor=modes(list(map(F,ag['correlations'])))),
       '02':dict(floor=F(sf['02']['0'][0]),exc=sec,mean=de,variance=dv,angle=aa,cor=modes(cor))}
    B={k:b_singlet(folder,k,bb,h[1],clean(db),build,bp[k][0]) for k in ('00','02')}
    for total in (0,2):
        key=f'0{total}:0';comp=[];columns=[]
        for ka,sub in sf.items():
            x,y=map(int,ka);kb=f'{(-x)%3}{(total-y)%4}'
            for ss,(_,_,eb) in bp[kb].items():
                if ka in A and ss==0:
                    comp.extend((F(sub['0'][1])+eb,F(sub['0'][0])+B[kb]['second']))
                else:comp.append(F(sub[str(ss)][0])+eb)
        ef=min(comp)+offset
        for ka,a in A.items():
            ay=int(ka[1]);kb=f'0{(total-ay)%4}';b=B[kb];ca=a['cor'];cb=modes(b['correlations'])
            tr=a['mean']+b['delta']-shift-d-2*(ra*a['angle']+rb*b['angle'])
            sw=[]
            for tag,(u,irr) in kernel.items():
                if tag=='00' or not u:continue
                x,y=map(int,tag);ak=f'{x}{(ay+y)%4}';bk=f'{(-x)%3}{(int(kb[1])-y)%4}'
                f=F(sf[ak]['1'][0])+bp[bk][1][2]+offset
                a1,a2=ca[tag];b1,b2=cb[tag];rad=a1*b2+a2*b1
                rt=F(math.isqrt(3*(1<<128))+int(rad>0),1<<64)
                sw.append((f,u*u*(a1*b1+3*a2*b2+rt*rad)/3))
            columns.append((a['floor']+b['lower']+offset,tr,sw,
                              15*(a['angle']+b['angle']),
                              (sqrt_upper(a['variance'])+ra*a['angle'])**2,
                              (sqrt_upper(b['variance'])+rb*b['angle'])**2,
                              a['exc']+b['lower']+offset,a['floor']+b['second']+offset))
        lo=min(q[0] for q in columns);hi=ef
        for _ in range(52):
            z=(lo+hi)/2;diags=[];vectors=[];xs=[]
            for e,k,sw,ang,va,vb,fa,fb in columns:
                g=min(f-z for f,v in sw)
                vw=(sqrt_upper(sum(v/(f-z) for f,v in sw))+ang*sqrt_upper(1/g))**2
                totalw=vw+va/(fa-z)+vb/(fb-z)
                x=k/(k+totalw);xs.append(x);vectors.append(vw)
                diags.append(e-z+(2*x-x*x)*k-x*x*totalw)
            # Scalar outputs from the two columns have different momenta.
            # The only shared output is V; its inverse-weighted cross term
            # is bounded by the geometric mean of its two diagonal weights.
            crossing=(xs[0]*xs[1])**2*vectors[0]*vectors[1]
            if min(diags)>=0 and diags[0]*diags[1]>=crossing:lo=z
            else:hi=z
        ll=F(lo.numerator*10**10//lo.denominator,10**10);floors[key]=str(max(ll,F(floors[key])))
        out[key]=dict(lower=str(ll),complement=str(ef))
        print('two opposite singlets',key,float(ll),'complement',float(ef),flush=True)
    res=dict(model=rc['model'],conditions=rc['conditions'],shape=[3,4],units='total/J_ref',scope='global-ground-energy',
             prior=sha(prior),sectors=floors,lower=str(min(map(F,floors.values()))),attempts=out)
    if build:save(folder/'construction.json',res)
    else:
        if res!=json.loads((folder/'construction.json').read_bytes()):raise ValueError('different opposite comparison')
        save(folder/'receipt.json',res)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=('build','verify'))
    for f in ('folder','prior','spin','count','deep','band','rem'):p.add_argument(f,type=Path)
    a=p.parse_args();run(a.folder,a.prior,a.spin,a.count,a.deep,a.band,a.rem,a.mode=='build')
