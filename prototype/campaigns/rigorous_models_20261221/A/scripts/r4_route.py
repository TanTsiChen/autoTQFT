"""Synthesize exact legal recouplings by a meet in the middle around one conditional F.
Track permutations of four target levels, quotienting by frames on the all-one path."""
import measure
if __name__=='__main__':measure.begin()
from itertools import product,permutations
P=[p for p in permutations(range(4)) if all(p[p[i]]==i for i in range(4)) and p!=tuple(range(4))]
cases=[]
for a,b,c,z in product(range(2),repeat=4):
    for x in range(2):
        if a+b+x!=1 and c+z+x!=1 and (a,b,c,z)!=(1,1,1,1):
            y=x^int(a+c==b+z==1)
            assert b+c+y!=1 and a+y+z!=1
            cases.append(((a,b,c,z),x,y))
assert len(cases)==11
def levels(which,ctrls,limit):
    level={tuple(r[which] for r in cases):()}
    seen=set(level)
    yield level
    for n in range(limit):
        dest={}
        for v,path in level.items():
            for j,cond in enumerate(ctrls):
                for i,p in enumerate(P):
                    w=tuple(p[s] if c else s for s,c in zip(v,cond))
                    if w not in seen:
                        seen.add(w)
                        dest[w]=path+((j,i),)
        yield dest
        level=dest

def search(groups,length):
    # A control is an arbitrary truth table on a packed group, zero for the all-one case
    fun=[]
    for g in groups:
        for bits in range(1,1<<(2**len(g)-1)):
            fun.append((g,bits))
    cs=[tuple(bool(bits>>sum((a[i]<<h) for h,i in enumerate(g))&1) for a,_,_ in cases) for g,bits in fun]
    # F is applied on the all-one orbit of one group
    mask=[tuple(all(a[i] for i in g) for a,_,_ in cases) for g in groups]
    left={};right={}
    best=length+1
    for n,(X,Y) in enumerate(zip(levels(1,cs,length-1),levels(2,cs,length-1))):
        print(n,len(X),len(Y),flush=True)
        left.update(X);right.update(Y)
        for Z,R,rev in ((X,right,False),(Y,left,True)):
            for v,path in Z.items():
                if v not in R or len(R[v])+n+1>=best:continue
                for k,m in enumerate(mask):
                    if all(h>1 or not c for h,c in zip(v,m)):
                        best=n+len(R[v])+1
                        l,r=(R[v],path) if rev else (path,R[v])
                        def pretty(d):return [(fun[j],P[i]) for j,i in d]
                        print('hit',best,pretty(l),groups[k],pretty(reversed(r)),v,flush=True)
                        break
        if n>=min(length-1,3 if len(groups)>2 else 2) or best<=n+2:break
    return best
if __name__=='__main__':
    print('cases',cases)
    print('single controls')
    print('best',search([(0,),(1,),(2,),(3,)],7))
    for i,j in [(0,1),(0,2),(0,3),(1,2)]:
        g=[(i,j)]+[(k,) for k in range(4) if k not in (i,j)]
        print('one pair',g)
        print('best',search(g,6))
    for j in range(1,4):
        g=[(0,j),tuple(k for k in range(1,4) if k!=j)]
        print('two pairs',g)
        print('best',search(g,4))
