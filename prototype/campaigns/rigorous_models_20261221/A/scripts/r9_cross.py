"""A164 cross-check. Sum masses over thresholds, use displacements for all
ring contacts, and six-dimensional prefix sums instead of transfer matrices.
Also compare the weighted physical A177 upper bound to every *realizable*
subset of exterior cutoffs on the ring."""
from fractions import Fraction as Q
from math import prod, lcm, ceil
from pathlib import Path
from itertools import product
import json, measure
measure.begin()
def load(name):
    return json.loads(Path('results/r9_'+name+'.json').read_bytes())
physical=load('pairs')
G=load('gap')
U=load('upper')
D=physical['directions']+[[-x,-y] for x,y in physical['directions']]
def delta(x,y):return [b-a for a,b in zip(x,y)]
def direction(i,j):return D.index(delta(D[i],D[j]))
r2=Q(81,196)
z=[r2**j for j in range(6)]+[r2**6]*6
mass=[w*(1+h) for w,h in zip(z,[Q(1,2)]*6+[Q(73,16)]*4+[3,0])]
total=sum(mass)
tails=[sum(mass[j:]) for j in range(1,7)]
assert total==Q(G['tot']) and tails==list(map(Q,G['tail']))
# Twice count path use by taking the mass on the far side from the pin.
def resistance(target,rate):
    ans=total/(z[target]*rate) if rate else Q(0)
    for edge,k in enumerate([12]*6+[8]*4+[32],1):
        ans+=k*sum(mass[edge:] if target<edge else mass[:edge])/z[edge]
    return ans+12*9+5*32
c=resistance(0,None)
pins=[resistance(6,Q(1,2)),resistance(10,Q(56,263))]
assert c==Q(G['c']) and pins==list(map(Q,G['pin']))
w=[5,9,5,3,3,6]
edges={i:[j for j in range(6) if delta(D[i],D[j]) in D] for i in range(6)}
toward=[D.index([-x,-y]) for x,y in D]
assert all(len(n)==2 for n in edges.values())
cols=[sum(w[j]*tails[direction(j,i)]/w[i] for j in n)/total for i,n in edges.items()]
assert max(cols)==Q(G['ringbeta']) and sum(tails)/total==Q(G['beta'])
assert c/(1-max(cols))==Q(G['ring']) and c/(1-sum(tails)/total)==Q(G['G'])
print('29 masses aggregated, three resistance sums and both influence bounds passed')
# Each h_i is the count of occupied directions. A held edge k has h_i > k.
scale=lcm(*(a.denominator for a in mass))
masses=[int(scale*h) for h in mass[:6]]+[int(scale*sum(mass[6:]))]
bonds=[(i,j,direction(i,j),direction(j,i)) for i,n in edges.items() for j in n if i<j]
allh=range(7)
Z=[0 if any(h[i]>a and h[j]>b for i,j,a,b in bonds) else prod(masses[t] for t in h)
   for h in product(allh,repeat=6)]
assert sum(bool(x) for x in Z)==29601
for i in range(6):
    stride=7**i
    for g in range(0,len(Z),stride*7):
        for l in range(g+stride,g+7*stride):Z[l]+=Z[l-stride]
def idx(h):return sum(7**(5-i)*x for i,x in enumerate(h))
worst=Q(0)
for j,h in enumerate(product(allh,repeat=6)):
    den=Z[idx([min(x,y) for x,y in zip(toward,h)])]
    assert Z[j]>=den>0
    if Z[j]*worst.denominator>worst.numerator*den:
        worst=Q(Z[j],den);cut=h
assert worst==Q(G['inv_prob']) and ceil(max(Q(G['G']),worst*(max(pins)+Q(G['ring']))))==G['denominator']==89962
print('117649 occupancy words, 29601 compatible, all prefix sums verified. Maximizer',cut)
# Independent check of the *average* over the neighbor whose first
# crossing is inward. At the exterior, any first blocker of a ring site
# is one of its three outward neighbors or absent. Include even
# unachievable tuples. Successively impose freedom towards the center.
choices=[sorted(set(allh)-{toward[i],*(direction(i,j) for j in n)}) for i,n in edges.items()]
assert all(len(h)==4 for h in choices)
C,W=([Q(x) for x in U[k]] for k in ('costs','masses'))
diff=[U['denominator']*a-b for a,b in zip(C,W)]
s=lcm(*(a.denominator for a in diff))
test=[int(s*x) for x in diff]
for h in product(*choices):
    h=list(h)
    z0=Z[idx(h)]
    count=[]
    for j in range(6):
        h[j]=min(h[j],toward[j])
        z1=Z[idx(h)]
        count.append(z0-z1)
        z0=z1
    count.append(z0)
    assert min(count)>=0 and count[3]>=r2*sum(count[4:])
    assert sum(a*b for a,b in zip(count,test))<0
assert U['denominator']==9269
print('A177 upper bound verified over all 4096 tuples of outward cutoffs')
