"""Count walks in a planar open slab, independently of the reflection formulas."""
import budget
from itertools import product
from collections import defaultdict
# Signs on independent triangles and external edges as formal Z2 monomials.
# External links on the plane are oriented from A to B.
def walks(split):
    G=defaultdict(list)
    def bond(a,b,mark=None):
        z=frozenset() if mark is None else frozenset([mark])
        G[a].append((b,1,z))
        G[b].append((a,-1,z))
    for i in range(-6,8):
        for j in range(-8,7):
            for side in ('A','B'):
                if not (0<=i+j-(side=='B')<=5):continue
                for a in range(3):
                    bond((side,i,j,a),(side,i,j,(a+1)%3),(side,i,j))
            if not -1<=i+j<=6:continue
            for a,(u,v) in enumerate(((0,0),(1,0),(0,1))):
                A=('A',i,j,a); B=('B',i+u,j+v,a)
                sign=('link',i,j,a)
                if not split:
                    if A in G and a==0 and i+j==0:continue
                    if i+j>=0 and i+j+u+v>=1:bond(A,B,sign)
                    continue
                p=('p',i,j,a);q=('q',i,j,a)
                if i+j>=0:bond(A,p)
                if i+j+u+v>=1:bond(q,B,sign)
                if i+j>=0 and i+j+u+v>=1:bond(p,q)
    def start(i):
        return ('p' if split else 'A',i,-i,0)
    # Keep only paths capable of arriving by shortest+1, with BFS lower bounds.
    for r in (1,2):
        goal=start(r)
        dist={goal:0}
        order=[goal]
        for n in order:
            for v,_,_ in G[n]:
                if v not in dist:dist[v]=dist[n]+1;order.append(v)
        length=dist[start(0)]
        assert length==(8*r+3 if split else 4*r+1)
        terms={(start(0),frozenset()):1};out=[]
        for step in range(1,length+2):
            more=defaultdict(int)
            for (node,m),coeff in terms.items():
                for v,s,z in G[node]:
                    if dist[v]+step<=length+1:more[v,m^z]+=s*coeff
            terms=more
            if step>=length:out.append({m:c for (n,m),c in terms.items() if n==goal and c})
        (z,b),=out[0].items()
        relative={tuple(sorted(z^m)):v*b for m,v in out[1].items()}
        expected={(('A',i,-i),):(1 if i in (0,r) else -1) for i in range(r+1)}
        expected.update({(('B',i+1,-i),):1 for i in range(r)})
        assert relative==expected,(z,b,relative)
        print('split',split,'offset',r,'length',length,'leading',b,sorted(z),'relative',relative)
for split in (False,True):walks(split)
# Distinguish a sign wall at the middle. These are normalized coefficients.
def moments(w):
    a,b,c,d,e=w
    return (a+b+c,c+d+e,a+b-c+d+e)
pairs=0;blind=0
for x,y in product(product((-1,1),repeat=5),repeat=2):
    if x[2]==y[2]:continue
    pairs+=1
    blind+=moments(x)[:2]==moments(y)[:2]
    assert moments(x)!=moments(y)
print(pairs,'wall patterns per cut position;',blind,'invisible even to BOTH adjacent ratios')
