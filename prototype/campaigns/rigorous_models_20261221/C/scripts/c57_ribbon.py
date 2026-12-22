"""Flat-disk isometry and odd sector generation. No dependence on the constructor."""
import budget
from itertools import product
from pathlib import Path
import json
# Two triangular faces with a common edge. Root 0, four matter pairs, 5 links.
edges=[(0,1),(1,2),(2,0),(1,3),(3,2)]
def bit(n,j):
    return n>>j&1
def grad(f):
    return sum((bit(f,i)^bit(f,j))<<b for b,(i,j) in enumerate(edges))
def curv(g):
    return tuple((g&mask).bit_count()%2 for mask in (7,26))
def act(f,x):
    for j in range(4):
        if bit(f,j) and bit(x,2*j)!=bit(x,2*j+1):
            x^=3<<(2*j)
    return x
frames=range(0,16,2)
fg={grad(f):f for f in frames}
assert set(fg)=={g for g in range(32) if curv(g)==(0,0)}
for g in range(32):
    # A neutral cluster can be flattened by flipping the internal common edge.
    assert (curv(g)[0]==curv(g)[1])==any((g^b) in fg for b in [0,2])
for g,f in fg.items():
    for p in range(4):
        fp=f^(15*bit(f,p))
        assert grad(fp)==g and not bit(fp,p)
        for v in range(4):
            paths=[k for k in range(32) if all((k&grad(1<<j)).bit_count()%2==((j==p)^(j==v)) for j in range(4))]
            assert paths and all((g&k).bit_count()%2==bit(fp,v) for k in paths)
print('two-face disk: 8 gradients, all 32 flux tests and all root paths')
for x in range(256):
    col={(g,act(f,x)) for g,f in fg.items()}
    assert len(col)==8 and {act(fg[g],y) for g,y in col}=={x}
    for j in range(4):
        tr={(g^grad(1<<j),act(1<<j,y)) for g,y in col}
        expected=x if j else act(15,x)
        assert tr=={(g,act(f,expected)) for g,f in fg.items()}
    # Odd local field Z_0-Z_1 at each p. Changing root adds one electric segment.
    for p in range(4):
        def odd(y):return bit(y,2*p+1)-bit(y,2*p)
        assert all(odd(y)==(-1)**bit(fg[g],p)*odd(x) for g,y in col)
print('all 256 isometry columns, four gauge actions and odd electric endpoints')
# Every flat matrix unit between assignments is a diagonal unit times frame changes.
for g,h in product(fg,repeat=2):
    f=fg[g]^fg[h]
    assert grad(f)==g^h
    for x in range(256):
        assert act(f,act(fg[g],x))==act(fg[h],x)
print('all 64 link matrix units reduced by a gradient')
s=json.loads(Path('results/r4/c57_nfr.json').read_text())
labels=s['labels']
def N(a,b):
    return [z for x,y,z,k in s['N'] if (x,y)==(a,b)]
def grade(a,b):
    [t]=N(a,b)
    def phase(x,y):
        literal=s['R'].get('|'.join([x,y,t]),{'rat':[1,1]})
        row=literal['coordinates'] if 'coordinates' in literal else [literal['rat']]
        [(j,p,q)]=[(j,p,q) for j,(p,q) in enumerate(row) if p]
        assert abs(p)==q==1
        return j+32*(p<0)
    k=(phase(a,b)+phase(b,a))%64
    assert k in (0,32)
    return 1 if k==0 else -1
H,L='K','L'
even={x for x in labels if grade(H,x)==1}
odd=set(labels)-even
assert len(even)==9 and len(odd)==6
assert {x for x in 'IJKL' if all(grade(x,b)==1 for b in even)}=={'I','K'}
assert grade(L,'D')==-1 and grade(H,'P')==-1
for a in labels:
    for b in labels:
        assert all(grade(H,c)==grade(H,a)*grade(H,b) for c in N(a,b))
for t in ['P','Q']:
    assert set(N(t,t))<=even and 'I' in N(t,t)
    assert {c for a in even for c in N(t,a)}==odd
    # Frobenius adjunction for the odd composites.
    for a,b in product(even,repeat=2):
        assert len(set(N(t,a))&set(N(t,b)))==sum(a in N(c,b) for c in N(t,t))
    print(t,'square',N(t,t),'odd summands generated',sorted(odd),'81 adjunction counts')
print('all 225 pairs respect the electric grading')
