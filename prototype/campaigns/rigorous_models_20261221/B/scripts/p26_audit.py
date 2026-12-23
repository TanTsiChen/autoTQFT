"""Offline consistency checks, in addition to the physical and algebra readers."""
import limits
from pathlib import Path
from hashlib import sha256
import json,re,xml.etree.ElementTree as ET

out=Path('results/phys16')
for record in (out/'before.sha256').read_text().splitlines():
    h,f=record.split(None,1)
    assert sha256(Path(f).read_bytes()).hexdigest()==h
assert Path('final_message.r25.md').read_bytes()==(out/'handoff25.txt').read_bytes()
print('B378, Round 25 flagship and both archived handoffs match prior hashes')
def get(name):
    return Path(name+'.md').read_text().split('<a id="round-26"></a>')[1].split('<a id="round-25"></a>')[0]
docs={n+'.md':get(n) for n in ('MODEL','CARDS','NOVELTY')}
paper='FLAGSHIP_PHYS16.md'
docs[paper]=Path(paper).read_text()
final=Path('final_message.md').read_text()
verdicts=[(str(j),'ALIVE' if j in (445,449,450,451,452) else 'DEAD') for j in range(438,453)]
assert re.findall(r'^\*\*B(\d+) · (ALIVE|DEAD|KNOWN)',docs['CARDS.md'],re.M)==verdicts
assert re.findall(r'^B(\d+) (ALIVE|DEAD|KNOWN)',final,re.M)==verdicts
assert len(final)<4000
for lab in ['B445','B449','B450','B451','B452']:
    assert lab in docs['NOVELTY.md']
print('verdicts',len(verdicts),'handoff characters',len(final))
assert list(map(int,re.findall(r'\\tag\{(\d+)\}',docs[paper])))==list(range(1,18))
local=0
for name,t in docs.items():
    for a,b in [(r'\[',r'\]'),(r'\(',r'\)')]: assert t.count(a)==t.count(b),(name,a)
    assert all(ord(c)>=32 or c in '\t\n' for c in t)
    for m in re.findall(r'\\\[(.*?)\\\]|\\\((.*?)\\\)',t,re.S):
        formula=''.join(m)
        assert formula.count('{')==formula.count('}'),formula
        assert sorted(re.findall(r'\\begin\{(\w+)\}',formula))==sorted(re.findall(r'\\end\{(\w+)\}',formula))
    for ref in re.findall(r'\]\(([^)\s]+)\)',t):
        if ref.startswith(('https://','http://')):continue
        dest,_,anchor=ref.partition('#')
        f=Path(dest or name)
        assert f.is_file() and f.stat().st_size>0,(name,ref)
        if anchor:
            text=f.read_text()
            slugs=[re.sub(r'[^\w\- ]','',s).lower().replace(' ','-') for s in re.findall(r'^#+ (.*)$',text,re.M)]
            assert f'id="{anchor}"' in text or anchor in slugs,(name,ref)
        local+=1
print('local links and anchors',local,'equations 1–17')
for name in (paper,'MODEL.md'):
    for formula in ('200J','5000','360J','49/7344','454/637','1/91','22J'):
        assert formula in docs[name],(name,formula)
assert 't²/(200J)' in final and 'J/5000' in final
ET.parse(out/'exchange.svg')
assert (out/'exchange.png').read_bytes()[:8]==b'\x89PNG\r\n\x1a\n'
for name in ['cell','probe','bounds','independent','lattice','centre','figure']:
    assert 'PASS' in (out/(name+'.log')).read_text()
def contains(file,targets):
    text=(out/(file+'.log')).read_text()
    assert all(t in text for t in targets),file
contains('independent',['440 formal inverses','328 formal inverses','264 formal inverses','2048','976938','961675'])
contains('bounds',['976938','961675','49/7344','1/91','1/5000','1/9000'])
contains('lattice',['65536','8192','32 words','16 words'])
contains('centre',['40 orbits 22','21400','736'])
receipt=json.loads((out/'centre_receipt.json').read_bytes())
assert receipt['centre_subcategory']['simple_objects']==22
assert receipt['computational_coordinate_binding']['scalar_coordinates']==37088
assert len(list(out.glob('lit*.json')))==44
contains('index',['32 2 0 313 245 []','12 0 12 180 179 []'])
print('endpoints, cluster coverage, complete centre coordinates and all 44 literature pages checked')
jobs=[p for p in out.glob('*.time') if p.stem!='audit']
secs=mem=0
for p in jobs:
    log=p.read_text()
    if p.stem=='lit_first':
        assert len(p.with_suffix('.log').read_text().splitlines())==12
    else:
        assert 'python exit 0' in log,p
    secs=max(secs,1+int(re.search(r'(\d+)\.\d+ real',log)[1]))
    mem=max(mem,int(re.search(r'maximum RSS \(Darwin bytes\) (\d+)',log)[1]))
    for s in re.findall(r'raster RSS (\d+)',p.with_suffix('.log').read_text()):
        mem=max(mem,int(s))
assert secs<=900 and mem<1500000000
print('timed logs before audit',len(jobs),'largest wall ceiling seconds',secs,'peak individual RSS',mem)
print('PASS R26 release checks')
