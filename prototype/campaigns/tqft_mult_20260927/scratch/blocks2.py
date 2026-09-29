"""Refined analysis of unresolved blocks (exact arithmetic).

For an unresolved C_A, rerun the resolver to get the block vectors.  Group cover blocks into
proportionality classes (B' = c B).  If the class representatives are mutually orthogonal, then for
every component u of a representative B (norm n squarefree => n distinct components of mult 1):
  the orthogonal projection of u onto span{F(lam)} is B/n  (u is orthogonal to known simples and to
  the other representatives, and <u,B> = 1), hence content(u) = content(B)/n and
  d_u = d_B / n exactly (FPdim is determined by the C-content).
Then the W-test (see wtest.py) is applied with exact d_u and g (invertible components iff d_u = 1).
"""
import os, sys, pickle
from fractions import Fraction as Fr
import numpy as np
from camod import Resolver, ip
from post_camod import dimbounds_for
from wtest import certify_Y

HERE = os.path.dirname(os.path.abspath(__file__))


def analyse(nm, alg_prefix):
    rec = pickle.load(open(os.path.join(HERE, 'qg_out', nm + '.pkl'), 'rb'))
    L = pickle.load(open(os.path.join(HERE, 'ca_out', nm + '.pkl'), 'rb'))
    res = [x for x in L if x['algebra'].startswith(alg_prefix)][0]
    N = rec['N']
    r = N.shape[0]
    lab = rec['labels']
    idx = {str(w): i for i, w in enumerate(lab)}
    from run_camod import CONF
    a = [0] * r
    if res['algebra'].startswith('conformal'):
        for w in CONF[nm][0]:
            a[idx[str(w)]] += 1
    else:
        for w in res['A']:
            a[idx[str(w)]] += 1
    dims = rec['dims']
    order = sorted(range(r), key=lambda i: (i != 0, round(dims[i], 9), i))
    Rv = Resolver(N, a, order).run()
    G = Rv.G
    S, cov = Rv.S, Rv.cover
    db = dimbounds_for(rec)
    A_idx = [i for i in range(r) if a[i]]
    dA_lo = sum(a[i] * db[i][0] for i in A_idx)
    dA_hi = sum(a[i] * db[i][1] for i in A_idx)

    def dimb(x):
        cont = {lam: ip(G, x, {lam: Fr(1)}) for lam in range(r)}
        lo = sum(v * db[l][0] for l, v in cont.items() if v) / dA_hi
        hi = sum(v * db[l][1] for l, v in cont.items() if v) / dA_lo
        return lo, hi, cont

    # proportionality classes
    reps = []
    for B in cov:
        nB = ip(G, B, B)
        placed = False
        for rep in reps:
            R = rep['vec']
            nR = ip(G, R, R)
            c = ip(G, B, R)
            if c * c == nB * nR:
                rep['members'].append((B, c / nR))
                placed = True
                if nB < nR:
                    rep['vec'] = B
                break
        if not placed:
            reps.append(dict(vec=B, members=[(B, Fr(1))]))
    vecs = [rep['vec'] for rep in reps]
    orth = all(ip(G, vecs[i], vecs[j]) == 0 for i in range(len(vecs)) for j in range(i + 1, len(vecs)))
    print(f"{nm} {res['algebra'][:40]}: known={len(S)} cover={len(cov)} classes={len(reps)} reps mutually orthogonal={orth}")
    H = [[int(ip(G, x, y)) for y in vecs] for x in vecs]
    print('   block Gram H =', H)
    print('   block dims ~', [round(float(dimb(x)[0]), 4) for x in vecs])
    print('   known dims ~', [round(float(dimb(x)[0]), 4) for x in S], ' D(C_A)~', float(res['D_float']))
    analyse.last = dict(G=G, S=S, vecs=vecs, H=H, dimb=dimb, N=N, r=r)
    known_inv = [s for s in S if dimb(s)[1] < Fr(3, 2)]
    comp = []
    for R in vecs:
        n = ip(G, R, R)
        lo, hi, cont = dimb(R)
        if orth and n in (2, 3, 5, 6, 7):
            integral = all((v / n).denominator == 1 for v in cont.values())
            comp.append(dict(vec=R, n=int(n), dlo=lo / n, dhi=hi / n, integral=integral, exact=True))
        else:
            comp.append(dict(vec=R, n=int(n), dlo=Fr(1), dhi=hi, integral=None, exact=False))
    from camod import product
    bad_all = []
    atoms = S + [c['vec'] for c in comp]
    nS = len(S)
    for t, c in enumerate(comp):
        R = c['vec']
        prod = product(N, R, R)
        TRR0 = ip(G, prod, {0: Fr(1)})
        if TRR0 == 0:
            continue
        TRRR = ip(G, prod, R)
        mub = int(TRRR)
        if c['exact']:
            # N_uu^u <= d_u - 1/d_u < d_u
            mub = min(mub, int(np.floor(float(c['dhi']))))
        mr = list(range(3, mub + 1))
        if not mr:
            print(f"   block n={c['n']} d_u in[{float(c['dlo']):.4f},{float(c['dhi']):.4f}] exact={c['exact']} -> m<=2, excluded")
            continue
        g = sum(1 for s in known_inv if ip(G, prod, s) > 0)
        for t2, c2 in enumerate(comp):
            if ip(G, prod, c2['vec']) > 0:
                if c2['exact'] and c2['dlo'] >= Fr(3, 2):
                    continue
                g += min(c2['n'], int(ip(G, prod, c2['vec'])))
        bad = certify_Y(c['dlo'], c['dhi'], mr, g)
        print(f"   block n={c['n']} d_u in[{float(c['dlo']):.4f},{float(c['dhi']):.4f}] exact={c['exact']} integral_content={c['integral']} "
              f"T[B][B][B]={TRRR} m-range={mr[0]}..{mr[-1]} g_max={g} -> {'NOT excluded m=' + str(bad) if bad else 'excluded'}")
        if bad:
            bad_all.append((c['n'], float(c['dlo']), bad))
    return bad_all


if __name__ == '__main__':
    for arg in sys.argv[1:]:
        nm, pref = arg.split(':')
        analyse(nm, pref)
