"""Generate LaTeX evidence appendices; never creates summary Markdown."""
from pathlib import Path
import json
R=Path('results')
ops=json.loads((R/'condensations.json').read_text())+json.loads((R/'stress_condensations.json').read_text())
cert={x['example']:x for x in json.loads((R/'all_genus_certificates.json').read_text())}
def esc(x):return str(x).replace('_','\\_').replace('&','\\&').replace('%','\\%').replace('#','\\#').replace('^',r'\textasciicircum{}')
lines=[r'\begin{longtable}{p{.39\linewidth}rrrrl}',
       r'\toprule Operation & $r_C$ & $r_D$ & $Z_2(C)$ & $Z_2(D)$ & Cert.\\\midrule\endhead']
for o in ops:
    c=cert[o['name']]
    typ=('T='+str(c['tail_exponent_T'])) if 'tail_exponent_T' in c else ('prod.' if o['name'].startswith('product_') else 'direct')
    lines.append(esc(o['name'])+' & '+' & '.join(map(str,[o['parent_rank'],o['local_rank'],o['parent_gsd'][1],o['local_gsd'][1]]))+f' & {typ}'+r'\\')
lines += [r'\bottomrule\end{longtable}']
(R/'genus_evidence.tex').write_text('\n'.join(lines)+'\n')
cards=json.loads((R/'cards.json').read_text());rows=next(c for c in cards if c['id']=='A19')['tests']
lines=[r'\begin{longtable}{p{.25\linewidth}rrp{.24\linewidth}p{.23\linewidth}}',
       r'\toprule Category & Rank & FPdim & Endpoint & Witness\\\midrule\endhead']
for r in rows:lines.append(' & '.join(esc(r[k]) for k in ['example','rank','FPdim','endpoint','witness'])+r'\\')
lines += [r'\bottomrule\end{longtable}']
(R/'endpoint_evidence.tex').write_text('\n'.join(lines)+'\n')
shadow=dict(parent='D(S4)',proposed_child='D(C12)',proposed_algebra_dimension=2,
    parent_global_dimension=576,child_global_dimension=144,parent_rank=21,child_rank=144,
    parent_Z2=1851,child_Z2=20736,cross_product=1851*144-21*20736,
    coarse_checks=['dimension quotient a²','ordinary central charge','coprime higher central charges'],
    failed='genus growth ratio',
    evidence='Coarse numerical operation shadow using two genuine centres; NOT a branching-matrix or ring-level algebra certificate.',
    actual_operation='The sign-charge algebra in D(S4) has local category D(A4), not D(C12).')
assert shadow['cross_product']<0
(R/'formal_shadow.json').write_text(json.dumps(shadow,indent=2)+'\n')
print('Exported evidence for',len(ops),'operations and',len(rows),'weakly integral modular records.')
