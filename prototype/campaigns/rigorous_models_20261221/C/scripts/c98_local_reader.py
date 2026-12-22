"""Independent finite checks. No producer imports, many-body matrix or numerics."""
import budget,json
from collections import Counter
from itertools import product
from pathlib import Path
from fractions import Fraction as Q
src=json.loads(Path('results/r7/c98_cell.json').read_text())
T=src['corner'];C=src['clock'];P=src['port'];K=range(3)
assert len(T)==4 and len(C)==12 and len(P)==8 and src['penalty']==20
for j,w in enumerate(T):
    assert w[0]*w[1]*w[2]==1
    v=j;k=0
    for a in (2,1,0):
        u,t=src['field'][a][v]
        assert src['field'][a][u]==[v,-t]
        assert t==T[v][(a+1)%3]
        assert T[u]==[x if l==(a+2)%3 else -x for l,x in enumerate(T[v])]
        v=u;k+=t
    assert v==j and k%4==3
sig=[q['signal'] for q in P]
assert sorted(map(tuple,sig))==list(product([-1,1],repeat=3))
def slot(k):return [k//3,k%3+1]
for i,t in enumerate(P):
    assert t['slot']==slot(i)
    h=t['rotation'];assert slot(i)[0]==slot(h)[0] and sig[h]==sig[i][2:]+sig[i][:2]
    for a,k in enumerate(t['flip']):
        assert sig[k]==[s*(-1 if j==a else 1) for j,s in enumerate(sig[i])] and P[k]['flip'][a]==i
def moves(w,i,j):
    x,l=slot(i);y,k=slot(j)
    return w[x]==l and (x==y or w[y]==0)
sizes=[4,4,3]
words=list(product(*(range(k) for k in sizes)))
signals=[];turn=Counter();degs=Counter()
for w in words:
    n=sum(t>0 for t in w)
    v=tuple(sum(s[k] for i,s in enumerate(sig) if moves(w,i,i)) for k in K)
    signals.append((n,v))
    turn[n]+=1
    deg=sum(moves(w,i,j) for i,t in enumerate(P) for j in t['flip'])
    assert deg<=3*n
    degs[n]=max(deg,degs[n])
smax={n:max(sum(map(abs,v)) for r,v in signals if r==n) for n in range(4)}
print('port states by count',turn,'max field degree',degs,'max absolute sign sum',smax)
assert smax=={0:0,1:3,2:4,3:5}
share=[0,0,4,6]
for (i,v),(j,w) in product(signals,repeat=2):
    if i==j==1:continue
    for g in K:assert abs(sum(v[(k+g)%3]*w[k] for k in K))<=share[i]+share[j]
clocks=Counter()
for w in product(range(4),repeat=4):
    n=4-w.count(0)
    deg=sum(moves(w,i,(i+t)%12) for i in range(12) for t in (-1,1))
    assert deg<=2*n and (n!=1 or deg==2)
    clocks[n]=max(deg,clocks[n])
# Cost change for ports first, then their clocks. Includes all occupations.
for n in range(5):
    worst=1000
    for tup in product(range(4),repeat=4):
        if n==1 and tup==(1,1,1,1):continue
        gain=sum(20*(s-1)**2-smax[s]*n-share[s]-(s+1)-3*(s-1) for s in tup if s!=1)
        if n!=1:gain+=20*(n-1)**2-15*abs(n-1)-2*n
        assert gain>=1,(n,tup,gain)
        worst=min(worst,gain)
    print('clock count',n,'max degree',clocks[n],'minimum guaranteed repair saving',worst)
assert src['arms']==dict(A1=[1,0],B1=[-1,0],A2=[0,1],B2=[0,-1])
frames={'A':[0,1,2],'B':[0,1,2]}
orig=[[j,j] for j in K]
arms=list(src['arms']);rot=Counter()
for i,t in enumerate(C):
    assert t['slot']==slot(i)
    u=C[(i+1)%12];gate=t['gate']
    p={'A':[0,1,2],'B':[0,1,2]}
    size=1+int(t['slot'][0]!=u['slot'][0])
    if len(gate)==3:
        s,x,y=gate;x=int(x);y=int(y);p[s][x],p[s][y]=y,x
        frames[s]=[p[s][v] for v in frames[s]];size+=2
    elif gate in arms:rot[gate]+=1;size+=2
    else:assert gate=='-'
    assert size<=3
    assert sorted([p['A'][x],p['B'][y]] for x,y in t['through'])==sorted(u['through'])
    for g,j in product(arms,K):
        assert p[g[0]][t['contact'][g][j]]==u['contact'][g][(j+(gate==g))%3]
assert C[0]['through']==orig and all(row==[0,1,2] for row in C[0]['contact'].values())
assert rot==dict.fromkeys(arms,1) and frames['A']==frames['B']==[1,2,0]
nwrong=0
for s,t,g,j,a in product(C,C,K,K,'12'):
    u=int(s['gate']=='A'+a);v=int(t['gate']=='B'+a)
    assert (j+v+(g+u-v))%3==(j+g+u)%3
    nwrong+=(j+v+(g+u+v))%3!=(j+g+u)%3
print('all controls and support bounds, +/+ errors',nwrong)
assert nwrong==216
# Pauli incidence on one complete cell with both free trits.
def rank(rows):
    piv={}
    for u in rows:
        while u:
            k=u.bit_length()
            if k not in piv:piv[k]=u;break
            u^=piv[k]
    return len(piv)
bit=lambda k:1<<k
def zz(i,a):return ((1,2,3)[a])<<(24+2*i)
hist=Counter()
for a,b in product(K,repeat=2):
    ps=[];graph=[]
    for j,l in product(range(6),K):
        flip=[3,2,1][l]
        ps.append((flip<<(2*j))^zz(j,(l+1)%3))
        graph.append(bit(3*j+l)^bit(3*j+(l+1)%3))
    for d,g in enumerate([0,a,b]):
        for j in K:
            x=(j+g)%3;y=j+3
            start=3*x+d;end=3*y+d
            if d:
                w=3*(d-1)+j
                l=12+2*w
                ps.extend([zz(x,d)^bit(24+l),bit(l),3<<(24+l),bit(l+1),zz(y,d)^bit(25+l)])
                path=[start]+list(range(18+4*w,22+4*w))+[end]
            else:
                ps.append(zz(x,d)^zz(y,d));path=[start,end]
            graph.extend(bit(x)^bit(y) for x,y in zip(path,path[1:]))
    sym=[sum((((x>>24)&y).bit_count()+((y>>24)&x).bit_count())%2<<j for j,y in enumerate(ps)) for x in ps]
    gram=[sum(((x&y).bit_count()%2)<<j for j,y in enumerate(graph)) for x in graph]
    h=1 if a or b else 3
    assert sym==gram and rank(sym)==42-2*h and rank(ps)==51-6-h
    hist[rank(ps),rank(sym)]+=1
print('one cell Pauli rank, commutator rank histogram',hist)
# Count signed holonomy orbits via simultaneous conjugation and constant sections.
def mul(v,w):return tuple(v[abs(i)-1]*(1 if i>0 else -1) for i in w)
group=[tuple((-1)**mask[j]*((j+k)%3+1) for j in K) for mask,k in product(product(range(2),repeat=3),K)]
inverse={a:next(b for b in group if mul(a,b)==(1,2,3)) for a in group}
def trans(s,a):return mul(mul(s,a),inverse[s])
orb={min((trans(s,a),trans(s,b)) for s in group) for a,b in product(group,repeat=2) if mul(a,b)==mul(b,a)}
keep=[(a,b) for a,b in orb if not any(any(v) and mul(v,a)==mul(v,b)==v for v in product([-1,0,1],repeat=3))]
assert len(orb)==56 and len(keep)==35
print('flat before and after physical projection',len(orb),len(keep),Counter((abs(a[0]),abs(b[0])) for a,b in keep))
