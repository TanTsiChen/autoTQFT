"""Independent proof checks for the exact symbol, directed boundary response,
reflection geometry and energy scales. Sympy coefficient arithmetic only."""
import budget
import sympy as s
from fractions import Fraction as Q
from itertools import product
from math import comb
w,a,b,z,x,y,t=s.symbols('w a b z x y t',nonzero=True)
def tri(q):return s.Matrix([[q,-t,t],[t,a,-t],[-t,t,a]])
def D(m):return m.det(method='berkowitz').expand()
def symbol(q,h,r,u):
    m=tri(q);phase=s.diag(h,b*r,b*u)
    return m.row_join(-phase).col_join(s.diag(h,b/r,b/u).row_join(m))
# Five-step chain and the actual boundary diagonal and induced link.
path=w*s.eye(6)
for k in range(5):path[k,k+1]=-1;path[k+1,k]=1
p=path[1:5,1:5];d=1+3*w*w+w**4
assert D(p)==d
L=path.extract([0,5],[1,2,3,4])
att=(L*p.inv()*L.T).applyfunc(s.cancel)
assert (d*att).applyfunc(s.cancel)==s.Matrix([[w*(2+w*w),-1],[1,w*(2+w*w)]]).applyfunc(s.expand)
f0=p.subs(w,0).inv()
assert sum(q*q for q in f0)==6 and L*f0*f0.T*L.T==s.eye(2)*2
assert max(sum(abs(q) for q in line) for line in f0.tolist())<=2
m=symbol(0,1,x,y).subs({a:0,b:1})
assert s.expand(D(m)-(1-3*t*t)**2-t*t*(1-t*t)*(6-x-y-x/y-y/x-1/x-1/y))==0
im=m.subs(t,1).inv().applyfunc(s.cancel)
for row in im.tolist():
    assert sum(abs(term.as_coeff_Mul()[0]) for v in row for term in s.Add.make_args(v.expand()))<=s.Rational(11,2)
assert 2+3*Q(11,2)<19
print('Schur, direct 6-node Chern polynomial and inverse bound checked')
E=a*a+b*b-1
U=(a*a+b*b)**2+2*a*a+1
def base(h):return U*h*h+4*h*a*(a*a+b*b+1)+4*a*a+2*b*b
P=base(w)+U
assert (D(symbol(w,1,x,y).subs(t,1))-P+b*E*(x+1/x+y+1/y)+b*b*w*w*(x/y+y/x)).expand()==0
r=1+w
S=symbol(r,0,z,1).subs(t,1)
A=base(r);B=b*b*(r*r-1)
assert (D(S)-A+B*(z+1/z)).expand()==0
for v,i,j in [(-b*E*(1+z),0,3),(b*E*(1+1/z),3,0)]:
    assert ((-1)**(i+j)*D(S.minor_submatrix(j,i))-v).expand()==0
m0=D(S[1:,1:]);m1=D(S.minor_submatrix(3,3))
assert (m0-m1+2*b*b*(z-1/z)).expand()==0
assert (m0.subs(z,1/z)-m1).expand()==0
print('exact flat and loaded strip determinants, skew diagonal and both cross cofactors')
sub={a:w+w*(2+w*w)/d,b:1/d}
def clear(expr):return s.Poly(s.cancel(expr.subs(sub)*d**4),w,domain=s.ZZ)
q=4*b*E+2*w*w*b*b
for expr in [P-4*q,P-(1+w*w)*q,A-8*B,A-4*b*b,E]:
    assert min(clear(expr).all_coeffs())>=0
def expand_num(expr):return clear(expr).as_expr()
aa=expand_num(A);ll=expand_num(A-2*B)
cross=expand_num(2*b*E)
g=s.Poly(2*d*d*ll**2-4*s.cancel((w+2)*cross**2*aa/w),w,domain=s.ZZ)
v=s.Poly(aa*ll**2,w,domain=s.ZZ)
# Translate to each left endpoint, then form an exact Bernstein lower bound.
bins=[418,350,292,242,200,165,136,111,91,74,61,50]
for i,lo in enumerate(bins):
    f=1000*g-(lo+1)*v
    k=f.degree()
    coeff=[int(f.nth(t))*40**(k-t) for t in range(k+1)]
    shifted=[sum(coeff[j]*comb(j,t)*i**(j-t) for j in range(t,k+1)) for t in range(k+1)]
    for h in range(k+1):
        assert sum(shifted[j]*comb(k-j,h-j) for j in range(h+1))>0
score=sum(i*i for i in bins)*Q(7,22*40*1000**2)
err=8*12*Q(1,4)**11
assert Q(2*4,3)*Q(1,4)**10<Q(1,1000)
assert score>Q(1,230)>Q(1,240)+2*err
assert min(Q(1,81),Q(2,19))>Q(1,230)
print('Bernstein tests, gain >',score,'flat per-vacuum error <=',err,'gap > 1/240')
# Enumerate the two seams on actual odd and even tori. Label sites by n=i+j
# modulo 2L, u=i after reducing n by the (L,L) period, modulo L.
for L0 in [12,13]:
    def val(x,y):
        k,n=divmod(x+y,2*L0)
        return n,(x-k*L0)%L0
    sites={(i,n-i) for i in range(L0) for n in range(2*L0)}
    for c in range(2*L0):
        def reflect(i,j):return c-j,c-i
        fixed={val(i,j) for i,j in sites if val(*reflect(i,j))==val(i,j)}
        assert fixed==set(product([c,(c+L0)%(2*L0)],range(L0)))
        for i,j in sites:
            r,h=reflect(i,j)
            for x0,y0 in [(1,0),(0,1)]:
                cr,dh=reflect(i+x0,j+y0)
                assert (r-cr,h-dh)==(y0,x0)
            # one seam neighbor per diagonal transfer
            if val(i,j) in fixed:assert val(i+1,j-1) in fixed
    print('all reflected seams checked at L',L0)
