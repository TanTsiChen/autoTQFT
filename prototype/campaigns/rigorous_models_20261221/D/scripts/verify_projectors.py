"""Verify D17's program and reconstruct its legal tree without the builder."""
import budget
from itertools import product
import json
import check

program = json.load(open('results/projectors.json'))
# Compare the complete digit maps between every pair of synchronization
# points. Keep the mixers as literal common gates. No physical frames from D14.
base = [[k,*a] for k,t,*a in check.cell['path'] if k in ('test','frame','controlled')]
new = []
n = 0
for k,t,*args in program:
    n += k=='gate'
    assert t==n
    if k=='gate':
        c,p,w,B = args
        if isinstance(B,list):
            assert sorted(B)==list(range(4))
            B = tuple(B)
            check.perm_cache[B]=B
        new.append(['controlled',c,p,w,B])
    else:
        assert k in ('frame','test')
        new.append([k,*args])

def token(op):
    if op[0]=='test' or op[-1] in check.mix: return ('literal',*op)
    if op[0]=='frame': return ('frame',*op[1:])
    return ('classical',op[1],op[3])

def canonical(seq):
    while seq:
        op = seq.pop(0)
        tag = token(op)
        if tag[0]=='literal':
            yield tag
            continue
        block = [op]
        if tag[0]=='frame':
            yield tag
            continue
        while seq and token(seq[0])==tag: block.append(seq.pop(0))
        _,c,w = tag
        data = []
        for i,j in product(range(4),repeat=2):
            [(end,value)] = check.apply(block,{c:i,w:j})
            assert end[c]==i and value==check.I
            data.append(end[w])
        yield ('map',c,w,tuple(data))

def normalize(seq):
    # Absorb a leading frame if it cancels the source-zero branch.
    parts = list(canonical(seq))
    out = []
    for tag in parts:
        if tag[0]=='map' and out and out[-1][0]=='frame' and out[-1][1]==tag[2]:
            p = check.perm(out[-1][2])
            if tag[3][:4]==tuple(p):
                out.pop()
                tag = (*tag[:3],tuple(tag[3][4*x+p[y]] for x,y in product(range(4),repeat=2)))
        out.append(tag)
    return out
assert normalize(base)==normalize(new)
print('same maps, mixers and tests; gates',n)

# Reconstruct the legal position tree from the word rules, not from indices.
# Add flags only at a, excluding the two redundant rungs per triple.
edges = [(i,i+1) for i in range(5)]
start = 6
tip = 5
for i in range(1,n+1):
    words = ['UR0','LRa','LRx','LRb','FFa','FFx','FFb','LU0'] if i<n else ['a','x','b']
    edges.append((tip,start))
    for j,a in enumerate(words):
        for k,b in enumerate(words):
            if a[:-1]==b[:-1] and a[-1]=='a' and b[-1] in 'xb':
                edges.append((start+j,start+k))
            if (a,b) in [('UR0','LRa'),('LRa','FFa'),('LRb','LU0')]:
                edges.append((start+j,start+k))
    tip = start+len(words)-1
    start += len(words)
assert sorted(b for _,b in edges)==list(range(1,start))
assert all(a<b for a,b in edges)
print('spanning tree vertices',start,'edges',len(edges))
