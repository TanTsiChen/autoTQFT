# For every fusion ring of rank <= 4 (multiplicities <= B) decide exactly whether it is weakly
# integral, and check Proposition W: in a weakly integral ring every X with N_XX^X >= 1 has
# integer FP dimension; also check the budget holds on every weakly integral ring.
import sys, time
sys.path.insert(0, '$AUTOTQFT_WORK/multiplicity-budget/scratch')
import sympy as sp
from fring import budget_sign
from enum_rings import enumerate_rings, canon
x = sp.Symbol('x')

def dim_sq(R, a):
    La = R.L(a)
    p = sp.Poly((La * La.T).charpoly(x).as_expr(), x)
    rts = sp.Poly(sp.sqf_part(p.as_expr()), x).real_roots()
    return max(rts)   # exact algebraic number (Integer / Rational when rational)

for r, B in [(2, 12), (3, 8), (4, 5)]:
    t0 = time.time(); seen = set(); nwi = 0; nring = 0; fails = 0; wi_with_selfmult = 0
    for R in enumerate_rings(r, B):
        key = canon(R)
        if key in seen: continue
        seen.add(key); nring += 1
        sq = [dim_sq(R, a) for a in range(r)]
        if not all(q.is_Integer for q in sq):
            continue
        nwi += 1
        if budget_sign(R) < 0:
            fails += 1; print('budget fails on weakly integral ring', R.N)
        for X in range(1, r):
            if R.N[X][X][X] >= 1:
                wi_with_selfmult += 1
                q = int(sq[X]); rt = sp.integer_nthroot(q, 2)
                if not rt[1]:
                    fails += 1; print('Prop W fails', R.N, X, q)
    print(f'rank {r} B={B}: {nring} rings, {nwi} weakly integral, {wi_with_selfmult} (ring,X) with N_XX^X>=1 '
          f'checked, failures {fails}, {time.time()-t0:.1f}s')
