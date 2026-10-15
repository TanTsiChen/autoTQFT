"""Sparse Newton search in the explicitly restricted holomorphic Izumi family."""
import argparse
import json
from pathlib import Path
import time

import numpy as np
from scipy import linalg
from scipy.optimize import least_squares
from scipy.sparse.linalg import LinearOperator

from izumi_experiment import trivial_branch
from matrix_free_experiment import MatrixFreeGram
from spherical_experiment import HolomorphicProblem,cuntz_matrices,sampled_equation19


class SparseHolomorphic(MatrixFreeGram):
    def unpack(self,x):
        return x[:self.p]+1j*x[self.p:]

    def coefficients(self,x):
        z=self.unpack(x);kz=self.K @ z
        B=self.B0+self.to_matrix(self.H @ kz)
        flat=(self.B0.conj()+self.to_matrix(self.H.conj() @ kz)).transpose(0,2,1)
        return B,flat

    def fun(self,x):
        B,flat=self.coefficients(x)
        r=np.concatenate(((flat @ B-self.target).ravel(),(B @ flat-self.target).ravel()))
        return np.concatenate((r.real,r.imag))

    def jac(self,x):
        B,flat=self.coefficients(x)
        BH,flatH=B.conj().transpose(0,2,1),flat.conj().transpose(0,2,1)
        def matvec(v):
            z=self.unpack(np.asarray(v).ravel());kz=self.K @ z
            D=self.to_matrix(self.H @ kz)
            Dflat=self.to_matrix(self.H.conj() @ kz).transpose(0,2,1)
            r=np.concatenate(((Dflat @ B+flat @ D).ravel(),(D @ flat+B @ Dflat).ravel()))
            return np.concatenate((r.real,r.imag))
        def rmatvec(w):
            w=np.asarray(w).ravel();size=len(w)//2
            wc=w[:size]+1j*w[size:]
            R4,R5=wc[:size//2].reshape(B.shape),wc[size//2:].reshape(B.shape)
            GB=flatH @ R4+R5 @ flatH
            Gflat=R4 @ BH+BH @ R5
            grad=self.K.T @ (self.H.conj().T @ self.to_tensor(GB).ravel()
                           +self.H.T @ self.to_tensor(Gflat.transpose(0,2,1)).ravel())
            return np.concatenate((grad.real,grad.imag))
        return LinearOperator((4*B.size,2*self.p),matvec=matvec,rmatvec=rmatvec,dtype=float)


def validate():
    br=trivial_branch(3,2)
    P=SparseHolomorphic(br);D=HolomorphicProblem(br)
    rng=np.random.default_rng(212)
    x=rng.normal(size=2*P.p);v=rng.normal(size=2*P.p);w=rng.normal(size=P.fun(x).size)
    J=D.residual_jac(x,True)
    errors={'function':float(np.max(abs(P.fun(x)-D.residual_jac(x)))),
            'jvp':float(np.max(abs(P.jac(x) @ v-J @ v))),
            'vjp':float(np.max(abs(P.jac(x).rmatvec(w)-J.T @ w)))}
    assert max(errors.values())<1e-11,errors
    return errors


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--n',type=int,default=5)
    parser.add_argument('--k',type=int,default=8)
    parser.add_argument('--root',type=int,default=0)
    parser.add_argument('--starts',type=int,default=6)
    parser.add_argument('--max-nfev',type=int,default=120)
    parser.add_argument('--dimension-sign',type=int,choices=[-1,1],default=1)
    args=parser.parse_args()
    from dataclasses import replace
    check=validate();br=replace(trivial_branch(args.n,args.k,args.root),dimension_sign=args.dimension_sign)
    begin=time.monotonic();P=SparseHolomorphic(br)
    print(json.dumps({'label':br.label(),'complex_dim':P.p,'action_check':check}),flush=True)
    out=Path('results/sparse_spherical');out.mkdir(exist_ok=True,parents=True)
    rng=np.random.default_rng(773311);records=[];best=None
    with (out/(br.label()+'.jsonl')).open('w') as f:
        for start in range(args.starts):
            x=rng.normal(size=2*P.p);x*=br.k/linalg.norm(x)
            sol=least_squares(P.fun,x,jac=P.jac,method='trf',tr_solver='lsmr',
                tr_options={'maxiter':40,'atol':1e-5,'btol':1e-5},max_nfev=args.max_nfev,
                ftol=1e-10,xtol=1e-10,gtol=1e-10)
            r={'start':start,'inverse_quadratic_l2':float(linalg.norm(sol.fun)),
               'coordinate_norm':float(linalg.norm(sol.x)),'nfev':sol.nfev,
               'optimality':float(sol.optimality),'status':int(sol.status)}
            records.append(r);f.write(json.dumps(r)+'\n');f.flush();print(json.dumps(r),flush=True)
            if best is None or r['inverse_quadratic_l2']<best[0]:
                best=(r['inverse_quadratic_l2'],sol.x.copy())
                B,flat=P.coefficients(sol.x)
                np.savez_compressed(out/(br.label()+'.npz'),b=P.to_tensor(B),
                    reverse_b=P.to_tensor(flat.transpose(0,2,1)),x=sol.x,branch=json.dumps(br.__dict__))
    B,flat=P.coefficients(best[1]);b=P.to_tensor(B);reverse=P.to_tensor(flat.transpose(0,2,1))
    trees,M=cuntz_matrices(br,b,reverse)
    F=trees.F[br.n,br.n,br.n,br.n]
    r={'label':br.label(),'branch':br.__dict__,'complex_dim':P.p,'starts':records,'seed':773311,
       'full_inverse_max':float(max(np.max(abs(F @ M-np.eye(len(F)))),np.max(abs(M @ F-np.eye(len(F)))))),
       'equation19_sample':sampled_equation19(br,F),'seconds':time.monotonic()-begin,
       'scope':'Restricted holomorphic Izumi family, not unrestricted spherical data.','action_check':check}
    if best[0]<1e-8 and br.n*br.k<=8:r['full_pentagon_verification']=trees.verify()
    (out/(br.label()+'.json')).write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps({key:r[key] for key in ('label','full_inverse_max','equation19_sample','seconds')}),flush=True)


if __name__=='__main__':main()
