"""Independently audit the path, separator constraints and A23 (9)."""
import budget
from fractions import Fraction as Q
import json
from collections import Counter
from itertools import combinations, product
from math import prod,isqrt

cell = json.load(open('results/cell.json'))
slots = cell['slots']
sep = cell['separators']
windows = cell['windows']
loc = [j for j,v in enumerate(slots) for _ in range(v)]
M = len(loc)
assert sep[:3]==[0,1,2] and windows==list(map(list,zip(sep,sep[1:]+[len(slots)])))
assert all(1<=s<=3-(i in sep) for i,s in enumerate(slots))
print('dimensions',Counter([s+1+(i in sep) for i,s in enumerate(slots)]+[4]*7))

# Count zero words exactly, without assuming one pulse. At a separator
# propagate each choice of its vacancy/occupied levels along the windows.
rules = cell['charges']
assert rules['forbid']==[0,'R'] and rules['right_R']==1
prior = {'L':1,0:1,1:1} # left endpoint pays [R_0]
for i,j in windows:
    nxt = Counter()
    for a,b in product(['L','R']+list(range(slots[i])),
                       ['R'] if j==len(slots) else ['L','R']+list(range(slots[j]))):
        for n in product(*(range(slots[k]+1) for k in range(i+1,j))):
            if sum(int(x>0) for x in n)==(a=='L')+(b=='R')-1:
                nxt[b] += prior.get(a,0)
    prior = nxt
assert prior=={'R':M}

pairs = set()
def bond(x,y):
    assert x!=y
    pairs.add(tuple(sorted((x,y))))
for i,j in windows:
    for a,b in combinations(range(i,min(j+1,len(slots))),2):
        bond(f'p{a}',f'p{b}')

def word(t):
    return [t-loc.index(j) if j==loc[t] else (
            ('L' if j<loc[t] else 'R') if j in sep else '.') for j in range(len(slots))]
def vacancy(j,left):
    return ('L' if left else 'R') if j in sep else '.'

threshold = rules['claim_levels']
triangle = rules['owner_triangle']
assert threshold==[1,3,5]
assert sorted((a-x,b-y) for a,b in triangle for x,y in triangle if (a,b)!=(x,y))==[
    (-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0)]
state = [word(t) for t in range(M)]
for t,w in enumerate(state):
    assert all(sum(type(u)==int for u in w[i+1:j]) ==
               (w[i]=='L')+(j==len(w) or w[j]=='R')-1 for i,j in windows)
    assert [(q in ('L',1)) for q in w[:3]] == [t>=l for l in threshold]

time = 0
counts = Counter()
read = Counter()
for kind,t,*args in cell['path']:
    counts[kind]+=1
    pulse = f'p{loc[t]}'
    if kind in ('controlled','transfer','reserve'):
        assert t==time+1
        i,j = loc[time],loc[t]
        w = state[time].copy()
        if kind=='transfer':
            assert j==i+1 and w[j]==vacancy(j,False) and w[i]==slots[i]-1
            w[i],w[j] = vacancy(i,True),0
            bond(f'p{i}',pulse)
        else:
            assert i==j
            w[i] += 1
            if kind=='reserve':
                assert args==[j] and t==threshold[j]
                bond(pulse,f'owner{j}')
            else:
                assert t>5 and args[0]!=args[2]
                for k in (0,2): bond(pulse,args[k])
        assert w==state[t]
        time = t
    else:
        assert time==t and kind in ('test','block','frame')
        if kind=='test':
            read[t]+=1
            bond(pulse,args[0])
assert time==M-1 and read=={5:12,25:1,M-1:6}
assert sorted(pairs)==list(map(tuple,cell['pairs']))
print('zero pulse words',M,'path',dict(counts),'readouts',dict(read))
print('site pairs',len(pairs),Counter(a[0]+b[0] for a,b in pairs))

ratios = list(map(Q,cell['ratios']))
assert ratios==[Q(1,3)]*4+[1]*(M-5)
z,R = [Q(1)],[Q(0)]
for r in ratios:
    z.append(z[-1]*r*r)
    R.append(R[-1]+1/z[-1])
rho = sum(z)-1
tails = [sum(z[t:]) for t in threshold]
beta = 2*sum(tails)/(1+rho)
c = sum(m*u for m,u in zip(z,R))
h = prod(1+sum(tails)-x for x in tails)
assert 0<beta<1 and 0<rho<1
G,B = c/(1-beta),c/(1-2*rho/(1+rho))
cost = [sum(m*(abs(R[v]-u)+1/z[v]) for m,u in zip(z,R)) for v in read]
a0,W = 1,2
D0 = max(cost[0],cost[2])+cost[1]
X,Y = h*D0,6*(h-1)*W*B
def ceil(x): return -(-x.numerator//x.denominator)
root = isqrt(ceil(X*Y))
root += int(root*root<X*Y)
inv = G+a0*(X+Y+2*root)
for k in 'rho tails beta c h G B cost a0 W D0 X Y root inv'.split():
    print(k,globals()[k])
print('uniform full gap >= J /',ceil(inv))
