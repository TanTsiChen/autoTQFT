"""Generate exact Fourier dual certificates for No.25.

The optimizer proposes coefficients only. Every rational inequality is
checked exactly, and verify_no25.py rechecks without running an optimizer.
The balanced involution is forbidden using the full-anomaly orbifold proof.
"""
from itertools import product
from fractions import Fraction
import json
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

ROOT = Path(__file__).resolve().parents[1]


def scalar_scheme(n, sign):
    t = sign * 2**(n//2-1)
    return np.array([[1,2**(n-1)+t-1,2**(n-1)-t],
                     [1,t-1,-t],[1,-t-1,t]],dtype=np.int64)


def kernel_member(q):
    a,b,c1,c2,c3,c4=q
    return (c1^c2^c3^c4)==0 and (a^b)==((c2^c4)|((c3^c4)<<1))


def solve_real(c1,c2,forbid_balanced=True):
    types=list(product(range(3),repeat=6))
    ps=[scalar_scheme(6,1)]*2+[scalar_scheme(4,-1)]*4
    allowed=[]
    for t in types:
        q=[c1 if t[0]==2 else 0,c2 if t[1]==2 else 0]+[int(x==2) for x in t[2:]]
        # C2: class 1 has weight 4, class 2 has weight 2.
        weights=sum(4 if x==1 else 2 if x==2 else 0 for x in t[2:])
        if not kernel_member(q) or (4*(int(t[0]==2)+int(t[1]==2))+weights)%8:
            continue
        if forbid_balanced and t==(1,1,2,2,2,2):
            continue
        allowed.append(t)
    matrix=np.array([[np.prod([ps[i][t[i],s[i]] for i in range(6)])
                      for t in allowed] for s in types],dtype=np.int64)
    aeq=np.zeros((1,len(allowed)));aeq[0,0]=1
    lp=linprog(-np.ones(len(allowed)),A_ub=-matrix,b_ub=np.zeros(len(types)),
               A_eq=aeq,b_eq=[1],bounds=(0,None),method='highs')
    assert lp.success,lp.message
    # A dual witness is a nonnegative combination of character sums f,
    # with f(t) <= -1 for t!=0. Then |W| <= 1+f(0).
    y=[Fraction(round(float(x)*2**52),2**52) for x in -lp.ineqlin.marginals]
    assert all(x>=0 for x in y)
    nonzero=[(i,x) for i,x in enumerate(y) if x]
    vals=[sum(x*int(matrix[i,j]) for i,x in nonzero) for j in range(len(allowed))]
    if all(x < 0 for x in vals[1:]):
        scale=max([Fraction(1)]+[-1/x for x in vals[1:]])
        nonzero=[(i,x*scale) for i,x in nonzero]
        vals=[x*scale for x in vals]
    exact=all(x<=-1 for x in vals[1:])
    bound=1+vals[0] if exact else None
    return dict(D4_center_directions=[c1,c2],forbid_balanced=forbid_balanced,
                allowed_types=len(allowed),numerical_upper_bound=-lp.fun,
                exact_dual_valid=exact,exact_upper_bound=str(bound),
                dual=[dict(character_type=types[i],coefficient=str(x)) for i,x in nonzero])


def solve_models(i,j,models,forbid_balanced=False,orbits=None,central_bound=3,outer_rank=0):
    dmodels=[models[i]['scheme'],models[j]['scheme']]
    if orbits is None:orbits=[[0],[1],[2],[3]]
    qvals=[m['quadratic_values'] for m in dmodels]
    sizes=[len(x) for x in qvals]+[3]*len(orbits)
    ps=[np.array(m['character_sums'],dtype=np.int64) for m in dmodels]+[scalar_scheme(4,-1)]*len(orbits)
    types=list(product(*(range(x) for x in sizes)))
    allowed=[]
    for t in types:
        ds=[qvals[k][t[k]] for k in range(2)]
        cs=[0]*4
        weights=0
        for local,o in zip(t[2:],orbits):
            for k in o:cs[k]=int(local==2)
            weights+=len(o)*(4 if local==1 else 2 if local==2 else 0)
        if not kernel_member(ds+cs) or (4*sum(bool(x) for x in ds)+weights)%8:
            continue
        if forbid_balanced and all(t[k]!=0 and ds[k]==0 for k in range(2)) and cs==[1]*4:
            continue
        allowed.append(t)
    matrix=np.ones((len(types),len(allowed)),dtype=np.int64)
    for k,p in enumerate(ps):
        matrix*=p[np.array([t[k] for t in allowed])[None,:],np.array([s[k] for s in types])[:,None]]
    aeq=np.zeros((1,len(allowed)));aeq[0,0]=1
    lp=linprog(-np.ones(len(allowed)),A_ub=-matrix,b_ub=np.zeros(len(types)),
               A_eq=aeq,b_eq=[1],bounds=(0,None),method='highs')
    assert lp.success,lp.message
    y=[Fraction(round(float(x)*2**52),2**52) for x in -lp.ineqlin.marginals]
    assert all(x>=0 for x in y)
    nonzero=[(k,x) for k,x in enumerate(y) if x]
    vals=[sum(x*int(matrix[k,l]) for k,x in nonzero) for l in range(len(allowed))]
    assert all(x<0 for x in vals[1:]), 'Need a better numerical or rational dual.'
    scale=max([Fraction(1)]+[-1/x for x in vals[1:]])
    nonzero=[(k,x*scale) for k,x in nonzero]
    vals=[x*scale for x in vals]
    assert all(x<=-1 for x in vals[1:])
    bound=1+vals[0]
    dim=0
    while 2**(dim+1)<=bound:dim+=1
    return dict(models=[i,j],C2_orbits=orbits,forbid_balanced=forbid_balanced,
                central_bound=central_bound,outer_rank=outer_rank,
                ambient_binary_dimension=sum((len(models[z]['q'])-1).bit_length() for z in (i,j))+4*len(orbits),
                allowed_types=len(allowed),numerical_upper_bound=-lp.fun,
                exact_dual_valid=True,exact_upper_bound=str(bound),
                projective_dimension_bound=dim,total_rank_bound=dim+central_bound+outer_rank,
                dual=[dict(character_type=types[k],coefficient=str(x)) for k,x in nonzero])


def main():
    models=json.loads((ROOT/'results/no25_profiles.json').read_text())['maximal_models']
    rows=[]
    for i in range(len(models)):
        for j in range(i,len(models)):
            r=solve_models(i,j,models,forbid_balanced=True)
            assert Fraction(r['exact_upper_bound']) < 2048
            assert r['projective_dimension_bound'] <= 10
            rows.append(r)
            print({k:r[k] for k in ('models','allowed_types','numerical_upper_bound',
                                    'exact_upper_bound','projective_dimension_bound')},flush=True)
    (ROOT/'results/no25_lp.json').write_text(json.dumps(rows,indent=2)+'\n')


if __name__=='__main__':main()
