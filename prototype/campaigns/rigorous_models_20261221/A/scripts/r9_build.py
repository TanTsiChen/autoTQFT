"""A164. Real rational clock rows and exact one-qubit axes, expanded as pair terms."""
import json,measure
from pathlib import Path
from itertools import combinations
from fractions import Fraction as Q
from flint import fmpq_poly as P, fmpq
from collections import Counter,defaultdict
measure.begin()
D=[[0,1],[-1,1],[-1,0],[0,-1],[1,-1],[1,0]]
# wire indices are a0,...,a5,b0,...,b5
N=124
mu=Q(1,128)
seq=[];idx=24
def gate(j):
    global idx
    left,right=18+j,19+j
    rows=[];conds=[]
    def eq(*r):
        assert len({a for a,b in r})==len(r)
        rows.append([[a,str(b)] for a,b in r])
    def test(l,q,V,h):
        conds.append([l,q,V,h])
    def split(q,src,V='Z',scale=(1,1)):
        global idx
        u,v=idx,idx+1;idx+=2
        eq((u,1/Q(scale[0])),(v,1/Q(scale[1])),*((p,-w) for p,w in src))
        test(u,q,V,1);test(v,q,V,-1)
        return u,v
    limbs={'Z':[],'X':[],'F':[]}
    if j<4:
        a,b,c,z,target=11,(j+5 if j else 0),j+1,j+7,j+6
        a0,a1=split(a,[(left,1)])
        b00,b01=split(b,[(a0,1)],scale=(1,Q(5,4)))
        b10,b11=split(b,[(a1,1)])
        if j==0:
            for l,h in [(b00,1),(b01,-1),(b10,-1)]:test(l,target,'Z',h)
        c000,c001=split(c,[(b00,1)],scale=(Q(5,4),)*2)
        c100,c101=split(c,[(b10,1)],scale=(Q(5,4),)*2)
        c110,c111=split(c,[(b11,1)],scale=(Q(3,4),)*2)
        m0,m1=split(z,[(b01,Q(4,5)),(c110,Q(4,3))])
        n0,n1=split(z,[(c111,Q(4,3))])
        limbs['Z']=[(c000,Q(4,5)),(c101,-Q(4,5)),(m1,-1),(n0,-1)]
        limbs['X']=[(c001,Q(4,5)),(c100,Q(4,5)),(m0,1)]
        limbs['F']=[(n1,1)]
    else:
        target=10
        a0,a1=split(5,[(left,1)])
        test(a0,9,'Z',1);test(a1,9,'Z',-1)
        b00,b01=split(11,[(a0,1)])
        b10,b11=split(11,[(a1,1)])
        limbs['Z']=[(b00,1)];limbs['X']=[(b01,1),(b10,1)];limbs['F']=[(b11,1)]
    dest=[(right,-1)]
    for V,r in limbs.items():
        u,v=split(target,r,V)
        dest.extend([(u,1),(v,-1)])
    eq(*dest)
    if j==4:
        test(right,10,'Z',1)
        test(right,11,'D',1)
    seq.append(dict(rows=rows,fields=conds))
for g in range(5):gate(g)
assert idx==N
lock=dict(links=[[0,1,'-1'],[0,2,'-1'],[1,3,'-1/4'],[2,3,'1/4']],diags=[])
A,B,h,r=Q(17,26),Q(7,26),Q(1,2),Q(9,14)
for a,b,c in [(A,B,d) for d in (r,r*h/A,r*h/B)]+[(h,h,0)]:
    lock['diags'].append(list(map(str,[a+b,(1+Q(c)/4)/a,(1-Q(c)/4)/b,(a-b)/(4*c) if c else Q(1,4)])))
cell=dict(version='A164.rows.1',clock=N,mu=str(mu),directions=D,lock=lock,program=seq,program_scale=8)
Path('results/r9_rows.json').write_text(json.dumps(cell,indent=1)+'\n')
book=defaultdict(P)
def val(c):
    return c if isinstance(c,P) else P([fmpq(str(c))])
def add(op,u,v,c):
    if op in ('T','NN') and u>v:u,v=v,u
    book[op,u,v]+=val(c)
def field(u,w):add('N',u,-1,w)
for i in range(N):field(i,-mu)
for i,j in combinations(range(24),2):add('NN',i,j,2)
for k in range(6):
    x=3*k;s=3*((k+3)%6)+3
    for i,j,w in lock['links']:add('T',x+i,x+j,w)
    for i in range(4):
        last=Q(lock['diags'][3][i])
        field(x+i,last)
        for y in range(s):
            d=Q(lock['diags'][max(0,y+3-s)][i])-last
            if k<3:add(f'E{k}',x+i,y,d)
            else:add(f'E{k-3}',y,x+i,d)
    for i in range(x+3):field(i,-1)
    for i,j in combinations(range(x+3),2):add('NN',i,j,3)
    if k<3:
        for i in range(x+3):
            for j in range(s):add(f'E{k}',i,j,1)
t=P([0,1]);mod=t**4+t*t-1;d=1+t*t;inv=(1+d*d).xgcd(mod)[1]
axes={'Z':(P(),P([1])),'X':(P([1]),P()),'F':(t,t*t),'D':(2*d*inv,(1-d*d)*inv)}
for p in seq:
    for row in p['rows']:
        for i,w in row:field(i,8*Q(w)**2)
        for (i,u),(j,v) in combinations(row,2):add('T',i,j,8*Q(u)*Q(v))
    for l,q,V,h0 in p['fields']:
        field(l,4)
        for axis,w in zip(['NX','NZ'],axes[V]):
            add(axis,l,q,-4*h0*w)
ops=[];const={}
for k,y in sorted(book.items()):
    c=tuple(map(str,(y%mod).coeffs()))
    if c:ops.append([*k,const.setdefault(c,len(const))])
pairs=dict(version='A164.pairs.1',clock=N,directions=D[:3],constant=str(3+mu),coefficients=list(const),terms=ops)
Path('results/r9_pairs.json').write_text(json.dumps(pairs,separators=(',',':'))+'\n')
print('sites',N+3,'gates',[(len(p['rows']),len(p['fields'])) for p in seq])
print(len(ops),'operator entries',len(const),'coefficients',Counter(row[0] for row in ops))
