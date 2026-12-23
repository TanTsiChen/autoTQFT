"""Verify Round 22 handoff, evidence, links and preserved Round 21 files."""
import limits
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json, re
import xml.etree.ElementTree as ET
out=Path('results/phys12')
for line in (out/'preserved.sha256').read_text().splitlines():
    h,name=line.split('  ',1)
    assert sha256(Path(name).read_bytes()).hexdigest()==h,name
    print('unchanged',name,h)
def part(name):
    doc=Path(name).read_text()
    if name=='FLAGSHIP_PHYS12.md':return doc
    return doc.split('<a id="round-22"></a>',1)[1].split('<a id="round-21"></a>',1)[0]
docs={f:part(f) for f in ('FLAGSHIP_PHYS12.md','CARDS.md','NOVELTY.md','MODEL.md')}
nc=0
for name,s in docs.items():
    for left,right in [(r'\(',r'\)'),(r'\[',r'\]')]:
        assert s.replace('\\\\','').count(left)==s.count(right),(name,left)
    for url in re.findall(r'\]\(([^)\s]*)\)',s):
        if url.startswith(('http:','https:')):continue
        file,_,frag=url.partition('#')
        path=Path(file or name)
        assert path.is_file(),(name,path)
        if frag:assert 'id="'+frag+'"' in path.read_text(),(path,frag)
        nc+=1
print('local links checked',nc)
marks=re.findall(r'^\*\*B(\d+) · (ALIVE|DEAD|KNOWN)',docs['CARDS.md'],re.M)
msg=Path('final_message.md').read_text()
assert [int(i) for i,m in marks]==list(range(367,383))
assert re.findall(r'^B(\d+) (ALIVE|DEAD|KNOWN)',msg,re.M)==marks
assert len(msg)<4000
print('cards and handoff',Counter(m for i,m in marks),'characters',len(msg))
for gap in ['J/12800','U/51200']:
    assert all(gap in doc for doc in [msg,docs['MODEL.md'],docs['FLAGSHIP_PHYS12.md']])
for name in 'lit more focus read sources index cell independent bounds category satellite columns margin figure'.split():
    z=(out/(name+'.time')).read_text()
    assert 'python exit 0' in z and (out/(name+'.log')).stat().st_size>0
    assert int(re.search(r'Darwin bytes\) (\d+)',z)[1])<1500000000
    assert float(re.search(r'(\d+[.]\d+) real',z)[1])<900
assert 'PROVED NFR' in (out/'category.log').read_text()
assert (out/'columns.log').read_text().count('16384')==2
ET.parse(out/'array.svg')
assert len(list(out.glob('lit[0-9][0-9].json')))==43
print('43 search pages, figure XML, NFR receipt, physical column counts and job limits OK')
