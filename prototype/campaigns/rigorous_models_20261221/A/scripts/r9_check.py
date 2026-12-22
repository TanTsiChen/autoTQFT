"""Independent reader of the physical terms and row certificate, without generator imports.
All amplitudes lie in Q[t]/(t^4+t^2-1). Verify the loop by direct contraction.
"""
import json,measure
from pathlib import Path
from itertools import combinations,product
from collections import defaultdict,Counter
from fractions import Fraction as Q
from flint import fmpq_poly as P,fmpq
measure.begin()
R,H=[json.loads(Path('results/r9_'+s+'.json').read_bytes()) for s in ('rows','pairs')]
t=P([0,1]);M=t**4+t*t-1
O=P([1]);Z=P();d=1+t*t;D=(1+d*d)%M
def poly(x):return x if isinstance(x,P) else P([fmpq(str(x))])
def inv(x):
    g,r,_=x.xgcd(M)
    assert g==1
    return r%M
def cube(n):return list(product(range(2),repeat=n))
def mat(a,b,c,e):return ((a,b),(c,e))
def plus(a,b):return tuple(tuple((x+y)%M for x,y in zip(r,s)) for r,s in zip(a,b))
def scale(a,k):return tuple(tuple((x*k)%M for x in row) for row in a)
def mm(a,b):return tuple(tuple(sum((x*y for x,y in zip(row,col)),Z)%M for col in zip(*b)) for row in a)
def transpose(a):return tuple(zip(*a))
I=mat(O,Z,Z,O);zero=mat(Z,Z,Z,Z);X=mat(Z,O,O,Z);Z0=mat(O,Z,Z,-O)
F=mat(t*t,t,t,-t*t)
axis={'X':X,'Z':Z0,'F':F,'D':plus(scale(mat(O,d,d,d*d),2*inv(D)),scale(I,-1))}
def project(V,sign):return scale(plus(I,scale(axis[V],sign)),fmpq(1,2))
for T in axis.values():assert mm(T,T)==I and T==transpose(T)
directions=[[0,1],[-1,1],[-1,0],[0,-1],[1,-1],[1,0]]
assert R['directions']==directions and H['directions']==directions[:3]
assert R['clock']==H['clock']==124 and Q(R['mu'])==Q(1,128) and Q(H['constant'])==3+Q(1,128)
assert H['version']=='A164.pairs.1' and R['version']=='A164.rows.1'
# Use identity and Pauli traces to read every field. Remove the positive rows
# from the flat file. Independently evaluation-expand the number and bond rules.
T={}
for op,a,b,k in H['terms']:
    assert (op,a,b) not in T and 0<=a<124 and 0<=k<len(H['coefficients'])
    c=P(list(map(fmpq,H['coefficients'][k])))
    assert c and c.degree()<=3
    T[op,a,b]=c
assert set(row[3] for row in H['terms'])==set(range(len(H['coefficients'])))
def remove(op,a,b,x):
    if op in ('NN','T') and b<a:a,b=b,a
    k=op,a,b
    w=(T.get(k,Z)-poly(x))%M
    if w:T[k]=w
    else:T.pop(k,None)
def n(a,x):remove('N',a,-1,x)
mu=Q(1,128)
for i in range(124):n(i,-mu)
for i,j in combinations(range(24),2):remove('NN',i,j,2)
lock=R['lock']
diag=[list(map(Q,row)) for row in lock['diags']]
assert sorted(lock['links'])==[[0,1,'-1'],[0,2,'-1'],[1,3,'-1/4'],[2,3,'1/4']]
for k in range(3):
    def diff(x,y,m):
        if x>3*m+3 or x<3*m or y>=3*((m+3)%6+1):return 0
        w=max(0,y-3*((m+3)%6))
        return diag[w][x-3*m]-diag[3][x-3*m]
    for x,y in product(range(19),repeat=2):
        w=diff(x,y,k)+diff(y,x,k+3)+int(x<3*k+3 and y<3*k+12)
        remove('E'+str(k),x,y,w)
for i in range(19):
    n(i,-sum(i<j for j in range(3,19,3)))
    for j in range(i+1,19):remove('NN',i,j,3*sum(j<k for k in range(3,19,3)))
for u in range(0,18,3):
    for j,x in enumerate(diag[3]):n(u+j,x)
    for i,j,c in lock['links']:remove('T',u+i,u+j,c)
assert len(R['program'])==5 and R['program_scale']==8
for p in R['program']:
    for row in p['rows']:
        for h,(i,x) in enumerate(row):
            for j,y in row[h:]:
                if i==j:n(i,8*Q(x)*Q(y))
                else:remove('T',i,j,8*Q(x)*Q(y))
    for i,j,V,h in p['fields']:
        B=scale(project(V,-h),8)
        n(i,(B[0][0]+B[1][1])/2)
        remove('NZ',i,j,(B[0][0]-B[1][1])/2)
        remove('NX',i,j,B[0][1])
assert not T,list(T.items())[:10]
print('checked all',len(H['terms']),'physical entries against the signed sums, field traces, and both directions of each exclusion')
def shift(p,r):return tuple((a+b)%10 for a,b in zip(p,r))
def site(p,i):return ('C',p,i)
def data(p,i):
    assert 0<=i<12
    return ('D',tuple(sorted([shift(p,directions[i%6]),p if i>=6 else shift(p,directions[i-1])])))
pairs=set();seen=set();all_sites=set()
for pos in product(range(10),repeat=2):
    for op,i,j,k in H['terms']:
        a=site(pos,i)
        if op=='N':
            assert j==-1
            continue
        if op in ('NN','T'):
            assert i<j<124
            b=site(pos,j)
        elif op[0]=='E':
            b=site(shift(pos,directions[int(op[1])]),j)
        else:
            assert op in ('NX','NZ')
            b=data(pos,j)
        x=tuple(sorted([a,b]))
        assert a!=b and (op,x) not in seen
        seen.add((op,x));pairs.add(x);all_sites.update(x)
    for r in product(range(10),repeat=2):
        if pos==r or r in [shift(pos,d0) for d0 in directions]:continue
        assert not {data(pos,x) for x in range(6,12)}&{data(r,x) for x in range(12)}
counts=Counter(x for edge in pairs for x in edge)
assert len(all_sites)==12700 and len(pairs)==105000 and max(counts.values())==92
assert sorted({counts[x] for x in counts if x[0]=='D'})==[33,35,39]
print('pairs/cell',len(pairs)//100,'degree',max(counts.values()),'data degrees',sorted({counts[x] for x in counts if x[0]=='D'}),'clock max',max(n for x,n in counts.items() if x[0]=='C'),flush=True)
# Factor and solve the zero-input columns on each block, including the extra controls.
# Separately check an operator lower bound by exact elimination in the quartic field.
def positive(p):
    a=Q(786151377,10**9);b=a+Q(1,10**9)
    assert a**4+a*a<1<b**4+b*b
    while True:
        v=[Q(str(x)) for x in p.coeffs()]
        low=sum(x*(a if x>0 else b)**j for j,x in enumerate(v))
        high=sum(x*(b if x>0 else a)**j for j,x in enumerate(v))
        if low>0:return True
        if high<0:return False
        c=(a+b)/2
        if c**4+c*c<1:a=c
        else:b=c
def psd(A):
    rank=0
    for i,row in enumerate(A):
        if not row[i]:
            assert not any(row[i:]),(i,row[i:])
            continue
        assert positive(row[i]),i
        k=inv(row[i]);rank+=1
        for l in range(i+1,len(A)):
            if not row[l]:continue
            r=row[l]*k%M
            for m in range(l,len(A)):
                if row[m]:A[l][m]=(A[l][m]-row[m]*r)%M
    return rank
def fail(q,v):
    return project('Z',1-2*v)
def test_rule(typ,x,y):
    return project('Z',-(-1)**(x^y)) if typ==0 and x+y!=2 else zero
pieces=[];cert=Counter()
ry,rv,rt=map(Q,['1/256','1/64','1/16'])
for g,p in enumerate(R['program']):
    u,v=18+g,19+g
    idx=[11,g+5 if g else 0,g+1,g+7,g+6] if g<4 else [5,11,10]
    start=24+22*g
    mid=list(range(start,start+(22 if g<4 else 12)))
    sites=mid+[v,u]
    target=idx[-1]
    rows=[{a:poly(x) for a,x in row} for row in p['rows']]
    selectors={};extras=[]
    for i,q,V,h in p['fields']:
        if i!=v and i not in selectors:selectors[i]=(q,V,h)
        else:extras.append((i,q,V,h))
    assert sorted(selectors)==mid and len(rows)==1+len(mid)//2
    if g==4:
        assert extras[-2:]==[(v,10,'Z',1),(v,11,'D',1)]
        extras=extras[:-2]
    assert extras==([(26,6,'Z',1),(27,6,'Z',-1),(28,6,'Z',-1)] if g==0 else
                   [(112,9,'Z',1),(113,9,'Z',-1)] if g==4 else [])
    ext=[9] if g==4 else []
    decoded={}
    for w in cube(len(idx)-1+len(ext)):
        cfg=dict(zip(idx[:-1]+ext,w))
        def pr(q,V,h):
            if q==target:return project(V,h)
            assert V=='Z'
            return I if (-1)**cfg[q]==h else zero
        Y={u:I}
        for j,r in enumerate(rows):
            dest=[x for x in r if x not in Y]
            src=zero
            for x,c in r.items():
                if x in Y:src=plus(src,scale(Y[x],-c))
            if j==len(rows)-1:
                assert dest==[v]
                Y[v]=scale(src,inv(r[v]))
            else:
                assert len(dest)==2
                a,b=dest
                L,B=[pr(*selectors[x]) for x in dest]
                assert plus(L,B)==I and mm(L,B)==zero
                for x,h in [(a,L),(b,B)]:Y[x]=scale(mm(h,src),inv(r[x]))
        gram=zero
        for x in mid:gram=plus(gram,mm(transpose(Y[x]),Y[x]))
        assert gram==scale(I,fmpq(73,16) if g<4 else 3)
        assert mm(Y[v],Y[v])==I and Y[v]==transpose(Y[v])
        cfgkey=w[:len(idx)-1]
        assert decoded.setdefault(cfgkey,Y[v])==Y[v]
        if g<4:
            a,b,c,z=w
            rule=(Z0,X)[c] if (a,b)==(0,0) else (X,scale(Z0,-1))[z] if (a,b)==(0,1) else (X,scale(Z0,-1))[c] if (a,b)==(1,0) else [X,scale(Z0,-1),scale(Z0,-1),F][2*c+z]
        else:rule=(Z0,X,X,F)[2*w[0]+w[1]]
        assert Y[v]==rule
        # Build the upper triangle of the entire compared form, without a spectral test.
        A=[[Z]*(2*len(sites)) for _ in range(2*len(sites))]
        def block(i,j,H):
            l=sites.index(i)*2;m=sites.index(j)*2
            for e,f in cube(2):
                if l+e<=m+f:A[l+e][m+f]=(A[l+e][m+f]+H[e][f])%M
        for r in rows:
            for i,x in r.items():
                for j,y in r.items():block(i,j,scale(I,x*y))
        for i,sel in list(selectors.items())+[(x,(q,V,h)) for x,q,V,h in extras]:
            block(i,i,plus(I,scale(pr(*sel),-1)))
        f0=test_rule(g,*w[:2]) if g!=4 else (I if w[0]!=w[2] else zero)
        actual=zero
        for i,q,V,h in extras:
            B=plus(I,scale(pr(q,V,h),-1))
            actual=plus(actual,mm(transpose(Y[i]),mm(B,Y[i])))
        # On 01 the actual failure weight is 25/16.
        assert actual==scale(f0,fmpq(25,16) if g==0 and w[:2]==(0,1) else 1)
        saved=[r.copy() for r in A]
        for i in mid:block(i,i,scale(I,-fmpq(1,128)))
        for i in [u,v]:block(i,i,scale(I,fmpq(6,128) if i==u else 0))
        assert psd(A)>=2*len(mid)
        A=saved
        block(u,u,scale(f0,-poly(rt)))
        for i in mid+[v]:
            f=-poly((Q(1,32) if g==4 else rv) if i==v else ry)
            block(i,i,scale(I,f));block(i,u,scale(Y[i],-f))
            block(u,u,scale(mm(transpose(Y[i]),Y[i]),f))
        rank=psd(A)
        assert rank==len(A)-2+int(f0[0][0][0])+int(f0[1][1][0])
        cert[(g,rank)]+=1
    pieces.append((idx,decoded))
print('exact PSD comparisons by gate and positive pivot count',sorted(cert.items()),'rates',ry,rv,rt,"digon endpoint 1/32",flush=True)
# Independently enumerate the direct loop, and pull each terminal column back through
# the operations just recovered. Word order is exterior followed by boundary.
def bump(vec,b,h):
    z=(vec.get(b,Z)+h)%M
    if z:vec[b]=z
    else:vec.pop(b,None)
def circuit(a,vec,gates):
    for ids,ops in gates:
        new={};q=ids[-1]-6
        for w,c in vec.items():
            U=ops[tuple((a+w)[h] for h in ids[:-1])]
            for b in (0,1):bump(new,w[:q]+(b,)+w[q+1:],c*U[b][w[q]])
        vec=new
    return vec
def ok(x,y,z):return x+y+z!=1
def rec(x,y,z,o,p,q):
    if not (ok(x,y,p) and ok(p,z,o) and ok(y,z,q) and ok(x,q,o)):return Z
    return F[p][q] if x*y*z*o else O
def legal(a,w):return all(ok(w[i-1],a[i],w[i]) for i in range(6))
W=cube(6)
def loop(a,b):
    if not legal(a,b):return {}
    out={b:O}
    for x in W:
        r=d
        for j in range(6):
            r=r*rec(1,b[j-1],a[j],x[j],x[j-1],b[j])%M
            if not r:break
        if r:bump(out,x,r)
    return out
last=[([q],{():project(V,h)}) for i,q,V,h in R['program'][-1]['fields'][-2:]]
cnt=Counter();ranks=Counter()
for a in W:
    columns={w:loop(a,w) for w in W}
    tr=Z
    for w,P0 in columns.items():
        tr+=P0.get(w,Z)
        col=circuit(a,{w:D},pieces)
        col={x:h for x,h in col.items() if x[3]==a[5]}
        col=circuit(a,col,last+pieces[::-1])
        assert not col or ok(w[4],a[5],w[5])
        assert (col if legal(a,w) else {})==P0
        assert {x:h for x,h in col.items() if legal(a,x)}==P0
        sq={}
        for b,c in P0.items():
            assert columns[b][w]==c
            for z,y in columns[b].items():bump(sq,z,y*c)
        assert sq=={x:c*D%M for x,c in P0.items()}
        cnt['valid' if legal(a,w) else 'invalid']+=1
        cnt['nonzero']+=len(P0)
        cnt['unguarded_bad']+=int(not legal(a,w) and bool(col))
    tr=tr*inv(D)%M
    assert tr.degree()<=0 and tr[0].denominator==1
    ranks[int(tr[0])]+=1
assert ranks=={0:6,1:36,2:15,3:6,5:1} and cnt['nonzero']==1836
assert cnt['valid']==322 and cnt['unguarded_bad']==1161
print('R <= Q5. Both orders RQ and QR agree with the direct loop.',cnt,ranks)
# Adjacent plaquettes with a shared vertical edge, in opposite local orientations.
def strip(w,A,B):
    l,a,h,b,r=w
    return {(A,a,m,b,B):v for m in (0,1) if (v:=rec(1,l,a,m,A,h)*rec(1,h,b,B,m,r)%M)}
def turn(w):return (w[3],w[4],w[2],w[0],w[1])
def pair(w,s,first):
    terms={w:O}
    for side in [first,1-first]:
        res={}
        fn=turn if side else (lambda x:x)
        for x,h in terms.items():
            for y,k in strip(fn(x),*s[side]).items():bump(res,fn(y),h*k)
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
