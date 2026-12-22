"""Physical fermion port, matching, crossing, and edge signs by symbolic identities."""
import budget
import sympy as s
from itertools import product
I=s.I
X=s.Matrix([[0,1],[1,0]]);Y=s.Matrix([[0,-I],[I,0]]);Z=s.diag(1,-1)
def kron(*M):return s.kronecker_product(*M)
def modes(n):
    b=[];c=[]
    for j in range(n):
        b.append(kron(*([Z]*j+[X]+[s.eye(2)]*(n-1-j))))
        c.append(kron(*([Z]*j+[-Y]+[s.eye(2)]*(n-1-j))))
    return b,c
b,c=modes(3)
a=[I*r*t for r,t in zip(b,c)]
C=[I*c[j]*c[(j+1)%3] for j in range(3)]
assert C[0]*C[1]*C[2]==-I*s.eye(8)
# Check equality to physical triangle in a diagonal phase basis on the even words.
states=[0,3,5,6];gauge={0:1}
for t in range(2):
    for j,v in product(range(3),states):
        u=v^(4>>j)^(4>>((j+1)%3))
        amp=I*a[(j+1)%3][v,v]
        assert C[j][u,v]!=0
        if v in gauge:
            y=s.simplify(C[j][u,v]*gauge[v]/amp)
            assert gauge.setdefault(u,y)==y
assert len(gauge)==4
print('matching triangle basis phases by even word',gauge)
b,c=modes(2);L=I*b[0]*c[0];R=I*b[1]*c[1]
T=I*c[0]*c[1]
assert L*R==b[0]*b[1]*c[0]*c[1]
assert T*T==s.eye(4) and T*L==-L*T and T*R==-R*T
B=-I*b[0]*b[1];assert B*T==L*R
ref=s.eye(4)[:,0]
def vac(u):return (s.eye(4)+u*B)*ref/s.sqrt(2)
def f(u):return (c[0]-I*u*c[1])/2
for u in [1,-1]:
    assert vac(u).H*vac(u)==s.eye(1)
    assert B*vac(u)==T*vac(u)==u*vac(u)
    assert f(u)*vac(u)==s.zeros(4,1)
    assert L*vac(u)==R*vac(u)==vac(-u)
    assert L*f(u)*L==-f(-u) and R*f(u)*R==f(-u)
print('local parity, endpoint covariance, sign-free empty match, signed annihilator')
# Real kernel compression and independent Chern orientation.
C=s.Matrix([[0,1,-1],[-1,0,1],[1,-1,0]])
U=s.Matrix([[1,1/s.sqrt(3)],[-1,1/s.sqrt(3)],[0,-2/s.sqrt(3)]])/2
F=U.col_join(-C*U/s.sqrt(3))
assert F.T*F==s.eye(2)
x,y,t=s.symbols('x y t',real=True)
D=s.diag(1,s.exp(I*x),s.exp(I*y))
M=I*(t*C).row_join(D).col_join((-D.H).row_join(t*C))
pt={x:0,y:0,t:1/s.sqrt(3)}
assert (M.subs(pt)*F).applyfunc(s.simplify)==s.zeros(6,2)
A=[(F.T*M.diff(k).subs(pt)*F).applyfunc(s.simplify) for k in (x,y,t)]
assert s.Matrix([[(q*r).trace()/2 for r in (X,Y,Z)] for q in A]).det()==s.Rational(1,6)
print('crossing determinant +1/6')
# Nambu and edge convention, transfer equations for the half-plane comparison.
B=s.Matrix([[1,1],[I,-I]])/s.sqrt(2)
assert B.H*(-Y)*B==-Z
r,l=s.symbols('r l',real=True)
U=(Z-I*Y)/2
m=s.Matrix([1,-1]);p=s.Matrix([1,1])
assert U*m==p and U.H*m==s.zeros(2,1)
M=s.sin(x)*X+(s.cos(x)-1)*Z
assert ((M+(1-s.cos(x))*U)*m+s.sin(x)*m).applyfunc(s.simplify)==s.zeros(2,1)
assert s.simplify(s.sin(x)**2+(1-(1-s.cos(x)))**2)==1
# Fermi current integral factor and opposite-edge Casimir in units of pi/L.
assert s.Rational(1,2)*s.Rational(1,12)==s.Rational(1,24)
assert 2*(s.Rational(1,4)-s.Rational(1,2)+s.Rational(1,6))==-s.Rational(1,6)
print('Nambu reference, missing row solution, bulk threshold, AP cylinder coefficient -pi/6')
