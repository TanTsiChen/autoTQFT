"""Check the full guarded equality by exact two-sided contractions.

For each exterior batch conjugate the loop by the four changes of basis
in succession. Remove delta wires only after verifying the whole local
tensor including off-diagonals. Also take a trace before any recoupling.
"""
import budget
from collections import Counter,defaultdict
from functools import lru_cache
from itertools import product
from identity import L, N, F, D, I, O, dual, mul, add, total, out, gauge

vol = total(mul(x,x) for x in D)
counter = Counter()

@lru_cache(None)
def merge(b,c):
    # Indices h,z,H,Z remain free, f,Fp are the old and new merged legs.
    for h,H,z,Z in product(L,repeat=4):
        def legs(a,u):
            return {f:[(x,F[a,b,c,u,x,f]) for x in out[a,b] if u in out[x,c]]
                    for f in out[b,c] if u in out[a,f]}
        left,right = legs(h,z),legs(H,Z)
        if not left or not right: continue
        for s in L:
            if H not in out[s,h] or Z not in out[s,z]: continue
            for f,fp in product(left,right):
                actual = total(mul(mul(u,v),mul(F.get((s,h,b,X,H,x),O),
                                                  F.get((s,x,c,Z,X,z),O)))
                               for x,u in left[f] for X,v in right[fp])
                want = F[s,h,f,Z,H,z] if f==fp else O
                assert actual==want,(s,h,b,c,z,H,Z,f,fp)
                counter['two-sided entries'] += 1
    return out[b,c]

@lru_cache(None)
def close(b,c):
    basis = [(h,x) for h in L for x in out[h,b] if h in out[x,c]]
    for (h,x),(H,X) in product(basis,repeat=2):
        # This is the raw two-corner insertion, not a tadpole.
        actual = total(mul(D[s],mul(F.get((s,h,b,X,H,x),O),
                                    F.get((s,x,c,H,X,h),O))) for s in L)
        amp = lambda a,u: mul(D[a],F.get((a,b,c,a,u,0),O))
        assert actual==mul(amp(h,x),amp(H,X)), (b,c,h,x,H,X)
        counter['digon entries'] += 1
    return len(basis)

def normalize(a):
    t = [0]
    for x in a[:-1]:
        t.append(((x+t[-1])*(1 if x<3 else -1))%3)
    return tuple(gauge(x,u,v) for x,u,v in zip(a,t,t[1:]+[0]))

def transfer(a):
    # Original legal dimension and unnormalized loop trace by closing
    # the six unmodified one-vertex transfer matrices.
    dim = 0
    trace = O
    for start in L:
        row = {start:1}
        for c in a:
            nxt = Counter()
            for x,n in row.items():
                for y in out[x,c]: nxt[y]+=n
            row = nxt
        dim += row[start]
        for s in L:
            if start not in out[s,start]: continue
            v = {start:I}
            for c in a:
                nxt = defaultdict(lambda:O)
                for x,w in v.items():
                    for y in out[x,c]:
                        k = (s,x,c,y,x,y)
                        if k in F: nxt[y] = add(nxt[y],mul(w,F[k]))
                v = nxt
            trace = add(trace,mul(D[s],v[start]))
    return dim,trace

def verify():
    batches = Counter(normalize(a) for a in product(L,repeat=6))
    assert len(batches)==192 and set(batches.values())=={243}
    hist = Counter()
    for a,n in batches.items():
        branches = Counter([a[0]])
        for c in a[1:5]:
            nxt = Counter()
            for b,m in branches.items():
                for f in merge(b,c): nxt[f] += m
            branches = nxt
        expected = sum(close(b,a[5])*m for b,m in branches.items())
        rank = branches[dual[a[5]]]
        dim,tr = transfer(a)
        assert dim==expected and tr==total(vol for _ in range(rank)),(a,rank,dim)
        hist[rank] += n
        counter['oriented words'] += n
        counter['columns'] += n*dim
        counter['matrix entries covered'] += n*dim*dim
    print('exterior batches',len(batches),'multiplicity',set(batches.values()))
    print('distinct merges',merge.cache_info(),'closures',close.cache_info())
    print(dict(counter))
    print('rank : exterior words',sorted(hist.items()))

if __name__=='__main__': verify()
