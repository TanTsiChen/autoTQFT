"""A77-A78. Dual-tree sweep and independent per-face amplitude ratios.
Geometry is generated from the lattice. Amplitudes are rational functions."""
import measure
measure.begin()
from itertools import combinations,product
from sympy import symbols, factor, sympify, cancel
from r4_angles import local,A,B,W,S
from r4_patch import good

# In basis e,e-f the outward directions in boundary order are
# f, f-e, -e, -f, e-f, e.
delta=[(1,-1),(0,-1),(-1,0),(-1,1),(0,1),(1,0)]
def nb(p,j):
    x,y=delta[j]
    return p[0]+x,p[1]+y
def edge(p,q):return tuple(sorted((p,q)))
grid=set(product(range(-1,3),range(-2,2)))
tri=[(0,0),(1,-1),(0,-1)]
tree=[]
seen=set()
for y in reversed(range(-2,2)):
    for x in reversed(range(-1,3)):
        p=x,y
        if seen:
            q=nb(p,5 if x<2 else 4)
            assert q in seen and all(p not in e for e in tree)
            tree.append(edge(p,q))
        seen.add(p)
assert len(tree)==15 and seen==grid
edges={edge(p,nb(p,j)) for p in grid for j in range(6) if nb(p,j) in grid}
triangles=[{edge(u,v) for u,v in combinations(t,2)} for t in combinations(sorted(grid),3) if
           all(edge(u,v) in edges for u,v in combinations(t,2))]
used=set(tree)
for x in (1,0,-1):
    for y in (-2,-1,0):
        a,b,c,d=(x,y),(x+1,y),(x,y+1),(x+1,y+1)
        for t in ((b,c,d),(a,b,c)):
            T={edge(u,v) for u,v in combinations(t,2)}
            assert T in triangles and len(T-used)==1
            used.update(T)
assert used==edges and len(used)==33
def faces(p):
    return ([edge(p,nb(p,j)) for j in range(6)],
            [edge(nb(p,j-1),nb(p,j)) for j in range(6)])
footprint={e for p in tri for t in faces(p) for e in t}
assert footprint<=edges and len(footprint)==24
print('sweep',len(tree),'projections,',len(triangles),'triangle completions,',len(edges),'edges, triad footprint',len(footprint))

# Determine boundary and external words from the geometry and p,q,r,x,y,z.
indices={edge(tri[j],tri[k]):3+i for i,(j,k) in enumerate(combinations(range(3),2))}
for j,p in enumerate(tri):
    for e in faces(p)[0]:
        if e not in indices:indices[e]=j
def label(e):return 'pqrxyz'[indices[e]] if e in indices else '0'
for p in tri:print('geometry',p,*(''.join(map(label,t)) for t in faces(p)))
def labels(w,j):
    return tuple(tuple(int(w[indices[e]]) if e in indices else 0 for e in t) for t in reversed(faces(tri[j])))
def legal(w):return all(good(*labels(w,j)) for j in range(3))
assert sum(legal(w) for w in product((0,1),repeat=6))==15
U=[symbols('u'+f+'0:4') for f in 'PQR']
V=[symbols('v'+f+'0:4') for f in 'PQR']
ws=symbols('wP wQ wR')
ss=symbols('sP sQ sR')
def step(w,t):
    diff=[k for k in range(3) if w[k]!=t[k]]
    assert len(diff)==1 and legal(w) and legal(t)
    j=diff[0]
    assert w[5-j]==t[5-j]
    a,b=labels(w,j); c,d=labels(t,j)
    assert a==c
    col=local(a)
    assert b in col and d in col
    ratio=cancel(sympify(col[d])/col[b])
    return ratio.xreplace(dict(zip((*A,*B,W,S),(*U[j],*V[j],ws[j],ss[j]))))
E,P,Q,R='000000','100110','010101','001011'
qr,pr,pq='011110','101101','110011'
yy,zz='101111','011111'
wP,wQ,wR=ws
w=wP*wQ*wR
for h,y in zip((P,Q,R),ws):assert step(E,h)==y
rows=[
    (qr,[R],[Q],wQ*wR,U[1][2],1/wR),
    (pr,[R],[P],wP*wR,U[0][1],1/wR),
    (pq,[Q],[P],wP*wQ,U[0][0],U[1][3]),
    ('111000',[R,qr],[R,pr],w,U[1][2]*U[0][1],U[0][1]*U[1][3]),
    ('111011',[R,zz],[R,yy],w,V[1][2]*V[0][0]*V[0][1],V[0][1]*U[1][3])]
def get(path):
    term=1
    for a,b in zip(path,path[1:]):term*=step(a,b)
    return cancel(term)
for word,a,b,scale,f,g in rows:
    x,y=[cancel(get([E]+s+[word])/scale) for s in (a,b)]
    assert x==f and y==g
    print(word,'via',*a,'and',*b,'dividing by',scale,'gives',x,'=',y)
print('All path identities in independent symbols passed')
