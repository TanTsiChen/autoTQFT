from fractions import Fraction as F
import sys
from z6k4_branches import patterns, system, rref_solve
from exact_lp import feasible, check_cert
from math import isqrt

def tbracket(N, kappa, prec=10**6):
    # d = (kappa + sqrt(kappa^2+4N))/2, t = 1/d
    D = kappa*kappa + 4*N
    s = isqrt(D*prec*prec)  # floor(sqrt(D)*prec)
    dlo, dhi = F(kappa*prec + s, 2*prec), F(kappa*prec + s + 1, 2*prec)
    return 1/dhi, 1/dlo

def run(n, k):
    tlo, thi = tbracket(n, n*k)
    res = []
    for eps, e, bar in patterns(n, k):
        live, A, b0, b1, _ = system(n, k, e, bar)
        lin = all(r[0] == 'sol' for r in rref_solve(A, [b0, b1])[0])
        if not lin:
            res.append((eps, e, bar, len(live), 'lin-excluded', 'excluded(C*)')); print(res[-1], flush=True); continue
        # keep an independent set of rows
        keep = []
        for i in range(len(A)):
            if rref_solve([A[j] for j in keep + [i]], [[0]*(len(keep)+1)])[1] > len(keep): keep.append(i)
        A = [A[i] for i in keep]; b0 = [b0[i] for i in keep]; b1 = [b1[i] for i in keep]
        bt = lambda t: [x + t*y for x, y in zip(b0, b1)]
        rlo = feasible(A, bt(tlo)); rhi = feasible(A, bt(thi))
        if rlo[0] == 'feasible' and rhi[0] == 'feasible':
            status = 'survives(C*)'
        else:
            y = (rlo if rlo[0] == 'infeasible' else rhi)[1]
            ok = check_cert(A, bt(tlo), y) and check_cert(A, bt(thi), y)
            status = 'excluded(C*)' if ok else 'unclear'
        lin = all(r[0] == 'sol' for r in rref_solve(A, [b0, b1])[0])
        res.append((eps, e, bar, len(live), 'lin-survives' if lin else 'lin-excluded', status))
        print(res[-1], flush=True)
    return res

if __name__ == '__main__':
    run(int(sys.argv[1]), int(sys.argv[2]))
