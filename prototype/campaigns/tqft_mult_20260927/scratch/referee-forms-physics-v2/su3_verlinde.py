# Independent Verlinde check of SU(3)_k / PSU(3)_k table entries (mpmath 40 digits), plus exact minimal polys.
import mpmath as mp, itertools, sympy as sp
mp.mp.dps = 40
def su3(k):
    W=[(a,b) for a in range(k+1) for b in range(k+1-a)]
    n=k+3
    # weights in orthonormal-ish coordinates: rho-shifted epsilon basis
    def eps(l):
        a,b=l[0]+1,l[1]+1
        return [mp.mpf(2*a+b)/3, mp.mpf(-a+b)/3, mp.mpf(-a-2*b)/3]
    perms=list(itertools.permutations(range(3)))
    def sgn(p):
        s=1
        for i in range(3):
            for j in range(i+1,3):
                if p[i]>p[j]: s=-s
        return s
    r=len(W); S=[[0]*r for _ in range(r)]
    for i,l in enumerate(W):
        el=eps(l)
        for j,m in enumerate(W):
            em=eps(m)
            S[i][j]=sum(sgn(p)*mp.exp(-2j*mp.pi*sum(el[p[t]]*em[t] for t in range(3))/n) for p in perms)
    c=mp.sqrt(sum(abs(S[0][j])**2 for j in range(r)))
    S=[[x/c for x in row] for row in S]
    if mp.re(S[0][0])<0: S=[[-x for x in row] for row in S]
    dims=[mp.re(S[i][0]/S[0][0]) for i in range(r)]
    N={}
    for a in range(r):
        for b in range(r):
            for cc in range(r):
                v=sum(S[a][j]*S[b][j]*mp.conj(S[cc][j])/S[0][j] for j in range(r))
                iv=int(mp.nint(mp.re(v))); assert abs(v-iv)<mp.mpf(10)**-20
                N[(a,b,cc)]=iv
    return W,dims,N
def report(k):
    W,dims,N=su3(k); r=len(W)
    D=sum(x**2 for x in dims)
    M=max(N.values()); arg=[ (W[a],W[b],W[c]) for (a,b,c),v in N.items() if v==M][:3]
    Dform=3*mp.mpf(k+3)**2/(64*mp.sin(mp.pi/(k+3))**4*mp.sin(2*mp.pi/(k+3))**2)
    print(f"SU(3)_{k}: r={r} M={M} at {arg} D={mp.nstr(D,25)} Dformula={mp.nstr(Dform,25)} slack={mp.nstr(D-r+2-M*M-M,20)}")
    ninv=sum(1 for x in dims if abs(x-1)<1e-20)
    if k%3:
        P=[i for i,w in enumerate(W) if (w[0]-w[1])%3==0]
        Dp=sum(dims[i]**2 for i in P); Mp=max(N[(a,b,c)] for a in P for b in P for c in P)
        ninvp=sum(1 for i in P if abs(dims[i]-1)<1e-20)
        print(f"   PSU(3)_{k}: r={len(P)} M={Mp} D={mp.nstr(Dp,25)} slack={mp.nstr(Dp-len(P)+2-Mp*Mp-Mp,20)} #invertibles={ninvp}")
    return W,dims,N
for k in [3,4,5,6,7]:
    W,dims,N=report(k)
    if k==7:
        i=W.index((2,2)); print("  N_{(2,2),(2,2)}^{(2,2)} at k=7:",N[(i,i,i)], " dual of (2,2):",(2,2))
        # simple current action (k-a-b, a)
        print("  current image of (2,2):",(7-4,2))
# exact minimal polynomial checks
x=sp.symbols('x')
for poly,approx in [(x**3-69*x**2-1500*x-5993,87.03),(x**3-15*x**2-268*x-811,26.34),(x**3-615*x**2-11706*x-33337,633.56)]:
    rts=[sp.N(t,20) for t in sp.real_roots(poly)]
    print(poly, "real roots:",rts, "irreducible:", sp.Poly(poly,x).is_irreducible)
print("PSU(3)_7 D claim 250+110sqrt5 =",sp.N(250+110*sp.sqrt(5),25), " slack claim 228+110sqrt5=",sp.N(228+110*sp.sqrt(5),25))
print("SU(3)_5 D claim",sp.N(144+96*sp.sqrt(2),25),"PSU(3)_5",sp.N(48+32*sp.sqrt(2),25))
