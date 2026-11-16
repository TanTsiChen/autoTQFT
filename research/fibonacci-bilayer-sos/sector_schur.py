"""Short the positive interlayer remainder onto the reference A singlet and the entire B layer."""
import argparse
from collections import Counter
from fractions import Fraction as F
from itertools import combinations,product
import json
from pathlib import Path
import numpy as np
from scipy.linalg import eigh,solve
from bilayer import ROOT,clean
from certificate import save,sha
from full_layer_trial import bare_layers
from four_row_bound import downward
from low_product_lift import sqrt_upper
from rectangular_tori import instance,component,momentum_blocks,layer_split
from strip_index import orthogonal
from strip_schur_count import audit_dense
from whole_layer_upper import relative,transfer


def bblocks(terms):
    act,geo=component(3,'B',clean(terms))
    blocks={}
    for k,p,d,w in momentum_blocks(act,*geo):
        h,e=orthogonal(p,d,w);blocks[k]=(h.toarray(),e)
    return blocks


def spin_parts(ham,jj):
    # Use the M=0 Casimir to represent all physical B spins. For each
    # approximate column the distance to the exact spin subspace is at most
    # its direct Casimir residual divided by the nearest different S(S+1).
    out={}
    for k,(j,error) in jj.items():
        j=j+9*np.eye(len(j));v,x=eigh(j)
        spins=np.rint((np.sqrt(np.maximum(0,1+4*v))-1)/2).astype(int)
        if min(spins)<0 or max(spins)>6:raise ValueError('unrecognized B spin')
        h,herr=ham[k];sectors={}
        for s in sorted(set(map(int,spins))):
            u=x[:,spins==s];n,m=u.shape;J=s*(s+1)
            others=[abs(t*(t+1)-J) for t in range(7) if t!=s]
            leak=(np.linalg.norm(j @ u-J*u,'fro')+error*(m**.5)+1e-9)/min(others)
            ortho=np.linalg.norm(u.conj().T @ u-np.eye(m),'fro')+1e-9
            # The polar factor of P_s u is an isometry in exact spin S.
            angle=leak+2*(ortho+leak**2)
            if angle>1e-6:raise ValueError('B spin frame is unresolved')
            z=(u.conj().T @ h @ u);v0,derr=audit_dense((z+z.conj().T)/2)
            loss=derr+herr+2*angle*np.linalg.norm(h,'fro')+1e-8
            sectors[s]=(u,angle,downward(v0[0]-loss))
        if sum(v[0].shape[1] for v in sectors.values())!=len(j):raise ValueError('missing B spin')
        out[k]=sectors
    return out


def covariance(corr):
    c=transfer()
    coeff=[[sum(c[i][r]*c[j][s]*corr[relative(i,j)] for i,j in product(range(12),repeat=2))/3
            for s in range(12)] for r in range(12)]
    if any(coeff[r][s]!=coeff[s][r] for r,s in combinations(range(12),2)):raise ValueError('asymmetric spin correlations')
    terms={};rnd=F(0)
    for r,s in combinations(range(12),2):
        val=2*coeff[r][s];approx=F(round(val*2**30),2**30)
        if approx:terms[r,s]=approx
        rnd+=F(3,4)*abs(val-approx)
    return bblocks(terms),F(3,4)*sum(coeff[i][i] for i in range(12)),rnd


def compatible(a,s,t):
    return abs(a-s)<=t<=a+s


def a_levels(tag,levels,fine,excited,low_spin):
    for s in range(19):
        is_low=s==low_spin
        if excited and is_low:
            yield s,max(levels[tag][1],fine[tag][str(s)][1])
        else:
            global_floor=levels[tag][1] if low_spin is not None and not is_low else levels[tag][0]
            yield s,max(global_floor,fine[tag][str(s)][0])


def read_spin(path,spec):
    if not path:return None
    rec=json.loads(path.read_bytes())
    if (rec['source']!=spec['source'] or rec['model']!=spec['model'] or rec['conditions']!=spec['conditions']
        or rec['alpha']!=spec['alpha'] or set(rec['block_lowers'])!=set(spec['block_lowers'])):
        raise ValueError('different spin-resolved spectral comparison')
    return {k:{s:list(map(F,v)) for s,v in w.items()} for k,w in rec['block_lowers'].items()}


def sector_floor(k,t,levels,low_band,bparts,fine=None):
    # The reference H_A and H_B conserve their spins and momenta separately.
    # A(00)'s isolated singlet is removed. A(02)'s first state is the
    # identified triplet. For the other A levels allow every spin 0,...,18.
    xx,yy=map(int,k);bound=[]
    for a,fs in levels.items():
        x,y=map(int,a);btag=f'{(xx-x)%3}{(yy-y)%4}'
        for s,(_,_,eb) in bparts[btag].items():
            if fine is not None:
                for sa,ea in a_levels(a,levels,fine,a=='00',{'00':0,'02':1}.get(a)):
                    if compatible(sa,s,t):bound.append(ea+eb)
                continue
            if a=='02' and compatible(low_band[a]['spin'],s,t):bound.append(fs[0]+eb)
            af=fs[1] if a in ('00','02') else fs[0]
            if any(compatible(d,s,t) for d in range(19)):bound.append(af+eb)
    return min(bound)


def matrix_schur(z,e,h,t0,w,dt,g):
    """Lower Schur form from X*B X >= 0; the test is affine in the unknown scalar mean."""
    dim=len(h);I=np.eye(dim)
    if g<=0:return -np.inf
    b=t0+w/g
    try:x=solve(b,t0,assume_a='her',check_finite=False)
    except np.linalg.LinAlgError:x=np.zeros_like(t0)
    best=np.inf
    for off in (-dt,dt):
        t=t0+off*I;b=t+w/g
        val=h+(e-z)*I+t @ x+x.conj().T @ t-x.conj().T @ b @ x
        val=(val+val.conj().T)/2
        ev,err=audit_dense(val)
        # Each input matrix has been certified within 2e-6 in these
        # coordinates. Include input, scalar and dense-product roundoff.
        nx=np.linalg.norm(x,'fro');nb=np.linalg.norm(b,'fro');nt=np.linalg.norm(t,'fro')
        ro=2e-6*(1+2*nx+(1+1/g)*nx**2)+1e-10*(1+nt*nx+nb*nx**2)
        best=min(best,ev[0]-err-ro)
    return best


def run(folder,sc,band,source,build,spin_count=None):
    if build:folder.mkdir(exist_ok=False);save(folder/'model.json',instance(3))
    spec=json.loads(sc.read_bytes());mom=json.loads(band.read_bytes())
    rem=json.loads((source/'interlayer-pairs/receipt.json').read_bytes())
    if (json.loads((folder/'model.json').read_bytes())!=instance(3)
        or any(v['model']!=sha(folder/'model.json') or v['conditions']!=sha(ROOT/'input/physical_conditions.json')
               or v['alpha']!='3/176' or v['shape']!=[3,4] for v in (spec,mom,rem))
        or mom['count']!=sha(sc) or spec['source']!=rem['reference']):
        raise ValueError('different physical or reference operator')
    alpha=F(spec['alpha']);_,ref,shift,_=layer_split(3,alpha,'3x3');d=F(rem['global_remainder'])
    spectra={k:list(map(F,f)) for k,f in spec['block_lowers'].items()}
    fine=read_spin(spin_count,spec)
    low=mom['sectors']
    for tag,row in low.items():
        spin=0 if tag=='00' else 1;err=F(row['ket_error'])
        # ||J_A^2|| = 18*19 and the neighboring spin labels differ by at least two.
        if abs(F(row['spin_squared'])-spin*(spin+1))+2*342*err>=1:
            raise ValueError('uncertified low A spin')
        row['spin']=spin
    ground=low['00'];a=F(ground['energy_low']);angle=F(ground['ket_error'])
    ra=12*alpha*42
    dt=2*ra*angle
    # The B-layer exchange correction can have a scalar offset of either sign.
    # The full positive square is R_A+R_B+V and includes -shift.
    delta=Counter(bare_layers()[1]);delta.subtract(ref[1])
    ham=bblocks(ref[1]);db=bblocks(delta)
    jj=bblocks({p:F(2) for p in combinations(range(12),2)})
    spin=spin_parts(ham,jj)
    vv,ci,cr=covariance(list(map(F,ground['correlations'])))
    eta=F(1,64)
    # Rotate the trial independently in A. For every test vector in B,
    # ||V (g tensor u)|| <= ||V (trial tensor u)||_rms + 15 ||g-trial|| ||u||.
    vadd=(1+1/eta)*(15*angle)**2
    va=(sqrt_upper(F(ground['delta_variance']))+ra*angle)**2
    tadd=F(ground['delta_energy'])-shift-d
    wconst=va+vadd+(1+eta)*(ci+cr)
    floors={};complements={}
    for k in spectra:
        h,eh=ham[k];t,et=db[k];v,ev=vv[k]
        for total in range(25):
            ef=sector_floor(k,total,spectra,low,spin,fine)+shift+d
            key=f'{k}:{total}';complements[key]=str(ef)
            if total not in spin[k]:
                floors[key]=str(ef);continue
            u,angle_b,eb=spin[k][total];n=u.shape[1]
            def compress(mat,add,err):
                q=u.conj().T @ mat @ u;z=(q+q.conj().T)/2+float(add)*np.eye(n)
                if 2*angle_b*np.linalg.norm(mat,'fro')+err+1e-10>=2e-6:
                    raise ValueError('compressed matrix exceeds the arithmetic allowance')
                return z
            hh=compress(h,0,eh);tt=compress(t,tadd,et)
            ww=compress(float(1+eta)*v,wconst,float(1+eta)*ev)
            lo=min(float(ef),float(a+shift+d+eb))-1e-5;hi=float(ef)
            for _ in range(36):
                z=(lo+hi)/2;g=float(ef)-z-1e-10
                if matrix_schur(z,float(a+shift+d),hh,tt,ww,float(dt)+1e-12,g)>=0:lo=z
                else:hi=z
            floors[key]=str(downward(lo,8))
    minimum=min(map(F,floors.values()));order=sorted(floors,key=lambda s:F(floors[s]))
    print('coupled whole-B Schur',float(minimum),[(k,float(F(floors[k]))) for k in order[:9]],flush=True)
    rec=dict(model=spec['model'],conditions=spec['conditions'],shape=[3,4],units='total/J_ref',
             scope='global-ground-energy',lower=str(minimum),count=sha(sc),band=sha(band),
             remainder=sha(source/'interlayer-pairs/receipt.json'),sector_lowers=floors,
             complementary_floors=complements)
    if spin_count:rec['spin_count']=sha(spin_count)
    if build:save(folder/'construction.json',rec)
    else:
        if json.loads((folder/'construction.json').read_bytes())!=rec:raise ValueError('whole-B Schur replay failed')
        save(folder/'receipt.json',rec)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=('build','verify'))
    for f in ('folder','count','band','source'):p.add_argument(f,type=Path)
    p.add_argument('--spin-count',type=Path)
    opt=p.parse_args();run(opt.folder,opt.count,opt.band,opt.source,opt.mode=='build',opt.spin_count)
