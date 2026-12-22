"""All spin-one pairs with no quintet on chosen matching, extra constraints
mutually arbitrary SU(2) projectors. Rational intersections on 4 dimers."""
from itertools import product,combinations_with_replacement
from flint import fmpq_mat
from functools import lru_cache
import measure
measure.begin()
def basis(x,i,j):
    if x==0:return int(i==j)
    if x-1 in (i,j) or i==j:return 0
    return 1 if (j-i)%3==1 else -1
def coeff(x,l,i,k):return basis(x,k,i) if l==0 else basis(x,i,k)
def rows(l,r,spin):
    # row basis of spin sector in real vector coordinates
    if spin==0:return [[(1,i,i) for i in range(3)]]
    ans=[[(1,i,j),(1 if spin==2 else -1,j,i)] for i in range(3) for j in range(i+1,3)]
    if spin==2:ans.extend([[(1,i,i),(-1,2,2)] for i in (0,1)])
    return ans
@lru_cache(None)
def local(l,r,spin):
    raw=[]
    for a,b in product(range(3),repeat=2):
        for R in rows(l,r,spin):
            raw.append([sum(s*coeff(x,l,a,k)*coeff(y,r,b,j) for s,k,j in R)
                        for x,y in product(range(4),repeat=2)])
    R,k=fmpq_mat(raw).rref()
    return [[R[i,j] for j in range(16)] for i in range(k)]
def null(n,E):
    R=[]
    for i,j,l,r,spin in E:
        assert i<j
        pat=local(l,r,spin)
        for w in product(range(4),repeat=n-2):
            it=iter(w)
            off=sum(next(it)*4**(n-1-p) for p in range(n) if p not in (i,j))
            I=[off+x*4**(n-1-i)+y*4**(n-1-j) for x,y in product(range(4),repeat=2)]
            for row in pat:
                a=[0]*4**n
                for u,v in zip(I,row):a[u]=v
                R.append(a)
    return 4**n-fmpq_mat(R).rank()
def star(S,p):
    return null(4,[(0,j+1,l,0,x) for j,(x,l) in enumerate(zip(S,[0,0,p]))])
for s in range(3):
    d=16-len(local(0,0,s))
    assert d==(7,1,4)[s]
    print('edge',s,d)
for p in (0,1):
    for a,b in combinations_with_replacement(range(3),2):
        for c in range(b if not p else 0,3):
            d=star((a,b,c),p)
            assert d==0
            print('star',p,(a,b,c),d,flush=True)
# Symmetric traceless channel prohibited at both bonds of central trimer.
# In Cartesian spin-one coordinates tensors are the coefficient of I, sigma
# in sigma_i sigma_j sigma_k, with the scalar rescaled to be real.
def tri(x,i,j,k):
    if x==0:return basis(k+1,i,j)
    p=x-1
    return int(i==j and k==p)-int(i==k and j==p)+int(j==k and i==p)
cols=list(product(range(3),repeat=3))
trimer=fmpq_mat([[tri(x,*ijk) for ijk in cols] for x in range(4)])
K=[]
for l in (0,1):
    for a in range(3):
        for R in rows(0,0,2):
            K.append([sum(s for s,k,j in R if ((k,j,a) if l==0 else (a,k,j))==ijk) for ijk in cols])
assert trimer.rank()==4 and fmpq_mat(K).rank()==23 and (trimer*fmpq_mat(K).transpose()).rank()==0
@lru_cache(None)
def mix(l,s):
    raw=[]
    for a,b,c in product(range(3),repeat=3):
        for R in rows(0,0,s):
            raw.append([sum(t*tri(x,*([a,b][:l]+[k]+[a,b][l:]))*basis(y,j,c) for t,k,j in R) for x,y in product(range(4),repeat=2)])
    R,k=fmpq_mat(raw).rref()
    return [[R[i,j] for j in range(16)] for i in range(k)]
def tri_star(n,E):
    R=[]
    for j,(l,s) in enumerate(E,1):
        pat=mix(l,s)
        for w in product(range(4),repeat=n-2):
            it=iter(w)
            off=sum(next(it)*4**(n-1-p) for p in range(n) if p not in (0,j))
            I=[off+x*4**(n-1)+y*4**(n-1-j) for x,y in product(range(4),repeat=2)]
            for row in pat:
                a=[0]*4**n
                for u,v in zip(I,row):a[u]=v
                R.append(a)
    return 4**n-fmpq_mat(R).rank()
for l in range(3):
    for s in range(3):print('mixed',l,s,16-len(mix(l,s)))
for e in [(0,0,2),(0,1,2)]:
    for a,b,c in product(range(3),repeat=3):
        if e[1]==0 and b<a:continue
        if e[1]==1 and c<a:continue
        d=tri_star(4,list(zip(e,(a,b,c))))
        assert d==0
        print('trimer',e,(a,b,c),d,flush=True)
