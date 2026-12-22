"""Positive power coefficients prove the entire frequency intervals. No sampling."""
import budget
from sympy import symbols,Poly,cancel,expand,factor,Rational as Q
w,h=symbols('w h')
D=1+3*w*w+w**4
a=w+w*(2+w*w)/D
b=1/D
E=cancel(a*a+b*b-1)
print('E',factor(E))
def base(W):
    return W**2*((a*a+b*b)**2+2*a*a+1)+4*W*a*(a*a+b*b+1)+4*a*a+2*b*b
P=cancel(base(w)+(a*a+b*b)**2+2*a*a+1)
N=cancel(4*b*E+2*b*b*w*w)
def pos(expr,d=4):
    f=Poly(cancel(expr*D**d),w)
    print('global',f.all_coeffs()[::-1])
    assert min(f.all_coeffs())>=0
pos(P-2*N)
pos(8*P-(1+w*w)*N)
pos(E,2)
A=cancel(base(1+w))
B=b*b*w*(2+w)
c=cancel(2*b*E/(A-2*B))
print('strip min poly',factor(A-2*B))
# antisymmetric entry of (I-Q)/2, strong directed coefficient >=2b²/A for Q.
# compress bulk correction norm <=2c²(1+2/w) on Q.
def interval_positive(num,x,y):
    coeff=Poly(num,w).all_coeffs()
    import math
    # x <= w <= y via w=(x+y*h)/(1+h)
    n=len(coeff)-1
    terms=[sum(co*sum(Q(math.comb(i,j)*math.comb(n-i,k-j))*x**(i-j)*y**j
                  for j in range(max(0,k+i-n),min(k,i)+1)) for i,co in enumerate(reversed(coeff))) for k in range(n+1)]
    return min(terms)>=0
# Stronger: leading directed coefficient of Q for z has magnitude >=2(2+w)b²/A
# minus denominator tail, avoided by using the antisymmetric part.
for low,high,val in [(0,Q(1,10),Q(1,6)),(Q(1,10),Q(1,5),Q(1,14)),(Q(1,5),Q(3,10),Q(1,32))]:
    poly=cancel((2*b*b/A-4*c*c*(1+2/w)-val)*A*(A-2*B)**2*D**12)
    ok=interval_positive(poly,low,high)
    print(low,high,val,ok)
