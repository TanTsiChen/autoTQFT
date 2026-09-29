import sympy as sp, itertools, mpmath as mp
mp.mp.dps=40
# 1. rank-one extension slack identity with M(S) != N_XX^X : K=Rep(S3), N_XX^X=1
# basis 0=1,1=s,2=Z,3=X
N={}
def setp(a,b,res):
    for c in range(4): N[(a,b,c)]=res.get(c,0)
setp(0,0,{0:1});setp(0,1,{1:1});setp(0,2,{2:1});setp(0,3,{3:1})
for a in range(4):
    for c in range(4): N[(a,0,c)]=N[(0,a,c)]
setp(1,1,{0:1});setp(1,2,{2:1});setp(2,1,{2:1});setp(1,3,{3:1});setp(3,1,{3:1})
setp(2,2,{0:1,1:1,2:1});setp(2,3,{3:2});setp(3,2,{3:2});setp(3,3,{0:1,1:1,2:2,3:1})
dual=[0,1,2,3]
ok=True
for a,b,c,e in itertools.product(range(4),repeat=4):
    lhs=sum(N[(a,b,x)]*N[(x,c,e)] for x in range(4)); rhs=sum(N[(b,c,x)]*N[(a,x,e)] for x in range(4))
    if lhs!=rhs: ok=False
for a,b,c in itertools.product(range(4),repeat=3):
    if not (N[(a,b,c)]==N[(dual[a],c,b)]==N[(c,dual[b],a)]): ok=False
print('assoc+reciprocity',ok)
d=sp.Integer(3); dims=[1,1,2,3]
assert all(sp.simplify(dims[a]*dims[b]-sum(N[(a,b,c)]*dims[c] for c in range(4)))==0 for a in range(4) for b in range(4))
D=sum(x**2 for x in dims); r=4; MS=max(N.values())
print('M(S)=',MS,'slack true =',D-r+2-MS**2-MS)
k=6;rK=3;M=1
print('formula (3k-rK+1-M)-(k/d)^2 =',(3*k-rK+1-M)-(sp.Rational(k)/d)**2)
# 2. R(C7,14) slack
n,m=7,14
dd=(m+sp.sqrt(m*m+4*n))/2
s=sp.nsimplify(sp.expand(2*n+1-m-(n/dd)**2)); print('R(C7,14) slack',sp.radsimp(s),sp.N(s))
# Schopieray Ex 4.6: x=squarefree part of 7*mm^2+1, k=2mm
def sqf(v):
    f=sp.factorint(v); return sp.prod([p for p,e in f.items() if e%2])
bound=8*sp.sqrt(2)/3
for mm in range(1,8):
    x=sqf(7*mm*mm+1); print('k=',2*mm,'x=',x,'phi(x)/sqrt x=',sp.N(sp.totient(x)/sp.sqrt(x)),'<=bound',bool(sp.totient(x)/sp.sqrt(x)<=bound))
