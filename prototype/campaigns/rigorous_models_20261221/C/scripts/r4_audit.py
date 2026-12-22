"""Offline consistency checks for the C57 deliverables and timed runs."""
import budget
import ast
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import re
import xml.etree.ElementTree as XML

root=Path("results/r4")
def read(p):
    return (root/p).read_text()

cards=Path('CARDS.md').read_text()
earlier,current=cards.split('\n## Round 4\n')
before=re.findall(r'^### (C\d+) · (KNOWN|ALIVE|DEAD)',earlier,re.M)
labels=re.findall(r'^### (C\d+) · [^\n]*? — (KNOWN|ALIVE|DEAD)',current,re.M)
assert [n for n,v in before+labels]==[f'C{i:02d}' for i in range(1,68)]
def lines(t):
    return re.findall(r'^(C\d+) (KNOWN|ALIVE|DEAD)',t,re.M)
assert before==lines(read('handoff_r3.txt'))
message=Path('final_message.md').read_text()
assert lines(message)==labels and len(message)<4000
assert len(labels)>=12
print('C01–51 archived, new cards',len(labels),'one handoff line each, characters',len(message))
count=0
for name in ['FLAGSHIP_C57','MODEL','CARDS','PERMUTATIONS','NOVELTY','FLAGSHIP_C04','COVER','GAP','HAAGERUP']:
    doc=Path(name+'.md')
    md=doc.read_text()
    assert md.count('$$')%2==0,name
    for ref in re.findall(r'\]\(([^)]+)\)',md):
        path,_,anchor=ref.partition('#')
        if '://' in path:continue
        target=Path(path) if path else doc
        assert target.is_file(),(name,ref)
        if target.name=='FLAGSHIP_C57.md' and anchor:
            headings=re.findall(r'^#+ (.+)$',target.read_text(),re.M)
            assert anchor in [re.sub(r'[^\w -]','',s.lower()).replace(' ','-') for s in headings],ref
        count+=1
svg=XML.parse(root/'c57.svg').getroot()
assert svg.tag.endswith('}svg')
ids={v.attrib['id'] for v in svg.iter() if 'id' in v.attrib}
for use in svg.iter('{http://www.w3.org/2000/svg}use'):
    assert use.attrib['href'][1:] in ids
print('local references',count,'cell SVG and internal references valid')
for file in ['FLAGSHIP_C57','MODEL']:
    md=Path(file+'.md').read_text()
    assert '2^{260}' in md and '2^{-209}' in md
    assert 'R0/L1' in md and 'R2/L1' in md
assert '2^260' in message and '2^-209' in message
data=(root/'c57_nfr.json').read_bytes()
digest=sha256(data).hexdigest()
spec=json.loads(data)
assert (len(spec['labels']),len(spec['N']),len(spec['F']),len(spec['R']))==(15,400,17276,371)
assert sum(v=={'rat':[0,1]} for v in spec['F'].values())==408
print('actual NFR bytes',len(data),'sha256',digest)
mirror_raw=(root/'c57_mirror_nfr.json').read_bytes()
mirror=json.loads(mirror_raw)
mirror_hash=sha256(mirror_raw).hexdigest()
assert {k:spec[k] for k in spec if k not in ('cat','F','R')}=={k:mirror[k] for k in mirror if k not in ('cat','F','R')}
def coords(literal):
    if 'rat' in literal:return {0:literal['rat']} if literal['rat'][0] else {}
    return {j:c for j,c in enumerate(literal['coordinates']) if c[0]}
for section in ('F','R'):
    assert spec[section].keys()==mirror[section].keys()
    for key,v in spec[section].items():
        expected={(-k)%32:[(-p if k else p),q] for k,(p,q) in coords(v).items()}
        assert coords(mirror[section][key])==expected
print('conjugate NFR bytes',len(mirror_raw),'sha256',mirror_hash)
for prefix,path,record in [('first/c57','first/c57_verify.txt',digest),('c57','c57_verify.txt',digest),
                           ('c57_mirror','c57_mirror.txt',mirror_hash)]:
    v=json.loads(read(path))
    assert v['sha256']==record and (v['scope'],v['outcome'])==('NFR','PROVED')
    assert [(s['stage'],s['outcome']) for s in v['checks']]==[(k,'PROVED') for k in ['intake','fusion','braiding']]
    stats=[json.loads(ast.literal_eval(s)) for s in read(prefix+'_progress.log').splitlines()]
    for key,n in [('SCALAR_PENTAGON',9915312),('SCALAR_HEXAGON',347160)]:
        assert any(s['phase']==key and s['state']=='RETURNED' and s['completed']==s['total']==n for s in stats)
    assert v['runtime']['equation_thread_capacity']<=2
    mem=read(prefix+'_rss.log')
    measured=re.search(r'rc 0 peak aggregate sample bytes (\d+) child peak native (\d+)',mem)
    assert 'resource stop' not in mem and max(map(int,measured.groups()))<1500000000
    print(prefix,'braided NFR',v['outcome'],'sampled aggregate peak bytes',measured[1])
# The final hash line was relabelled when the same reader gained the variant mode.
def witness(path):
    *rows,last=read(path).splitlines()
    assert last.endswith('category.verify '+digest)
    return rows
assert witness('first/c57_independent.txt')==witness('c57_independent.txt')
for job,twist in [('independent',8),('variant',40)]:
    out=read('c57_'+job+'.txt')
    for token in ['hexagons 36864','pentagon path pairs 1079296',digest,f'L fixed large objects PQ twist squares modulo 64 [{twist}, {twist}]']:
        assert token in out
assert '128 physical columns' in read('c57_open.txt')
assert '16 gauge orbits, all cycle sectors 2176' in read('c57_fibers.txt')
assert '2^-206' in read('c57_bound.txt')
assert read('c57_ribbon.txt').count('81 adjunction counts')==2
assert '32 invisible' in read('c57_paths.txt')
assert read('c57_sew.txt').count('remainder passed')==2
lit=read('r4_lit_audit.txt')
assert 'queries 30 arxiv 28 abs 2' in lit and 'rows 382 distinct 331 excluding stray id 330' in lit
assert len(list(root.glob('lit_*.time')))==30
print('independent paths, second extension, spin and seam checks, exact constants and search ledger present')
jobs=re.search(r'set -- (.*)',Path('scripts/r4run.sh').read_text())[1].split()
assert jobs[-1]=='r4_audit' and len(jobs)==len(set(jobs))
def timed(name):
    raw=read(name+'.time')
    assert 'child completed' in raw and read(name+'.txt').strip(),name
    assert 'Traceback' not in raw
    peak=int(re.search(r'getrusage peak RSS \(bytes\): (\d+)',raw)[1])
    elapsed=Decimal(re.search(r'(\d+\.\d+) real',raw)[1])
    assert peak<1500000000 and elapsed<900
    return peak,elapsed
for name in ['first/c57_verify','first/c57_independent']:
    timed(name)
peaks,times=zip(*(timed(s) for s in jobs[:-1]))
print('offline checks before this audit',len(peaks),'max interpreter RSS bytes',max(peaks),'max seconds',max(times))
print('OK')
