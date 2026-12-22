"""Independent reader for the six-ion stencil. Build a vertex, its incoming edges
and the neighbouring face actions, with no reference to the A252 generator."""
import measure
measure.begin()
import json
from collections import Counter,defaultdict
from fractions import Fraction as F
from itertools import product
from math import prod
from pathlib import Path
import sympy as s

r=json.loads(Path('results/phys3_pairs.json').read_bytes())
assert (r['d'],sorted(r['sites']),r['scales'])==(4,['f0','f1','h','q0','q1','v'],dict(D='1',t='lambda',j='lambda^2'))
X=s.Matrix([[0,1],[1,0]])
Z=s.diag(1,-1)
Y=s.I*X*Z
I=s.eye(2)
p={'I':I,'X':X,'Y':Y,'Z':Z}
tensor=s.kronecker_product
m={name:sum((c*tensor(p[u],p[v]) for c,(u,v) in axis['words']),s.zeros(4))/s.sqrt(axis['norm2'])
   for name,axis in r['axes'].items()}
for a in m:
    assert m[a].H==m[a]
    if a!='flip':assert m[a]**2==s.eye(4)
assert [m[k] for k in ['z','zt','xt','zxt','flip']]==[tensor(Z,I),tensor(I,Z),tensor(I,X),tensor(Z,X),tensor(X,(I+Z)/2)]
for i in range(2):
    for c,h in [('x',X),('z',Z)]:assert m[c+str(i)]==tensor(I,h) if i else m[c+str(i)]==tensor(h,I)
gamma=[tensor(X,I),tensor(Y,I),tensor(Z,X),tensor(Z,Y)]
Q=prod(gamma)
assert Q==m['Q']
for j,(a,b) in enumerate([(1,0),(0,1),(1,-1),(1,1)]):
    assert m[str(j+1)]==(a*gamma[j]+s.I*b*Q*gamma[j])/s.sqrt(a*a+b*b)
S=s.zeros(16)
for i,j in product(range(4),repeat=2):S[4*i+j,4*j+i]=1
assert S**2==s.eye(16) and S.trace()==4
assert (s.eye(16)+S).rank()==10 and (s.eye(16)-S).rank()==6
assert (tensor(m['1'],m['1'])*S).trace()==4  # nonzero fully supported component
print('single star, swap +,- multiplicities 10,6 and XI x XI coefficient 1/4')
assert (X*Y+Y*X)==s.zeros(2) and (X*Y)[0,0]==s.I
assert (X*(I-Z)/2)[:,0]==s.zeros(2,1)
print('A263 upper transition kills the low doublet, A264 ordered overlaps +i,-i')

rows=r['rows']
assert len(rows)==46 and sum(len(row)==4 for row in rows)==38
assert {abs(c) for c,d,*tail in rows if d=='j'}=={1,2}
assert all(len(tail) in (1,2) and (d=='j' or abs(c)==1) and all(a in m for q,u,v,a in tail)
           for c,d,*tail in rows)
N=6
pts=list(product(range(N),repeat=2))
def move(v,h,n=1):return tuple((x+n*int(i==h))%N for i,x in enumerate(v))
def qo(v,a,p):return ('q'+str(a),*v,str(p))
def link(v,h,a):return ('hv'[h],*v,a)
def face(v,j,c):return ('f'+str(j//2),*v,c+str(j%2))
def bd(v):return [(v,0),(move(v,0),1),(move(v,1),0),(v,1)]
actual=Counter()
for v in pts:
    for c,d,*tail in rows:
        actual[d,tuple(sorted((q,(v[0]+x)%N,(v[1]+y)%N,a) for q,x,y,a in tail))]+=c
expected=Counter()
def put(c,d,*t):expected[d,tuple(sorted(t))]+=c
for v in pts:
    for j in range(4):
        put(-1,'D',face(v,j,'x'))
        for k,(w,h) in enumerate(bd(v)):
            put(1 if j==k else -1,'D',face(v,j,'z'),link(w,h,'z'))
    for a in range(2):put(2,'j',qo(v,a,'Q'))
    for h in (0,1):
        t=move(v,h)
        put(-1,'D',link(v,h,'zt'))
        put(-1,'j',link(v,h,'flip'),link(move(v,h,-1),h,'flip'))
        for i,u in enumerate((v,t)):
            j=1+i+2*h
            put(-1,'j',qo(u,0,j),qo(u,1,j))
            for a in (0,1):
                put((-1)**(1+a),'t',qo(u,a,j),link(v,h,('xt','zxt')[i]))
        for a,b in product(range(2),repeat=2):
            put(-1,'j',qo(v,a,1+2*h),qo(t,b,2+2*h))
assert actual==expected
print('46 rows, 38 pairs, all',len(actual),'translated terms agree on the 6x6 test')
# Act with one frame change at the origin, including permutations of face slots.
def incident(v,h):return (0,0) in (v,move(v,h))
H=s.ones(4)-2*s.eye(4)
frames={}
for v in pts:
    frames[v]=H*s.diag(*[(-1)**incident(u,h) for u,h in bd(v)])*H.T/4
    assert frames[v]**2==s.eye(4) and sum(abs(x) for x in frames[v])==4
new=Counter()
for (d,ops),c in actual.items():
    t=[]
    for q,x,y,a in ops:
        v=x,y
        if q.startswith('q') and v==(0,0):q='q'+str(1-int(q[1]))
        if q.startswith('f'):
            j=2*int(q[1])+int(a[1])
            k=next(l for l in range(4) if frames[v][j,l])
            if a[0]=='z':c*=int(frames[v][j,k])
            q,x,y,a=face(v,k,a[0])
        if q in ('h','v'):
            if a in ('z','zxt') and incident(v,int(q=='v')):c*=-1
            if a in ('xt','zxt') and v==(0,0):c*=-1
        t.append((q,x,y,a))
    new[d,tuple(sorted(t))]+=c
assert actual==new
print('microscopic Gauss invariance by scale. In particular it survives the change of the two drive rows')
# Read the two transmissions and rungs in each of the 64 assignments.
for h in (0,1):
    v=(0,0)
    for z,x,y,a,b in product((-1,1),repeat=5):
        vals={link(v,h,'xt'):1,link(v,h,'zxt'):z}
        for i,w in enumerate([v,move(v,h)]):
            for l in (0,1):vals[qo(w,l,1+i+2*h)]=((x,y),(a,b))[i][l]
        terms=Counter()
        for (d,ops),c in actual.items():
            if all(k in vals for k in ops):terms[d]+=c*prod(vals[k] for k in ops)
        pair=x*a+y*b if z==1 else x*b+y*a
        assert terms['j']-F(terms['t']**2,2)==-2-2*pair
print('64 signed routing tests through degree two')
border={v:set(bd(v)) for v in pts}
by=defaultdict(list)
for v in pts:
    for h in (0,1):
        e=(v,h)
        by['one'].append({e})
        by['opposite'].append({e,(move(v,h,-1),h)})
    by['NE'].append({(v,0),(v,1)})
matching={(v,0) for v in pts if v[0]%2==0}
for name,pairs in by.items():
    seen=defaultdict(list)
    for edges in pairs:
        seen[frozenset(v for v,b in border.items() if len(edges&b)%2)].append(edges)
        if name=='opposite':
            assert len(edges&matching)==int(next(iter(edges))[1]==0)
    assert {len(x) for x in seen.values()}==({2} if name=='opposite' else {1})
    if name=='opposite':
        assert {frozenset(a^b) for a,b in seen.values()}=={frozenset((w,h) for w in pts for h in (0,1) if v in (w,move(w,h))) for v in pts}
    print(name,len(pairs),'moves',len(seen),'syndromes, multiplicities',set(map(len,seen.values())))
print('matching flips just the horizontal drive sign. A259 vertical gradient rank',N*(N-1))
