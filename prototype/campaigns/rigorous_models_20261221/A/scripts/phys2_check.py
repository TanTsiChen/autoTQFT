"""Read the Pauli-axis manifest. Independent integer resolvent of the 16-spin intermediate."""
import measure
measure.begin()
from pathlib import Path
from itertools import product, combinations
from collections import Counter
from math import prod,comb,isqrt
from fractions import Fraction as F
import sympy as s
import json
raw=json.loads(Path('results/phys2_pairs.json').read_text())
assert raw['d']==4 and len(set(raw['sites']))==6
assert {k:F(*v) for k,v in raw['scales'].items()}=={'D':1,'t':F(1,4),'j':F(1,16)}
X=s.Matrix([[0,1],[1,0]]); Y=s.Matrix([[0,-s.I],[s.I,0]]); Z=s.diag(1,-1)
p=dict(zip('IXYZ',(s.eye(2),X,Y,Z)))
k=s.kronecker_product
I=s.eye(4)
M={a:sum((c*k(p[u],p[v]) for c,(u,v) in r['words']),s.zeros(4))/s.sqrt(r['norm2'])
   for a,r in raw['axes'].items()}
assert all(A.H==A for A in M.values())
assert all(M[a]**2==I for a in M if a!='flip')
Q=-k(Z,Z)
for i,(g,c,d) in enumerate(zip([k(X,p['I']),k(Y,p['I']),k(Z,X),k(Z,Y)],[1,0,1,1],[0,1,-1,1]),1):
    assert M[str(i)]==(c*g+d*s.I*Q*g)/s.sqrt(c*c+d*d)
assert M['Q']==Q and M['flip']==k(X,s.diag(1,0))
cz=s.diag(1,1,1,-1)
for a,b in [('xt','zxt'),('z','z'),('zt','zt'),('flip','flip')]:
    assert cz*M[a]*cz==M[b]
assert M['zt']*M['flip']==M['flip'] and M['z']*M['flip']==-M['flip']*M['z']
for a,P in [('x',X),('z',Z)]:
    assert M[a+'0']==k(P,p['I']) and M[a+'1']==k(p['I'],P)
assert M['z']==M['z0'] and M['xt']==M['x1'] and M['zt']==M['z1'] and M['zxt']==M['z']*M['xt']
# Read the physical Hadamard signs without invoking the generator code.
boundary=[('h',0,0),('v',1,0),('h',0,1),('v',0,0)]
W=s.zeros(4)
rows=raw['rows']
for c,D,*terms in rows:
    assert 0<len(terms)<=2 and all(a[0] in raw['sites'] and a[3] in M for a in terms)
    if D=='D' and len(terms)==2:
        (name,x,y,axis),other=terms
        assert name[0]=='f' and (x,y)==(0,0) and axis[0]=='z' and other[-1]=='z'
        W[int(name[1])*2+int(axis[1]),boundary.index(tuple(other[:3]))]-=c
assert W==s.ones(4)-2*I and W*W.T==4*I
frames={}
for a in product([1,-1],repeat=4):
    C=W*s.diag(*a)*W.T/4
    if prod(a)==1:
        assert sum(abs(v) for v in C)==4 and C==C.T and C*C==I
        frames[a]=C
    assert sorted(abs(t) for t in W*s.Matrix(a))==([2]*4 if prod(a)==1 else [0,0,0,4])
for a,b in product(frames,repeat=2):
    assert frames[a]*frames[b]==frames[tuple(x*y for x,y in zip(a,b))]
# Physical terms under all local gauges (by translation) and C4. Keep each scale separate.
L=8
def canon(t,x,y,a):return (t,x%L,y%L,a)
def flipedge(t,x,y):
    dx,dy=((1,0) if t=='h' else (0,1))
    return (x%L,y%L)==(0,0) or ((x+dx)%L,(y+dy)%L)==(0,0)
def transform(sym,t,x,y,a):
    m=1
    if sym=='g':
        if t.startswith('q') and (x,y)==(0,0):t='q'+str(1-int(t[1]))
        if t in ('h','v'):
            if a in ('z','zxt') and flipedge(t,x,y):m*=-1
            if a in ('xt','zxt') and (x,y)==(0,0):m*=-1
        if t.startswith('f'):
            A=frames[tuple(1-2*int(flipedge(u,x+i,y+j)) for u,i,j in boundary)]
            r=int(t[1])*2+int(a[1])
            j=next(j for j in range(4) if A[r,j])
            t='f'+str(j//2)
            if a[0]=='z':m*=int(A[r,j])
            a=a[0]+str(j%2)
    if sym=='r':
        x,y=-y,x
        if t.startswith('q'):a={'1':'3','3':'2','2':'4','4':'1','Q':'Q'}[a]
        elif t=='h':t='v'
        elif t=='v':
            x-=1;t='h'
            a={'xt':'zxt','zxt':'xt'}.get(a,a)
        else:
            x-=1
            j=(int(t[1])*2+int(a[1])+1)%4
            t='f'+str(j//2);a=a[0]+str(j%2)
    return m,canon(t,x,y,a)
def signature(sym):
    sig=Counter()
    for i,j in product(range(L),repeat=2):
        for c,D,*terms in rows:
            local=[transform(sym,*canon(t,i+x,j+y,a)) for t,x,y,a in terms]
            sig[D,tuple(sorted(r for m,r in local))]+=c*prod(m for m,r in local)
    return sig
base=signature('i')
assert base==signature('g')==signature('r')
print('physical rows',len(rows),'on 8x8',len(base),'C4 and Gauss invariant, face group',len(frames))
# Link block via displaced z-field matrix elements with both signs of the switch.
for e,dx,dy,p1,p2 in [('h',1,0,'1','2'),('v',0,1,'3','4')]:
    for z,a,b,c,d in product([1,-1],repeat=5):
        m={('q'+str(l),i,j,n):w for i,j,n,u in [(0,0,p1,[a,b]),(dx,dy,p2,[c,d])] for l,w in enumerate(u)}
        m[e,0,0,'xt']=1;m[e,0,0,'zxt']=z
        m['q0',0,0,p2]=c;m['q1',0,0,p2]=d  # local rung translated to head
        pair=0; mediator=0
        for val,scale,*ops in rows:
            if not all(tuple(op) in m for op in ops):continue
            q=val*prod(m[tuple(op)] for op in ops)
            if scale=='t':mediator+=q
            if scale=='j':pair+=q
        target=a*c+b*d if z==1 else a*d+b*c
        assert pair-F(mediator**2,2)==-2-2*target
for i in range(2):assert [2,'j',['q'+str(i),0,0,'Q']] in rows
assert all([-1,'D',[t,0,0,a]] in rows for t,a in [('h','zt'),('v','zt')]+[('f'+str(j//2),'x'+str(j%2)) for j in range(4)])
print('64 simultaneous port assignments on two directions, routing and all local subtractions OK')
pairs={}
for i,j in product(range(L),repeat=2):
    for val,scale,*terms in rows:
        if terms[0][-1]!='flip':continue
        assert scale=='t' and val==-1
        links=frozenset(canon(t,i+x,j+y,a)[:3] for t,x,y,a in terms)
        plaquettes={(u,v) for u,v in product(range(L),repeat=2)
                    if sum(canon(t,u+x,v+y,'')[:3] in links for t,x,y in boundary)%2}
        assert len(plaquettes)==4
        pairs[links]=plaquettes
hits=[a^b for a,b in combinations(pairs,2) if pairs[a]==pairs[b]]
assert len(pairs)==2*L*L and len(hits)==L*L
assert set(hits)=={frozenset([('h',i,j),('v',i,j),('h',(i-1)%L,j),('v',i,(j-1)%L)]) for i,j in product(range(L),repeat=2)}
print('flat two-pair transitions',len(hits),'stars, plus returns',len(pairs))
# Independent rational computation. Multiply H_odd by sqrt(5) and take powers,
# eliminating each local h^2 first. Four distant faces give a degree-65 polynomial.
local=set()
for z in frames:
    for i,j in combinations(range(4),2):
        fields=[]
        for flip in ([],[i],[i,j]):
            fields.append(list(map(int,W*s.Matrix([a*(-1 if k in flip else 1) for k,a in enumerate(z)]))))
        local.add(tuple(sorted((abs(r),u*r,u==v) for u,r,v in zip(*fields))))
assert local=={((0,0,False),(0,0,False),(0,0,True),(4,8,True))}
def multiply(a,b):
    c=[0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b): c[i+j]+=x*y
    return c
poly=[0,1]
for j in range(0,13,2):
    for i in (0,2,4):
        A,B=85*i*i,5*j*j
        if A and B:poly=multiply(poly,[(A-B)**2,0,-2*(A+B),0,1])
        elif A+B:poly=multiply(poly,[-(A+B),0,1])
assert len(poly)==66
cert=json.loads(Path('results/phys2_coeff.json').read_text())
def moments(turn):
    r=[1]+[0]*65
    for field,uf,same in list(next(iter(local)))*4:
        # normalize by endpoint overlap. If flipped, <out|X|in>=1 and <out|in>=1/sqrt5.
        m1=1+uf if same or not turn else 5
        m=[(5*(1+field**2))**(i//2)*(m1 if i%2 else 1) for i in range(66)]
        r=[sum(comb(i,j)*m[j]*r[i-j] for j in range(i+1)) for i in range(66)]
    assert sum(a*b for a,b in zip(poly,r))==0
    # P(80)-P(t) divided by 80-t
    num=sum(poly[i]*sum(80**(i-1-j)*r[j] for j in range(i)) for i in range(1,66))
    den=sum(a*80**i for i,a in enumerate(poly))
    return F(num,den*(625 if turn else 1))
for name,w in [('return',moments(False)),('star',2*moments(True))]:
    assert [F(*a) for a in cert[name]]==[0,w,0,0]
    if name=='star':assert F(1,1000)**2<5*w*w<F(1,900)**2
    print('integer recurrence degree 65 recovered',name,'coefficient, sign',w>0)
