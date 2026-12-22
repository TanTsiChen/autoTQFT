"""Audit offline certificates, supplied links, coverage, and measured resource records."""
import ast, hashlib, json, re
from collections import Counter
from fractions import Fraction as Q
from math import ceil
from pathlib import Path
import measure
measure.begin()
jobs='build pairs check pairs_check gap sharp upper cross termwise category screen'.split()
def path(stem,ext):
    return Path('results')/('r8_'+stem+'.'+ext)
def log(stem):return path(stem,'log').read_text()
def data(stem):return json.loads(path(stem,'json').read_bytes())
peak=0;duration=0
for job in jobs:
    assert path(job,'exit').read_text().strip()=='0',job
    measured=path(job,'time').read_text()
    assert ' real ' in measured
    rec,=[json.loads(l) for l in measured.splitlines() if l.startswith('{"script"')]
    elapsed=rec['wall_seconds']
    rss=max(rec['self_peak_rss_bytes'],rec['child_peak_rss_bytes'])
    assert rec['platform']=='darwin' and 0<rss<1500000000 and 0<=elapsed<900
    peak=max(peak,rss);duration+=elapsed
    print(job,elapsed,rss)
book=path('data','sha256').read_text().splitlines()
assert len(book)==7
for line in book:
    h,p=line.split()
    assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h,p
    print('reproduced',p)
for script in ('check','pairs_check','gap','sharp','upper','cross','termwise','category'):
    tree=ast.parse(Path(f'scripts/r8_{script}.py').read_text())
    sources=set()
    for node in ast.walk(tree):
        if isinstance(node,ast.Import):sources.update(x.name for x in node.names)
        if isinstance(node,ast.ImportFrom):sources.add(node.module)
    assert not sources.intersection({'r8_build','r8_pairs'})
    if script in ('check','pairs_check','upper','cross'):
        assert not any(t.startswith('r8_') for t in sources)
for file in ('FLAGSHIP_DIM.md','NOVELTY_DIM.md','CARDS.md','MODEL.md','final_message.md'):
    s=Path(file).read_text()
    if file=='MODEL.md':s=s.split('## Round 7')[0]
    if file=='CARDS.md':s=s.split('## Round 8')[1]
    if file in ('CARDS.md','final_message.md'):
        verdicts=re.findall(r'^(?:\*\*)?A(\d+)(?: · | )(ALIVE|DEAD|KNOWN)',s,re.M)
        assert [int(x[0]) for x in verdicts]==list(range(133,153))
        if file=='CARDS.md':cards=verdicts
        else:assert len(s)<4000 and cards==verdicts
    if file=='FLAGSHIP_DIM.md':
        assert [int(x) for x in re.findall(r'^## (\d+)\.',s,re.M)]==list(range(1,17))
        assert [int(x) for x in re.findall(r'\\tag\{(\d+)\}',s)]==list(range(1,21))
    for p in re.findall(r'\]\(([^)]+)\)',s):
        if not p.startswith(('http','#')):assert Path(p.split('#')[0]).exists(),p
    assert s.count('\\[')==s.count('\\]') and s.count('\\(')==s.count('\\)'),file
print('links, 20 cards, handoff, equation labels and independent decoder imports checked')
H=data('pairs')
assert len(H['coefficients'])==185 and Q(H['constant'])==Q(3073,1024)
assert Counter(row[0] for row in H['terms'])==dict(NZ=1482,T=620,N=348,NN=276,NX=273,E2=189,E1=111,E0=51)
assert data('cell')['clock_qubits']==H['clock']==348 and len(H['terms'])==3350
assert 'distinct sparse pairs 2705 dense 62807 max degree 641' in log('pairs_check')
assert '64 exteriors' in log('check') and '512 strip comparisons passed' in log('check')
assert log('category').count("'outcome': 'PROVED'")==4
assert all('A'+str(i) in log('termwise') for i in range(150,153))
assert data('gap')['denominator']==1511320
G=data('sharp');U=data('upper')
assert ceil(max(Q(G['G']),Q(G['h'])*(Q(G['ring'])+max(Q(G['d0']),Q(G['d1'])))))==G['denominator']==97147
assert len(U['ratios'])==7 and 1//max(map(Q,U['ratios']))==U['denominator']==25325
assert '29601 legal' in log('cross') and '270500 distinct pairs' in log('cross')
assert 'total 706' in log('screen') and 'unique ids 575 shortlist 298' in log('screen')
assert len(path('titles','tsv').read_text().splitlines())==575
assert len(path('shortlist','tsv').read_text().splitlines())==298
assert len(log('screen').splitlines())==43
size=sum(p.stat().st_size for p in Path('.').rglob('*') if p.is_file())
assert size<2000000000
print('thread bytes',size,'offline jobs before audit',len(jobs),'total Python seconds',duration,'largest RSS in bytes',peak)
print('A144 and A146 checked. 1/97147 <= gap/J <= 1/25325. Rank four by the string-net theorem.')
