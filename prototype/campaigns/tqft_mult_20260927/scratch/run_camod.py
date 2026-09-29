import sys, os, pickle, itertools, time
from fractions import Fraction as Fr
import numpy as np
from camod import summarize, pf_bounds
from budget import budget, dual_of, exact_D
from subcats import all_subcats, restrict
from lie import check_fusion

HERE = os.path.dirname(os.path.abspath(__file__))
QG = os.path.join(HERE, 'qg_out')
OUT = os.path.join(HERE, 'ca_out')
os.makedirs(OUT, exist_ok=True)

# conformal embeddings g_k in G_1 (type I, A = vacuum block); D(G_1) for consistency
CONF = {
    'sl2_10': ([(0,), (6,)], 'so5_1 (sp4_1)', 4),
    'sl2_28': ([(0,), (10,), (18,), (28,)], 'g2_1', None),
    'sl3_5': ([(0, 0), (2, 2)], 'sl6_1', 6),
    'sl3_9': ([(0, 0), (9, 0), (0, 9), (1, 4), (4, 1), (4, 4)], 'e6_1', 3),
    'g2_3': ([(0, 0), (1, 1)], 'e6_1', 3),
    'g2_4': ([(0, 0), (3, 0)], 'so14_1', 4),
    'sp4_3': ([(0, 0), (2, 1)], 'so10_1', 4),
    'sl4_4': ([(0, 0, 0), (0, 1, 2), (2, 1, 0), (0, 4, 0)], 'so15_1', 4),
    'sl4_6': ([(0, 0, 0), (2, 0, 2), (2, 2, 2), (0, 6, 0)], 'sl10_1', 10),
    'sp6_4': ([(0, 0, 0), (2, 1, 0), (1, 2, 1), (0, 0, 4)], 'so21_1', 4),
    'sl4_8': ([(0, 0, 0), (1, 2, 1), (1, 4, 1), (2, 1, 4), (4, 1, 2), (0, 0, 8), (8, 0, 0), (0, 8, 0)], 'so20_1', 4),
    'sp4_7': ([(0, 0), (2, 2), (0, 5), (6, 1)], 'so14_1', 4),
    'f4_3': ([(0, 0, 0, 0), (0, 0, 1, 0)], 'so26_1', 4),
    'sl5_3': ([(0, 0, 0, 0), (0, 1, 1, 0)], 'sl10_1', 10),
    'sp6_2': ([(0, 0, 0), (1, 0, 1)], 'so14_1', 4),
    'sp8_3': ([(0, 0, 0, 0), (1, 0, 1, 0), (0, 0, 0, 3), (1, 0, 1, 1)], 'so27_1', 4),
    'so7_5': ([(0, 0, 0), (1, 0, 2), (1, 0, 4), (3, 1, 0)], 'so21_1', 4),
    'sp4_12': ([(0, 0), (2, 3), (6, 0), (4, 4), (4, 4), (2, 7), (8, 1), (8, 3), (0, 12), (6, 6)], 'e8_1', 1),
    'sl3_21': ([(0, 0), (4, 4), (1, 10), (10, 1), (6, 6), (6, 9), (9, 6), (4, 13), (13, 4), (10, 10), (0, 21), (21, 0)], 'e7_1', 2),
}


def load(nm):
    with open(os.path.join(QG, nm + '.pkl'), 'rb') as f:
        return pickle.load(f)


def invertibles(N, du):
    r = N.shape[0]
    inv = [g for g in range(r) if N[g, du[g]].sum() == 1]
    return inv


def mult_group(N, inv):
    tab = {}
    for g in inv:
        for h in inv:
            cs = np.nonzero(N[g, h])[0]
            assert len(cs) == 1
            tab[(g, h)] = int(cs[0])
    return tab


def subgroups(inv, tab):
    subs = set()
    for gens in itertools.chain(itertools.combinations(inv, 1), itertools.combinations(inv, 2)):
        S = {0} | set(gens)
        ch = True
        while ch:
            ch = False
            for a in list(S):
                for b in list(S):
                    c = tab[(a, b)]
                    if c not in S:
                        S.add(c); ch = True
        subs.add(frozenset(S))
    return sorted(subs, key=len)


def fr(x):
    return f"{x.numerator}/{x.denominator}"


def analyse(nm, label, a, rec, D_C_lo, D_C_hi, dimbounds, out, stab=None):
    N = rec['N']
    r = N.shape[0]
    hs = [Fr(h) for h in rec['hs']]
    dims = rec['dims']
    dimA_lo = sum(a[i] * dimbounds[i][0] for i in range(r) if a[i])
    dimA_hi = sum(a[i] * dimbounds[i][1] for i in range(r) if a[i])
    t0 = time.time()
    S = summarize(N, a, dims, hs, D_C_lo, D_C_hi, dimA_lo, dimA_hi, stab=stab)
    atoms = S['atoms']
    k = len(atoms)
    nS = S['nS']
    lab = rec['labels']
    res = dict(cat=nm, algebra=label, A=[lab[i] for i in range(r) if a[i]], resolved=S['resolved'],
               n_simple=nS, block_norms=[int(n) for n in S['norms'][nS:]], blockn=S['blockn'][nS:],
               r_lo=S['r_lo'], r_ub=S['r_ub'], Mlo=S['Mlo'], Mub=S['Mub'],
               D_lo=fr(S['D_lo']), D_hi=fr(S['D_hi']), D_float=float(S['D_lo']))
    c_ub = S['r_ub'] - 2 + S['Mub'] ** 2 + S['Mub']
    res['slack_lo'] = fr(S['D_lo'] - c_ub)
    res['slack_lo_float'] = float(S['D_lo'] - c_ub)
    loc = [i for i in range(k) if S['local'][i]]
    Dl_lo = D_C_lo / (dimA_hi ** 2)
    rl_ub = sum(int(S['norms'][i]) for i in loc)
    T = S['T']
    Ml_ub = 0
    for i in loc:
        for j in loc:
            for l in loc:
                v = T[i][j][l]
                if i >= nS or j >= nS or l >= nS:
                    v = v // max(S['blockn'][t] for t in (i, j, l))
                Ml_ub = max(Ml_ub, v)
    res['local'] = dict(n_atoms=len(loc), r_ub=rl_ub, Mub=Ml_ub, D_lo=fr(Dl_lo), D_float=float(Dl_lo),
                        slack_lo_float=float(Dl_lo - (rl_ub - 2 + Ml_ub ** 2 + Ml_ub)),
                        slack_lo=fr(Dl_lo - (rl_ub - 2 + Ml_ub ** 2 + Ml_ub)))
    for i in loc:
        for j in loc:
            for l in range(k):
                if T[i][j][l] and l not in loc:
                    raise RuntimeError('local not closed')
    res['atom_content'] = [{str(lab[x]): v for x, v in cont.items()} for cont in S['content']]
    res['atom_dims'] = S['adims']
    res['T'] = np.array(T, dtype=np.int64)
    res['local_atoms'] = loc
    if S['resolved']:
        Ta = res['T']
        assert Ta[0].tolist() == np.eye(k, dtype=np.int64).tolist()
        du = dual_of(Ta)
        check_fusion(Ta, du)
        vd = np.array(S['adims'])
        b = budget(Ta, du, v_float=vd)
        res['ring_check'] = dict(D_lo=fr(b['D_lo']), D_hi=fr(b['D_hi']), M=b['M'], r=b['r'],
                                 slack_lo=fr(b['slack_lo']), slack_float=b['slack_float'],
                                 selfdual_XXX=b['selfdual_XXX'], argmax=b['argmax'])
        assert b['D_hi'] >= S['D_lo'] and b['D_lo'] <= S['D_hi'], 'D mismatch'
        assert b['M'] == S['Mub'] and b['r'] == S['r_ub']
        subs = []
        for SS in all_subcats(Ta):
            SS = sorted(SS)
            bb = budget(restrict(Ta, SS), v_float=vd[SS])
            subs.append(dict(S=SS, r=bb['r'], M=bb['M'], D_lo=fr(bb['D_lo']), D_hi=fr(bb['D_hi']),
                             D_float=bb['D_float'], slack_lo=fr(bb['slack_lo']), slack_float=bb['slack_float'],
                             local=all(S['local'][i] for i in SS), selfdual_XXX=bb['selfdual_XXX']))
        res['subcats'] = subs
    res['time'] = time.time() - t0
    out.append(res)
    extra = ''
    if S['resolved']:
        m3 = [s for s in res['subcats'] if s['M'] >= 3]
        if m3:
            best = min(m3, key=lambda s: s['slack_float'])
            extra = f" | min subcat slack(M>=3)={best['slack_float']:.6g} (r={best['r']},M={best['M']})"
    print(f"{nm} {label}: resolved={S['resolved']} simples={nS} blocks={res['block_norms']} r in[{S['r_lo']},{S['r_ub']}] "
          f"M in[{S['Mlo']},{S['Mub']}] D~{float(S['D_lo']):.6g} slack_lo~{res['slack_lo_float']:.6g}; "
          f"local: r_ub={rl_ub} Mub={Ml_ub} D~{float(Dl_lo):.6g} slack_lo~{res['local']['slack_lo_float']:.6g}{extra}",
          flush=True)


def run(nm):
    rec = load(nm)
    N = rec['N']
    r = N.shape[0]
    du = rec['dual']
    full = [s for s in rec['subcats'] if s['r'] == r][0]
    D_C_lo, D_C_hi = Fr(full['D_lo']), Fr(full['D_hi'])
    v = [max(1, int(round(x * 2 ** 40))) for x in rec['dims']]
    dimbounds = []
    for i in range(r):
        dimbounds.append(pf_bounds(N[i], v))
    out = []
    inv = invertibles(N, du)
    tab = mult_group(N, inv)
    hs = [Fr(h) for h in rec['hs']]
    for K in subgroups(inv, tab):
        if len(K) == 1:
            continue
        if all(hs[g].denominator == 1 for g in K):
            a = [0] * r
            for g in K:
                a[g] = 1
            stab = {lam: sum(1 for g in K if N[g, lam, lam] == 1) for lam in range(r)}
            analyse(nm, 'simple-current ' + str(sorted(rec['labels'][g] for g in K)), a, rec, D_C_lo, D_C_hi,
                    dimbounds, out, stab=stab)
    if nm in CONF:
        labs, big, Dbig = CONF[nm]
        idx = {w: i for i, w in enumerate(rec['labels'])}
        a = [0] * r
        for w in labs:
            a[idx[w]] += 1
            assert hs[idx[w]].denominator == 1
        analyse(nm, 'conformal ' + big, a, rec, D_C_lo, D_C_hi, dimbounds, out)
    with open(os.path.join(OUT, nm + '.pkl'), 'wb') as f:
        pickle.dump(out, f)


if __name__ == '__main__':
    for nm in sys.argv[1:]:
        run(nm)
