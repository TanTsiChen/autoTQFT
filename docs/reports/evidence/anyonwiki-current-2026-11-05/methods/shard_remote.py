"""Verify newly reconstructed source presentations with the ordinary exact scalar route."""
from pathlib import Path
import collections,hashlib,json,os,subprocess,sys
run=Path(__file__).resolve().parents[1]
shard=int(os.environ['ANYONWIKI_SHARD']);shards=int(os.environ['ANYONWIKI_SHARDS'])
source=Path(os.environ['ANYONWIKI_SCALAR_RECOVERY'])
for name in ('inputs','results','logs'):(run/name).mkdir(exist_ok=True)
for name in ('inventory.json','source-manifest.json','numeric-pairs.json','candidate-indexed-pairs.json','official-indexing.json','official-proposals.json','proximity.json'):
    (run/name).write_bytes((source/name).read_bytes())
manifest=json.loads((run/'source-manifest.json').read_text())
for name,sha in manifest['files'].items():
    assert hashlib.sha256((Path(os.environ['AUTOTQFT_SOURCE_ROOT'])/name).read_bytes()).hexdigest()==sha
full=json.loads((source/'prepared.json').read_text())
base=json.loads((Path(os.environ['ANYONWIKI_PREVIOUS_RUN'])/'prepared.json').read_text())
pending={r['id'] for r in base['positions'] if r.get('outcome')=='INPUT_INCOMPLETE'}
assert len(pending)==43
controls={'FR_1_1_0_1__cat_1_1_1','FR_2_1_0_2__cat_1_1_1','FR_3_1_0_1__cat_1_1_1','FR_5_1_0_4__cat_2_0_1'}
groups=[]
for group in full['groups']:
    members=[r for r in group['members'] if r['id'] in pending|controls]
    if members:
        for r in members:
            if r.get('nfr_input'):assert hashlib.sha256(Path(r['nfr_input']).read_bytes()).hexdigest()==r['nfr_id']
        assert hashlib.sha256(Path(group['nf_input']).read_bytes()).hexdigest()==group['nf_id']
        groups.append(dict(group,members=members))
groups=groups[shard::shards]
(run/'prepared.json').write_text(json.dumps({'groups':groups,'positions':[r for g in groups for r in g['members']]},separators=(',',':'))+'\n')
env=dict(os.environ,ANYONWIKI_RECHECK_RUN=str(run),JULIA_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
with (run/'logs/verification.log').open('x') as log:
    subprocess.run([sys.executable,str(run/'sources/recheck_retained.py'),'verify','--workers','3'],env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
r=json.loads((run/'results.json').read_text());byid={x['id']:x for x in r['positions']}
assert all(byid[c]['outcome']=='PROVED' for c in controls if c in byid)
print(json.dumps(r['summary']),flush=True)
