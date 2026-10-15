"""Independent equation checks and 70-decimal positive-control verification."""
import itertools
import json
from pathlib import Path

import mpmath as mp
import numpy as np
from scipy.optimize._numdiff import approx_derivative

from izumi_experiment import (Branch, GramProblem, affine_basis, cubic_block,
                              linear_residuals, trivial_branch)


def direct_cubic_entry(br,b,h,l,r,u,v,w,p,x):
    beta,a,chi,c = br.phases()
    bar,eps = br.pairing,br.signs
    lhs = c[r]*eps[r]*sum(eps[t]*c[t].conjugate()*b[g,v,w,q,s].conjugate()
        *b[(g+h)%br.n,bar[r],u,bar[t],s]*b[(g+l)%br.n,p,x,q,t]
        for g,q,s,t in itertools.product(range(br.n),range(br.k),range(br.k),range(br.k)))
    rhs = eps[u]*eps[w]*chi[h,r]*(chi[h,u]*beta[h,l]).conjugate()*sum(
        b[l,p,y,v,r]*b[h,x,bar[w],y,bar[u]] for y in range(br.k))
    rhs -= c[u]*eps[bar[p]]*eps[v]/(br.d*np.sqrt(br.n))*(r==u)*(w==bar[v])*(x==bar[p])
    return lhs-rhs


def high_precision_z3k2():
    """Corrected displayed formula in Izumi's Z3+6 subsection; x=0 gauge.

    The TeX has xi(0) = -sqrt(3-1)/2, a typo: the subsequent proof gives
    -(sqrt(3)-1)/2. Using the literal typo fails the trace equations.
    """
    mp.mp.dps = 70
    q = mp.sqrt(3)
    d = 3+2*q
    z = (-1+1j*q)/2
    c = (q-1j)/2
    x, y = mp.mpf(0), mp.sqrt(q/24)
    f0, f1, fp = [mp.mpf(1),-z/2,-z/2],[mp.mpf(1),z,z],[mp.mpf(0),z*1j,-z*1j]
    R = [[mp.conj(c*[1,z,z][g])*z**(g*h)/q for h in range(3)] for g in range(3)]
    xi = [-(q-1)/2*f0[g]+x*fp[g] for g in range(3)]
    eta1,eta2 = [y*f for f in fp],[-y*f for f in fp]
    mu = [-(q-1)/6*f0[g]+f1[g]/3-x*fp[g] for g in range(3)]
    Rmu = [sum(R[g][h]*mu[h] for h in range(3)) for g in range(3)]
    RRmu = [sum(R[g][h]*Rmu[h] for h in range(3)) for g in range(3)]
    matrices = [[[xi[g],eta2[g],eta2[g],mu[g]],
                 [eta2[g],RRmu[g],Rmu[g],eta1[g]],
                 [eta2[g],Rmu[g],RRmu[g],eta1[g]],
                 [mu[g],eta1[g],eta1[g],xi[g]]] for g in range(3)]
    def b(g,r,s,t,u):
        return matrices[g%3][2*r+t][2*s+u]
    maxima = {f'p{i}':mp.mpf(0) for i in range(1,11)}
    def record(p,value):
        maxima[p] = max(maxima[p],abs(value))
    for g,r,s,t,u in itertools.product(range(3),range(2),range(2),range(2),range(2)):
        record('p1',sum(z**(g*h)*b(h,r,s,t,u) for h in range(3))/q-c*[1,z,z][g]*b(g,s,t,r,u))
        record('p7',mp.conj(b(g,r,s,t,u))-[1,z,z][g]*b(-g,t,s,r,u))
        record('p8',mp.conj(b(g,r,s,t,u))-[1,z,z][g]*b(-g,r,u,t,s))
        record('p9',b(g,r,s,t,u)-b(g,t,u,r,s))
        record('p4',sum(mp.conj(b(g,a,r,j,s))*b(g,a,t,j,u) for a,j in itertools.product(range(2),repeat=2))
               -mp.mpf(r==t)*(s==u)/3+mp.mpf(g==0)*(r==s)*(t==u)/d)
        record('p5',sum(b(g,r,a,s,j)*mp.conj(b(g,t,a,u,j)) for a,j in itertools.product(range(2),repeat=2))
               -mp.mpf(r==t)*(s==u)/3+mp.mpf(g==0)*(r==s)*(t==u)/d)
    for r,s in itertools.product(range(2),repeat=2):
        record('p2',sum(b(0,t,r,t,s) for t in range(2))+mp.mpf(r==s)/d)
        record('p3',sum(b(0,r,t,s,t) for t in range(2))+mp.mpf(r==s)/d)
    for h,l,r,u,v,w,p,x in itertools.product(range(3),range(3),*[range(2)]*6):
        lhs = sum(mp.conj(b(g,v,w,j,s))*b(g+h,r,u,t,s)*b(g+l,p,x,j,t)
                  for g,j,s,t in itertools.product(range(3),range(2),range(2),range(2)))
        rhs = z**(-h*l)*sum(b(l,p,y,v,r)*b(h,x,w,y,u) for y in range(2))
        rhs -= c/(d*q)*(r==u)*(w==v)*(x==p)
        record('p10',lhs-rhs)
    assert max(maxima.values()) < mp.mpf('1e-65'), maxima
    return {key:mp.nstr(v,12) for key,v in maxima.items()}


def main():
    rng = np.random.default_rng(7042)
    # A nontrivial charge pairing and epsilon=-1 catches index/sign errors
    # which would be invisible in the known all-trivial-charge examples.
    br = Branch(5,(1,4),(0,0),(1,0),(1,-1),-1)
    b = rng.normal(size=(5,2,2,2,2))+1j*rng.normal(size=(5,2,2,2,2))
    worst = 0
    for h,l in itertools.product(range(5),repeat=2):
        block = cubic_block(br,b,h,l)
        for r,u,v,w,p,x in itertools.product(range(2),repeat=6):
            worst = max(worst,abs(block[r,u,v,w,p,x]-direct_cubic_entry(br,b,h,l,r,u,v,w,p,x)))
    assert worst < 2e-13, worst
    br = trivial_branch(3,2)
    b0,Z,err,_ = affine_basis(br)
    problem = GramProblem(br,b0,Z)
    x = rng.normal(size=Z.shape[-1])
    jacerr = np.max(abs(problem.jac(x)-approx_derivative(problem.fun,x,method='3-point')))
    assert jacerr < 2e-9, jacerr
    linearerr = max(np.max(abs(v)) for v in linear_residuals(br,problem.b(x)).values())
    assert linearerr < 1e-12, linearerr
    redundant=GramProblem(br,b0,Z,packed=False)
    packingerr=abs(np.linalg.norm(problem.fun(x))-np.linalg.norm(redundant.fun(x)))
    assert packingerr<1e-12,packingerr
    from spherical_experiment import HolomorphicProblem
    holo=HolomorphicProblem(br)
    xx=rng.normal(size=2*holo.p)
    holodiff=np.max(abs(holo.residual_jac(xx,True)-approx_derivative(holo.residual_jac,xx,method='3-point')))
    assert holodiff<2e-9,holodiff
    from target_survey import from_blocks
    p11_errors=[]
    for sign in (1,-1):
        mixed=from_blocks(5,[(1,0,2),(2,1,2)],epsilon=sign,beta=2)
        b0m,Zm,_,_=affine_basis(mixed)
        bm=b0m+Zm @ np.random.default_rng(111).normal(size=Zm.shape[-1])
        _,_,_,cm=mixed.phases()
        defect=0.0
        for r,s,t,u in itertools.product(range(4),repeat=4):
            shift=(pow(2,-1,5)*(mixed.charges[s]-mixed.charges[u]))%5
            defect=max(defect,float(np.max(abs(bm[:,r,s,t,u]-cm[r]*cm[u]*np.conj(cm[s]*cm[t])
                *bm[(np.arange(5)+shift)%5,s,r,u,t]))))
        p11_errors.append(defect)
    assert max(p11_errors)<1e-11
    result = {'independent_p10_loop_error':worst, 'jacobian_difference_error':jacerr,
              'linear_reduction_error':linearerr,'packing_norm_error':packingerr,
              'holomorphic_jacobian_difference_error':holodiff,
              'independent_derived_p11_errors':p11_errors,
              'z3k2_70_decimal_residuals':high_precision_z3k2()}
    Path('results').mkdir(exist_ok=True)
    Path('results/validation.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__ == '__main__':
    main()
