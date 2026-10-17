# Brute-force check (own code) of the mixing lemma: for a diagonal coprime semidirect product
# G = B x| H, the set of D(G) simple dimensions |cl(g)|*chi(1), chi in Irr(C_G(g)), equals the class-size set.
import itertools, numpy as np
def build(primes, gens):            # B = prod F_p, H = prod C_n, generator i acts on coordinate j by gens[i][j]
    ords=[g[0] for g in gens]
    Bel=list(itertools.product(*[range(p) for p in primes])); Hel=list(itertools.product(*[range(n) for n,_ in gens]))
    def act(h,b): return tuple((b[j]*np.prod([pow(gens[i][1][j],h[i],primes[j]) for i in range(len(gens))]))%primes[j] for j in range(len(primes)))
    E=[(b,h) for b in Bel for h in Hel]; ix={e:i for i,e in enumerate(E)}
    def mul(x,y):
        hb=act(x[1],y[0]); return (tuple((x[0][j]+hb[j])%primes[j] for j in range(len(primes))), tuple((x[1][i]+y[1][i])%gens[i][0] for i in range(len(gens))))
    T=np.array([[ix[mul(x,y)] for y in E] for x in E]); return T
def degrees(T,sub):
    sub=sorted(sub); e=int(np.where((T[0]==np.arange(len(T))))[0][0]) if False else None
    n=len(T); eid=[i for i in range(n) if all(T[i,j]==j for j in range(3))][0]
    inv=[int(np.where(T[i]==eid)[0][0]) for i in range(n)]
    S=set(sub); seen=set(); cls=[]
    for g in sub:
        if g in seen: continue
        c={int(T[T[h,g],inv[h]]) for h in sub}; seen|=c; cls.append(sorted(c))
    r=len(cls); where={g:i for i,c in enumerate(cls) for g in c}
    A=np.zeros((r,r,r))
    for i in range(r):
        for k in range(r):
            z=cls[k][0]
            for x in cls[i]:
                j=where.get(int(T[inv[x],z]));
                if j is not None: A[i,j,k]+=1
    w=np.random.default_rng(7).normal(size=r); M=sum(w[j]*A[:,j,:] for j in range(r))
    vals,vecs=np.linalg.eig(M); sizes=np.array([len(c) for c in cls]); e0=where[eid]
    ds=[]
    for t in range(r):
        om=vecs[:,t]/vecs[e0,t]; d=np.sqrt(len(sub)/np.sum(np.abs(om)**2/sizes)); ds.append(int(round(d.real)))
    assert sum(d*d for d in ds)==len(sub)
    return cls, ds
if __name__=="__main__":
  for name,primes,gens in [("(F7xF13)x|(C2xC3)",[7,13],[(2,[6,1]),(3,[1,3])]),
                           ("(F7xF7xF13)x|(C6)",[7,7,13],[(6,[3,1,4])]),
                           ("(F5xF5)x|(C4xC2)",[5,5],[(4,[2,1]),(2,[1,4])])]:
      T=build(primes,gens); n=len(T); allg=range(n)
      cls,_=degrees(T,allg); csz={len(c) for c in cls}; dims=set()
      for c in cls:
          g=c[0]; C=[x for x in allg if T[g,x]==T[x,g]]
          _,ds=degrees(T,C); dims|={len(c)*d for d in ds}
      print(name,"|G|=",n,"class sizes",sorted(csz),"D(G) dims",sorted(dims),"EQUAL" if dims==csz else "DIFFER")
