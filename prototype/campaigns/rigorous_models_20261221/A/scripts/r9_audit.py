"""Bookkeeping checks on files, verdicts, measured statuses and offline hashes."""
from pathlib import Path
from collections import Counter
from fractions import Fraction as Q
import json, re, hashlib, measure, os, sys
measure.begin()
def doc(f):return Path(f).read_text()
def result(s,ext='log'):return doc('results/r9_'+s+'.'+ext)
def obj(s):return json.loads(result(s,'json'))
def assert_text(s,words):
    for word in words:assert word in result(s),(s,word)
if not __debug__:raise RuntimeError('Use the standard interpreter with assertions enabled.')
names=re.search(r'set -- ([\w ]+)',doc('scripts/r9_run.zsh'))[1].split()
assert names[-1]=='audit'
resources=[]
for name in names[:-1]:
    assert result(name,'exit').strip()=='0',name
    lines=result(name,'time').splitlines()
    r=json.loads(next(x for x in lines if x.startswith('{')))
    assert r['platform']=='darwin' and r['script'][0]=='scripts/r9_'+name+'.py'
    rss=r['self_peak_rss_bytes']+r['child_peak_rss_bytes']
    assert r['wall_seconds']<900 and rss<1500000000
    resources.append((name,r['wall_seconds'],rss))
assert int(os.environ['OMP_NUM_THREADS'])<=2 and int(os.environ['FLINT_NUM_THREADS'])<=2
print('successful measured jobs',len(resources),'peak bytes',max(x[2] for x in resources),
      'longest seconds',max(x[1] for x in resources))
checks=doc('results/r9_baseline.sha256').splitlines()
assert len(checks)==5
for row in checks:
    digest,filename=row.split()
    assert hashlib.sha256(Path(filename).read_bytes()).hexdigest()==digest,filename
print('identical SHA-256 hashes for all five coefficient and bound files')
f=obj('pairs')
assert len(f['terms'])==1209 and len(f['coefficients'])==58
assert Counter(w[0] for w in f['terms'])=={'T':340,'NN':276,'E2':189,'N':124,'E1':111,'NZ':97,'E0':51,'NX':21}
assert Q(f['constant'])==Q(385,128)
assert obj('gap')['denominator']==89962 and obj('upper')['denominator']==9269
assert obj('general')['H3']['sites']==2172912 and obj('general')['H3']['denominator']==1160376969
assert_text('check',['pairs/cell 1050 degree 92','1836','1161','512 strip comparisons'])
assert_text('cross',['117649','29601','4096'])
assert_text('termwise',['singular star','no tight three-spoke star'])
assert_text('prefix',['4/7','9/14','153','104 per cell'])
assert_text('category',['5 fusion entries','25 fusion entries','Global dimension 5 phi^2'])
assert result('category').count("'PROVED'")==4
assert_text('h3',['1431','46494','36 digon norms'])
assert_text('cartesian',['216 ordered','729 ordered'])
assert_text('hex_check',['256 of 256','324 of 324','895 of 961','terminal rank 2046'])
assert_text('screen',['queries 43 raw rows 861 distinct IDs 754 title filter 257'])
cases=[x for x in result('dimer').splitlines() if x.startswith(('star','trimer'))]
assert len(cases)==64 and all(x.endswith(' 0') for x in cases)
print('physical coefficients, gap interval, H3 coherence, spin and qutrit witnesses passed')
hand=doc('final_message.md')
assert len(hand)<4000
headers=re.findall(r'^(A\d+) (ALIVE|DEAD|KNOWN) ',hand,re.M)
assert [k for k,v in headers]==['A'+str(i) for i in range(153,180)]
cards=doc('CARDS.md').split('## Round 9 ·')[-1]
assert re.findall(r'^\*\*(A\d+) · (ALIVE|DEAD|KNOWN)\.',cards,re.M)==headers
print('handoff length',len(hand),'characters. Verdicts agree',dict(Counter(v for k,v in headers)))
# The verification instructions link to this run's redirected stdout.
sys.stdout.flush()
documents=[doc('FLAGSHIP_DIM2.md'),cards,doc('MODEL.md').split('## Round 8 ·')[0],
           doc('NOVELTY_DIM.md').split('## Round 9 ·')[-1]]
links=0
for i,d in enumerate(documents):
    assert not re.search(r'(?m)^[\[\]]$',d),i
    assert d.count(r'\(')==d.count(r'\)') and d.count(r'\[')==d.count(r'\]'),i
    for link in re.findall(r'\[[^]\n]*\]\(([^)\s]+)\)',d):
        if link.startswith(('https:','http:','#')):continue
        dest=link.split('#')[0]
        assert Path(dest).is_file() and Path(dest).stat().st_size,(i,dest)
        links+=1
print('local link targets checked',links)
print('Round 9 offline checks passed')
