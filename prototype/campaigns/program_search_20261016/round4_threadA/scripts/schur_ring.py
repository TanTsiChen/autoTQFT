"""A rank-seven integral Frobenius ring from LPW, reconstructed exactly.

This is NOT a category. It is the rank-one extension of Rep(PSL(2,7))
with X^2=R_K+82 X and dimension d_X=84.
"""
from itertools import product
import numpy as np
import sympy as sp
from search import save


def main():
    a=(-1+sp.I*sp.sqrt(7))/2
    b=sp.conjugate(a)
    chars=[[1,1,1,1,1,1],[3,-1,0,1,a,b],[3,-1,0,1,b,a],
           [6,2,0,0,-1,-1],[7,-1,1,-1,0,0],[8,0,-1,0,1,1]]
    weights=[1,21,56,42,24,24]
    dims=[1,3,3,6,7,8,84]
    N=np.zeros((7,7,7),dtype=np.int64)
    for i,j,k in product(range(6),repeat=3):
        value=sp.simplify(sum(weights[c]*chars[i][c]*chars[j][c]*sp.conjugate(chars[k][c])
                              for c in range(6))/168)
        assert value.is_Integer and value>=0
        N[i,j,k]=int(value)
    for i in range(6):
        N[i,6,6]=N[6,i,6]=N[6,6,i]=dims[i]
    N[6,6,6]=82
    assert sum(d*d for d in dims)==7224
    for i,j,k in product(range(7),repeat=3):
        assert np.array_equal(N[i,j] @ N[:,k],N[j,k] @ N[i])
    assert np.array_equal(N[0],np.eye(7,dtype=np.int64))
    dual=[0,2,1,3,4,5,6]
    assert all(N[i,j,0]==int(dual[i]==j) for i,j in product(range(7),repeat=2))
    assert all(dims[i]*dims[j]==sum(int(N[i,j,k])*dims[k] for k in range(7))
               for i,j in product(range(7),repeat=2))
    ring_chars=[dims,dims[:6]+[-2]]+[[chars[i][c] for i in range(6)]+[0]
                                                   for c in range(1,6)]
    assert all(sp.simplify(chi[i]*chi[j]-sum(int(N[i,j,k])*chi[k] for k in range(7)))==0
               for chi in ring_chars for i,j in product(range(7),repeat=2))
    codegrees=[sp.simplify(sum(v*sp.conjugate(v) for v in chi)) for chi in ring_chars]
    assert codegrees==[7224,172,8,3,4,7,7]
    assert sp.simplify(sum(1/f for f in codegrees))==1
    kernel=[]
    for x,y,z in product(range(7),repeat=3):
        value=sp.simplify(sum(sp.sympify(ring_chars[x][j])*ring_chars[y][j]*ring_chars[z][j]/dims[j]
                              for j in range(7)))
        assert value.is_real and value.is_nonnegative
        kernel.append(dict(characters=[x,y,z],value=str(value)))
    c=(5+sp.sqrt(5))/2
    assert sp.simplify(7224-c**6).is_positive
    save('schur_frobenius_ring.json',dict(rank=7,dimension=7224,simple_dimensions=dims,
         fusion_tensor=N.tolist(),dual=dual,formal_codegrees=list(map(str,codegrees)),
         frobenius_quotients=[7224//d for d in dims],
         induced_center_dimension_candidates=[str(7224/f) for f in codegrees],
         schur_triple_count=343,schur_kernel=kernel,
         proposed_bound=str(sp.expand(c**6)),violates_rank_dimension_bound=True,
         category_claim=False,
         source='Liu-Palcoux-Wu, arXiv:1910.12059, nonsimple integral-ring table, FPdim 7224',
         current_categorification_status='Not resolved by this computation; current literature status not certified'))
    print('Rank-7 ring: exact associativity, Frobenius quotients, formal codegrees, '
          '343 nonnegative Schur triples; violates the candidate bound.')


if __name__=='__main__':
    main()
