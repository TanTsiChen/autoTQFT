"""Exact design of two readout planes for one control with three actions."""
import measure
if __name__=='__main__':measure.begin()
from r3_terms import Z,ii
from fractions import Fraction as Q
from itertools import product
def abs2(x):
    a=x*x.bar()
    assert not a.i and a.r.degree()<=0
    return Q(str(a.r[0]))
def reciprocal(x):
    y=abs2(x)
    return x.bar()*y.denominator/y.numerator
def dot(a,b):return sum((x.bar()*y for x,y in zip(a,b)),Z())
def affine(x,y,tx,ty):
    slope=(y-x)*reciprocal(ty-tx)
    return (slope*tx-x,Z(1),-slope)
def check(v,a,c,z):
    # a,c,z denote three free branch phases. Row 1 always has x=a.
    u=Z(1)
    X=[[c,c,a],[a,a,a],[c,c,z]]
    B=[[u,u,v],[u,-u,v],[u,u,-v]]
    left=[affine(c,a,u,v),(-a,u,Z()),affine(c,z,u,-v)]
    right=[(-u,Z(),u),affine(c,a,u,-u),affine(a,z,v,-v)]
    results=[]
    for i,j in product(range(3),repeat=2):
        M,N=left[i],right[j]
        for row in (M,N):
            assert not sum(x*y for x,y in zip(row,(u,X[i][j],B[i][j])))
        d=abs2(M[1]*N[2]-M[2]*N[1])
        if not d:return None
        norm=[sum(abs2(y) for y in row) for row in (M,N)]
        # On the two fork errors, bound the inverse smallest eigenvalue by trace/det.
        tr=sum(sum(abs2(y) for y in row[1:])/w for row,w in zip((M,N),norm))
        det=d/(norm[0]*norm[1])
        results.append((tr,det))
    return max(t/d for t,d in results),results,left,right,X,B
def grid():
    for v,a,c,z in product([ii],[Z(1)],(ii,-ii,Z(-1)),(ii,-ii,Z(-1))):
        h=check(v,a,c,z)
        if h:
            fmt=lambda x:[(str(c.r[0]),str(c.i[0])) for c in x]
            print('phases',fmt([a,c,z]),'cost',h[0],'exact trace-det',h[1],flush=True)
            print('left',list(map(fmt,h[2])),'right',list(map(fmt,h[3])))
if __name__=='__main__':grid()
