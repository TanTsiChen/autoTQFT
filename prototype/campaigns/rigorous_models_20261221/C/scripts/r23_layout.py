"""Physical counts and local frame support on compatible periodic squares."""
import budget
from collections import Counter
from itertools import product,combinations
from pathlib import Path
import json

raw=json.loads(Path('results/r23/cell.json').read_text())
assert sorted(raw['atoms'].values())==[3,3,4,4,4,4]
# The alternative axes have no diagonal trit exchange. Track phase in thirds.
def do(word,j):
    phase=0
    for t in reversed(word):
        if t=='L': j=-j%3
        if t=='X': j=(j+1)%3
        if t=='Z': phase=(phase+j+2)%3;j=(j+1)%3
    return j,phase
for j in range(3):
    assert do('ZX',j)==(do('XZ',j)[0],(do('XZ',j)[1]+1)%3)
    for op in ['Z','X']:
        assert do(op*3,j)==(j,0)
        assert do('L'+op+'L',j)==do(op*2,j)
print('off-diagonal Weyl axes, cubic order and inversion passed')
# Coordinates in half steps. Check the center graph, data conflicts, degree,
# and both end-point actions of the sign at every corner, including the seam.
for w,h in [(6,6),(6,8),(8,10)]:
    coords=list(product(range(w),range(h)))
    centers=[(j,x,y) for j in 'WG' for x,y in coords]
    def vector(x,y,dx,dy):return ((x+dx)%w,(y+dy)%h)
    def pos(p):
        j,x,y=p
        return (2*x+int(j=='W'),2*y+int(j=='W'))
    def dist2(p,q):
        return sum(min(abs(s-t),L-abs(s-t))**2 for s,t,L in zip(pos(p),pos(q),(2*w,2*h)))
    def data_ops(p):
        t,x,y=p
        if t=='W':
            corners=[vector(x,y,a,b) for a,b in ((0,0),(1,0),(1,1),(0,1))]
            return (dict(zip(corners,raw['axis_order'])),{(corners[0],0),(corners[0],1),(corners[1],1)})
        return ({(x,y):'L'},{((x,y),0),((x,y),1),(vector(x,y,-1,0),0),(vector(x,y,0,-1),1)})
    footprint={p:data_ops(p) for p in centers}
    for gg in [True,False]:
        nb={p:{p} for p in centers}
        bonds=Counter()
        for i,j in combinations(centers,2):
            if 25*dist2(i,j)<=144 and (gg or 'W' in (i[0],j[0])):
                nb[i].add(j);nb[j].add(i)
                bonds[''.join(sorted([i[0],j[0]]))]+=1
            else:
                (a,b),(c,d)=footprint[i],footprint[j]
                assert all(a[u]==c[u] for u in a.keys()&c.keys())
                if i[0]!=j[0]:assert not b&d
        n=w*h
        assert bonds==Counter({'WW':2*n,'GW':4*n,'GG':int(gg)*2*n})
        for i in centers:
            assert sum(3 if j[0]=='W' else 1 for j in nb[i]-{i})==(16 if gg or i[0]=='W' else 12)
            if i[0]=='W':
                k=('W',i[1],(i[2]+1)%h)
                assert Counter(j[0] for j in nb[i]|nb[k])==Counter({'W':8,'G':6})
    print((w,h),'frame locality, blockers, vacuum events passed with/without GG')
