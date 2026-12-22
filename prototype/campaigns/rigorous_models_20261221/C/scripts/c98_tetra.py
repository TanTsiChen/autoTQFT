"""Construct the local diagonal-fermion modules, then their binary isometries up to scale.
No input of orbifold fusion rules."""
import budget,json
from collections import Counter,defaultdict
from functools import lru_cache
from itertools import product
from pathlib import Path
from flint import fmpq_poly as P
out=Path('results/r7')
x=P([0,1]); cycl=x**48-x**24+1
coeffs=[]; index={}
def idof(p):
    key=tuple(p.coeffs())
    if key not in index:
        index[key]=len(coeffs);coeffs.append(p)
    return index[key]
assert idof(P(0))==0
root=[idof(x**i%cycl) for i in range(144)]
z=lambda e:root[e%144]
half=idof(P(1)/2)
@lru_cache(150000)
def mul(i,j):
    if not i or not j:return 0
    if i==1:return j
    if j==1:return i
    return idof(coeffs[i]*coeffs[j]%cycl)
@lru_cache(150000)
def add(i,j):
    if not i:return j
    if not j:return i
    return idof(coeffs[i]+coeffs[j])
@lru_cache(15000)
def star(i):
    return idof(sum((coeffs[z(-j)]*a for j,a in enumerate(coeffs[i].coeffs()) if a),P(0)))
@lru_cache(15000)
def inv(i):
    g,p,_=coeffs[i].xgcd(cycl)
    assert g==1
    return idof(p)
def times(*args):
    v=1
    for i in args:v=mul(v,i)
    return v
def acc(A,k,v):
    if not v:return
    v=add(A.get(k,0),v)
    if not v:A.pop(k,None)
    else:A[k]=v
def dot(A,B):
    v=0
    for k,c in A.items():
        if k in B:v=add(v,mul(star(c),B[k]))
    return v
def save(name,obj):
    path=out/(name+'.json')
    path.write_text(json.dumps(obj,separators=(',',':'))+'\n')
    print(path,path.stat().st_size,flush=True)
def field():
    return [[[i,int(q.p),int(q.q)] for i,q in enumerate(p.coeffs()) if q] for p in coeffs]
# G = binary tetrahedral, encoded 12*central+4*triality+V4.
def rot(i,r):return 1+(i+r-1)%3 if i else 0
def prod(a,b):
    i=a%4;j=rot(b%4,a//4)
    return 12*((a//12+b//12+int(bool(i*j and j!=rot(i,1))))%2)+4*((a//4+b//4)%3)+(i^j)
G=range(24);H=range(12)
M=[[prod(i,j) for j in G] for i in G]
I=[M[g].index(0) for g in G]
C=[[M[M[g][h]][I[g]] for h in G] for g in G]
def w(a,b,c):
    i,j,k=a%4,rot(b%4,a//4),rot(c%4,a//4+b//4)
    v=0 if not i*j*k else (1,0,1,0,3,1,3,3,0)[3*(rot(j,1-i)-1)+rot(k,1-i)-1]
    return (36*v+72*(a//12)*(M[b%12][c%12]//12)+96*((a//4)%3)*((b//4%3+c//4%3)//3))%144
W=[[[w(a,b,c) for c in G] for b in G] for a in G]
def act(a,b,g):
    h=C[b][g]
    return (W[a][b][g]-W[a][h][b]+W[C[a][h]][a][b])%144
def tens(a,g,h):return (W[a][g][h]-W[C[a][g]][a][h]+W[C[a][g]][C[a][h]][a])%144
def sector(a,g,X):
    u=C[a][g];return u%12,flip(X) if u>=12 else X
def factor(a,b,g,X):
    return (act(a,b,g)+72*(M[a][b]//12)*(X==2))%144
def flip(X):return 1-X if X<2 else 2
def fusion(X,Y):return (X^Y,) if X<2 and Y<2 else (0,1) if X==Y else (2,)
def Fs(X,Y,Z,O,L,R):
    if X==Y==Z==2:return mul(half,add(z(18),z(-18))) if L==R==1 else mul(half,add(z(90),z(54)))
    return z(72*int((X,Y,Z,O) in ((1,2,1,2),(2,1,2,1))))
def Rs(X,Y,Z):
    if not X*Y:return 0
    return (72 if X==Y==1 else 36 if X!=Y else 9 if Z else 45)
def eye(n):return {(j,j):1 for j in range(n)}
def mm(A,B):
    D={}
    for (i,j),u in A.items():
        for (k,l),v in B.items():
            if j==k:acc(D,(i,l),mul(u,v))
    return D
def scale(A,c):return {k:mul(u,c) for k,u in A.items()}
def plus(*args):
    D={}
    for A in args:
        for k,u in A.items():acc(D,k,u)
    return D
def reps(g,X):
    if not g and X!=2:
        for k in range(3):yield [{(0,0):z(48*k*(a//4))} for a in H]
        yield [{(rot(i,a//4)-1,i-1):z(72*int(a%4 not in (0,rot(i,a//4)))) for i in [1,2,3]} for a in H]
    if not g and X==2:
        r=[eye(2),{(0,0):z(36),(1,1):z(108)},{(0,1):1,(1,0):z(72)}]
        r.append(mm(r[1],r[2]))
        t=scale(plus(*r),mul(half,z(72)))
        for k in range(3):yield [scale(mm(r[a%4],[eye(2),t,mm(t,t)][a//4]),z(48*k*(a//4))) for a in H]
    if g==1 and X==0:
        for s in [18,90]:yield [eye(1),{(0,0):z(s)}]
    if g==1 and X==2:
        for s,t in product(range(144),repeat=2):
            if 2*s%144!=factor(1,1,g,X) or 2*t%144!=factor(2,2,g,X):continue
            data=[0,s,t,(s+t-factor(1,2,g,X))%144]
            if all((data[a]+data[b]-data[a^b])%144==factor(a,b,g,X) for a,b in product(range(4),repeat=2)):
                yield [{(0,0):z(h)} for h in data]
    if g in (4,8):
        for s in range(144):
            data=[0,s,(2*s-factor(4,4,g,X))%144]
            if all((data[a]+data[b]-data[(a+b)%3])%144==factor(4*a,4*b,g,X) for a,b in product(range(3),repeat=2)):
                yield [{(0,0):z(h)} for h in data]
B=[];L=[];tw=[];d2=[]
for g,X in [(0,0),(0,1),(0,2),(1,0),(1,2)]+list(product([4,8],range(3))):
    T={}
    for a in H:T.setdefault(sector(a,g,X),a)
    stabilizer=[a for a in H if sector(a,g,X)==(g,X)]
    for matrices in reps(g,X):
        D=dict(zip(stabilizer,matrices,strict=True))
        r=max(i for i,j in D[0])+1
        slots=list(T); n=len(slots)*r
        basis=[(h+12*p,flip(Y) if p else Y) for h,Y in slots for i in range(r) for p in range(2)]
        action=[]
        for a in G:
            mat=[{} for _ in basis]
            for l,(h,Y) in enumerate(slots):
                v=T[h,Y];b=a%12
                o=sector(b,h,Y);u=T[o]
                c=M[I[u]][M[b][v]]%12
                e=factor(b,v,g,X)-factor(u,c,g,X)
                for (i,j),val in D[c].items():
                    for p in range(2):
                        mat[2*(l*r+j)+p][2*(slots.index(o)*r+i)+(p^(C[b][h]//12))]=mul(val,z(e+72*(a//12)*(p+(Y==2))))
            action.append(mat)
        spins=set()
        for j,(h,Y) in enumerate(basis):
            assert list(action[h][j])==[j]
            spins.add((root.index(action[h][j][j])+[0,72,27][Y])%144)
        assert len(spins)==1
        tw.append(spins.pop());d2.append(n*n*(1+(X==2)))
        B.append(basis);L.append(action)
print('simple roots by flux, Ising label, d², twist',[(v[0],d,t) for v,d,t in zip(B,d2,tw)],flush=True)
assert len(L)==35 and sum(d2)==576
sim=range(len(B))
def apply_col(T,col):
    q={}
    for i,u in col.items():
        for j,v in T[i].items():acc(q,j,mul(u,v))
    return q
for b,l in zip(B,L):
    for a,h in product(G,repeat=2):
        for j,(g,X) in enumerate(b):
            assert apply_col(l[a],l[h][j])==scale(l[M[a][h]][j],z(act(a,h,g))),(a,h,j,b)
print('all 24 x 24 twisted actions checked',flush=True)
# Injections as sparse maps (a_i b_j <- c_k). Project a graded elementary map
# first to balanced tensors, then right-linearity, then 2T invariants.
def balanced(a,b,i,j,Z):
    h,Y=B[b][j];X=B[a][i^1][1]
    return times(Fs(X,1,Y,Z,flip(X),flip(Y)),z(Rs(1,Y,flip(Y))+72*(h//12+(Y==2))))
def right(a,b,i,j,Z):
    X=B[a][i][1];Y=B[b][j][1]
    return Fs(X,Y,1,flip(Z),Z,flip(Y))
def project(a,b,d,i,j):
    Z=B[d][0][1]
    seed={}
    for u,v,val in [(i,j,1),(i^1,j^1,balanced(a,b,i,j,Z))]:
        seed[u,v,0]=val;seed[u,v^1,1]=mul(val,right(a,b,u,v,Z))
    q={}
    for h in H:
        for (u,v,k),val in seed.items():
            fac=mul(val,z(tens(h,B[a][u][0],B[b][v][0])))
            for r,p in L[a][h][u].items():
                for s,m in L[b][h][v].items():
                    for t,n0 in L[d][h][k].items():
                        acc(q,(r,s,t),times(fac,p,m,star(n0)))
    return q
def splittings(a,b,d):
    g,Z=B[d][0]
    anc=[]
    for i,(h,X) in enumerate(B[a]):
        if i%2:continue
        for j,(k,Y) in enumerate(B[b]):
            if M[h][k]!=g or Z not in fusion(X,Y):continue
            A=project(a,b,d,i,j)
            for T in anc:
                v=times(dot(T,A),inv(dot(T,T)),z(72))
                if v:
                    for t,u in T.items():acc(A,t,mul(u,v))
            if A:
                pivot=(0,0,0) if 0 in (a,b) else min(A)
                U=scale(A,mul(half if 0 in (a,b) else 1,inv(A[pivot])))
                anc.append(U)
    return anc
def braid(a,b,d,S):
    R={}
    for (i,j,k),v in S.items():
        g,X=B[a][i];Y=B[b][j][1];Z=B[d][k][1]
        for h,t in L[b][g][j].items():
            acc(R,(h,i,k),times(v,t,z(Rs(X,Y,Z))))
    return R
ch={};J={}
for a,b in product(sim,repeat=2):
    ch[a,b]=[]
    for d in sim:
        T=splittings(a,b,d)
        for i,A in enumerate(T):
            ch[a,b].append((d,i));J[a,b,d,i]=A
    u=len(ch[a,b]) # channel counter
    from math import isqrt
    assert u and sum(isqrt(d2[d]*d2[a]*d2[b]) for d,i in ch[a,b])==d2[a]*d2[b],(a,b,ch[a,b])
N=[[a,b,d,u] for (a,b),opts in ch.items() for d,u in Counter(d for d,i in opts).items()]
print('N',len(N),Counter(r[-1] for r in N),'ordered maps',len(J),'sparsity',sum(map(len,J.values())),flush=True)
assert len(N)==3708
R=[]
for (a,b,d,i),S in J.items():
    A=braid(a,b,d,S)
    for e,j in ch[b,a]:
        if e!=d:continue
        T=J[b,a,d,j]
        v=mul(dot(T,A),inv(dot(T,T)))
        R.append([a,b,d,i,j,v])
        for t,q in T.items():acc(A,t,times(z(72),q,v))
    assert not A,(a,b,d,i,A)
print('R',len(R),flush=True)
save('c98_modules',dict(W=W,grades=B,dim2=d2,twist=tw,actions=L,N=N,R=R,field=field(),
    splittings=[[*k,[[*x,v] for x,v in T.items()]] for k,T in J.items()]))
