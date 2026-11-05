"""Use a published scalar alphabet as proposals for old numeric coordinates.

No category-code identity or gauge equivalence is assumed. Float matching only
selects proposals; exact root decoding and certified source proximity follow.
"""
from pathlib import Path
import bisect,gzip,hashlib,json,os,zipfile

original=Path(os.environ['ANYONWIKI_ORIGINAL_RUN']);out=Path(os.environ['ANYONWIKI_RECHECK_RUN'])
raw=Path(os.environ['ANYONWIKI_OFFICIAL_ALPHABET']).read_bytes()
decoded=gzip.decompress(raw)
assert hashlib.sha256(decoded).hexdigest()=='b7f550ed28fa976df19fee7b49d5a133f485c91324f322ecf6c7c0ef9f0a131f'
alphabet=json.loads(decoded);entries=sorted(alphabet['entries'],key=lambda r:r['numeric'][0])
abscissae=[r['numeric'][0] for r in entries]
pairs=json.loads((original/'numeric-pairs.json').read_text())
indexed=json.loads((original/'component-indexed-pairs.json').read_text())['values']
lookup={(r['re'],r['im']):i for i,r in enumerate(pairs)}
controls=set();chosen={'FR_1_1_0_1__cat_1_1_1','FR_2_1_0_2__cat_1_1_1','FR_3_1_0_1__cat_1_1_1'}
for source in json.loads((original/'inventory.json').read_text())['records']:
    if source['id'] not in chosen:continue
    with zipfile.ZipFile(Path(os.environ['ANYONWIKI_DIR'])/source['archive']) as archive:
        for name in ('F','R'):
            file=source['files'][name]
            if file is None:continue
            for line in archive.read(file['archive_member']).decode().splitlines():
                row=line.split()
                if row:controls.add(lookup[tuple(row[-2:])])
selected=[i for i,v in enumerate(indexed) if v is None or i in controls];rows=[]
for i in selected:
    pair=pairs[i];re,im=float(pair['re']),float(pair['im']);tolerance=1e-12*max(1,abs(re),abs(im))
    candidates={}
    for row in entries[bisect.bisect_left(abscissae,re-tolerance):bisect.bisect_right(abscissae,re+tolerance)]:
        if abs(row['numeric'][1]-im)<=tolerance:candidates.setdefault(row['qqb_id'],row)
    rows.append({'index':i,'original':pair,'candidates':list(candidates.values()),'control':i in controls})
rows.append({'index':-1,'original':{'re':'2','im':'0'},'candidates':[{'qqb_id':'-1_1__1','numeric':[1,0]}],
             'control':False,'adverse_control':True})
document={'source_commit':alphabet['source_commit'],'source_git_blob':alphabet['source_git_blob'],
          'source_sha256':alphabet['source_sha256'],'projection_sha256':hashlib.sha256(raw).hexdigest(),
          'root_order':'real roots first in increasing order, then nonreal roots lexicographically by real and imaginary parts',
          'controls':sorted(controls),'rows':rows}
(out/'official-proposals.json').write_text(json.dumps(document,separators=(',',':'))+'\n')
print(json.dumps({'selected':len(selected),'controls':len(controls),'with_proposals':sum(bool(r['candidates']) for r in rows[:-1])}),flush=True)
