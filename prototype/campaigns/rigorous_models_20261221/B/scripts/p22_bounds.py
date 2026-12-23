"""Rational inequalities for scalar comparison and physical gap. J=1."""
import limits
from sympy import Matrix, Rational as R, eye, zeros, symbols, factor
from pathlib import Path
z=symbols('z')
# W has two dimer squares. Label a half by (l, c) with l=0 outer,1 inner
# and c=0 empty,1 excited, order uses l+2*c. Bridge connects 1 on each.
def square(D,delta):
    A=Matrix([[D,-1,-1,0],[-1,D,0,-1],[-1,0,D+delta,-1],[0,-1,-1,D+delta]])
    # choose reflection-symmetric and -antisymmetric sectors
    B=zeros(4);B[1,1]=1
    return A-B,A+B,2
def electric(D):
    return Matrix([[D,-2],[-2,D]]),Matrix([[D]]),0
def moment(T,k,m=0):
    L,Rt,i=T
    return 2*((L-m*eye(L.rows))**(-1-k))[i,i] * (2 if k==2 else 1)
def cond(T,shift=0):
    L,Rt,i=T
    return ((L+shift*eye(L.rows)).inv()[i,i]-(Rt+shift*eye(Rt.rows)).inv()[i,i])/2
D=3
W=square(D,1)
G=electric(D)
for lab,T in zip('WG',(W,G)):
    print(lab,'LDL pivots for S-1/2 (even, odd)')
    for L in T[:2]:print((L-eye(L.rows)/2).LDLdecomposition(hermitian=False)[1].diagonal())
    print('endpoint norms', [moment(T,k) for k in range(3)])
    print('second return even',factor(moment(T,0)),'conductance',factor(cond(T)),'shifted',factor(cond(T,z)))
x=R(1,5);m=R(1,40)
def stiff(T):
    for L in T[:2]:
        assert all(k>0 for k in (L-eye(L.rows)/2).LDLdecomposition(hermitian=False)[1].diagonal())
    t=[moment(T,k,m) for k in range(3)]
    assert factor(cond(T,z))== (factor((2*z+7)**2/((z+3)*(z+4)*(z**3+10*z**2+28*z+18)*(z**3+11*z**2+36*z+34))) if T==W else factor(2/((z+1)*(z+3)*(z+5))))
    return Matrix([moment(T,0),moment(T,1),t[1]+t[2],t[0]+t[1]])*x**2
w,g=map(stiff,(W,G))
for T,env in ((W,5*w+4*g),(G,4*w+g),(G,4*w+5*g)):
    print('shift, union bound, two continuation ratios',list(env))
    print('lower conductance divided by x^2',cond(T,env[0]))
    assert max(env[2:])<R(9,10) and env[1]<R(7,20)
    assert env[0] <= (R(1073,3375) if T==W else R(46,135))
    assert cond(T,env[0])>R(1,320)
p=1-(8*w+6*g)[1]
print('two adjacent squares available with probability at least',p)
assert p>R(13,20)
eps=x**2/(512*m)
assert eps<R(1,300) and R(13,20)*(1-eps)>R(4,5)**2 and R(74,100)**2>R(1,2)
assert R(1,320)*R(5,4)*R(1,2)==R(1,512)
print('gap > x^2/512, endpoint',x*x/512)
