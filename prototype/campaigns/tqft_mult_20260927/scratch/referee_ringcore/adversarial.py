# Referee adversarial checks (independent code).
import itertools
import sympy as sp
x = sp.Symbol('x')


def check_axioms(N, du):
    r = len(du)
    R = range(r)
    for a in R:
        assert du[du[a]] == a
        for b in R:
            assert N[0][a][b] == (a == b) and N[a][0][b] == (a == b)
            assert N[a][b][0] == (b == du[a])
            for c in R:
                assert N[a][b][c] == N[du[a]][c][b] == N[c][du[b]][a]
    for a in R:
        for b in R:
            for c in R:
                for e in R:
                    assert sum(N[a][b][f] * N[f][c][e] for f in R) == sum(N[b][c][f] * N[a][f][e] for f in R)


def lam_max_sign(Mat, t):
    p = sp.Poly(sp.sqf_part(Mat.charpoly(x).as_expr()), x)
    t = sp.Rational(t)
    if p.eval(t) == 0:
        return 1 if p.count_roots(t, None) - 1 > 0 else 0
    return 1 if p.count_roots(t, None) > 0 else -1


def bi_sign(N):
    r = len(N)
    M = max(N[a][b][c] for a in range(r) for b in range(r) for c in range(r))
    L = [sp.Matrix(r, r, lambda c, b: N[a][b][c]) for a in range(r)]
    C = sp.zeros(r, r)
    for a in range(r):
        C += L[a] * L[a].T
    return M, lam_max_sign(C, r - 2 + M * M + M)


def group_ring(elems, mul, inv):
    n = len(elems)
    N = [[[0] * n for _ in range(n)] for _ in range(n)]
    for a in range(n):
        for b in range(n):
            N[a][b][mul[a][b]] = 1
    return N, inv


def RKM(NK, duK, dK, M):
    k = len(duK)
    r = k + 1
    X = k
    N = [[[0] * r for _ in range(r)] for _ in range(r)]
    for a in range(k):
        for b in range(k):
            for c in range(k):
                N[a][b][c] = NK[a][b][c]
    for c in range(k):
        N[X][c][X] = dK[c]; N[c][X][X] = dK[c]; N[X][X][c] = dK[c]
    N[X][X][X] = M
    return N, list(duK) + [X]


# groups
def cyclic(n):
    mul = [[(a + b) % n for b in range(n)] for a in range(n)]
    inv = [(-a) % n for a in range(n)]
    return group_ring(range(n), mul, inv)


def s3():
    perms = list(itertools.permutations(range(3)))
    perms.sort(key=lambda p: p != (0, 1, 2))  # identity first
    idx = {p: i for i, p in enumerate(perms)}
    mul = [[idx[tuple(p[q[i]] for i in range(3))] for q in perms] for p in perms]
    inv = [idx[tuple(sorted(range(3), key=lambda i: p[i]))] for p in perms]
    return group_ring(perms, mul, inv)


# Rep(S3): 1, sgn, V: V^2 = 1 + sgn + V
def rep_s3():
    N = [[[0] * 3 for _ in range(3)] for _ in range(3)]
    t = {(0, 0): {0: 1}, (0, 1): {1: 1}, (0, 2): {2: 1}, (1, 0): {1: 1}, (1, 1): {0: 1}, (1, 2): {2: 1},
         (2, 0): {2: 1}, (2, 1): {2: 1}, (2, 2): {0: 1, 1: 1, 2: 1}}
    for (a, b), dct in t.items():
        for c, v in dct.items():
            N[a][b][c] = v
    return N, [0, 1, 2], [1, 1, 2]


def tensor(N1, du1, N2, du2):
    r1, r2 = len(du1), len(du2)
    r = r1 * r2
    N = [[[0] * r for _ in range(r)] for _ in range(r)]
    for a1, a2, b1, b2, c1, c2 in itertools.product(range(r1), range(r2), range(r1), range(r2), range(r1), range(r2)):
        N[a1 * r2 + a2][b1 * r2 + b2][c1 * r2 + c2] = N1[a1][b1][c1] * N2[a2][b2][c2]
    du = [du1[a1] * r2 + du2[a2] for a1 in range(r1) for a2 in range(r2)]
    return N, du


if __name__ == '__main__':
    # 1) thresholds for R(K,M) including noncommutative K = Z[S3]
    cases = []
    NK, duK = cyclic(1); cases.append(('1', NK, duK, [1]))
    NK, duK = cyclic(2); cases.append(('Z2', NK, duK, [1, 1]))
    NK, duK = cyclic(3); cases.append(('Z3', NK, duK, [1] * 3))
    NK, duK = cyclic(4); cases.append(('Z4', NK, duK, [1] * 4))
    NK, duK = s3(); cases.append(('Z[S3] (noncomm)', NK, duK, [1] * 6))
    NK, duK, dK = rep_s3(); cases.append(('Rep S3', NK, duK, dK))
    for name, NK, duK, dK in cases:
        kappa = sum(d * d for d in dK); k = len(dK)
        th = 3 * kappa - k + 1
        out = []
        for M in [th - 1, th]:
            N, du = RKM(NK, duK, dK, M)
            check_axioms(N, du)
            Mg, s = bi_sign(N)
            out.append((M, Mg, s))
        print(f'R({name},M): kappa={kappa} k={k} threshold {th}: (M, global M, BI sign) =', out)

    # 2) products of a violator with other rings: must satisfy BI (two non-integral elements or no absorbing X)
    Nf, duf = RKM(*cyclic(1), [1], 5)          # R(1,5) violator
    Nz2, duz2 = cyclic(2)
    for name, (N, du) in [('R(1,5) x Z2', tensor(Nf, duf, Nz2, duz2)),
                          ('R(1,5) x R(1,5)', tensor(Nf, duf, Nf, duf)),
                          ('R(1,5) x R(1,1)', tensor(Nf, duf, *RKM(*cyclic(1), [1], 1))),
                          ('R(Z2,9) x Z3', tensor(*RKM(*cyclic(2), [1, 1], 9), *cyclic(3)))]:
        check_axioms(N, du)
        print(name, 'global M, BI sign:', bi_sign(N))

    # 3) CN: operator polynomial vs BI at k = 0 (m = 0, TY rings)
    k, n, m = sp.symbols('k n m', integer=True, nonnegative=True)
    poly_ok = lambda kk, nn: 4 * kk**2 * nn**3 * (kk - 2) <= 8 * kk * nn**2 + 8 * kk * nn - 4 * nn**2 - 8 * nn - 4
    for nn in [1, 2, 3, 4]:
        N, du = RKM(*cyclic(nn), [1] * nn, 0)
        check_axioms(N, du)
        print(f'near-group Z{nn}+0: operator polynomial holds? {poly_ok(0, nn)}; BI sign {bi_sign(N)}')
    # identity check
    lhs = sp.expand((m**2 + 2*m - 2*n - 2)**2 - m**2*(m**2 + 4*n)).subs(m, k*n)
    rhs = sp.expand(4*k**2*n**3*(k - 2) - (8*k*n**2 + 8*k*n - 4*n**2 - 8*n - 4))
    print('squared-form identity holds:', sp.expand(lhs - rhs) == 0)
    # (k,n) with k>=1 where m^2+2m-2n-2 < 0
    print('k>=1 pairs with m^2+2m-2n-2<0 (n<=50,k<=5):',
          [(kk, nn) for kk in range(1, 6) for nn in range(1, 51) if (kk*nn)**2 + 2*kk*nn - 2*nn - 2 < 0])

    # 4) L2/TG edge case X = x_0
    print('L2 edge: trivial ring Z, X = x_0 = X*, N_XX^X = 1, d_X = 1; L2 claims d_X > m = 1 -> false')
