"""Scan the AnyonWiki fusion-ring database (github anyonwiki/AnyonWikiDatabase,
FusionRings/mult*.json): every ring, float pre-screen of the slack, exact
decision (Sturm) for named rings, near misses and violators."""
import os, json, glob, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exact_lib import exact_slack

HERE = os.path.dirname(os.path.abspath(__file__))
rows = []
for f in sorted(glob.glob(os.path.join(HERE, "awfr", "FusionRings", "mult*.json"))):
    d = json.load(open(f))
    data = d['data']
    items = list(data.values()) if isinstance(data, dict) else data
    for it in items:
        N = np.array(it['mult_tab'], dtype=np.int64)
        r = N.shape[0]
        M = int(N.max())
        A = sum(N[a] @ N[a].T for a in range(r)).astype(float)
        D = float(np.linalg.eigvalsh(A).max())
        slack = D - (r - 2 + M * M + M)
        names = {k: v for k, v in (it.get('names') or {}).items() if v}
        cat = (it.get('has_categories_with_props') or {}).get('Fusion')
        rows.append(dict(code=it['anyonwiki_code'], r=r, M=M, D=D, slack=slack,
                         names=names, cat=cat, N=N))
print("rings:", len(rows))
print("ranks:", sorted({z['r'] for z in rows}))
viol = [z for z in rows if z['slack'] < 0]
print("float violators:", len(viol))
named = [z for z in rows if z['names']]
print("named rings:", len(named), " named with M>=2:", sum(1 for z in named if z['M'] >= 2),
      " named with M>=3:", sum(1 for z in named if z['M'] >= 3))
out = []
for z in sorted(rows, key=lambda z: z['slack']):
    if not (z['slack'] < 1.0 or (z['names'] and z['M'] >= 2)):
        continue
    ex = exact_slack(z['N'])
    rec = dict(code=z['code'], r=z['r'], M=z['M'], names=z['names'],
               fusion_cat_flag=(z['cat'][0] if z['cat'] else None),
               exact_sign=ex['sign'], D=ex['D'], slack=ex['slack'],
               slack_float=round(ex['slack_float'], 6))
    out.append(rec)
json.dump(out, open(os.path.join(HERE, "aw_exact.json"), "w"), indent=1)
for rec in out:
    print(rec['code'], 'M=%d' % rec['M'], 'sign', rec['exact_sign'], 'slack', rec['slack'],
          '(%.4f)' % rec['slack_float'], rec['names'], 'flag', rec['fusion_cat_flag'])
