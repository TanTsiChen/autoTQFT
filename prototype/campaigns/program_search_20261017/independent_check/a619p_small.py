# Own check: rho, sigma of D(G) for small nonabelian permutation groups; test |rho| <= 3 sigma - 1.
import itertools, numpy as np, sympy
from lemma_bruteforce import degrees
def closure(gens,n):
    e=tuple(range(n)); S={e}; fr=[e]
    while fr:
        nf=[]
        for x in fr:
            for g in gens:
                y=tuple(g[x[i]] for i in range(n))
                if y not in S: S.add(y); nf.append(y)
        fr=nf
    return sorted(S)
def table(E,n):
    ix={e:i for i,e in enumerate(E)}; return np.array([[ix[tuple(x[y[i]] for i in range(n))] for y in E] for x in E])
groups={"S3":([(1,0,2),(1,2,0)],3),"D8":([(1,2,3,0),(3,2,1,0)],4),"A4":([(1,2,0,3),(1,0,3,2)],4),
 "S4":([(1,0,2,3),(1,2,3,0)],4),"D10":([(1,2,3,4,0),(4,3,2,1,0)],5),"F20":([(1,2,3,4,0),(0,2,4,1,3)],5),
 "A5":([(1,2,0,3,4),(1,2,3,4,0)],5),"F21":([(1,2,3,4,5,6,0),(0,2,4,6,1,3,5)],7)}
for name,(gens,n) in groups.items():
    E=closure(gens,n); T=table(E,n); N=len(E)
    import lemma_bruteforce as L
    cls,_=degrees(T,range(N)); dims=set()
    for c in cls:
        g=c[0]; C=[x for x in range(N) if T[g,x]==T[x,g]]; _,ds=degrees(T,C); dims|={len(c)*d for d in ds}
    pis=[set(sympy.primefactors(d)) for d in dims]; rho=set().union(*pis); sig=max(len(p) for p in pis)
    print(f"{name:4s} |G|={N:3d} rho={sorted(rho)} sigma={sig} 3sigma-1={3*sig-1} ok={len(rho)<=3*sig-1} eq={len(rho)==3*sig-1}")
