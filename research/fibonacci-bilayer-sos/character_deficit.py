"""Reference spectral counts with simultaneous translation of the three spins of a row."""
import argparse
from fractions import Fraction as F
import json
import math
from pathlib import Path
import time
import numpy as np
from bilayer import ROOT,matrix
from certificate import sha,save
from four_row_bound import component_rows,all_weights,audit_weight_vectors,downward
from rectangular_tori import instance,layer_split
from strip_index import local_spectrum
from strip_schur_count import audit_dense


def row_modes(m,character):
    row=np.arange(64)
    digits=np.array(np.unravel_index(row,(4,4,4))).T
    row=row[(9-2*digits.sum(axis=1))==m]
    columns=[]
    for j in row:
        a,b,c=np.unravel_index(j,(4,4,4))
        orb=[int(j),int(c*16+a*4+b),int(b*16+c*4+a)]
        if j!=min(orb):continue
        if len(set(orb))==1:
            if character:continue
            orb=orb[:1]
        v=np.zeros(64,complex)
        omega=(-1+math.sqrt(3)*1j)/2
        for t,i in enumerate(orb):v[i]=omega**((t*character)%3)/math.sqrt(len(orb))
        columns.append(v)
    return np.column_stack(columns) if columns else np.zeros((64,0),complex)


def overlap(cols,kx,threshold,err,with_entries=False):
    # For local strip momentum k the remaining row has momentum kx-k.
    # A column is the product of a complete three-row eigenvector and one
    # normalized Fourier orbit of the free row, in total magnetic weight zero.
    entries=[];fulls={};modes={}
    for k,i,e,m,states,v,delta in cols:
        if e>=threshold+err+1e-9:continue
        f=(kx-k)%3
        if (m,f) not in modes:modes[m,f]=row_modes(-m,f)
        u=modes[m,f]
        if not u.shape[1]:continue
        full=np.zeros(64**3,complex);full[states]=v
        fulls[k,i,m]=full.reshape(64,64,64)
        entries.append(((k,i,m),e,u,delta))
    off=np.cumsum([0]+[x[2].shape[1] for x in entries]);n=int(off[-1])
    o=np.zeros((n,n),complex);p=np.zeros_like(o)
    # Each pair of magnetic/character types reuses the same 4096-coordinate
    # tensor slices. Group matrix products by type to avoid tiny reductions.
    groups={}
    for index,((k,i,m),e,u,d) in enumerate(entries):
        groups.setdefault((k,m),[]).append(index)
    for typ,ix in groups.items():
        us=entries[ix[0]][2]
        for other,jx in groups.items():
            vs=entries[jx[0]][2]
            urow=np.flatnonzero(np.any(us!=0,axis=1));vrow=np.flatnonzero(np.any(vs!=0,axis=1))
            left=[];left2=[];right=[];right2=[]
            for i in ix:
                ten=fulls[entries[i][0]]
                left.append(vs[vrow].conj().T @ ten[vrow].reshape(len(vrow),4096))
                left2.append(vs[vrow].conj().T @ ten[:,vrow,:].transpose(1,0,2).reshape(len(vrow),4096))
            for j in jx:
                ten=fulls[entries[j][0]]
                right.append(ten[:,:,urow].reshape(4096,len(urow)) @ us[urow].conj())
                right2.append(ten[:,urow,:].transpose(2,0,1).reshape(4096,len(urow)) @ us[urow].conj())
            # The matrix entries are sum conj(u_i(a)) v_j(b) times
            # conj(strip_i(b,c,d)) strip_j(c,d,a).
            ii=np.concatenate([np.arange(off[i],off[i+1]) for i in ix])
            jj=np.concatenate([np.arange(off[j],off[j+1]) for j in jx])
            for first,second,out in ((left,right,o),(left2,right2,p)):
                z=np.vstack(first).conj() @ np.hstack(second)
                z=z.reshape(len(ix),vs.shape[1],len(jx),us.shape[1]).transpose(0,3,2,1)
                out[np.ix_(ii,jj)]=z.reshape(len(ii),len(jj))
    if np.max(abs(p-p.conj().T))>1e-8: raise ValueError('opposite slices violate Hermiticity')
    w=np.concatenate([np.full(x[2].shape[1],threshold-x[1]+err+1e-9) for x in entries])
    seederr=math.sqrt(sum(x[2].shape[1]*x[3]**2 for x in entries))
    scale=np.sqrt(w[:,None]*w[None,:])
    # Contracting three nonzero row coefficients before the 4096-term dot,
    # including their cube-root phases, contributes at most 6e-11 per entry.
    loss=4*max(w)*(2*seederr+seederr**2+n*6e-11)+1e-8
    out=w,o*scale,(p+p.conj().T)*scale/2,loss
    return (*out,entries,off) if with_entries else out


def count(folder,source,build,t):
    if build:
        folder.mkdir(exist_ok=False);save(folder/'model.json',instance(3))
    alpha=F(3,176)
    old=json.loads((source/'enriched-verify.json').read_bytes())
    if (json.loads((folder/'model.json').read_bytes())!=instance(3) or old['model']!=sha(folder/'model.json')
        or old['conditions']!=sha(ROOT/'input/physical_conditions.json') or old['alpha']!=str(alpha)):
        raise ValueError('reference model mismatch')
    for k in range(3):
        if sha(source/'local-bands'/f'local-{k}0.npz')!=old['frame_sha256'][str(k)]:
            raise ValueError('wrong complete spectral frames')
    states,records=local_spectrum(source/'local-bands',alpha,'verify',columns=135)
    maxerr=max(x[3] for x in records)
    if min(np.min(abs(r[0]-t)) for r in records)<=maxerr+1e-9:
        raise ValueError('unclear deficit cutoff')
    _,terms,_,_=layer_split(3,alpha,'3x3')
    print('auditing strip multiplets at',t,flush=True)
    slots=component_rows(states,records,matrix((4,)*9,terms[0]).numeric(),t+maxerr+1e-9)
    cols=audit_weight_vectors(all_weights(states,slots),terms[0],records)
    blocks={};sizes={};losses={}
    for kx in range(3):
        tick=time.monotonic()
        w,adj,opp,loss=overlap(cols,kx,t,maxerr)
        print(f'overlap for kx={kx}, dimension {len(w)} in {time.monotonic()-tick:.2f}s',flush=True)
        sizes[str(kx)]=len(w);losses[str(kx)]=loss
        for ky,phase in enumerate((1,1j,-1,-1j)):
            h=np.diag(w)+phase*adj+phase.conjugate()*adj.conj().T+(phase**2).real*opp
            vals,err=audit_dense(h)
            floor=4*(t-1e-10)-np.maximum(0,vals[::-1]+err+loss)
            blocks[f'{kx}{ky}']=[str(downward(e)) for e in floor[:24]]
            print('sector',kx,ky,'first three certified floors',floor[:3],flush=True)
    allrows=sorted(F(q) for part in blocks.values() for q in part)
    # No unrecorded sector eigenvalue can precede the first 24 merged levels.
    rec=dict(model=old['model'],conditions=old['conditions'],source=sha(source/'enriched-verify.json'),
             scope='all total spin and lattice momentum',shape=[3,4],alpha=str(alpha),threshold=t,
             block_lowers=blocks,block_sizes=sizes,operator_errors=losses,
             central_eigenvalue_lowers=list(map(str,allrows[:24])))
    if build:save(folder/'construction.json',rec)
    else:
        if rec!=json.loads((folder/'construction.json').read_bytes()):raise ValueError('count changes on replay')
        save(folder/'receipt.json',rec)
    print('complete A floors',[float(v) for v in allrows[:8]],flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=('build','verify'));p.add_argument('folder',type=Path);p.add_argument('source',type=Path)
    p.add_argument('--threshold',type=float,default=-7.9)
    a=p.parse_args();count(a.folder,a.source,a.mode=='build',a.threshold)
