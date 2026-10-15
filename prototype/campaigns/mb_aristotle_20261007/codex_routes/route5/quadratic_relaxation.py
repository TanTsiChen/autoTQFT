"""Degree-two PSD moment relaxation of the symmetry-reduced C* equations.

This separates a numerical least-squares floor from an actual quadratic/SOS
obstruction. Feasibility is only a relaxation; its moment matrix need not have
rank one and does not give category data. Infeasibility is only numerical here.
"""
import json
from pathlib import Path

import cvxpy as cp
import numpy as np
from scipy import linalg

from izumi_experiment import affine_basis,trivial_branch
from target_survey import from_blocks


def relax(br):
    b0,Z,err,_=affine_basis(br)
    n,k,p=br.n,br.k,Z.shape[-1]
    if err>1e-9:
        return {'label':br.label(),'status':'linear_inconsistent'}
    coeff=np.concatenate((b0[...,None],Z),axis=-1).transpose(5,0,1,3,2,4).reshape(p+1,n,k*k,k*k)
    Q4=np.einsum('anri,bnrj->nijab',coeff.conj(),coeff,optimize=True)
    Q5=np.einsum('anir,bnjr->nijab',coeff,coeff.conj(),optimize=True)
    Q=np.stack((Q4,Q5))
    Q=(Q+Q.swapaxes(-1,-2))/2
    delta=np.eye(k).ravel()
    target=np.broadcast_to(np.eye(k*k)/n,(n,k*k,k*k)).copy()
    target[0]-=np.outer(delta,delta)/br.d
    Q[:,:,:,:,0,0]-=target
    A=np.concatenate((Q.real.reshape(-1,(p+1)**2),Q.imag.reshape(-1,(p+1)**2)))
    # Remove linearly dependent equations; this changes neither relaxation.
    _,s,Vh=linalg.svd(A,full_matrices=False)
    rank=int(np.sum(s>1e-9*s[0]))
    equations=Vh[:rank]
    Y=cp.Variable((p+1,p+1),symmetric=True)
    constraints=[Y>>0,Y[0,0]==1,equations @ cp.vec(Y,order='C')==0]
    problem=cp.Problem(cp.Minimize(cp.trace(Y)),constraints)
    problem.solve(solver='CLARABEL',max_iter=100,tol_gap_abs=1e-9,tol_feas=1e-9,tol_gap_rel=1e-9)
    result={'label':br.label(),'real_dim':p,'constraint_rank':rank,'solver':problem.solver_stats.solver_name,
            'status':problem.status,'objective':float(problem.value) if np.isfinite(problem.value) else None,
            'exact_certificate':False}
    if Y.value is not None:
        ev=linalg.eigvalsh(Y.value)
        result.update(equation_max=float(np.max(abs(A @ Y.value.ravel()))),
            minimum_eigenvalue=float(ev[0]),numerical_rank=int(np.sum(ev>1e-7)),
            Y00=float(Y.value[0,0]))
        np.savez_compressed('results/moment_'+br.label()+'.npz',Y=Y.value)
    return result


def main():
    cases=[trivial_branch(3,2),trivial_branch(3,3),
           from_blocks(5,[(1,0,2),(2,0,2)]),
           from_blocks(6,[(1,0,2),(2,0,2)])]
    out=[]
    for br in cases:
        result=relax(br)
        out.append(result)
        print(json.dumps(result),flush=True)
    Path('results/quadratic_relaxation.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':
    main()
