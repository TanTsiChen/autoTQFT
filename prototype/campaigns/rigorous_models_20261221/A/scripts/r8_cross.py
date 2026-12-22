"""Independent full ring enumeration and lifted support check.
Aggregate clock mass by the actual set of occupied directions, compute all
prefix partition functions by coordinate-wise partial sums, no transfer matrices."""
import json,measure
from math import lcm,ceil,prod
from pathlib import Path
from fractions import Fraction as Q
from itertools import product
from collections import Counter
measure.begin()
def load(name):
    return json.loads(Path('results/r8_'+name+'.json').read_bytes())
H=load('pairs')
D=H['directions']+[[-x,-y] for x,y in H['directions']]
def direction(i,j):
    return D.index([D[j][0]-D[i][0],D[j][1]-D[i][1]])
def towards(i):
    return D.index([-x for x in D[i]])
# Sum masses of all 41 positions by branch and by spine point. Derive each
# transfer norm by rational inverses at the two target eigenvalues.
def move(k):
    return 2*sum(sum(1/(Q(3,2)+2*sum(bits)+t)**2 for t in [-1,1])
                 for bits in product([0,1],repeat=k))
def test(k):
    return sum(Q(1,(1+2*sum(bits))**2) for bits in product([0,1],repeat=k))
x,y=move(4),move(2)
a,b=test(3),test(2)
p=Q(16,49)
z=[p**j for j in range(6)]+[p**6]*6
leaf=[[Q(17,26)**2,Q(7,26)**2] for _ in range(6)]
leaf.extend([[a]*6+[x],[x,x],[x,x],[x,x],[x,y],[y,b]])
assert sum(len(v) for v in leaf)+len(z)==41
wt=[v*(1+sum(l)) for v,l in zip(z,leaf)]
R=load('gap');C=load('sharp');U=load('upper')
assert [1+sum(l) for l in leaf[6:]]==list(map(Q,U['endpoint_masses']))
t=sum(wt)
assert t==Q(R['mass'])
tails=[sum(wt[j:]) for j in range(1,7)]
assert tails==list(map(Q,R['tails']))
# Swap the sums, charge each edge by the total mass across it from the pin.
def distance(pin,penalty):
    result=t/z[pin] if penalty else Q()
    for i in range(1,12):
        charge=sum(wt[:i]) if i<=pin else sum(wt[i:])
        result+=charge/z[i]*(Q(200,21) if i<=6 else 1)
    return result+12*9+10*8+7
c=distance(0,False)
assert c==Q(C['c']) and distance(6,True)==Q(C['d0']) and distance(11,True)==Q(C['d1'])
assert Q(C['G'])==c/(1-sum(tails)/t)
w=[5,9,5,3,3,6];cols=[]
edges={i:[] for i in range(6)}
for i in range(6):
    for j in range(6):
        if [a-b for a,b in zip(D[j],D[i])] in D:edges[i].append(j)
    assert len(edges[i])==2
    cols.append(sum(tails[direction(j,i)]*w[j]/w[i] for j in edges[i])/t)
assert max(cols)==Q(C['ringbeta'])
print('41 masses, three pinned resistance sums, mixed neighbor directions, contraction coefficients passed')
# coordinate h_j=0..6 counts the directions held, namely 0 <= k < h_j
unit=lcm(*(v.denominator for v in wt))
mass=[int(unit*v) for v in wt[:6]]+[int(unit*sum(wt[6:]))]
assert sum(mass)==unit*t
constraints=[(i,j,direction(i,j),direction(j,i)) for i in edges for j in edges[i] if i<j]
Z=[];allh=range(7)
for h in product(allh,repeat=6):
    legal=not any(h[i]>a0 and h[j]>b0 for i,j,a0,b0 in constraints)
    Z.append(prod(mass[v] for v in h) if legal else 0)
assert len(Z)==7**6
count=sum(bool(v) for v in Z)
for i in range(6):
    stride=7**i
    for g in range(0,len(Z),stride*7):
        for l in range(g+stride,g+7*stride):Z[l]+=Z[l-stride]
def offset(h):
    return sum((7**(5-i))*min(h[i],toward[i]) for i in range(6))
toward=list(map(towards,range(6)))
h0=Q()
for i,h in enumerate(product(allh,repeat=6)):
    den=Z[offset(h)]
    assert 0<den<=Z[i]
    if Z[i]*h0.denominator>den*h0.numerator:
        h0=Q(Z[i],den);witness=h
assert h0==Q(C['h'])
assert ceil(max(Q(C['G']),h0*(distance(11,True)+c*100/69)))==C['denominator']==97147
print('direct enumeration',len(Z),'ring words,',count,'legal, all cutoffs passed. Maximizer (in geometric order)',witness)
# Lift all operator rows, identifying a data qubit by its two endpoints on
# the minimum square-period torus. Check displacements, repeated terms and degrees.
def shift(i,d):
    x,y=divmod(i,10)
    return 10*((x+d[0])%10)+(y+d[1])%10
def bond(i,d):
    x,y=sorted(shift(i,list(map(int,b.split(',')))) for b in d[1:].split('_'))
    assert y in [shift(x,j) for j in D]
    return 34800+x*100+y
deg=Counter()
pairs=set()
for i in range(100):
    for op,a,b0,_ in H['terms']:
        if op=='N':continue
        u=i*348+a
        if op in ('NX','NZ'):v=bond(i,b0)
        elif op.startswith('E'):v=shift(i,D[int(op[1])])*348+b0
        else:v=i*348+b0
        assert u!=v
        key=(min(u,v),max(u,v))
        if key not in pairs:
            pairs.add(key)
            deg[u]+=1;deg[v]+=1
assert len(pairs)==270500 and len(deg)==35100
assert max(deg.values())==641
assert Counter(v for x,v in deg.items() if x>=34800)=={392:100,449:100,641:100}
print('10 by 10 periodic supports:',len(pairs),'distinct pairs,',len(deg),'sites, max degree',max(deg.values()))
