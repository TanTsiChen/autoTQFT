"""Rational all-sector comparison, independent of the block constructor. No spectra."""
from fractions import Fraction as F
from itertools import product
from math import comb,prod,ceil,isqrt
from pathlib import Path
import json,measure
measure.begin()
C=json.loads(Path('results/r8_cell.json').read_bytes())
L=C['lock'];P=range(4)
A=F(17,26);B=F(7,26);h=F(1,2);r=F(4,7)
assert A*A+B*B==2*h*h
def mat(n,f):return [[F(f(i,j)) for j in range(n)] for i in range(n)]
def adj(X):return list(map(list,zip(*X)))
def mul(X,Y):return [[sum(a*b for a,b in zip(row,col) if a and b) for col in zip(*Y)] for row in X]
def plus(X,Y,c=1):return [[a+c*b for a,b in zip(x,y)] for x,y in zip(X,Y)]
def psd(a):
    assert adj(a)==a
    info=[]
    while a:
        p=a[0][0]
        if p<0 or (p==0 and any(a[0])):return None
        info.append(p)
        a=[[z-x*y/p if p else z for z,x in zip(row[1:],a[0][1:])] for row,y in zip(a[1:],[v[0] for v in a[1:]])]
    return info
def row(x):return [[i*j for j in x] for i in x]
l=[]
for y,d in enumerate(L['diags']):
    m=mat(4,lambda i,j:d[i] if i==j else 0)
    for i,j,k in L['links']:m[i][j]=m[j][i]=F(k)
    c=[r,r*h/A,r*h/B,0][y]
    v=[1,A,B,c] if y!=3 else [1,h,h,0]
    assert mul(m,adj([v]))==[[0]]*4
    assert psd(m).count(0)==1
    assert all(m[i][j]==l[0][i][j] for i in P for j in P if i!=j and y)
    l.append(m)
assert C['charge']==L['collision']==1 and L['extra']==2
# sum of diagonal losses of a second (or further) prefix bit relative to the no-prefix setting
loss=[sum(max(0,l[3][i][i]-l[k][i][i]) for i in P) for k in range(3)]
assert max(loss)<=2
for a,b in product(range(19),repeat=2):
    assert (1-a)*(1-b)+comb(a,2)+comb(b,2)>=0
print('4 kernel lines, diagonal excess costs',list(map(str,loss)),'19x19 prefix counts')
# R maps canonical amplitudes to physical intermediates in the blocked case
R=mat(4,lambda i,j:int(i==j))
R[1][1]=R[2][2]=F(12,13);R[1][2]=F(-5,13);R[2][1]=F(5,13)
I=mat(4,lambda i,j:int(i==j))
assert mul(adj(R),R)==I and mul(R,adj([[1,A,B,0]]))==adj([[1,h,h,0]])
pairs=list(product(P,repeat=2))
def rot(i,j):
    a,b=pairs[i];u,v=pairs[j]
    if b==v==3:return R[a][u]
    if a==u==3:return R[b][v]
    return int(i==j)
U=mat(16,rot)
assert mul(adj(U),U)==mat(16,lambda a,b:int(a==b))
def joint(M):
    def at(i,j):
        a,b=pairs[i];u,v=pairs[j]
        return (M[b][a][u] if b==v else 0)+(M[a][b][v] if a==u else 0)
    return mat(16,at)
H=mul(mul(adj(U),joint(l)),U)
def compare(rate,leaf):
    base=plus(row([-A,1,0,0]),row([-B,0,1,0]))
    blocked=mat(4,lambda i,j:leaf*base[i][j])
    normal=plus(blocked,row([-r,0,0,1]),rate)
    out=[psd(plus(x,y,-1)) for x,y in [(l[0],normal),(mul(mul(adj(R),l[3]),R),blocked),
                                       (H,joint([normal]*3+[blocked]))]]
    if all(out):return out
rate,leaf=F(1,16),F(1,2)
proof=compare(rate,leaf)
assert proof and [sum(p>0 for p in row) for row in proof]==[3,3,15]
print('rotated lock comparison',rate,leaf,'exact pivots for two outside cases and the entire 16-word block')
for p in proof:print(' '.join(map(str,p)))
# Unit-normalized positions after a data-controlled rotation of each leaf family.
def mass(k,gate):
    out=F(0)
    for j in range(k+1):
        d=F(3,2)+2*j
        out+=comb(k,j)*(4*(d*d+1)/(d*d-1)**2 if gate else F(1,(1+2*j)**2))
    return out
# Leaf rate 1/8 follows from w >= 1/4 and D >= 1/2 for gates, w >= 1 on guards
parent=[-1];z=[F(1)];res=[F(0)]
def add(p,f,k):
    parent.append(p);z.append(z[p]*f);res.append(1/F(k))
    return len(z)-1
p=0;cut=[]
for i in range(6):
    add(p,A*A,leaf);add(p,B*B,leaf)
    p=add(p,r*r,rate);cut.append(p)
main=[p]
for i in range(5):p=add(p,1,1);main.append(p)
for op,j,ws,span in C['blocks']:
    gate=op=='move';k=len(ws)-gate
    for a in range(1+gate):add(main[j+a],mass(k,gate),F(1,8) if gate else 1)
assert len(parent)==41
tot=sum(z);tails=[sum(z[j:]) for j in cut]
beta=sum(tails)/tot
assert beta<1,(beta,tot)
def route(x):
    s=set()
    while x:s.add(x);x=parent[x]
    return s
def pin(y,test):
    return sum(q*(sum(res[e]/z[e] for e in route(x)^route(y))+test/z[y]) for x,q in enumerate(z))
c=pin(0,0);G=c/(1-beta)
avail=prod(1+t for t in tails)
d0,d1=[pin(x,1) for x in (main[0],main[-1])]
X=max(d0,d1)*avail;Y=6*(avail-1)*G
def roundup(q):
    j=isqrt(q.numerator//q.denominator)
    return j+int(j*j<q)
gap=ceil(G+X+Y+2*roundup(X*Y))
out=dict(mass=tot,tails=tails,beta=beta,c=c,G=G,h=avail,d_entry=d0,d_end=d1,X=X,Y=Y,denominator=gap,
    r=rate,leaf_rate=leaf,mu=[mass(i,j) for i,j in [(4,1),(2,1),(3,0),(2,0)]])
Path('results/r8_gap.json').write_text(json.dumps(out,default=str,indent=2)+'\n')
print('total mass',tot,'beta',beta,'availability inverse',avail)
print('ceilings',[(k,ceil(t)) for k,t in out.items() if isinstance(t,F)])
print('uniform gap >= J /',gap)
