"""Independent literal return and estimates for B449/450/451/452.
No imports from the derivation. No spectra fitted or diagonalized.
Use the group algebra of (Z/4)^4 to check the operator inverse equation.
"""
import limits
from fractions import Fraction as F
from collections import Counter
from itertools import product
from sympy import Matrix, I, Rational as R, eye

empty='000'
one=(0,)*4
def shift(v,h):return tuple((a+b)%4 for a,b in zip(v,h))
def inv(v):return tuple(-a%4 for a in v)
def clock(k,n):
    return tuple(n%4 if j==k else 0 for j in range(4))
def sign(s):return 1 if s=='+' else -1

# Every one-way physical matrix element. A dot is an arbitrary spectator.
def contacts(d):
    yield 'e0.','0e.',one,0
    if d:yield '..f','..0',clock(1,1),0
    for s in '+-':
        yield s+'..','e..',clock(0,sign(s)),0
        yield '.e.','.'+s+'.',clock(2,-sign(s)),0
        if d:
            yield '..0','..'+s,clock(3,-sign(s)),0
            yield '0.0',s+'.f',one,1
            for q in '+-':yield '.00','.'+s+q,one,1
        else:
            yield '..'+s,'..0',clock(3,-sign(s)),0
            yield '.0.','.'+s+'.',clock(1,-1),1
            for q in '+-':yield '0.0',s+'.'+q,one,1

def make(case,abc):
    a,b,c=abc
    d=case==449
    table=[(0,'+-'.replace(a,''),None,''),(1,'+-'.replace(c,''),None,''),
           (2,'-' if a==b else '+',None,'')]
    if case!=451:table.append((0,'e+-',1,'e+-'))
    if d:table.extend([(2,'f',0,'0'),(2,'+-',1,'0')])
    else:table.append((2,'+-',0,'0'))
    words=[''.join(t) for t in product('0+-e','0+-e','0+-f' if d else '0+-')]
    viol={w:[(i,j) for i,s,j,t in table if w[i] in s and (j is None or w[j] in t)] for w in words}
    E={w:{} for w in words}
    for x,y,f,weak in contacts(d):
        moved={i for i,j in enumerate(x) if j!='.'}
        for u in words:
            if any(x[i]!=u[i] for i in moved):continue
            v=''.join(y[i] if i in moved else u[i] for i in range(3))
            if any(i in moved or j in moved for i,j in viol[u]+viol[v]):continue
            assert v not in E[u] and u not in E[v] and viol[u]==viol[v]
            E[u][v]=f,weak
            E[v][u]=inv(f),weak
    H={w:3*(2-w[:2].count('0'))+int(w[2]!='0') for w in words}
    good=[w for w in words if not viol[w]]
    assert empty in good and all(t for f,t in E[empty].values())
    floor=min(H[w]-sum(F(1,5) if weak else 1 for f,weak in E[w].values()) for w in words if viol[w])
    assert floor==(1 if d else F(4,5))
    assert len(good)=={449:9,450:7,451:15}[case]
    # All legal edges, including weak ones within the occupied space.
    W=(sign(a)%4,1,(-sign(c))%4,(-sign(a)*sign(b))%4)
    tag={empty:one}
    todo=[empty]
    while todo:
        u=todo.pop()
        for v,(f,weak) in E[u].items():
            q=W if (u,v)==('e00','0e0') else inv(W) if (v,u)==('e00','0e0') else one
            phi=shift(tag[u],shift(f,inv(q)))
            if v not in tag:todo.append(v)
            assert tag.setdefault(v,phi)==phi
    assert set(tag)==set(good)
    return E,H,good[1:],W,len(words)-len(good)

def compact(u):return Counter({k:x for k,x in u.items() if x})
def step(E,H,u): # S acting on a vector in the four-clock group algebra
    v=Counter()
    for (w,j),x in u.items():
        v[w,j]+=H[w]*x
        for t,(k,weak) in E[w].items():
            if not weak:v[t,shift(j,k)]-=x
    return compact(v)
def exact(case,abc):
    E,H,states,W,n_bad=make(case,abc)
    S=Matrix([[H[u] if u==v else -int(v in E[u] and not E[u][v][1]) for v in states] for u in states])
    src=Counter({(u,f):1 for u,(f,_) in E[empty].items()})
    # Construct a polynomial candidate, then verify S q = det(S) src as an
    # operator. No use of a frame or commutator prediction in this solve.
    coeff=S.charpoly().all_coeffs()
    rhs=Counter()
    q=Counter()
    for z in coeff[:-1]:
        q=step(E,H,q)
        for k in src:q[k]+=z
    q=Counter({k:-v if len(states)%2==0 else v for k,v in q.items()})
    det=S.det()
    target=Counter({k:det*x for k,x in src.items()})
    assert step(E,H,q)==target and det>0
    gain=Counter()
    for (u,j),x in q.items():
        if u in E[empty]:gain[shift(j,E[u][empty][0])]+=F(int(x),int(det))
    a,c=(F(17,27),F(49,7344)) if case==449 else (F(454,637),F(1,91))
    assert compact(gain)=={one:a-2*c,W:c,inv(W):c}
    return S,states,E,n_bad

def solve(A,b):
    M=[list(map(F,row))+[F(y)] for row,y in zip(A,b)]
    n=len(b)
    for j in range(n):
        q=M[j][j]
        assert q>0
        M[j]=[v/q for v in M[j]]
        for i in range(n):
            if i!=j and M[i][j]:
                s=M[i][j]
                M[i]=[v-s*t for v,t in zip(M[i],M[j])]
    return [r[-1] for r in M]
def fill(A,z=0):return [[F(a)+(z if i==j else 0) for j,a in enumerate(r)] for i,r in enumerate(A)]
def dot(u,v):return sum(a*b for a,b in zip(u,v))
x=F(1,5);m=F(1,10)
def moments(A,b):
    q=solve(A,b)
    H=fill(A,-m)
    y=solve(H,b)
    r=dot(y,y)
    return [x*x*k for k in [dot(q,b),dot(q,q),r+2*dot(y,solve(H,y)),dot(y,b)+r]]
# G interval intensity follows by expanding the geometric series of the
# one-dimensional costs 1 and 5 in the bright line.
g=[0]*4
for l in (1,5):
    g=[s+t for s,t in zip(g,moments([[l]],[1]))]
assert g[:2]==[F(6,125),F(26,625)]
print('electric moments',g)
for l,n,h,k in product([1,-1],repeat=4):
    f=h-I*k
    A=Matrix([[3,-f,0],[-f.conjugate(),3,-f],[0,-f.conjugate(),3]])
    v=Matrix([l,0,I*n])
    assert A.det()==15 and (v.H*A.adjugate()*v)[0].expand()==14+4*l*n*h*k
print('16 bare vertex returns verified by cofactors')

def vacancy(r,rg):
    # Count by G subsets first, then split W into three columns.
    verts=list(product((0,1),range(4)))
    masks=[tuple(y for y,t in zip(range(-1,4),row) if t) for row in product(range(2),repeat=5)]
    masks=[ys for ys in masks if all(y+1 not in ys for y in ys)]
    sides=[ys for ys in masks if all(0<=y<=2 for y in ys)]
    weight=F(0)
    for present in product(range(2),repeat=8):
        occ={v for v,t in zip(verts,present) if t}
        def free(i,ys):
            return all((i+a,y+b) not in occ for y in ys for a,b in product((0,1),repeat=2))
        for ys in masks:
            if not free(0,ys):continue
            w=rg**len(occ)*r**len(ys)
            for col in (-1,1):
                w*=sum(r**len(y) for y in sides if not set(y)&set(ys) and free(col,y))
            weight+=w
    return 1/weight

for case in (449,450,451):
    bad=0
    for abc in product('+-',repeat=3):
        S,V,E,k=exact(case,abc)
        bad+=k
    d=case==449
    print('B',case,'bare illegal',bad,'formal inverses',8,'cover joint lines',8*4**4)
    b=[int(v in E[empty]) for v in V]
    A=[[F(int(S[i,j]))-x*int(u in E[v] and E[v][u][1]) for j,u in enumerate(V)] for i,v in enumerate(V)]
    solve(fill(A,-F(1,2)),b) # LDL pivots
    w=moments(A,b)
    caps=[i*5+j*4 for i,j in zip(w,g)]
    capg=[i*4+j*5 for i,j in zip(w,g)]
    assert max(caps[2:]+capg[2:])<F(49,50)
    assert capg[0]<F(9,25)
    assert w[1]<(F(1,80) if d else F(3,200))
    q=solve(A,b)
    assert q[V.index('e00')]*q[V.index('0e0')]*F(153,100)<F(1,38 if d else 22)
    # Cut the two source endpoints into separate terminals. Use actual
    # projected edges and eliminate the harmonic interior by exact energy.
    base=[[F(int(z)) for z in row] for row in S.tolist()]
    for shift0 in (0,caps[0],F(1,2)):
        B=fill(base,shift0)
        i,j=[u for u,f in enumerate(b) if f]
        h=solve(B,b)
        y=solve(B,[int(k==i) for k in range(len(V))])
        p=[v/q if q else 0 for v,q in zip(y,h)]
        loss=h[i]*(1-p[i])**2+h[j]*p[j]**2
        for k in range(len(V)):
            for u in range(k):
                loss-=h[k]*h[u]*B[k][u]*(p[k]-p[u])**2
        assert loss==y[j]
        if shift0==caps[0]:assert loss>F(1,320 if d else 175)
    print('B',case,'upper bounds in millionths for the two continuation ratios by type',
          [1+int(v*10**6) for v in caps[2:]+capg[2:]],'three exact network eliminations')
    if case!=450:
        v=vacancy(F(1,80) if d else F(3,200),F(26,625))
        print('vacancy independent count',v)
        p=F(127,200) if d else F(31,50)
        assert v>p
        # (sqrt(p(1-eps)) - sqrt((1-p)eps))^2 > needed
        eps=F(1,500); a=p*(1-eps); b=(1-p)*eps
        target=F(1,360 if d else 200)*(320 if d else 175)/F(1527,1000)
        assert a+b>target and (a+b-target)**2>4*a*b and (6-F(1527,1000))**2>20
print('PASS physical inverse identities, occupied matrices and finite-drive constants')
