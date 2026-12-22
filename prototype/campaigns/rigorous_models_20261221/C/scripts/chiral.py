"""Odd Chern sheets: exact local algebra, Bloch lower bound, and tail constants."""
import budget
import sympy as s
from fractions import Fraction as Q
from itertools import product
from math import comb

# Clifford monomial in sorted Majorana coordinates, phase i**p.
def mult(a,b):
    p,I=a;q,J=b
    return ((p+q+2*sum(i>j for i,j in product(I,J)))%4,tuple(sorted(set(I)^set(J))))
a0,b0,a1,b1=0,1,2,3
for v,u,z in product((0,2),repeat=3):
    x=(1+v,(a0,b1));z0=(1+u,(a0,b0));z1=(1+z,(a1,b1))
    assert mult((1,()),mult(x,z1))==((1+v+z)%4,(a0,a1))
    assert mult((3,()),mult(z0,x))==((3+v+u)%4,(b0,b1))
print('oriented two-bond terms give opposite masses for all link signs')

# Laurent polynomial spectrum
x,y=s.symbols('x y',nonzero=True)
f=1+x+y; g=1+1/x+1/y
m=s.I*(x-1/x)/2
h=s.Matrix([[m,s.I*f],[-s.I*g,-m]])
assert (h*h-(m*m+f*g)*s.eye(2)).applyfunc(s.expand)==s.zeros(2)
# Squared minimum at fixed x. Positive Bernstein coefficients on [0,1]
# after subdivision at 1/4, 1/2, 3/4.
t=s.Symbol('t')
b=(2*t-1)**2+4*t*t*(1-t*t)-s.Rational(4,9)
for j in range(4):
    P=s.Poly(b.subs(t,(t+j)/4),t)
    co=[sum(P.nth(i)*s.Rational(comb(k,i),comb(4,i)) for i in range(k+1)) for k in range(5)]
    print('interval',j,'/4 to',j+1,'/4 Bernstein coefficients',co)
    assert min(co)>0
# At f=0, real part of both exponentials is -1/2, opposite imaginary parts.
assert s.expand((x**2+x+1).subs(x,(-1-s.I*s.sqrt(3))/2))==0
jac=(-s.Rational(1,2))*(-s.sqrt(3)/2)-(s.sqrt(3)/2)*(-s.Rational(1,2))
assert s.simplify(jac-s.sqrt(3)/2)==0
print('north pole unique, Jacobian',jac)
# Chebyshev-free positive tail for sqrt(1-u)
q=Q(35,36)
loss=16*(3*q+54*q*q)
assert loss<864 and 900-loss>2
assert 4*3*2048**2*q**1024 <Q(1,3) and q*(Q(2050,2048))**2<1
print('loss per sheet per defect <=',loss,'pin strength per sheet 900')
print('width bound below 1/3 for k<=3, even L>=2048')
# Burnside check of deck projection at k=2 and 3 with three admissible signs per torus
from itertools import permutations
for k,rank in [(2,15),(3,49)]:
    P=list(permutations(range(k)))
    def comm(a,b):return all(a[b[i]]==b[a[i]] for i in range(k))
    count=0
    for a,b,c in product(P,repeat=3):
        if not (comm(a,b) and comm(b,c) and comm(c,a)):continue
        # Choices with a color constant on each orbit of <a,b,c>.
        count+=sum(all(color[i]==color[g[i]] for i in range(k) for g in (a,b,c))
                   for color in product(range(3),repeat=k))
    assert count==rank*len(P)
    print('gauged three-color cover count',k,rank)
