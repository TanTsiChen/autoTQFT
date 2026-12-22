"""Reproduce the Round 9 literature index from arXiv feeds retained by the lit.py client."""
import json, re, measure
from pathlib import Path
measure.begin()
queries, papers, hits = [], {}, {}
for n in range(43):
    src = Path(f'refs/r9_lit_{n:02d}.json')
    data = json.loads(src.read_bytes())
    rows = data['rows']
    assert data['method']=='arxiv' and len(rows)<=data['limit']==100
    queries.append((n,len(rows),data['query']))
    for row in rows:
        key = re.sub(r'v\d+$','',row['id'].removeprefix('arXiv:'))
        papers.setdefault(key,' '.join(row['title'].split()))
        hits.setdefault(key,set()).add(n)
assert len({x[-1] for x in queries})==43
expr = re.compile(r'frustration.free|ground.state space|2.q?sat|quantum sat|quantum [2k].sat|quantum satisfi|shearer|quantum lov[aá]sz|reduced space|bounded rank|matrix space|singular matrices|rank at most|rank two|upper.rank|quantum marginal|local indistinguish|cleaning lemma|w.state|two.body|two.local|2.local|aklt|aff.leck|valence.bond|bilinear.biquadratic|motzkin|fredkin|history.state|non.perturbative|nonperturbative|gadget|railroad|quantum clock|feynman clock|hamiltonian computer|hamiltonian quantum|hamiltonian simulation|topological order|haagerup|string.net|levin.wen|turaev.viro|fibonacci anyon|quantum double',re.I)
def save(name,header,rows):
    with Path('results/r9_'+name+'.tsv').open('w') as dst:
        print(*header,sep='\t',file=dst)
        for row in rows:print(*row,sep='\t',file=dst)
save('queries',['number','returned','query'],queries)
allrows = [(k,','.join(map(str,sorted(hits[k]))),t) for k,t in papers.items()]
selected = [row for row in allrows if expr.search(row[-1])]
for name,rows in [('titles',allrows),('shortlist',selected)]:
    save(name,['id','queries','title'],rows)
print('queries',len(queries),'raw rows',sum(x[1] for x in queries),'distinct IDs',len(papers),'title filter',len(selected))
print('at cap', [n for n,m,q in queries if m==100],'empty',[n for n,m,q in queries if m==0])
