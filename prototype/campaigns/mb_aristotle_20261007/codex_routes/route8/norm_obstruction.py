"""Exact certificates from integrated (p1),(p4)--(p9) norm identities.

Variables are v[r,s,t,u] = sum_g |b[g,r,s,t,u]|^2 >= 0.
Fourier/reflection symmetries identify their index orbits. Diagonal (p4),(p5)
then give an integer matrix times v = 1-delta/d. A rational Farkas vector
is checked with SymPy over Q(d); only a successfully checked vector is exact.
"""
import itertools
import json
from fractions import Fraction
from pathlib import Path

import numpy as np
import sympy as sp
from scipy.optimize import linprog

from izumi_experiment import trivial_branch,branches
from target_survey import from_blocks, selected


def norm_system(br):
    k,n,bar=br.k,br.n,br.pairing
    unseen=set(itertools.product(range(k),repeat=4))
    orbits=[]
    while unseen:
        seed=min(unseen); orbit={seed}; queue=[seed]
        while queue:
            r,s,t,u=queue.pop()
            for other in ((s,bar[t],bar[r],u),(t,bar[s],r,bar[u]),
                          (bar[r],u,bar[t],s),(bar[t],bar[u],bar[r],bar[s])):
                if other not in orbit: orbit.add(other);queue.append(other)
        unseen-=orbit
        if all((br.charges[r]+br.charges[s]-br.charges[t]-br.charges[u])%n==0 for r,s,t,u in orbit):
            orbits.append(sorted(orbit))
    A=np.zeros((2*k*k,len(orbits)),int)
    delta=np.tile(np.eye(k,dtype=int).ravel(),2)
    for j,orbit in enumerate(orbits):
        for r,s,t,u in orbit:
            A[s*k+u,j]+=1
            A[k*k+r*k+t,j]+=1
    return A,delta,orbits


def certificate(br):
    A,delta,orbits=norm_system(br)
    n,k=br.n,br.k
    rhs=1-delta/br.d
    primal=linprog(np.zeros(len(orbits)),A_eq=A,b_eq=rhs,bounds=(0,None),method='highs')
    result={'label':br.label(),'norm_variables':len(orbits),'primal_status':int(primal.status)}
    if primal.success:
        result['scope']='This necessary integrated-norm subsystem is feasible.'
        result['equality_residual']=float(np.max(abs(A @ primal.x-rhs)))
        return result
    dual=linprog(rhs,A_ub=-A.T,b_ub=np.zeros(len(orbits)),bounds=(-1,1),method='highs')
    if not dual.success or dual.fun>=-1e-9:
        result['scope']='No checked certificate obtained.'
        return result
    y=sp.Matrix([sp.Rational(str(Fraction(float(v)).limit_denominator(10000))) for v in dual.x])
    AA=sp.Matrix(A)
    weights=AA.T*y
    d=(sp.Integer(n*k)+sp.sqrt((n*k)**2+4*n))/2
    constant=sum(y)
    diagonal=sum(y[i]*int(delta[i]) for i in range(len(delta)))
    right=sp.simplify(constant-diagonal/d)
    assert all(w>=0 for w in weights)
    assert right.is_negative is True,(constant,diagonal,right)
    result.update(scope='EXACT branch obstruction in the C* equations; does not apply to general spherical data.',
                  dual=[str(v) for v in y],nonnegative_orbit_weights=[str(v) for v in weights],
                  constant=str(constant),diagonal=str(diagonal),right_hand_side=str(right),
                  identity=f'sum_j nonnegative_weight[j]*v[j] = {constant} - ({diagonal})/d < 0')
    return result


def main():
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--survey',action='store_true',help='Check every character pattern at (5,4),(5,8),(6,4); phases do not enter this subsystem.')
    args=parser.parse_args()
    if args.survey:
        cases=[b for n,k in [(5,4),(5,8),(6,4)] for eps in [1,-1]
               for b in branches(n,k,epsilon=eps) if not any(b.roots)]
    else:
        cases=[trivial_branch(3,2),trivial_branch(3,3),
               from_blocks(5,[(1,0,2),(2,0,2)]),
               from_blocks(6,[(1,0,2),(2,0,2)])]+list(selected('5_8'))
    results=[]
    for br in cases:
        r=certificate(br);results.append(r)
        if not args.survey:print(json.dumps(r),flush=True)
    path=Path('results/norm_survey.json' if args.survey else 'results/norm_certificates.json')
    path.write_text(json.dumps(results,indent=2)+'\n')
    if args.survey:
        for n,k in [(5,4),(5,8),(6,4)]:
            rows=[r for r in results if r['label'].startswith(f'n{n}_k{k}_')]
            print(json.dumps({'n':n,'k':k,'character_patterns':len(rows),
                              'exactly_excluded_patterns':sum('EXACT' in r['scope'] for r in rows)}))


if __name__=='__main__': main()
