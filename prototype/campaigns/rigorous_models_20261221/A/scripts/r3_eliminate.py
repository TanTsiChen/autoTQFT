"""Exact row implications of one hexagon. No finite field or eigensystem."""
import measure
if __name__=="__main__":measure.begin()
from flint import fmpq_poly as Poly
from itertools import product
from collections import Counter
t=Poly([0,1])
p=t**4+t**2-1
d=t*t+1
def inv(x):
    g,a,b=x.xgcd(p)
    assert g==1 and (x*a)%p==1
    return a%p
def bad(a,b,j):return a[j]+b[j]+b[j-1]==1
words=list(product(range(2),repeat=6))
def rows(a,eq):
    def col(b):
        out={b+pair:coeff for pair,coeff in
             ([((0,0),Poly([1])),((1,1),d)] if not a[5] else [((0,1),Poly([1])),((1,0),Poly([1])),((1,1),t*d)])}
        for j in (3,2,1,0):
            new={}
            for y,c in out.items():
                u,v=y[-1]+a[j+1],(a[0] if not j else y[j-1])+y[j+1]
                e=y[j]
                for i in range(2):
                    g=(t if i!=e else (-1)**e*t*t) if u==v==2 else int(i==e^(u!=2 and v==1))
                    k=y[:j]+(i,)+y[j+1:]
                    new[k]=(new.get(k,0)+c*g)%p
            out=new
        return out
    m=[col(b) for b in product(range(2),repeat=4) if not eq or b[3]==a[5]]
    return {y:[c.get(y,Poly()) for c in m] for y in words}
def l1(z):return sum(abs(z[i]) for i in range(4))
def reduce_row(r,basis):
    r=r[:]
    z=[Poly() for _ in basis]
    for k,(b,x) in basis.items():
        if r[k]:
            for i,v in enumerate(x):
                z[i]+=r[k]*v
            r=[(v-r[k]*w)%p for v,w in zip(r,b)]
    return r,[q%p for q in z]
def add(r,basis):
    r,z=reduce_row(r,basis)
    if any(r):
        i=next(j for j,v in enumerate(r) if v)
        g=inv(r[i])
        basis[i]=([(g*v)%p for v in r],[(-g*w)%p for w in z]+[g])
def search(eq):
    table={a:rows(a,eq) for a in words}
    ban=set()
    for it in range(4):
        ok={j:set() for j in (0,2,4)}
        ranks=Counter()
        largest=0
        for a,tab in table.items():
            basis={}
            independent=[]
            for y,r in tab.items():
                if any(bad(a,y,j) and (j%2 or (j//2,(a[j],y[j],y[j-1])) in ban) for j in range(6)):
                    n=len(basis)
                    add(r,basis)
                    if len(basis)>n:independent.append(r)
            ranks[len(basis)]+=1
            for y,r in tab.items():
                rem,z=reduce_row(r,basis)
                if any(rem):
                    for j in ok:
                        if bad(a,y,j):ok[j].add((a[j],y[j],y[j-1]))
                else:
                    assert all((sum((c*v[i] for c,v in zip(z,independent)),Poly())-r[i])%p==0
                               for i in range(len(r)))
                    largest=max(largest,sum(l1(v) for v in z))
        print('eq',eq,'pass',it+1,'ranks',sorted(ranks.items()),'allowed illegal',ok,'largest coefficient row bound',str(largest))
        new={(j//2,k) for j in ok for k in [(1,0,0),(0,1,0),(0,0,1)] if k not in ok[j]}
        if eq:assert largest<=6
        if len(new)==9:return it+1
        if new<=ban:return None
        for j,k in new:
            for s in range(3):ban.add(((j+s)%3,k[s:]+k[:s]))
if __name__=="__main__":assert search(True)==3
if __name__=="__main__":print('Alternate without equality, closure at',search(False))
