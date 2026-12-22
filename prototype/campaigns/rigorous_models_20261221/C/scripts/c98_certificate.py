"""Direct integer inequalities for the reflection and torus constants."""
import budget
from flint import fmpz_poly as P
from fractions import Fraction as Q
from math import comb
x=P([0,1]);D=1+3*x*x+x**4
a=x*(D+2+x*x)
b=P([1])
E=a*a+b*b-D*D
assert E==x*x*(x*x+1)*(x*x+3)*D
def base(y):
    U=(a*a+b*b)**2+2*a*a*D*D+D**4
    return (y*y*U+4*y*a*(a*a+b*b+D*D)*D+(4*a*a+2*b*b)*D*D,U)
A,_=base(1+x)
B=x*(2+x)*D*D
L=A-2*B
P0,H=base(x)
P0+=H
N=4*E*D+2*x*x*D*D
def positive(y):
    assert all(q>=0 for q in y.coeffs())
positive(A-8*B);positive(L);positive(A-4*D*D)
positive(P0-4*N);positive(P0-(1+x*x)*N)
print('2B/A <= 1/4; 4 b²/A <= 1; N/P <= 1/4 and 1/(1+w²)')
def bincheck(p,q,den):
    # x=(p+q h)/(den*(1+h)), test H(x)>0 after clearing denominators.
    def ck(H):
        poly=P([]);temp=P([1]);top=P([p,q]);bot=P([den,den])
        for term in H.coeffs()[::-1]:
            poly=top*poly+temp*term
            temp*=bot
        return min(poly.coeffs())>0
    return ck
# alpha >= 2 b²/A - 4(1+2/x) (2 b E/(A-2B))² - two alias errors
U=2*D*D*L**2-16*((x+2)*E**2//x)*D**2*A
V=A*L**2
score=Q(0)
for h in range(12):
    ck=bincheck(h,h+1,40)
    v=max(i for i in range(501) if ck(1000*U-(i+1)*V))
    print('interval',h,h+1,'/40  lower',v,'/1000')
    score+=Q(v,1000)**2/40
print('total integral before pi',score,'after pi >=',score*7/22)
# Aliasing tail for L>=20, offsets |r|>=L-1 require >=L-2 powers.
assert 2*Q(1,4)**18*Q(4,3)<Q(1,1000)
# flat finite-size error <= (3 V /2 L) (1/4)^(L-1)/(1-1/4)
for l in range(12,21):
    print('L',l,'flat error <=',3*l*Q(1,4)**(l-1)*Q(4,3))
assert 2*Q(1,4)**10*Q(4,3)<Q(1,1000)
err=8*12*Q(1,4)**11
assert score*7/22>Q(1,230)>Q(1,240)+2*err
print('L>=12, doubled flat error bound',err,'per vacuum, seam gain >1/230, band gap >1/240')
