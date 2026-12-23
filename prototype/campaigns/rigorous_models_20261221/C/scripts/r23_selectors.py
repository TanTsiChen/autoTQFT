"""Positive-path obstruction. Exhaust sizes, local switch supports, and trit parity."""
import budget
from itertools import product, permutations, combinations
from collections import Counter
from math import prod

def antichains(p):
    res=[]
    for k in range(len(p)+1):
        families=[f for f in combinations(p,k) if all(not(a<=b or b<=a) for a,b in combinations(f,2))]
        if not families:return k-1,res
        res=families
def switch_sets(layout):
    # Four levels per atom, including empty. Delete the indicated single
    # driven level to freeze one hard selector or delete nothing.
    base,disabled=layout
    options=[]
    for i,n in enumerate(base):
        e=n-(i==disabled)
        candidates=[(i,j,k) for j in range(3) for k in range(max(e,j+1),3) if (j<e or j>=n) and k>=n]
        # j,k are numbered with drives first, possibly deleted level at n-1.
        options.append([frozenset(z) for k in range(len(candidates)+1)
                        for z in combinations(candidates,k) if sum(j<e for a,j,b in z)<=1])
    return [a|b|c for a,b,c in product(*options)]
for sizes in [(3,3,1),(3,2,2)]:
    for removed in (-1,0,1,2):
        p=switch_sets((sizes,removed))
        width,maximal=antichains(p)
        print('drive counts',sizes,'fixed hard site',removed,'width',width,'# maximum families',len(maximal))
        if removed==-1:assert width<8
        elif width>=4:
            assert sizes==(3,2,2) and removed==0 and width==4
            assert len(maximal)==2 and {tuple(sorted(len(z) for z in f)) for f in maximal}=={(1,1,1,1),(2,2,2,2)}
# Map the physical orientation choices to the three independent signs
# (a,c,r). One fixed bit determines neither the target nor its parity.
for i,sign in product(range(3),(-1,1)):
    allowed=[(a,1,-c,-r) for a,c,r in product((-1,1),repeat=3) if (a,c,r)[i]==sign]
    assert len(set(allowed))==4 and Counter(map(prod,allowed))=={1:2,-1:2}
    # Six remaining driven labels, assigned arbitrarily in disjoint pairs.
    # Each orientation can be put at either physical site. Try both orders of
    # excitation and every possible particle pairing (two forward contacts).
    labels=[(0,1),(0,-1),(1,-1),(2,1),(2,-1),(3,1),(3,-1)]
    axis=(0,2,3)[i]
    labels.remove((axis,-sign if i!=1 else sign))
    hist=Counter()
    for assignment in permutations(labels):
        found=set()
        for j,k in combinations(range(3),2):
            a,b=assignment[2*j:2*j+2];c,d=assignment[2*k:2*k+2]
            if len({a[0],b[0],c[0],d[0]})<4:continue
            for eps in product((-1,1),repeat=2):
                w=[0]*4
                for lab,t in zip([a,b,c,d],[eps[0],-eps[0],eps[1],-eps[1]]):
                    w[lab[0]]=lab[1]*t
                found.add(tuple(t*w[1] for t in w))
        assert len(set(map(prod,found)))<=1
        hist[len(set(allowed)&found)]+=1
    assert sum(hist.values())==720 and max(hist)<=2
    print('hard sign',i,sign,'number of possible words in each arrangement',dict(hist))
print('fewer than two bare selectors fail in the stated class')
# When precisely one switch at a time turns on, the two unused levels
# could communicate by hopping. In that case an A+spare state reaches
# A+u for each u on the two other sites by selecting a frame. Check that
# fixed connections to any A+drive state would be fatal in some frame.
def power(t):
    return tuple(t[1]*(i==t[0]) for i in range(4))
def diff(a,b,c,d):
    return tuple((i+j-k-l)%3 for i,j,k,l in zip(power(a),power(b),power(c),power(d)))
traps=0
for fixed in [(0,1),(0,-1),(2,1),(2,-1),(3,1),(3,-1)]:
    labels=[(0,1),(0,-1),(1,-1),(2,1),(2,-1),(3,1),(3,-1)]
    labels.remove(fixed)
    for a,b in permutations(labels,2):
        rest=[t for t in labels if t!=a and t!=b]
        for j,p in product((a,b),rest):
            u=p if a!=j else next(t for t in rest if t!=p)
            assert 0<sum(z!=0 for z in diff(a,u,j,p))<4
            traps+=1
        if len(set(t[0] for t in rest))==4:
            # All orderings of the four non-A drives return the same parity.
            assert len({prod(diff(*word))%3 for word in permutations(rest)})==1
print('one active switch with hopping, forced partial harmonics',traps)
