"""Check the last two braidings using an already complete positive fusion proof."""
from pathlib import Path
import hashlib,json,os,subprocess,sys
from autotqft.evidence import category_record as R
run=Path(__file__).resolve().parents[1]
source=Path(os.environ['ANYONWIKI_SCALAR_RECOVERY'])
prior=run.parent/'supplemental-shard-2'
qualification=run.parent/'parallel-tail-02'
for name in ('results','logs'):(run/name).mkdir(exist_ok=True)
for name in ('inventory.json','source-manifest.json'):(run/name).write_bytes((source/name).read_bytes())
manifest=json.loads((run/'source-manifest.json').read_text())
for path,sha in manifest['files'].items():
    assert hashlib.sha256((Path(os.environ['AUTOTQFT_SOURCE_ROOT'])/path).read_bytes()).hexdigest()==sha
# Reopen the completed qualification of this unchanged backend and thread count.
for row in json.loads((qualification/'controls.json').read_text()):
    record=R.reopen(qualification/'results'/(row['name']+'-CATEGORY.json'))
    assert record.outcome==row['expected']==row['outcome']
    assert hashlib.sha256(record.raw).hexdigest()==row['record_sha256']
    assert record.body['runtime']['equation_thread_capacity']==8
    assert all(hashlib.sha256(raw).hexdigest()==manifest['files'][name] for name,raw in record.sources.items())
groups=[]
for group in json.loads((source/'prepared.json').read_text())['groups']:
    members=[r for r in group['members'] if r['id'].startswith('FR_6_1_0_18__cat_1_')]
    if members:groups.append(dict(group,members=members))
assert len(groups)==1 and len(groups[0]['members'])==2
parent=R.reopen(prior/'results'/groups[0]['nf_id']/R.FILE)
assert parent.scope=='NF' and parent.outcome=='PROVED'
assert hashlib.sha256(parent.input_bytes).hexdigest()==groups[0]['nf_id']
assert all(hashlib.sha256(raw).hexdigest()==manifest['files'][name] for name,raw in parent.sources.items())
(run/'prepared.json').write_text(json.dumps({'groups':groups,'positions':groups[0]['members']},separators=(',',':'))+'\n')
env=dict(os.environ,ANYONWIKI_RECHECK_RUN=str(run),JULIA_NUM_THREADS='8',
         OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',
         ANYONWIKI_PRIOR_RESULT_ROOTS=json.dumps([str(prior/'results')]))
with (run/'logs/verification.log').open('x') as log:
    subprocess.run([sys.executable,str(run/'sources/recheck_retained.py'),'verify','--workers','1'],
                   env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
print(json.dumps(json.loads((run/'results.json').read_text())['summary']),flush=True)
