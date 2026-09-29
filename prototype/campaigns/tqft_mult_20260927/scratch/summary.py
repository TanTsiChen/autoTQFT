import os, pickle
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
rows = []
nq = 0
for fn in sorted(os.listdir(os.path.join(HERE, 'qg_out'))):
    rec = pickle.load(open(os.path.join(HERE, 'qg_out', fn), 'rb'))
    nm = fn[:-4]
    r = len(rec['labels'])
    for s in rec['subcats']:
        nq += 1
        kind = 'full' if s['r'] == r else 'subcat'
        rows.append(dict(src='QG', nm=nm, kind=kind, r=s['r'], M=s['M'], Mexact=True, slack=float(Fr(s['slack_lo'])),
                         exact=True, D=s['D_float'], cert=Fr(s['slack_lo']) >= 0 or s['M'] <= 2,
                         info=str(s['labels'][:4]) + ('...' if len(s['labels']) > 4 else '')))
post = {(p['nm'], p['algebra']): p for p in pickle.load(open(os.path.join(HERE, 'post_camod.pkl'), 'rb'))}
nca = 0
for fn in sorted(os.listdir(os.path.join(HERE, 'ca_out'))):
    L = pickle.load(open(os.path.join(HERE, 'ca_out', fn), 'rb'))
    nm = fn[:-4]
    for res in L:
        p = post[(nm, res['algebra'])]
        nca += 1
        if res['resolved']:
            for s in res['subcats']:
                kind = 'C_A' if s['r'] == res['ring_check']['r'] else ('C_A^0' if s['local'] and s['r'] == len(res['local_atoms']) else 'C_A-subcat')
                rows.append(dict(src='CA', nm=nm, kind=kind + ' ' + res['algebra'], r=s['r'], M=s['M'], Mexact=True,
                                 slack=float(Fr(s['slack_lo'])), exact=True, D=s['D_float'],
                                 cert=Fr(s['slack_lo']) >= 0 or s['M'] <= 2, info=str(s['S'])))
        else:
            rows.append(dict(src='CA', nm=nm, kind='C_A ' + res['algebra'], r=(res['r_lo'], res['r_ub']),
                             M=(res['Mlo'], min(res['Mub'], p['full']['M_rel'] if p['full']['M_rel'] >= res['Mlo'] else res['Mub'])),
                             Mexact=False, slack=res['slack_lo_float'], exact=False, D=res['D_float'],
                             cert=res['slack_lo_float'] > 0 or p['full']['certified'] or res['Mub'] <= 2, info=''))
            loc = res['local']
            rows.append(dict(src='CA', nm=nm, kind='C_A^0 ' + res['algebra'], r=loc['r_ub'], M=(None, loc['Mub']),
                             Mexact=False, slack=loc['slack_lo_float'], exact=False, D=loc['D_float'],
                             cert=loc['slack_lo_float'] > 0 or p['local']['certified'] or loc['Mub'] <= 2, info=''))
print('QG rings (full+subcats):', nq, ' C_A algebras:', nca, ' total rows:', len(rows))
print('uncertified rows:', [r for r in rows if not r['cert']])


def mval(r):
    return r['M'] if r['Mexact'] else (r['M'][0] or 0)


m3 = [r for r in rows if mval(r) >= 3]
m3.sort(key=lambda r: r['slack'])
print('\nTightest rows with M>=3 (exact M, or lower bound M_lo>=3):')
for r in m3[:25]:
    print(f"  {r['src']} {r['nm']:8s} {r['kind'][:60]:60s} r={r['r']} M={r['M']} D~{r['D']:.6g} slack{'=' if r['exact'] else '>='}{r['slack']:.6g} {r['info'][:60]}")
unres3 = [r for r in rows if not r['exact'] and (r['M'][1] or 0) >= 3]
unres3.sort(key=lambda r: r['slack'])
print('\nUnresolved rows with M_ub>=3 (bounds):')
for r in unres3[:25]:
    print(f"  {r['src']} {r['nm']:8s} {r['kind'][:60]:60s} r={r['r']} M={r['M']} D~{r['D']:.6g} slack>={r['slack']:.6g} cert={r['cert']}")
pickle.dump(rows, open(os.path.join(HERE, 'summary_rows.pkl'), 'wb'))
