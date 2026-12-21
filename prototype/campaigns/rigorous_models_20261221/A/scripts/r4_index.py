"""Index prior successful Atom searches and fresh metadata, preserving failures."""
import measure
measure.begin()
from pathlib import Path
import xml.etree.ElementTree as ET
import json,re
cache={}
for f in sorted(Path('refs').glob('*.xml')):
    if f.stem.startswith('r4_') or not f.with_suffix('.json').exists():continue
    d=json.loads(f.with_suffix('.json').read_bytes())
    if not isinstance(d,dict) or not d.get('query'): continue
    if not re.search('body|local|clock|frustration|hamiltonian|history|gadget|topological order|string.net',d['query'],re.I):continue
    docs=ET.fromstring(f.read_bytes()).findall('{*}entry')
    cache[f.name]=dict(query=d['query'],hits=[(x.findtext('{*}id')," ".join(x.findtext('{*}title').split())) for x in docs])
print('earlier cached queries',len(cache),'records',sum(len(x['hits']) for x in cache.values()))
print('earlier distinct unversioned IDs',len({re.sub('v[0-9]+$','',i) for x in cache.values() for i,y in x['hits']}))
Path('results/r4_cached.json').write_text(json.dumps(cache,indent=2)+'\n')
l=[]
for f in Path('refs').glob('r4_*.json'):
    x=json.loads(f.read_bytes())['results']
    l.extend(a['title'] for a in x)
print('OpenAlex retrievals',len(l),'distinct title strings',len(set(l)))
for title in sorted({y for x in cache.values() for i,y in x['hits']}):
    if re.search('(?i)clock|two.body|two.local|2.local|2.body|parent Hamilton|history state|Fibonacci|non.perturbative|frustration.free',title):print(title)
