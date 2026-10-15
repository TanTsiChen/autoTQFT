#!/usr/bin/env python3
"""Search for higher-indicator certificates (`no_sphericalRealization_of_pairCertM`) for the
open frontier pairs.  Exploratory: everything is re-checked by the Lean kernel.

Strategy per pair: one exponent J, then two, then all candidates (followed by pruning of the
exponents whose coefficients vanish).  Output: JSON lines in
scripts/frontier_data/indicator_certs.jsonl.
"""
import sys, json, itertools, re
from fractions import Fraction as Fr
from multiprocessing import Pool
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import pair_certificate as pc
import pair_certificate_m as pm
import dual_lp


def run(N, k, Js):
    kap, s, f, w, Pg, Pe = pc.data(N, k)
    E = pm.chooseE(Js, [2] + Pg + Pe)
    feats = sorted(set(a + b for a, b in pm.profM(w, Pg, Pe, Js, E)))
    Wm = 2 * N + Fr((N * N - 1) * k * k, 2)
    certs = []
    for (eps, nu, tt) in pc.branches(N):
        m = pc.moment(N, k, f, s, eps, nu, tt) + tuple(Fr(-k * k, 2) for _ in Js)
        if any(sum(a * b for a, b in zip(c, m)) > Wm for c in certs):
            continue
        lam = dual_lp.certify(feats, m, Wm)
        if lam is None:
            return None
        certs.append(tuple(lam))
    return dict(N=N, k=k, kap=kap, s=s, f=f, w=w, Pg=Pg, Pe=Pe, Js=Js, E=E,
                certs=[[str(x) for x in c] for c in certs], nfeat=len(feats))


def search(pair):
    N, k = pair
    kap, s, f, w, Pg, Pe = pc.data(N, k)
    cands = pm.candidates(Pg, Pe)
    if not cands:
        return dict(N=N, k=k, found=False, reason="no exponent avoids a prime of s")
    for J in cands:
        r = run(N, k, [J])
        if r:
            r['found'] = True
            return r
    if len(cands) <= 40:
        for J1, J2 in itertools.combinations(cands, 2):
            r = run(N, k, [J1, J2])
            if r:
                r['found'] = True
                return r
    r = run(N, k, cands)
    if not r:
        return dict(N=N, k=k, found=False, reason="all candidate exponents together infeasible")
    Js = cands
    while True:
        keep = [J for i, J in enumerate(Js) if any(Fr(c[4 + i]) != 0 for c in r['certs'])]
        if len(keep) == len(Js) or not keep:
            break
        r2 = run(N, k, keep)
        if not r2:
            break
        Js, r = keep, r2
    i = 0
    while i < len(Js) and len(Js) > 1:
        trial = Js[:i] + Js[i + 1:]
        r2 = run(N, k, trial)
        if r2:
            Js, r = trial, r2
        else:
            i += 1
    r['found'] = True
    return r


def frontier_pairs():
    txt = open('BUDGET_STATUS.md').read()
    seg = txt[txt.index('LP-feasible frontier pairs with `N, k ≤ 40` (open):'):]
    seg = seg[:seg.index('\n')]
    return [tuple(map(int, m)) for m in re.findall(r'\((\d+),(\d+)\)', seg)] + [(361, 4)]


if __name__ == "__main__":
    pairs = frontier_pairs() if len(sys.argv) < 3 else [(int(sys.argv[1]), int(sys.argv[2]))]
    out = open('scripts/frontier_data/indicator_certs.jsonl', 'a')
    with Pool(7) as pool:
        for r in pool.imap_unordered(search, pairs):
            out.write(json.dumps(r) + "\n")
            out.flush()
            print(r['N'], r['k'], r['found'], r.get('Js'), flush=True)
