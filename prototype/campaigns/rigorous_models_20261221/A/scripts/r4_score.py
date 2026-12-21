"""A diagonal witness summed over the three rotations. Exact scalar sign tests only."""
import measure
if __name__=='__main__':measure.begin()
from r3_eliminate import words,rows,t,d,p,inv,bad
from flint import fmpq as Q, fmpq_poly as P
from itertools import product
from collections import Counter
D=(1+d*d)%p
def psd(A):
    # Eliminate by Hermitian congruence. Rational enclosure for every sign decision.
    for j in range(len(A)):
        x=A[j][j]
        if not x:
            if any(A[j][j+1:]):return False
            continue
        if not pos(x):return False
        y=inv(x)
        for a in range(j+1,len(A)):
            if not A[j][a]:continue
            k=y*A[j][a]%p
            for b in range(a,len(A)):
                A[a][b]=(A[a][b]-k*A[j][b])%p
    return True
lo,hi=Q(0),Q(1)
for _ in range(80):
    mid=(lo+hi)/2
    if mid**4+mid**2<1:lo=mid
    else:hi=mid
def pos(x):
    l=sum(min(x[i]*lo**i,x[i]*hi**i) for i in range(4))
    h=sum(max(x[i]*lo**i,x[i]*hi**i) for i in range(4))
    assert l>0 or h<0
    return l>0

def prepare(tab=rows):
    tables=[]
    for a in words:
        data=[]
        V=tab(a,True)
        for y,r in V.items():
            # Index the bad pattern by the position of the 1 back at corner 0 or 5.
            e=tuple(((a[j],y[j],y[j-1]).index(1)+j//2)%3 if bad(a,y,j) else -1 for j in range(6))
            if not any(r) or e==(-1,)*6:continue
            assert e[5]==-1
            data.append((e,[(i,j,s*z%p) for i,s in enumerate(r) if s for j,z in enumerate(r) if i<=j and z]))
        tables.append(data)
    return tables
def certify(tables,f):
    for k,tab in enumerate(tables):
        mat=[[P() for j in range(8)] for i in range(8)]
        for e,vec in tab:
            h=sum(f[j][x] for j,x in enumerate(e) if x>=0)
            if h>=1:return k
            for i,j,y in vec:
                mat[i][j]+=y*(-h)/(1-h)
        if not psd(mat):return k
    return None
def uniform(m,b,l):
    # m desired minimum. b reward, l relative penalty at 2.
    return [(b,b,0),(-m*0-Q(1,3),)*3,(-l,-l,m),(-Q(1,3),)*3,
            (l+m-b,l+m-b,0),(1-b-m,)*3]
if __name__=='__main__':
    tabs=prepare()
    for n in [60,50,40,36,32,28,24,20,18,16,14,12,10,8]:
        m=Q(1,n)
        failures=Counter()
        for bi in [6,8,10,12,14,16,18,20,22,24,26]:
            b=Q(bi,96)
            for l in [b/2,(b-m)/2,b-m,b/4,0]:
                if not 0<=l<=b-m or 1-b-m-Q(2,3)<m:continue
                f=uniform(m,b,l)
                fail=certify(tabs,f)
                if fail==None:break
                failures[fail]+=1
            else:continue
            if fail==None:break
        print(n,'failures',failures,'result',f if failures and fail==None else 'check',flush=True)
