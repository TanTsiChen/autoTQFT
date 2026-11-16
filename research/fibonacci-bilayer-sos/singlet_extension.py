"""Add the A(02) singlet times B(00) to two A(00) singlets times the full B(02) singlet sector."""
import argparse
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
import json
from pathlib import Path
import numpy as np
from bilayer import ROOT,clean
from certificate import sha,save
from full_layer_trial import orbit,integer_action,bare_layers,numeric
from rectangular_tori import instance,layer_split,lower_supports,remap
from sector_schur import bblocks,spin_parts
from resolvent_singlet import modes
from triplet_schur import b_singlet
from low_product_lift import sqrt_upper,variance_from_action
from whole_layer_upper import transfer,spin_correlators
from four_row_bound import downward
from physical_reference_space import layer_compressions,transferred_square


def run(folder,prior,spin,count,deep,band,rem,build):
    if build:folder.mkdir(exist_ok=False);save(folder/'model.json',instance(3))
    old=json.loads(prior.read_bytes());rc=json.loads(spin.read_bytes());cs=json.loads((count/'receipt.json').read_bytes())
    ds=json.loads(deep.read_bytes());rr=json.loads(rem.read_bytes());mom=json.loads(band.read_bytes())
    if (json.loads((folder/'model.json').read_bytes())!=instance(3) or rc['model']!=sha(folder/'model.json')
        or old['model']!=rc['model'] or rc['source']!=rr['reference'] or cs['model']!=rc['model']
        or old['conditions']!=sha(ROOT/'input/physical_conditions.json') or mom['count']!=sha(count/'receipt.json')):
        raise ValueError('different joint physical operator')
    alpha=F(3,176);_,h,shift,_=layer_split(3,alpha,'3x3');d=F(rr['global_remainder']);off=shift+d
    f=rc['block_lowers'];ra=12*alpha*42;rb=12*6/(1024*alpha)
    for key,by in ds['block_lowers'].items():
        for s,v in by.items():f[key][s]=[str(max(F(a),F(b))) for a,b in zip(f[key][s],v)]
    term=Counter()
    for ss in lower_supports(3,'3x3'):term.update(remap(h[0],ss))
    da=Counter(bare_layers()[0]);da.subtract(term);db=Counter(bare_layers()[1]);db.subtract(h[1])
    aa=orbit(4);bb=orbit(2);db=clean(db);da=clean(da)
    from strip_index import orthogonal
    hh,q,w=integer_action(4,clean(term),aa,(0,0));ham,he=orthogonal(hh,q,w);del hh
    cas,q,_=integer_action(4,{s:F(2) for s in combinations(range(12),2)},aa,(0,0));j2,je=orthogonal(cas,q,w);del cas
    xf=spin.parent/'ritz-00.npz'
    if sha(xf)!=rc['states']['00']['state']:raise ValueError('incorrect A(00) lines')
    with np.load(xf,allow_pickle=False) as z: e=z['values'][:2];x=z['frame'][:,:2]
    x=x/np.linalg.norm(x,axis=0);angles=[]
    for ii in range(2):
        gap=min(abs(e[ii]-e[1-ii])-1e-6,float(F(f['00']['0'][2]))-e[ii])
        angles.append(2*(np.linalg.norm(j2 @ x[:,ii]+45*x[:,ii])+je+2e-8)/2+
                      2*(np.linalg.norm(ham @ x[:,ii]-e[ii]*x[:,ii])+he+2e-8)/gap)
    del ham,j2
    a1,a2,ac,dx=layer_compressions(4,'00',aa,da,x)
    Ablur=np.linalg.norm(angles);aq=cs['trials']['02'];ket=count/'A-02.npy'
    if sha(ket)!=aq['state']:raise ValueError('different A(02) state')
    q=np.load(ket,allow_pickle=False)[:,1,:];hp,den,w=integer_action(4,da,aa,(0,2))
    delta_a,var_a,n=variance_from_action(hp,den,w,q);ca=spin_correlators(4,aa,q,n,(0,2))
    angle2=2*sqrt_upper(12*sum(ca)/2)+2*sqrt_upper(F(aq['variance'][1]))/(F(f['02']['0'][1])-F(aq['energy'][1]))
    bp=spin_parts(bblocks(h[1]),bblocks({s:F(2) for s in combinations(range(12),2)}))
    b=b_singlet(folder,'00',bb,h[1],db,build,bp['00'][0])
    p,de,jw=integer_action(2,h[1],bb,(0,2));hb=numeric(p,de,jw).toarray()
    p,de,_=integer_action(2,db,bb,(0,2));bd=numeric(p,de,jw).toarray()
    bf=bp['02'][0][0];be,bu=np.linalg.eigh(bf.conj().T @ hb @ bf);bf=bf @ bu;m=len(be)
    destdim=2*m;I=np.eye(m);ident=np.eye(destdim);t=np.kron(a1,I)+np.kron(np.eye(2),bf.conj().T @ bd @ bf)-float(off)*ident
    E=np.repeat(np.array([float(F(v)) for v in f['00']['0'][:2]]),m)+np.tile(be,2)+float(off)-1e-6
    cf=np.zeros((destdim,destdim),complex);from b_singlet_space import b_transition
    from rectangular_tori import component
    act,_=component(3,'B',h[1]);bham=bblocks(h[1]);total=(0,2)
    channel=[]
    for tag in f:
        mult=transferred_square(tag)
        if tag=='00' or not mult:continue
        qx,qy=map(int,tag);ph=np.exp(2j*np.pi*np.array([qx*(i%3)/3+qy*(i//3)/4 for i in range(12)]))
        av=sum(phase*mt for phase,mt in zip(ph,ac));av=(av+av.conj().T)/2
        eb,bt=b_transition(act,bp,bham,tag,bf,total)
        af=float(F(f[tag]['1'][0])+off)
        channel.append((mult,av,af,eb,bt))
    ca=modes(ca);cb=modes(b['correlations']);kernel=modes(transfer()[0]);singlet=[]
    import math
    for tag,(u,v) in kernel.items():
        if tag=='00' or not u:continue
        kx,ky=map(int,tag);ak=f'{kx}{(2+ky)%4}';bk=f'{(-kx)%3}{(-ky)%4}'
        g=F(f[ak]['1'][0])+bp[bk][1][2]+off
        a,b1=ca[tag];c,d1=cb[tag];rad=a*d1+b1*c;rt=F(math.isqrt(3*(1<<128))+int(rad>0),1<<64)
        singlet.append((float(g),float(u*u*(a*c+3*b1*d1+rad*rt)/3)))
    k2=delta_a+b['delta']-shift-d-2*(ra*angle2+rb*b['angle'])
    e2=F(f['02']['0'][0])+b['lower']+off
    comp=[]
    for ka,sub in f.items():
        kx,ky=map(int,ka);kb=f'{(-kx)%3}{(2-ky)%4}'
        for s,(_,_,bl) in bp[kb].items():
            if ka=='00' and s==0:comp.append(F(sub['0'][2])+bl)
            elif ka=='02' and s==0:comp.extend((F(sub['0'][1])+bl,F(sub['0'][0])+b['second']))
            else:comp.append(F(sub[str(s)][0])+bl)
    ef=float(min(comp)+off);lo=float(F(old['sectors']['02:0']))-1e-7;hi=ef
    eps=Ablur+2*bp['02'][0][1]+3e-8;et=2*(9+5)*eps+3e-6
    for _ in range(40):
        z=(lo+hi)/2;g=ef-z-2e-8
        if g<=0:hi=z;continue
        va=np.zeros_like(cf);scalarA=a2-a1 @ a1
        for j,eb in enumerate(be):
            vec=[j,j+m];va[np.ix_(vec,vec)]+=(scalarA+(8*9**2*eps+1e-5)*np.eye(2))/(float(F(f['00']['0'][2])+off)+eb-z-1e-6)
        vw=np.zeros_like(cf)
        for mult,av,af,eb,bt in channel:
            for j,ee in enumerate(eb):vw+=mult*np.kron(av,np.outer(bt[j].conj(),bt[j]))/(af+ee-z-1e-6)
        vw=1.001*vw+(1001*(45*eps)**2+1e-5)*ident/g
        # Cauchy--Schwarz for the shared vector output of the two momentum
        # groups. A single positive scalar balances the two diagonal costs.
        w2=(np.sqrt(sum(w/(fl-z) for fl,w in singlet))+15*float(angle2+b['angle'])/np.sqrt(g))**2
        scalar2=float((sqrt_upper(var_a)+ra*angle2)**2)/(float(F(f['02']['0'][1])+b['lower']+off)-z)
        scalar2+=float((sqrt_upper(b['variance'])+rb*b['angle'])**2)/(float(F(f['02']['0'][0])+b['second']+off)-z)
        ok=False
        for tau in (.02,.04,.08,.16,.32,.64,1.,2.,4.):
            mat=t+va+(1+tau)*vw
            xx=np.linalg.solve(mat,t);nx=np.linalg.norm(xx,'fro')
            hred=np.diag(E-z)+t @ xx+xx.conj().T @ t-xx.conj().T @ mat @ xx
            smin=np.linalg.eigvalsh((hred+hred.conj().T)/2)[0]
            one=float(e2)-z+float(k2)**2/(float(k2)+scalar2+(1+1/tau)*w2)
            if min(one-2e-7,smin-et*(2*nx+nx**2)-4e-6*(1+nx**2/g))>=0:ok=True;break
        if ok:lo=z
        else:hi=z
    ll=downward(lo,9);floors=dict(old['sectors']);floors['02:0']=str(max(ll,F(floors['02:0'])))
    rec=dict(model=rc['model'],conditions=rc['conditions'],shape=[3,4],scope='global-ground-energy',units='total/J_ref',
             prior=sha(prior),spin_count=sha(spin),sectors=floors,lower=str(min(map(F,floors.values()))),
             sector_lower=str(ll),columns=destdim+1,complement=ef)
    if build:save(folder/'construction.json',rec)
    else:
        if rec!=json.loads((folder/'construction.json').read_bytes()):raise ValueError('singlet extension replay failed')
        save(folder/'receipt.json',rec)
    print('joint opposite A singlet and full B singlets',float(ll),'complement',ef,'global',float(F(rec['lower'])),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=('build','verify'))
    for f in ('folder','prior','spin','count','deep','band','rem'):p.add_argument(f,type=Path)
    a=p.parse_args();run(a.folder,a.prior,a.spin,a.count,a.deep,a.band,a.rem,a.mode=='build')
