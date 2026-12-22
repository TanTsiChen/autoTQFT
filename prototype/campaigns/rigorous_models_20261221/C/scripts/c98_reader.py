"""Independent exact reader of local modules and all fusion coordinates.
Imports no producer. The field embedding sends the generator to exp(2 pi i/144)."""
import budget,hashlib,json
from itertools import product
from pathlib import Path
from collections import defaultdict,Counter
from functools import lru_cache
from array import array
from math import isqrt
import sys
from flint import fmpq_poly as Poly,fmpq
folder=Path('results/r7')
def read(file):return json.loads((folder/(file+'.json')).read_bytes())
src=read('c98_modules')
seed=read('../r6/so3_nfr')
spec=read('c98_f')
basis=[]
codes={}
def put(value):
    key=tuple(value.coeffs())
    if key not in codes:
        codes[key]=len(basis)
        basis.append(value)
    return codes[key]
zero=put(Poly([0]));one=put(Poly([1]))
generator=Poly([0,1])
mod=generator**48-generator**24+1
@lru_cache(None)
def power(k):return put(generator.pow_mod(k%144,mod)) if hasattr(generator,'pow_mod') else put(generator**(k%144)%mod)
def value(literal):
    co=[0]*48
    for e,n,d in literal:
        assert 0<=e<48 and not co[e]
        co[e]=fmpq(n,d)
    return put(Poly(co))
arr=list(map(value,src['field']))
alphabet=list(map(value,spec['coefficients']))
assert len(set(alphabet))==len(alphabet)
@lru_cache(220000)
def prod(x,y):
    return put((basis[x]*basis[y])%mod)
@lru_cache(120000)
def plus(x,y):return put(basis[x]+basis[y])
@lru_cache(25000)
def conj(y):
    out=0
    for i,t in enumerate(basis[y].coeffs()):
        if t:out=plus(out,put(basis[power(-i)]*t))
    return out
def insert(A,key,val):
    if val:
        if key in A:val=plus(A[key],val)
        if val:A[key]=val
        else:A.pop(key,None)
def combine(A,x,B):
    if x:
        for pos,v in B.items():insert(A,pos,prod(v,x))
def from_seed(block):
    data={}
    for name,item in seed[block].items():
        labels=tuple(seed['labels'].index(a) for a in name.split('|'))
        co=item.get('coordinates',[item.get('rat')])
        data[labels]=put(sum((basis[power(9*n)]*fmpq(*v) for n,v in enumerate(co)),Poly(0)))
    return data
F=from_seed('F');R=from_seed('R')
def associator(a,b,c,d,e,f):return F[a,b,c,d,e,f] if a*b*c else one
def exchange(a,b,c):return R[a,b,c] if a*b else one
fusion={(seed['labels'].index(a),seed['labels'].index(b),seed['labels'].index(c)) for a,b,c,n in seed['N'] if n==1}
p=[1,0,2]
# Multiplication by quaternion table, t acting by triality.
G=range(24)
quat=[[1,2,3,4],[2,-1,4,-3],[3,-4,-1,2],[4,3,-2,-1]]
def product_group(g,h):
    i0,t=divmod(g%12,4);i1,u=divmod(h%12,4)
    for _ in range(i0):u=[0,2,3,1][u]
    z=quat[t][u]*(-1)**(g//12+h//12)
    return abs(z)-1+4*((i0+i1)%3)+12*(z<0)
m=[[product_group(a,b) for b in G] for a in G]
tr=[[m[m[a][b]][m[a].index(0)] for b in G] for a in G]
w=src['W']
for a,b,c in product(G,repeat=3):
    assert m[m[a][b]][c]==m[a][m[b][c]]
    if not a*b*c:assert w[a][b][c]==0
    for e in G:
        assert (w[b][c][e]+w[a][m[b][c]][e]+w[a][b][c]-w[m[a][b]][c][e]-w[a][b][m[c][e]])%144==0
def alpha(a,b,x):
    return power(w[tr[m[a][b]][x]][a][b]+w[a][b][x]-w[a][tr[b][x]][b])
def beta(a,x,y):
    return power(w[a][x][y]+w[tr[a][x]][tr[a][y]][a]-w[tr[a][x]][a][y])
for a,b in product(G,repeat=2):
    assert alpha(a,b,12)==power(72*(a//12+b//12-m[a][b]//12))
    assert beta(a,12,12)==one
    assert w[a][b][12]==w[a][12][b]==0
print('binary tetrahedral law, normalized 3-cocycle, central fermion and order two',flush=True)
labels=range(35)
D=src['dim2'];T=src['twist'];grade=src['grades']
assert len(grade)==len(D)==len(T)==35 and sum(D)==576
assert grade[0]==[[0,0],[12,1]]
A=[[[{int(row):arr[q] for row,q in col.items()} for col in mat] for mat in block] for block in src['actions']]
for x in labels:
    b=grade[x];U=A[x];s=len(b)
    assert s*s*(1+int(b[0][1]==2))==4*D[x] and len(U)==24
    for j,(g,r) in enumerate(b):
        assert b[j^1]==[m[g][12],p[r]]
        assert U[0][j]=={j:one}
        assert U[12][j]=={j:power(72*(g//12+(r==2)))}
        assert U[g][j]=={j:power(T[x]-[0,72,27][r])}
        if x==0:
            for h in G:assert U[h][j]=={j:power(72*j*(h//12))}
        for a in G:
            assert all(b[i]==[tr[a][g],r] for i in U[a][j])
            # Equivariance of right multiplication by the diagonal boson
            assert U[a][j^1]=={i^1:prod(prod(v,beta(a,g,12)),power(72*(a//12))) for i,v in U[a][j].items()}
            for h in G:
                lhs={}
                for i,v in U[h][j].items():combine(lhs,v,U[a][i])
                assert lhs=={i:prod(v,alpha(a,h,g)) for i,v in U[m[a][h]][j].items()}
        for i in range(s):
            for a in (1,4):
                v=0
                for k,u in U[a][j].items():
                    if k in U[a][i]:v=plus(v,prod(u,conj(U[a][i][k])))
                assert v==int(i==j)
# Orthogonality of the simple modules from equivariant Hom on grade-preserving
# matrices. Add the commuting involution imposing right B-linearity.
for x,y in product(labels,repeat=2):
    total=0
    for j,r in enumerate(grade[x]):
        for i,s in enumerate(grade[y]):
            if r!=s:continue
            for a in G:
                for bit in (0,1):
                    v=A[x][a][j].get(j^bit,0);u=A[y][a][i].get(i^bit,0)
                    if u*v:total=plus(total,prod(conj(v),u))
    assert basis[total]==48*(x==y),(x,y,basis[total])
print('local modules, right shifts and twists, all Hom traces and exhaustion at 576',flush=True)
N={(a,b,d):n for a,b,d,n in src['N']}
assert len(N)==len(src['N'])==3708 and Counter(N.values())=={1:3444,2:264}
out={(a,b):[(d,r) for d in labels for r in range(N.get((a,b,d),0))] for a,b in product(labels,repeat=2)}
J={}
for a,b,d,r,rows in src['splittings']:
    col=[{} for _ in grade[d]]
    for i,j,k,q in rows:
        assert (i,j) not in col[k] and arr[q]
        col[k][i,j]=arr[q]
    J[a,b,d,r]=col
assert len(J)==len(src['splittings'])==3972
for a,b in out:
    assert sum(isqrt(D[a]*D[b]*D[d]) for d,r in out[a,b])==D[a]*D[b]
    for d,r in out[a,b]:
        assert all(isqrt(D[a]*D[b]*D[d])**2==D[a]*D[b]*D[d] for d,r in out[a,b])
        mat=J[a,b,d,r]
        for k,xy in enumerate(mat):
            t,Z=grade[d][k]
            for (i,j),v in xy.items():
                g,X=grade[a][i];h,Y=grade[b][j]
                assert m[g][h]==t and (X,Y,Z) in fusion
                f=associator(X,Y,1,p[Z],Z,p[Y])
                assert mat[k^1][i,j^1]==prod(v,f)
                # (u.b) tensor v = alpha * u tensor (b.v), including the half braiding.
                f=associator(p[X],1,Y,Z,X,p[Y])
                coef=prod(exchange(1,Y,p[Y]),A[b][12][j][j])
                assert xy[i^1,j^1]==prod(v,prod(f,coef))
            for s in (1,4):
                x0={};x1={}
                for l,u in A[d][s][k].items():combine(x0,u,mat[l])
                for (i,j),v in xy.items():
                    c=prod(v,beta(s,grade[a][i][0],grade[b][j][0]))
                    for l,u in A[a][s][i].items():
                        for n,q in A[b][s][j].items():insert(x1,(l,n),prod(c,prod(u,q)))
                assert x0==x1
        # Orthogonal Hom basis on a single column suffices by simplicity.
        for s in range(r+1):
            v=0
            for key,u in J[a,b,d,s][0].items():
                if key in mat[0]:v=plus(v,prod(conj(u),mat[0][key]))
            assert bool(v)==(r==s)
        if not a*b:
            assert basis[mat[0][0,0]]==fmpq(1,2)
print('all 3972 binary inclusions balanced, right-linear, equivariant, orthogonal and complete',flush=True)
table={(a,b,c,i,j):arr[v] for a,b,c,i,j,v in src['R']}
assert len(table)==len(src['R'])==4500
for (a,b,d,i),maps in J.items():
    co=[table.pop((a,b,d,i,j)) for j in range(N[b,a,d])]
    for k,col in enumerate(maps):
        left={};right={}
        for (h,r),v in col.items():
            g,X=grade[a][h];Y=grade[b][r][1];Z=grade[d][k][1]
            for l,u in A[b][g][r].items():insert(left,(l,h),prod(prod(u,v),exchange(X,Y,Z)))
        for j,q in enumerate(co):combine(right,q,J[b,a,d,j][k])
        assert left==right
assert not table
print('all 4500 R coefficients by equality of maps',flush=True)
data=(folder/'c98_f.u16').read_bytes()
assert hashlib.sha256(data).hexdigest()==spec['sha256']
vals=array('H');vals.frombytes(data)
if sys.byteorder!='little':vals.byteswap()
assert set(vals)==set(range(len(alphabet)))
ptr=0;blocks=0;nu=0
# Reconstruct the reassociated left tree exactly as a linear combination,
# including all cancellations and zeroes, without using an inner product.
for a,b,c in product(labels,repeat=3):
    left=defaultdict(list);right=defaultdict(list)
    for e,i in out[a,b]:
        for d,j in out[e,c]:left[d].append((e,i,j))
    for f,k in out[b,c]:
        for d,l in out[a,f]:right[d].append((f,k,l))
    assert left.keys()==right.keys()
    for d in sorted(right):
        blocks+=1
        assert len(right[d])==len(left[d])
        Zout=grade[d][0][1]
        trees=[]
        for f,k,l in right[d]:
            Y={}
            for (i,t),u in J[a,f,d,l][0].items():
                for (j,h),v in J[b,c,f,k][t].items():
                    insert(Y,(i,j,h,grade[f][t][1]),prod(u,v))
            trees.append(Y)
        for e,i,j in left[d]:
            target={};rebuilt={}
            for (r,h),v in J[e,c,d,j][0].items():
                for (t,s),u in J[a,b,e,i][r].items():
                    ga,x=grade[a][t];gb,y=grade[b][s];gc,z0=grade[c][h]
                    phase=power(-w[ga][gb][gc])
                    q=prod(prod(u,v),phase)
                    for ell in range(3):
                        if (y,z0,ell) in fusion and (x,ell,Zout) in fusion:
                            f=associator(x,y,z0,Zout,grade[e][r][1],ell)
                            insert(target,(t,s,h,ell),prod(q,f))
            for tree in trees:
                combine(rebuilt,alphabet[vals[ptr]],tree);ptr+=1
            if a*b*c:nu+=len(trees)
            assert target==rebuilt,(a,b,c,d,e,i,j)
    if b==c==34 and a%10==0:print('checked first label through',a,'consumed',ptr,'distinct field elements',len(basis),flush=True)
assert ptr==len(vals)==spec['count']==2036504 and nu==2023108 and blocks==spec['blocks']==198019
print('PROVED by independent module reader. F blocks, full F, nonunit F, alphabet',blocks,ptr,nu,len(alphabet))
