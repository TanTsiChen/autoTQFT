"""Small exact helpers for new proper-image certificates."""
import numpy as np

from algebra import affine_solve, nullspace, pack


def multiply(a,b):
    p=a['permutation'];q=b['permutation']
    return dict(sign_mask=a['sign_mask']^sum(((b['sign_mask']>>p[i])&1)<<i for i in range(40)),
                permutation=[q[p[i]] for i in range(40)])


def word_generators(parent,basis):
    original=[dict(sign_mask=(1<<40)-1,permutation=list(range(40)))]+parent['nonnegation_generators']
    result=[]
    for word in basis:
        g=dict(sign_mask=0,permutation=list(range(40)))
        for i,s in enumerate(original):
            if word>>i&1:g=multiply(g,s)
        result.append(g)
    return result


def binary_lift(engine,generators):
    assert generators[0]==dict(sign_mask=(1<<40)-1,permutation=list(range(40)))
    md=[engine.matrix(g) for g in generators[1:]]
    equations=[];origins=[]
    for i,s in enumerate(md):
        rhs=engine.correction(s,s)
        for k,row in enumerate(s):
            equations.append(((pack(row)^(1<<k))<<(40*i),int(rhs[k])))
            origins.append(['square',i,k])
        for j,t in enumerate(md[:i]):
            assert np.array_equal(s@t,t@s)
            rhs=engine.correction(s,t)^engine.correction(t,s)
            for k in range(40):
                equations.append((((pack(t[k])^(1<<k))<<(40*i))^((pack(s[k])^(1<<k))<<(40*j)),int(rhs[k])))
                origins.append(['commutator',i,j,k])
    sol=affine_solve(equations,40*len(md),certificate=True)
    rec=dict(lattice_image_rank=len(generators),nonnegation_generators=generators[1:],
             consistent=sol['consistent'],normalized_global_negation=True)
    if sol['consistent']:
        rec.update(particular=str(sol['particular']),homogeneous_basis=[str(x) for x in sol['kernel']],
                   fixed_torus_basis=nullspace([pack(s[:,j])^(1<<j) for s in md for j in range(40)],40))
    else:
        rec['contradiction']=[dict(origin=origins[i],coefficient=str(equations[i][0]),rhs=equations[i][1])
                              for i in sol['contradiction_rows']]
    return rec
