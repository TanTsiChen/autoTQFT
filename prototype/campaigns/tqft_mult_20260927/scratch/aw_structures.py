"""Identify near-group and near-integral rings in the AnyonWiki database and
report exact slack; used to locate the known categorified members."""
import os, json, glob, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exact_lib import exact_slack

HERE = os.path.dirname(os.path.abspath(__file__))
res = []
for f in sorted(glob.glob(os.path.join(HERE, "awfr", "FusionRings", "mult*.json"))):
    d = json.load(open(f))
    data = d['data']
    items = list(data.values()) if isinstance(data, dict) else data
    for it in items:
        N = np.array(it['mult_tab'], dtype=np.int64)
        r = N.shape[0]
        if r < 2:
            continue
        # near-integral: some rho such that B minus rho is closed under fusion
        for rho in range(1, r):
            others = [a for a in range(r) if a != rho]
            closed = all(N[a, b, rho] == 0 for a in others for b in others)
            if not closed:
                continue
            kappa = int(N[rho, rho, rho])
            S = N[np.ix_(others, others, others)]
            A = sum(S[a] @ S[a].T for a in range(len(others))).astype(float)
            Nint = float(np.linalg.eigvalsh(A).max())
            Nint_r = round(Nint)
            inv = sum(1 for a in others if (N[a] @ N[a].T)[0, 0] == 1 and N[a].sum() == r * 0 + N[a].sum() and np.count_nonzero(N[a]) == r)
            pointed = all(np.count_nonzero(N[a][others][:, others]) == len(others) for a in others)
            res.append(dict(code=it['anyonwiki_code'], r=r, M=int(N.max()), kappa=kappa,
                            N_S=Nint_r, r0=len(others), pointed_S=bool(pointed),
                            k=kappa / Nint_r, Nt=N))
            break
print("near-integral rings in AnyonWiki DB:", len(res))
irr = [z for z in res if z['kappa'] >= z['N_S'] and z['kappa'] > 0]
print("  with kappa >= N (irrational d):", len(irr))
out = []
for z in sorted(res, key=lambda z: (z['r'], z['kappa'])):
    if z['kappa'] % z['N_S'] == 0 and z['kappa'] >= z['N_S'] or z['kappa'] == z['N_S'] - 1 or z['M'] >= 3 and z['kappa'] >= z['N_S']:
        ex = exact_slack(z['Nt'])
        rec = dict(code=z['code'], r=z['r'], M=z['M'], S_pointed=z['pointed_S'], N_S=z['N_S'],
                   r0=z['r0'], kappa=z['kappa'], k=round(z['k'], 4), sign=ex['sign'],
                   D=ex['D'], slack=ex['slack'], slack_float=round(ex['slack_float'], 5))
        out.append(rec)
        print(rec)
json.dump(out, open(os.path.join(HERE, "aw_near_integral.json"), "w"), indent=1)
