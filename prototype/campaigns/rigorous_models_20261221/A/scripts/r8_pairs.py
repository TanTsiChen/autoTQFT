"""Expand A146 into exact fields and two-qubit operators in a number/Pauli basis.
The only radicals beyond t are single positive square roots, one per coefficient."""
import measure
measure.begin()
import json
from pathlib import Path
from itertools import combinations
from flint import fmpq,fmpq_poly as P
from collections import defaultdict,Counter
C=json.loads(Path('results/r8_cell.json').read_bytes())
n=C['clock_qubits'];U=P([1]);Z=P();t=P([0,1]);F=t**4+t*t-1
def val(x):
    if isinstance(x,P):return x
    return P([fmpq(y) for y in (x if isinstance(x,list) else [x])])
def inv(x):
    a,b,_=x.xgcd(F)
    assert a==U
    return b%F
def fmt(x):return tuple(map(str,(x%F).coeffs()))
book={}
def add(op,i,j,c,g=Z,r=Z):
    key=(op,i,j)
    a,b,h=book.get(key,(Z,Z,Z))
    g=val(g)
    assert not h or not g or h==g
    book[key]=((a+val(c))%F,(b+val(r))%F,h or g)
def density(i,j,c):
    add('NN',min(i,j),max(i,j),c)
def site(i,c,*a):add('N',i,None,c,*a)
def hop(i,j,c,*a):add('T',min(i,j),max(i,j),c,*a)
mu=fmpq(1,1024)
for i in range(n):site(i,-mu)
for i,j in combinations(range(24),2):density(i,j,6)
L=C['lock']
diag=[list(map(fmpq,x)) for x in L['diags']]
for k in range(6):
    q=(k+3)%6
    p=3*k;size=3*q+3
    for i,j,w in L['links']:hop(p+i,p+j,w)
    for x in range(4):
        site(p+x,diag[3][x])
        for y in range(size):
            cls=max(0,y+3-size)
            a=diag[cls][x]-diag[3][x]
            if k<3:add('E'+str(k),p+x,y,a)
            else:add('E'+str(q),y,p+x,a)
    for i in range(p+3):site(i,-1)
    for i,j in combinations(range(p+3),2):density(i,j,L['extra']+1)
    if k<3:
        for i in range(p+3):
            for j in range(size):add('E'+str(k),i,j,1)
for op,j,ws,(a,b) in C['blocks']:
    gate=op=='move';u=18+j
    key=(op+str(len(ws)-1)) if gate else op
    T=C['templates'][key]
    for node in range(u,u+gate+1):site(node,T['ends'])
    l=a
    def potential(z,w,G,R):
        # m_z = k/2 - sum (-1)^z Z/2
        s=fmpq(T['slope'])/2
        ell=fmpq(T['offset'])+len(z)*s
        site(l,w*ell,G,R*ell)
        for q,wire in zip(z,ws):
            c=s*(2*int(q)-1)
            add('NZ',l,wire,w*c,G,R*c)
    if gate:
        for z,x,y,G in T['directions']:
            g=val(G)
            for th,sg,eps in T['leaves']:
                w=fmpq(T['scale'])/4
                R=fmpq(eps,4)
                potential(z,w,g,R)
                hop(u,l,-w,g,-R)
                hop(u+1,l,-sg*w,g,-sg*R)
                for what,v in zip(['NX','NZ'],[x,y]):
                    coeff=-th*val(v)
                    add(what,l,ws[-1],coeff*R,g,coeff*w*inv(g))
                l+=1
    else:
        for z,w0 in T['weights']:
            w=fmpq(w0)
            potential(z,w,Z,Z)
            hop(u,l,-w)
            l+=1
    assert l==b
for j,wire,mm in C['checks']:
    a,b,c,d=map(val,mm)
    assert b==c
    site(18+j,(a+d)/2)
    add('NZ',18+j,wire,(a-d)/2)
    add('NX',18+j,wire,b)
params={}
ops=[]
for key,(a,b,g) in sorted(book.items()):
    if not (a or b):continue
    if not b:g=Z
    coeff=(fmt(a),fmt(b),fmt(g))
    idx=params.setdefault(coeff,len(params))
    ops.append(list(key)+[idx])
obj=dict(version='A146.1',clock=n,directions=C['D'][:3],constant=str(3+mu),coefficients=list(params),terms=ops)
Path('results/r8_pairs.json').write_text(json.dumps(obj,separators=(',',':'))+'\n')
print('constant',obj['constant'],'nonconstant operators',len(ops),'coefficient entries',len(params))
print(Counter(row[0] for row in ops))
