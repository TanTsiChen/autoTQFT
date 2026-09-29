import sys, json, time, os, pickle
import numpy as np
from lie import Lie, fusion, check_fusion
from budget import budget, dual_of, pf_vector
from subcats import all_subcats, restrict

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'qg_out')
os.makedirs(OUT, exist_ok=True)

JOBS = {
    'sl2': ('A', 1, range(1, 61)),
    'sl3': ('A', 2, range(1, 22)),
    'sl4': ('A', 3, range(1, 9)),
    'sp4': ('C', 2, range(1, 13)),
    'g2': ('G', 2, range(1, 11)),
    'so7': ('B', 3, range(1, 6)),
    'so8': ('D', 4, range(1, 4)),
    'so9': ('B', 4, range(1, 4)),
    'so10': ('D', 5, range(1, 4)),
    'so11': ('B', 5, range(1, 3)),
    'so12': ('D', 6, range(1, 3)),
    'so13': ('B', 6, range(1, 3)),
    'so14': ('D', 7, range(1, 3)),
    'sl6': ('A', 5, range(1, 3)),
    'sp6': ('C', 3, range(1, 6)),
    'sp8': ('C', 4, range(1, 4)),
    'sl5': ('A', 4, range(1, 4)),
    'f4': ('F', 4, range(1, 4)),
    'e6': ('E', 6, range(1, 4)),
    'e7': ('E', 7, range(1, 3)),
    'e8': ('E', 8, range(1, 3)),
}


def fr(x):
    return f"{x.numerator}/{x.denominator}"


def run(name):
    typ, n, ks = JOBS[name]
    L = Lie(typ, n)
    for k in ks:
        fn = f"{OUT}/{name}_{k}.pkl"
        if os.path.exists(fn):
            continue
        t0 = time.time()
        labels, N = fusion(L, k)
        du = dual_of(N)
        check_fusion(N, du)
        # dual via Lie theory must agree
        idx = {w: i for i, w in enumerate(labels)}
        assert all(idx[L.dual(w)] == du[i] for i, w in enumerate(labels))
        t1 = time.time()
        v = pf_vector(N)
        hs = [L.conformal_weight(w, k) for w in labels]
        rows = []
        for S in all_subcats(N):
            S = sorted(S)
            Ns = restrict(N, S)
            b = budget(Ns, v_float=v[S])
            rows.append(dict(S=S, labels=[labels[i] for i in S], r=b['r'], M=b['M'],
                             D_lo=fr(b['D_lo']), D_hi=fr(b['D_hi']), D_float=b['D_float'],
                             slack_lo=fr(b['slack_lo']), slack_float=b['slack_float'],
                             certified=b['certified_holds'], selfdual_XXX=[labels[S[i]] for i in b['selfdual_XXX']],
                             only_selfdual_XXX=b['only_selfdual_XXX'], argmax=[tuple(labels[S[i]] for i in t) for t in b['argmax']]))
        rec = dict(name=name, typ=typ, n=n, k=k, labels=labels, hs=[str(h) for h in hs], dims=v.tolist(),
                   N=N, dual=du, subcats=rows, t_fusion=t1 - t0, t_total=time.time() - t0)
        with open(fn, 'wb') as f:
            pickle.dump(rec, f)
        full = [r for r in rows if r['r'] == len(labels)][0]
        mins = min(rows, key=lambda r: r['slack_float'] if r['M'] >= 3 else 1e300)
        print(f"{name}_{k}: r={len(labels)} M={full['M']} D~{full['D_float']:.6g} slack~{full['slack_float']:.6g} "
              f"#subcats={len(rows)} min-slack(M>=3)={mins['slack_float'] if mins['M']>=3 else None} "
              f"t={time.time()-t0:.1f}s", flush=True)


if __name__ == '__main__':
    for name in sys.argv[1:]:
        run(name)
