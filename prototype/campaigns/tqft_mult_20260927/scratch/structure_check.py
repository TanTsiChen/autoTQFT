# Check the structural step of the classification on enumerated rings: whenever a self-dual X
# attains the global maximum M >= 3 at (X,X,X) and T := sum_{a != 0,X}(d_a^2-1) < M-2, the ring
# must be of the form R(K,M) with X the absorbing element.  d_a^2 are exact CRootOf numbers;
# T is bracketed by rigorous rational enclosures (CRootOf.eval_rational).
import sys, time
sys.path.insert(0, '$AUTOTQFT_WORK/multiplicity-budget/scratch')
import sympy as sp
from fring import rkm_form
from enum_rings import enumerate_rings, canon
x = sp.Symbol('x')
TOL = sp.Rational(1, 10**30)

def dsq_enclosure(R, a):
    La = R.L(a)
    p = sp.Poly(sp.sqf_part((La * La.T).charpoly(x).as_expr()), x)
    ivs = p.intervals(eps=TOL)          # rigorous isolating intervals, rational endpoints
    (lo, hi), _ = max(ivs, key=lambda iv: iv[0][1])
    return sp.Rational(lo), sp.Rational(hi)

for r, B in [(2, 12), (3, 8), (4, int(sys.argv[1]) if len(sys.argv) > 1 else 7)]:
    t0 = time.time(); seen = set(); tested = 0; small_T = 0; bad = 0; amb = 0
    for R in enumerate_rings(r, B):
        key = canon(R)
        if key in seen: continue
        seen.add(key)
        M = R.maxmult()
        if M < 3: continue
        enc = None
        for X in range(1, r):
            if R.dual[X] != X or R.N[X][X][X] != M: continue
            if enc is None: enc = [dsq_enclosure(R, a) for a in range(r)]
            tested += 1
            lo = sum(enc[a][0] - 1 for a in range(1, r) if a != X)
            hi = sum(enc[a][1] - 1 for a in range(1, r) if a != X)
            if hi < M - 2:
                small_T += 1
                f = rkm_form(R)
                if f is None or f[0] != X:
                    bad += 1; print('STRUCTURE FAIL', R.N, R.dual, X)
            elif lo < M - 2:
                amb += 1
    print(f'rank {r} B={B}: (ring,X) pairs tested {tested}, with T<M-2: {small_T}, '
          f'structure failures {bad}, undecided {amb}, {time.time()-t0:.1f}s')
