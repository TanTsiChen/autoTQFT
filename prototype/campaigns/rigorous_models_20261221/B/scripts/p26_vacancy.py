"""Independent-set probability ceilings, exact evaluation with integer weights."""
from fractions import Fraction as R
from itertools import product
import limits
def inventory(n):
    # Union of closed neighborhoods. Discard any vertex-vertex exclusion.
    W=[(i,j) for i in [-1,0,1] for j in range(-1,n+1) if i==0 or j in range(n)]
    G=list(product((0,1),range(n+1)))
    assert len(W)==3*n+2 and len(G)==2*(n+1)
    graph={}
    for t in product(range(2),repeat=len(W)):
        occ={w for w,b in zip(W,t) if b}
        if any((i+1,j) in occ or (i,j+1) in occ for i,j in occ):continue
        ng=sum(all((i-d,j-e) not in occ for d,e in product([0,1],repeat=2)) for i,j in G)
        key=(len(occ),ng)
        graph[key]=graph.get(key,0)+1
    return graph
def floor(n,w,g):
    return 1/sum(k*w**a*(1+g)**b for (a,b),k in inventory(n).items())
if __name__=='__main__':
    for n in [1,2,3]:
        print(n,inventory(n))
        for w in [R(3,200),R(1,80)]:
            p=floor(n,w,R(26,625))
            print('rhoW',w,'rhoG 26/625, p >=',p,'per million',int(p*10**6))
