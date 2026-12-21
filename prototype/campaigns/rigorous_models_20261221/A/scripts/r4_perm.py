"""Search exact single-leg permutation routings of the strict pair fork.
Prune before the F reflection by the pairs of spectator rows."""
import measure
if __name__=='__main__': measure.begin()
from itertools import product, permutations
from r4_route import cases
id4=(0,1,2,3)
perm=[p for p in permutations(range(4)) if p!=id4]
def inverse(p):return tuple(p.index(i) for i in range(4))
def legal_first(j,legs):
    return tuple(a[j]==0 for a,x,y in legs)
# F fires on 1 for leg k. Each other leg must be tested on each side, since on
# that single zero input with all remaining legs one the central level is 1.
def levels(which,k,L=4,allowed=perm):
    keys={tuple(c[which] for c in cases):()}
    masks=[legal_first(j,cases) for j in range(4)]
    for l in range(L):
        dest={}
        for v,path in keys.items():
            for j in range(4):
                if path and path[-1][0]==j:continue
                if len({a for a,p in path}|{j,k})+(L-l-1)<4: continue
                for p in allowed:
                    w=tuple(p[z] if t else z for z,t in zip(v,masks[j]))
                    if l==L-1 and any(z<2 and a[k] for z,(a,x,y) in zip(w,cases)):continue
                    if w not in dest:dest[w]=path+((j,p),)
        keys=dest
    return keys
def go():
    # No de-duplication of partial lists in the lower bound.
    def scan(k,side):
        out=set()
        def extend(row,left):
            if not left:
                if all(v>=2 or not a[k] for v,(a,x,y) in zip(row,cases)):out.add(row)
            else:
                for j in left:
                    flag=legal_first(j,cases)
                    for p in perm:
                        extend(tuple(p[x] if b else x for x,b in zip(row,flag)),left-{j})
        extend(tuple(c[side] for c in cases),set(range(4))-{k})
        return out
    for k in range(4):
        L=scan(k,1)
        R=scan(k,2)
        assert len(L)==len(R)==112 and not L&R
        print('F leg',k,'two lists of 112 spectator rows, disjoint')
    # An eight-operation witness. Only existence is inferred from this search.
    L=levels(1,0,3)
    R=levels(2,0,4)
    v=min(L.keys() & R.keys())
    back=tuple((j,inverse(p)) for j,p in R[v][::-1])
    print('8-step witness',L[v],'F on leg 0',back)
    for a,x,y in cases:
        for j,p in L[v]:
            if not a[j]:x=p[x]
        assert x>=2 or not a[0]
        for j,p in back:
            if not a[j]:x=p[x]
        assert x==y
    print('11 scalar cases and the untouched all-one F sector passed')
if __name__=='__main__':go()
