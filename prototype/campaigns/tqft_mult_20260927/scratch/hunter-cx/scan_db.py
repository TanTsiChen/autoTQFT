"""Independent cross-check on the Vercleyen-Slingerland fusion-ring dataset (JSON export
found read-only in ../awfr/FusionRings; provenance: anyonwiki/FusionRings dataset,
arXiv:2205.15637).  For every ring: compute M = max N, float FP dims (pre-screen),
float slack; exact re-verification (exactlib) for float slack < 2; record whether each
violating ring is near-integral and what the dataset says about categorifiability.
"""
import glob
import json
import numpy as np
import sympy as sp
from exactlib import check_axioms, exact_dims, near_integral_structure, quad_sign, sign_exact

files = sorted(glob.glob('../awfr/FusionRings/mult*.json'), key=lambda f: int(f.split('mult')[-1].split('.')[0]))
counts = {}
cands = []
for fn in files:
    d = json.load(open(fn))
    for uid in d['order']:
        ring = d['data'][uid]
        N = ring['mult_tab']
        R = len(N)
        M = max(max(max(row) for row in mat) for mat in N)
        code = tuple(ring['anyonwiki_code'])
        counts[(R, M)] = counts.get((R, M), 0) + 1
        # float FP dims
        A = np.zeros((R, R))
        for i in range(R):
            for j in range(R):
                for k in range(R):
                    A[k, j] += N[i][j][k]
        w, V = np.linalg.eig(A)
        idx = int(np.argmax(w.real))
        v = np.abs(V[:, idx].real)
        dims = v / v[0]
        slack = float(sum(x * x - 1 for x in dims) - (M * M + M - 2))
        if slack < 2.0:
            cands.append((R, M, code, uid, fn, N, ring.get('has_categories_with_props'),
                          ring.get('names'), slack))

print('dataset rings per (rank, M):')
for key in sorted(counts):
    print(key, counts[key])
print('candidates with float slack < 2:', len(cands))

out = []
for (R, M, code, uid, fn, N, cats, names, fsl) in cands:
    dual = [next(b for b in range(R) if N[a][b][0] == 1) for a in range(R)]
    check_axioms(N, dual)
    # find self-dual X with N_XX^X = M (if any)
    xs = [x for x in range(R) if dual[x] == x and N[x][x][x] == M and x != 0]
    rec = dict(rank=R, M=M, code=code, uid=uid, file=fn.split('/')[-1], names=names,
               float_slack=fsl, cats=cats)
    if not xs:
        rec['note'] = 'max multiplicity not attained at a self-dual (X,X,X)'
        rec['sign'] = None
        out.append(rec)
        continue
    x = xs[0]
    # relabel so X is index 1
    perm = [0, x] + [i for i in range(1, R) if i != x]
    inv = {p: i for i, p in enumerate(perm)}
    N2 = [[[N[perm[i]][perm[j]][perm[k]] for k in range(R)] for j in range(R)] for i in range(R)]
    dual2 = [inv[dual[perm[i]]] for i in range(R)]
    dims, how = exact_dims(N2, M)
    slack = sp.expand(sum(dd * dd - 1 for dd in dims) - (M * M + M - 2))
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
    ni = near_integral_structure(N2, dims)
    rec.update(dict(sign=sgn, slack=str(slack), dims=[str(dd) for dd in dims], how=how,
                    near_integral=ni, n_selfdual_max=len(xs),
                    K_dims=[int(dd) for i, dd in enumerate(dims) if i != 1] if ni else None))
    out.append(rec)

out.sort(key=lambda r: (r['rank'], r['M'], r['float_slack']))
viol = [r for r in out if r.get('sign') == -1]
for r in out:
    c = r['cats']
    cs = {k: v[0] for k, v in c.items()} if isinstance(c, dict) else c
    print(r['rank'], r['M'], r['code'], 'slack=', r.get('slack'), '~%.5f' % r['float_slack'], 'sign=', r.get('sign'),
          'NI=', r.get('near_integral'), 'K=', r.get('K_dims'), 'names=', r['names'], 'cats=', cs, r.get('note', ''))
print('violating:', len(viol), ' violating non-near-integral:', sum(1 for r in viol if not r['near_integral']))
json.dump(out, open('db_scan.json', 'w'), indent=1, default=str)
