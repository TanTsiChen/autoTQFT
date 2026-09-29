"""Exact family analysis for near-integral rings R(S, kappa) (near-groups when S = Z[G]).

slack(N, s, kappa) := D - r + 2 - kappa^2 - kappa
  with N = FPdim(S), s = rank(S), r = s + 1, d = (kappa + sqrt(kappa^2 + 4N))/2,
  D = 2N + kappa d, so slack = 2N - s + 1 + kappa d - kappa^2 - kappa
  = p + q sqrt(Delta), Delta = kappa^2 + 4N, p = 2N - s + 1 + kappa^2/2 - kappa^2 - kappa, q = kappa/2.
All signs decided exactly (quad_sign: comparison of squares of rationals).
"""
import json
import sympy as sp
from exactlib import quad_sign


def slack_pq(N, s, kappa):
    p = sp.Rational(2 * N - s + 1) + sp.Rational(kappa * kappa, 2) - kappa * kappa - kappa
    q = sp.Rational(kappa, 2)
    return p, q, kappa * kappa + 4 * N


def slack_sign(N, s, kappa):
    p, q, Dl = slack_pq(N, s, kappa)
    return quad_sign(p, q, Dl)


def slack_expr(N, s, kappa):
    p, q, Dl = slack_pq(N, s, kappa)
    return sp.nsimplify(p + q * sp.sqrt(Dl))


out = {}

# (1) exact check: kappa = k N violates  <=>  k >= 3, for all 1 <= s <= N <= 120, 1 <= k <= 10
bad = []
for N in range(1, 121):
    for s in range(1, N + 1):
        for k in range(1, 11):
            sg = slack_sign(N, s, k * N)
            if (sg < 0) != (k >= 3):
                bad.append((N, s, k, sg))
out['kN_violation_iff_k_ge_3_checked'] = {'N_max': 120, 'k_max': 10, 'exceptions': bad}
print('kappa=kN: exceptions to [violates iff k>=3]:', bad)

# (2) near-groups (s = N = |G|): smallest violating m for each n, and all violating m <= 4n
ng = []
for n in range(1, 41):
    viol = [m for m in range(0, 4 * n + 3) if slack_sign(n, n, m) < 0]
    first = viol[0]
    # check monotone: every m >= first up to 4n+2 violates
    mono = viol == list(range(first, 4 * n + 3))
    ng.append(dict(n=n, first_violating_m=first, ratio=float(first) / n, monotone_upto_4n2=mono))
out['near_group_threshold'] = ng
print('near-group first violating m (n: m*):', [(r['n'], r['first_violating_m']) for r in ng[:20]])
print('all monotone:', all(r['monotone_upto_4n2'] for r in ng))

# (3) k = 2 slack (the conjecture's boundary family) and k = 3 slack, exact, for pointed S
k2 = []
for n in range(1, 13):
    e2 = slack_expr(n, n, 2 * n)
    e3 = slack_expr(n, n, 3 * n)
    k2.append(dict(n=n, slack_k2=str(e2), slack_k2_float=float(e2), slack_k3=str(e3), slack_k3_float=float(e3)))
out['pointed_k2_k3'] = k2
for r in k2:
    print('n=%d  m=2n slack=%s (~%.5f)   m=3n slack=%s (~%.5f)' % (r['n'], r['slack_k2'], r['slack_k2_float'], r['slack_k3'], r['slack_k3_float']))

# (4) non-pointed S examples (N, s): threshold kappa and first violating multiple of N
S_list = {
    'Rep(S3)': (6, 3), 'Rep(D8)=Rep(Q8)=Rep(KP8)': (8, 5), 'Rep(D10)': (10, 4), 'Rep(A4)=R(Z3,2)': (12, 4),
    'Rep(D12)': (12, 6), 'Rep(Dic3)': (12, 6), 'Rep(D14)': (14, 5), 'Rep(S4)': (24, 5), 'Rep(A5)': (60, 5),
    'Rep(AGL(1,5))=R(Z4,3)': (20, 5), 'Rep(AGL(1,4))=Rep(A4)': (12, 4),
}
nonpt = []
for name, (N, s) in S_list.items():
    first = next(k for k in range(0, 50 * N) if slack_sign(N, s, k) < 0)
    kmult = next(k for k in range(1, 50) if slack_sign(N, s, k * N) < 0)
    e = slack_expr(N, s, 3 * N)
    nonpt.append(dict(S=name, N=N, s=s, first_violating_kappa=first, first_violating_multiple=kmult * N,
                      slack_at_3N=str(e), slack_at_3N_float=float(e), slack_at_2N=str(slack_expr(N, s, 2 * N)),
                      slack_at_2N_float=float(slack_expr(N, s, 2 * N))))
    print(name, N, s, 'first violating kappa', first, 'first violating multiple of N', kmult * N,
          'slack(3N)=', e, '~%.4f' % float(e), ' slack(2N)~%.4f' % float(slack_expr(N, s, 2 * N)))
out['non_pointed'] = nonpt
json.dump(out, open('families.json', 'w'), indent=1)
