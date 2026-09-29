import sympy as sp
d,m,s,T,M,n,k,ka,kk=sp.symbols('d m s T M n k kappa kk',positive=True)
# TG identity with s = d^2 - m d - 1
E=m*d+s+T
sl1=E-(m-1)*(m+2)
sl2=2*s+T+3-m-(d-m)**2
print(sp.simplify((sl1-sl2).subs(s,d**2-m*d-1)))
# LK slack
dd=(M+sp.sqrt(M**2+4*ka))/2
f=(3*ka-kk+1-M)-ka**2/dd**2
Eexact=(dd**2-1)+(ka-kk)
print(sp.simplify(Eexact-(M-1)*(M+2)-f))
# Z3+6
d6=(6+sp.sqrt(48))/2
print(sp.nsimplify(sp.radsimp(1-9/d6**2)))
# operator polynomial at k=0 vs BI
def bi(mm,nn):
    dx=(mm+sp.sqrt(mm**2+4*nn))/2
    MM=max(mm,1)
    return sp.simplify(nn+mm*dx+1-(MM**2+MM))>=0
def poly(kv,nv): return 4*kv**2*nv**3*(kv-2) <= 8*kv*nv**2+8*kv*nv-4*nv**2-8*nv-4
for nv in range(1,6):
    print(nv,[(kv,bool(bi(kv*nv,nv)),poly(kv,nv)) for kv in range(0,5)])
# window polynomial
t=sp.symbols('t')
print(sp.expand((3+t)**3-2*(3+t)**2-4*(3+t)+4))
