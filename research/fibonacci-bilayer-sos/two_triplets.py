"""Short on the two low reference products carrying total spin one at zero momentum."""
import argparse
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
import json
from pathlib import Path
from bilayer import ROOT,clean
from certificate import save,sha
from full_layer_trial import orbit,bare_layers
from low_product_lift import sqrt_upper,twirled_fluctuation
from rectangular_tori import instance,layer_split
from sector_schur import bblocks,spin_parts,compatible
from triplet_schur import b_singlet
from whole_layer_upper import transfer


def run(folder,prior,spin,band,rem,build):
    if build:folder.mkdir(exist_ok=False);save(folder/'model.json',instance(3))
    old=json.loads(prior.read_bytes());ref=json.loads(spin.read_bytes());aa=json.loads(band.read_bytes())
    dd=json.loads(rem.read_bytes())
    if (json.loads((folder/'model.json').read_bytes())!=instance(3) or old['model']!=sha(folder/'model.json')
        or old['spin_count']!=sha(spin) or ref['source']!=dd['reference'] or aa['model']!=old['model']
        or old['conditions']!=sha(ROOT/'input/physical_conditions.json')):raise ValueError('different physical witness')
    alpha=F(3,176);_,rr,shift,_=layer_split(3,alpha,'3x3');d=F(dd['global_remainder'])
    ra=12*alpha*42;rb=12*6/(1024*alpha);offset=shift+d
    delta=Counter(bare_layers()[1]);delta.subtract(rr[1]);basis=orbit(2)
    bp=spin_parts(bblocks(rr[1]),bblocks({p:F(2) for p in combinations(range(12),2)}))
    b0=b_singlet(folder,'02',basis,rr[1],clean(delta),build,bp['02'][0])
    b1=b_singlet(folder,'00',basis,rr[1],clean(delta),build,spin=1,spin_frame=bp['00'][1])
    aa=aa['sectors'];pairs=[('02',b0),('00',b1)]
    t=[];e=[];v=[]
    for k,b in pairs:
        a=aa[k];ae=F(a['ket_error']);be=b['angle']
        e.append(F(a['energy_low'])+b['lower']+offset)
        t.append(F(a['delta_energy'])+b['delta']-shift-d-2*(ra*ae+rb*be))
        # Each exact product has a singlet in one species. The norm of V is
        # fixed by both scalar structure factors. Scalar output remains
        # orthogonal to V by the spin of the singlet species.
        w=twirled_fluctuation(transfer(),list(map(F,a['correlations'])),b['correlations'])
        v.append((sqrt_upper(w)+15*(ae+be))**2+(sqrt_upper(F(a['delta_variance']))+ra*ae)**2
                 +(sqrt_upper(b['variance'])+rb*be)**2)
    # P K P is diagonal: distinct layer momenta differ by (0,pi), a zero
    # of the exact plaquette transfer. D_A and D_B conserve each momentum.
    c=transfer()
    if sum(c[0][j]*(-1)**(j//3) for j in range(12))!=0:
        raise ValueError('both products couple directly')
    floors=ref['block_lowers'];comp=[]
    for ka,byspin in floors.items():
        x,y=map(int,ka);kb=f'{(-x)%3}{(-y)%4}'
        for sa,f in byspin.items():
            for sb,(_,_,bl) in bp[kb].items():
                if not compatible(int(sa),sb,1):continue
                key=(ka,int(sa),sb)
                keep={('02',1,0):b0,('00',0,1):b1}
                if key in keep:
                    b=keep[key];comp.extend((F(f[1])+b['lower'],F(f[0])+b['second']))
                else:comp.append(F(f[0])+bl)
    ef=min(comp)+offset
    # The two scalar fluctuation columns are orthogonal by their layer
    # momenta. Scalar–vector cross terms also vanish between these two
    # columns because the required (0,pi) transfer is zero. Only V^2 can
    # have nonzero off-diagonal overlap. Bound it by the two vector norms.
    cross=[]
    for k,b in pairs:
        a=aa[k];w=twirled_fluctuation(c,list(map(F,a['correlations'])),b['correlations'])
        cross.append(sqrt_upper(w)+15*(F(a['ket_error'])+b['angle']))
    ell=min(e);hi=ef
    for _ in range(56):
        z=(ell+hi)/2;g=ef-z
        # For any diagonal X=diag(x_j), positivity of the lower Schur form
        # needs both diagonals positive and their product >= |offdiag|^2.
        # t_j is used only with 0 <= 2x_j-x_j^2, so a lower endpoint suffices.
        x=[s/(s+p/g) for s,p in zip(t,v)]
        diagonal=[u-z+(2*y-y*y)*s-y*y*p/g for u,y,s,p in zip(e,x,t,v)]
        off=x[0]*x[1]*cross[0]*cross[1]/g
        if min(diagonal)>=0 and diagonal[0]*diagonal[1]>=off*off:ell=z
        else:hi=z
    result=F((ell.numerator*10**10)//ell.denominator,10**10);floors=dict(old['sectors'])
    floors['00:1']=str(max(result,F(floors['00:1'])))
    rec=dict(model=old['model'],conditions=old['conditions'],shape=[3,4],scope='global-ground-energy',units='total/J_ref',
             prior=sha(prior),spin_count=sha(spin),sectors=floors,lower=str(min(map(F,floors.values()))),
             triplet_lower=str(result),reference_complement=str(ef),compression=list(map(str,t)),variance=list(map(str,v)))
    if build:save(folder/'construction.json',rec)
    else:
        if json.loads((folder/'construction.json').read_bytes())!=rec:raise ValueError('two-triplet replay failed')
        save(folder/'receipt.json',rec)
    print('joint triplet floor',float(result),'complement',float(ef),'physical global lower',float(F(rec['lower'])),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=('build','verify'))
    for f in ('folder','prior','spin','band','remainder'):p.add_argument(f,type=Path)
    a=p.parse_args();run(a.folder,a.prior,a.spin,a.band,a.remainder,a.mode=='build')
