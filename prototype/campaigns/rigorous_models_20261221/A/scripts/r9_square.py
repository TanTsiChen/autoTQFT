"""Exact closed-loop field rank witness on four matched cells."""
from r9_generic import D,p,array,product,slot
def link(l,r,H):
    return [[sum(H[i][j]*slot(*((i,x) if l==0 else (x,i)),u)*slot(*((j,y) if r==0 else (y,j)),v)
                 for i,j in product(range(3),repeat=2)) for u,v in product(range(5),repeat=2)] for x,y in product(range(3),repeat=2)]
def lift(a,b,B):
    out=[]
    for q,r in product(range(5),repeat=2):
        def code(u,v):
            w=[q,r]
            w.insert(min(a,b),u if a<b else v)
            w.insert(max(a,b),v if a<b else u)
            return sum(x*5**k for k,x in enumerate(w))
        ids=[code(u,v) for u,v in product(range(5),repeat=2)]
        for row in B:
            d=[0]*625
            for pos,x in zip(ids,row):d[pos]=x
            out.append(d)
    return out
X=[[1,1,3],[-2,4,5],[1,0,-2]]
Y=[[3,2,-2],[4,4,2],[2,1,-3]]
for l,r,u,v in product(range(2),repeat=4):
    A=link(l,r,X);B=link(u,v,Y)
    T=array(lift(0,1,A)+lift(2,3,A)+lift(0,2,B)+lift(1,3,B))
    print((l,r),(u,v),T.nrows(),T.rank())
