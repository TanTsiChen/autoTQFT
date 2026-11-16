"""Positive-remainder comparison on coupled 3x4 reference multiplets in the physical singlet sector."""
import argparse
from collections import Counter
from fractions import Fraction as F
import json
import math
from pathlib import Path
import numpy as np
from bilayer import ROOT,clean
from certificate import save,sha
from full_layer_trial import orbit,integer_action,numeric,bare_layers
from four_row_bound import downward
from rectangular_tori import instance,layer_split,lower_supports,remap,component
from sector_schur import bblocks,spin_parts
from strip_schur_count import audit_dense
from whole_layer_upper import relative,transfer
import scalar_krylov
from vector_inverse import TransferBlock


def pair_sums(z):
    dx,dy=z%3,z//3;terms=Counter()
    for x in range(3):
        for y in range(4):
            a=x+3*y;b=(x+dx)%3+3*((y+dy)%4)
            terms[tuple(sorted((a,b)))]+=F(1,12)
    return terms


def transferred_square(k):
    weights=transfer()[0];dx,dy=map(int,k)
    val=sum(float(w)*np.exp(-2j*np.pi*(dx*(i%3)/3+dy*(i//3)/4)) for i,w in enumerate(weights))
    return 0. if abs(val)<1e-13 else abs(val)**2


def layer_compressions(d,tag,basis,delta,vectors):
    k=tuple(map(int,tag));p,den,w=integer_action(d,delta,basis,k)
    from strip_index import orthogonal
    op,err=orthogonal(p,den,w)
    x=vectors;dx=op @ x
    delta1=x.conj().T @ dx;delta2=dx.conj().T @ dx
    ans=[np.eye(x.shape[1])*((d*d-1)/4)]
    for z in range(1,12):
        pp,dd,ww=integer_action(d,pair_sums(z),basis,k)
        if not np.array_equal(ww,w):raise ValueError('different matrix-element metric')
        hh,err=orthogonal(pp,dd,ww)
        if err>1e-9:raise ValueError('unresolved correlation assembly')
        val=x.conj().T @ (hh @ x)
        ans.append((val+val.conj().T)/2)
    # A reference subspace contains only singlets with the same momentum.
    # Each transition density is translation invariant. In particular every
    # scalar pair expectation is the translation average used above.
    return delta1,delta2,ans,dx


def scalar_resolvent_moments(h,x,dx,eps):
    # The exact A-layer complement commutes with its Hamiltonian. Its first
    # three transfer moments can all be formed with one sparse multiplication.
    trial_q=dx-x @ (x.conj().T @ dx)
    hr=h @ trial_q
    result=[trial_q.conj().T @ trial_q,trial_q.conj().T @ hr,hr.conj().T @ hr]
    norms=[np.linalg.norm(trial_q,'fro'),np.linalg.norm(hr,'fro')]
    # ||Delta_A|| <= 12 alpha * 42 < 9. Moving its ket and orthogonal
    # projection costs at most 4 ||Delta_A|| times the frame displacement.
    aq=36*eps+2e-7
    hcap=float(np.max(np.asarray(abs(h).sum(axis=1))))+1e-7
    ah=hcap*aq+2e-7
    errors=[(2*norms[0]+aq)*aq,aq*norms[1]+ah*norms[0]+aq*ah,(2*norms[1]+ah)*ah]
    return [(g+g.conj().T)/2 for g in result],np.array(errors)+2e-7


def scalar_upper(z,offset,floor,moments,errors):
    # A^-1 = 2s I - s^2 A + (I-sA) A^-1 (I-sA), with A >= gI.
    # Each chosen scalar s gives an upper bound through the last residual.
    g=floor-z-2e-9;c=offset-z
    if g<=0:raise ValueError('outside positive scalar resolvent')
    m0,m1,m2=moments
    zm1=m1+c*m0;zm2=m2+2*c*m1+c*c*m0
    den=np.trace(zm2-g*zm1).real
    s=max(0.,min(5.,np.trace(zm1-g*m0).real/den)) if den>1e-12 else 0.
    a0=(2*s-s*s*c)+(1-s*c)**2/g
    a1=-s*s-2*s*(1-s*c)/g
    a2=s*s/g
    error=abs(a0)*errors[0]+abs(a1)*errors[1]+abs(a2)*errors[2]+1e-7
    return a0*m0+a1*m1+a2*m2+error*np.eye(len(m0))


def b_scalar_weight(z,levels,shift,ket,ham,delta,ket_error,second,rb):
    # A does not change and the two A columns stay orthogonal. The true
    # scalar fluctuations in B have separate complementary inverse weights.
    source=delta @ ket
    source-=ket*np.vdot(ket,source)
    results=[];hs=np.eye(len(ket))
    dist=4*rb*ket_error+1e-8
    for ea in levels:
        c=float(ea+shift)-z;gap=float(ea+shift+second)-z-1e-9
        a=ham+c*hs
        dest=np.linalg.solve(a+15*np.outer(ket,ket.conj()),source)
        dest-=ket*np.vdot(ket,dest)
        # Use v=Q_true dest as an approximate solution of A v=w.
        nd=np.linalg.norm(dest);vd=2*ket_error*nd+1e-9
        cap=np.linalg.norm(ham,'fro')+abs(c)+1
        res=np.linalg.norm(source-a @ dest)+dist+cap*vd+2e-8
        linear=(2*np.vdot(source,dest).real-np.vdot(dest,a @ dest).real
                +2*(dist*(nd+vd)+np.linalg.norm(source)*vd)+cap*(2*nd+vd)*vd+2e-8)
        results.append(linear+res**2/gap)
    return np.diag(results)


def all_b_vector_channels(act,basis,ground,total,layer_blocks,spins):
    from strip_index import orbit_frame,expand_frame
    from scipy.linalg import eigh
    geo=orbit_frame(act.states,2,12,3,4)
    ktotal=tuple(map(int,total))
    fb=expand_frame(geo,ktotal,ground[:,None])[:,0]
    digits=(act.states[:,None]//(2**np.arange(11,-1,-1)))%2
    mag=.5-digits
    output={}
    for tag in layer_blocks:
        if tag=='00' or not transferred_square(tag):continue
        x,y=map(int,tag);kb=((ktotal[0]-x)%3,(ktotal[1]-y)%4);bk=f'{kb[0]}{kb[1]}'
        h,he=layer_blocks[bk]
        frame=expand_frame(geo,kb,np.eye(len(h)))
        # The coefficient-phase convention in expand_frame is positive.
        # F(-q) multiplies a translated coordinate by exp(-iq.r).
        ph=np.exp(-2j*np.pi*np.array([x*(j%3)/3+y*(j//3)/4 for j in range(12)]))
        z=fb*(mag @ ph)/np.sqrt(12)
        zz=frame.conj().T @ z
        if np.linalg.norm(frame @ zz-z)>2e-8:raise ValueError('B spin transfer lands in different momentum')
        u,angle,_=spins[bk][1];zs=u.conj().T @ zz
        hv=u.conj().T @ h @ u;ev,vec=eigh((hv+hv.conj().T)/2)
        ortho=np.linalg.norm(vec.conj().T @ vec-np.eye(len(ev)),'fro')+1e-9
        er=np.linalg.norm(hv @ vec-vec*ev,'fro')+4*max(abs(ev))*ortho+2*angle*np.linalg.norm(h,'fro')+he+1e-8
        if er>9e-7:raise ValueError('unresolved complete B transfer spectrum')
        output[tag]=(ev,np.abs(vec.conj().T @ zs)**2)
    return output


def run(folder,previous,sc,spin,band,old,build,focused=None,total_momentum='00',all_b=False,additional=None,second_level=False):
    if build:folder.mkdir(exist_ok=False);save(folder/'model.json',instance(3))
    prev=json.loads(previous.read_bytes());spec=json.loads(sc.read_bytes());rc=json.loads((spin/'receipt.json').read_bytes())
    bdata=json.loads(band.read_bytes());rem=json.loads((old/'interlayer-pairs/receipt.json').read_bytes())
    if (json.loads((folder/'model.json').read_bytes())!=instance(3) or prev['model']!=sha(folder/'model.json')
        or prev['spin_count']!=sha(spin/'receipt.json') or rc['base']!=sha(sc)
        or bdata['count']!=sha(sc) or prev['conditions']!=sha(ROOT/'input/physical_conditions.json')
        or rc['source']!=rem['reference']):raise ValueError('different reference states or physical instance')
    alpha=F(3,176);_,ref,shift,_=layer_split(3,alpha,'3x3');d=F(rem['global_remainder'])
    # Keep the two lowest singlets of A(00) times the lowest B singlet
    # at the required total momentum.
    # All other reference products stay in Q with their spin and momenta.
    from itertools import combinations
    from triplet_schur import b_singlet
    bc=orbit(2);db=Counter(bare_layers()[1]);db.subtract(ref[1]);db=clean(db)
    parts=spin_parts(bblocks(ref[1]),bblocks({p:F(2) for p in combinations(range(12),2)}))
    ktotal=tuple(map(int,total_momentum))
    b=b_singlet(folder,total_momentum,bc,ref[1],db,build,parts[total_momentum][0]);ba=float(b['angle'])
    bp,dd,bw=integer_action(2,ref[1],bc,ktotal);bh=numeric(bp,dd,bw).toarray()
    bq=np.load(folder/f'B-{total_momentum}.npy',allow_pickle=False);bu=(bq[:,0]+1j*bq[:,1])*np.sqrt(bw)
    bu/=np.linalg.norm(bu)
    bp,dd,_=integer_action(2,db,bc,ktotal);bd=numeric(bp,dd,bw).toarray()
    detail=rc['states']['00'];fi=rc['block_lowers']
    if focused:
        deep=json.loads(focused.read_bytes())
        if deep['source']!=rc['source'] or deep['model']!=rc['model'] or deep['alpha']!=rc['alpha']:
            raise ValueError('different focused strip operator')
        for tag,data in deep['block_lowers'].items():
            for s,lower in data.items():
                fi[tag][s]=[str(max(F(a),F(b))) for a,b in zip(fi[tag][s],lower)]
    if additional:
        ext=json.loads(additional.read_bytes())
        if ext['parent']!=sha(spin/'receipt.json') or ext['focused_count']!=sha(focused):
            raise ValueError('selective Ritz floor has different inputs')
        fi['00']['1']=[str(max(F(a),F(b))) for a,b in zip(fi['00']['1'],ext['levels'])]
    s0=[(j,F(z[1]),F(z[2])) for j,z in enumerate(detail['intervals']) if z[0]==0]
    if len(s0)<2:raise ValueError('two certified A(00) singlets required')
    if sha(spin.parent/'phase'/'receipt.json')!=rc['spin_deficit']:raise ValueError('changed spin deficit')
    if s0[1][2]>=F(fi['00']['0'][2]):raise ValueError('two singlets not isolated from higher singlets')
    path=spin/'ritz-00.npz'
    if sha(path)!=detail['state']:raise ValueError('wrong A frame')
    aa=orbit(4);terms=Counter()
    for ss in lower_supports(3,'3x3'):terms.update(remap(ref[0],ss))
    pp,den,w=integer_action(4,clean(terms),aa,(0,0));h=numeric(pp,den,w);del pp
    cj,dd,ww=integer_action(4,{p:F(2) for p in combinations(range(12),2)},aa,(0,0))
    j2=numeric(cj,dd,ww);del cj
    with np.load(path,allow_pickle=False) as dat: ev=dat['values'];xx=dat['frame']
    xs=[];angles=[];levels=[]
    for ii,(idx,lower,upper) in enumerate(s0[:2]):
        x=xx[:,idx]/np.linalg.norm(xx[:,idx]);e=ev[idx]
        leakage=(np.linalg.norm(j2 @ x+45*x)+3e-8)/2
        gap=min([abs(e-float(s0[1-ii][1])),abs(e-float(s0[1-ii][2])),float(F(fi['00']['0'][2]))-e])
        if gap<=0:raise ValueError('A singlet line unresolved')
        ang=2*leakage+2*(np.linalg.norm(h @ x-e*x)+3e-8)/gap
        xs.append(x);angles.append(ang);levels.append(max(F(fi['00']['0'][ii]),lower))
    del j2
    da=Counter(bare_layers()[0]);da.subtract(terms);da=clean(da)
    xframe=np.column_stack(xs)
    a1,a2,ac,dx=layer_compressions(4,'00',aa,da,xframe)
    ma,errors=scalar_resolvent_moments(h,xframe,dx,np.linalg.norm(angles))
    trial=scalar_krylov.prepare(h,xframe,dx,np.linalg.norm(angles))
    del h,dx
    # On products of exact singlets V has zero compression. V maps both
    # species to spin one. Scalar self-energy deviations are orthogonal to
    # that output. Only scalar correlations of A and B enter P V^2 P.
    c=transfer();cb=b['correlations'];gram=np.zeros_like(a1)
    for i in range(12):
        for k in range(12):
            coef=sum(c[i][j]*c[k][l]*cb[relative(j,l)] for j in range(12) for l in range(12))/3
            gram+=float(coef)*ac[relative(i,k)]
    n=len(xs);identity=np.eye(n,dtype=complex);t=a1+(float(b['delta']-shift-d))*identity
    # Nonconstant part of Delta_A outside P. The trial frame is effectively
    # orthonormal, but use the entire Delta_A^2 gram and subtract T_A^2.
    scalar_a=a2-a1 @ a1
    # Bound operator assembly and moving each column of our frame to the
    # normalized reference eigenvector (phase chosen by its overlap).
    ra=float(12*alpha*42);rb=float(12*6/(1024*alpha));eps=math.sqrt(sum(a*a for a in angles))+ba
    # Delta_A differs from its positive self-energy by a constant. Taking
    # ra as a norm bound includes this shift; the same applies to B.
    terr=2*(ra+rb)*eps+5e-7
    werr=(8*ra*ra+8*rb*rb+2*225)*eps+2e-5
    q=scalar_a+float(b['variance'])*identity+gram+werr*identity
    # The A-scalar output retains zero lattice momentum and spin, orthogonal
    # to both selected A states. The B-scalar output excites B only. The
    # remaining V output has spin one in each layer and opposite momenta.
    sf=rc['block_lowers'];scalar_floor=float(F(sf['00']['0'][2])+b['lower']+shift+d)
    b_floor=float(levels[0]+b['second']+shift+d)
    # Put B's vector transfer through its full spin-one resolvent at each
    # momentum. The A spectrum enters only through its certified spin-one
    # floor. For two singlets <F_A,z^dag F_A,z> is one third of the spin
    # structure factor; the three diagonal Cartesian contributions coincide.
    # F_z^{ortho}(q)=sum_j exp(iq.j) s_j^z/sqrt(12). For B the exact
    # magnetic weight is represented explicitly in 924 coordinates.
    cbact,_=component(3,'B',ref[1])
    full_b=all_b_vector_channels(cbact,basis=bc,ground=bu,total=total_momentum,
                                 layer_blocks=bblocks(ref[1]),spins=parts)
    channels=[]
    b_resolved=[];vc=[]
    for tag in sf:
        if tag=='00' or not transferred_square(tag):continue
        kx,ky=map(int,tag);bk=f'{(ktotal[0]-kx)%3}{(ktotal[1]-ky)%4}'
        phase=np.exp(2j*np.pi*np.array([kx*(i%3)/3+ky*(i//3)/4 for i in range(12)]))
        av=sum(f*v for f,v in zip(phase,ac));bv=sum(f*float(v) for f,v in zip(phase,cb))
        norm=transferred_square(tag)*bv.conjugate()*av/3
        channels.append((float(F(sf[tag]['1'][0])+parts[bk][1][2]+shift+d),(norm+norm.conj().T)/2))
        energyB,weightsB=full_b[tag]
        if abs(weightsB.sum()-bv.real/3)>3e-6:
            raise ValueError('B vector norm differs from the independent scalar correlation')
        eA=float(F(sf[tag]['1'][0])+shift+d)
        b_resolved.append((eA,energyB,weightsB,(av+av.conj().T)*transferred_square(tag)/2))
        global_a=min(F(v[0]) for v in sf[tag].values())
        sec=TransferBlock(tag,aa,clean(terms),xframe,energyB,weightsB,float(global_a)-1e-8)
        # In a singlet, the Sz transfer Gram equals one third of the
        # scalar structure factor. The known non-singlet trial displacement
        # and its operator bound also cover transition matrix elements.
        if np.linalg.norm(3*sec.initial-av,'fro')>2e-5:
            raise ValueError('A vector-transfer amplitudes disagree with the scalar contraction')
        vc.append((tag,transferred_square(tag),sec))
    if np.linalg.norm(sum(m for _,m in channels)-gram,'fro')>1e-5:
        raise ValueError('unmatched transfer-channel Gram')
    # Replacing both factors of the product frame costs eps in operator norm.
    # For V channels the positive sum of unweighted norm errors is bounded
    # by (1+1/eta)(15 eps)^2 I. A 1e-7 term covers Gram assembly and Fourier phases.
    eta=.002
    weighted_cap=8*ra**2*eps+2e-5
    complement=[]
    for ka,sub in fi.items():
        kx,ky=map(int,ka);kb=f'{(ktotal[0]-kx)%3}{(ktotal[1]-ky)%4}'
        for sb,(_,_,eb) in parts[kb].items():
            if ka=='00' and sb==0:
                complement.extend((F(sub['0'][2])+b['lower'],levels[0]+b['second']))
            else:complement.append(F(sub[str(sb)][0])+eb)
    ef=min(complement)+shift+d;e=np.diag([float(z+b['lower']+shift+d) for z in levels])
    if all_b:
        from b_singlet_space import calculate
        dest=folder/'full-B'
        binding=dict(prior=sha(previous),spin=sha(spin/'receipt.json'),focused=sha(focused) if focused else None,
                     band=sha(band),remainder=sha(old/'interlayer-pairs/receipt.json'),
                     selective=sha(additional) if additional else None)
        return calculate(dest,prev,sf,trial,vc,a1,angles,levels,bh,bd,parts[total_momentum][0][0],
                         parts,bblocks(ref[1]),cbact,shift,d,instance(3),build,binding,ktotal,second_level)
    lo=float(levels[0]+b['lower']+shift+d)-1e-6;hi=float(ef)
    for _ in range(44):
        z=(lo+hi)/2;g=float(ef)-z-1e-10
        if g<=0:hi=z;continue
        gw=min(f-z-1e-9 for f,_ in channels)
        bgap=b_floor-z-1e-9;agap=scalar_floor-z-1e-9
        variants=[q/g]
        if min(gw,bgap,agap)>0:
            weight=(1+eta)*sum(m/(f-z-1e-9) for f,m in channels)
            weight+=((1+1/eta)*(15*eps)**2+1e-7)*identity/gw
            wa=scalar_upper(z,float(b['lower']+shift+d),scalar_floor,ma,errors)
            wb=(float(b['variance'])+8*rb**2*ba+2e-7)*identity/bgap
            variants.append(weight+wb+(scalar_a+weighted_cap*identity)/agap)
            variants.append(weight+wb+wa)
            # Work in the certified B singlet frame. Its polar displacement
            # is included in the error of the singlet ground line.
            bf=parts[total_momentum][0][0];bb=bf.conj().T @ bu;bb/=np.linalg.norm(bb)
            be=ba+2*parts[total_momentum][0][1]+1e-8
            wb2=b_scalar_weight(z,levels,shift+d,bb,bf.conj().T @ bh @ bf,bf.conj().T @ bd @ bf,be,b['second'],rb)
            variants.append(weight+wa+wb2)
            variants.append(weight+scalar_krylov.upper(z,float(b['lower']+shift+d),scalar_floor,trial)+wb2)
            bw=sum((wB/(eA+eB-z-1e-6)).sum()*matrix for eA,eB,wB,matrix in b_resolved)
            # The spectral representation of the complete B transfer uses
            # a polar frame, the exact normalized-singlet ket and the same
            # vector error inequality as the unweighted channels.
            bw=(1+eta)*bw+((1+1/eta)*(15*eps)**2+2e-6)*identity/gw
            variants.append(bw+scalar_krylov.upper(z,float(b['lower']+shift+d),scalar_floor,trial)+wb2)
            # Rotational invariance of each exact A singlet multiplies the
            # one Cartesian A transfer by three. Exact B isotropy supplies
            # its independently verified distribution over the B spectrum.
            direct=3*sum(mult*sec.evaluate(z,float(shift+d)) for _,mult,sec in vc)
            floor_all=min(sec.floor+min(sec.bvals)+float(shift+d)-z-1e-6 for _,_,sec in vc)
            if floor_all>0:
                direct=(1+eta)*direct+((1+1/eta)*(45*eps)**2+3e-6)*identity/min(floor_all,gw)
                variants.append(direct+scalar_krylov.upper(z,float(b['lower']+shift+d),scalar_floor,trial)+wb2)
        passed=False
        for var in variants:
            bb=t+var
            try:x=np.linalg.solve(bb,t)
            except np.linalg.LinAlgError:x=np.zeros_like(t)
            a=e-z*identity+t @ x+x.conj().T @ t-x.conj().T @ bb @ x
            vals,er=audit_dense((a+a.conj().T)/2);nx=np.linalg.norm(x,'fro')
            margin=er+terr*(2*nx+nx**2)+2e-7*(1+nx**2/g)+1e-9
            passed|=vals[0]>=margin
        if passed:lo=z
        else:hi=z
    val=downward(lo,9);cl=dict(prev['sectors']);key=total_momentum+':0';cl[key]=str(max(F(cl[key]),val))
    rec=dict(model=prev['model'],conditions=prev['conditions'],units='total/J_ref',shape=[3,4],scope='global-ground-energy',
             lower=str(min(map(F,cl.values()))),sectors=cl,prior=sha(previous),spin_count=sha(spin/'receipt.json'),
             trial_complement=str(ef),A_ket_errors=angles,B_ket_error=ba,sector=key,sector_lower=str(val))
    if focused:rec['focused_count']=sha(focused)
    print('two A singlets in coupled physical sector',float(val),'complement',float(ef),'global',float(F(rec['lower'])),flush=True)
    if build:save(folder/'construction.json',rec)
    else:
        if rec!=json.loads((folder/'construction.json').read_bytes()):raise ValueError('two-singlet compression changed')
        save(folder/'receipt.json',rec)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=('build','verify'))
    for f in ('folder','previous','count','spin','band','old'):p.add_argument(f,type=Path)
    p.add_argument('--focused',type=Path);p.add_argument('--momentum',choices=('00','02'),default='00')
    p.add_argument('--all-b-singlets',action='store_true');p.add_argument('--selective',type=Path)
    p.add_argument('--second-level',action='store_true')
    a=p.parse_args()
    if a.second_level and not a.all_b_singlets:p.error('--second-level uses the full B singlet frame')
    run(a.folder,a.previous,a.count,a.spin,a.band,a.old,a.mode=='build',a.focused,a.momentum,a.all_b_singlets,a.selective,a.second_level)
