"""Offline receipt, cross-file, timing and continuity checks for Round 28."""
import measure
measure.begin()
from pathlib import Path
from hashlib import sha256
import re,json

def r(tag):
    return Path('results/phys17_'+tag)
def digest(path):
    return sha256(path.read_bytes()).hexdigest()
def body(name):
    return Path(name).read_text()
def check_records(tag):
    assert r(tag+'.exit').read_text().strip()=='0'
    lines=r(tag+'.time').read_text().splitlines()
    record,=[json.loads(v) for v in lines if v.startswith('{')]
    elapsed,=[float(v.split()[0]) for v in lines if re.search(r'\breal\s+[\d.]+\s+user\b',v)]
    peak=sum(record[n] for n in ('self_peak_rss_bytes','child_peak_rss_bytes'))
    assert peak<1500000000 and max(elapsed,record['wall_seconds'])<900
    return peak,max(elapsed,record['wall_seconds'])

assert digest(Path('FLAGSHIP_PHYS14.md'))=='cd692211008ab2f21ee58f39732524f7c2057a83002729391ca4439ebf5fee54'
assert digest(Path('final_message.r27.md'))=='31ab432fe979cc7a87a72f1a82a93e01e0543f1b8db7bdcaea157886cc8b08f7'
for tag,n in (('phys16',9),('phys17',11)):
    lines=body('results/'+tag+'_outputs.sha256').splitlines()
    assert len(lines)==n
    for line in lines:
        expected,f=line.split()
        assert digest(Path(f))==expected
    print(tag,n,'output hashes verified')
tags='check_contact uniform independent tori category release coverage figure'.split()
for tag in tags:
    assert r(tag+'.log').read_bytes()==r(tag+'_replay.log').read_bytes()
for name,tests in [('offline',[t+suffix for t in tags for suffix in ('','_replay')]),
                  ('literature','lit extra cross sources more cached stability bibliography retry'.split())]:
    a=list(map(check_records,tests))
    print(name,len(a),'receipts, max self+child RSS',max(t[0] for t in a),'bytes, max duration',max(t[1] for t in a))
for tag,tests in {
    'check_contact':['Three 48-dimensional Hermitian force checks'],
    'independent':['positive 63 pivots','Strong distance, path count 8 56','(0, 216), (1, 216), (2, 216)',
                   'at assumed 1000 and trial upper 1016 7036','independent checks passed'],
    'category':['20736','PROVED NFR','orbits 8'],
    'release':['second coefficient','filter, flow','127 3969'],
    'uniform':['7592881178/2164702243937','trial price upper millionths 4261','states 63 occupied edges 133'],
    'coverage':['36 responses 36 rows 152 distinct 132'],
    'tori':['three-square minimum verified','trit rank 78 states before common inversion 9'],
}.items():
    assert all(z in r(tag+'.log').read_text() for z in tests)
p=body('FLAGSHIP_PHYS15.md')
c=body('CARDS.md').split('## Round 28 ·')[-1]
m=body('MODEL.md').split('## Round 27 ·')[0]
lit=body('NOVELTY_PHYS.md').split('## Round 28 ·')[-1]
todo=body('TODO.md').split('## Round 28 ·')[-1]
answer=body('final_message.md')
ids=['A'+str(j) for j in range(457,473)]
assert re.findall(r'^\| (A\d+) \|',c,re.M)==ids
assert re.findall(r'^(A\d+) (?:ALIVE|DEAD|KNOWN)',answer,re.M)==ids and len(answer)<4000
assert '[ ]' not in todo
for title in ('Kugel','Jackeli','Chern and Wu','Yao and Lee','Sørensen','Mögerle','four ternary clocks','A472'):
    assert title in lit
for doc in (m,p,answer):
    assert '7592881178' in doc and '2164702243937' in doc and '16000' in doc
links=0
for doc in (m,c,p,lit):
    assert doc.count('\\[')==doc.count('\\]')
    assert doc.count('\\(')==doc.count('\\)')
    for q in re.findall(r'\]\(([^ )\n]+)\)',doc):
        if q.startswith('http'):continue
        f=q.split('#')[0]
        if f:
            assert Path(f).is_file(),q
            links+=1
        if q.startswith('FLAGSHIP_PHYS15.md#'):
            assert 'id="'+q.split('#')[1]+'"' in p,q
print('PASS previous paper and saved handoff, 16 verdicts,',len(answer),'handoff characters,',links,'local file targets')
print('PASS eight deterministic replays, full evidence hashes, documentation and resource checks')

