"""Combinatorial checks for reflection, projection, and twisted geometry.
Use only discrete vertex, link and face data. No quantum Hamiltonian matrix."""
from itertools import product, permutations
from collections import Counter, defaultdict
import measure
measure.begin()

def tile_checks(L,H,ox,oy):
    # Verify identities as multisets of formal local functions for arbitrary fields.
    P=lambda x,y:((x+ox)%L,(y+oy)%H)
    centers=list(product(range(L),range(H)))
    blocks=list(product(range(L//2),range(H//2)))
    data={}
    for i,j in blocks:
        verts=tuple(P(2*i+(u^(i%2)),2*j+(v^(j%2))) for u,v in product((0,1),repeat=2))
        data[i,j]=(P(2*i,2*j),verts)
    marks={p for p,c in data.values()}
    assert Counter(v for p,vs in data.values() for v in vs)==Counter(centers)
    def edges():
        for i,j in blocks:
            yield ((i,j),((i+1)%(L//2),j))
            yield ((i,j),(i,(j+1)%(H//2)))
    U=set(centers)-marks
    touched=set(); compared=set()
    for d,l in enumerate((L,H)):
        for first in range(0,l//2,2):
            # Retained indices first,...,first+l/2-1 before offset.
            seam={(first-1)%l,(first+l//2-1)%l}
            def index(p):return (p[d]-(ox,oy)[d])%l
            def side(p):return ((index(p)-first)%l)//(l//2)
            def src(p,keep,face=False):
                if face and index(p) in seam:return None # positive crossing face
                if side(p)==keep:return p
                q=list(p)
                q[d]=(2*(first+(ox,oy)[d])-1-p[d]-int(face))%l
                return tuple(q)
            label_edges=Counter()
            target_edges=Counter()
            seam_faces={p for p in U if index(p) in seam}
            touched.update(seam_faces)
            assert not (marks & seam_faces)
            for v,w in edges():
                if side(data[v][0])!=side(data[w][0]):compared.add((v,w))
                else:target_edges[tuple(sorted((v,w)))]+=2
            mixed=Counter(); rewards=Counter(); unmarked=Counter()
            for keep in (0,1):
                owners={}
                for block,(p,vertices) in data.items():
                    j=src(p,keep,True); corners=tuple(src(v,keep) for v in vertices)
                    i=((j[0]-ox)%L//2,(j[1]-oy)%H//2)
                    assert data[i]==(j,corners)
                    owners[block]=i
                    mixed.update(corners)
                    rewards[j,corners]+=1
                for v,w in edges():
                    if owners[v]!=owners[w]:
                        label_edges[tuple(sorted((owners[v],owners[w])))]+=1
                unmarked.update(src(p,keep,True) for p in U-seam_faces)
            assert label_edges==target_edges
            assert mixed==Counter({p:2 for p in centers})
            assert rewards==Counter({pair:2 for pair in data.values()})
            assert unmarked==Counter({p:2 for p in U-seam_faces})
    assert U==touched and set(edges())==compared
    return marks
for L,H in ((4,4),(8,12),(12,8),(16,8)):
    assert sum((Counter(tile_checks(L,H,x,y)) for x,y in product((0,1),repeat=2)),Counter())==Counter(product(range(L),range(H)))
print('four tiling offsets on four grid shapes, reflected rewards, lost defects and full seam coverage pass')

def quotient(a,b,reps,L):
    # Work in the physical square lattice modulo La,Lb, with no presumed graph labels.
    det=a[0]*b[1]-b[0]*a[1]
    def key(x,y):return ((x*b[1]-y*b[0])%(L*det),(y*a[0]-x*a[1])%(L*det))
    points={}
    for j,(x,y) in enumerate(reps):
        for u,v in product(range(L),repeat=2):
            xx=x+a[0]*u+b[0]*v; yy=y+a[1]*u+b[1]*v
            points[key(xx,yy)]=(xx,yy)
    assert len(points)==det*L*L
    def translate(p,d):return key(points[p][0]+d[0],points[p][1]+d[1])
    geometry={}
    for p in points:
        # A square is indexed by its lower-left corner.
        geometry[p]={translate(p,d) for d in product((0,1),repeat=2)}
        assert len(geometry[p])==4
    assert all(n==4 for n in Counter(v for s in geometry.values() for v in s).values())
    def layer(p):return tuple(x%det for x in p)
    sheets=[layer(key(*r)) for r in reps]
    perm=[]
    for move in (lambda x,y:(x+1,y),lambda x,y:(x,y+1),lambda x,y:(-y,x)):
        table={layer(p):layer(key(*move(*xy))) for p,xy in points.items()}
        assert all(table[layer(p)]==layer(key(*move(*xy))) for p,xy in points.items())
        perm.append(tuple(sheets.index(table[h]) for h in sheets))
    identity=tuple(range(det))
    def comp(x,y):return tuple(x[k] for k in y)
    group={identity}
    while (new:=group|{comp(x,y) for x in group for y in perm})!=group:group=new
    assert len(group)=={1:1,2:2,4:8}[det]
    if det==4:
        tx,ty,r=perm
        assert comp(r,tx)==comp(ty,r) and comp(tx,r)!=comp(r,tx)
        assert any(comp(z,z)!=identity for z in group)

    # Swap any number of components along a whole a seam. Check the actual graph.
    dist=Counter()
    for sigma in permutations(range(det)):
        h={p:translate(p,a) for p in points}
        v={p:translate(p,b) for p in points}
        for j,(x,y) in enumerate(reps):
            dest=reps[sigma[j]]
            for i in range(L):
                src=key(x+(L-1)*a[0]+i*b[0],y+(L-1)*a[1]+i*b[1])
                h[src]=key(dest[0]+i*b[0],dest[1]+i*b[1])
        assert set(h.values())==set(v.values())==set(points)
        assert all(h[v[p]]==v[h[p]] for p in points)
        seen=set(); periods=[]
        while len(seen)<len(points):
            base=next(p for p in points if p not in seen)
            z=base; cols=0
            while True:
                w=z
                for _ in range(L):
                    assert w not in seen
                    seen.add(w)
                    w=v[w]
                assert w==z
                cols+=1
                z=h[z]
                if z==base:break
            assert cols%L==0
            periods.append(cols//L)
        assert sum(periods)==det
        # Global gauge stabilizers = functions constant along all h and v edges.
        fixed=sum(all(s[j]==s[sigma[j]] for j in identity) for s in product(range(3),repeat=det))
        assert fixed==3**len(periods)
        dist[fixed]+=1
    assert dist=={1:{3:1},2:{3:1,9:1},4:{3:6,9:11,27:6,81:1}}[det]
    print('displacements',a,b,'sheets',det,'space action order',len(group),'low ranks by seam count',dict(sorted(dist.items())))
for a,b,r in [((1,0),(0,1),[(0,0)]),((1,1),(-1,1),[(0,0),(1,0)]),((2,0),(0,2),list(product((0,1),repeat=2)))]:
    quotient(a,b,r,8)
# All Ising configurations on the first ordinary 4x4 torus.
d=Counter()
for mask in range(1<<16):
    row=[(mask>>(4*j))&15 for j in range(4)]
    mixed=0
    for u,w in zip(row,row[1:]+row[:1]):
        flip=u^w
        mixed+=(flip|((flip<<1)&15)|(flip>>3)|(u^(((u<<1)&15)|(u>>3)))).bit_count()
    d[mixed]+=1
assert d[0]==2 and min(m for m in d if m)>3 and d[4]==32
print('4x4 center spins, counts near saturation', {k:d[k] for k in range(5)})

