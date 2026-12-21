"""Read A74's published factor file and solve all 31 gates without generator code."""
import measure
measure.begin()
from flint import fmpq as Q, fmpq_poly as Poly
from collections import Counter
from pathlib import Path
import json
from itertools import product

# Alternative presentation of Q(i,t), using a single generator z=t+i.
z=Poly([0,1])
a,b=z**4-5*z**2-1,2*z-4*z**3
m=a*a+b*b
one=Poly([1])
zero=Poly()
def inv(x):
    g,y,_=x.xgcd(m)
    assert g==one and x*y%m==one
    return y%m
I=-a*inv(b)%m
t=z-I
assert I**2%m==-1 and (t**4+t**2-1)%m==0
assert m.degree()==8
def ev(v,x):
    y=zero
    for c in reversed(v):y=(y*x+Q(c))%m
    return y
def bar(x):return ev(x.coeffs(),t-I)
assert bar(I)==-I and bar(t)==t
def read(p):return (ev(p[0],t)+I*ev(p[1],t))%m
data=json.loads(Path('results/r4_fib98.json').read_bytes())
basis=data['basis']
def matrix(row):
    L={}
    for pos,p in row['factor'].items():
        i,j=map(int,pos.split(','))
        assert 0<=i<row['rows'] and 0<=j<4**len(row['support'])
        L[i,j]=read(p)
        assert L[i,j]
    return L
def adj(A):return {(j,i):bar(v) for (i,j),v in A.items()}
def mul(A,B):
    rows={}
    for (i,j),x in B.items():rows.setdefault(i,[]).append((j,x))
    C={}
    for (i,j),x in A.items():
        for k,y in rows.get(j,()):
            C[i,k]=(C.get((i,k),zero)+x*y)%m
    return {p:v for p,v in C.items() if v}
def scal(x,A):return {k:x*v%m for k,v in A.items() if x*v%m}
def add(*terms):
    D={}
    for A in terms:
        for k,v in A.items():D[k]=(D.get(k,zero)+v)%m
    return {k:v for k,v in D.items() if v}
def tensor(A,B):
    return {(4*i+k,4*j+l):v*w%m for (i,j),v in A.items() for (k,l),w in B.items()}
def eye(n):return {(j,j):one for j in range(n)}
def func(p):return {(v,k):one for k,v in enumerate(p)}
def at(p):return {(i,i):one for i in p}
Id=eye(4)
def complement(A):return add(Id,scal(-one,A))
def control(levels,B):return add(tensor(complement(at(levels)),Id),tensor(at(levels),B))
gates={}
observed={}
wall={}
irr=[]
for row in data['entries']:
    sites=row['support']
    assert 1<=len(sites)==len(set(sites))<=2 and all(s in basis for s in sites)
    L=matrix(row)
    A=scal(one/Q(row['strength']),mul(adj(L),L))
    assert A and A==adj(A) and A==mul(A,A)
    # A Gaussian rational is fixed by extracting the real and imaginary
    # parts and reducing both to constants in the primitive presentation.
    if any((v+bar(v)).degree()>0 or ((v-bar(v))*I%m).degree()>0 for v in A.values()):
        irr.append(sites)
    if not any(k[0] in 'ab' for k in sites):
        wall.setdefault(tuple(sites),[]).append(A)
        continue
    s,k=sites
    if row['rows']==16:
        assert (s,k) not in observed
        observed[s,k]=A
        continue
    assert s[0]=='s' and basis[s]=='0axb' and basis[k]=='0123' and row['rows']==4
    assert row['strength']=='2' and all(q>=4 for j,q in L)
    gates.setdefault(int(s[1:]),[]).append((k,L))
assert set(gates)==set(range(1,32)) and len(irr)==6
assert len(observed)==9
for j in range(6):
    assert observed['k3','b'+str(j)]==tensor(at([3]),at([2,3]))
for j in '34':assert observed['s31','b'+j]==tensor(at([3]),at([1,3]))
d=one+t**2
line=scal(inv(one+d*d),{(0,0):one,(0,3):d,(3,0):d,(3,3):d*d%m})
assert observed['s31','b5']==tensor(at([3]),complement(line))
print('read and checked all',len(data['entries']),'projectors, including nine correct readouts')

# Reconstruct scalar *projectors* (independent of factor row conventions).
# Consume a multiset, so duplicates and missing exclusions cannot cancel.
assert sum(map(len,wall.values()))==253
def take(sites,H):
    wall[sites].remove(H)
def letters(sites):
    return [''.join(w) for w in product(*(basis[s] for s in sites))]
def allow(sites,legal):
    take(sites,at(i for i,w in enumerate(letters(sites)) if w not in legal))
def transfer(sites,src,dst,den=1):
    words=letters(sites)
    i,j=words.index(src),words.index(dst)
    # The null condition is den * psi_dst = psi_src.
    take(sites,scal(one/(1+den**2),{(i,i):one,(i,j):-den*one,
                                   (j,i):-den*one,(j,j):den**2*one}))
assert all(basis[k]=='LRuv' for k in ('k1','k2','k3'))
assert all(basis[k+str(j)]=='LRUF' for k in 'pq' for j in range(1,31))
assert all(basis[k]=='0123' for k in basis if k[0] in 'abt')
allow(('k1',),'Luv')
for j,den in enumerate([4,3,1],1):
    sites=('k'+str(j),'t'+str(j))
    allow(sites,{w for w in letters(sites) if (w[0] in 'vL')==(int(w[1])==j)})
    transfer(sites,'u0','v'+str(j),den)
for j,den in enumerate([4,1],1):
    sites=('k'+str(j),'k'+str(j+1))
    allow(sites,{'LL','Lu','Lv','uR','vR','RR'})
    transfer(sites,'vR','Lu',den)
allow(('k3','p1'),{'LL','LU','LF','uR','vR','RR'})
transfer(('k3','p1'),'vR','LU')
for j in range(1,31):
    p,q,s=(k+str(j) for k in 'pqs')
    allow((p,q),{'RR','UR','LR','FF','LU','LL'})
    for k,active in [(p,'LF'),(q,'RF')]:
        allow((k,s),{w for w in letters((k,s)) if
                    (w[0]!='F' if w[1]=='0' else w[0] in active)})
    transfer((p,q),'LR','FF')
    transfer((p,s),'U0','La')
    transfer((q,s),'Rb','U0')
    if j<30:
        sites=(q,'p'+str(j+1))
        allow(sites,{'RR','FR','UR','LU','LL','LF'})
        transfer(sites,'UR','LU')
sites=('q30','s31')
allow(sites,{w for w in letters(sites) if (w[0]=='L')==(w[1]!='0')})
transfer(sites,'U0','La')
assert not any(wall.values()) and len({tuple(pair) for pair in irr})==5
print('all 253 wall projectors match the specification, six irrational projectors on five pairs')

# Solve L(a, x, b) = 0 on all sixteen inputs. Columns are packed as x,b,-a.
def solve(rows):
    assert len(rows)==2
    eq=[{} for _ in range(32)]
    for wire,(k,L) in enumerate(rows):
        for (j,col),v in L.items():
            level,l=divmod(col,4)
            for sp in range(4):
                ix,iy=(4*j+sp,4*l+sp) if not wire else (16+4*sp+j,4*sp+l)
                eq[ix][iy+16*((level-2)%3)]=v if level!=1 else -v
    for i in range(32):
        piv=next(j for j in range(i,32) if eq[j].get(i))
        eq[i],eq[piv]=eq[piv],eq[i]
        y=inv(eq[i][i])
        eq[i]={k:v*y%m for k,v in eq[i].items()}
        for j in range(32):
            if j==i or i not in eq[j]:continue
            x=eq[j][i]
            for k,v in eq[i].items():
                new=(eq[j].get(k,zero)-x*v)%m
                if new:eq[j][k]=new
                else:eq[j].pop(k,None)
    assert all({k:v for k,v in E.items() if k<32}=={j:one} for j,E in enumerate(eq))
    X,B=[{(j,k-32):v for j,E in enumerate(L) for k,v in E.items() if k>=32} for L in (eq[:16],eq[16:])]
    for arm in [X,B]:assert mul(adj(arm),arm)==eye(16)
    return X,B

# Expected moves written as the original logical operations. Account for
# the one target phase only where two actions share a control.
F={(0,0):t*t%m,(0,1):t,(1,0):t,(1,1):-(t*t%m),(2,2):one,(3,3):one}
Bprime={(2,0):one,(0,2):one,(1,1):-t,(1,3):t*t%m,(3,1):t*t%m,(3,3):t}
high=func([0,1,3,2])
flag=func([2,3,0,1])
low=func([1,0,3,2])
V=add(Id,scal((I-1)/2,complement(high)))
assert mul(adj(V),V)==Id
T2=scal(one/2,complement(high))
special_X=add(tensor(at([0]),add(scal(-I,complement(T2)),T2)),
              tensor(at([3]),Id),tensor(at([1,2]),scal(-I,Id)))
def action(w,c,p,b,U):
    w.append((c,b,control(p,U)))
def compile_rule():
    w=[]
    for j in range(4):
        x='b'+str(j);n='b'+str(j+1)
        action(w,'a'+str(j+1),[1,3],'b5',flag)
        action(w,'b'+str(j-1) if j else 'a0',[1,3],n,flag)
        action(w,'b5',[0,1,2],x,flag)
        w.append((n,x,mul(control([1,2],high),control([3],F))))
        w.append(w[-2])
        if j!=3:w.append(w[-4])
        w.append(w[-6] if j!=3 else w[-5])
    action(w,'a5',[1,3],'b3',low)
    action(w,'b4',[1,3],'b5',flag)
    action(w,'b5',[2,3],'b4',low)
    action(w,'a5',[1,3],'b5',Bprime)
    return w
ops=compile_rule()
assert len(ops)==31
special=(4,11,18,25)
special_rows=[]
def block(M,i):return {(j,k%4):v for (j,k),v in M.items() if k//4==i}
for j,(c,k,U) in enumerate(ops,1):
    rows=gates[j]
    assert [a for a,b in rows]==[c,k]
    X,B=solve(rows)
    if j in special:
        special_rows.append([L for _,L in rows])
        assert k==ops[j][1]
        assert X==special_X
        B=mul(tensor(Id,adj(V)),B)
    else:
        # Verify the precise norm form on residuals: rx and rb - D rx.
        # D may carry a right unitary, so check D D* is a projection.
        (_,M),(_,N)=rows
        assert block(M,2)==Id and not block(M,3) and block(N,3)==Id
        D=block(N,2)
        DD=mul(D,adj(D))
        assert mul(DD,DD)==DD
        # Nontrivial target blocks of the ideal gate identify P.
        triggers={r//4 for r,s in add(U,scal(-one,eye(16)))}
        assert X==tensor(add(Id,scal(-2,at(triggers))),Id)
    if j in (5,12,19,26):B=mul(B,tensor(Id,V))
    assert U==B
    if c.startswith('a'):assert all(a//4==b//4 for L in (X,B) for a,b in L)
print('31 independent 32-column eliminations, 992 invertible pivots, 62 unitary arms')
print('all 31 decoded gates agree including each matched phase pair')
# Compress control and target to the 3x3 joint sectors by taking normalized
# traces. All four copies must have identical actual coefficient matrices.
assert len(special_rows)==4 and all(pair==special_rows[0] for pair in special_rows)
M,N=special_rows[0]
print('error forms checked for 27 ordinary forks and four identical special forks')
D1=scal(one/2,complement(F));D2=scal(one/2,complement(high))
D0=complement(add(D1,D2))
margins=Counter()
for P,T in product([at([0]),at([3]),at([1,2])],[D0,D1,D2]):
    E={}
    for L,Qj in [(M,P),(N,T)]:
        for i in (2,3):
            for j in (2,3):
                C=mul(mul(adj(block(L,i)),block(L,j)),Qj)
                tr=sum((v for (a,b),v in C.items() if a==b),zero)
                rank=sum((v for (a,b),v in Qj.items() if a==b),zero)
                coeff=tr*inv(rank)%m
                assert C==scal(coeff,Qj)
                E[i,j]=(E.get((i,j),zero)+coeff/2)%m
    p=E[2,2]-one/32
    det=(p*(E[3,3]-one/10)-E[2,3]*E[3,2])%m
    assert p.degree()==0 and p[0]>0 and det.degree()==0 and det[0]>0
    margins[str(det[0])]+=1
assert margins=={'11/64':1,'3/640':2,'3/16':2,'13/640':4}
print('determinants after subtracting the two rates',dict(margins))
