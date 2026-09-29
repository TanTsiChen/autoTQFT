import mpmath as mp, itertools, sympy as sp
mp.mp.dps=30
def su3(k):
    wts=[(a,b) for a in range(k+1) for b in range(k+1-a)]
    def vec(a,b):
        return [ (2*(a+1)+(b+1))/mp.mpf(3), (-(a+1)+(b+1))/mp.mpf(3), (-(a+1)-2*(b+1))/mp.mpf(3)]
    perms=list(itertools.permutations(range(3)))
    def sgn(p): 
        s=1
        for i in range(3):
            for j in range(i+1,3):
                if p[i]>p[j]: s=-s
        return s
    n=len(wts); S=mp.matrix(n,n)
    for i,l in enumerate(wts):
        vl=vec(*l)
        for j,mu in enumerate(wts):
            vm=vec(*mu)
            S[i,j]=sum(sgn(p)*mp.exp(-2j*mp.pi*sum(vl[p[t]]*vm[t] for t in range(3))/(k+3)) for p in perms)
    # normalize: S S^dag = c I
    c=mp.sqrt(sum(abs(S[0,j])**2 for j in range(n)))
    S=S/c
    if mp.re(S[0,0])<0: S=-S
    i0=wts.index((0,0))
    def N(a,b,cc):
        ia,ib,ic=wts.index(a),wts.index(b),wts.index(cc)
        v=sum(S[ia,j]*S[ib,j]*mp.conj(S[ic,j])/S[i0,j] for j in range(n))
        return v
    dims=[mp.re(S[i,i0]/S[i0,i0]) for i in range(n)]
    D=sum(x**2 for x in dims)
    return wts,N,dims,D
for k in [3,5]:
    wts,N,dims,D=su3(k)
    M=0; arg=None
    Ntab={}
    for a in wts:
        for b in wts:
            for c in wts:
                v=N(a,b,c); iv=int(mp.nint(mp.re(v)))
                assert abs(v-iv)<1e-10
                Ntab[(a,b,c)]=iv
                if iv>M: M=iv; arg=(a,b,c)
    r=len(wts)
    print('SU(3)_%d r=%d M=%d at %s D=%s slack=%s'%(k,r,M,arg,mp.nstr(D,20),mp.nstr(D-r+2-M*M-M,20)))
    # PSU: triality zero (a-b)%3==0 , k not div by 3
    if k%3:
        pw=[w for w in wts if (w[0]-w[1])%3==0]
        Mp=max(Ntab[(a,b,c)] for a in pw for b in pw for c in pw)
        Dp=sum(dims[wts.index(w)]**2 for w in pw)
        print('  PSU r=%d M=%d D=%s slack=%s'%(len(pw),Mp,mp.nstr(Dp,20),mp.nstr(Dp-len(pw)+2-Mp*Mp-Mp,20)))
    if k==7:
        print('  N_(2,2)(2,2)^(2,2)=',Ntab[((2,2),(2,2),(2,2))])
        inv=[w for w in wts if abs(dims[wts.index(w)]-1)<1e-12]; print('  invertibles',inv)
x=sp.symbols('x')
for poly,val in [(x**3-69*x**2-1500*x-5993,None),(x**3-15*x**2-268*x-811,None),(x**3-615*x**2-11706*x-33337,None)]:
    print(poly, [sp.N(rt,20) for rt in sp.real_roots(poly)])
