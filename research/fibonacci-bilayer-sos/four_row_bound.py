"""A certified lower bound on the complete A layer from four overlapping strip spectra."""
import argparse
from fractions import Fraction as F
import json
import math
from pathlib import Path
import numpy as np
from scipy.linalg import eigh

from bilayer import ROOT
from certificate import sha,save
from rectangular_tori import instance,layer_split,component,momentum_blocks
from strip_index import orbit_frame,local_spectrum,ladder,orthogonal


def downward(x,places=10):
    return F(math.floor(x*10**places)-1,10**places)


def component_rows(states,records,act,cut):
    """Lift the certified central-weight bands by the SU(2) ladder.

    The levels used here are simple within their own momentum sector. The
    upper cut selects entire representations even when several momenta agree.
    """
    slots=[]
    for k,(vals,low,eps,err) in enumerate(records):
        selected=np.flatnonzero(vals<cut)
        if len(selected)>low.shape[1]:
            raise ValueError('more eigenvectors needed at this cut')
        for i in selected:
            v=low[:,i:i+1]
            _,up=ladder(4,9,states,v,True)
            casimir=np.linalg.norm(up)**2+.75
            spin2=int(round(np.sqrt(4*casimir+1)-1))
            S=spin2/2
            if spin2<1 or spin2%2!=1 or abs(casimir-S*(S+1))>.02:
                raise ValueError('undetermined local spin')
            dist=min((abs(vals[i]-vals[j]) for j in range(len(vals)) if j!=i),default=100.)
            if dist<=2*err:
                raise ValueError('overlapping enclosures inside one momentum')
            # Check this particular vector in the full magnetic coordinates.
            # For an isolated level, its residual controls its angle to that level.
            G=orbit_frame(states,4,9,3,1)
            phases=[(-.5+1j*math.sqrt(3)/2)**(j*k) for j in range(3)]
            proj=sum(phases[j]*v[np.argsort(G[1][j])] for j in range(3))/3
            leakage=np.linalg.norm(v-proj)+1e-10
            residual=np.linalg.norm(act @ v-vals[i]*v)+1e-9
            # The exact character projection commutes with the strip Hamiltonian.
            # Its residual is the projection of h v - e v and can only decrease.
            delta=4*residual/(dist-2*err)+4*leakage
            # The same eigenvector has definite S by joint SU(2) invariance.
            # Bound the error in its measured S^2 (operator norm 195.75).
            if abs(casimir-S*(S+1)) + 410*delta +1e-6 >= 1:
                raise ValueError('spin purity is not certified')
            slots.append((k,int(i),float(vals[i]),S,v,delta))
    return slots


def all_weights(states,slots):
    vectors=[]
    for k,i,e,S,v,delta in slots:
        start=v
        vectors.append((k,i,e,1,states,start[:,0],delta))
        for sign in (-1,1):
            m=.5;s=states;u=start;err=delta
            while (m<S if sign>0 else m>-S):
                amp=math.sqrt(S*(S+1)-m*(m+sign))
                t,w=ladder(4,9,s,u,sign>0)
                # Project out all other total spins via commuting H rather than
                # propagating the full-space ladder norm on a contaminated seed.
                # Normalize the computed column, and use its direct local
                # residual for a fresh, weight-independent angle bound below.
                w=w/amp
                m+=sign
                vectors.append((k,i,e,int(2*m),t,w[:,0],err))
                s,u=t,w
    return vectors


def audit_weight_vectors(cols,terms,records):
    """Every local weight spectrum is contained in the central-weight spectrum."""
    from bilayer import matrix
    output=[]
    for m in sorted(set(v[3] for v in cols)):
        subset=[v for v in cols if v[3]==m]
        act=matrix((4,)*9,terms,m)
        h=act.numeric()
        for k,i,e,twice,states,vec,original in subset:
            if not np.array_equal(states,act.states):
                raise ValueError('incompatible magnetic basis')
            vec=vec/np.linalg.norm(vec)
            # Reduce any floating translation contamination by comparison to
            # its exact character projector (disjoint three-site orbits).
            geo=orbit_frame(states,4,9,3,1)
            omega=(-1+np.sqrt(3)*1j)/2
            phase=np.array([1,omega**k,omega**(2*k)])
            projected=sum(phase[j]*vec[np.argsort(geo[1][j])] for j in range(3))/3
            leakage=np.linalg.norm(projected-vec)+1e-10
            resid=np.linalg.norm(h @ vec-e*vec)+1e-9
            # Distance to every other eigenvalue in this k is bounded from the
            # complete M=1/2 frame; restricting to other weights can only remove levels.
            vals,_,_,err=records[k]
            gap=min(np.delete(np.abs(vals-e),i))-err
            if gap<=0:
                raise ValueError('uncertified local level spacing')
            delta=3*resid/gap+3*leakage+1e-9
            if delta>=.01:
                raise ValueError('lifted space is not certified')
            output.append((k,i,e,twice,states,vec,delta))
    return output


def grams(cols,all_four=False):
    """Lift each local column with the missing row to the full central weight.

    The two common rows contribute an index of length 4096. Compact row end
    labels permit the complete overlap Gram to be assembled in weight blocks.
    """
    entries=[];raw=[]
    row=np.arange(64)
    row_weight=9-2*sum((row//4**j)%4 for j in range(3))
    for k,i,e,m,states,v,delta in cols:
        omitted=row[row_weight==-m]
        if not len(omitted):
            continue
        full=np.zeros(4**9,complex);full[states]=v
        raw.append(full.reshape(64,64,64))
        entries.append((k,i,e,omitted,delta))
    offsets=np.cumsum([0]+[len(t[3]) for t in entries])
    n=int(offsets[-1])
    gram=np.zeros((n,n),complex)
    opposite=np.zeros((n,n),complex) if all_four else None
    for i,(a,ta) in enumerate(zip(raw,entries)):
        for j,(b,tb) in enumerate(zip(raw,entries)):
            aend=a[tb[3]].reshape(len(tb[3]),4096)
            bend=b[:,:,ta[3]].reshape(4096,len(ta[3]))
            gram[offsets[i]:offsets[i+1],offsets[j]:offsets[j+1]]=(aend.conj() @ bend).T
            if all_four:
                amid=a[:,tb[3],:].transpose(1,0,2).reshape(len(tb[3]),4096)
                # For the opposite columns, their two retained rows occur in
                # opposite cyclic order: (b,d) for one and (d,b) for the other.
                bmid=b[:,ta[3],:].transpose(2,0,1).reshape(4096,len(ta[3]))
                opposite[offsets[i]:offsets[i+1],offsets[j]:offsets[j+1]]=(amid.conj() @ bmid).T
    errors=np.sqrt(sum((offsets[i+1]-offsets[i])*x[4]**2 for i,x in enumerate(entries)))
    return gram,opposite,entries,offsets,float(errors)


def hermitian_upper(h):
    n=len(h)
    v,x=eigh(h,check_finite=False)
    eps=np.linalg.norm(x.conj().T @ x-np.eye(n),'fro')+20*n*n*2**-53
    rho=np.linalg.norm(h @ x-x*v,'fro')+64*n*n*2**-53*(1+np.max(np.abs(v)))
    if eps>.01:
        raise ValueError('unresolved norm of finite moment Gram')
    return v[-1]+(rho+2*max(abs(v))*eps)/(1-eps)+1e-10


def compute(folder,records,states,alpha,old,cut=-8.795,threshold=-8.8):
    _,terms,shift,_=layer_split(3,alpha,'3x3')
    if not math.isfinite(cut) or not math.isfinite(threshold) or threshold>=cut:
        raise ValueError('threshold is outside the selected strip-band coverage')
    from bilayer import matrix
    act=matrix((4,)*9,terms[0]).numeric()
    slots=component_rows(states,records,act,cut)
    cols=audit_weight_vectors(all_weights(states,slots),terms[0],records)
    ov,opp,entries,offsets,basis_err=grams(cols,True)
    if np.max(abs(opp-opp.conj().T))>1e-8:
        raise ValueError('opposite-strip contraction violates Hermiticity')
    maxerr=max(s[3] for s in records)
    levels=np.concatenate([np.full(len(j[3]),j[2]) for j in entries])
    t=threshold
    take=np.flatnonzero(levels<t+maxerr+1e-9)
    if not len(take): raise ValueError('empty strip deficit')
    w=np.maximum(t-levels[take]+maxerr+1e-9,0)
    # A cutoff above the last computed band is not permitted.
    if min(min(e[e>=cut])-t for e,_,_,_ in records)<maxerr+1e-9:
        raise ValueError('unresolved spectral coverage above the threshold')
    # Vertical translations of the embedded frame yield a block-circulant
    # four-column Gram. Its characters reduce the calculation to four
    # blocks of the same size as the one-strip deficit.
    p=ov[np.ix_(take,take)]*np.sqrt(w[:,None]*w[None,:])
    pp=opp[np.ix_(take,take)]*np.sqrt(w[:,None]*w[None,:])
    diag=np.diag(w)
    # Entrywise complex dots of length 4096 on two unit vectors.
    # Projection and ladder errors are column norms with an operator
    # bound from the Frobenius norm of the entire lifted frame.
    loss=4*max(w)*(2*basis_err+basis_err*basis_err + len(w)*4e-11)+1e-8
    values=[]
    for phase in (1,1j,-1,-1j):
        h=diag+phase*p+phase.conjugate()*p.conj().T+(phase**2).real*(pp+pp.conj().T)/2
        values.append(hermitian_upper(h))
    lam=max(values)+loss
    a_lower=downward(4*(t-1e-10)-lam)
    print(f'four-strip cut {t} d={len(w)} lower_A={float(a_lower):.8f}',flush=True)
    oldrec=json.loads(old.read_bytes())
    problem=json.loads((old.parent/'problem.json').read_bytes())
    lowerproof=json.loads((old.parent/'certificate.json').read_bytes())
    if (oldrec['shape']!=[3,4] or F(oldrec['alpha'])!=alpha or oldrec['scope']!='global-ground-energy'
            or F(oldrec['constant'])!=shift or problem['model']!=sha(folder/'model.json')
            or problem['conditions']!=sha(ROOT/'input/physical_conditions.json')
            or lowerproof['problem']!=sha(old.parent/'problem.json') or F(problem['alpha'])!=alpha):
        raise ValueError('different local lower witness')
    # Re-open and directly re-evaluate the small whole-layer B matrices. A
    # complete orthonormal eigenframe plus its backward error independently
    # authorizes the B lower endpoint, even without the older Gram factors.
    act,g=component(3,'B',terms[1])
    bb=[]
    from strip_index import polar_audit
    for tag,p,d,w in momentum_blocks(act,*g):
        h,rounding=orthogonal(p,d,w)
        vals,x=eigh(h.toarray(),check_finite=False)
        _,err=polar_audit(h,vals,x)
        bb.append(downward(vals[0]-err-rounding-1e-9))
    lower=a_lower+min(bb)+shift
    return dict(model=sha(folder/'model.json'),conditions=sha(ROOT/'input/physical_conditions.json'),
        baseline_receipt=sha(old),shape=[3,4],scope='global-ground-energy',energy='total/J_ref',
        alpha=str(alpha),cut=float(t),deficit_dimension=len(take),deficit_norm_bound=lam,
        overlap_loss=loss,layer_A_lower=str(a_lower),layer_B_lower=str(min(bb)),lower=str(lower),local_frame_error=maxerr,
        local_levels=[dict(momentum=k,level=i,energy=e,spin=S) for k,i,e,S,v,d in slots],
        frame_sha256={str(k):sha(folder/'local-bands'/f'local-{k}0.npz') for k in range(3)})


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=('build','verify'));p.add_argument('folder',type=Path)
    p.add_argument('local_receipt',type=Path)
    p.add_argument('--cut',type=float,default=-8.795)
    p.add_argument('--threshold',type=float,default=-8.8)
    p.add_argument('--result-name',default='four-row')
    a=p.parse_args()
    if a.mode=='build': save(a.folder/'model.json',instance(3))
    if json.loads((a.folder/'model.json').read_bytes())!=instance(3):
        raise ValueError('model mismatch')
    # local_spectrum verifies every full eigenframe before any count is used.
    states,records=local_spectrum(a.folder/'local-bands',F(3,176),'verify')
    receipt=compute(a.folder,records,states,F(3,176),a.local_receipt,a.cut,a.threshold)
    if not a.mode=='build':
        first=json.loads((a.folder/f'{a.result_name}-build.json').read_bytes())
        if (first['lower']!=receipt['lower'] or first['frame_sha256']!=receipt['frame_sha256']
            or first['baseline_receipt']!=receipt['baseline_receipt']):
            raise ValueError('lower and dependencies differ on replay')
    save(a.folder/f'{a.result_name}-{a.mode}.json',receipt)
    print('four rows',receipt['cut'],receipt['deficit_dimension'],float(F(receipt['lower'])),flush=True)
