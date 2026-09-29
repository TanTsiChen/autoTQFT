"""Rank-one extensions K u {X} with X X = M X + reg(K), K X = X K scalar: build the fusion ring
for K = Rep(S3) (and K = Z2, Z3 pointed controls), check associativity in integers and
compute the exact budget slack  (k - rK) + s(k, M)."""
import numpy as np, sympy as sp, itertools

def ring_from(Kmult, Kdims, M):
    # Kmult[a][b][c] fusion of K (basis 0..q-1, 0 = unit, self-dual assumed), X = index q
    q = len(Kdims); r = q + 1; X = q
    N = np.zeros((r, r, r), dtype=np.int64)
    N[:q, :q, :q] = np.array(Kmult)
    for Z in range(q):
        N[Z, X, X] = Kdims[Z]; N[X, Z, X] = Kdims[Z]; N[X, X, Z] = Kdims[Z]
    N[X, X, X] = M
    return N

def assoc(N):
    return np.array_equal(np.einsum('abe,ecf->abcf', N, N), np.einsum('bce,aef->abcf', N, N))

def frob(N):
    r = N.shape[0]
    # all self-dual here: N_ab^c = N_ac^b = N_cb^a
    return all(N[a, b, c] == N[a, c, b] == N[c, b, a] for a in range(r) for b in range(r) for c in range(r))

# Rep(S3): 0 = triv, 1 = sign, 2 = std (dim 2)
S3 = np.zeros((3, 3, 3), dtype=np.int64)
S3[0, 0, 0] = 1; S3[0, 1, 1] = S3[1, 0, 1] = 1; S3[0, 2, 2] = S3[2, 0, 2] = 1
S3[1, 1, 0] = 1; S3[1, 2, 2] = S3[2, 1, 2] = 1
S3[2, 2, 0] = S3[2, 2, 1] = S3[2, 2, 2] = 1
k, rK = 6, 3
print('K = Rep(S3): k=6, rK=3')
for M in range(10, 21):
    N = ring_from(S3, [1, 1, 2], M)
    d = (M + sp.sqrt(M*M + 4*k)) / 2
    slack = sp.expand((k - rK) + k + 1 + M*d - M*M - M)
    x = sp.Symbol('x')
    mp = sp.minimal_polynomial(slack, x)
    val = sp.N(slack, 30)
    # exact sign: slack = a + b sqrt(c); decide by squares
    a = slack.as_coeff_Add()[0]; bsq = slack - a
    sgn = 1 if (a >= 0 and bsq >= 0) else (-1 if (a <= 0 and bsq <= 0) else (1 if (bsq**2 - a**2 > 0) == (bsq > 0) else -1))
    print(M, 'assoc', assoc(N), 'frob', frob(N), 'slack', slack, 'sign', sgn, 'approx', val,
          '| RE bound M<=2k:', M <= 2*k)
