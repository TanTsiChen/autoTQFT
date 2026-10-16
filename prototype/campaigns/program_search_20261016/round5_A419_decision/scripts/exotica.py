"""Primary-source exceptional-category dimensions with exact certificates."""
from fractions import Fraction as F
import json
import math
import sys
import sympy as sp
from common import OUT, C, covers, save


def interval(poly,lo,hi,t):
    coeff=sp.Poly(sp.expand(poly),t).all_coeffs();a=b=F(0)
    for c in coeff:
        products=[a*lo,a*hi,b*lo,b*hi]
        a,b=min(products)+F(c),max(products)+F(c)
    return a,b


def main():
    c=(5+sp.sqrt(5))/2;rows=[]
    def add(name,r,D,source,scope='realized category; existence is a literature input'):
        D=sp.simplify(D);margin=sp.simplify(c**(r-1)-D)
        assert margin.is_nonnegative,(name,r,D)
        rows.append(dict(name=name,rank=r,dimension=str(D),dimension_float=float(D),
                         ratio=float(D/c**(r-1)),candidate_pass=True,evidence='EXACT_SCALAR_FROM_LITERATURE_RULES',source=source,scope=scope))
    add('Vec',1,1,'rank-one classification')
    add('Fibonacci',2,c,'Ostrik rank two')
    for n in range(1,14):
        d=(n+sp.sqrt(n*n+4*n))/2
        add(f'C{n}+{n}',n+1,n+d*d,'Evans--Gannon Proposition 6 and Table 2')
    add('C3+6',4,24+12*sp.sqrt(3),'Izumi near-group; rank-four maximum supplied by user')
    H=(39+9*sp.sqrt(13))/2
    for i,r in enumerate([4,6,6],1):add('Haagerup H'+str(i),r,H,'Grossman--Snyder arXiv:1102.2631, Theorem 1.5')
    add('2D2',4,20+8*sp.sqrt(5),'Edie-Michell--Izumi--Penneys arXiv:2108.01564, Theorem 3.1, m=2')
    for group in ['C4','C2 x C2']:
        add('Haagerup--Izumi '+group,8,40+16*sp.sqrt(5),
            'Grossman--Izumi arXiv:1501.07679, introduction and Section 7')
    add('4442 even part',8,120+48*sp.sqrt(5),
        'Grossman--Izumi arXiv:1501.07679, Section 7',
        'Z3 action fixes 1 and rho and cycles each remaining three-element orbit; cyclic stabilizers have trivial H2, so rank = 3+1+3+1 = 8. Self-dual subfactor.')
    d=4+sp.sqrt(17);AH=4*(1+d*d)
    a1=[1,(d+1)/2,(d-1)/2,(3*d-1)/2,d,(d+3)/2]
    a2=[1,1]+[(d-1)/2]*4+[d,d,d+1]
    a3=[1,1]+[(d+1)/2]*4+[d,d,d-1]
    assert all(sp.simplify(sum(x*x for x in ds)-AH)==0 for ds in [a1,a2,a3])
    for i,r in enumerate([6,9,9,8,8,8],1):
        add('Asaeda--Haagerup AH'+str(i),r,AH,'Grossman--Snyder arXiv:1202.4396 Tables 1--3; Grossman--Izumi--Snyder arXiv:1501.07324 Lemma 3.4',
            'AH1--3 dimensions read explicitly; AH4--6 dimensions read in Lemma 3.4; completeness uses later classification, not independently re-proved')
    # Extended Haagerup: one complete fusion matrix transcribed from Section 2.1.
    t=sp.Symbol('t')
    M=sp.Matrix([[0,1,0,0,0,0],[1,1,1,0,0,0],[0,1,1,1,0,0],
                 [0,0,1,1,1,1],[0,0,0,1,2,1],[0,0,0,1,1,0]])
    P=sp.Poly(t**3-5*t*t+4*t+5,t)
    assert sp.rem(M.charpoly(t).as_expr(),P.as_expr(),t)==0
    def red(x):return sp.rem(sp.expand(x),P.as_expr(),t)
    d2=t*t-t-1;d3=red(t*d2-t-d2)
    d5=red((t*d3-d2)*sp.invert(t+1,P.as_expr(),t));d4=red(t*d5-d3)
    dims=[1,t,d2,d3,d4,d5]
    assert all(red(x)==0 for x in M*sp.Matrix(dims)-t*sp.Matrix(dims))
    D=red(sum(x*x for x in dims))
    bounds=[(F(a),F(b)) for (a,b),m in sp.polys.polytools.intervals(P,eps=sp.Rational(1,10**35)) if a>3][0]
    lo,hi=interval(D,*bounds,t)
    assert all(interval(x,*bounds,t)[0]>0 for x in dims)
    assert covers(5,hi)
    value=float(D.subs(t,sp.RootOf(P.as_expr(),2)).evalf(30))
    for i,r in enumerate([6,8,8,8],1):
        rows.append(dict(name='Extended Haagerup EH'+str(i),rank=r,
             dimension=f'{D}, t is the largest root of {P.as_expr()}',dimension_float=value,
             dimension_interval=[str(lo),str(hi)],ratio=value/C**(r-1),candidate_pass=covers(r-1,hi),
             evidence='EXACT_ROOT_ISOLATION_FROM_FUSION_MATRIX',source='Grossman--Morrison--Penneys--Peters--Snyder arXiv:1810.06076, Sections 2.1--2.4; full Morita class in Theorem 1.1'))
    save('exotica.json',dict(rows=rows,extended_haagerup=dict(fusion_matrix=[[int(x) for x in row] for row in M.tolist()],
         generating_dimension_polynomial=str(P.as_expr()),simple_dimension_polynomials=list(map(str,dims)),
         global_dimension_polynomial=str(D),root_interval=list(map(str,bounds))),
         distinction='Izumi--Xu 2221 is C3+3; it is different from 2D2.',
         unresolved='No claim to enumerate every quadratic category or all higher-multiplicity near-group realizations.'))
    print('EH1:',value,'ratio',value/C**5,flush=True)


if __name__=='__main__':
    assert '<local-python-env>' in sys.executable
    main()
