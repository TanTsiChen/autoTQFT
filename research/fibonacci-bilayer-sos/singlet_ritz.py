"""Adaptive physical Ritz trial and full-sector centered residual on the 3x4 torus."""
import argparse
from pathlib import Path
import time
import numpy as np
from scipy.sparse.linalg import eigsh, LinearOperator
from singlet_coordinates import MOMENTA, ZERO, Layer, SmallLayer, add, neg
from certificate import save
from rectangular_tori import instance


def label(a):
    s,k=a
    return f'{s}-{k[0]}{k[1]}'


def blocks(b):
    return [(s,k) for s in range(7) for k in MOMENTA if b.u[s,neg(k)].shape[1]]


def edges(b, keys):
    return [(t,a,d,q,m) for t,a,d,q,m in b.transitions(keys)
            if t!='z' or a<=d]


def apply_a(layer,t,a,q,u):
    s,k=a
    if t=='z':
        return layer.z(s,k,q,u)
    return layer.plus(s,k,q) @ u


def backward_a(layer,t,a,q,u):
    s,k=a
    if t=='z':
        return layer.z(s,add(k,q),neg(q),u)
    return layer.plus(s,k,q).conj().T @ u


def compression(layer,b,us,edge):
    keys=sorted(us)
    shape={a:(us[a].shape[1], b.u[a[0],neg(a[1])].shape[1]) for a in keys}
    ha={}
    for a in keys:
        mat=us[a].conj().T @ (layer.h(*a) @ us[a])
        ha[a]=(mat+mat.conj().T)/2
    active=[]
    for t,a,d,q,bm in edge:
        if a in us and d in us:
            am=us[d].conj().T @ apply_a(layer,t,a,q,us[a])
            active.append((a,d,am,bm))
    offsets=np.r_[0,np.cumsum([np.prod(shape[a]) for a in keys])]
    def unpack(x):
        return {a:x[l:r].reshape(shape[a]) for a,l,r in zip(keys,offsets,offsets[1:])}
    def pack(x):
        return np.concatenate([x[a].ravel() for a in keys])
    def mv(x):
        xx=unpack(x)
        yy={a:ha[a] @ v+v @ b.h[a[0],neg(a[1])].T for a,v in xx.items()}
        for a,d,am,bm in active:
            yy[d]+=(am @ xx[a]) @ bm.T
            if a!=d:
                yy[a]+=(am.conj().T @ xx[d]) @ bm.conj()
        return pack(yy)
    n=int(offsets[-1])
    op=LinearOperator((n,n),matvec=mv,dtype=complex)
    return op,pack,unpack,shape


def ground(layer,b,us,edge,previous):
    op,pack,unpack,shape=compression(layer,b,us,edge)
    v0={a:np.zeros(sh,complex) for a,sh in shape.items()}
    for a,old in previous.items():
        v0[a][:old.shape[0]]=old
    v0=pack(v0)
    if len(v0)<50:
        h=np.column_stack([op @ col for col in np.eye(len(v0))])
        if np.linalg.norm(h-h.conj().T)>1e-8:raise ValueError('non-Hermitian compression')
        e,u=np.linalg.eigh((h+h.conj().T)/2)
        z,x=e[0],u[:,0]
    else:
        e,u=eigsh(op,k=1,which='SA',v0=v0,tol=1e-11,ncv=30)
        z,x=e[0],u[:,0]
    x=x/np.linalg.norm(x)
    if np.linalg.norm(op @ x-z*x)>3e-8:
        raise ValueError('low-dimensional Ritz vectors did not converge')
    return float(z),unpack(x)


def schmidt(us,coef):
    # The saved vectors include precisely the retained columns; their independent
    # residual is evaluated after this compression, including any truncation loss.
    trial={}
    for a,v in coef.items():
        u,s,vh=np.linalg.svd(v,full_matrices=False)
        keep=s>1e-12
        if np.any(keep):
            trial[a]=(np.ascontiguousarray(us[a] @ u[:,keep]),np.ascontiguousarray(s[keep,None]*vh[keep]))
    return trial


def write_trial(path,trial,b,z):
    path=Path(path)
    fields={'center':np.float64(z)}
    for (s,k),v in b.u.items():fields['B'+label((s,k))]=v
    for a,(u,c) in trial.items():
        fields['U'+label(a)]=u
        fields['C'+label(a)]=c
    temp=path.with_suffix('.new.npz')
    np.savez(temp,**fields)
    temp.replace(path)


def read_trial(path):
    with np.load(path,allow_pickle=False) as dat:
        z=float(dat['center'])
        bs={(s,k):dat['B'+label((s,k))] for s in range(7) for k in MOMENTA}
        trial={(s,k):(dat['U'+label((s,k))],dat['C'+label((s,k))])
               for s in range(7) for k in MOMENTA if 'U'+label((s,k)) in dat}
    return z,bs,trial


def full_action(layer,b,trial,edge,z,diagnose=False,minimum=0.,directions_per_block=4):
    destinations={}
    for t,a,d,q,bm in edge:
        if a in trial:
            destinations.setdefault(d,[]).append((False,t,a,q,bm,a))
        if a!=d and d in trial:
            destinations.setdefault(a,[]).append((True,t,a,q,bm,d))
    directions={}; weight=0.; linear=0j; norm=0.; pieces={}
    # Only one complete output block is live at a time. Absent blocks are zero.
    for dest in sorted(set(destinations)|set(trial)):
        s,k=dest
        shape=(layer.dim(s,k),b.u[s,neg(k)].shape[1])
        if dest in trial:
            u,c=trial[dest]
            x=u @ c
            y=(layer.h(s,k) @ u) @ c+u @ (c @ b.h[s,neg(k)].T)-z*x
            norm+=np.vdot(x,x).real
        else:
            x=None
            y=np.zeros(shape,complex)
        for rev,t,a,q,bm,source in destinations.get(dest,[]):
            u,c=trial[source]
            cf=c @ (bm.conj() if rev else bm.T)
            action=backward_a(layer,t,a,q,u) if rev else apply_a(layer,t,a,q,u)
            y+=action @ cf
        if x is not None:
            linear+=np.vdot(x,y)
        # Orthogonal removal of the two possible higher spins. Even for
        # perturbed data P_s(highest(y))=P_s y since the correction is J_-w.
        y=layer.highest(s,k,y)
        gram=y.conj().T @ y
        val=max(0.,float(gram.trace().real))
        pieces[label(dest)]=val
        weight+=val
        if diagnose and val>minimum**2:
            e,v=np.linalg.eigh((gram+gram.conj().T)/2)
            ids=np.flatnonzero(e>minimum**2)[-directions_per_block:][::-1]
            if len(ids):
                dirs=y @ (v[:,ids]/np.sqrt(e[ids]))
                directions[dest]=(np.sqrt(e[ids]),dirs)
    return dict(norm=float(norm),centered_mean=float(linear.real),imag=float(linear.imag),
                residual=float(np.sqrt(weight)),pieces=pieces),directions


def grow(layer,us,directions,minimum=2.5e-5,relative=.002,depth_limit=4):
    peak=max(sig[0] for sig,_ in directions.values())
    for a,(sig,dirs) in directions.items():
        # A small, locally energy-resolved Krylov space is inexpensive at low Schmidt rank.
        ids=sig>max(minimum,peak*relative)
        if not np.any(ids):continue
        new=dirs[:,ids]
        for depth in range(depth_limit):
            if a in us:
                for _ in range(2):
                    new-=us[a] @ (us[a].conj().T @ new)
            gram=new.conj().T @ new
            ev,v=np.linalg.eigh((gram+gram.conj().T)/2)
            keep=ev>1e-14
            if not np.any(keep):break
            new=np.ascontiguousarray(new @ (v[:,keep]/np.sqrt(ev[keep])))
            new=layer.purify(*a,new)
            if a in us:
                new-=us[a] @ (us[a].conj().T @ new)
            new=np.linalg.qr(new,mode='reduced')[0]
            us[a]=np.ascontiguousarray(np.column_stack((us[a],new))) if a in us else np.ascontiguousarray(new)
            if depth+1<depth_limit:new=layer.h(*a) @ new


def run(folder,seed,limit):
    folder.mkdir(exist_ok=False)
    save(folder/'model.json',instance(3))
    la=Layer(4); b=SmallLayer(Layer(2))
    edge=edges(b,blocks(b))
    a=(0,ZERO); ids,_=la.selection(*a)
    _,digits,_,_,_,_,sizes=la.basis(0)
    metric=sizes[ids]*np.prod(np.array([1,3,3,1])[digits[ids]],axis=1)
    q=np.load(seed,allow_pickle=False)
    x=(q[:,0].astype(float)+1j*q[:,1])*np.sqrt(metric)
    x=la.purify(*a,x[:,None]/np.linalg.norm(x))
    us={a:x/np.linalg.norm(x)}
    previous={a:np.eye(1,b.u[a].shape[1],dtype=complex)}
    start=time.monotonic()
    for step in range(12):
        print('round',step,'A columns',sum(x.shape[1] for x in us.values()),'elapsed',round(time.monotonic()-start),flush=True)
        z,coef=ground(la,b,us,edge,previous)
        trial=schmidt(us,coef)
        write_trial(folder/'trial.npz',trial,b,z)
        print('Ritz',z,'Schmidt ranks',sum(u.shape[1] for u,c in trial.values()),flush=True)
        obs,dirs=full_action(la,b,trial,edge,z,True,minimum=2.5e-5)
        save(folder/f'round-{step:02d}.json',dict(round=step,center=z,**obs))
        print('centered residual',obs['residual'],'centered mean',obs['centered_mean'],'elapsed',round(time.monotonic()-start),flush=True)
        if obs['residual']<limit:return
        previous=coef
        grow(la,us,dirs)
    raise RuntimeError('enrichment requires more rounds')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path);p.add_argument('seed',type=Path)
    p.add_argument('--residual',type=float,default=.0035)
    args=p.parse_args(); run(args.folder,args.seed,args.residual)
