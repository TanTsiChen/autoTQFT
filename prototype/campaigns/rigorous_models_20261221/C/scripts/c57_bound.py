"""Exact Bessel inequality for the boundary resolvent and the local winding estimate."""
import budget
from fractions import Fraction as Q
from math import comb
from flint import fmpq_poly as poly
# Use x=3/w. The operator parameter has norm <=sqrt(2)-1<5/12.
r=Q(5,12)
assert (1+r)**2>2
def coeff(j,n):
    if j<n or (j-n)%2:return 0
    return (1<<n)*comb((j+n)//2,n)
x=poly([0,1])
polys=[poly([1]),2*x]
for j in range(2,110):
    polys.append(2*x*polys[-1]-polys[-2])
for j,p in enumerate(polys):
    for n in range(j+1):
        assert p[n]==(-1)**((j-n)//2)*coeff(j,n)
# Normalize the measure to (2/pi) sqrt(1-x^2) dx. Direct products by moments.
def moment(k):
    if k%2:return 0
    return Q(comb(k,k//2),(k//2+1)*(1<<k))
for i in range(13):
    for j in range(13):
        h=polys[i]*polys[j]
        assert sum(int(a)*moment(k) for k,a in enumerate(h.coeffs()))==(i==j)
print('U_j recurrence and coefficients through 109, semicircle orthonormal through 12')
# Tail at j0 and every later term in the matching parity.
N=84
squares={}
for n in range(21):
    j0=N+1+((N+1-n)%2)
    ratio=r**2*Q(j0+n+2,j0-n+2)
    assert ratio< Q(1,3)
    assert coeff(j0+2,n)*r**2==coeff(j0,n)*ratio
    tail=2*coeff(j0,n)*r**j0/(1-ratio)
    assert tail<Q(1,2*3**n)
    squares[n]=sum(coeff(j,n)**2 for j in range(n,N+1))
norm=min(Q(1,4*9**n*s) for n,s in squares.items())
print('order',N,'half-leading tail criterion and Bessel norm > 2^-',norm.denominator.bit_length(),sep=' ')
# For one witness, integral includes x and -x via opposite orientations.
# d w * w^-2 = |dx| / 3.  Factor >=1/4 in (4), then integral >=pi/2 times norm.
# Three labels can mark a block, energy conversion divides by pi.
gamma=norm/72
print('seam energy gain > 2^-',gamma.denominator.bit_length(),sep='')
assert norm>Q(1,2**200) and gamma>Q(1,2**206)
# Truncate the tail of each power by the centered binomial expansion in angle.
for k in range(1,45):
    assert sum((j-k)**2*comb(2*k,j) for j in range(2*k+1))==2**(2*k-1)*k
    T=[poly([1]),x]
    for t in range(2,2*k+1):T.append(2*x*T[-1]-T[-2])
    assert sum((-1)**(j-k if j>=k else k-j)*comb(2*k,j)*T[2*abs(j-k)] for j in range(2*k+1))==4**k*(1-x*x)**k
print('binomial Fourier polynomials, second moments through k=44')
q=1-Q(1,9216)
C=2400*(1+q)/(1-q)**2
assert C<2**39
# per-defect error <= 6*2^39/R, R=floor(L/8), L>=2^260
R=2**257
assert 6*2**39*2**212 < R
assert q**9216<Q(1,2) and R>1000*9216
assert 144*2**(2*261+212)<2**1000
print('L>=2^260, tails smaller than 2^-212 per defect + 2^-212 common')
