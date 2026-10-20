"""Check the universal five-rank E8 spectator argument on all 66 models.

Classification input: Yu Section 8, with the ADL indexing corrections
already audited in K1.  No code or result is written outside K14.
"""
from collections import Counter
from itertools import product
import hashlib
import json
from pathlib import Path
from binary_algebra import rank, span, echelon

ROOT = Path(__file__).resolve().parents[1]


def OR(x,n):
    return int(bool(x & ((1 << n)-1)))


def qprime(x,r,s,epsilon,delta):
    x >>= r
    answer = 0
    for j in range(s):
        answer ^= (x & 1)*((x >> 1) & 1)
        x >>= 2
    if epsilon:
        answer ^= x & 1
        x >>= 1
    for j in range(1+delta):
        a,b = x & 1, (x >> 1) & 1
        answer ^= a ^ b ^ (a*b)
        x >>= 2
    return answer


def hyperbolic(x,m):
    return sum(((x >> (2*j)) & 1)*((x >> (2*j+1)) & 1) for j in range(m)) % 2


def embed(q,d,m):
    """Find and then check an injective isometry of quadratic functions."""
    diag = [q(1 << i) for i in range(d)]
    polar = [[q((1 << i) ^ (1 << j)) ^ diag[i] ^ diag[j] for j in range(i)] for i in range(d)]
    values = [hyperbolic(x,m) for x in range(1 << (2*m))]
    def rec(images,used):
        i = len(images)
        if i == d:
            return images
        for x in range(1,len(values)):
            if x in used or values[x] != diag[i]:
                continue
            if any(values[x ^ y] ^ values[x] ^ values[y] != polar[i][j] for j,y in enumerate(images)):
                continue
            result = rec(images+[x], used | {x ^ y for y in used})
            if result is not None:
                return result
        return None
    images = rec([],{0})
    assert images is not None, (d,m)
    mapped = span(images)
    assert len(set(mapped)) == 1 << d
    assert all(q(x) == values[mapped[x]] for x in range(1 << d))
    return images


models = []
for r in range(3):
    for s in range(4):
        f = lambda x,r=r,s=s: OR(x >> r,s) ^ OR(x >> (r+s),3)
        models.append((f'F_{{{r},{s}}}',r+s+3,f,'or_pair',(r,s)))
    for s in range(3):
        f = lambda x,r=r,s=s: OR(x >> r,s) ^ OR(x >> (r+s),2)
        models.append((f"F'_{{{r},{s}}}",r+s+2,f,'quadratic',()))
for epsilon,delta in ((0,0),(0,1),(1,0)):
    for r in range(3):
        for s in range(3-r):
            d = epsilon+r+2*(delta+s)+2
            q = lambda x,r=r,s=s,e=epsilon,de=delta:qprime(x,r,s,e,de)
            f = lambda x,q=q,d=d:(1 ^ ((x >> d) & 1))*q(x & ((1 << d)-1))
            models.append((f'F_{{{epsilon},{delta},{r},{s}}}',d+1,f,'indexed',(d,)))
            if s:
                models.append((f"F'_{{{epsilon},{delta},{r},{s}}}",d,q,'quadratic',()))
for r in range(4):
    for s in range(3):
        f = lambda x,r=r:((x >> r) & 1)*int(x >> (r+1) == 0)
        models.append((f"F''_{{{r},{s}}}",r+s+1,f,'double_prime',(r,s)))
for r in range(6):
    models.append((f"F'_{r}",r,lambda x:0,'zero',()))
assert len(models) == 66

old_path = ROOT/'results/sources/round5_e8_audit.json'
old = {row['family']:row for row in json.loads(old_path.read_text())['families']}
records = []
for name,n,f,kind,parameters in models:
    assert old[name]['rank'] == n
    assert old[name]['number_2A'] == sum(f(x) for x in range(1 << n))
    if n <= 5:
        records.append(dict(family=name,rank=n,route='ordinary projection rank',cost=n))
        continue
    if kind == 'or_pair' and parameters == (2,3):
        records.append(dict(family=name,rank=n,route='transverse singular graph',cost=5,
            model='zero_2 + OR_3(x) + OR_3(y)',transverse_graph_dimension=3))
        continue
    cuts = []
    m = 4
    if kind == 'or_pair':
        r,s = parameters
        if s == 3:
            cuts = [r+2,r+s+2]
            m = 2+r
        else:
            cuts = [r+s+2]
            if s == 2:
                m = 2+r
    elif kind == 'indexed':
        cuts = [parameters[0]]
    elif kind == 'double_prime':
        cuts = [n-1]
    else:
        assert kind == 'quadratic'
    retained = [i for i in range(n) if i not in cuts]
    def restriction(x,f=f,retained=retained):
        return f(sum(((x >> j) & 1) << i for j,i in enumerate(retained)))
    images = embed(restriction,len(retained),m)
    assert len(cuts)+m <= 5
    records.append(dict(family=name,rank=n,route='quadratic absorption',cost=len(cuts)+m,
        cut_coordinates=cuts,retained_coordinates=retained,
        hyperbolic_pairs=m,isometric_embedding=images))

# Every singular subspace of OR3+OR3 projects to a partial graph of
# an isomorphism.  Check all 512 partial graphs in dimension three.
GL3 = [list(v) for v in product(range(1,8),repeat=3) if rank(v) == 3]
assert len(GL3) == 168
def act(matrix,x):
    answer = 0
    for i,v in enumerate(matrix):
        if x >> i & 1:
            answer ^= v
    return answer
T = next(M for M in GL3 if all(act(M,x) != x for x in range(1,8)))
subspaces = {tuple([0])}
for M in GL3:
    for d in range(4):
        subspaces.add(tuple(sorted(span(M[:d]))))
assert len(subspaces) == 16
graphs = {}
for U in subspaces:
    for L in GL3:
        key = tuple((x,act(L,x)) for x in U)
        if key in graphs:
            continue
        Q = [(x,act(L,act(T,x))) for x in range(8)]
        assert set(Q) & set(key) == {(0,0)}
        assert all(bool(x) == bool(y) for x,y in Q)
        assert rank([x | (y << 3) for x,y in Q]) == 3
        graphs[key] = dict(partial_graph=list(key),extension=L,transverse_graph=Q)
assert len(graphs) == 512

out = dict(status='PASS',classification='Yu Section 8 with ADL Appendix B corrections',
    model_count=len(models),routes=dict(Counter(row['route'] for row in records)),
    largest_spectator_cost=max(row['cost'] for row in records),models=records,
    exceptional_model='F_{2,3}',fixed_point_free_matrix=T,
    partial_graphs_checked=len(graphs),partial_graph_certificates=list(graphs.values()),
    input_audit_sha256=hashlib.sha256(old_path.read_bytes()).hexdigest(),
    input_audit_provenance='Read-only K1/results/e8_audit.json, copied into K14 for reproducibility',
    universal_result='For every actual VOA automorphism group A, r2^0(A x E8_1)=r2^0(A)+5',
    two_spectator_result='r2^0(A x (E8_1^2 semidirect S2))=r2^0(A)+10',
    consequences=[
        dict(VOA='constructed A1,2^16 D8,1 tensor E8',c=40,inner=25,full=25),
        dict(VOA='Schellekens A1,2^16 tensor E8',c=32,inner=20,full=20),
        dict(VOA='Schellekens A1,2^16 tensor E8^2',c=40,inner=25,full=25),
        dict(VOA='Schellekens C4,1^4 tensor E8',c=32,inner=20,full=20),
        dict(VOA='Schellekens C4,1^4 tensor E8^2',c=40,inner=25,full=25)],
    compensated_companion=dict(inner='c32 inner + 5',full='c32 full + 5',
        numerical_full_rank_unresolved=True),
    scope='A product theorem, including all anomaly cancellations; not a theorem for arbitrary diagonal orbifolds')
(ROOT/'results/round5_e8_absorption.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:out[k] for k in ('status','model_count','routes',
    'largest_spectator_cost','partial_graphs_checked')}))
