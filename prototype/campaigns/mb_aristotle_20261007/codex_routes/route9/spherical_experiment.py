"""Fusion-tree pentagons (ROUTE_round2 (13)--(20)), with actual inverses.

The verifier is general: it accepts arbitrary F matrices, never substitutes
adjoints for inverses, and evaluates both complete paths around the pentagon.
The Cuntz-coordinate initializer is only a source of known positive controls.
The complexified Izumi search is a RESTRICTED spherical ansatz, not a normal-
form theorem for all spherical categories. Its failures cannot exclude them.
"""
from functools import lru_cache
import itertools
import json
import math
from pathlib import Path

import numpy as np
from scipy import sparse, linalg
from scipy.optimize import least_squares

from izumi_experiment import Branch, affine_basis, trivial_branch, stats


class FusionTrees:
    def __init__(self,n,k,F=None):
        self.n,self.k,self.m = n,k,n*k
        self.F = {} if F is None else F

    def fusion(self,a,b):
        if a < self.n and b < self.n:
            return [((a+b)%self.n,1)]
        if a == b == self.n:
            return [(g,1) for g in range(self.n)]+[(self.n,self.m)]
        return [(self.n,1)]

    @lru_cache(None)
    def channels(self,a,b,c,z):
        left,right = [],[]
        for e,ni in self.fusion(a,b):
            for zz,nj in self.fusion(e,c):
                if zz == z:
                    left.extend((e,i,j) for i in range(ni) for j in range(nj))
        for f,ng in self.fusion(b,c):
            for zz,nd in self.fusion(a,f):
                if zz == z:
                    right.extend((f,g,d) for g in range(ng) for d in range(nd))
        return left,right

    @lru_cache(None)
    def basis(self,shape,labels):
        if isinstance(shape,int):
            return (labels[shape],)
        result = []
        for left in self.basis(shape[0],labels):
            for right in self.basis(shape[1],labels):
                for z,m in self.fusion(self.output(left),self.output(right)):
                    result.extend((z,mu,left,right) for mu in range(m))
        return tuple(result)

    @staticmethod
    def output(tree):
        return tree if isinstance(tree,int) else tree[0]

    def rotate(self,tree,address):
        if address:
            z,mu,L,R = tree
            if address[0] == 0:
                for T,c in self.rotate(L,address[1:]):
                    yield (z,mu,T,R),c
            else:
                for T,c in self.rotate(R,address[1:]):
                    yield (z,mu,L,T),c
            return
        z,j,AB,C = tree
        e,i,A,B = AB
        a,b,c = self.output(A),self.output(B),self.output(C)
        left,right = self.channels(a,b,c,z)
        col = left.index((e,i,j))
        coeffs = self.F[a,b,c,z][:,col]
        for row in np.flatnonzero(abs(coeffs)>1e-14):
            f,g,d = right[row]
            yield (z,d,A,(f,g,B,C)),coeffs[row]

    def move(self,source,target,labels,z,address):
        initial = [t for t in self.basis(source,labels) if self.output(t)==z]
        final = [t for t in self.basis(target,labels) if self.output(t)==z]
        lookup = {t:i for i,t in enumerate(final)}
        rows,cols,vals = [],[],[]
        for j,tree in enumerate(initial):
            for other,value in self.rotate(tree,address):
                rows.append(lookup[other]); cols.append(j); vals.append(value)
        return sparse.csr_matrix((vals,(rows,cols)),shape=(len(final),len(initial)))

    def pentagon(self,labels,z):
        A,B,C,D,E = (((0,1),2),3),((0,(1,2)),3),(0,((1,2),3)),(0,(1,(2,3))),((0,1),(2,3))
        M1 = self.move(A,B,labels,z,(0,))
        M2 = self.move(B,C,labels,z,())
        M3 = self.move(C,D,labels,z,(1,))
        M4 = self.move(A,E,labels,z,())
        M5 = self.move(E,D,labels,z,())
        difference = M3 @ M2 @ M1-M5 @ M4
        return difference

    def verify(self,all_mixed=True):
        maxima,total,entries = 0.0,0.0,0
        worst = None
        quadruples = itertools.product(range(self.n+1),repeat=4) if all_mixed else [(self.n,)*4]
        for labels in quadruples:
            for z in range(self.n+1):
                difference = self.pentagon(tuple(labels),z)
                err = np.max(abs(difference.data),initial=0)
                if err > maxima:
                    maxima,worst = float(err),(labels,z)
                total += np.vdot(difference.data,difference.data).real
                entries += math.prod(difference.shape)
        inverses = max((np.max(abs(F @ linalg.inv(F)-np.eye(len(F)))) for F in self.F.values() if len(F)),default=0)
        return {'pentagon_max':maxima,'pentagon_l2':math.sqrt(total),
                'entries':entries,'worst':worst,'inverse_max':float(inverses)}


def cuntz_matrices(br,b,reverse_b=None,dimension=None):
    """F and reverse associator M from Izumi's rho(S),rho(T) formulas.

    If reverse_b is supplied, it plays the role of the formal conjugate b,
    independently of b. This is essential in the holomorphic experiment.
    These are candidate matrices until pentagon and F M = M F = I pass.
    """
    n,k,m = br.n,br.k,br.n*br.k
    d = br.d if dimension is None else dimension
    sqrtd = np.sqrt(complex(d))
    beta,a,chi,c = br.phases()
    bar,eps = np.asarray(br.pairing),np.asarray(br.signs)
    U,V = [],[]
    for g in range(n):
        Ug = np.zeros((m,m),complex)
        for h in range(n):
            for r in range(k):
                Ug[((h-g)%n)*k+r,h*k+r] = 1
        U.append(Ug)
        V.append(np.diag(np.repeat(beta[g],k)))
    J1,J2 = np.zeros((m,m),complex),np.zeros((m,m),complex)
    for h,u in itertools.product(range(n),range(k)):
        r = bar[u]
        J1[((-h)%n)*k+r,h*k+u] = a[(-h)%n]*chi[(-h)%n,r]*eps[u]
        for g in range(n):
            J2[g*k+r,h*k+u] = br.epsilon*beta[h,g].conjugate()*c[r].conjugate()*eps[u]/np.sqrt(n)
    K = J2 @ linalg.inv(J1)
    # M expresses right trees in left trees. F expresses left in right.
    M = np.zeros((n+m*m,n+m*m),complex)
    M[:n,:n] = br.epsilon*beta.T/d
    for g in range(n):
        M[n:,g] = (U[g]@J1.T).ravel()/sqrtd
        M[g,n:] = (V[g]@J2).T.conj().ravel()/sqrtd
    L = np.zeros((m,m,m,m),complex)  # left i,j; right s,t
    Lrev = np.zeros_like(L)
    if reverse_b is None:
        reverse_b = b.conj()
    for y,z,g in itertools.product(range(n),repeat=3):
        x = (z-y)%n
        h = (-y)%n
        phase = beta[g,z]*a[h]*chi[h]
        for r,s,t,u in itertools.product(range(k),repeat=4):
            L[x*k+r,y*k+s,g*k+u,z*k+t] = phase[r]*b[(g-y)%n,r,s,t,u]
            Lrev[x*k+r,y*k+s,g*k+u,z*k+t] = phase[r].conjugate()*reverse_b[(g-y)%n,r,s,t,u]
    M[n:,n:] = L.reshape(m*m,m*m)
    F = M.conj().T
    # Coefficient conjugation leaves d fixed in the algebraic equations.
    F[:n,:n] = br.epsilon*beta.conj()/d
    F[:n,n:] = np.asarray([((U[g]@J1.T).conj()).ravel()/sqrtd for g in range(n)])
    F[n:,:n] = np.asarray([((V[g]@J2).T).ravel()/sqrtd for g in range(n)]).T
    F[n:,n:] = Lrev.reshape(m*m,m*m).T
    trees = FusionTrees(n,k)
    for aa,bb,cc,z in itertools.product(range(n+1),repeat=4):
        left,right = trees.channels(aa,bb,cc,z)
        if not left:
            continue
        value = np.eye(len(left),dtype=complex)
        count = (aa==n)+(bb==n)+(cc==n)
        if count == 1 and aa < n and bb == n and cc < n:
            value *= beta[cc,aa]
        elif count == 2:
            if aa < n:
                if z == n: value = linalg.inv(V[aa])
            elif bb < n:
                value = U[bb] if z == n else value*beta[bb,z]
            else:
                if z == n: value = K @ linalg.inv(U[cc]) @ linalg.inv(K)
        elif count == 3:
            value = F if z == n else linalg.inv(V[z]@K)
        trees.F[aa,bb,cc,z] = value
    return trees,M


class HolomorphicProblem:
    """Complexification of the real linear Izumi affine family.

    F and its reverse are affine in independent complex coordinates; inverse
    equations are holomorphic quadratics. This is the candidate presentation
    A1--A10 discussed (and explicitly not proved general) in ROUTE_round2.
    """
    def __init__(self,br):
        self.br = br
        self.b0,self.Z,self.trace_error,_ = affine_basis(br)
        n,k = br.n,br.k
        self.p = self.Z.shape[-1]
        self.B0 = self.b0.transpose(0,1,3,2,4).reshape(n,k*k,k*k)
        self.D = self.Z.transpose(5,0,1,3,2,4).reshape(self.p,n,k*k,k*k)
        delta = np.eye(k).ravel()
        self.target = np.broadcast_to(np.eye(k*k)/n,(n,k*k,k*k)).copy()
        self.target[0] -= np.outer(delta,delta)/br.d

    def unpack(self,x):
        return x[:self.p]+1j*x[self.p:]

    def tensors(self,x):
        z = self.unpack(x)
        return self.b0+self.Z @ z,self.b0.conj()+self.Z.conj() @ z

    def residual_jac(self,x,jac=False):
        z = self.unpack(x)
        B = self.B0+np.einsum('p,pnij->nij',z,self.D)
        # This is NOT the conjugate transpose of B when z is complex.
        flat0 = self.B0.conj().transpose(0,2,1)
        flatD = self.D.conj().transpose(0,1,3,2)
        flat = flat0+np.einsum('p,pnij->nij',z,flatD)
        if not jac:
            r = np.concatenate(((flat @ B-self.target).ravel(),(B @ flat-self.target).ravel()))
            return np.concatenate((r.real,r.imag))
        J = np.concatenate(((flatD @ B+flat @ self.D).reshape(self.p,-1),
                            (self.D @ flat+B @ flatD).reshape(self.p,-1)),axis=1).T
        return np.block([[J.real,-J.imag],[J.imag,J.real]])


def sampled_equation19(br,F,samples=4096,seed=19):
    """Direct six-index evaluation, keeping exactly the group correction (20)."""
    n,k,m=br.n,br.k,br.n*br.k
    L=F[n:,n:].reshape(m,m,m,m)
    Q=F[:n,n:].reshape(n,m,m)
    R=F[n:,:n].reshape(m,m,n)
    rng=np.random.default_rng(seed)
    values=[]
    for i,j,ell,u,v,w in rng.integers(0,m,size=(samples,6)):
        lhs=np.einsum('ab,cb,ac->',L[:,:,i,j],L[:,w,:,ell],L[u,v,:,:],optimize=True)
        if w%k==ell%k:
            g=(ell//k-w//k)%n
            lhs += Q[g,i,j]*R[u,v,g]
        rhs=np.dot(L[u,:,j,ell],L[v,w,i,:])
        values.append(lhs-rhs)
    return {'seed':seed,'sample_count':samples,**stats(np.asarray(values))}


def run_holomorphic(br,starts=8,max_nfev=150,seed=90210):
    problem = HolomorphicProblem(br)
    if problem.trace_error > 1e-9:
        return {'label':br.label(),'status':'linear_inconsistent'}
    rng = np.random.default_rng(seed)
    records,best = [],None
    for start in range(starts):
        x = rng.normal(size=2*problem.p)
        x *= br.k/(linalg.norm(x) or 1)
        if problem.p:
            sol = least_squares(problem.residual_jac,x,jac=lambda v:problem.residual_jac(v,True),
                method='lm',max_nfev=max_nfev,ftol=1e-11,xtol=1e-11,gtol=1e-11)
            x,nfev,opt = sol.x,sol.nfev,sol.optimality
        else: nfev,opt=0,0
        residual = linalg.norm(problem.residual_jac(x))
        records.append({'start':start,'inverse_quadratic_l2':float(residual),
                        'coordinate_norm':float(linalg.norm(x)),'nfev':nfev,'optimality':float(opt)})
        if best is None or residual < best[0]: best=(residual,x.copy())
    b,reverse = problem.tensors(best[1])
    trees,M = cuntz_matrices(br,b,reverse)
    F = trees.F[br.n,br.n,br.n,br.n]
    result = {'label':br.label(),'branch':br.__dict__,'complex_dim':problem.p,'seed':seed,
              'starts':records,'full_inverse_max':float(max(np.max(abs(F @ M-np.eye(len(F)))),np.max(abs(M @ F-np.eye(len(F))))))}
    result['equation19_sample']=sampled_equation19(br,F)
    if best[0] < 1e-7 and br.n*br.k <= 8:
        result['full_pentagon_verification'] = trees.verify()
    Path('results/spherical').mkdir(parents=True,exist_ok=True)
    np.savez_compressed('results/spherical/'+br.label()+'.npz',b=b,reverse_b=reverse,x=best[1])
    return result


def main():
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify-controls',action='store_true')
    parser.add_argument('--n',type=int,default=3)
    parser.add_argument('--k',type=int,default=2)
    parser.add_argument('--root',type=int,default=0)
    parser.add_argument('--starts',type=int,default=8)
    parser.add_argument('--max-nfev',type=int,default=150)
    parser.add_argument('--dimension-sign',type=int,choices=[-1,1],default=1)
    args=parser.parse_args()
    if args.verify_controls:
        results=[]
        for n,k,root in [(3,1,0),(3,2,0),(5,1,1)]:
            br=trivial_branch(n,k,root)
            b=np.load('results/'+br.label()+'.npz')['b']
            trees,M=cuntz_matrices(br,b)
            r=trees.verify()
            r['label']=br.label()
            r['equation19_sample']=sampled_equation19(br,trees.F[n,n,n,n])
            assert r['equation19_sample']['max_abs']<1e-10
            results.append(r)
            print(json.dumps(r),flush=True)
            assert r['pentagon_max']<1e-10,r
        Path('results/spherical_controls.json').write_text(json.dumps(results,indent=2)+'\n')
    else:
        from dataclasses import replace
        br=replace(trivial_branch(args.n,args.k,args.root),dimension_sign=args.dimension_sign)
        result=run_holomorphic(br,args.starts,args.max_nfev)
        Path('results/spherical/'+br.label()+'.json').write_text(json.dumps(result,indent=2)+'\n')
        print(json.dumps(result,indent=2),flush=True)


if __name__=='__main__':
    main()
