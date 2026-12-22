"""Rational all-sector comparison, independent of the block constructor. No spectra."""
from fractions import Fraction as F
from itertools import product
from math import comb,prod,ceil,isqrt
from pathlib import Path
import json,measure
measure.begin()
C=json.loads(Path('results/r9_rows.json').read_bytes())
L=C['lock'];P=range(4)
A=F(17,26);B=F(7,26);h=F(1,2);r=F(9,14)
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
assert C['program_scale']==8 and F(C['mu'])==F(1,128)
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
rate,leaf=F(1,12),F(1,9)
proof=compare(rate,leaf)
assert proof and [sum(p>0 for p in row) for row in proof]==[3,3,15]
print('rotated lock comparison',rate,leaf,'exact pivots for two outside cases and the entire 16-word block')
for p in proof:print(' '.join(map(str,p)))
parent=[-1];z=[F(1)];res=[F(0)]
def add(p,f,k):
    parent.append(p);z.append(z[p]*f);res.append(1/F(k))
    return len(z)-1
p=0;cut=[]
for i in range(6):
    add(p,A*A,leaf);add(p,B*B,leaf)
    p=add(p,r*r,rate);cut.append(p)
main=[p]
for g in range(5):
    p=add(p,1,F(1,8 if g<4 else 32));main.append(p)
for j in range(5):add(main[j],F(73,16) if j<4 else F(3),F(1,32))
assert len(parent)==29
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
ds=[pin(main[0],2),pin(main[4],F(32,7)+F(1,8))]
m=[5,9,5,3,3,6]
def influence(j):return tails[j%6]/tot
ringbeta=max((influence(j-1)*m[(j+1)%6]+influence(j+1)*m[(j-1)%6])/m[j] for j in range(6))
assert ringbeta<1
ring=c/(1-ringbeta)
from math import lcm
S=lcm(tot.denominator,*(x.denominator for x in tails))
def local(k,trunc):
    a=(k+1)%6;b=(k-1)%6
    # incoming from prev holds its outgoing iff 1, therefore cap k+1.
    def pre(t):return int(S*(tot-(tails[t] if t<6 else 0)))
    x=pre(trunc);y=pre(min(a,trunc));z=pre(b)
    return min(x,z),max(0,x-z),min(y,z),max(0,y-z)
def step(x,y):
    a,b,c,d=x;u,v,w,r=y
    return (a*u+b*w,a*v+b*r,c*u+d*w,c*v+d*r)
def trace(x):return x[0]+x[-1]
def ratios(k,t,u):
    if k==6:
        yield trace(t),trace(u)
    else:
        for i in range(7):
            yield from ratios(k+1,step(t,local(k,i)),step(u,local(k,min(k,i))))
Amax=F(0);runs=0
for x,y in ratios(0,(1,0,0,1),(1,0,0,1)):
    assert 0<y<=x
    if x*Amax.denominator>y*Amax.numerator:Amax=F(x,y)
    runs+=1
assert runs==7**6
gap=ceil(max(G,Amax*(max(ds)+ring),128))
print('all ring cutoff words',runs,'entries and end pin costs',list(map(ceil,ds)))
print('ceil(c),ceil(G),ceil(R),ceil(1000 beta),ceil(1000 ringbeta),ceil(1000 H)',list(map(ceil,[c,G,ring,1000*beta,1000*ringbeta,1000*Amax])))
out=dict(ratio=r,rate=rate,leaf=leaf,weights=z,main=main,tail=tails,tot=tot,beta=beta,ringbeta=ringbeta,c=c,G=G,ring=ring,inv_prob=Amax,pin=ds,denominator=gap)
Path('results/r9_gap.json').write_text(json.dumps(out,default=str,indent=1)+'\n')
print('full lower gap J /',gap)
