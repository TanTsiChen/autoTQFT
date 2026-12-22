"""Read the delivered spin contacts without importing the producer.
Compute in u=sqrt(phi), u^4=u^2+1. Construct the normalized cups as
four-leg recouplings and check all adjacent and disjoint interval identities."""
import budget
import json
from collections import defaultdict
from functools import lru_cache
from itertools import product
from pathlib import Path
D=Path('results/r10')
R=json.loads((D/'c138_terms.json').read_text())
M=R['costs']
zero=(0,0,0,0); one=(1,0,0,0)
def plus(x,y):return (x[0]+y[0],x[1]+y[1],x[2]+y[2],x[3]+y[3])
def minus(x):return tuple(-i for i in x)
@lru_cache(None)
def times(x,y):
    if x==one:return y
    if y==one:return x
    z=[0]*7
    for i,a in enumerate(x):
        for j,b in enumerate(y):z[i+j]+=a*b
    for i in (6,5,4):
        z[i-2]+=z[i];z[i-4]+=z[i]
    return tuple(z[:4])
T=(0,-1,0,1)
Q=(-1,0,1,0)
assert times(T,T)==Q
def fromt(k):
    z=zero
    for a in k[::-1]:z=plus((a,0,0,0),times(z,T))
    return z
def clean(x):return {k:v for k,v in x.items() if v!=zero}
def chain(a,b):
    # apply a then b
    r=defaultdict(lambda:zero)
    for u,x in a.items():
        for v,y in b[u].items():r[v]=plus(r[v],times(x,y))
    return clean(r)
def diff(x):return {k:minus(v) for k,v in x.items()}
def checkrel(a,b,adjacent,kind):
    for i in a:
        ab=chain(a[i],b)
        if adjacent:
            assert chain(ab,a)=={j:times(times(Q,Q),z) for j,z in a[i].items()},(kind,i,'compression')
            assert chain(chain(b[i],a),b)=={j:times(times(Q,Q),z) for j,z in b[i].items()},(kind,i,'reverse')
        else:assert ab==chain(b[i],a),(kind,i,'commute')
A={}
for name,m in M.items():
    B={x:{} for x in product(*(range(n) for n in m['dims']))}
    for i,j,c in m['entries']:
        i,j=tuple(i),tuple(j)
        assert i in B and i not in B[j] and fromt(tuple(c))!=zero
        B[j][i]=fromt(tuple(c))
    for x,w in B.items():
        assert all(B[y][x]==z for y,z in w.items())
        assert chain(w,B)==w,name
    A[name]=B
assert R['ratio']==3 and R['penalty']==['count','equal','branch'] and len(M)==23
print('all Hermitian projection matrices, full columns',len(M),sum(map(len,A.values())))
# Trivalent path values written directly, by height at the outer cut
P=(((0,1,0),(1,1,0)),((0,1,1),(1,0,1),(1,1,1)))
assert R['paths']=={str(i):list(map(list,P[i])) for i in range(2)}
OK={0:(1,),1:(0,1)}
def lega(a,b,c):return (a,b,c) in ((0,0,0),(0,1,1),(1,0,1),(1,1,0),(1,1,1))
def sl(x):
    a,b=x;return int(bool(b))
for x,b in A['count'].items():
    assert b==({x:one} if (x[0]==0)==(x[1]==0) else {})
for a,b in product(range(2),repeat=2):
    for x,col in A[f'equal{a}{b}'].items():
        y,z,r=x
        ok=r==(1 if a==b else 2) or (r==0 and a==b==1)
        assert col==({x:one} if y*z and not ok else {})
def ff(a,b,c,d,e,f):
    if not all([lega(a,b,e),lega(e,c,d),lega(b,c,f),lega(a,f,d)]):return zero
    if not all((a,b,c,d)):return one
    return [[Q,T],[T,minus(Q)]][e][f]
# coefficient in basis fusing (m z) first and capping the two external unit spins.
def column(x,c):
    l,a,b,r=x[0],x[1],x[-2],x[-1]
    vals=[]
    for z in (0,1):
        rebracket=ff(a,c,1,b,x[2],z) if c is not None else (one if z==1 else zero)
        vals.append(times(rebracket,times(ff(1,l,z,b,a,r),ff(1,1,r,r,0,b))))
    return vals
def cp(x,y,c=None):
    a,b=column(x,c),column(y,c)
    return plus(times(a[0],b[0]),times(a[1],b[1]))
def flip(col,x):
    q=diff(col);q[x]=plus(q.get(x,zero),one)
    return clean(q)
def site(p):return P[p[-1]].index(p)+1
def cyc(i):return (i,(i+1)%3,(i+2)%3)
def corner(star,i):
    f=cyc(i); x,y,z=[star[j] for j in f]
    h=x[-1],y[-1],z[-1]
    key=''.join(map(str,h))
    ids=tuple(map(site,(x,y,z)))
    B=A['branch'+key][ids]
    if not lega(x[0],y[0],z[0]):
        assert B=={ids:one} and not A['corner'+key][ids]
        return {}
    assert not B
    vals={}
    for v,r in flip(A['corner'+key][ids],ids).items():
        out=list(star)
        for m,j in enumerate(f):out[j]=P[h[m]][v[m]-1]
        vals[tuple(out)]=r
    w={}
    for X,Y in product(P[h[0]],P[h[1]]):
        if X[1]!=x[1] or not lega(X[0],Y[0],z[0]):continue
        o=list(star);o[f[0]]=X;o[f[1]]=Y
        w[tuple(o)]=cp((x[1],x[0],y[0],y[1],y[2]),(X[1],X[0],Y[0],Y[1],Y[2]),z[0])
    assert vals==clean(w)
    return vals
arms=P[0]+P[1]
C=[{s:corner(s,i) for s in product(arms,repeat=3)} for i in range(3)]
for i in range(3):checkrel(C[i],C[(i+1)%3],False,('star',i))
# Blank slots must be inactive. All 12^3 spin words at one vertex.
for u in product(range(3),range(4),repeat=3):
    for i,j,k in [cyc(l) for l in range(3)]:
        for a,b,c in product(range(2),repeat=3):
            h=(u[2*i+a],u[2*j+b],u[2*k+c])
            for n in ('branch','corner'):
                col=A[f'{n}{a}{b}{c}'][h]
                assert not col or (min(h)>0 and all(min(x)>0 for x in col))
                if min(h)>0:
                    assert all(lega(*(P[m][y-1][0] for m,y in zip((a,b,c),o)))==
                               lega(*(P[m][y-1][0] for m,y in zip((a,b,c),h))) for o in col)
print('star codes, compatible, full vertex words',len(C[0]),sum(lega(*[p[0] for p in s]) for s in C[0]),12**3)
def pair(a):return (0,site(a)) if a[2] else (site(a),0)
cent={(1,0):(0,1),(0,1):(1,0),(1,1):(1,1),(0,2):(1,1),(1,2):(1,0)}
def code(k):return (0 if k[3]==0 else 2 if k[2]!=k[4] else 1)
def chainword(w):return all(b in OK[a] for a,b in zip(w,w[1:]))
def act(e,which):
    r=code(e); p=pair(e[:3]); name=('edge_inner','edge_outer')[which]
    key=(*p,r)
    out={}
    for (a,b,s),val in flip(A[name][key],key).items():
        g=sl((a,b));h,k=cent[g,s]
        assert k==e[4]
        v=(*P[g][a+b-1],h,*e[4:])
        out[v]=val
    return out
for name in ('edge_inner','edge_outer'):
    for (a,b,c),col in A[name].items():
        if (a==0)==(b==0) or (sl((a,b)),c) not in cent:assert not col
        for u,v,w in col:
            assert (u==0)!=(v==0)
            assert P[int(v!=0)][u+v-1][0]==P[int(b!=0)][a+b-1][0]
            assert cent[int(v!=0),w][-1]==cent[int(b!=0),c][-1]
E=[x for x in product(range(2),repeat=7) if chainword(x)]
L=[{x:act(x,j) for x in E} for j in (0,1)]
L += [{x:{u[::-1]:c for u,c in L[j][x[::-1]].items()} for x in E} for j in (1,0)]
for i,F in enumerate(L):
    for x,v in F.items():
        assert v==clean({y:cp(x[i:i+4],y[i:i+4]) for y in E if y[:i+1]==x[:i+1] and y[i+3:]==x[i+3:]})
    for j in range(i):
        checkrel(F,L[j],i-j==2,('edge',i,j))
print('edge paths',len(E),'complete physical edge check next')
for a,b,c,d,r in product(range(3),range(4),range(3),range(4),range(3)):
    for u,v in (((a,b),(c,d)),((c,d),(a,b))):
        good=lambda g,x:bool(g[0])!=bool(g[1]) and bool(v[0])!=bool(v[1]) and cent.get((sl(g),x),(9,9))[1]==sl(v)
        for n in ('edge_inner','edge_outer'):
            for s,t,z in A[n][u+(r,)]:
                assert good(u,r)==good((s,t),z)
print('full edge words',12*12*3)
# One incident edge and a star with the far arm labels left arbitrary.
for pos in range(3):
    X={};Y=[{} for _ in range(4)]
    for e in E:
        for x,y in product(arms,repeat=2):
            s=list((x,y));s.insert(pos,e[:3]);s=tuple(s)
            if not lega(*[p[0] for p in s]):continue
            k=(s,e[3:])
            X[k]={(a,e[3:]):b for a,b in C[0][s].items()}
            for i in range(4):
                w={}
                for t,c in L[i][e].items():
                    a=list(s);a[pos]=t[:3];w[tuple(a),t[3:]]=c
                Y[i][k]=w
    for i in range(4):checkrel(X,Y[i],i==pos and pos<2,('mixed',pos,i))
    print('mixed patch leg',pos,'legal columns',len(X),'all four pairs')
u,v=(1,1,0,1),(1,1,1,1)
print('C147 flip in basis 1,u,u^2,u^3',cp(u,v))
assert cp(u,v)!=zero
print('all comparisons passed')
