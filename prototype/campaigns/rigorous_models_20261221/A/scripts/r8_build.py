"""A144. Produce an exact block file for a periodic spin-1/2 model.
Numbers m in the X,Z plane are rational quartics, r=positive sqrt(m.m).
Entries with a parameter R mean a*r+b, no floating point operations.
"""
import measure
measure.begin()
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
from math import comb
import json
from flint import fmpq_poly as P, fmpq, fmpq_mat
T=P([0,1]);one=P([1]);mod=T**4+T*T-1
def raw(v):return [str((one*v%mod)[i]) for i in range(4)]
def q(v):return str(Q(v))
def poly(q):return P([fmpq(str(q))])
def words(n):return [''.join(row) for row in product('01',repeat=n)]
def inv(n,gate):
    B=words(n)
    def k(a,b):
        h=sum(i!=j for i,j in zip(a,b))
        d=Q(3,2)+2*h
        return fmpq(str(1/(d*d-1) if gate else Q(1,1+2*h)))
    return fmpq_mat([[k(a,b) for b in B] for a in B]).inv()
def apply(mat,i,v):return sum(x*mat[i,j] for j,x in enumerate(v))%mod
def refl(w):
    # Return the X and Z coefficients at the specified control word.
    if set(w)=={'1'}:return T,T*T
    if len(w)==2:
        return (one,0*one) if '1' in w else (0*one,one)
    a,b,c,z=map(int,w)
    if a!=c and b!=z:return one,0*one
    return (0*one,one if '1' not in w else -one)
def gd(n):
    F=inv(n,True);B=words(n)
    goal=list(map(refl,B));plan=[]
    for i,w in enumerate(B):
        x,z=[apply(F,i,v) for v in zip(*goal)]
        r=(x*x+z*z)%mod
        assert r
        plan.append([w,raw(x),raw(z),raw(r)])
    def d(k):return Q(3,2)+2*k
    c=1+4*sum(comb(n,k)*d(k)/(d(k)**2-1) for k in range(n+1))
    return dict(ends=q(c),directions=plan,offset='3/2',slope='2',scale='4',
                # sign of field subtracted, relative hopping, 4w=4+coefficient*r
                leaves=[[t,s,t*s] for t in (1,-1) for s in (1,-1)])
def guard(n):
    B=words(n);F=inv(n,False)
    xs=[one*int(b.count('1')==1) for b in B]
    a=[Q(str(apply(F,i,xs)[0])) for i in range(2**n)]
    return dict(ends=q(3*sum(Q(comb(n,k),1+2*k) for k in range(n+1))),
                weights=[[w,q(3-v)] for w,v in zip(B,a)],offset=1,slope=2)
def add(x,y):return tuple(a+b for a,b in zip(x,y))
def neg(y):return tuple(-v for v in y)
dirs=[(0,1),(-1,1),(-1,0),(0,-1),(1,-1),(1,0)]
origin=(0,0)
def edge(x,y):
    if x>y:x,y=y,x
    return 'e'+','.join(map(str,x))+'_'+','.join(map(str,y))
b=[edge(origin,d) for d in dirs]
a=[edge(d,dirs[j-1]) for j,d in enumerate(dirs)]
G=[['vertex',0,[a[j],b[j-1],b[j]]] for j in range(6)]
G+=[['move',j,[b[5],b[j-1] if j else a[0],a[j+1],b[j+1],b[j]]] for j in range(4)]
G+=[['move',4,[a[5],b[5],b[4]]],['equal',5,[a[5],b[3]]]]
d=1+T*T;D=(1+d*d)%mod
a0=D.xgcd(mod)[1]
reads=[[5,b[4],list(map(raw,[0,0,0,1]))],
       [5,b[5],list(map(raw,[1-a0,-d*a0,-d*a0,1-d*d*a0]))]]
gamma=Q(4,7);h=Q(1,2);u=Q(17,26);v=Q(7,26)
def switch(a,b,c):
    return list(map(q,[a+b,(1+c/4)/a,(1-c/4)/b,(a-b)/(4*c) if c else Q(1,4)]))
lock=dict(diags=[switch(u,v,c) for c in [gamma,gamma*h/u,gamma*h/v]]+[switch(h,h,0)],
          links=[[0,1,'-1'],[0,2,'-1'],[1,3,'-1/4'],[2,3,'1/4']],
          extra=2,collision=1)
types={'vertex':guard(3),'equal':guard(2),'move4':gd(4),'move2':gd(2)}
base=24
for unit in G:
    op,j,w=unit
    n=(2**(len(w)+1)) if op=='move' else (2**len(w))
    unit.append([base,base+n])
    base+=n
C=dict(version='A144.1',D=dirs,lock=lock,charge=1,clock_qubits=base,blocks=G,
       checks=reads,templates=types)
Path('results/r8_cell.json').write_text(json.dumps(C,indent=1)+'\n')
print('clock',base,'data',3,'cell',base+3)
print('thresholds',lock)
for key,item in types.items():
    print(key,'onsite',item['ends'],'weights',item.get('weights',[]))
print('sites',b,a)
