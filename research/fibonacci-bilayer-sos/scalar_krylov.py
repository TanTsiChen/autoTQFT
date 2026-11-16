"""Variational Krylov inverse on a scalar A-layer transfer, with a posteriori residual bounds."""
import numpy as np


def prepare(h,x,dx,angle,degree=12):
    def project(q):
        return q-x @ (x.conj().T @ q)
    source=project(dx)
    u,_,_=np.linalg.svd(source,full_matrices=False)
    blocks=[u]
    for _ in range(1,degree):
        old=np.column_stack(blocks)
        y=project(h @ blocks[-1])
        for _ in range(2):y-=old @ (old.conj().T @ y)
        v,s,_=np.linalg.svd(y,full_matrices=False)
        use=s>1e-9
        if not np.any(use):break
        blocks.append(v[:,use])
    basis=np.column_stack(blocks);hb=h @ basis
    X=np.column_stack((source,basis,hb))
    gram=X.conj().T @ X
    n,m=basis.shape;p=x.shape[1];cap=float(np.max(np.asarray(abs(h).sum(axis=1))))+1e-7
    # A Gram formed in the working physical orthonormal coordinates. Only
    # this low-dimensional Gram is used in the subsequent energy searches.
    gamma=(8*n+64)*2**-53/(1-(8*n+64)*2**-53)
    gramerr=gamma*np.linalg.norm(X,'fro')**2+1e-8
    leak=np.linalg.norm(x.conj().T @ basis,'fro')+gamma*np.linalg.norm(x,'fro')*np.linalg.norm(basis,'fro')+1e-9
    isometry=np.linalg.norm(basis.conj().T @ basis-np.eye(m),'fro')+gamma*m
    if isometry>.001 or leak>1e-4:raise ValueError('invalid scalar Krylov basis')
    return dict(gram=(gram+gram.conj().T)/2,n=m,p=p,hcap=cap,gram_error=gramerr,
                leakage=leak,ket_error=angle,source_norm=np.linalg.norm(source,'fro'))


def upper(z,offset,floor,trial):
    m,p=trial['n'],trial['p'];g=floor-z-2e-9;c=offset-z;cap=trial['hcap']+abs(c)+1
    gram=trial['gram'];W=slice(0,p);U=slice(p,p+m);H=slice(p+m,p+2*m)
    a=gram[U,H]+c*gram[U,U];a=(a+a.conj().T)/2
    y=np.linalg.solve(a,gram[U,W])
    ny=np.linalg.norm(y,'fro');margin=trial['gram_error']
    residual=np.vstack((np.eye(p),-c*y,-y));r=residual.conj().T @ gram @ residual
    r=(r+r.conj().T)/2
    # The test vector is Q_true U y, so its error from the computed U y
    # is controlled by the ground-line angle and measured column overlap.
    nd=1.001*ny
    vd=(3*trial['ket_error']+trial['leakage'])*nd+1e-10
    wd=36*trial['ket_error']+2e-7
    rv=wd+cap*vd+2e-7*(1+ny)
    res_error=margin*np.linalg.norm(residual,'fro')**2+2e-8
    nr=np.sqrt(max(0.,np.max(np.linalg.eigvalsh(r)))+res_error)
    ru=r+(res_error+(2*nr+rv)*rv)*np.eye(p)
    b=gram[W,U] @ y
    linear=b+b.conj().T-y.conj().T @ a @ y
    linear_error=margin*(2*ny+(1+abs(c))*ny*ny)+2*(wd*(nd+vd)+trial['source_norm']*vd)
    linear_error+=cap*(2*nd+vd)*vd+2e-7*(1+ny**2)
    return linear+linear_error*np.eye(p)+ru/g
