"""LPIT (see lpit.py) for arbitrary commutative integral fusion rings S taken from the
Vercleyen-Slingerland dataset (ranks <= 5).  Characters are obtained by simultaneous
diagonalization (numerical); formal codegrees f_phi = sum_i phi(x_i) phi(x_i*) are
checked to be integers (else reported); partition search and inequalities are exact
(integers / Fractions); the optional S-matrix symmetry filter uses the numerical characters
(tolerance 1e-9) and is reported separately from the exact no-symmetry verdict.
"""
import glob
import json
import itertools
from fractions import Fraction
import numpy as np

files = sorted(glob.glob('../awfr/FusionRings/mult*.json'), key=lambda f: int(f.split('mult')[-1].split('.')[0]))


def characters(N):
    r = len(N)
    L = [np.array([[N[i][j][k] for j in range(r)] for k in range(r)], dtype=float) for i in range(r)]
    rng = np.random.default_rng(1)
    c = rng.normal(size=r)
    A = sum(ci * Li for ci, Li in zip(c, L))
    w, V = np.linalg.eig(A)
    chars = []
    for idx in range(r):
        v = V[:, idx]
        # L_i v = phi(x_i) v  (right eigenvector of the regular action)
        lam = []
        for i in range(r):
            u = L[i] @ v
            j = np.argmax(np.abs(v))
            lam.append(u[j] / v[j])
        chars.append(np.array(lam))
    return chars


def lpit_ring(N, dims):
    r = len(N)
    dual = [next(b for b in range(r) if N[a][b][0] == 1) for a in range(r)]
    Nn = sum(d * d for d in dims)
    chars = characters(N)
    # identify FP character
    fp = min(range(r), key=lambda t: np.max(np.abs(chars[t] - np.array(dims))))
    others = [t for t in range(r) if t != fp]
    f = {}
    for t in others:
        val = sum(chars[t][i] * chars[t][dual[i]] for i in range(r))
        if abs(val.imag) > 1e-8 or abs(val.real - round(val.real)) > 1e-8:
            return dict(status='non-integer formal codegree', f=str(val))
        f[t] = int(round(val.real))
    for t in others:
        if (2 * Nn) % f[t] != 0:
            return dict(status='EXCLUDED: 2N/f not integer', f=f)
    target = {t: 2 * Nn // f[t] for t in others}
    pool = [0] * r
    for T in range(r):
        for Y in range(r):
            pool[Y] += N[T][dual[T]][Y]
    for Y in range(r):
        pool[Y] += dims[Y]
    pool[0] -= 2

    def vectors(dim, avail):
        res = []
        def rec(i, rem, cur):
            if i == r:
                if rem == 0:
                    res.append(tuple(cur))
                return
            if i == 0:
                opts = [1]
            else:
                opts = range(0, min(avail[i], rem // dims[i]) + 1)
            for v in opts:
                if v * dims[i] > rem:
                    break
                rec(i + 1, rem - v * dims[i], cur + [v])
        rec(0, dim, [])
        return res

    adm = []
    def search(idx, avail, chosen):
        if len(adm) > 200000:
            return
        if idx == len(others):
            if all(a == 0 for a in avail):
                adm.append(dict(chosen))
            return
        t = others[idx]
        for v in vectors(target[t], avail):
            if all(v[i] <= avail[i] for i in range(r)):
                chosen[t] = v
                search(idx + 1, [avail[i] - v[i] for i in range(r)], chosen)
                del chosen[t]
    search(0, list(pool), {})

    def ineq_viol(P):
        out = []
        for Y in range(1, r):
            lhs = sum(Fraction(P[t][Y], f[t]) for t in others)
            if lhs > Fraction(dims[Y], 2):
                out.append(Y)
        return out

    def sym_ok(P):
        for t1, t2 in itertools.combinations(others, 2):
            l = sum(chars[t1][Y] * P[t2][Y] for Y in range(r)) / f[t1]
            rr = sum(chars[t2][Y] * P[t1][Y] for Y in range(r)) / f[t2]
            if abs(l - rr) > 1e-9:
                return False
        return True

    pass_nosym = [P for P in adm if not ineq_viol(P)]
    pass_sym = [P for P in pass_nosym if sym_ok(P)]
    if not adm:
        status = 'EXCLUDED: no admissible D-part partition'
    elif not pass_nosym:
        status = 'EXCLUDED (exact, no symmetry filter needed)'
    elif not pass_sym:
        status = 'EXCLUDED with S-matrix symmetry filter (float characters)'
    else:
        status = 'inconclusive'
    return dict(status=status, N=Nn, f=f, pool=pool, n_adm=len(adm), n_pass_nosym=len(pass_nosym),
                n_pass_sym=len(pass_sym), example_pass=str(pass_sym[:1]))


results = []
for fn in files:
    d = json.load(open(fn))
    for uid in d['order']:
        ring = d['data'][uid]
        N = ring['mult_tab']
        r = len(N)
        if r > 5:
            continue
        # integral FP dims?
        numd = [x[0] for x in ring['numeric_frobenius_perron_dimensions']]
        if any(abs(x - round(x)) > 1e-9 for x in numd):
            continue
        dims = [int(round(x)) for x in numd]
        comm = all(N[a][b][c] == N[b][a][c] for a in range(r) for b in range(r) for c in range(r))
        if not comm:
            results.append(dict(code=ring['anyonwiki_code'], rank=r, dims=dims, status='noncommutative (excluded by Dong-Schopieray Prop 4.4 for irrational kappa)'))
            continue
        res = lpit_ring(N, dims)
        res.update(code=ring['anyonwiki_code'], rank=r, dims=dims, names=ring.get('names'),
                   cats={k: v[0] for k, v in (ring.get('has_categories_with_props') or {}).items() if v})
        results.append(res)

results.sort(key=lambda x: (x['rank'], sum(dd * dd for dd in x['dims'])))
for x in results:
    nm = x.get('names') or {}
    nm = {k: v for k, v in nm.items() if v}
    print(x['rank'], x['code'], 'dims', x['dims'], 'N', sum(dd * dd for dd in x['dims']), '|', x['status'],
          '| adm', x.get('n_adm'), 'pass', x.get('n_pass_nosym'), 'sym', x.get('n_pass_sym'), '|', nm, x.get('cats', ''))
json.dump(results, open('lpit_general.json', 'w'), indent=1, default=str)
