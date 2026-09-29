"""Post-process C_A results with the E-criterion (exact rational bounds).

Lemma (checked in notes): if the maximum multiplicity M>=3 is attained at N_XX^X with X self-dual,
  slack = (d_X^2-1) + E + 2 - M^2 - M > E + 2 - M,   E = sum_{i != X} (d_i^2 - 1),
because d_X^2 >= 1 + M d_X and d_X > M.  In every other position of the maximum, slack >= M^2-M >= 0.
Also M < d_X.  Hence the ring cannot violate if  M_rel <= 2  or  E_lo >= M_rel - 2, where
  M_rel = min(M_ub, ceil(max_i d_i) - 1)   and  E_lo <= E for every choice of X.
Atom dims: d_s * dim A = FPdim_C(underlying object) = sum_lam [s:lam] d_lam (contents are >= 0).
"""
import os, sys, pickle, math
from fractions import Fraction as Fr
import numpy as np
from camod import pf_bounds

HERE = os.path.dirname(os.path.abspath(__file__))


def ceil_fr(x):
    return -((-x.numerator) // x.denominator)


def dimbounds_for(rec):
    N = rec['N']
    v = [max(1, int(round(x * 2 ** 40))) for x in rec['dims']]
    return [pf_bounds(N[i], v) for i in range(N.shape[0])]


def criterion(res, rec, db, atoms_idx):
    lab_idx = {str(w): i for i, w in enumerate(rec['labels'])}
    A = [lab_idx[str(w)] for w in res['A']]
    dimA_lo = sum(db[i][0] for i in A)
    dimA_hi = sum(db[i][1] for i in A)
    nS = res['n_simple']
    lo, hi = [], []
    for t in atoms_idx:
        cont = res['atom_content'][t]
        flo = sum(v * db[lab_idx[k]][0] for k, v in cont.items())
        fhi = sum(v * db[lab_idx[k]][1] for k, v in cont.items())
        lo.append(flo / dimA_hi)
        hi.append(fhi / dimA_lo)
    known = [j for j, t in enumerate(atoms_idx) if t < nS]
    e_terms_lo = [max(Fr(0), lo[j] ** 2 - 1) for j in known]
    e_terms_hi = [hi[j] ** 2 - 1 for j in known]
    E_lo = sum(e_terms_lo) - (max(e_terms_hi) if e_terms_hi else 0)
    dmax_hi = max(hi)
    T = res['T']
    Mub = 0
    for i in atoms_idx:
        for j in atoms_idx:
            for l in atoms_idx:
                v = int(T[i][j][l])
                if i >= nS or j >= nS or l >= nS:
                    bl = res['blockn']
                    v = v // max((bl[t - nS] if t >= nS else 1) for t in (i, j, l))
                Mub = max(Mub, v)
    M_rel = min(Mub, ceil_fr(dmax_hi) - 1)
    ok = (M_rel <= 2) or (E_lo >= M_rel - 2)
    return dict(E_lo=float(E_lo), M_rel=M_rel, Mub=Mub, dmax=float(dmax_hi), certified=ok)


def main():
    out = []
    for fn in sorted(os.listdir(os.path.join(HERE, 'ca_out'))):
        nm = fn[:-4]
        with open(os.path.join(HERE, 'ca_out', fn), 'rb') as f:
            L = pickle.load(f)
        if not L:
            continue
        with open(os.path.join(HERE, 'qg_out', fn), 'rb') as f:
            rec = pickle.load(f)
        db = dimbounds_for(rec)
        for res in L:
            k = res['T'].shape[0]
            full = criterion(res, rec, db, list(range(k)))
            loc = criterion(res, rec, db, res['local_atoms'])
            exact = res.get('ring_check')
            line = (f"{nm:8s} {res['algebra'][:48]:48s} resolved={res['resolved']!s:5s} D~{res['D_float']:.5g} "
                    f"slack_lo(bounds)={res['slack_lo_float']:.5g} Ecrit: M_rel={full['M_rel']} E_lo={full['E_lo']:.4g} "
                    f"ok={full['certified']} | local: M_rel={loc['M_rel']} E_lo={loc['E_lo']:.4g} ok={loc['certified']}")
            if exact:
                line += f" | exact ring: r={exact['r']} M={exact['M']} slack~{exact['slack_float']:.6g}"
            print(line)
            out.append(dict(nm=nm, algebra=res['algebra'], full=full, local=loc, res_slack_lo=res['slack_lo_float'],
                            resolved=res['resolved'], D=res['D_float']))
    with open(os.path.join(HERE, 'post_camod.pkl'), 'wb') as f:
        pickle.dump(out, f)


if __name__ == '__main__':
    main()
