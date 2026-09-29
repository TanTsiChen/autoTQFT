import mpmath as mp, itertools, sympy as sp
mp.mp.dps=30
def weights(k): return [(a,b) for a in range(k+1) for b in range(k+1-a)]
def ip(l,m):  # inner product in weight basis of sl3: (w1,w1)=2/3,(w1,w2)=1/3
    return (2*l[0]*m[0]+l[0]*m[1]+l[1]*m[0]+2*l[1]*m[1])/mp.mpf(3)
def weyl(l):
    a,b=l  # orbit of weight with signs; simple reflections s1:(a,b)->(-a,a+b), s2:(a,b)->(a+b,-b)
    s1=lambda x:(-x[0],x[0]+x[1]); s2=lambda x:(x[0]+x[1],-x[1])
    return [(l,1),(s1(l),-1),(s2(l),-1),(s1(s2(l)),1),(s2(s1(l)),1),(s1(s2(s1(l))),-1)]
def S(k):
    W=weights(k); K=k+3
    Sm=mp.matrix(len(W),len(W))
    for i,l in enumerate(W):
        lr=(l[0]+1,l[1]+1)
        for j,mu in enumerate(W):
            mr=(mu[0]+1,mu[1]+1)
            Sm[i,j]=sum(sg*mp.exp(-2j*mp.pi*ip(w,mr)/K) for w,sg in weyl(lr))
    # normalise unitary
    nrm=mp.sqrt(sum(abs(Sm[0,j])**2 for j in range(len(W))))
    return W, Sm/nrm
def fusion(k):
    W,Sm=S(k); n=len(W)
    N={}
    for a in range(n):
        for b in range(n):
            for c in range(n):
                v=sum(Sm[a,j]*Sm[b,j]*mp.conj(Sm[c,j])/Sm[0,j] for j in range(n))
                r=int(mp.nint(v.real)); assert abs(v-r)<1e-15; N[(a,b,c)]=r
    dims=[ (Sm[i,0]/Sm[0,0]).real for i in range(n)]
    return W,N,dims
for k in [4,6,7]:
    W,N,dims=fusion(k); n=len(W)
    D=sum(x**2 for x in dims); M=max(N.values())
    inv=[W[i] for i in range(n) if abs(dims[i]-1)<1e-20]
    print('SU3',k,'rank',n,'D',mp.nstr(D,15),'M',M,'slack',mp.nstr(D-n+2-M*M-M,15),'invertibles',inv)
    tri=[i for i in range(n) if (W[i][0]-W[i][1])%3==0]
    if k%3:
        Mp=max(N[(a,b,c)] for a in tri for b in tri for c in tri)
        Dp=sum(dims[i]**2 for i in tri)
        print('  PSU3 rank',len(tri),'D',mp.nstr(Dp,15),'M',Mp,'slack',mp.nstr(Dp-len(tri)+2-Mp*Mp-Mp,15),'invertibles',[W[i] for i in tri if abs(dims[i]-1)<1e-20])
    if (2,2) in W:
        i=W.index((2,2)); print('  N_(22)(22)^(22)=',N[(i,i,i)])
    # argmax
    am=[(W[a],W[b],W[c]) for (a,b,c),v in N.items() if v==M][:4]; print('  argmax',am)
