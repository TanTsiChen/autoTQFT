"""Symbolic two-pass elimination with ten independent indeterminates.
Every pivot is checked for nonvanishing throughout the positive orthant."""
import measure
if __name__=='__main__':measure.begin()
from itertools import product
from collections import Counter
from sympy import symbols, factor, QQ
A=symbols("a0:4"); B=symbols("b0:4")
W,S=symbols("w s")
words=list(product(range(2),repeat=6))
def bad(a,b,j):return a[j]+b[j]+b[j-1]==1
def columns(a):
    for start in product(range(2),repeat=3):
        p=start+(a[5],)
        curr={p+(0,0):1,p+(1,1):W} if not a[5] else {p+(0,1):1,p+(1,0):1,p+(1,1):S}
        for j in (3,2,1,0):
            tmp={}
            for y,f in curr.items():
                u,v=y[-1]+a[j+1],(a[0] if not j else y[j-1])+y[j+1]
                e=y[j]
                for i in range(2):
                    g=(B[j] if i!=e else (-1)**e*A[j]) if u==v==2 else int(i==e^(u!=2 and v==1))
                    if g:
                        w=y[:j]+(i,)+y[j+1:]
                        tmp[w]=tmp.get(w,0)+f*g
            curr=tmp
        yield curr
def constraints(a,y,step):
    x=list(bad(a,y,j) for j in range(6))
    def v(j):return (a[j],y[j],y[j-1]).index(1)
    odd=[x[j] for j in (1,3,5)]
    supply=any(odd)
    if step==2:supply|=any(x[j] and (v(j)+j//2)%3 in (0,1) for j in (0,2,4))
    want=(x[0] and v(0)!=2) if step==1 else x[2]
    return supply,want
def run():
    K=QQ.frac_field(*A,*B,W,S)
    get=K.from_sympy
    pivots=Counter()
    stats=Counter()
    totals=Counter()
    for a in words:
        cols=list(columns(a))
        assert len(cols)==8
        assert all(not bad(a,y,5) for col in cols for y in col)
        dicts={y:[get(c.get(y,0)) for c in cols] for y in set().union(*cols)}
        for step in [1,2]:
            supp=[];want=[]
            totals['cases',step]+=1
            for y,row in sorted(dicts.items()):
                s,t=constraints(a,y,step)
                if t:totals['requested',step]+=1
                if s:supp.append(row)
                elif t:want.append(row)
            if not want:continue
            def order(row):return sum(bool(y) for y in row)
            basis={}
            def reduce_row(row):
                for j,p in basis.items():
                    if row[j]:row=[x-row[j]*y for x,y in zip(row,p)]
                return row
            for row in sorted(supp,key=order):
                red=reduce_row(row)
                if any(red):
                    i=next(j for j,v in enumerate(red) if v)
                    pivot=red[i].as_expr()
                    # A nonzero polynomial with same-sign coefficients never
                    # vanishes for positive arguments. Check both numerator
                    # and denominator in the rational function field.
                    for poly in (red[i].numer,red[i].denom):
                        assert all(c>0 for c in poly.coeffs()) or all(c<0 for c in poly.coeffs())
                    pivots[str(factor(pivot))]+=1
                    basis[i]=[x/red[i] for x in red]
            for row in want:
                z=reduce_row(row)
                assert not any(z),(a,step,z)
                stats[step]+=1
    assert stats=={2:60} and sum(pivots.values())==172
    print('exterior tests',totals,'additional row implications',stats)
    print('symbolic pivots',len(pivots),'types',sum(pivots.values()),'total')
    for k,n in pivots.items():print(n,k)
if __name__=='__main__':run()
