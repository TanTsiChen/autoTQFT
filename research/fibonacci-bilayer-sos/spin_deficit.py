"""Certified spin-resolved spectrum of the full corrected A layer from three-row deficits."""
import argparse
from fractions import Fraction as F
import json
import math
from pathlib import Path
import numpy as np
from scipy.linalg import eigh
from scipy.sparse import coo_matrix
from bilayer import ROOT,matrix
from certificate import save,sha
from character_deficit import overlap
from four_row_bound import component_rows,all_weights,audit_weight_vectors,downward
from rectangular_tori import instance,layer_split
from strip_index import local_spectrum,ladder
from strip_schur_count import audit_dense


def row_plus():
    q=np.arange(64);dest=np.zeros((64,64))
    for stride in (1,4,16):
        bit=(q//stride)%4;use=bit>0
        dest[q[use]-stride,q[use]]=np.sqrt(bit[use]*(4-bit[use]))
    return dest


def ladder_phase_error(cols):
    # Angles to individual local lines do not by themselves fix relative
    # phases along a multiplet. Check the normalized ladder step on each
    # branch starting at M=1/2. Projection onto the exact eigenline commutes
    # with the ladder, whose reduced matrix element is real and positive.
    data={(k,i,m):(states,v) for k,i,e,m,states,v,delta in cols}
    longest=max(abs(m-1)//2 for k,i,m in data)
    largest=0.
    for m in sorted({a[2] for a in data}):
        signs=(1,-1) if m==1 else ((1,) if m>1 else (-1,))
        for sign in signs:
            ids=[(k,i) for k,i,j in data if j==m and (k,i,m+2*sign) in data]
            for start in range(0,len(ids),24):
                group=ids[start:start+24];k,i=group[0]
                states=data[k,i,m][0]
                vv=np.column_stack([data[k,i,m][1] for k,i in group])
                dst,raised=ladder(4,9,states,vv,sign>0)
                expected=np.column_stack([data[k,i,m+2*sign][1] for k,i in group])
                norms=np.linalg.norm(raised,axis=0)
                if np.min(norms)<.5 or not np.array_equal(dst,data[k,i,m+2*sign][0]):
                    raise ValueError('incorrect normalized multiplet step')
                err=np.max(np.linalg.norm(raised/norms-expected,axis=0))+2e-10
                largest=max(largest,err)
    # All individual projections have modulus above .99 (weight audit).
    # Normalizing their scalar coefficients costs less than 3 per step.
    return 3*longest*largest


def coupled_frame(entries,off,cols):
    # Each exact strip irrep has the ladder phases inherited from its single
    # M=1/2 seed. Leaving its free row in the product basis fixes all phases.
    spins={}
    for k,i,e,m,*_ in cols:spins[k,i]=max(spins.get((k,i),0),abs(m))
    groups={}
    for j,((k,i,m),e,u,d) in enumerate(entries):groups.setdefault((k,i),[]).append(j)
    row=row_plus();rows={};start={};error=0.
    for tag,ix in groups.items():
        s2=spins[tag];s=s2/2
        ids=np.concatenate([np.arange(off[j],off[j+1]) for j in ix])
        plus=np.zeros(((s2+1)*64,len(ids)),complex)
        cc=0
        for j in ix:
            m=entries[j][0][2];u=entries[j][2];dim=u.shape[1];n=(m+s2)//2
            pos=slice(cc,cc+dim)
            plus[n*64:(n+1)*64,pos]=row @ u
            if m<s2:
                plus[(n+1)*64:(n+2)*64,pos]=math.sqrt(s*(s+1)-m/2*(m/2+1))*u
            cc+=dim
        cas=plus.conj().T @ plus;ev,x=eigh(cas)
        label=np.rint((np.sqrt(np.maximum(0,4*ev+1))-1)/2).astype(int)
        if np.max(abs(ev-label*(label+1)))>1e-8:raise ValueError('incomplete Casimir representation')
        for t in np.unique(label):
            u=x[:,label==t];n,m=u.shape;t=int(t);j=t*(t+1)
            den=min(abs(j-f*(f+1)) for f in range(19) if f!=t)
            # Building J_+ uses at most three row additions and each column
            # has at most three row Fourier coefficients per orbit. Bound its
            # Casimir product error in Frobenius norm with the standard dot bound.
            cap=(8*plus.shape[0]+32)*2**-53*np.linalg.norm(plus,'fro')**2+2e-10
            leakage=(np.linalg.norm(cas @ u-j*u,'fro')+cap*np.sqrt(m)+2e-10)/den
            orth=np.linalg.norm(u.conj().T @ u-np.eye(m),'fro')+1e-11
            error=max(error,leakage+2*(orth+leakage**2))
            cc=start.get(t,0);start[t]=cc+m
            rr,ss=np.indices(u.shape)
            rows.setdefault(t,[]).append((ids[rr.ravel()],cc+ss.ravel(),u.ravel()))
    frame={t:coo_matrix((np.concatenate([a[2] for a in rr]),
                         (np.concatenate([a[0] for a in rr]),np.concatenate([a[1] for a in rr]))),
                         shape=(int(off[-1]),start[t])).tocsr() for t,rr in rows.items()}
    if sum(q.shape[1] for q in frame.values())!=off[-1] or error>1e-5:
        raise ValueError('incomplete spin/momentum deficit basis')
    return frame,error


def run(folder,source,base,build,threshold=None,only_k=None):
    if build:folder.mkdir(exist_ok=False);save(folder/'model.json',instance(3))
    existing=json.loads(base.read_bytes());seed=json.loads((source/'enriched-verify.json').read_bytes())
    if (json.loads((folder/'model.json').read_bytes())!=instance(3) or existing['model']!=sha(folder/'model.json')
        or existing['conditions']!=sha(ROOT/'input/physical_conditions.json') or existing['source']!=sha(source/'enriched-verify.json')
        or existing['alpha']!='3/176' or existing['threshold']!=-7.9):raise ValueError('different deficit model')
    for k in range(3):
        if sha(source/'local-bands'/f'local-{k}0.npz')!=seed['frame_sha256'][str(k)]:raise ValueError('changed strip frames')
    alpha=F(3,176);_,terms,_,_=layer_split(3,alpha,'3x3');t=existing['threshold'] if threshold is None else threshold
    if not -8.5<t<-7.0:raise ValueError('cutoff outside the retained local-frame range')
    states,recs=local_spectrum(source/'local-bands',alpha,'verify',columns=300 if threshold is not None else 135)
    err=max(p[3] for p in recs)
    if min(np.min(abs(p[0]-t)) for p in recs)<=err+1e-9:raise ValueError('unclear deficit cutoff')
    slots=component_rows(states,recs,matrix((4,)*9,terms[0]).numeric(),t+err+1e-9)
    cols=audit_weight_vectors(all_weights(states,slots),terms[0],recs)
    phase_error=ladder_phase_error(cols)
    blocks={};sizes={};losses={}
    for kx in range(3):
        if only_k is not None and kx!=int(only_k[0]):continue
        w,o,p,loss,entries,off=overlap(cols,kx,t,err,True)
        extra=math.sqrt(len(w))*phase_error
        if math.sqrt(sum(u.shape[1]*d*d for _,_,u,d in entries))>=1:
            raise ValueError('large individual strip-frame displacement')
        loss+=4*max(w)*(4*extra+extra**2)
        frame,angle=coupled_frame(entries,off,cols);cap=4*max(w)+loss
        for ky,phase in enumerate((1,1j,-1,-1j)):
            if only_k is not None and ky!=int(only_k[1]):continue
            h=np.diag(w)+phase*o+phase.conjugate()*o.conj().T+(phase**2).real*p
            tag=f'{kx}{ky}';floors={};sizes[tag]={}
            for spin in range(19):
                u=frame.get(spin);ff=[downward(4*(t-1e-10))]*24
                if u is not None:
                    # U has block supports of at most 64 orbit columns. Both
                    # sparse contractions use this inner length. The operator
                    # error is bounded using entrywise matrix norms.
                    n=max(np.diff(u.tocsc().indptr).max(),np.diff(u.indptr).max())
                    gn=(8*n+32)*2**-53;norm_u=np.sqrt(float(abs(u).sum(axis=0).max())*float(abs(u).sum(axis=1).max()))
                    norm_h=float(np.max(np.sum(abs(h),axis=1)))
                    arith=4*gn*norm_u**2*norm_h+1e-8
                    z=(u.conj().T @ h) @ u;vals,audit=audit_dense((z+z.conj().T)/2)
                    er=loss+(2*angle+angle**2)*cap+arith+audit
                    for i,v in enumerate(vals[::-1][:24]):ff[i]=downward(4*(t-1e-10)-max(v+er,0))
                    sizes[tag][str(spin)]=u.shape[1]
                floors[str(spin)]=list(map(str,ff))
            blocks[tag]=floors;losses[tag]=angle
            print('A spin floors',tag,[(s,round(float(F(floors[str(s)][0])),8)) for s in (0,1,2)],flush=True)
    rec=dict(model=existing['model'],conditions=existing['conditions'],shape=[3,4],alpha=existing['alpha'],
             source=existing['source'],base=sha(base),threshold=t,block_lowers=blocks,block_sizes=sizes,
             frame_error=losses,coherent_column_error=phase_error)
    if build:save(folder/'construction.json',rec)
    else:
        if rec!=json.loads((folder/'construction.json').read_bytes()):raise ValueError('spin deficit replay failed')
        save(folder/'receipt.json',rec)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=('build','verify'))
    for f in ('folder','source','base'):p.add_argument(f,type=Path)
    p.add_argument('--threshold',type=float);p.add_argument('--momentum',choices=[f'{x}{y}' for x in range(3) for y in range(4)])
    a=p.parse_args();run(a.folder,a.source,a.base,a.mode=='build',a.threshold,a.momentum)
