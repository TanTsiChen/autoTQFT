"""Generate complete row tables (all spectra/certificates remain in JSON)."""
from pathlib import Path
from collections import Counter
import json
R=Path('results')
def esc(v):return str(v).replace('_',r'\_').replace('&',r'\&')
def table(file,cols,rows):
    text=[r'\begingroup\scriptsize',r'\setlength{\tabcolsep}{3pt}',r'\begin{longtable}{'+('l'+'r'*(len(cols)-1))+r'}',r'\toprule',
          ' & '.join(cols)+r'\\\midrule\endhead']
    text.extend(' & '.join(esc(v) for v in row)+r'\\' for row in rows)
    text.extend([r'\bottomrule\end{longtable}',r'\endgroup'])
    (R/file).write_text('\n'.join(text)+'\n')

a=json.loads((R/'exceptional.json').read_text())
table('exceptional_table.tex',['Operation','$r_C$','$r_D$','$Z_2(C)$','$Z_2(D)$','$\\Delta_0$','$T$'],
      [[x['name'],x['parent_rank'],x['child_rank'],x['Z_parent'][1],x['Z_child'][1],x['cross_g1_to_g3'][0],x['certificate']['tail_T']] for x in a])
a=json.loads((R/'group_centres.json').read_text())
table('group_table.tex',['Parent / quotient','$|H|$','$|N|$','$a$','$r_C$','$r_D$','$Z_2(D)$','$\\Delta_0$','$T$'],
      [[x['group']+' / '+x['child_group'],x['H_order'],x['N_order'],x['algebra_dimension'],x['parent_rank'],x['child_rank'],x['Z_child'][1],x['cross_g1_to_g3'][0],x['certificate']['tail_T']] for x in a])
a=json.loads((R/'diagonals.json').read_text())
# Exact ratios at genus one are displayed; huge cross-products stay in JSON.
from fractions import Fraction
rows=[]
for x in a:
    ratio=Fraction(int(x['Z_parent'][1])*x['child_rank'],x['parent_rank']*int(x['Z_child'][1]))
    lower=Fraction((100*ratio.numerator)//ratio.denominator,100)
    rows.append([x['name'],x['parent_rank'],x['child_rank'],x.get('fixed_object_count','--'),str(lower),x['certificate']['tail_T']])
table('diagonal_table.tex',['Operation','$r_C$','$r_D$','Fixed','Exact lower bound','$T$'],rows)
a=json.loads((R/'galois_controls.json').read_text())
table('galois_table.tex',['Operation','$p$','$Z_1(C)$','$Z_2(C)$','$Z_1(D)$','$Z_2(D)$','$T$'],
      [[x['source_operation'],x['exponent'],*x['Z_parent'][:2],*x['Z_child'][:2],x['certificate']['tail_T']] for x in a])
meta={f:len(json.loads((R/(f+'.json')).read_text())) for f in ['exceptional','group_centres','diagonals','galois_controls']}
meta['unitary_records']=meta['exceptional']+meta['group_centres']+meta['diagonals']
meta['subgroup_normal_pairs']=sum(x['normal_pairs'] for x in json.loads((R/'group_enumeration.json').read_text()))
meta['max_tail_T']=max(x['certificate']['tail_T'] for f in ['exceptional','group_centres','diagonals'] for x in json.loads((R/(f+'.json')).read_text()))
(R/'round2_metadata.json').write_text(json.dumps(meta,indent=2)+'\n')
print(meta)
