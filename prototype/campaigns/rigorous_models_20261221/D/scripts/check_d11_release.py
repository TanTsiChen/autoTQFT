"""Read the saved arms back in an independent exponential basis and audit the round's evidence."""
import budget,json,re,hashlib
from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict,Counter
from itertools import product
from xml.etree import ElementTree
o=Path('results/r11')
raw=json.loads((o/'d187.json').read_text())
rows=raw['rows']
for name in ('compensated','balanced'):
    r=json.loads((o/(name+'.json')).read_text())
    assert F(r['ratio'])==F(1,2**(22 if name=='compensated' else 15))
    probes={(u['box'],u['pair']):u['shunt'] for u in r['taps']}
    assert len(probes)==len(r['taps'])==27
    seen=set()
    charges=defaultdict(Counter)
    for a in r['arms']:
        j=a['row']
        assert 0<=j<len(rows)
        x=rows[j]['ports']
        assert [a['source']]+a['read']==x
        assert len(a['wind'])==len(a['read']) and all(v in (-1,1) for v in a['wind'])
        assert a['sign'] in (-1,1)
        ports=[(b,k) for b,_,_,k in a['read']]
        seen.update(ports)
        for mask in product([0,1],repeat=len(ports)):
            n=sum(mask)
            if n%2==0 and ports:continue
            if len(ports)==3 and any(probes[p] and not z for p,z in zip(ports,mask)):continue
            # coefficient in Im prod(c + i*s) after projection to each parity character
            w=a['sign']*(-1)**(n//2)
            for s,z in zip(a['wind'],mask):w*=s**z
            charges[j][mask]+=w
    assert seen==set(probes)
    for j,row in enumerate(rows):
        n=len(row['ports'])-1
        m=(4 if n==3 and name=='balanced' else 1)
        sign=-1 if row['k'] in ('-D',-1) else 1
        assert {k:v for k,v in charges[j].items() if v}=={(1,)*n:m*sign}
    print(name,'saved arms recovered',len(charges),'contact polynomials, no lower products')
assert (o/'cell.png').read_bytes().startswith(b'\x89PNG')
ElementTree.parse(o/'cell.svg')
NFR=Path('../A/results/phys2_swap.spec.json')
digest=hashlib.sha256(NFR.read_bytes()).hexdigest()
r=json.loads((o/'d11_nfr.log').read_text().split('\nPASS ')[0])
assert r['sha256']==digest and r['outcome']=='PROVED' and r['scope']=='NFR'
assert [a['outcome'] for a in r['checks']]==['PROVED']*3
rss=int(re.search(r'rc 0 peak aggregate sample bytes (\d+)',(o/'verify_rss.log').read_text()).group(1))
assert rss<1500000000
checks=['d11_cell','d11_prices','check_d11_cell','check_d11_prices','check_d11_sectors','check_d11_seams',
        'd11_nfr','check_d11_order','check_d11_device','d11_layout']
for k in checks+['search','more','connections','probes','texts']:
    x=json.loads((o/(k+'.time')).read_text().splitlines()[0])
    assert x['max_rss']<1500000000 and x['seconds']<900
    if k in checks:assert (o/(k+'.log')).read_text().rstrip().endswith('PASS scripts/'+k+'.py')
cache=Path('litcache/r11')
print('metadata files',len(list(cache.glob('*.json'))+list(cache.glob('*.xml'))),'PDFs',len(list(cache.glob('*.pdf'))))
print('frozen NFR',digest,'peak sampled bytes',rss)
handoff=Path('final_message.md').read_text()
cards=Path('CARDS.md').read_text().split('## Round 11 ·')[-1]
assert len(handoff)<4000
for v in range(176,190):
    m=re.search(r'^D'+str(v)+r' (ALIVE|DEAD)',handoff,re.M)
    assert m and '**D'+str(v)+' · '+m[1] in cards
count=0
sources=['MODEL.md','FLAGSHIP_PHYS4.md','CARDS.md','NOVELTY_PHYS.md']
for path in sources:
    t=Path(path).read_text()
    if path=='MODEL.md':t=t.split('# Round 10 ·')[0]
    elif path in ['CARDS.md','NOVELTY_PHYS.md']:t=t.split('## Round 11 ·')[-1]
    assert t.count('\\[')==t.count('\\]') and t.count('\\(')==t.count('\\)'),path
    for href in re.findall(r'\]\(([^\)]+)\)',t):
        if href.startswith('http'):continue
        target=href.split('#')[0]
        if target==str(o/"checked.sha256"): continue
        assert target and Path(target).is_file(),href
        count+=1
print('links to existing files',count,'cards 14, handoff characters',len(handoff))
files=[Path(p) for p in sources+['final_message.md','TODO.md']]+sorted(Path('scripts').glob('*d11*'))+sorted(o.glob('*.json'))+[o/'cell.svg',o/'cell.png',NFR]
(o/'checked.sha256').write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+str(p)+'\n' for p in files))
