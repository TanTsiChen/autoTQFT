"""A73-A74. Export the full 98-site pair-projector model and verify it.
No spectrum calculation. All amplitudes are in Q(i)[t]/(t^4+t^2-1)."""
import measure
measure.begin()
from r3_terms import *
from r3_a23 import (F,U2,dims,bare,clean,line,x,lower,top,toggle,
                    valid,symbol,d,D,apply)
from r4_planes import check
from types import SimpleNamespace
from fractions import Fraction as Q
import re

I=ident(4)
O=scale(I,0)
def sub(a,b):return plus(a,scale(b,-1))
def negative(A):return scale(sub(I,A),Z(1)/2)
def proj(A):
    assert adj(A)==A and mul(A,A)==A
def unitary(A):assert mul(adj(A),A)==ident(len(A))

# Two lines in the projective plane for each joint sector.
M=[(Z(),Z(1),ii),(Z(-1),Z(1),Z()),(ii,Z(1),Z())]
h=(Z(1)-ii)/2
N=[(Z(-1),Z(),Z(1)),(-h,Z(1),h.bar()),(-h,Z(1),-h)]
cost,td,L,R,X,B=check(ii,Z(1),-ii,-ii)
assert L==M and R==N and cost==14
for u in M+N:assert sum(y*y.bar() for y in u)==2
for k,(tr,det) in enumerate(td):
    # pivots of the measured quadratic form on the two fork errors.
    l,n=M[k//3],N[k%3]
    p=sum(z*z.bar() for z in (l[1],n[1]))/2
    p=Q(str(p.r[0]))
    assert p>Q(1,32) and det-Q(1,32)*(tr-p)-Q(1,10)*p+Q(1,320)>=0
print('9 joint sectors, unitary arms and lower bound diag(1/32,1/10) passed')
def blocks(a,x,b):
    return [[Z()]*4+a[j]+x[j]+b[j] for j in range(4)]
def linear(coeff,ps):
    out=O
    for k,A in zip(coeff,ps):out=plus(out,scale(A,k))
    return out
def controlled(P,T):
    return plus(kron(sub(I,P),I),kron(P,T))
def joint(Ps,Ts,U):
    return sum_matrix([scale(kron(P,T),U[i][j]) for i,P in enumerate(Ps) for j,T in enumerate(Ts)])
def sum_matrix(terms):
    m=terms[0]
    for k in terms[1:]:m=plus(m,k)
    return m
P=[diag([1,0,0,0]),diag([0,0,0,1]),diag([0,1,1,0])]
T=[sub(sub(I,negative(F)),negative(top)),negative(F),negative(top)]
for U in P+T:proj(U)
V=linear([Z(1),Z(1),ii],T)
unitary(V)
Xa,Ba=joint(P,T,X),joint(P,T,B)
for U in (Xa,Ba):unitary(U)
plain=mul(controlled(P[1],F),controlled(P[2],top))
assert Ba==mul(kron(I,V),plain)
assert len({tuple(str(y.r) for y in v) for v in [[Z(1)]*3,[Z(1),Z(-1),Z(1)],[Z(1),Z(1),Z(-1)]]})==3

# Full wall. Reuse the certified A70 exclusions/transfers and readouts via a
# prefix of the triples, relocating the last gate and replacing the stem ratios.
source=json.loads(Path('results/r4_fib110.json').read_bytes())
def keep(s):return not s[0] in 'pq' or int(s[1:])<=30
basis={s:v for s,v in source['basis'].items() if keep(s) and (s[0]!='s' or int(s[1:])<=31)}
clock=[s for s in basis if s[0] in 'kpqs']
assert len(clock)==94
entries=[]
def record(sites,L,strength):
    assert len(sites) in (1,2) and len(set(sites))==len(sites)
    assert len(L[0])==4**len(sites)
    H=mul(adj(L),L)
    w=Z(strength.numerator)/strength.denominator
    assert adj(H)==H and mul(H,H)==scale(H,w) and raw(H)
    entries.append(dict(support=sites,rows=len(L),factor=raw(L),strength=str(strength)))
def restore(r):
    m=[[Z() for j in range(4**len(r['support']))] for i in range(r['rows'])]
    for k,(a,b) in r['factor'].items():
        i,j=map(int,k.split(','))
        def decode(v):return sum((poly(1)*Q(c).numerator/Q(c).denominator*T0**l for l,c in enumerate(v)),poly(0))
        m[i][j]=Z(decode(a),decode(b))
    return m
T0=Poly([0,1])
stem={('k1','t1'):4,('k1','k2'):4,('k2','t2'):3,('k2','k3'):1}
for t in source['entries']:
    sites=t['support']
    if sites[0].startswith('s') and sites[1][0] in 'ab':
        if t['rows']!=16:continue
        assert sites[0]=='s35'
    if sites[0]=='q34' and sites[1]=='s35' or sites[0]=='s35':
        sites=['q30' if s=='q34' else 's31' if s=='s35' else s for s in sites]
    elif not all(keep(s) for s in sites):continue
    L0=restore(t)
    strength=Q(t['strength'])
    if strength==Q(10,9):
        a=stem[tuple(sites)]
        L0=[[Z(-1)/a if z==Z(-1)/3 else z for z in row] for row in L0]
        strength=1+Q(1,a*a)
    assert all(s in basis for s in sites)
    record(sites,L0,strength)

# Build the data forks in chronological order. For the post-switch fork take
# both target coefficients on the right by V^dagger to remove the output phase.
g=SimpleNamespace(labels={})
outgoing={}
slots=[]
def add(c,levels,k,H,undo=False):
    j=len(slots)+1
    site='s'+str(j)
    if levels is None:
        L1=blocks(*(linear(v,P) for v in zip(*M)))
        L2=blocks(*(linear(v,T) for v in zip(*N)))
        U,W=Xa,Ba
        logical=plain
        assert k[0]=='b' and c[0]=='b'
    else:
        Zc=diag([int(i in levels) for i in range(4)])
        A=sub(I,scale(Zc,2))
        C=scale(plus(I,H),Z(1)/2)
        D0=negative(H)
        L1=blocks(scale(A,-1),I,O)
        U=kron(A,I)
        logical=controlled(Zc,H)
        W=logical
        if undo:
            C,D0=mul(C,adj(V)),mul(D0,adj(V))
            W=mul(logical,kron(I,adj(V)))
            assert slots[-1][1:]==(k,True)
        L2=blocks(scale(C,-1),scale(D0,-1),I)
    unitary(U);unitary(W);unitary(logical)
    assert not k.startswith('a')
    for wire,L in ((c,L1),(k,L2)):
        assert mul(L,adj(L))==scale(I,2)
        # Check the null constraints after tensoring the spectator and
        # substituting both physical 16-dimensional arm transports.
        result=[]
        for pos,A in enumerate((ident(16),U,W),1):
            Zk=[r[4*pos:4*pos+4] for r in L]
            result.append(mul(kron(Zk,I) if wire==c else kron(I,Zk),A))
        assert not raw(sum_matrix(result))
        record([site,wire],L,Q(2))
    if c.startswith('a'):
        assert all(r//4==v//4 for mat0 in (U,W) for r,row in enumerate(mat0) for v,y in enumerate(row) if y)
    assert all(not v.i for row in logical for v in row)
    g.labels[j]=(c,k,4,table(logical))
    outgoing[j]=(c,k,W)
    slots.append((c,k,levels is None))

one=(1,3)
for j in range(4):
    e,z='b'+str(j),'b'+str(j+1)
    pre=[('a'+str(j+1),one,'b5',toggle),('a0' if not j else 'b'+str(j-1),one,z,toggle),
         ('b5',(0,1,2),e,toggle)]
    for s in pre:add(*s)
    add(z,None,e,None)
    add(*pre[2],undo=True)
    if j<3:add(*pre[1])
    add(*pre[0])
for s in [('a5',one,'b3',lower),('b4',one,'b5',toggle),('b5',(2,3),'b4',lower),('a5',one,'b5',U2)]:add(*s)
assert len(slots)==31
assert [j+1 for j,s in enumerate(slots) if s[2]]==[4,11,18,25]
print('31 physical gate pairs of equations, including 4 joint gates and 4 phase cancellations')

# Recover the clock graph directly from the exported scalar rows. Pre-filter
# local LR0 words by the LR/FF lower bound. Recheck the rank-one flag block.
allowed=[]
hops=[]
for e in entries:
    S=e['support']
    if any(s[0] in 'ab' for s in S):continue
    if len(S)==2 and S[1].startswith('t'):continue
    L0=restore(e)
    words=[''.join(w) for w in product(*(basis[s] for s in S))]
    ids=tuple(clock.index(s) for s in S)
    if all(sum(map(bool,row))==1 for row in L0):
        allowed.append((ids,{words[next(i for i,v in enumerate(row) if v)] for row in L0}))
    else:
        assert len(L0)==1
        src=next(i for i,v in enumerate(L0[0]) if v and v!=1)
        dest=L0[0].index(Z(1))
        hops.append((ids,words[src],words[dest],Q(str(-L0[0][src].r[0]))))
for j in range(1,4):
    site='k'+str(j)
    ts=[e for e in entries if e['support']==[site,'t'+str(j)]]
    assert len(ts)==2
    ban0,h0=map(restore,ts)
    assert {r.index(Z(1)) for r in ban0}=={m for m in range(16) if (basis[site][m//4] in 'Lv')!=(m%4==j)}
    a=[Z()]*16
    a[8]=Z(-1)/[4,3,1][j-1]
    a[12+j]=Z(1)
    assert h0==[a]
    hops.append(((j-1,),'u','v',Q(1,[4,3,1][j-1])))
for j in range(1,31):
    site=clock.index('p'+str(j))
    assert ((site,site+1),'LR','FF',Q(1)) in hops
    assert all(any(idx==(k,site+2) and 'F0' in ban for idx,ban in allowed) for k in [site,site+1])
    allowed.append(((site,site+1,site+2),{'LR0'}))
    assert Q(2,3)*Q(5,3)>1
for j in range(1,32):
    site=clock.index('s'+str(j))
    for y in 'xb':hops.append(((site,),'a',y,Q(1)))
L=['']
for i,k in enumerate(clock):
    rows=[r for r in allowed if max(r[0])==i]
    L=[v for a in L for w in basis[k] for v in [a+w] if all(''.join(v[t] for t in ids) not in ban for ids,ban in rows)]
    assert len(L)<5000
seq=[w+'RR0'*30+'0' for w in ('uRR','vRR','LuR','LvR','LLu','LLv')]
for j in range(30):seq+=['LLL'+'LL0'*j+t+'RR0'*(29-j)+'0' for t in 'UR0 LRa LRx LRb FFa FFx FFb LU0'.split()]
seq+=['LLL'+'LL0'*30+t for t in 'axb']
assert len(L)==len(seq)==249 and set(seq)==set(L)
assert [j for j,w in enumerate(seq) if w[2]=='v']==[5]
assert [j for j,w in enumerate(seq) if w[-1]=='b']==[248]
parent=[-1,0,1,2,3,4]
for i in range(30):parent.extend(6+i*8+v for v in [-1,0,1,1,1,4,4,3])
parent.extend([245,246,246])
edges=set()
for j,w in enumerate(seq):
    assert tuple(c in 'Lv' for c in w[:3])==tuple(j>=s for s in (1,3,5))
    for ids,a,b,r in hops:
        u=''.join(w[i] for i in ids)
        if u not in (a,b):continue
        v=list(w)
        for k,l in zip(ids,b if u==a else a):v[k]=l
        k=seq.index(''.join(v))
        if u==b:continue
        assert j<k and (j,k) not in edges and r==Q(1,[1,4,4,3][k] if k<4 else 1)
        if parent[k]!=j:assert a=='LR' and k-j==3 and w[ids[1]+1] in 'xb'
        edges.add((j,k))
assert len(edges)==308 and all((parent[j],j) in edges for j in range(1,249))
for mask in product(range(2),repeat=3):
    keepers={i for i in range(249) if not any(s and i>=l for s,l in zip(mask,[1,3,5]))}
    assert 0 in keepers and all(parent[i] in keepers for i in keepers if i)
print('249 wall positions, 248 tree edges, 60 redundant flag hops and 8 exterior masks passed')

# Reverse the true circuit via adjoints of the recovered, phase-cancelled gates.
# Track exactly the clean inverse columns including the redundant last copy.
inverse_g=SimpleNamespace(labels={j:(c,k,4,table(adj(mul(kron(I,adj(V)),W)) if slots[j-1][2]
    else adj(mul(W,kron(I,V))) if j-1 in [4,11,18,25] else adj(W)))
    for j,(c,k,W) in outgoing.items()})
for j in g.labels: assert g.labels[j]==inverse_g.labels[j]
from r3_a23 import pull
words6=list(product((0,1),repeat=6))
count=legal=bad=0
for a in words6:
    z=pull(inverse_g,list(range(1,32)),a,True)
    for b in words6:
        col=z.get(b,{})
        if not valid(a,b):
            bad+=bool(col)
            continue
        legal+=1
        ref={}
        for y in words6:
            if not valid(a,y):continue
            q=d
            for j in range(6):q=q*symbol(1,b[j-1],a[j],y[j],y[j-1],b[j])%mod
            if b==y:q+=1
            if q:ref[y]=q
        assert col==ref
        count+=len(col)
assert (legal,count,bad)==(322,1836,1221)
print('legal columns, legal entries, invalid nonzero columns',legal,count,bad)
assert len(entries)==324
irrat=[t['support'] for t in entries if any(max(len(p) for p in z)>1 for z in t['factor'].values())]
assert len(irrat)==6
print('nonrational projector factors',irrat)
print('strengths',Counter(t['strength'] for t in entries),'pairs',len({tuple(sorted(t['support'])) for t in entries if len(t['support'])==2}))
out=dict(basis=basis,entries=entries,convention='Per translate sum J times L^dagger L divided by strength. Factor L uses the ordered basis on support, last index fastest. Zero-based sparse rows/columns and coefficients per FLAGSHIP_A23 section 8. Triangle labels are one-based as in section 1.')
Path('results/r4_fib98.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
