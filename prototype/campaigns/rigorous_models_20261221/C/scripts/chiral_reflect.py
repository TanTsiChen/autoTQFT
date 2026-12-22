"""No bare flux term. Algebra for mirrored slabs and all rational estimates."""
import budget
from itertools import product
from fractions import Fraction as Q
from flint import fmpq_mat,fmpq
import sympy as s
def mul(a,b):
    p,I=a;q,J=b
    return ((p+q+2*sum(i>j for i,j in product(I,J)))%4,tuple(sorted(set(I)^set(J))))
for x,y in product((0,2),repeat=2):
    # common B, in order x,y. Common A, in order y,x.
    assert mul((1,()),mul((1+x,(0,2)),(1+y,(1,2))))==((1+x+y)%4,(0,1))
    assert mul((3,()),mul((1+y,(0,1)),(1+x,(0,2))))==((3+x+y)%4,(1,2))
print('diagonal chiralities and phases OK')
def eye(n):
    I=fmpq_mat(n,n)
    for i in range(n):I[i,i]=1
    return I
def sub(m,ix,iy):return fmpq_mat([[m[i,j] for j in iy] for i in ix])
def diag(A,B):
    h=A.nrows();n=h+B.nrows()
    out=fmpq_mat(n,n)
    for r,b in [(0,A),(h,B)]:
        for i,j in product(range(b.nrows()),repeat=2):out[r+i,r+j]=b[i,j]
    return out
def strip(X,Y):
    t=fmpq(1,2);P=X*Y.transpose();Q=Y.transpose()*X
    K=diag(t*(P-P.transpose()),-t*(Q-Q.transpose()))
    n=X.nrows()
    for i,j in product(range(n),repeat=2):
        K[i,n+j]=(X+Y)[i,j];K[n+j,i]=-K[i,n+j]
    return K
def swap(K):
    n=K.nrows()//2
    ix=list(range(n,2*n))+list(range(n))
    return sub(K,ix,ix)
L=4;k=2;n=L*k
# A block is two oriented transports on a ring. Each row action for x goes to
# column j+1, each y to j. A change can produce both signed and branch fluxes.
def wires(shift,flip,sign):
    W=fmpq_mat(n,n)
    for i in range(n):
        j=(i+shift*k)%n
        W[i,j^int(flip and i<2)]=-1 if sign and i==1 else 1
    return W
for a,b,c,d in product((0,1),repeat=4):
    X=wires(1,a,b);Y=wires(0,c,d)
    assert swap(strip(Y.transpose(),X.transpose()))==-strip(X,Y)
    assert strip(X,Y)==-strip(X,Y).transpose()
print('strip reflection with reversed orientation, all 16 matrix choices')
def openchain(seed):
    K=fmpq_mat(2*L*n,2*L*n)
    for j in range(L):
        U=strip(wires(1,j==0 and seed==0,j==2),wires(0,j==1,j==0 and seed==1))
        for l,r in product(range(2*n),repeat=2):K[2*n*j+l,2*n*j+r]=U[l,r]
        if j:
            for i in range(n):
                K[2*n*j+i,2*n*j+i-n]=1;K[2*n*j+i-n,2*n*j+i]=-1
    return K
def seam(A,B,w):
    m=A.nrows()
    def sew(A,B):
        K=diag(A,B)
        for i in range(m):
            if i<n or i>=m-n:
                z=1 if i<n else -1
                K[i,m+i]=z;K[m+i,i]=-z
        return (w*eye(2*m)-K).det()
    # Half 2 is in reflected coordinates, so its boundary type is opposite.
    boundary=list(range(n))+list(range(m-n,m))
    D=diag(eye(n),-eye(n))
    T=w*eye(m)-A;S=w*eye(m)-B
    X=sub(T.inv(),boundary,boundary);Y=D*sub(S.inv(),boundary,boundary)*D
    Z=sew(A,B)
    # To get -A on reflection in the original (real skew) convention
    # invert the sign on one full seam. Conjugating B does that in sew().
    J=eye(m)
    for i in range(n):J[i,i]=-1
    zl=sew(A,-J*A*J);zr=sew(-J*B*J,B)
    assert Z==T.det()*S.det()*(eye(2*n)+X*Y).det()
    assert zl==T.det()**2*(eye(2*n)+X*X.transpose()).det()
    assert zr==S.det()**2*(eye(2*n)+Y*Y.transpose()).det()
    assert Z**2<zl*zr
    diff=Y-X.transpose()
    R=(eye(2*n)+Y.transpose()*Y).inv()*diff.transpose()*(eye(2*n)+X.transpose()*X).inv()*diff
    assert (eye(2*n)-R).det()==Z**2/(zl*zr)
    P=sub(diff,range(n),range(n))
    P=(P-P.transpose())/2
    assert sum(z*z for z in P.entries())>=2*(fmpq(3,8)/(w*w+12))**2
    print('sewn chiral strip, real skew gauge, strict determinant, w =',w)
for w in (10,15):seam(openchain(0),-openchain(1),fmpq(w))
x,y=s.symbols('x y',nonzero=True)
m=s.I*(x/y-y/x)/2
H=s.Matrix([[m,s.I*(1+x+y)],[-s.I*(1+1/x+1/y),-m]])
assert (H**2-(m*m+(1+x+y)*(1+1/x+1/y))*s.eye(2)).applyfunc(s.expand)==s.zeros(2)
# north at x=e^(2pi i/3), y=conj x. Degree -1 in this orientation.
z=(-1+s.I*s.sqrt(3))/2
assert s.simplify(m.subs({x:z,y:1/z})-s.sqrt(3)/2)==0
assert s.simplify(1+z+1/z)==0
v=s.Symbol('v')
assert s.expand(16*(4*(v/4)**3-3*v/4)-(v**3-12*v))==0
assert (Q(3,8)+Q(32,100))**2<Q(1,2)
cost=Q(3,8)**2*Q(25,28)**2*Q(100,101)**2*Q(7,22)/3000
assert cost>Q(1,10**5)
print('cost exceeds',int(10**9*cost),'x 10^-9')
for k in (2,3):
    L=3072
    assert 4*k*(2*L**2)*Q(35,36)**(L//2)<Q(1,4*10**5)
    assert Q(35,36)*Q(L+2,L)**2<=1
    print('tilted periods, L >=',L,'sheets',k,'width < 1/400000, gap >= 1/200000')
