"""Independent charge and clock tests. The latter propagates basis columns,
without using the generator's Heisenberg algebra or path classification."""
import budget,json
from pathlib import Path
from itertools import product,permutations
from fractions import Fraction as Q
from collections import defaultdict,Counter
record=json.loads(Path('results/r10/clock.json').read_text())
# Four ordered zero modes, alpha_i alpha_j = omega alpha_j alpha_i for i<j.
def pairing(v,w):
    return sum(v[i]*w[j]-v[j]*w[i] for i in range(4) for j in range(i+1,4))%3
basis=[v for v in product(range(3),repeat=4) if sum(v)%3==0]
radical=[v for v in basis if all(pairing(v,w)==0 for w in basis)]
assert radical==[(0,0,0,0),(1,2,1,2),(2,1,2,1)]
def diff(a,b):return tuple(int(x==a)-int(x==b) for x in range(4))
def add(v,w):return tuple((a+b)%3 for a,b in zip(v,w))
# E,N,W,S endpoints and the four successive corners of a circulating charge
corners=[diff((i+1)%4,i) for i in range(4)]
assert all(add(corners[i],corners[i+2]) in radical for i in range(2))
assert pairing(*corners[:2])==1
assert add(add(corners[0],corners[1]),diff(0,2))==(0,0,0,0)
print('neutral operators',len(basis),'radical',radical,'corner pairing one')
# Charge histories on the oriented cycle. Only balanced backtracking or a loop.
total=Counter()
for k in range(1,5):
    for seq in product(range(8),repeat=k):
        flux=[seq.count(i)-seq.count(i+4) for i in range(4)]
        if all(flux[i]==flux[i-1] for i in range(4)):total[k,flux[0]]+=1
assert total[4,1]==total[4,-1]==24 and set(total)=={(2,0),(4,0),(4,1),(4,-1)}
# 40 elementary contributions in units 1/16 cannot make zero over cube roots.
assert sum(2 if (p[0]-p[1])%2 else 1 for p in permutations(range(4)))==40
print('balanced charge paths by order,winding',dict(total),'40 mod 3 = 1')
# Direct enumeration on the four aligned dimers. Store actual spin labels.
# Ordered as (A0,A1,A2,A3,B0,B1,B2,B3). Local Y cycles down with phase -j.
def actions(v):
    for pair,Y in [((0,5),False),((3,6),False),((1,6),True),((0,7),True)]:
        for inverse in [False,True]:
            a=list(v);w=0
            for i in pair:
                for _ in range(1+int(inverse)):
                    if Y:w-=a[i]
                    a[i]=(a[i]+(-1 if Y else 1))%3
            yield tuple(a),w%3
def apply(vec):
    t=defaultdict(Q)
    for (v,j),w in vec.items():
        for v1,q in actions(v):
            t[v1,(j+q)%3]-=w
    return t
def cost(v):return sum((a+b)%3!=0 for a,b in zip(v,v[4:]))
def compress(v):
    out=defaultdict(Q)
    for (z,p),a in v.items():
        if p!=2:out[z,p]+=a
        else:
            out[z,0]-=a;out[z,1]-=a
    return {k:w for k,w in out.items() if w}
for bits in product(range(3),repeat=4):
    source=bits+tuple(-i%3 for i in bits)
    vec={(source,0):Q(1)}
    for k in range(1,5):
        moved=apply(vec)
        low={key:w for key,w in moved.items() if not cost(key[0])}
        vec={key:-w/cost(key[0]) for key,w in moved.items() if cost(key[0])}
        if k<4:
            assert compress(low)==({} if k==1 else {(source,0):(-4 if k==2 else -2)})
        else:
            low[source,0]=low.get((source,0),0)+8  # four bonds, (2)(4)
            # Scalars on a square evaluated independently of bulk counting.
            ans={(source,0):Q(5,6)}
            for s in (1,-1):
                a,b,c,d=bits
                v=(a,(b-s)%3,c,(d+s)%3)
                j=(s*(1-a-b+c+d)+1)%3
                ans[v+tuple(-k%3 for k in v),j]=-1
            assert compress(low)==compress(ans), (bits,compress(low),compress(ans))
assert record['4']['W']==['0','-1'] and record['4']['W*']==['1','1']
initial=Q(record['4']['0'][0])
opposite=Q(record['4']['01'][0])
same=Q(record['4']['03'][0])
assert 4*initial+2*opposite+2*same==Q(5,6)
assert 2*initial+2*same+4*opposite==Q(record['bulk_scalar_4'][0])==-1
print('81 columns: full square through order four, scalar 5/6 at fourth order, bulk -1 per dimer')
# Check the two straight-through contributions omitted by a single open square.
# No common endpoint spin, so all phases cancel on a return, also for a pair of Y links.
for left,right in product((-1,1), repeat=2):
    delta=[(left,left,0),(0,right,right)]
    net=Q(1)  # two folds, one scalar for each order of the links
    for order in permutations([0,1,2,3]):
        v=[0]*3
        w=Q(-1)
        for h in order[:3]:
            v=[(a+(1 if h<2 else -1)*b)%3 for a,b in zip(v,delta[h%2])]
            if not any(v):break
            w/=sum(map(bool,v))
        else:net+=w
    assert net==opposite
print('straight-through pair at either axis',net)
# X and Z rows of the final clock operator on the smallest untwisted compatible torus.
L=6;rows=[]
for a,b in product(range(L),repeat=2):
    row=[0]*(2*L*L)
    for u,v,x,z in [(0,0,0,-1),(1,0,-1,-1),(1,1,0,1),(0,1,1,1)]:
        j=2*(((u+a)%L)*L+(v+b)%L);row[j:j+2]=[x,z]
    rows.append(row)
for r,s in product(rows,repeat=2):
    assert sum(r[i]*s[i+1]-r[i+1]*s[i] for i in range(0,len(r),2))%3==0
piv={}
for row in rows:
    v=[a%3 for a in row]
    for j,u in piv.items():v=[(a-v[j]*b)%3 for a,b in zip(v,u)]
    if any(v):
        j=next(i for i,a in enumerate(v) if a)
        piv[j]=[x*v[j]%3 for x in v]
assert len(piv)==L*L-2
print('commuting ternary plaquettes rank',len(piv),'torus degeneracy 9')
# Theta cut in the two-copy edge convention. Scalars are pairs a+b phi.
def mult(p,q):return (p[0]*q[0]+p[1]*q[1],p[1]*q[0]+p[0]*q[1]+p[1]*q[1])
def add2(p,q):return tuple(x+y for x,y in zip(p,q))
for names in [(0,2),(0,1,2,3)]:
    dims=[(1,0),(0,1),(0,1),(1,0)]
    norm=(0,0);den=(0,0)
    for a in names:den=add2(den,mult(dims[a],dims[a]))
    for a,b,c in product(names,repeat=3):
        if abs(a-b)<=c<=min(a+b,6-a-b) and (a+b+c)%2==0:
            norm=add2(norm,mult(mult(dims[a],dims[b]),dims[c]))
    assert mult(den,den)==norm
    r=5 if len(names)==2 else 20
    assert mult((0,Q(1,r)),norm)==mult(mult(dims[2],dims[2]),dims[2])
    print('theta',names,'normalization',norm,'p_222=phi/'+str(r),'negative conjugate')
