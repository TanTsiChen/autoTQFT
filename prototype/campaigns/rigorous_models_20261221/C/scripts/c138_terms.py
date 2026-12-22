"""C138 spin matrices in the basis 1,t,t^2,t^3, t=phi^(-1/2).
All entries are operators on the full tensor product of their printed sites."""
import budget, json
from itertools import product
from collections import defaultdict
from pathlib import Path
from functools import lru_cache
from hashlib import sha256
out=Path('results/r10')
O=(0,0,0,0)
I=(1,0,0,0)
t=(0,1,0,0)
bits=(0,1)
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def neg(a):return tuple(-x for x in a)
@lru_cache(None)
def mul(a,b):
    z=[0]*7
    for i,x in enumerate(a):
        for j,y in enumerate(b):z[i+j]+=x*y
    for i in (6,5,4):
        z[i-4]+=z[i];z[i-2]-=z[i]
    return tuple(z[:4])
q=mul(t,t)
def v(i,j,k):return i+j+k!=1
def F(i,j,k,l,a,b):
    if not(v(i,j,a) and v(a,k,l) and v(j,k,b) and v(i,b,l)):return O
    if i*j*k*l:return ((q,t),(t,neg(q)))[a][b]
    return I
def cup(x,c=None):
    m,a,b,n=x[0],x[1],x[-2],x[-1]
    r=(I,t,q)[1+n-b]
    return [mul(mul(r,F(1,m,z,b,a,n)),(I if z==1 else O) if c is None else F(a,c,1,b,x[2],z)) for z in bits]
def dot(a,b):return add(mul(a[0],b[0]),mul(a[1],b[1]))
def cost(M,u,w,vec,vect):
    p=dot(vec,vect)
    a=add(I if u==w else O,neg(p))
    if a!=O:
        assert (u,w) not in M
        M[u,w]=a
def center(g,h,k):
    assert v(g,1,h) and v(h,1,k)
    return 0 if not h else 1+(g^k)
paths={s:[(a,b,s) for a,b in product(bits,repeat=2) if v(a,1,b) and v(b,1,s)] for s in bits}
def occ(a,b,g):
    x=[0,0];x[g]=1+paths[g].index((a,b,g));return tuple(x)
def left(which):
    groups=defaultdict(list)
    for g in bits:
        for a,b,_ in paths[g]:
            for h,k in product(bits,repeat=2):
                if not v(g,1,h) or not v(h,1,k):continue
                u=(*occ(a,b,g),center(g,h,k))
                x=(a,b,g,h,k)
                fixed=(a,h,k) if which==0 else (a,b,k)
                groups[fixed].append((u,cup(x[which:which+4])))
    M={}
    for lines in groups.values():
        for (u,f),(w,g) in product(lines,repeat=2):cost(M,u,w,f,g)
    return M
def corner(i,j,k):
    groups=defaultdict(list)
    branch={}
    for u,(x,y,z) in enumerate(product(paths[i],paths[j],paths[k])):
        a,m,_=x; b,r,n=y;c=z[0]
        key=tuple(1+paths[h].index(e) for e,h in zip((x,y,z),(i,j,k)))
        if not v(a,b,c):
            branch[key,key]=I;continue
        groups[m,z].append((key,cup((m,a,b,r,n),c)))
    M={}
    for vals in groups.values():
        for (u,f),(w,g) in product(vals,repeat=2):cost(M,u,w,f,g)
    return branch,M
def diag(dims,fn):
    return {(x,x):I for x in product(*map(range,dims)) if fn(*x)}
def encode(dims,M):
    assert all(M.get((b,a))==v for (a,b),v in M.items())
    return dict(dims=dims,entries=[[a,b,v] for (a,b),v in sorted(M.items())])
db={'count':encode((3,4),diag((3,4),lambda x,y:bool(x)==bool(y))),
    'edge_inner':encode((3,4,3),left(0)),'edge_outer':encode((3,4,3),left(1))}
for i,j in product(bits,repeat=2):
    valid={center(i,h,j) for h in bits if v(i,1,h) and v(h,1,j)}
    D=(i+3,j+3,3)
    db[f'equal{i}{j}']=encode(D,diag(D,lambda a,b,s:a*b and s not in valid))
    for k in bits:
        D=(i+3,j+3,k+3)
        b,M=corner(i,j,k)
        db[f'branch{i}{j}{k}']=encode(D,b)
        db[f'corner{i}{j}{k}']=encode(D,M)
for key,val in db.items():
    print(key,val['dims'],len(val['entries']))
o=dict(paths=paths,field='t^4+t^2=1, t>0',costs=db,penalty=['count','equal','branch'],ratio=3)
raw=(json.dumps(o,separators=(',',':'))+'\n').encode()
(out/'c138_terms.json').write_bytes(raw)
print('sha256',sha256(raw).hexdigest())
