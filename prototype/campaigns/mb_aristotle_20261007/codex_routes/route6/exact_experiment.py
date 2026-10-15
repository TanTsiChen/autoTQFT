"""Exact small-system elimination; no numerical nonexistence inference."""
import itertools
import json
from pathlib import Path

import sympy as sp

from spherical_experiment import FusionTrees
from norm_obstruction import norm_system
from target_survey import from_blocks


class ExactTrees(FusionTrees):
    def rotate(self,tree,address):
        if address:
            z,mu,L,R=tree
            for T,c in self.rotate(L if address[0]==0 else R,address[1:]):
                yield ((z,mu,T,R) if address[0]==0 else (z,mu,L,T)),c
            return
        z,j,AB,C=tree
        e,i,A,B=AB
        a,b,c=self.output(A),self.output(B),self.output(C)
        left,right=self.channels(a,b,c,z)
        col=left.index((e,i,j))
        for row,(f,g,d) in enumerate(right):
            value=self.F[a,b,c,z][row,col]
            if value != 0:
                yield (z,d,A,(f,g,B,C)),value

    def move(self,source,target,labels,z,address):
        initial=[t for t in self.basis(source,labels) if self.output(t)==z]
        final=[t for t in self.basis(target,labels) if self.output(t)==z]
        lookup={t:i for i,t in enumerate(final)}
        result=sp.zeros(len(final),len(initial))
        for j,tree in enumerate(initial):
            for other,value in self.rotate(tree,address):
                result[lookup[other],j] += value
        return result


def rank_two():
    """All pentagons of X^2=1+X, with general invertible 2x2 F, no *.

    Saturate by q*A*det(F): invertibility plus nonzero evaluation channel.
    There are no hidden real/positive or conjugation assumptions.
    """
    A,B,C,D,q,v=sp.symbols('A B C D q v')
    trees=ExactTrees(1,1)
    for a,b,c,z in itertools.product(range(2),repeat=4):
        left,right=trees.channels(a,b,c,z)
        if left:
            trees.F[a,b,c,z]=sp.eye(len(left))
    trees.F[1,1,1,0]=sp.Matrix([[q]])
    trees.F[1,1,1,1]=sp.Matrix([[A,B],[C,D]])
    polys=[]
    for z in range(2):
        polys.extend(sp.expand(e) for e in trees.pentagon((1,1,1,1),z) if e!=0)
    polys.append(v*q*A*(A*D-B*C)-1)
    groebner=sp.groebner(polys,v,q,D,C,B,A,order='lex')
    expected=[q-1,D+A,B*C-A,A*A+A-1]
    assert all(groebner.reduce(p)[1]==0 for p in expected)
    # Both roots have valid inverses; choosing B=1,C=A fixes the fusion gauge.
    roots=sp.solve(A*A+A-1,A)
    for root in roots:
        substitution={A:root,B:1,C:root,D:-root,q:1,
                      v:sp.simplify(1/(root*(-root*root-root)))}
        assert all(sp.simplify(p.subs(substitution))==0 for p in polys)
    return {'input_polynomial_count':len(polys),'groebner_basis':[str(p.as_expr()) for p in groebner.polys],
            'evaluation_channel_roots':[str(r) for r in roots],
            'interpretation':'Full normalized rank-two pentagons, with invertibility and nonzero evaluation. Fibonacci and Yang-Lee controls, not a k>=3 exclusion.'}


def z3_scalar():
    """Exact reduced k=1 system; all cubic equations reduce to zero."""
    t,x=sp.symbols('t x',real=True)
    q=sp.sqrt(3); z=(-1+sp.I*q)/2; c=(q-sp.I)/2
    b=[-t,z*(t/2+sp.I*x),z*(t/2-sp.I*x)]
    gauss=[1,z,z]
    ideal=sp.groebner([3*t*t+3*t-1,x*x+t*t/4-sp.Rational(1,3)],x,t,
                     extension=[sp.sqrt(3),sp.I])
    equations=[]
    for g in range(3):
        equations.extend([sum(z**(g*h)*b[h] for h in range(3))/q-c*gauss[g]*b[g],
                          sp.conjugate(b[g])-gauss[g]*b[-g%3],
                          b[g]*sp.conjugate(b[g])-sp.Rational(1,3)+(t if g==0 else 0)])
    for h,l in itertools.product(range(3),repeat=2):
        equations.append(sum(sp.conjugate(b[g])*b[(g+h)%3]*b[(g+l)%3] for g in range(3))
                         -z**(-h*l)*b[h]*b[l]+c*t/q)
    remainders=[sp.simplify(ideal.reduce(sp.expand_complex(e).expand())[1]) for e in equations]
    assert all(r==0 for r in remainders),remainders
    return {'groebner_basis':[str(p.as_expr()) for p in ideal.polys],
            'identities_reduced_to_zero':len(equations),
            'positive_dimension':'d=(3+sqrt(21))/2; t=1/d',
            'b':'[-t, zeta3*(t/2+i*x), zeta3*(t/2-i*x)], x^2=1/3-t^2/4'}


def wrong_rotation_branch():
    """Exact inconsistency of one k=1 rotation branch, not the fusion ring."""
    # Use an exact scalar restriction already forced impossible in k=1:
    # c is the *other* existing Fourier eigenvalue branch omega*c.
    # Then b=t*f1, p2 gives t=-1/d, and |b(1)|^2=1/3 forces t^2=1/3.
    # The dimension relation is 3t^2+3t-1=0, whose ideal with t^2=1/3 is 1.
    t=sp.symbols('t')
    polynomials=[3*t*t+3*t-1,3*t*t-1]
    ideal=sp.groebner(polynomials,t)
    assert list(ideal)==[1]
    return {'case':'Z3,k=1,chi=1,c=omega*exp(-pi*i/6)',
            'polynomials':[str(p) for p in polynomials],
            'groebner_basis':[str(p) for p in ideal],
            'scope':'Only this discrete rotation branch. The root-0 positive branch exists.'}


def z6_four_distinct_characters():
    """Exact contradiction for chi = (1,5,2,4), k=4, for all C,epsilon.

    Index charges are exponents modulo 6; index involution is (0 1)(2 3).
    The four norm-orbits have representatives 0000,0033,0123,2222.
    Four diagonal p4 equations alone suffice after using their norm equality.
    """
    br=from_blocks(6,[(1,0,2),(2,0,2)])
    A,delta,orbits=norm_system(br)
    assert [o[0] for o in orbits]==[(0,0,0,0),(0,0,3,3),(0,1,2,3),(2,2,2,2)]
    assert A[[2,3,1,0]].tolist()==[[0,0,2,0],[0,2,2,0],[1,1,0,0],[2,0,2,0]]
    a,b,c,t=sp.symbols('a b c t')
    equations=[2*c-1,2*b+2*c-1,a+b-1,2*a+2*c-1+t]
    dimension=6*t*t+24*t-1
    h=sp.expand(equations[3]-2*equations[2]+equations[1]-2*equations[0])
    assert h==t+2
    assert sp.expand(6*h*h-dimension)==25
    ideal=sp.groebner(equations+[dimension],a,b,c,t)
    assert list(ideal)==[1]
    # Orthogonal projection of all 32 integrated diagonal Gram equations
    # yields a certified lower bound for the *unscaled* numerical objective.
    AA=sp.Matrix(A)
    projection=sp.eye(32)-AA*(AA.T*AA).inv()*AA.T
    rhs=sp.ones(32,1)-t*sp.Matrix(delta)
    mismatch=projection*rhs
    R2=sp.factor((mismatch.T*mismatch)[0]/6)
    assert R2==sp.Rational(2,15)*(t+2)**2
    assert sp.rem(R2,dimension,t)==sp.Rational(5,9)
    return {'group':'Z/6','k':4,'character_exponents':[1,5,2,4],
            'norm_orbit_representatives':[list(o[0]) for o in orbits],
            'p4_rows_s_u':[[0,2],[0,3],[0,1],[0,0]],
            'equations':[str(e) for e in equations],
            'dimension_equation':str(dimension),
            'eliminated_identity':'t+2=0, where t=1/d',
            'unit_ideal_certificate':'1=(6*h^2-(6*t^2+24*t-1))/25, h=f4-2*f3+f2-2*f1=t+2',
            'groebner_basis':['1'],
            'certified_residual_bound':'R^2 >= ||P*(1-t*delta)||^2/6 = 2*(t+2)^2/15 = 5/9; hence R >= sqrt(5)/3',
            'residual_definition':'R^2=||p4||_F^2+||p5||_F^2, with unscaled equation entries',
            'scope':'All rotation phases, quadratic refinements, bicharacters and epsilon signs with this character spectrum and conjugate pairing. C* derivation; no general spherical normal form assumed.'}


def main():
    result={'rank_two_full_spherical':rank_two(),
            'z3_scalar_exact':z3_scalar(),
            'wrong_rotation_branch_exact':wrong_rotation_branch(),
            'z6_k4_character_branch_exact':z6_four_distinct_characters()}
    Path('results/exact.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2),flush=True)


if __name__=='__main__':
    main()
