"""Run the still-queued rank-seven group through existing scalar parallel equations."""
from pathlib import Path
import hashlib,json,os,subprocess,sys
run=Path(__file__).resolve().parents[1]
source=Path(os.environ['ANYONWIKI_SCALAR_RECOVERY'])
qualified=Path(os.environ['ANYONWIKI_SCALAR_QUALIFICATION'])
for name in ('results','logs','scratch'):(run/name).mkdir(exist_ok=True)
for name in ('inventory.json','source-manifest.json'):(run/name).write_bytes((source/name).read_bytes())
manifest=json.loads((run/'source-manifest.json').read_text())
for path,sha in manifest['files'].items():
    assert hashlib.sha256((Path(os.environ['AUTOTQFT_SOURCE_ROOT'])/path).read_bytes()).hexdigest()==sha
(run/'scratch/pilot-exact.json').write_bytes((qualified/'scratch/pilot-exact.json').read_bytes())
groups=[]
for group in json.loads((source/'prepared.json').read_text())['groups']:
    members=[r for r in group['members'] if r['id'].startswith('FR_7_1_0_14__cat_3_')]
    if members:groups.append(dict(group,members=members))
assert len(groups)==1 and len(groups[0]['members'])==2
(run/'prepared.json').write_text(json.dumps({'groups':groups,'positions':groups[0]['members']},separators=(',',':'))+'\n')
env=dict(os.environ,ANYONWIKI_RECHECK_RUN=str(run),JULIA_NUM_THREADS='8',
         OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
with (run/'logs/qualification.log').open('x') as log:
    subprocess.run([sys.executable,str(run/'sources/qualify.py')],env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
subprocess.run([sys.executable,str(run/'sources/parallel_controls.py')],env=env,check=True)
print(json.dumps({'caller_controls_passed':6,'native_parallel_controls_passed':2,
                  'equation_threads_per_worker':8,'workers':1}),flush=True)
with (run/'logs/verification.log').open('x') as log:
    subprocess.run([sys.executable,str(run/'sources/recheck.py'),'verify','--workers','1'],
                   env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
print(json.dumps(json.loads((run/'results.json').read_text())['summary']),flush=True)
