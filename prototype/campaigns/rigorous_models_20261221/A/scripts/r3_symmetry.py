"""Local arithmetic, dephasing, pentagon and the ground-slice obstruction."""
import measure
measure.begin()
from r3_terms import *
from r3_a23 import symbol,valid,F,x,y,d,D
from flint import fmpq
# Exact ratio in theta sector, no reference to gate compilation.
for a in ((0,)*6,(1,1,0,0,0,0)):
    ws=[w for w in product((0,1),repeat=6) if valid(a,w)]
    v=[poly(z) for z in ([1,d] if not a[0] else [1,1,T*d])]
    assert len(v)==len(ws)
    for i,b in enumerate(ws):
        for j,c in enumerate(ws):
            val=d
            for k in range(6):val=val*symbol(1,b[k-1],a[k],c[k],c[k-1],b[k])%mod
            assert (val+int(b==c)-v[i]*v[j])%mod==0
    print('exterior',a,'ring rows',ws,'scaled rank-one vector',list(map(str,v)))
assert (T*T*d-1)%mod==0 and ((T*d)**2-d)%mod==0
# Fusion of 4 tau to tau, short and long pentagon in the channel basis.
# long ((ab)c)d -> (a(bc))d -> a((bc)d) -> a(b(cd))
# short ((ab)c)d -> (ab)(cd) -> a(b(cd)).
import sympy as sp
u,v=sp.symbols('u v')
def good(a,b,c):return a+b+c!=1
def f(a,b,c,h,x,y):
    if not (good(a,b,x) and good(x,c,h) and good(b,c,y) and good(a,y,h)):return 0
    if a*b*c*h==0:return 1
    return ((u,v),(v,-u))[x][y]
for e,g,k,h in product(range(2),repeat=4):
    if not (good(e,1,g) and good(g,1,1) and good(1,k,h) and good(1,h,1)):continue
    short=f(e,1,1,1,g,k)*f(1,1,k,1,e,h)
    long=sum(f(1,1,1,g,e,b)*f(1,b,1,1,g,h)*f(1,1,1,h,b,k) for b in (0,1))
    delta=sp.expand(short-long)
    print('pentagon',e,g,k,h,sp.factor(delta))
    assert sp.rem(delta.subs({u:v*v}),v**4+v**2-1,v)==0
# q rational. Algebraic identities hold symbolically, including the unit endpoint.
q=sp.symbols('q')
a=(1-q*q)/(1+q*q)
b=2*q/(1+q*q)
assert sp.cancel(a*a+b*b)==1
assert sp.cancel(1+1/(a*a)-2-(b/a)**2)==0
assert sp.cancel((1+sp.I)*(1-sp.I)/4)==sp.Rational(1,2)
# exact dyadic examples of the *recipe*. No membership threshold inferred.
for n in (4,8,16,32,64):
    k=0
    for j in range(n-1,-1,-1):
        r=fmpq(k+2**j,2**n)
        if r**4+4*r*r<1:k+=2**j
    r=fmpq(k,2**n)
    assert r**4+4*r*r<1 and (r+fmpq(1,2**n))**4+4*(r+fmpq(1,2**n))**2>1
    print('rational chart example',n,r)
