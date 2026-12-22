"""Independent decoding. Read the block file, eliminate physical intermediates,
then compare the resulting accepted disk with the categorical loop tensor."""
import json,measure
measure.begin()
from pathlib import Path
from itertools import product
from collections import Counter
from fractions import Fraction as Q
from flint import fmpq_poly as P,fmpq
C=json.loads(Path('results/r8_cell.json').read_bytes())
assert C['version']=='A144.1' and C['clock_qubits']==348
O=P([1]);Z=P();t=P([0,1]);M=t**4+t*t-1;d=t*t+1;D=1+d*d
def field(a):return P([fmpq(x) for x in a])
def f(q):return fmpq(str(q))
def inv(x):
    g,y,_=x.xgcd(M);assert g==1
    return y%M
def interval(a):
    # Bound a(t) at the positive root, without a floating point sign decision.
    x=Q(786151377,10**9);y=x+Q(1,10**9)
    assert x**4+x*x<1<y**4+y*y
    terms=[Q(str(a[j])) for j in range(4)]
    return (sum(c*(x if c>0 else y)**j for j,c in enumerate(terms)),
            sum(c*(y if c>0 else x)**j for j,c in enumerate(terms)))
bits=(0,1)
def cube(n):return list(product(bits,repeat=n))
def dist(s,z):return sum(a!=int(b) for a,b in zip(s,z))
def tab(a,b,c,e):return ((a,b),(c,e))
def mat(a):return tab(*map(field,a))
def identity(x):return tab(x,Z,Z,x)
def mm(x,y):return tuple(tuple(sum((u*v for u,v in zip(r,c)),Z)%M for c in zip(*y)) for r in x)
def add(x,y):return tuple(tuple((a+b)%M for a,b in zip(u,v)) for u,v in zip(x,y))
def neg(x):return tuple(tuple(-a for a in row) for row in x)
def comp(x):return add(identity(O),neg(x))
def hermunit(x):return x[1][0]==x[0][1] and mm(x,x)==identity(O)
F=tab(t*t,t,t,-t*t)
# Check all readouts and recouplings from the actual template parameters.
templates=C['templates'];decoded={};masses={}
for name,T in templates.items():
    gate='directions' in T
    n={'vertex':3,'equal':2,'move4':4,'move2':2}[name]
    decoded[name]={}
    if not gate:
        assert len(T['weights'])==2**n
        assert (Q(T['offset']),Q(T['slope']))==(1,2)
        assert [s for s,_ in T['weights']]==[''.join(map(str,w)) for w in cube(n)]
        for w in cube(n):
            diag=Q(T['ends']);norm=Q()
            for s,h in T['weights']:
                assert len(s)==n and set(s)<=set('01')
                # actual coefficient h*val and hopping -h
                val=Q(T['offset'])+Q(T['slope'])*dist(w,s)
                assert Q(h)*val>=1
                norm+=1/val**2
                diag-=Q(h)/val
            assert diag==int(sum(w)==1)
            decoded[name][w]=1-int(diag)
            assert masses.setdefault(name,norm)==norm
        continue
    assert len(T['directions'])==2**n
    assert Q(T['scale'])==4
    assert (Q(T['offset']),Q(T['slope']))==(Q(3,2),2)
    assert [s for s,*_ in T['directions']]==[''.join(map(str,w)) for w in cube(n)]
    assert T['leaves']==[[u,v,u*v] for u,v in product((1,-1),repeat=2)]
    for w in cube(n):
        # Pauli coordinates for the two self energies / the cross entry.
        # For each z separately use the algebra a + b*r, r^2=g.
        sch=[ [Z,Z,Z] for j in bits ]
        gram=[ [Z,Z,Z] for j in bits ]
        for s,mx,mz,g in T['directions']:
            assert len(s)==n and set(s)<=set('01')
            x,z,g=map(field,(mx,mz,g))
            assert (x*x+z*z-g)%M==0
            lo,hi=interval(g);assert lo>0 and hi<9,(name,s,lo,hi)
            v=Q(T['offset'])+Q(T['slope'])*dist(w,s)
            assert v>=Q(3,2)
            q=f(v);den=q*q-1
            # (weight * inverse and inverse squared, respectively).
            for j in bits:
                for accum in [sch,gram]:
                    ca=[Z]*3;cb=[Z]*3
                    for u,b,p in T['leaves']:
                        assert abs(u)==abs(b)==abs(p)==1
                        # D^-1 = (vI+u*r*(xX+zZ)/g)/(v^2-1)
                        if accum is sch:
                            I=q/den
                            U=inv(g)*u/den
                            h0=f(Q(T['scale'])/4);h1=f(Q(p,4))
                        else:
                            I=(q*q+1)/den**2
                            U=inv(g)*2*q*u/den**2
                            h0=1;h1=0
                        for k,(a,c) in enumerate([(O*I,Z),(Z,U*x),(Z,U*z)]):
                            ca[k]+=(a*h0+c*h1*g)*b**j
                            cb[k]+=(a*h1+c*h0)*b**j
                    for k in range(3):
                        assert not cb[k]%M
                        accum[j][k]=(accum[j][k]+ca[k])%M
        assert sch[0]==[O*(f(T['ends'])-1),Z,Z]
        assert gram[1]==[Z,Z,Z] and gram[0][1:]==[Z,Z] and not gram[0][0].degree()
        norm=Q(str(gram[0][0][0]))
        assert masses.setdefault(name,norm)==norm
        e,x,z=sch[1]
        U=tab(e+z,x,x,e-z)
        assert hermunit(U)
        # Verify the printed extension even in the sectors the final disk rejects.
        X=tab(Z,O,O,Z);sgn=tab(O,Z,Z,-O)
        assert U==(F if all(w) else sgn if not any(w)
                   else X if n==2 or w[0:2]==tuple(1-i for i in w[2:])
                   else neg(sgn))
        decoded[name][w]=U
print('Schur and Gram identities for all 32 control words. Squared leaf norms:',{k:str(v) for k,v in masses.items()})
# Sew the triangular lattice, identifying physical edges by unordered endpoint sets.
sixdirs=[(1,0),(0,1),(-1,1),(-1,0),(0,-1),(1,-1)]
assert C['D']==list(map(list,sixdirs[1:]+sixdirs[:1]))
def unpack(w):
    a,b=w[1:].split('_')
    assert w[0]=='e'
    return frozenset(tuple(map(int,p.split(','))) for p in [a,b])
a=[frozenset([v,sixdirs[(j+1)%6]]) for j,v in enumerate(sixdirs)]
b=[frozenset([(0,0),v]) for v in sixdirs[1:]+sixdirs[:1]]
S=a+b
assert len(set(S))==12
def trans(w,x,y):return frozenset((u+x,v+y) for u,v in w)
for i,j in product(range(-2,3),repeat=2):
    if (i,j)==(0,0) or (i,j) in sixdirs:continue
    assert not set(b)&{trans(w,i,j) for w in S}
    assert not set(S)&{trans(w,i,j) for w in b}
groups=Counter();pieces=[];allowed=[];head=24
for op,j,w,(lo,hi) in C['blocks']:
    indices=tuple(S.index(unpack(u)) for u in w)
    assert len(set(indices))==len(indices)
    key=op+str(len(w)-1) if op=='move' else op
    assert lo==head and hi-lo=={'move4':64,'move2':16,'equal':4,'vertex':8}[key]
    head=hi
    if op=='move':
        assert j==len(pieces) and indices[-1]>=6
        intended=(11,0 if j==0 else 5+j,1+j,7+j,6+j) if j<4 else (5,11,10)
        assert indices==intended
        pieces.append((indices,decoded[key]))
    else:
        assert j in [0,5] and (j==0)==(op=='vertex')
        h=groups[key]
        assert indices==((h,6+(h-1)%6,6+h) if j==0 else (5,9))
        allowed.append((j,indices,decoded[key]))
    groups[key]+=1
assert head==348 and len(pieces)==5 and groups==dict(vertex=6,equal=1,move4=4,move2=1)
assert C['checks'] and len(C['checks'])==2
last=[]
for j,w,q in C['checks']:
    assert j==5
    H=mat(q);assert mm(H,H)==H and H[1][0]==H[0][1]
    assert S.index(unpack(w))==10+len(last)
    assert H==(tab(Z,Z,Z,O) if not last else comp(mm(identity(inv(D)),tab(O,d,d,d*d))))
    last.append(((S.index(unpack(w)),),{():comp(H)}))
print('geometry, 324 intermediate positions and tests verified')
def inc(v,i,a):
    u=(v.get(i,Z)+a)%M
    if u:v[i]=u
    else:v.pop(i,None)
def circuit(a,vec,ops):
    for ids,blocks in ops:
        nxt={};k=ids[-1]-6
        assert 0<=k<6
        for w,h in vec.items():
            m=blocks[tuple((a+w)[l] for l in ids[:-1])]
            for j in bits:
                if m[j][w[k]]:inc(nxt,w[:k]+(j,)+w[k+1:],m[j][w[k]]*h)
        vec=nxt
    return vec
def read(a,b,j):return all(B[tuple((a+b)[k] for k in I)] for h,I,B in allowed if h==j)
def ok(x,y,z):return x+y+z!=1
def rec(x,y,z,o,p,q):
    if not (ok(x,y,p) and ok(p,z,o) and ok(y,z,q) and ok(x,q,o)):return Z
    return F[p][q] if x*y*z*o else O
W=cube(6)
def valid(a,b):return all(ok(b[j-1],a[j],b[j]) for j in range(6))
def loop(a,b):
    if not valid(a,b):return {}
    v={b:O}
    for r in W:
        value=d
        for j in range(6):
            value=value*rec(1,b[j-1],a[j],r[j],r[j-1],b[j])%M
            if not value:break
        if value:inc(v,r,value)
    return v
cnt=Counter();ranks=Counter()
for a0 in W:
    P0={w:loop(a0,w) for w in W}
    tr=Z
    for w in W:
        col=P0[w];tr+=col.get(w,Z)
        assert read(a0,w,0)==valid(a0,w)
        # Full pullback of terminal projector R, even on bad inputs.
        out=circuit(a0,{w:D%M},pieces)
        out={x:y for x,y in out.items() if read(a0,x,5)}
        val=circuit(a0,circuit(a0,out,last),pieces[::-1])
        cnt['nonzero invalid before guard']+=int(bool(val) and not valid(a0,w))
        assert (val if read(a0,w,0) else {})==col,(a0,w,col,val)
        assert {x:y for x,y in val.items() if read(a0,x,0)}==col
        sq={}
        for u,y in col.items():
            assert P0[u][w]==y
            for r,v in P0[u].items():inc(sq,r,y*v)
        assert sq=={u:y*D%M for u,y in col.items()}
        cnt['valid' if valid(a0,w) else 'invalid']+=1
        cnt['nonzero guarded entries']+=len(col)
    tr=tr*inv(D)%M
    assert tr.degree()<=0 and tr[0].denominator==1
    ranks[int(tr[0])]+=1
print('64 exteriors. D RQ = D QR = Q(I+dX)Q. Both orders and squared projector checked.',dict(cnt),'ranks',dict(ranks))
assert cnt=={'nonzero invalid before guard':1221,'valid':322,'invalid':3774,'nonzero guarded entries':1836}
assert ranks=={0:6,1:36,2:15,3:6,5:1}
# Adjacent plaquettes with a shared vertical edge, in opposite local orientations.
def strip(w,A,B):
    l,a,h,b,r=w
    return {(A,a,m,b,B):v for m in bits if (v:=rec(1,l,a,m,A,h)*rec(1,h,b,B,m,r)%M)}
def turn(w):return (w[3],w[4],w[2],w[0],w[1])
def pair(w,s,first):
    terms={w:O}
    for side in [first,1-first]:
        res={}
        fn=turn if side else (lambda x:x)
        for x,h in terms.items():
            for y,k in strip(fn(x),*s[side]).items():inc(res,fn(y),h*k)
        terms=res
    return terms
total=0
for w in cube(5):
    for ends in product(cube(2),repeat=2):
        h=pair(w,ends,1)
        assert h==pair(w,ends,0)
        total+=len(h)
print('512 strip comparisons passed with',total,'entries')
assert total==82
