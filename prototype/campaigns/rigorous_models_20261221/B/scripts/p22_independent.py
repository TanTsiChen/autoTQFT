"""Direct Bloch resolvent. No production imports or files. No many-body spectrum.
Work in Q[u] with u^2=-1-H*u, H=1 for clocks or 0 for spin.
Each physical connection is entered in a simultaneous *local* eigenline only.
"""
import limits
from itertools import product
from fractions import Fraction as F
from collections import Counter
Z=(0,0); E=(1,0); U=(0,1)
H=1
def plus(x,y):return x[0]+y[0],x[1]+y[1]
def scale(x,k):return (k*x[0],k*x[1])
def conj(x):return (x[0]-H*x[1],-x[1])
def mul(x,y):return (x[0]*y[0]-x[1]*y[1], x[0]*y[1]+x[1]*y[0]-H*x[1]*y[1])
def recip(x):return scale(conj(x),F(1,mul(x,conj(x))[0]))
def response(words,costs,links,ports):
    n=len(words)
    L=[[Z]*(n+1) for _ in words]
    for k,d in enumerate(costs):L[k][k]=(d,0)
    for i,j,t in links:
        i,j=words.index(i),words.index(j)
        assert L[i][j]==Z
        L[j][i]=scale(t,-1); L[i][j]=scale(conj(t),-1)
    for i,t in ports:L[words.index(i)][n]=t
    # Hermitian Schur complements. Accumulate the static source contraction.
    result=Z
    for k in range(n):
        assert L[k][k][1]==0 and L[k][k][0]>0
        ri=recip(L[k][k])
        result=plus(result,mul(mul(conj(L[k][n]),ri),L[k][n]))
        for i in range(k+1,n):
            if L[i][k]==Z:continue
            alpha=mul(L[i][k],scale(ri,-1))
            for j in range(k+1,n+1):
                L[i][j]=plus(L[i][j],mul(alpha,L[k][j]))
    return result
def ph(r):return [E,U,(-1,-1)][r%3]
def clock():
    counts=Counter()
    for a,b,c in product((1,-1),repeat=3):
        # List only the two locally resonant dipoles and the empty state.
        labels=(0,2,1,-1)
        rows=[(l,r,m) for l,r,m in product(labels,repeat=3)
              if (l in (a,2) and not r and m in (0,2)) or
                 (r in (c,2) and not l and m in (0,a*b))]
        for sw,se,ne,nw in product(range(3),repeat=4):
            # Physical matrix elements. No internal phase stripping.
            links=[((2,0,0),(0,2,0),E)]
            for k in (1,-1):
                if k==a:
                    for j in (0,2):links.append(((k,0,j),(2,0,j),ph(k*sw)))
                if k==c:
                    for j in (0,a*b):links.append(((0,2,j),(0,k,j),ph(-k*ne)))
                if k==a*b:
                    for j in (2,c):links.append(((0,j,0),(0,j,k),ph(-k*nw)))
            for j in (2,a):links.append(((j,0,2),(j,0,0),ph(se)))
            val=response(rows,[3+int(bool(m)) for l,r,m in rows],links,
                         [((a,0,2),E),((0,c,a*b),E)])
            target=(a*sw+se-c*ne-a*b*nw)%3
            assert val==(F(17,27)-(0 if not target else F(49,2448)),0)
            counts[target]+=1
    print('direct complex clock resolvents by exponent',dict(counts))
def spin():
    global H
    H=0
    counts=Counter()
    for a,b,c,d in product((1,-1),repeat=4):
        val=response([1,0,-1],[3]*3,[(1,0,(c,d)),(0,-1,(c,d))],
                     [(1,(a,0)),(-1,(0,b))])
        assert val==((F(6,5) if a*b*c*d==1 else F(2,3)),0)
        counts[val[0]]+=1
    print('direct Zeeman returns',counts)
def signs():
    # Corners ordered SW,SE,NE,NW. Edges in bottom, right, top, left order.
    def g(q):
        a,c,d,b=q
        return (a,1,c,a*b)
    powers=lambda q: tuple(x*y for x,y in zip(g(q),(1,1,-1,-1)))
    for q in product((1,-1),repeat=4):
        for i in range(4):
            r=tuple(-k if j in (i,(i-1)%4) else k for j,k in enumerate(q))
            changes=tuple(-x if i==h else x for h,x in enumerate(powers(r)))
            assert changes==tuple((-1 if i==1 else 1)*x for x in powers(q))
    counts=Counter()
    for a,c,d,b,t,h,l in product((1,-1),repeat=7):
        p=powers((a,c,d,b))
        right=powers((t,h,l,c));above=powers((d,t,h,l))
        # z*x'-x*z' with ZX=omega XZ
        hor=p[2]*right[3]-p[1]*right[0]
        ver=p[2]*above[1]-p[3]*above[0]
        assert hor==0 and (ver%3==0)==(a*b*c*d==1)
        counts[ver%3]+=1
    print('64 vertex covariance tests, adjacent vertical Weyl phases',dict(counts))
def affine():
    # Reconstruct signs and trits around an even face independent of all local returns.
    # Traverse SW,E,NE,N. A pair of spokes is stored in link orientation, not travel order.
    hist=Counter()
    for raw in product((1,-1),repeat=8):
        r=raw[::2];h=raw[1::2]
        start=(r[0],r[1],h[2],h[3]);end=(h[0],h[1],r[2],r[3])
        a,c,d,b=(end[i]*start[(i+1)%4] for i in range(4))
        for u in product(range(3),repeat=4):
            x,y=0,1
            for i in range(4):
                t,s=r[i]*u[i],r[i]*h[i]
                if i>=2:t=-s*t
                x,y=(x+y*t)%3,y*s
            assert y==a*b*c*d
            if y==1:
                assert x==start[0]*a*(a*u[0]+u[1]-c*u[2]-a*b*u[3])%3
            hist[x,y]+=1
    assert set(hist.values())=={3456}
    print('S3 face holonomies',dict(hist))
    for r,h,u in product((1,-1),(1,-1),range(3)):
        edge=lambda a,b,j: (a*j%3,a*b)
        x,y=edge(r,h,u)
        assert edge(-r,-h,-u)==(x,y)
        assert edge(-r,h,u)==(-x%3,-y) and edge(r,-h,u)==(x,-y)
        assert edge(r,h,u+r)==((x+1)%3,y) and edge(r,h,u-h)==((x-y)%3,y)
def density():
    # One regular-link square. A proper marginal of the flat distribution is uniform.
    from itertools import permutations
    G=list(permutations(range(3)))
    cnt=Counter()
    for w in product(G,repeat=4):
        if all(w[3][w[2][w[1][w[0][i]]]]==i for i in range(3)):
            for i in range(4):
                for j in range(i):cnt[i,j,w[i],w[j]]+=1
    assert len(cnt)==6*36 and set(cnt.values())=={6}
    print('six flat-square pair marginals, each entry 6/216')
if __name__=='__main__':
    density();clock();spin();signs();affine()
