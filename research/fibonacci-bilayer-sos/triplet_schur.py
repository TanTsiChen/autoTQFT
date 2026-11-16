"""Short the interlayer remainder on low A x B products in total spin one."""
import argparse
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
import json
from pathlib import Path
import numpy as np
from scipy.sparse.linalg import eigsh
from bilayer import ROOT
from certificate import sha,save
from full_layer_trial import orbit,integer_action,numeric,bare_layers
from low_product_lift import variance_from_action,sqrt_upper,twirled_fluctuation
from rectangular_tori import layer_split,instance
from sector_schur import bblocks,spin_parts,compatible,read_spin,a_levels
from whole_layer_upper import spin_correlators,transfer


def b_singlet(folder,tag,basis,h,delta,build,singlet_frame=None,spin=0,spin_frame=None):
    k=tuple(map(int,tag));p,den,w=integer_action(2,h,basis,k)
    dst=folder/(f'B-{tag}.npy' if spin==0 else f'B-{tag}-S{spin}.npy')
    if build:
        hh=numeric(p,den,w)
        if spin_frame is None:
            e,x=eigsh(hh,k=1,which='SA',v0=np.random.default_rng(911).normal(size=len(w)),tol=1e-13)
        else:
            u=spin_frame[0];_,vec=np.linalg.eigh(u.conj().T @ (hh @ u));x=u @ vec[:,:1]
        x=x[:,0]/np.sqrt(w);x*=2**29/max(abs(x))
        np.save(dst,np.rint(np.column_stack((x.real,x.imag))).astype(np.int32))
    q=np.load(dst,allow_pickle=False)
    if q.shape!=(len(w),2) or q.dtype!=np.int32:raise ValueError('wrong B ket')
    e,v,n=variance_from_action(p,den,w,q);cor=spin_correlators(2,basis,q,n,k)
    dh,dd,ww=integer_action(2,delta,basis,k);de,dv,_=variance_from_action(dh,dd,ww,q)
    from strip_index import orthogonal,polar_audit
    from scipy.linalg import eigh
    from four_row_bound import downward
    hf,arith=orthogonal(p,den,w);vals,xx=eigh(hf.toarray());_,err=polar_audit(hf,vals,xx)
    e2=downward(vals[1]-err-arith-1e-9)
    if spin_frame is not None:
        u,leak,_=spin_frame
        ve,pe=audit_frame(u.conj().T @ (hf @ u))
        er=pe+arith+2*leak*np.linalg.norm(hf.toarray(),'fro')+1e-8
        e2=downward(ve[1]-er);elo=downward(ve[0]-er)
        # The trial from the spin subspace is quantized in a real character.
        # Audit its distance to this exact line using the known numerical
        # spin frame and its Hamiltonian residual.
        y=(q[:,0]+1j*q[:,1])*np.sqrt(w);y/=np.linalg.norm(y)
        outside=np.linalg.norm(y-u @ (u.conj().T @ y))+3*leak+1e-8
        if outside>=.01 or e>=e2:raise ValueError('unresolved B spin line')
        angle=F(float(2*outside))+2*sqrt_upper(v)/(e2-e)
    else:
        if e>=e2:raise ValueError('unresolved B ground in momentum')
        angle=sqrt_upper(2*v)/(e2-e);elo=max(downward(vals[0]-err-arith-1e-9), e-v/(e2-e))
    if abs(12*sum(cor)-spin*(spin+1))+84*angle>=1:raise ValueError('B band failed spin certification')
    if singlet_frame is not None:
        u,leak,_=singlet_frame
        projected=u.conj().T @ (hf @ u);ve,er=audit_frame(projected)
        floor=downward(ve[1]-er-arith-2*leak*np.linalg.norm(hf.toarray(),'fro')-1e-8)
        e2=max(e2,floor)
    return dict(energy=e,lower=elo,second=e2,angle=angle,correlations=cor,delta=de,variance=dv,state=sha(dst))


def audit_frame(h):
    from strip_schur_count import audit_dense
    return audit_dense((h+h.conj().T)/2)


def run(folder,blocks,sc,band,source,build,spin_count=None):
    if build:folder.mkdir(exist_ok=False);save(folder/'model.json',instance(3))
    old=json.loads(blocks.read_bytes());spec=json.loads(sc.read_bytes());data=json.loads(band.read_bytes())
    drec=json.loads((source/'interlayer-pairs/receipt.json').read_bytes())
    if (json.loads((folder/'model.json').read_bytes())!=instance(3) or old['model']!=sha(folder/'model.json')
        or old['conditions']!=sha(ROOT/'input/physical_conditions.json') or old['count']!=sha(sc)
        or old['band']!=sha(band) or old['remainder']!=sha(source/'interlayer-pairs/receipt.json')):
        raise ValueError('incompatible operator or Schur witnesses')
    _,ref,shift,_=layer_split(3,F(3,176),'3x3');a=data['sectors']['02'];levels=spec['block_lowers']
    fine=read_spin(spin_count,spec)
    fl={k:list(map(F,v)) for k,v in levels.items()}
    if spin_count and old.get('spin_count')!=sha(spin_count):raise ValueError('unlinked spin count')
    alpha=F(3,176);ra=12*alpha*42;rb=12*6/(1024*alpha);d=F(drec['global_remainder'])
    aa=F(a['ket_error']);ag=F(a['energy_low']);amean=F(a['delta_energy']);avar=F(a['delta_variance'])
    if abs(F(a['spin_squared'])-2)+684*aa>=1:raise ValueError('low A(02) is not certified spin one')
    delta=Counter(bare_layers()[1]);delta.subtract(ref[1]);delta={k:v for k,v in delta.items() if v}
    hb=bblocks(ref[1]);cas=bblocks({p:F(2) for p in combinations(range(12),2)});spin=spin_parts(hb,cas)
    basis=orbit(2);states={k:b_singlet(folder,k,basis,ref[1],delta,build,spin[k][0] if fine else None)
                          for k in ('00','02')}
    floors=dict(old['sector_lowers']);detail={}
    for kb,b in states.items():
        total_k=(0,(2+int(kb[1]))%4);key=f'0{total_k[1]}:1';comps=[]
        for ka,lv in levels.items():
            ax,ay=map(int,ka);bk=f'{(-ax)%3}{(total_k[1]-ay)%4}'
            for sb,(_,_,eb) in spin[bk].items():
                if fine is not None:
                    remove=ka=='02' and bk==kb and sb==0
                    for sa,ea in a_levels(ka,fl,fine,remove,{'00':0,'02':1}.get(ka)):
                        if compatible(sa,sb,1):comps.append(ea+eb)
                    if remove:comps.append(ag+b['second'])
                    continue
                if ka in ('00','02'):
                    sa=0 if ka=='00' else 1
                    if compatible(sa,sb,1):
                        # Removing P in fixed M=0 removes one copy of the
                        # triplet times this B singlet, including its unique weight-zero vector.
                        if ka=='02' and bk==kb and sb==0:eb_low=b['second']
                        else:eb_low=eb
                        comps.append(F(lv[0])+eb_low)
                    comps.append(F(lv[1])+eb)
                else:comps.append(F(lv[0])+eb)
        e1=min(comps)+shift+d;e0=ag+b['lower']+shift+d
        if e1<=e0:raise ValueError('product band is not isolated within the physical spin and momentum')
        k=amean+b['delta']-shift-d-2*(ra*aa+rb*b['angle'])
        # B is a true singlet. The contraction with its isotropic two-spin
        # tensor makes <V^2> depend only on scalar correlations of A even
        # for its fixed M=0 triplet. Rotating B alone justifies the trial bound.
        fluct=twirled_fluctuation(transfer(),list(map(F,a['correlations'])),b['correlations'])
        # Delta_A is orthogonal to V because B is a singlet. Delta_B preserves
        # the B singlet subspace, while V maps B to spin one.
        q2=(sqrt_upper(fluct)+15*(aa+b['angle']))**2
        q2+=(sqrt_upper(avar)+ra*aa)**2+(sqrt_upper(b['variance'])+rb*b['angle'])**2
        if k<=0:raise ValueError('compression has no positive lower bound')
        lo=e0;hi=e1
        for _ in range(55):
            z=(lo+hi)/2;f=e0-z+k*k/(k+q2/(e1-z))
            if f>=0:lo=z
            else:hi=z
        new=F((lo.numerator*10**11)//lo.denominator,10**11)
        floors[key]=str(max(new,F(floors[key])))
        detail[key]=dict(B_state=b['state'],B_spin_zero_energy=[str(b['lower']),str(b['energy'])],
                         reference_floor=str(e0),complement_floor=str(e1),compression=str(k),coupling_square=str(q2))
        print('physical triplet',key,'floor',float(F(floors[key])),'complement',float(e1),flush=True)
    lower=min(map(F,floors.values()));order=sorted(floors,key=lambda x:F(floors[x]))
    print('all-spin physical lower',float(lower),order[:4],flush=True)
    rec=dict(model=old['model'],conditions=old['conditions'],shape=[3,4],scope='global-ground-energy',units='total/J_ref',
             lower=str(lower),sectors=floors,products=detail,prior=sha(blocks),band=sha(band),count=sha(sc))
    if spin_count:rec['spin_count']=sha(spin_count)
    if build:save(folder/'construction.json',rec)
    else:
        if json.loads((folder/'construction.json').read_bytes())!=rec:raise ValueError('triplet comparison changed')
        save(folder/'receipt.json',rec)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=('build','verify'))
    for f in ('folder','blocks','count','band','source'):p.add_argument(f,type=Path)
    p.add_argument('--spin-count',type=Path)
    a=p.parse_args();run(a.folder,a.blocks,a.count,a.band,a.source,a.mode=='build',a.spin_count)
