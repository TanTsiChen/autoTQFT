"""Sparse-Jacobian Gauss--Newton for the largest (especially trivial-charge) cases.

Uses scipy TRF/LSMR with exact Jacobian and adjoint actions. Avoids allocating
the dense Jacobian or the dense tensor-to-coordinate basis. This is still a
local C* search with the same affine reduction and objective as the LM runs.
"""
import argparse
import json
from pathlib import Path
import time

import numpy as np
from scipy import linalg
from scipy.optimize import least_squares
from scipy.sparse.linalg import LinearOperator

from izumi_experiment import affine_basis,trivial_branch,report,GramProblem


class MatrixFreeGram:
    def __init__(self,br):
        self.br=br
        self.b0,(self.H,self.K),self.trace_error,self.homdim=affine_basis(br,True)
        n,k=br.n,br.k
        self.shape=(n,k,k,k,k)
        self.p=self.K.shape[1]
        self.B0=self.to_matrix(self.b0)
        delta=np.eye(k).ravel()
        self.target=np.broadcast_to(np.eye(k*k)/n,(n,k*k,k*k)).copy()
        self.target[0]-=np.outer(delta,delta)/br.d
        q=(np.array(br.charges)[:,None]-np.array(br.charges)[None,:]).ravel()%n
        self.ii,self.jj=np.where(np.triu(q[:,None]==q[None,:]))
        self.weights=np.where(self.ii==self.jj,np.sqrt(2),2.)
        self.residual_count=2*n*len(self.ii)

    def to_matrix(self,b):
        n,k=self.br.n,self.br.k
        return b.reshape(self.shape).transpose(0,1,3,2,4).reshape(n,k*k,k*k)

    def to_tensor(self,B):
        return B.reshape(self.shape).transpose(0,1,3,2,4)

    def direction(self,v):
        return self.to_matrix(self.H @ (self.K @ np.asarray(v).ravel()))

    def pack(self,B):
        r=(B[:,self.ii,self.jj]*self.weights).ravel()
        return np.concatenate((r.real,r.imag))

    def B(self,x):
        return self.B0+self.direction(x)

    def b(self,x):
        return self.to_tensor(self.B(x))

    def fun(self,x):
        B=self.B(x)
        return self.pack(B.conj().transpose(0,2,1) @ B-self.target)

    def jac(self,x):
        B=self.B(x)
        BH=B.conj().transpose(0,2,1)
        def matvec(v):
            D=self.direction(v)
            return self.pack(D.conj().transpose(0,2,1) @ B+BH @ D)
        def rmatvec(w):
            w=np.asarray(w).ravel(); size=len(w)//2
            values=(w[:size]+1j*w[size:]).reshape(self.br.n,-1)*self.weights
            R=np.zeros_like(B)
            R[:,self.ii,self.jj]=values
            gradient=B @ (R+R.conj().transpose(0,2,1))
            return self.K.T @ (self.H.conj().T @ self.to_tensor(gradient).ravel()).real
        return LinearOperator((self.residual_count,self.p),matvec=matvec,rmatvec=rmatvec,dtype=float)


def validate_actions():
    br=trivial_branch(3,2)
    P=MatrixFreeGram(br)
    b0,Z,_,_=affine_basis(br)
    dense=GramProblem(br,b0,Z)
    rng=np.random.default_rng(303)
    x=rng.normal(size=P.p);v=rng.normal(size=P.p);w=rng.normal(size=P.residual_count)
    jac=P.jac(x)
    errors={'function':float(np.max(abs(P.fun(x)-dense.fun(x)))),
            'jvp':float(np.max(abs(jac @ v-dense.jac(x) @ v))),
            'vjp':float(np.max(abs(jac.rmatvec(w)-dense.jac(x).T @ w)))}
    assert max(errors.values())<1e-11,errors
    return errors


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--n',type=int,default=5)
    parser.add_argument('--k',type=int,default=8)
    parser.add_argument('--root',type=int,default=0)
    parser.add_argument('--beta',type=int,default=1)
    parser.add_argument('--starts',type=int,default=8)
    parser.add_argument('--max-nfev',type=int,default=150)
    parser.add_argument('--lsmr-iters',type=int,default=40)
    parser.add_argument('--seed',type=int,default=557788)
    parser.add_argument('--resume',type=Path,help='Continue saved coordinates instead of generating random starts.')
    parser.add_argument('--out',type=Path,default=Path('results/matrix_free'))
    args=parser.parse_args()
    check=validate_actions()
    br=trivial_branch(args.n,args.k,args.root,args.beta)
    begin=time.monotonic();P=MatrixFreeGram(br)
    assert P.trace_error<1e-9
    print(json.dumps({'label':br.label(),'real_dim':P.p,'linear_seconds':time.monotonic()-begin,'action_check':check}),flush=True)
    out=args.out;out.mkdir(exist_ok=True,parents=True)
    resumed=None
    if args.resume:
        data=np.load(args.resume)
        resumed=data['x']
        assert np.max(abs(P.b(resumed)-data['b']))<1e-10
    rng=np.random.default_rng(args.seed);best=None;records=[]
    with (out/(br.label()+'.jsonl')).open('w') as file:
        for start in range(args.starts):
            if resumed is not None:
                x=resumed.copy()
            else:
                x=rng.normal(size=P.p)
                target=br.k**2-br.k/br.d-linalg.norm(P.b0.ravel())**2
                x*=np.sqrt(max(target,0))/linalg.norm(x)
            sol=least_squares(P.fun,x,jac=P.jac,method='trf',tr_solver='lsmr',
                tr_options={'maxiter':args.lsmr_iters,'atol':1e-5,'btol':1e-5},
                max_nfev=args.max_nfev,ftol=1e-10,xtol=1e-10,gtol=1e-10)
            norm=float(linalg.norm(sol.fun))
            r={'start':start,'seed':args.seed,'gram_l2':norm,'nfev':sol.nfev,
               'optimality':float(sol.optimality),'status':int(sol.status)}
            records.append(r)
            # Per-start checkpoints also make long searches interruptible.
            file.write(json.dumps(r)+'\n');file.flush()
            print(json.dumps(r),flush=True)
            if best is None or norm<best[0]:
                best=(norm,sol.x.copy())
                np.savez_compressed(out/(br.label()+'.npz'),b=P.b(sol.x),x=sol.x,branch=json.dumps(br.__dict__))
    r={'branch':br.__dict__,'label':br.label(),'affine_real_dim':P.p,'starts':records,
       'best':report(br,P.b(best[1])),'seconds':time.monotonic()-begin,
       'algorithm':'TRF/LSMR, exact sparse Jacobian actions','action_check':check,
       'status':'no_solution_found','resume_source':str(args.resume) if args.resume else None}
    if max(v['max_abs'] for v in r['best'].values())<1e-8:r['status']='numerical_solution'
    (out/(br.label()+'.json')).write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps({'label':br.label(),'gram_l2':best[0],'p10':r['best']['p10'],'seconds':r['seconds']}),flush=True)


if __name__=='__main__':main()
