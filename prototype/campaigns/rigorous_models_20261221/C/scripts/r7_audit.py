"""Check the handoff, all saved proofs and resource records, no solver imports."""
import budget
import re,ast,json,hashlib
from decimal import Decimal
from pathlib import Path
from xml.etree import ElementTree as ET
p=Path('results/r7');old=p.parent/'r6'
def read(path):return json.loads(path.read_bytes())
def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
cards=Path('CARDS.md').read_text()
handoff=Path('final_message.md').read_text()
assert re.findall('^### (C[0-9]+) ·',cards,re.M)==['C%02d'%i for i in range(1,113)]
items=re.findall('^### (C[0-9]+) · (ALIVE|DEAD|KNOWN)',cards.split('## Round 7')[1],re.M)
assert len(items)==15 and items==re.findall('^(C[0-9]+) (ALIVE|DEAD|KNOWN)',handoff,re.M)
assert len(handoff)<4000 and len(handoff.encode())<4000 and '240 distinct' in handoff
print('C01 through C112, all 15 Round 7 verdicts consistent, handoff chars',len(handoff))
docs=list(map(Path,('MODEL.md','FLAGSHIP_C9x.md','NOVELTY.md','CARDS.md','PERMUTATIONS.md','final_message.md')))
count=0
for path in docs:
    src=path.read_text()
    assert src.count('$$')%2==0 and '¤' not in src
    for ref in re.findall(r'\]\(([^)]+)\)',src):
        if '://' not in ref and not ref.startswith('#'):
            assert Path(ref.partition('#')[0]).exists(),(str(path),ref)
            count+=1
assert ET.parse(p/'c98.svg').getroot().tag.endswith('svg')
print('all local links',count,'and diagram checked')
for job in ('c98_reader','c98_identify','c98_ribbon','c98_local_reader','c98_spectral_reader'):
    for item in ast.walk(ast.parse(Path('scripts',job+'.py').read_text())):
        if isinstance(item,(ast.Import,ast.ImportFrom)):
            imports=[item.module] if isinstance(item,ast.ImportFrom) else [a.name for a in item.names]
            assert not any(i.startswith(('c98','c8','c6','autotqft')) for i in imports)
print('five independent readers, no construction imports')
cert=read(old/'so3_verify.txt')
assert cert['outcome']=='PROVED' and cert['scope']=='NFR' and all(r['outcome']=='PROVED' for r in cert['checks'])
assert cert['sha256']==digest(old/'so3_nfr.json')
assert 'PROVED by independent module reader' in (p/'c98_reader.txt').read_text()
assert '1225 normalized S' in (p/'c98_ribbon.txt').read_text()
coeff=read(p/'c98_f.json')
assert digest(p/'c98_f.u16')==coeff['sha256'] and (p/'c98_f.u16').stat().st_size==coeff['count']*2==4073008
assert len(coeff['coefficients'])==2048
data=read(p/'c98_modules.json')
assert sum(row[-1]==2 for row in data['N'])==264
assert len(data['R'])==4500 and len(data['splittings'])==3972
assert set(read(p/'c98_to_c83.json'))==set(read(old/'c83_modular.json')['labels'])
print('index-three seed bound to package verdict, labels, f stream and counts checked')
logs='c98_cell c98_diagram c98_local_reader c98_strip c98_bounds c98_certificate c98_spectral_reader c98_cocycle c98_recouple c98_reader c98_identify c98_ribbon c108_handles r7_lit_audit'.split()
peaks=[]
for job in logs:
    t=(p/(job+'.time')).read_text()
    assert (p/(job+'.status')).read_text().strip()=='0' and (p/(job+'.txt')).stat().st_size>0
    assert 'Traceback' not in t
    rss=int(re.search(r'peak RSS \(bytes\): (\d+)',t)[1])
    sec=Decimal(re.search(r'(\d+\.\d+) real',t)[1])
    peaks.append((job,rss,sec))
    assert rss<1500000000 and sec<900
print('jobs',len(logs),'peak RSS bytes',max(peaks,key=lambda r:r[1]),'longest s',max(peaks,key=lambda r:r[2]))
lit=read(p/'r7_lit_index.json')
assert len(lit['queries'])==34 and len(lit['lookup'])==240 and all(r['ok'] for r in lit['queries'].values())
assert set(lit['queries'])=={f.stem[4:] for f in p.glob('lit_*.time')}
assert sum(len(a) for a in lit['lookup'].values())==288
for f in p.glob('lit_*.time'):
    assert Decimal(re.search(r'(\d+\.\d+) real',f.read_text())[1])<900
print('lit queries, records and base IDs',34,288,240)
assert sum(f.stat().st_size for f in Path('.').rglob('*') if f.is_file())<2000000000
files=docs+list(p.glob('*.json'))+[p/'c98_f.u16',p/'c98.svg',p/'handoff_r6.txt',old/'c83_modular.json',old/'so3_nfr.json',old/'so3_verify.txt']
files+=list(Path('scripts').glob('c98*'))+list(Path('scripts').glob('r7_*'))+[Path('scripts/c108_handles.py')]
(p/'r7_hashes.txt').write_text(''.join(digest(f)+'  '+str(f)+'\n' for f in sorted(files)))
print('inventory length',len(files))
