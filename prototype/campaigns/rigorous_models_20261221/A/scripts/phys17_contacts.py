"""Contact classification checks and symmetry in bare level conventions."""
import measure
measure.begin()
from itertools import product
from pathlib import Path
import sympy as sp
from sympy import Matrix, I, sqrt, Rational as Q
import json
w=(-1+I*sqrt(3))/2
def root(e):return (1,w,w.conjugate())[e%3]
def zero(M):
    assert M.applyfunc(sp.expand)==sp.zeros(*M.shape),M

# A463 in the original orbital bases
for d in (3,4):
    E=sp.eye(d)
    X=E[:,list(range(1,d))+[0]]
    Z=sp.diag(*(root(j) if d==3 else I**j for j in range(d)))
    for U in (X,Z):
        for s in (-1,1):
            # rows are the two virtual levels, columns the two ends.
            a=U.row_join(((1+s)//2)*E)
            b=U.H.row_join(((1-s)//2)*E)
            F=a.col_join(b)
            H=(2*E).row_join(U.H if s==1 else U).col_join((U if s==1 else U.H).row_join(E))
            zero(F.H*F-H)
print('A463 two intermediate modes: exact Gram blocks 2 I, U^(-s), U^s, I for both axes, q=3,4')

def R(k):return -1 if k%3==2 else 1
def T(k):return -1 if k%3==1 else 1
def f(k,s):return 1+s+2*root(R(k))
def g(k,s):return 1+s+2*root(-T(k))
j,z=sp.symbols('J z',real=True)
A,B=sp.symbols('A B',real=True)
records=[]
for s,k in product((1,-1),range(3)):
    a,b=f(k,s),g(k,s)
    assert sp.expand(a-s-I*sqrt(3)*R(k))==0
    assert sp.expand(b-s+I*sqrt(3)*T(k))==0
    assert sp.expand(a*b-4*root(k*s))==0
    D=Matrix([[-a.conjugate()],[-b]])*j
    zero(D*D.H-4*j**2*Matrix([[1,root(-k*s)],[root(k*s),1]]))
    H=Matrix([[z,-j*a.conjugate(),0],[-j*a,z,-j*b.conjugate()],[0,-j*b,z]])
    assert sp.expand(H.det()-z*(z*z-8*j*j))==0
    assert sp.expand(H.cofactor(0,2)-4*j**2*root(k*s))==0
    assert sp.expand(H.cofactor(0,0)-(z*z-4*j*j))==0
    d=(1,root(-s*(R(k+1)-R(k))),root(s))
    assert sp.expand(d[1]*a-f(k+1,s))==0
    assert sp.expand(d[2]*b-g(k+1,s)*d[1])==0
    records.append(dict(sign=s,k=k,R=R(k),Rprime=T(k),f=str(a),g=str(b),through=(k*s)%3))
    assert sp.expand(a*g(-k,s)-4)==0
for s in (1,-1):
    assert sp.expand(sp.prod(root(-s*(R(k+1)-R(k))) for k in range(3))-1)==0
# Solve for both real quadrature strengths without inserting the ratio.
expr=sp.expand((A-I*B)-root(2)*(A+I*B))
assert sp.solve([sp.re(expr),sp.im(expr)],B)=={B:sqrt(3)*A}
print('A465 all 6 bare inputs, terminal Schur and resolvent, C3, forced B=sqrt(3) A')
print('A466 coincident labels: through = 4 I')
# The difference of a direct additive leg vanishes on the mixed contrast.
assert sp.expand(root(1)-root(-1)-root(0)+root(0))==I*sqrt(3)
# A460 wrong real collinear replacement, input R=+1
assert [(s+1)**2 for s in (1,-1)]==[4,0]
# Check the full physical orbital axes, including X in the original basis.
E=sp.eye(3)
X=E[:,[1,2,0]]
Z=sp.diag(1,w,w.conjugate())
zero(Z*X-w*X*Z)
quartet=list(product((1,-1),repeat=2))
sign_axes=[sp.diag(*signs) for signs in zip(*[(x,y,x*y) for x,y in quartet])]
kron=sp.kronecker_product
E4=sp.eye(4)
def quadrature(i,j,e):
    return root(e)*E4[:,i]*E4[j,:]+root(-e)*E4[:,j]*E4[i,:]
for U,S in zip([Z,Z.H,X.H],sign_axes):
    projs=[sum((root(-l*k)*U**l for l in range(3)),sp.zeros(3))/3 for k in range(3)]
    r=E-2*projs[2]; t=E-2*projs[1]
    zero(r*r-E);zero(t*t-E)
    for s in (1,-1):
        a=s*E+I*sqrt(3)*r;b=s*E-I*sqrt(3)*t
        zero(a.H*a-4*E);zero(b.H*b-4*E);zero(b*a-4*(U if s==1 else U.H))
    # Reassemble the *Hermitian pair forces* on marker, S and T. No branch
    # restriction of S in this calculation. Keep the reference state as well.
    P=(E4+S)/2
    H=sp.zeros(48)
    for i,j,D in ((2,1,r),(3,2,-t)):
        H+=2*kron(quadrature(i,j,0),P,E)
        for e in (1,-1):
            H+=2*kron(quadrature(i,j,e),E4,(E+e*D)/2)
    H=H.applyfunc(sp.expand)
    zero(H-H.H)
    zero(H[:12,:])
    fwd=H[24:36,12:24]
    onward=H[36:48,24:36]
    zero(fwd.H*fwd-4*sp.eye(12))
    zero(onward*onward.H-4*sp.eye(12))
    zero(onward*fwd-4*(kron(P,U)+kron(E4-P,U.H)))
print('Three 48-dimensional Hermitian force checks including the parity axis and vacuum')
# Obstruction equality conditions
v=sp.symbols('v',real=True)
assert sp.solve((1-v)/(1+v)+Q(1,2),v)==[3]
for q in range(3,33):
    assert len({min(k,q-k) for k in range(q)})==q//2+1
print('Physical orbital matrices Z, Z adjoint, X adjoint passed, collinearity and equality tests passed')
Path('results/phys17_contact.json').write_text(json.dumps(records,indent=2)+'\n')
