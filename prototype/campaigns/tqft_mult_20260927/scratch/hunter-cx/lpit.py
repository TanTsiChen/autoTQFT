"""Local pseudo-unitary induction test (LPIT) for near-integral rings R(S, kappa) with
S = K(Rep G) (commutative, integral) and kappa = kN irrational (kappa > 0 multiple of N,
or kappa = 0 with sqrt(4N) irrational... we treat the irrational case only).

Theory (all for a pseudo-unitary spherical categorification C; every near-integral fusion
category is Galois conjugate to a pseudo-unitary one [Dong-Schopieray 2407.15955 Lemma 4.1],
and Galois conjugation preserves the Grothendieck ring, so an exclusion here excludes every
categorification):
 * Ostrik 1309.4822 Thm 2.13: I(1) = sum_E A_E over irreps E of K(C) (commutative), with
   dim A_E = dim(C)/f_E and [F(A_E):1] = 1.
 * characters of R(S,kappa): chi_+ (FP), chi_- (rho -> d_-), phi (non-FP chars of S, rho -> 0).
   f_phi = |C_G(c)| (class c), f_+ = FPdim C = N(2+k d_+), f_- = N(2 + k d_-).
 * d irrational => F(A_-) = 1 + k rho; F(A_phi) = P_phi + k g_phi rho with P_phi in Z>=0[S],
   [P_phi:1] = 1, FPdim P_phi = 2 g_phi, g_phi = N/f_phi = |c|;
   sum_phi P_phi = F(I(1))|_S - 2*1 where F(I(1)) = sum_T T (x) T* [EGNO/ENO].
 * Ostrik proof of Thm 2.21 (uses Thm 2.5: Tr(theta_{I(X)}) = 0 for simple X != 1):
     sum_{A in I(1)} [I(X):A] dim A <= dim I(X) / 2   for every simple X != 1,
   with [I(X):A_E] = [F(A_E):X].  For X = Y in S\{1}:  sum_phi [P_phi:Y]/f_phi <= d_Y/2.
   For X = rho:  k/f_- + sum_phi k g_phi/f_phi <= d_+/2.
 * optional S-matrix symmetry filter: phi(P_phi')/f_phi = phi'(P_phi)/f_phi'.
If no admissible partition {P_phi} satisfies all S-object inequalities, every irrational
R(S, kN) (all k >= 0 with irrational d) is excluded; the rho-inequality depends on k.
"""
import itertools
import math
from fractions import Fraction
import sympy as sp

phi_g = (1 + sp.sqrt(5)) / 2
w = sp.exp(2 * sp.pi * sp.I / 3)
I = sp.I


def cyc_table(n):
    z = sp.exp(2 * sp.pi * sp.I / n)
    return [1] * n, [[sp.simplify(z ** (a * b)) for b in range(n)] for a in range(n)]


def dihedral_table(n):
    # D_{2n}, n odd: classes e, {r^{+-j}} j=1..(n-1)/2, reflections (n)
    assert n % 2 == 1
    m = (n - 1) // 2
    sizes = [1] + [2] * m + [n]
    rows = [[1] * (m + 2), [1] * (m + 1) + [-1]]
    for j in range(1, m + 1):
        rows.append([2] + [2 * sp.cos(2 * sp.pi * j * a / n) for a in range(1, m + 1)] + [0])
    return sizes, rows


GROUPS = {
    'S3': ([1, 3, 2], [[1, 1, 1], [1, -1, 1], [2, 0, -1]]),
    'D8': ([1, 1, 2, 2, 2], [[1, 1, 1, 1, 1], [1, 1, 1, -1, -1], [1, 1, -1, 1, -1], [1, 1, -1, -1, 1], [2, -2, 0, 0, 0]]),
    'D10': dihedral_table(5),
    'A4': ([1, 3, 4, 4], [[1, 1, 1, 1], [1, 1, w, w ** 2], [1, 1, w ** 2, w], [3, -1, 0, 0]]),
    'D12': ([1, 1, 2, 2, 3, 3], [[1, 1, 1, 1, 1, 1], [1, 1, 1, 1, -1, -1], [1, -1, -1, 1, 1, -1],
                                [1, -1, -1, 1, -1, 1], [2, -2, 1, -1, 0, 0], [2, 2, -1, -1, 0, 0]]),
    'Dic3': ([1, 1, 2, 2, 3, 3], [[1, 1, 1, 1, 1, 1], [1, 1, 1, 1, -1, -1], [1, -1, -1, 1, I, -I],
                                 [1, -1, -1, 1, -I, I], [2, -2, 1, -1, 0, 0], [2, 2, -1, -1, 0, 0]]),
    'D14': dihedral_table(7),
    'S4': ([1, 6, 3, 8, 6], [[1, 1, 1, 1, 1], [1, -1, 1, 1, -1], [2, 0, 2, -1, 0], [3, 1, -1, 0, -1], [3, -1, -1, 0, 1]]),
    'A5': ([1, 15, 20, 12, 12], [[1, 1, 1, 1, 1], [3, -1, 0, phi_g, 1 - phi_g], [3, -1, 0, 1 - phi_g, phi_g],
                                 [4, 0, 1, -1, -1], [5, 1, -1, 0, 0]]),
    'Z1': cyc_table(1), 'Z2': cyc_table(2), 'Z3': cyc_table(3), 'Z4': cyc_table(4), 'Z5': cyc_table(5),
}


def ring_from_table(sizes, rows):
    G = sum(sizes)
    r = len(rows)
    num = [[complex(sp.N(v, 30)) for v in row] for row in rows]
    # verify orthogonality numerically
    for a in range(r):
        for b in range(r):
            s = sum(sizes[c] * num[a][c] * num[b][c].conjugate() for c in range(len(sizes))) / G
            assert abs(s - (1 if a == b else 0)) < 1e-9, ('orthogonality', a, b, s)
    N = [[[0] * r for _ in range(r)] for _ in range(r)]
    for a in range(r):
        for b in range(r):
            for c in range(r):
                s = sum(sizes[k] * num[a][k] * num[b][k] * num[c][k].conjugate() for k in range(len(sizes))) / G
                v = round(s.real)
                assert abs(s - v) < 1e-9
                N[a][b][c] = v
    dual = [next(b for b in range(r) if N[a][b][0] == 1) for a in range(r)]
    dims = [int(round(num[a][0].real)) for a in range(r)]
    return N, dual, dims, num


def lpit(name, use_symmetry=True, max_report=3):
    sizes, rows = GROUPS[name]
    N, dual, dims, num = ring_from_table(sizes, rows)
    r = len(dims)
    Gord = sum(sizes)
    # pool = sum_T T x T* + regular - 2*1
    pool = [0] * r
    for T in range(r):
        for Y in range(r):
            pool[Y] += N[T][dual[T]][Y]
    for Y in range(r):
        pool[Y] += dims[Y]
    pool[0] -= 2
    classes = list(range(1, len(sizes)))  # nontrivial classes <-> non-FP characters of S
    target = {c: 2 * sizes[c] for c in classes}
    f = {c: Fraction(Gord, sizes[c]) for c in classes}
    # character phi_c of S: Y -> chi_Y(c)/... ; S-ring character for class c is x_Y -> chi_Y(g_c)
    char = {c: [num[Y][c] for Y in range(r)] for c in classes}

    # enumerate partitions: assign to each class c a vector P_c with P_c[0]=1, dim = target
    def vectors(dim, avail):
        # all v <= avail, v[0]=1, sum v*dims = dim
        res = []
        def rec(i, rem, cur):
            if i == r:
                if rem == 0:
                    res.append(tuple(cur))
                return
            lo = 1 if i == 0 else 0
            hi = 1 if i == 0 else min(avail[i], rem // dims[i])
            for v in range(lo, hi + 1):
                if v * dims[i] > rem:
                    break
                cur.append(v)
                rec(i + 1, rem - v * dims[i], cur)
                cur.pop()
        rec(0, dim, [])
        return res

    admissible = []
    def search(idx, avail, chosen):
        if idx == len(classes):
            if all(a == 0 for a in avail):
                admissible.append(dict(chosen))
            return
        c = classes[idx]
        for v in vectors(target[c], avail):
            if all(v[i] <= avail[i] for i in range(r)):
                chosen[c] = v
                search(idx + 1, [avail[i] - v[i] for i in range(r)], chosen)
                del chosen[c]
    search(0, list(pool), {})

    def sym_ok(P):
        for c1, c2 in itertools.combinations(classes, 2):
            l = sum(char[c1][Y] * P[c2][Y] for Y in range(r)) / float(f[c1])
            rr = sum(char[c2][Y] * P[c1][Y] for Y in range(r)) / float(f[c2])
            if abs(l - rr) > 1e-9:
                return False
        return True

    def ineq_ok(P):
        viol = []
        for Y in range(1, r):
            lhs = sum(Fraction(P[c][Y]) / f[c] for c in classes)
            if lhs > Fraction(dims[Y], 2):
                viol.append((Y, lhs, Fraction(dims[Y], 2)))
        return viol

    n_adm = len(admissible)
    n_sym = sum(1 for P in admissible if sym_ok(P))
    passing = [P for P in admissible if (not use_symmetry or sym_ok(P)) and not ineq_ok(P)]
    passing_nosym = [P for P in admissible if not ineq_ok(P)]
    report = dict(S=name, N=Gord, rank=r, dims=dims, pool=pool, n_admissible_partitions=n_adm,
                  n_symmetric=n_sym, n_pass_inequalities_with_symmetry=len(passing),
                  n_pass_inequalities_without_symmetry=len(passing_nosym),
                  example_violations=[(str(P), [(Y, str(l), str(b)) for (Y, l, b) in ineq_ok(P)])
                                      for P in admissible[:max_report]],
                  example_passing=[str(P) for P in passing[:max_report]])
    return report


def rho_inequality(N, k, sizes):
    """Exact check of k/f_- + sum_c k g_c/f_c <= d/2 for kappa = kN (irrational)."""
    kappa = k * N
    Delta = kappa * kappa + 4 * N
    rt = sp.sqrt(Delta)
    dp = (kappa + rt) / 2
    dm = (kappa - rt) / 2
    fm = N * (2 + k * dm)
    lhs = k / fm + sum(sp.Rational(k * s * s, N) for s in sizes[1:])  # g_c/f_c = |c| * |c|/N
    val = sp.nsimplify(sp.radsimp(dp / 2 - lhs))
    x = sp.symbols('x')
    return sp.simplify(val), val


if __name__ == '__main__':
    import json
    out = []
    for name in ['Z1', 'Z2', 'Z3', 'Z4', 'Z5', 'S3', 'D8', 'D10', 'A4', 'D12', 'Dic3', 'D14', 'S4', 'A5']:
        rep = lpit(name)
        out.append(rep)
        print(name, 'N=%d rank=%d pool=%s admissible=%d symmetric=%d pass(with sym)=%d pass(no sym)=%d'
              % (rep['N'], rep['rank'], rep['pool'], rep['n_admissible_partitions'], rep['n_symmetric'],
                 rep['n_pass_inequalities_with_symmetry'], rep['n_pass_inequalities_without_symmetry']))
        if rep['n_pass_inequalities_without_symmetry'] == 0:
            print('   EXCLUDED (all irrational kappa): e.g.', rep['example_violations'][:1])
        else:
            print('   inconclusive; passing partition e.g.', rep['example_passing'][:1])
    json.dump(out, open('lpit.json', 'w'), indent=1, default=str)
