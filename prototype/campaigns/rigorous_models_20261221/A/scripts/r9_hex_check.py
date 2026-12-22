"""Independent GF(2) check on physical four-qutrit columns.
Decode local words directly and sew by matching the two block spaces.
All claimed lifts use *only* trivial common kernel modulo two.
"""
import measure
measure.begin()
from itertools import product
from flint import nmod_mat as mat
def bits(mask):
    while mask:
        i=(mask&-mask).bit_length()-1
        yield i;mask^=1<<i
def fold(it):
    z=0
    for a in it:z^=a
    return z
def order(d):
    return list(product(range(3),repeat=d))
def rung(inside,up):
    # sites are (bottom-left,bottom-right,top-left,top-right) in a column.
    # Every up or right clause starts on a left site and ends on a right one.
    rows=[]
    for a,b,L in [(0,1,inside),(2,3,inside),(0,3,up)]:
        for x,y in order(2):
            for r in L:
                w=[]
                for t in order(4):
                    f,g=[t[p] for p in range(4) if p not in (a,b)]
                    w.append(int((x,y)==(f,g))*(r>>(3*t[a]+t[b])&1))
                rows.append(w)
    A=mat(rows,2)
    N,m=A.nullspace()
    assert (A*N).rank()==0 and N.rank()==m
    return {w:[int(N[i,j]) for j in range(m)] for i,w in enumerate(order(4))},m
def link(V,d,L):
    data=[]
    for t in (0,2):
        for x in order(3):
            A=[V[x[:t]+(a,)+x[t:]] for a in range(3)]
            for y in order(3):
                B=[V[y[:t+1]+(a,)+y[t+1:]] for a in range(3)]
                for r in L:
                    # Contracting physical qutrit pair t and t+1 across the two columns.
                    T=mat([[r>>(3*a+b)&1 for b in range(3)] for a in range(3)],2)
                    data.append((mat(A,2).transpose()*T*mat(B,2)).entries())
    return mat(data,2)
def match(W,d):
    # Compute a right-hand two-column kernel and impose the left two-column
    # constraint on its first column for each value of the third column.
    N,k=W.nullspace()
    assert k==66 and W.rank()==895 and (W*N).rank()==0
    cols=[[sum(int(N[l*d+j,h])<<h for h in range(k)) for l in range(d)] for j in range(d)]
    Q,s=W.rref()
    packed=[[sum(int(Q[u,h*d+l])<<l for l in range(d)) for h in range(d)] for u in range(s)]
    tail={}
    for c in cols:
        def put(mask):return fold(c[i] for i in bits(mask))
        cache={x:put(x) for row in packed for x in row}
        for row in packed:
            w=sum(cache[x]<<(h*k) for h,x in enumerate(row))
            while w:
                p=w & -w
                if p not in tail:tail[p]=w;break
                w^=tail[p]
        if len(tail)==d*k:break
    assert len(tail)==2046
    return len(tail)
for m,v,h in [(4,1,1),(3,2,1),(2,2,2)]:
    lst=[345,498,244,460,249,84]
    M,U,L=lst[:m],lst[m:m+v],lst[m+v:]
    for mask in (M,U,L):
        assert mat([[value>>i&1 for i in range(9)] for value in mask],2).rank()==len(mask)
    V,d=rung(M,U)
    W=link(V,d,L)
    print('ranks',m,v,h,'four-site dimension',d,'two-column constraint rank',W.rank(),'of',d*d,flush=True)
    if m==2:print('three-column terminal rank',match(W,d))
    else:assert W.rank()==d*d
print('Three patches have zero common kernel. Full ranks lift to characteristic zero.')
