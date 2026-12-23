"""Finite static B363 diagonal-drive replacement in units U=1."""
import limits
from itertools import product
from sympy import Matrix, Rational as R, eye, diag, I, symbols, factor, zeros
p=R(1,8); t=R(1,20); m=Matrix([1,1]); H=diag(1,2)
def sat(z):
    return 1/(1+z)+2/(3+z)+1/(5+z),1/(1+z)-2/(3+z)+1/(5+z)
def beta(z):return 2*p**2*sat(z)[0]
def first(z):return p*sat(z)[1]
assert beta(R(0))==R(7,120) and first(R(0))==R(1,15)
assert factor(beta(R(0))*R(3,2)/(1-beta(R(0))*R(3,2)))==R(7,73)
z=symbols('z')
print('h(z)/r',factor(first(z)),'beta(z)',factor(beta(z)))
# Direct resolvent on 10 occupied levels in physical branch order.
S=list(product((1,-1),repeat=2))
def direct(bits,c,shift):
    K=diag(*([1,2] if c==1 else [2,1]),*[
        1+2*(int(bits[2*j]!=a)+int(bits[2*j+1]!=b)) for j in range(2) for a,b in S])
    for i in range(2):
        for j in range(2,10):
            K[i,j]=K[j,i]=-p
    return K+eye(10)*shift
def estimate(z):
    R0=(H+eye(2)*z-beta(z)*m*m.T).inv()
    gapA=4*(R0[0,0]-R0[1,1])
    gapB=4*first(z)**2*(m.T*R0*m)[0]
    print('z, star loss, flux loss divided by t^2',z,gapA,gapB)
    return min(gapA,gapB)
# Check scalar Schur identities for all branch permutations and port signs.
# The noncommuting physical columns are checked separately by p22_columns.py.
upper=R(4,15); delta=R(3,4)
assert beta(-delta)*(1/(1-delta)+1/(2-delta))<1
for shift in (R(0),upper):
    reduced=(H+eye(2)*shift-beta(shift)*m*m.T).inv()
    for bits in product((1,-1),repeat=4):
        r,s=bits[0]*bits[1],bits[2]*bits[3]
        for c in (1,-1):
            K=direct(bits,c,shift)
            L=K.inv()
            for P,Q in product((1,-1),repeat=2):
                v=Matrix([P+Q,P-Q]+[I*i*j for i,j in S]*2)
                u=Matrix([P+c*Q,P-c*Q])+I*first(shift)*(r+s)*m
                actual=(v.H*L*v)[0].expand()
                wanted=2*sat(shift)[0]+(u.H*reduced*u)[0].expand()
                assert actual==wanted
    print('checked 128 branch permutations and port sign choices')
    loss=estimate(shift)
# Walsh basis at positive signs, sorted doublet. All off-diagonals in the occupied
# Hamiltonian are nonpositive. The actual optical quadrature stays on the source.
F=Matrix([[1,u,v,u*v] for u,v in S])/2
W=diag(eye(2),F,F)
K=W.T*direct((1,)*4,1,0)*W
print('Walsh form',K)
assert W*W.T==eye(10)
assert all(K[i,j]<=0 for i in range(10) for j in range(10) if i!=j)
assert K[0,2]==K[1,6]==-2*p and K[2,3]==K[3,5]==-1
assert W.T*Matrix([0,0]+[i*j for i,j in S]*2)==Matrix([0,0,0,0,0,2,0,0,0,2])
assert (K-eye(10)*delta).is_positive_definite
# Individual density selectors require BOTH directions that were absent in B361.
reads=[(-1,0,'p'),(1,0,'q'),(0,1,'p'),(-1,1,'q')]
flips=[(-1,0,'p'),(1,0,'q'),(0,-1,'q'),(1,-1,'p')]
d={(a-i,b-j) for a,b,h in reads for i,j,k in flips if h==k}-{(0,0)}
assert (-1,2) in d and all(x*x+x*y+y*y in (1,3) for x,y in d)
print('additional overlaps to cover',d)
u=Matrix([2,0,0,0,0,2*I,0,0,0,2*I])
def moment(k,z):
    return (u.H*(K-z*eye(10))**(-1-k)*u)[0].expand()*(2 if k==2 else 1)
w=13*t*t
tilt=R(1,40)
b0,b1,b2=(w*moment(j,tilt) for j in range(3))
la,nu=(w*moment(j,0) for j in range(2))
print('shift, occupancy, both continuation ratios',la,nu,b1+b2,b0+b1)
assert la<upper and nu<R(1,4) and max(b1+b2,b0+b1)<R(9,10)
assert R(3,4)*loss>R(1,128)
assert t*t/128==R(1,51200)<tilt
print('12-neighbor bound, strict gap > (t/U)^2 U/128, endpoint U/51200')
