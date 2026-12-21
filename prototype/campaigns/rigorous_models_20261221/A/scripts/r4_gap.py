"""Rational proof constants, weighted paths and fixed-center conditional fluctuations."""
from fractions import Fraction as Q
from math import isqrt,ceil
from pathlib import Path
import measure,json
if __name__=='__main__':measure.begin()

def ceilroot(x):
    s=isqrt(x.numerator//x.denominator)
    return s+int(s*s<x)

def cost(parent,w,readouts,a,groups,locks=(1,2,4),resistance=None):
    n=len(parent)
    z=[i*i for i in w]
    rho=sum(z[1:])
    full=1+rho
    assert len(w)==n and w[0]==1 and parent[0]==-1
    def path(x):
        out=set()
        while x:
            out.add(x)
            assert 0<=parent[x]<x and w[x]<=w[parent[x]]
            x=parent[x]
        return out
    P=[path(i) for i in range(n)]
    if resistance is None:resistance=[Q(1)]*n
    assert len(resistance)==n and min(resistance)>0
    def R(x,y):
        return sum((resistance[j]/z[j] for j in P[x]^P[y]),Q(0))
    # Single-clock variance by using the root, and alternatively by independent copies.
    c=sum(z[x]*R(x,0) for x in range(n))
    tails=[sum(z[x:]) for x in locks]
    beta=sum(tails)*2/full
    assert beta<1
    G=c/(1-beta)
    B=c/(1-2*rho/full)
    pinv=Q(1)
    for h in tails:
        pinv*=1+sum(tails)-h
    def pin(location):
        if isinstance(location,int):
            return sum(z[x]*(R(x,location)+1/z[location]) for x in range(n))
        u,v=location
        assert z[u]==z[v]
        return sum(z[x]*(2*R(x,u)+2*R(x,v)+1/z[u]) for x in range(n))
    d=[pin(v) for v in readouts]
    D=sum(max(d[k] for k in g) for g in groups)
    W=sum(max(1 if isinstance(readouts[k],int) else 4 for k in g) for g in groups)
    X=D*pinv
    Y=6*B*(pinv-1)*W
    C=X+Y+2*ceilroot(X*Y)
    return dict(n=n,weights=list(w[:6]),tail=tails,rho=rho,beta=beta,
        inv_availability=pinv,c=c,G=G,B=B,d=d,D=D,W=W,a=a,X=X,Y=Y,C=C,
        inverse=G+a*C,bound=ceil(G+a*C))

def fib(n=57,stem=(3,3,3,1),vertex=False,a=18):
    parent=list(range(-1,n-1))
    if vertex:parent[9]=4
    w=[Q(1)]
    for r in stem:w.append(w[-1]/r)
    w+= [w[-1]]*(n-5)
    return cost(parent,w,[4,n-1]+([8] if vertex else []),1 if vertex else a,[[0,1],[2]] if vertex else [[0,1]])

def tetra(n):
    parent=list(range(-1,n-1))
    parent[30]=4
    if n==45:parent[39]=4
    w=[Q(1,3**min(i,4)) for i in range(n)]
    return cost(parent,w,[29,29,(4,38)]+([(4,44)] if n==45 else []),
                68 if n==39 else 16,[[j] for j in range(3+(n==45))])
if __name__=='__main__':
    out={}
    for name,n,v in [('A23',63,True),('A43',57,False),('A54x2',60,False),('A54x4',63,False)]:
        for k,h in [('',3),('+A46',1)]:
            out[name+k]=fib(n,(3,3,3,h),v)
    out.update(A53=tetra(39),A21=tetra(45))
    assert 1000*out['A43+A46']['bound']<6198584664
    for k,m in out.items():
        print(k,[(j,ceil(m[j])) for j in ('G','B','D','X','Y','C','bound')])
    Path('results/r4_gap.json').write_text(json.dumps(out,default=str,indent=2)+'\n')
