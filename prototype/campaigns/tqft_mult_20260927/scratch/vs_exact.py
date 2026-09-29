"""Exact decisions for the near-miss/violator rows of vs_scan.py, with a
structural description of each ring (group of invertibles, the object X that
attains N_XX^X = M, its square)."""
import os, pickle, json
import numpy as np
import sympy as sp
from vs_scan import parse, check_ring, exact_decision, PATH, HERE

rows = pickle.load(open(os.path.join(HERE, "vs_rows.pkl"), "rb"))
lines = [l for l in open(PATH).read().split("\n") if l.strip()]
x = sp.symbols('x')

def describe(N, dual):
    r = N.shape[0]
    A = sum(N[a] @ N[a].T for a in range(r)).astype(float)
    w, V = np.linalg.eigh(A)
    v = np.abs(V[:, -1]); d = v / v[0]
    inv = [a for a in range(r) if abs(d[a] - 1) < 1e-9]
    M = N.max()
    Xs = sorted({int(a) for a, b, c in np.argwhere(N == M)})
    parts = []
    for X in Xs:
        sq = N[X][X]
        terms = []
        for c in range(r):
            if sq[c]:
                terms.append((str(sq[c]) if sq[c] > 1 else "") + f"x{c}")
        parts.append(f"x{X}(d={d[X]:.4f},dual=x{dual[X]})^2=" + "+".join(terms))
    return inv, d, parts

out = []
for z in sorted(rows, key=lambda z: z['slack']):
    if z['slack'] >= 3.0:
        continue
    N = parse(lines[z['idx']])
    dual = check_ring(N)
    r, M = z['r'], z['M']
    c = r - 2 + M * M + M
    sign, mp = exact_decision(N, c)
    inv, d, parts = describe(N, dual)
    # exact slack minimal polynomial: D - c has minpoly mp(x + c)
    smp = sp.Poly(mp.as_expr().subs(x, x + c), x)
    # closed form of D when degree <= 2
    Dexact = None
    if mp.degree() <= 2:
        rts = sp.roots(mp, x)
        Dexact = max(rts.keys(), key=lambda t: float(t))
    rec = dict(name=z['name'], r=r, M=M, nsd=z['nsd'], n_inv=len(inv),
               D_float=round(z['D'], 6), slack_float=round(z['slack'], 6),
               exact_sign=sign, D_minpoly=str(mp.as_expr()),
               D_exact=(str(sp.nsimplify(Dexact)) if Dexact is not None else None),
               slack_exact=(str(sp.simplify(Dexact - c)) if Dexact is not None else None),
               slack_minpoly=str(smp.as_expr()),
               dims=[round(float(t), 5) for t in d], maxima=parts)
    out.append(rec)
    print(json.dumps(rec))
json.dump(out, open(os.path.join(HERE, "vs_nearmiss_exact.json"), "w"), indent=1)
