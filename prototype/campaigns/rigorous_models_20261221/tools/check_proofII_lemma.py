"""Stress test of FLAGSHIP_A23 §4 Proof II step 2: for a hard-core gas of 'choices' x with
activities z_x and conflict graph G, the operator D_* = sum_x d_x with
d_x = sum_{S independent, x notin S, S+x independent} (|S+x> - sqrt(z_x)|S>)(...)^dag
satisfies D_*^2 >= (1-delta) D_*, delta = max_x sum_{y in closed nbhd(x)} z_y.
Equivalently every nonzero eigenvalue of D_* is >= 1-delta.  Small random graphs, eigvalsh.
This tests a general lemma on toy instances; it is not evidence about the model's gap."""
import itertools, random
import numpy as np

def indep_sets(n, adj):
    out = []
    for mask in range(1 << n):
        ok = all(not (mask >> i & 1 and mask >> j & 1) for i in range(n) for j in adj[i] if j > i)
        if ok: out.append(mask)
    return out

def test(n, adj, z):
    sets = indep_sets(n, adj); idx = {s: k for k, s in enumerate(sets)}
    Dm = np.zeros((len(sets), len(sets)))
    for x in range(n):
        for S in sets:
            if S >> x & 1: continue
            T = S | (1 << x)
            if T not in idx: continue
            v = np.zeros(len(sets)); v[idx[T]] = 1; v[idx[S]] = -np.sqrt(z[x])
            Dm += np.outer(v, v)
    ev = np.linalg.eigvalsh(Dm)
    nz = ev[ev > 1e-10]
    delta = max(z[x] + sum(z[y] for y in adj[x]) for x in range(n))
    return nz.min(), 1 - delta, int((ev <= 1e-10).sum())

random.seed(1); worst = 1e9; ntest = 0
for trial in range(400):
    n = random.randint(3, 10)
    adj = [set() for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            if random.random() < 0.4: adj[i].add(j); adj[j].add(i)
    z = [random.random() for _ in range(n)]
    delta = max(z[x] + sum(z[y] for y in adj[x]) for x in range(n))
    if delta >= 1:
        s = 0.99 / delta; z = [s * v for v in z]
    g, bound, zeros = test(n, adj, z)
    assert zeros == 1
    worst = min(worst, g - bound); ntest += 1
# a model-like instance: 3 cells pairwise conflicting at stem labels, 6 positions each, weights of A23
w2 = [1/9, 1/81, 1/729, 1/6561, 1/6561, 1/6561]
n = 18; adj = [set() for _ in range(n)]
for c in range(3):
    for p in range(6):
        for q in range(6):
            if p != q: adj[6*c+p].add(6*c+q)
for c1, c2 in itertools.combinations(range(3), 2):
    for p in range(6):
        for q in range(6):
            if p >= 1 and q >= 1: adj[6*c1+p].add(6*c2+q); adj[6*c2+q].add(6*c1+p)
z = [w2[p] for c in range(3) for p in range(6)]
g, bound, zeros = test(n, adj, z)
print(f"{ntest} random graphs: min over tests of (gap - (1-delta)) = {worst:.3e} (>= 0 means lemma holds)")
print(f"model-like 3-cell instance: smallest nonzero eig {g:.6f} vs 1-delta {bound:.6f}; zero modes {zeros}")
