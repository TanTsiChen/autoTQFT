"""B438–451. Generate the projected transition graph from the physical letters.
All energies are exact. Phase exponents are measured in quarter turns.
"""
import limits
from collections import Counter
from itertools import product
from sympy import Matrix, eye, I, diag, factorial, zeros, Rational as R, factor, symbols

bits=(1,-1)
E=2
F=3
nil=(0,0,0)
zero=(0,0,0,0)

def lines(direct):
    # (site,new,old) on each changed marker, source?, single clock, exponent
    yield ((0,0,E),(1,E,0)),False,0,0
    if direct:
        yield ((2,0,F),),False,1,1
    for s in bits:
        yield ((0,E,s),),False,0,s
        yield ((1,s,E),),False,2,-s
        if direct:
            yield ((2,s,0),),False,3,-s
            yield ((0,s,0),(2,F,0)),True,0,0
            for t in bits:
                yield ((1,s,0),(2,t,0)),True,0,0
        else:
            yield ((2,0,s),),False,3,-s
            yield ((1,s,0),),True,1,-1
            for t in bits:
                yield ((0,s,0),(2,t,0)),True,0,0

def violations(w,signs,case):
    A,B,C=w
    a,c,r=signs
    if case<451 and A and B: yield {0,1}
    if C:
        j=int(case==449 and C!=F)
        if not w[j]:yield {2,j}
    for k,s in enumerate((a,c,r)):
        if w[k] in bits and w[k]!=s:yield {k}

def cost(w):return 3*bool(w[0])+3*bool(w[1])+bool(w[2])
def add(v,t):return tuple((a+b)%4 for a,b in zip(v,t))
def neg(v):return tuple(-a%4 for a in v)
def graph(case,signs):
    A=[0,E,1,-1]
    vertices=list(product(A,A,[0,1,-1]+[F]*(case==449)))
    bad={w:list(violations(w,signs,case)) for w in vertices}
    edges={w:[] for w in vertices}
    for w in vertices:
        for move,weak,k,p in lines(case==449):
            if any(w[j]!=old for j,new,old in move):continue
            t=list(w)
            changed=set()
            for j,new,old in move:
                t[j]=new
                changed.add(j)
            t=tuple(t)
            if any(u&changed for u in bad[w]+bad[t]):continue
            assert bad[w]==bad[t]
            v=tuple(p%4 if j==k else 0 for j in range(4))
            edges[w].append((t,weak,v))
            edges[t].append((w,weak,neg(v)))
    return bad,edges

def check(case,signs):
    a,c,r=signs
    bad,edges=graph(case,signs)
    legal=[w for w in edges if not bad[w]]
    ill=[w for w in edges if bad[w]]
    assert all(len({t for t,_,_ in row})==len(row) for row in edges.values())
    residual=[cost(w)-sum(R(1,5) if weak else 1 for t,weak,v in edges[w]) for w in ill]
    assert min(residual)>=R(1,2)
    # Transport away every data factor except the hop between the two inner levels.
    left,right=(E,0,0),(0,E,0)
    potential={nil:zero}
    q=[nil]
    while q:
        w=q.pop()
        for t,weak,v in edges[w]:
            if {w,t}=={left,right}:continue
            value=add(potential[w],v)
            if t not in potential:q.append(t)
            assert potential.setdefault(t,value)==value
    assert set(potential)==set(legal)
    word=add(potential[left],neg(potential[right]))
    assert word==tuple(x%4 for x in (a,1,-c,-r))
    active=[w for w in legal if w!=nil]
    idx={w:i for i,w in enumerate(active)}
    M=diag(*(cost(w) for w in active))
    source=zeros(len(active),1)
    for w in active:
        for t,weak,v in edges[w]:
            if t==nil:
                assert weak
                source[idx[w]]=1
            elif not weak:
                M[idx[w],idx[t]]=-1
    assert M==M.T and source.dot(source)==2
    def response(s):
        H=M.copy()
        H[idx[right],idx[left]]=-s
        H[idx[left],idx[right]]=-s.conjugate()
        return (source.T*H.inv()*source)[0].expand()
    x0,c0=(R(17,27),R(49,7344)) if case==449 else (R(454,637),R(1,91))
    assert all(response(I**j)==x0-c0*[0,2,4,2][j] for j in range(4))
    return len(ill),min(residual),len(active),sum(len(edges[w]) for w in legal)//2,x0,c0

def alphabet():
    # Realization in the product doublet basis.
    X,Z,L=[zeros(4) for _ in range(3)]
    for j,(x,y) in enumerate(product(range(2),repeat=2)):
        X[j^2,j]=I**y
        Z[j^1,j]=(-1)**(x*(y+1))
        L[j,j]=(-1)**(x*y)
    assert Z*X==I*X*Z
    assert X**2==diag(1,-1,1,-1) and Z**2==diag(1,1,-1,-1)
    assert L**2==eye(4) and L.trace()==2
    for U in X,Z:
        assert U**4==eye(4) and L*U*L==U.H and U*U.H==eye(4)
        assert (U-U.H).rank()==2 and (U+U.H).rank()==2
    assert L*X*Z*L==-I*(X*Z).H and (X*Z)**4==-eye(4)
    assert X**2!=eye(4) and X**2!=-eye(4)
    print('B441-445 two flip matrices and inversion')
    for u in (X,Z,L):print(u)
    # Intertwiner, normalized Z eigenvalue 1 and a positive inversion.
    seed=Matrix([1,1,0,0])
    T=Matrix.hstack(*(X**j*seed for j in range(4)))
    assert T.H*T==2*eye(4)
    for j in range(4):
        assert Z*T[:,j]==I**j*T[:,j] and L*T[:,j]==T[:,-j%4]
    print('canonical clock columns times sqrt(2)',T)

if __name__=='__main__':
    alphabet()
    for case in (449,450,451):
        results=Counter(check(case,s) for s in product(bits,repeat=3))
        print(case,'(illegal, floor, occupied, legal edges including sources, r, c)',results)
    # The G block in the bare basis.
    counts=Counter()
    for l,n,h,k in product(bits,repeat=4):
        f=h-I*k
        M=Matrix([[3,-f,0],[-f.conjugate(),3,-f],[0,-f.conjugate(),3]])
        v=Matrix([l,0,I*n])
        val=(v.H*M.inv()*v)[0].expand()
        g=l*n*h*k
        assert val==(R(6,5) if g==1 else R(2,3))
        counts[g,val]+=1
    print('triplet (charge, return)',counts)
    print('PASS bare selectors, off-graph costs and phase-resolved responses')
