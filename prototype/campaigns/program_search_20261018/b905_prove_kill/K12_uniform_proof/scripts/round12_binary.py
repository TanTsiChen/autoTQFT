"""Producer-only binary arithmetic for the round-twelve cut refinements."""
import itertools as it

def change(g, x):
    out=0
    for j in range(4):
        if x>>j&1:out^=g[j]
    return out

def parity(x): return x.bit_count() & 1

def span(rows):
    out = {0}
    for r in rows: out |= {x ^ r for x in list(out)}
    return out

def basis(rows):
    p = {}
    for v in rows:
        for i in sorted(p, reverse=True):
            if v >> i & 1: v ^= p[i]
        if v:
            i = v.bit_length() - 1
            for j in p:
                if p[j] >> i & 1: p[j] ^= v
            p[i] = v
    return tuple(p[i] for i in sorted(p, reverse=True))

def dotmap(rows, x): return sum(parity(r & x) << i for i, r in enumerate(rows))

def transpose(rows, n): return tuple(sum((r >> j & 1) << i for i, r in enumerate(rows)) for j in range(n))

def mul(A, B):
    return tuple(__import__('functools').reduce(int.__xor__, (B[j] for j in range(len(B)) if r >> j & 1), 0) for r in A)

def sym(n):
    pairs = list(it.combinations_with_replacement(range(n), 2))
    return [tuple(sum(((v >> pairs.index((min(i,j),max(i,j)))) & 1) << j for j in range(n)) for i in range(n)) for v in range(1 << len(pairs))]

def nullspace(eqs,n):
    piv=basis(eqs)
    return basis(x for x in range(1<<n) if all(not parity(x&r) for r in piv)) if n<16 else nullspace_fast(piv,n)

def nullspace_fast(piv,n):
    ps={v.bit_length()-1:v for v in piv}
    out=[]
    for j in range(n):
        if j in ps: continue
        x=1<<j
        for k,r in sorted(ps.items()):
            if parity(x&r): x^=1<<k
        out.append(x)
    return basis(out)

def norms(n,aa,cc=None):
    out=[]
    for H in sym(n):
        if any(((H[i]>>i)&1)!=parity(H[i]&aa) for i in range(n)):continue
        for b in range(1<<n):
            qs=[((H[i]>>i)&1)+2*((b>>i)&1) for i in range(n)]
            Q=tuple((sum(qs[i]*(x>>i&1) for i in range(n))+2*sum((H[i]>>j&1)*(x>>i&1)*(x>>j&1) for i in range(n) for j in range(i+1,n)))%4 for x in range(1<<n))
            if Q[aa] or (cc is not None and Q[cc]!=2):continue
            out.append((H,Q))
    return out

spaces={basis(s) for d in range(5) for s in it.combinations(range(1,16),d) if len(span(s))==1<<d}
