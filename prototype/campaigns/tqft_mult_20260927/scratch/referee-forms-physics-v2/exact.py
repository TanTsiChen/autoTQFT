import sympy as sp, itertools
from sympy import sqrt, Rational as Q
n,m,d,k,M=sp.symbols('n m d k M',positive=True)
# NG identity
dd=(m+sqrt(m**2+4*n))/2
print("NG identity:", sp.simplify((n+1+m*dd-m**2-m)-(2*n+1-m-(n/dd)**2)))
print("NG Galois form:", sp.simplify((2*n+1-m-(n/dd)**2)-(3*n+1-m-(n+((m-sqrt(m**2+4*n))/2)**2))))
def sign(e):
    e=sp.nsimplify(sp.expand(e)); 
    s=sp.sign(e)  # sympy exact for quadratic surds
    return s, e
def ng(nn,mm):
    D_=(mm+sqrt(mm**2+4*nn))/2; D=2*nn+mm*D_; r=nn+1; MM=max(mm,1)
    return sp.radsimp(sp.expand(D-r+2-MM**2-MM))
for nn,mm in [(1,2),(1,3),(2,2),(2,4),(2,5),(3,6),(3,7),(4,8),(4,12),(7,42),(7,14),(5,10),(12,12),(3,3),(4,4),(5,5),(7,7)]:
    s=ng(nn,mm); print(f"R(n={nn},m={mm}) slack={s} sign={sp.sign(s)} ~{sp.N(s,8)}")
# exhaustive sign check budget <=> m<=2n
bad=0
for nn in range(1,31):
    for mm in range(1,91):
        s=ng(nn,mm); 
        if (sp.sign(s)>=0)!=(mm<=2*nn): bad+=1
print("exceptions to budget<=>m<=2n (n<=30,m<=90):",bad)
# THM-A (B) literal slack identity with M:=N_XX^X when K has large dims
def ext_ring(Kdims, Kr, MK, Mx):
    kk=sum(x**2 for x in Kdims); e=kk-Kr
    D_=(Mx+sqrt(Mx**2+4*kk))/2
    Mglob=max(Mx, max(Kdims), MK)
    true=sp.radsimp(sp.expand(kk+D_**2-(Kr+1)+2-Mglob**2-Mglob))
    formula=sp.radsimp(sp.expand(e+2*kk+1-Mx-(kk/D_)**2))
    return Mglob,true,formula
print("THM-A(B) literal: K=Rep(S3), N_XX^X=1:",ext_ring([1,1,2],3,1,1))
print("THM-A(B) literal: K=Rep(S4), N_XX^X=2:",ext_ring([1,1,2,3,3],5,1,2))
# Rep(S3)-extension M=15,16
for MM in [15,16]:
    print("Rep(S3)-ext M=",MM, ext_ring([1,1,2],3,1,MM))
# Heisenberg 3^{1+2}
print("Rep(3^{1+2}) slack:", 27-11+2-12)
# SU(2)_k
for kk in [1,2,3,4,6]:
    D=sp.nsimplify(sp.Rational(kk+2,2)/sp.sin(sp.pi/(kk+2))**2)
    print("SU(2)_%d slack"%kk, sp.radsimp(sp.simplify(D-(kk+1))))
# Haagerup
dh=(3+sqrt(13))/2; print("H3 slack", sp.radsimp(sp.expand(3+3*dh**2-6)))
# Yang-Lee and conjugate Z3+6
print("YL:", sp.radsimp(sp.expand(1+((1-sqrt(5))/2)**2-2+2-2)))
print("conj Z3+6:", sp.expand(6+6*(3-2*sqrt(3))-4+2-42))
# E6 formula check
x=sp.symbols('x')
for MM in range(1,8): print("M=",MM,"cubic",MM**3-2*MM**2-4*MM+4, " X-alone bound - need:", sp.N(MM*(MM+sqrt(MM**2+4))/2-(MM**2+MM-2),6))
# m=2n family monotone
vals=[sp.radsimp(ng(nn,2*nn)) for nn in range(1,13)]
print([ (v, round(float(v),5)) for v in vals[:5]])
print("monotone decreasing:", all(sp.N(vals[i]-vals[i+1],30)>0 for i in range(11)), "all>3/4:", all(sp.N(v-Q(3,4),30)>0 for v in vals))
# R(C7,14) vs 12sqrt3-20
s=ng(7,14); print("R(C7,14)", s, sp.N(s), " < 12sqrt3-20?", sp.N(s-(12*sqrt(3)-20))<0)
# Schopieray Ex 4.6 : x = squarefree part of 7k^2+4 ; bound phi(x)/sqrt(x) <= (8/6) sqrt(7+4/k^2) for k=2m
def sqf(N):
    f=sp.factorint(N); out=1
    for p,e in f.items():
        if e%2: out*=p
    return out
ok=[]
for kk in range(2,20001,2):
    xx=sqf(7*kk*kk+4)
    if sp.totient(xx)/sp.sqrt(xx) <= sp.Rational(8,6)*sp.sqrt(7+sp.Rational(4,kk*kk)):
        ok.append((kk,xx))
print("even k<=20000 passing Prop 4.5 bound (with even x allowed):", ok[:20], "count", len(ok))
