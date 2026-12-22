"""Reproducible title and abstract screen of the four search batches."""
from pathlib import Path
import json,re,measure
from collections import Counter
measure.begin()
rows={};sel={};r=Counter()
for kind,ct in [('lit',16),('more',12),('markov',8),('pulse',5)]:
    for i in range(ct):
        z=json.loads(Path(f'refs/r8_{kind}_{i:02}.json').read_bytes())
        print(kind,i,len(z['rows']),z['query'])
        r[kind]+=len(z['rows'])
        for rec in z['rows']:
            code=re.sub(r'v\d+$','',rec['id'])
            title=' '.join(rec['title'].split())
            rows[code]=title
            t=(title+' '+(rec['abstract'] or '')).lower()
            if (kind=='pulse' or re.search(r'(q-?sat|quantum satisf|quantum 2-?sat|motzkin|fredkin|gadget|clock hamiltonian|history[- ]state|pulse clock)',title.lower()) or
                 re.search(r'(two[- ](body|spin|local|qubit)|2[- ](body|local)|frustration[- ]free|non-?perturbativ|qutrit)',t) and
                 re.search(r'(topolog|quantum double|toric|fibonacci|anyon|hamiltonian|quantum code|gadget|quantum satisf)',t)):
                sel[code]=title
print('total',sum(r.values()),r,'unique ids',len(rows),'shortlist',len(sel))
for name,box in [('titles',rows),('shortlist',sel)]:
    Path('results/r8_'+name+'.tsv').write_text(''.join(k+'\t'+v+'\n' for k,v in sorted(box.items())))
pdf=list(Path('refs').glob('r8_*.pdf'))
print('PDF files',len(pdf),'bytes',sum(x.stat().st_size for x in pdf))
