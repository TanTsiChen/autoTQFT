"""Rank test on linked spin-one dimers. Exact linear constraints only."""
from flint import fmpq_mat
from itertools import product
import measure
measure.begin()
def A(x,i,j):
    if x==0:return int(i==j)
    if len({i,j,x-1})<3:return 0
    return 1 if (i-j)%3==2 else -1
def block(l,r):
    # free index i at left, j at right. l,r are the contracted ends
    return [[sum(A(x,*((k,i) if l==0 else (i,k)))*A(y,*((k,j) if r==0 else (j,k))) for k in range(3))
             for x,y in product(range(4),repeat=2)] for i,j in product(range(3),repeat=2)]
def edges(n,links):
    def ix(t):
        a=0
        for i in t:a=4*a+i
        return a
    rows=[]
    for a,b,l,r in links:
        R=block(l,r)
        for exterior in product(range(4),repeat=n-2):
            ids=[]
            for x,y in product(range(4),repeat=2):
                it=iter(exterior)
                ids.append(ix([x if i==a else y if i==b else next(it) for i in range(n)]))
            for d in R:
                row=[0]*4**n
                for i,k in zip(ids,d):row[i]=k
                rows.append(row)
    mat=fmpq_mat(rows)
    return 4**n-mat.rank()
for n in (2,3,4):
    for p in product(range(2),repeat=n-2):
        path=[(j,j+1,k,0) for j,k in enumerate((0,)+p)]
        print(n,p,edges(n,path),flush=True)
for p in (0,1):
    print('star',p,edges(4,[(0,1,0,0),(0,2,0,0),(0,3,p,0)]))
