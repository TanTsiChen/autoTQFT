# Build generalized near-group rings R(K,M) for several integral fusion rings K and check:
# axioms, exact budget sign, and the threshold  violation <=> M >= 3 kappa - k + 1.
import sys, itertools
sys.path.insert(0, '$AUTOTQFT_WORK/multiplicity-budget/scratch')
from fring import FusionRing, budget_sign, rkm_form, dim_ge

def group_ring(elems, mul, inv):
    names = list(elems)
    idx = {g: i for i, g in enumerate(names)}
    r = len(names)
    N = [[[0]*r for _ in range(r)] for _ in range(r)]
    for a in names:
        for b in names:
            N[idx[a]][idx[b]][idx[mul(a, b)]] = 1
    return N, [idx[inv(g)] for g in names], [1]*r

def cyclic(n):
    return group_ring(range(n), lambda a, b: (a+b) % n, lambda a: (-a) % n)

def klein():
    el = [(0,0),(1,0),(0,1),(1,1)]
    return group_ring(el, lambda a, b: ((a[0]+b[0])%2, (a[1]+b[1])%2), lambda a: a)

def s3_group():
    el = list(itertools.permutations(range(3)))
    el.sort(key=lambda p: p != (0,1,2))
    mul = lambda p, q: tuple(p[q[i]] for i in range(3))
    inv = lambda p: tuple(sorted(range(3), key=lambda i: p[i]))
    return group_ring(el, mul, inv)

def table_ring(r, prods, dual, dims):
    N = [[[0]*r for _ in range(r)] for _ in range(r)]
    for a in range(r):
        N[0][a][a] = 1; N[a][0][a] = 1
    for (a, b), pr in prods.items():
        for c, m in pr.items():
            N[a][b][c] = m
    return N, dual, dims

def rep_s3():   # 0=1, 1=sign, 2=V
    p = {(1,1):{0:1}, (1,2):{2:1}, (2,1):{2:1}, (2,2):{0:1,1:1,2:1}}
    return table_ring(3, p, [0,1,2], [1,1,2])

def rep_d4():   # 0..3 one-dim (Klein), 4 = V
    p = {}
    for a in range(1,4):
        for b in range(1,4):
            p[(a,b)] = {a ^ b: 1}
        p[(a,4)] = {4:1}; p[(4,a)] = {4:1}
    p[(4,4)] = {0:1,1:1,2:1,3:1}
    return table_ring(5, p, [0,1,2,3,4], [1,1,1,1,2])

def rep_a4():   # 0,1,2 = Z3 (1 x w x w^2), 3 = W
    p = {}
    for a in range(1,3):
        for b in range(1,3):
            p[(a,b)] = {(a+b) % 3: 1}
        p[(a,3)] = {3:1}; p[(3,a)] = {3:1}
    p[(3,3)] = {0:1,1:1,2:1,3:2}
    return table_ring(4, p, [0,2,1,3], [1,1,1,3])

def rkm(K, M):
    NK, dK, dims = K
    k = len(dK); r = k + 1; X = k
    N = [[[0]*r for _ in range(r)] for _ in range(r)]
    for a in range(k):
        for b in range(k):
            for c in range(k):
                N[a][b][c] = NK[a][b][c]
    for c in range(k):
        N[X][c][X] = dims[c]; N[c][X][X] = dims[c]; N[X][X][c] = dims[c]
    N[X][X][X] = M
    return FusionRing(N, list(dK) + [X])

Ks = {'trivial': ([[[1]]], [0], [1]), 'Z2': cyclic(2), 'Z3': cyclic(3), 'Z4': cyclic(4),
      'Z2xZ2': klein(), 'S3(group ring)': s3_group(), 'Rep(S3)': rep_s3(),
      'Rep(D4)': rep_d4(), 'Rep(A4)': rep_a4(), 'Z5': cyclic(5)}
bad = 0; total = 0
for name, K in Ks.items():
    FusionRing(*K[:2]).check_axioms()
    kappa = sum(v*v for v in K[2]); k = len(K[1])
    thr = 3*kappa - k + 1
    top = thr + 2
    Ms = sorted(set(list(range(0, 6)) + list(range(max(0, thr-3), top+1))))
    signs = {}
    for M in Ms:
        R = rkm(K, M); R.check_axioms(); total += 1
        sgn = budget_sign(R)
        form = rkm_form(R)
        pred = (form is not None and form[3] >= 3*form[1] - form[2] + 1)
        if (sgn < 0) != pred or (sgn < 0) != (M >= thr):
            bad += 1; print('MISMATCH', name, M, sgn, form)
        signs[M] = sgn
    print(f'{name:16s} kappa={kappa:3d} k={k} threshold 3kappa-k+1={thr:3d}  signs:',
          ' '.join(f'{M}:{"+" if s>0 else ("0" if s==0 else "-")}' for M, s in signs.items()))
print('rings checked', total, 'mismatches', bad)
