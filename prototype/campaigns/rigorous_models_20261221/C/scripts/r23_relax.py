"""The opposite trit branches through a finite detuning, then a fourth level."""
import budget
from sympy import Matrix, Rational as R, symbols, simplify, eye, diag, expand
from itertools import product
from collections import Counter
import json
from pathlib import Path
V=symbols('V',nonnegative=True)
bare=Matrix([[2,-1,-1],[-1,2,0],[-1,0,2+V]])
assert simplify(bare.inv()[1,2]-1/(4+3*V))==0
print('finite-selector cross term',bare.inv()[1,2],'per direction')
# C now has 0, r, o (opposite) and h. 0 to r and o are equally driven.
words=[''.join(i) for i in product('0ae','0cf','0roh')]
def count(i):
    return 3-i.count('0')
words.sort(key=count)
def edges():
    for u in words:
        a,b,c=u
        if a=='0':
            for y in 'ae':yield u,y+b+c,'v'
        if b=='0':yield u,a+'c'+c,'v'
        if c=='0':
            for y in 'ro':yield u,a+b+y,'v'
        if c=='r':yield u,a+b+'h','s'
        if b+c=='f0':yield u,a+'0h','h'
        if a+b=='ac':yield u,'ef'+c,'p'
def block(d,x,w=R(1)):
    mat=diag(*[d*count(i) for i in words])
    for l,r,k in edges():
        a,b=words.index(l),words.index(r)
        z=x if k=='v' else R(1)
        mat[b,a]=-z*(w if k=='p' else 1)
        mat[a,b]=-z/(w if k=='p' else R(1))
    return mat
d=3
x0=R(1,4)
print('edge counts',Counter(k for _,_,k in edges()))
print('occupations',Counter(count(i) for i in words))
ws=block(d,x0)
W,q=ws[1:,1:],-ws[1:,0]
G=Matrix([[d,0,-x0],[0,d,-x0],[-x0,-x0,d]])
v=Matrix([x0,x0,0])
print('min rows',*(min(sum(s.row(i)) for i in range(s.rows)) for s in (W,G)))
def mom(T,v,m):
    M=(T-m*eye(T.rows)).inv()
    h=M*v
    return [(h.T*v)[0],(h.T*h)[0],2*(h.T*M*h)[0]]
def high(z):return int((z*100000).__ceil__())
def low(z):return int((z*100000).__floor__())
w,g=mom(W,q,R(1,40)),mom(G,v,R(1,40))
wu,gu=mom(W,q,0),mom(G,v,0)
print('upper 1e-5, tilted and ordinary',list(map(high,w+g)),list(map(high,wu+gu)))
for i,j,z in [(5,4,10),(4,5,9)]:
    vals=[(i*10*a+j*9*b)/z for a,b in zip(w,g)]
    print('ratios, shift',high(vals[0]+vals[1]),high(vals[1]+vals[2]),high(i*wu[0]+j*gu[0]))
vac=1/(1+wu[1])**8/(1+gu[1])**6
print('empty lower',low(vac))
# Isolated cluster exact fourth order.
t,w=symbols('t w',nonzero=True)
A=block(d,t,w)
l=1+sum(count(i)==1 for i in words)
r=l+sum(count(i)==2 for i in words)
B=A[1:l,1:l].inv()
z=-A[1:l,0]/t
h=B*z
D=A[l:r,l:r]
b=-A[l:r,1:l]*h/t
alpha=(h.T*z)[0]; beta=(h.T*h)[0]
T=expand((b.T*D.inv()*b)[0])
c0=alpha*beta-T.subs(w,1)
print('singles and pairs',words[1:l],list(h),words[l:r],list(b))
print('alpha beta T h4min wrong Q',alpha,beta,T,c0,3*T.coeff(w))
print('vertex',2/R(d),2/R(d*d),4/R(d**3))
bulk=c0+4*alpha*beta+4*(alpha*2/R(d*d)+beta*2/R(d))+16/R(d**3)
print('bulk H2 H4',-alpha-2/R(d),bulk)
# Passive signs on the two ordinary channels. Site h allows only the
# selected orientation by two opposite quadratures, both with strength J/2.
for sign,label in product([1,-1],repeat=2):
    assert R(1,2)*(1+sign*label)==int(label==sign)
m=R(3,4)
s=3+m
m1=ws[1:l,1:l]+m*eye(l-1)
m2=ws[l:r,l:r]+m*eye(r-l)
y=m1.inv()*z
p=m2.inv()*(-ws[l:r,1:l]*y/x0)
Y=dict(zip(words[1:l],y));P=dict(zip(words[l:r],p))
print('used singles',Y,'cluster',*(P[i] for i in ['ac0','ef0','e0h','e0r']))
def series(*xs):return 1/sum(1/c for c in xs)
L=sum(series(Y[i]/x0**2,Y[i]*P['ac0']) for i in ['a00','0c0'])
Rgt=sum(series(Y[i]/x0**2,Y[i]*P['e0r']) for i in ['e00','00r'])
a,f,h,r=[P[i] for i in ['ac0','ef0','e0h','e0r']]
cw=series(L,a*f,f*h,h*r,Rgt)
cg=series(1/(s*x0**2),2/s**3,2/s**3,1/(s*x0**2))
print('conductance',cw,cg,'lower in 1e-7',low(100*cw),low(100*cg))
print('conservative reciprocal', (1/(R(5,4)*R(3,5)*cw)).__ceil__())
assert c0==R(170453,449442) and bulk==R(183372997,22022658)
assert min(sum(W.row(i)) for i in range(W.rows))>=R(1,4)
assert 5*wu[0]+4*gu[0]<m and 4*wu[0]+5*gu[0]<m and vac>R(33,50)
assert cw>R(1,3000) and cg>R(1,60)
assert R(5,4)*R(3,5)*R(1,3000)==R(1,4000)
assert 40*x0**4/4000==R(1,160**2) and R(33,50)*(1-R(1,160**2))>R(81,100)**2
assert (R(81,100)-R(1,160))**2>R(3,5)
assert x0**4/4000==R(1,1024000)
print('endpoint gap > J/1024000')
