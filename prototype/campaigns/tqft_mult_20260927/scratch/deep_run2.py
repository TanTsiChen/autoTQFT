"""Deep test with the block Gram matrix split into connected components (independent factorizations).
Candidate component dims from all consistent structures of every component are pooled (a superset of
the true simple dims), which is conservative for exclusion.  The global D-sum check is replaced by a
per-component necessary check: sum_c d_c^2 over a component's simples >= (d-weighted) Cauchy-Schwarz
bound is not used; instead the global check sum over all components of the chosen structures must
match D - sum_known d^2 (checked over the product of per-component structure lists when small)."""
import sys, io, contextlib, itertools, math, pickle
from fractions import Fraction as Fr
import sympy
import blocks2
from camod import ip
from deep import deep_test


def factor_component(H, conts, dB, r, idxs, max_structs=500):
    t = len(idxs)
    Hs = [[H[i][j] for j in idxs] for i in idxs]
    Hm = sympy.Matrix(Hs)
    # maximal independent subset (basis) of the block vectors, via the Gram matrix
    basis = []
    for i in range(t):
        trial = basis + [i]
        if sympy.Matrix([[Hs[a][b] for b in trial] for a in trial]).det() != 0:
            basis = trial
    tb = len(basis)
    Hb = sympy.Matrix([[Hs[a][b] for b in basis] for a in basis])
    Hbi = Hb.inv()
    # coefficients of every block in the basis: B_j = sum beta_ji B_basis_i  (Gram solve)
    beta = [Hbi * sympy.Matrix([Hs[bi][j] for bi in basis]) for j in range(t)]
    for j in range(t):  # verify exact dependence: ||B_j - sum beta B_i||^2 == 0
        bj = beta[j]
        v = Hs[j][j] - 2 * sum(bj[a] * Hs[basis[a]][j] for a in range(tb)) + (bj.T * Hb * bj)[0]
        assert v == 0
    box = [int(math.isqrt(Hs[basis[i]][basis[i]])) for i in range(tb)]
    cands = []
    for xb in itertools.product(*[range(b + 1) for b in box]):
        if not any(xb):
            continue
        xv = sympy.Matrix(xb)
        if (xv.T * Hbi * xv)[0] > 1:
            continue
        xfull = [(beta[j].T * xv)[0] for j in range(t)]
        if any(v < 0 or sympy.Rational(v).q != 1 or v * v > Hs[j][j] for j, v in enumerate(xfull)):
            continue
        xfull = tuple(int(v) for v in xfull)
        al = Hbi * xv
        ok = True
        for lam in range(r):
            v = sum(sympy.Rational(al[i]) * conts[idxs[basis[i]]].get(lam, 0) for i in range(tb))
            if v != 0 and (v < 0 or v.q != 1):
                ok = False
                break
        if not ok:
            continue
        d = sum(float(al[i]) * float(dB[idxs[basis[i]]][0]) for i in range(tb))
        if d < 1 - 1e-6:
            continue
        cands.append((xfull, d))
    structs = []

    def rec(R, chosen):
        if len(structs) >= max_structs:
            return
        pos = [i for i in range(t) if R[i][i] > 0]
        if not pos:
            if all(R[i][j] == 0 for i in range(t) for j in range(t)):
                key = sorted(c[0] for c in chosen)
                if key not in [sorted(c[0] for c in s) for s in structs]:
                    structs.append(list(chosen))
            return
        i0 = pos[0]
        for c in cands:
            x = c[0]
            if x[i0] == 0:
                continue
            if any(R[i][j] - x[i] * x[j] < 0 for i in range(t) for j in range(t)):
                continue
            chosen.append(c)
            rec([[R[i][j] - x[i] * x[j] for j in range(t)] for i in range(t)], chosen)
            chosen.pop()
    rec([row[:] for row in Hs], [])
    print('   component', idxs, 'basis size', tb, 'candidates', len(cands))
    return structs


def main(nm, pref):
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        blocks2.analyse(nm, pref)
    st = blocks2.analyse.last
    G, S, vecs, H, dimb, r = st['G'], st['S'], st['vecs'], st['H'], st['dimb'], st['r']
    t = len(vecs)
    conts = [dimb(B)[2] for B in vecs]
    dB = [dimb(B) for B in vecs]
    # connected components of H
    comp, seen = [], set()
    for i in range(t):
        if i in seen:
            continue
        stack, cc = [i], []
        seen.add(i)
        while stack:
            u = stack.pop()
            cc.append(u)
            for v in range(t):
                if H[u][v] and v not in seen:
                    seen.add(v)
                    stack.append(v)
        comp.append(sorted(cc))
    known = [float((dimb(s)[0] + dimb(s)[1]) / 2) for s in S]
    print(f"{nm} {pref}: known={len(S)} blocks={t} H-components sizes={[len(c) for c in comp]}")
    per = []
    for cc in comp:
        ss = factor_component(H, conts, dB, r, cc)
        if ss is None:
            print('   component', cc, 'singular H; OPEN')
            return
        per.append(ss)
        print('   component', cc, 'norms', [H[i][i] for i in cc], '->', len(ss), 'structures; dims',
              sorted({round(c[1], 4) for s in ss for c in s}))
    # global D check over product (if small)
    Dtot = float(blocks2.analyse.last and sum(x * x for x in known))
    lab = pickle.load(open(f'ca_out/{nm}.pkl', 'rb'))
    res = [x for x in lab if x['algebra'].startswith(pref)][0]
    Dca = res['D_float']
    nprod = 1
    for ss in per:
        nprod *= len(ss)
    combos = []
    if nprod <= 20000:
        for combo in itertools.product(*per):
            dims = [c[1] for s in combo for c in s]
            if abs(Dtot + sum(d * d for d in dims) - Dca) < 1e-6:
                combos.append(dims)
        print(f'   {len(combos)} of {nprod} global structures pass the D-sum check')
    else:
        combos = [[c[1] for ss in per for s in ss for c in s]]
        print(f'   {nprod} global structures: pooled dims used (conservative)')
    allbad = []
    for dims in combos:
        alld = known + dims
        n_inv = sum(1 for d in alld if abs(d - 1) < 1e-9)
        for i, dY in enumerate(alld):
            if dY > 3:
                bad = deep_test(dY, alld[:i] + alld[i + 1:], n_inv)
                if bad:
                    allbad.append((round(dY, 5), bad[:2]))
    print('   RESULT:', 'certified' if not allbad else 'OPEN ' + str(allbad[:6]))


if __name__ == '__main__':
    for arg in sys.argv[1:]:
        nm, pref = arg.split(':', 1)
        main(nm, pref)
