"""Intersection of one clean digon success with just the three known vertex tests.
The small field here only supplies nonzero minors. No approximate rank tests."""
import measure
measure.begin()
from itertools import product
from collections import Counter
p=11
t=next(i for i in range(1,p) if (i**4+i**2-1)%p==0)
d=1+t*t
word=list(product((0,1),repeat=6))
def kbad(x,y,i):return x[i]+y[i]+y[i-1]==1
def test(x):
    def col(q):
        b=q+(x[5],0,0)
        terms={b[:4]+(e,h):v for e,h,v in
               ([(0,0,1),(1,1,d)] if not x[5] else [(0,1,1),(1,0,1),(1,1,t*d)])}
        for i in range(3,-1,-1):
            rows=Counter()
            for y,val in terms.items():
                a,b,c,z,e=y[5],(x[0] if not i else y[i-1]),x[i+1],y[i+1],y[i]
                if a*c*b*z:
                    for r in (0,1):
                        rows[y[:i]+(r,)+y[i+1:]]+=val*(t if e!=r else (-1)**r*t*t)
                else:
                    r=e^int(a*c==0 and b!=z)
                    rows[y[:i]+(r,)+y[i+1:]]+=val
            terms=rows
        return terms
    cols=[col(q) for q in product(range(2),repeat=3)]
    return {y:tuple(c.get(y,0)%p for c in cols) for y in word}
def add(r,basis,insert):
    for j in range(8):
        if r[j]:
            if j not in basis:
                if insert:basis[j]=tuple((u*pow(r[j],-1,p))%p for u in r)
                return True
            r=tuple((u-r[j]*v)%p for u,v in zip(r,basis[j]))
    return False
def search():
    data={x:test(x) for x in word}
    ban=set()
    for it in range(6):
        ok={j:set() for j in (0,2,4)}
        for x in word:
            b={}
            for y,r in data[x].items():
                if any(kbad(x,y,j) and (j%2 or (j//2,(x[j],y[j],y[j-1])) in ban) for j in range(6)):
                    add(r,b,True)
            for y,r in data[x].items():
                if add(r,b,False):
                    for j in ok:
                        if kbad(x,y,j):ok[j].add((x[j],y[j],y[j-1]))
        print('possible triples',ok)
        new={(j//2,k) for j in ok for k in [(1,0,0),(0,1,0),(0,0,1)] if k not in ok[j]}
        print('missing',new)
        if not new:return
        # cyclic shifts under changing which of the three faces we inspect
        for j,k in new:
            for s in range(3):ban.add(((j+s)%3,k[s:]+k[:s]))
search()
