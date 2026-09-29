"""Exact re-verification of every ring printed by the C enumerator (slack < cut by float).
For each ring: re-check axioms exactly, certify FP dims exactly, compute the exact slack
D - r + 2 - M^2 - M, decide its sign exactly, test the near-integral structure R(K, M).
"""
import glob
import json
import sys
import sympy as sp
from exactlib import (parse_ring_line, check_axioms, exact_dims, near_integral_structure,
                      canonical, quad_sign, sign_exact)

files = sorted(glob.glob('out_*.txt'))
seen = {}
for fn in files:
    for line in open(fn):
        if not line.startswith('RING'):
            continue
        R, M, dual, N = parse_ring_line(line)
        key = (R, tuple(dual), canonical(N, dual))
        if key in seen:
            continue
        check_axioms(N, dual)
        dims, how = exact_dims(N, M)
        slack = sp.expand(sum(d * d - 1 for d in dims) - (M * M + M - 2))
        # exact sign
        sq = [a for a in slack.atoms(sp.Pow) if a.exp == sp.Rational(1, 2)]
        if how == 'certified-eigenvector' and len(sq) <= 1:
            if sq:
                s = sq[0]
                q = slack.coeff(s)
                p = sp.expand(slack - q * s)
                sgn = quad_sign(p, q, s.base)
            else:
                sgn = int(sp.sign(slack))
        else:
            sgn = sign_exact(slack)
        ni = near_integral_structure(N, dims)
        K = [int(d) for i, d in enumerate(dims) if i != 1] if ni else None
        rec = dict(file=fn, rank=R, M=M, dual=dual, dims=[str(d) for d in dims], how=how,
                   slack=str(slack), slack_float=float(slack), sign=sgn, near_integral=ni,
                   K_dims=K, D_K=(sum(k * k for k in K) if K else None),
                   X2=[N[1][1][k] for k in range(R)])
        seen[key] = rec

rows = sorted(seen.values(), key=lambda r: (r['rank'], r['M'], r['slack_float']))
for r in rows:
    print(f"rank={r['rank']} M={r['M']} dual={r['dual']} X^2 coeffs={r['X2']} dims={r['dims']} "
          f"slack={r['slack']} (~{r['slack_float']:.6f}) sign={r['sign']} near_integral={r['near_integral']} "
          f"K_dims={r['K_dims']} D_K={r['D_K']} [{r['how']}]")
viol = [r for r in rows if r['sign'] < 0]
print('\nTOTAL distinct rings with float slack < cut:', len(rows))
print('violating (exact sign < 0):', len(viol))
print('violating and NOT near-integral:', sum(1 for r in viol if not r['near_integral']))
json.dump(rows, open('enum_exact.json', 'w'), indent=1)
