#!/usr/bin/env python3
"""For a pair that survives the higher-indicator LP, print an exact feasible point of the dual
LP (a nonnegative mass distribution over local twist classes reproducing all moment coordinates
with total mass <= W).  Exploratory, not machine-checked.

Usage: frontier_witness.py N k
"""
import sys
from fractions import Fraction as Fr
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import pair_certificate as pc
import pair_certificate_m as pm
import dual_lp


def labeled(w, Pg, Pe, Js, E):
    L2 = [(f"2:e{e}", ((Fr(0),) * 4, pm.jl(2, e, Js))) for e in range(E + 2) if 5 <= e]
    L2 += [(f"2:z16^{j}", ((pc.tr16(j), pc.trW(w, j), pc.tr16(2 * j), pc.trW(w, 2 * j)),
                           tuple(pc.tr16(J * j) for J in Js))) for j in range(16)]
    acc = L2
    for p in reversed(Pg):
        a, b, l = Fr(-1, p - 1), Fr(p, p - 1), pc.leg(p, 2)
        loc = [(f"{p}:1", ((Fr(1), Fr(0), Fr(1), Fr(0)), pm.jl(p, 0, Js))),
               (f"{p}:order {p}, chi=+1", ((a, b, a, l * b), pm.jl(p, 1, Js))),
               (f"{p}:order {p}, chi=-1", ((a, -b, a, -l * b), pm.jl(p, 1, Js)))]
        loc += [(f"{p}:order {p}^{e}", ((Fr(0),) * 4, pm.jl(p, e, Js))) for e in range(2, E + 2)]
        acc = [(x + " * " + y, pm.mulM(u, v)) for x, u in loc for y, v in acc]
    for q in reversed(Pe):
        c = Fr(-1, q - 1)
        loc = [(f"{q}:1", ((Fr(1),) * 4, pm.jl(q, 0, Js))), (f"{q}:order {q}", ((c,) * 4, pm.jl(q, 1, Js)))]
        loc += [(f"{q}:order {q}^{e}", ((Fr(0),) * 4, pm.jl(q, e, Js))) for e in range(2, E + 2)]
        acc = [(x + " * " + y, pm.mulM(u, v)) for x, u in loc for y, v in acc]
    return acc


def witness(N, k):
    kap, s, f, w, Pg, Pe = pc.data(N, k)
    Js = pm.candidates(Pg, Pe)
    E = pm.chooseE(Js, [2] + Pg + Pe) if Js else 4
    lab = labeled(w, Pg, Pe, Js, E)
    feats = [u[0] + u[1] for _, u in lab]
    Wm = 2 * N + Fr((N * N - 1) * k * k, 2)
    print(f"(N,k)=({N},{k}) kappa={kap} s={s} f={f} w={w} Pg={Pg} Pe={Pe} Js={Js} W={Wm}")
    for (eps, nu, tt) in pc.branches(N):
        m = pc.moment(N, k, f, s, eps, nu, tt) + tuple(Fr(-k * k, 2) for _ in Js)
        if dual_lp.certify(feats, m, Wm) is not None:
            continue
        # minimal total mass reproducing the moments
        d, n = len(m), len(feats)
        sgn = [1 if m[r] >= 0 else -1 for r in range(d)]
        T = [[sgn[r] * Fr(c[r]) for c in feats] + [Fr(1) if q == r else Fr(0) for q in range(d)]
             + [sgn[r] * Fr(m[r])] for r in range(d)]
        basis = [n + r for r in range(d)]
        dual_lp._simplex(T, basis, [Fr(0)] * n + [Fr(1)] * d, d, n + d)
        dual_lp._simplex(T, basis, [Fr(1)] * n + [Fr(10) ** 9] * d, d, n + d)
        mu = {basis[i]: T[i][n + d] for i in range(d) if basis[i] < n and T[i][n + d] != 0}
        tot = sum(mu.values())
        print(f"  branch eps={eps} nu={nu} t={tt}: minimal mass {tot} (<= W={Wm}); support:")
        for j, v in sorted(mu.items(), key=lambda x: -x[1]):
            print(f"    mass {v}  at  {lab[j][0]}")
        return
    print("  certified (no surviving branch)")


if __name__ == "__main__":
    witness(int(sys.argv[1]), int(sys.argv[2]))
