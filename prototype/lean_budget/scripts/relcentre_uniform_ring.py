"""Exploratory check (NOT machine-checked in Lean) of the 'uniform' fusion ring R(N, k)
that models the relative centre Z_K(C) = Z(K) + M for pointed Z(K) and pure weight b = 1.

Labels: g = (u, v) in Z/N x Z/N  (the invertibles of Z(K), |Z(K)| = N^2),
        Y_m, m in Z/N            (the N pure simples, each with underlying object X),
with H = Z/N x {0} the common stabilizer and
  g * g' = g + g',   g * Y_m = Y_m * g = Y_{m + v},
  Y_m * Y_n = sum_u (u, m + n) + k * sum_p Y_p.

The script (pure Python, floating point for the characters)
* checks the fusion-ring axioms exactly;
* checks that the following r = N^2 + N functions are characters:
  - psi_{a,c}(u,v) = w^(a u + c v), psi(Y) = 0           for a != 0     (f = N^2),
  - psi_{0,c}(u,v) = w^(c v), psi(Y_m) = t w^(c m), t = +-sqrt(N)  for c != 0  (f = 2 N^2),
  - psi(g) = 1, psi(Y_m) = t, t^2 = N + N k t                        (f = N (N + t^2)),
  (w = exp(2 pi i / N));
* for each, tests whether the Ostrik ratio dim / f has the form A + B x with integers
  A, B >= 0, where x = FPdim Y (x^2 = N + N k x).
Expected: the only failing case is c != 0 with k odd (ratio 1 + (k/2) x).
"""
import cmath, itertools, math

def run(N, k):
    G = [(u, v) for u in range(N) for v in range(N)]
    labels = [('g', g) for g in G] + [('Y', m) for m in range(N)]
    idx = {l: i for i, l in enumerate(labels)}
    r = len(labels)
    T = {}
    def add(i, j, l, c):
        T[(i, j, l)] = T.get((i, j, l), 0) + c
    for a in labels:
        for b in labels:
            i, j = idx[a], idx[b]
            if a[0] == 'g' and b[0] == 'g':
                add(i, j, idx[('g', ((a[1][0]+b[1][0]) % N, (a[1][1]+b[1][1]) % N))], 1)
            elif a[0] == 'g':
                add(i, j, idx[('Y', (b[1] + a[1][1]) % N)], 1)
            elif b[0] == 'g':
                add(i, j, idx[('Y', (a[1] + b[1][1]) % N)], 1)
            else:
                for u in range(N):
                    add(i, j, idx[('g', (u, (a[1]+b[1]) % N))], 1)
                for q in range(N):
                    add(i, j, idx[('Y', q)], k)
    prod = [[{} for _ in range(r)] for _ in range(r)]
    for (i, j, l), c in T.items():
        prod[i][j][l] = c
    Nf = lambda i, j, l: prod[i][j].get(l, 0)
    dual = {}
    for l in labels:
        dual[idx[l]] = idx[('g', ((-l[1][0]) % N, (-l[1][1]) % N))] if l[0] == 'g' else idx[('Y', (-l[1]) % N)]
    unit = idx[('g', (0, 0))]
    R = range(r)
    assert all(Nf(unit, a, b) == (a == b) for a in R for b in R)
    assert all(Nf(a, b, unit) == (b == dual[a]) for a in R for b in R)
    for a, b, c in itertools.product(R, repeat=3):
        assert Nf(a, b, c) == Nf(dual[a], c, b) == Nf(c, dual[b], a)
    def mulv(vec, c, left):
        out = {}
        for e, m in vec.items():
            for l, n in (prod[e][c] if left else prod[c][e]).items():
                out[l] = out.get(l, 0) + m * n
        return out
    for a, b, c in itertools.product(R, repeat=3):
        lhs = mulv(prod[a][b], c, True)        # (a b) c
        rhs = mulv(prod[b][c], a, False)       # a (b c)
        assert {l: v for l, v in lhs.items() if v} == {l: v for l, v in rhs.items() if v}
    x = (N*k + math.sqrt((N*k)**2 + 4*N)) / 2
    dims = [1.0]*(N*N) + [x]*N
    D = sum(d*d for d in dims)
    w = cmath.exp(2j*cmath.pi/N)
    chars = []
    for a_ in range(1, N):
        for c in range(N):
            chars.append(('vanish', [w**(a_*u + c*v) for (u, v) in G] + [0]*N))
    for c in range(1, N):
        for t in (math.sqrt(N), -math.sqrt(N)):
            chars.append((f'c={c}', [w**(c*v) for (u, v) in G] + [t*w**(c*m) for m in range(N)]))
    for t in (x, N*k - x):
        chars.append(('dim/conj', [1]*(N*N) + [t]*N))
    assert len(chars) == r
    ok_all = True
    for name, psi in chars:
        for i in R:
            for j in R:
                lhs = psi[i]*psi[j]
                rhs = sum(c*psi[l] for l, c in prod[i][j].items())
                assert abs(lhs - rhs) < 1e-7, (name, i, j)
        f = sum(psi[i]*psi[dual[i]] for i in R)
        ratio = D / f
        good = abs(ratio.imag) < 1e-7 and any(
            abs((ratio.real - B*x) - round(ratio.real - B*x)) < 1e-6 and round(ratio.real - B*x) >= 0
            for B in range(0, 2*k + 2))
        if not good:
            ok_all = False
            print(f'  N={N} k={k} {name}: f={f.real:.3f}, dim/f={ratio.real:.4f} is not A+Bx')
    print(f'N={N} k={k}: rank {r}: fusion axioms OK, {r} characters OK; '
          f'all Ostrik ratios of the form A+Bx with A,B>=0: {ok_all}')

for (N, k) in [(4, 2), (4, 3), (4, 4), (9, 2)]:
    run(N, k)
