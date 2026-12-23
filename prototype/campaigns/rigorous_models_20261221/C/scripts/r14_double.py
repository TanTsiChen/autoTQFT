"""D(S3) in a graded permutation basis. Construct splittings from orbits,
then F and R from paths. Write every nonunit scalar for the frozen verifier.
"""
import budget
from itertools import product
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path
import hashlib,json
Y=range(8); labels='ABCDEFGH'
dim=(1,1,2,3,3,2,2,2)
# group element r^i s^b. Phases in sixths. Each representation is monomial.
G=list(product(range(3),range(2)))
def m(x,y):return ((x[0]+(-1)**x[1]*y[0])%3,x[1]^y[1])
def inv(x):return ((-1)**(x[1]+1)*x[0]%3,x[1])
def deg(a,i):
    if a<3:return (0,0)
    if a<5:return (i,1)
    return ((-1)**i%3,0)
def act(a,i,u):
    n,b=u
    if a<2:return (0,3*a*b)
    if 3<=a<5:return ((2*n+(-1)**b*i)%3,3*(a-3)*b)
    j=i^b
    return (j,(2*n*(-1)**j*(1 if a==2 else a-5))%6)
def basis(a):return range(dim[a])
tw=[]
for a in Y:
    p=set()
    for i in basis(a):
        g=deg(a,i); k,t=act(a,i,g); assert k==i;p.add(t)
        for x,y in product(G,repeat=2):
            j,u=act(a,i,y);l,v=act(a,j,x)
            assert (l,(u+v)%6)==act(a,i,m(x,y))
            assert deg(a,j)==m(m(y,g),inv(y))
    assert len(p)==1;tw.append(p.pop())
print('dimensions',dim,'twist exponents /6',tw)
# In a triple orbit, a loop with phase discrepancy forces coefficient zero.
def hom(a,b,c):
    avail={(i,j,k) for i,j,k in product(basis(a),basis(b),basis(c)) if m(deg(a,i),deg(b,j))==deg(c,k)}
    good=[]
    while avail:
        i,j,k=min(avail);d={};ok=True
        for h in G:
            ii,p=act(a,i,h);jj,q=act(b,j,h);kk,t=act(c,k,h)
            z=ii,jj,kk
            if d.setdefault(z,(p+q-t)%6)!=(p+q-t)%6:ok=False
        avail-=d.keys()
        if ok:good.append(d)
    assert len(good)<=1
    return good[0] if good else {}
J={};N={}
for a,b in product(Y,repeat=2):
    N[a,b]=[]
    for c in Y:
        j=hom(a,b,c)
        if j:
            J[a,b,c]=j;N[a,b].append(c)
    assert sum(dim[c] for c in N[a,b])==dim[a]*dim[b]
assert all(0 in N[a,a] for a in Y)
print('tensor channels',len(J),'all multiplicity-free')
# Q[q] with q^2-q+1=0. Raw columns are orthogonal, not rescaled to length 1.
six=((1,0),(0,1),(-1,1),(-1,0),(0,-1),(1,-1))
def dot(x,y):
    v=[six[(p-q)%6] for k in x.keys()&y.keys() for p in x[k] for q in y[k]]
    return tuple(sum(t[i] for t in v) for i in range(2))
def norm(x):
    v,w=dot(x,x)
    assert v>0 and not w
    return v
def normproj(x,y):
    return tuple(Q(k,norm(y)) for k in dot(x,y))
def collect(terms):
    z={}
    for k,p in terms:z.setdefault(k,[]).append(p%6)
    return z
def value(z):
    p,q=z
    pair=lambda r:[r.numerator,r.denominator]
    return {'rat':pair(p)} if q==0 else {'coordinates':[pair(p),pair(q)]}
def lbl(*xs):return '|'.join(labels[i] for i in xs)
def is_unit(coeff):assert coeff==(1,0)
f={};r={};tr=Counter()
for (a,b,c),v in J.items():
    w={}
    for (i,j,k),s in v.items():
        jj,t=act(b,j,deg(a,i))
        w[jj,i,k]=(s+t)%6
    y=J[b,a,c]
    assert w.keys()==y.keys()
    u,={ (w[k]-y[k])%6 for k in w}
    tr[a,b,c]=u
    z=normproj(collect(w.items()),collect(y.items()));assert z==six[u]
    if a*b:r[lbl(a,b,c)]=value(z)
    else:is_unit(z)
for a,b,c in J:assert (tr[a,b,c]+tr[b,a,c]-tw[c]+tw[a]+tw[b])%6==0
for a,b,c,d in product(Y,repeat=4):
    X={};Z={}
    for e in N[a,b]:
        if d in N[e,c]:
            X[e]=collect(((i,j,k,l),p+t) for (i,j,h),p in J[a,b,e].items() for (g,k,l),t in J[e,c,d].items() if h==g)
    for h in N[b,c]:
        if d in N[a,h]:
            Z[h]=collect(((i,j,k,l),p+t) for (j,k,o),p in J[b,c,h].items() for (i,g,l),t in J[a,h,d].items() if o==g)
    assert len(X)==len(Z)
    for y in Z.values():
        assert y and all(dot(y,z)==(0,0) for z in Z.values() if z is not y)
    for e,x in X.items():
        remainder=norm(x)
        for h,y in Z.items():
            z=normproj(x,y);u,v=z
            remainder-=norm(y)*(u*u+u*v+v*v)
            if a*b*c:f[lbl(a,b,c,d,e,h)]=value(z)
            else:is_unit(z)
        assert x and not remainder,(a,b,c,d,e,x,Z,remainder)
subs=[]
for mask in range(1,256,2):
    a=[j for j in Y if mask>>j&1]
    if not all(k in a for i,j in product(a,repeat=2) for k in N[i,j]):continue
    center=[i for i in a if all((tw[k]-tw[i]-tw[j])%6==0 for j in a for k in N[i,j])]
    assert (center==[0])==(len(a) in (1,8))
    subs.append((lbl(*a),lbl(*center)))
assert sum(d*d for d in dim)==36
print('fusion subcategories and relative centers',subs)
spec=dict(schema='spec@v3',indexing='scalar@v1',multiplicity_free=True,
    cat='C225 ordinary S3 double',labels=list(labels),unit='A',
    coefficient_field=dict(coeffs=[1,-1,1],root_order='real_imag_lex_exact@v1',root_index=2),
    N=[[labels[a],labels[b],labels[c],1] for a,b,c in J],F=f,R=r)
raw=json.dumps(spec,separators=(',',':')).encode()
Path('results/r14/ds3.spec.json').write_bytes(raw)
print('PASS N,F,R',len(J),len(f),len(r),'sha256',hashlib.sha256(raw).hexdigest())
