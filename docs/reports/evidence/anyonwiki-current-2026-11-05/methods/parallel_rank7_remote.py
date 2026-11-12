"""Use the verifier's existing equation-block parallelism on the slow rank-seven family."""
from pathlib import Path
import hashlib,json,os,subprocess,sys
run=Path(__file__).resolve().parents[1];source=Path(os.environ['ANYONWIKI_SCALAR_RECOVERY']);qualified=Path(os.environ['ANYONWIKI_SCALAR_QUALIFICATION'])
for name in ('results','logs','scratch'):(run/name).mkdir(exist_ok=True)
for name in ('inventory.json','source-manifest.json'):(run/name).write_bytes((source/name).read_bytes())
manifest=json.loads((run/'source-manifest.json').read_text())
for path,sha in manifest['files'].items():assert hashlib.sha256((Path(os.environ['AUTOTQFT_SOURCE_ROOT'])/path).read_bytes()).hexdigest()==sha
(run/'scratch/pilot-exact.json').write_bytes((qualified/'scratch/pilot-exact.json').read_bytes())
full=json.loads((source/'prepared.json').read_text());groups=[]
for g in full['groups']:
 members=[r for r in g['members'] if r['id'].startswith('FR_7_1_0_17__')]
 if members:groups.append(dict(g,members=members))
assert len(groups)==4 and sum(len(g['members']) for g in groups)==8
(run/'prepared.json').write_text(json.dumps({'groups':groups,'positions':[r for g in groups for r in g['members']]},separators=(',',':'))+'\n')
env=dict(os.environ,ANYONWIKI_RECHECK_RUN=str(run),JULIA_NUM_THREADS='4',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
with (run/'logs/qualification.log').open('x') as log:
 subprocess.run([sys.executable,str(run/'sources/qualify.py')],env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
print(json.dumps({'parallel_controls_passed':6,'equation_threads_per_worker':4,'workers':4}),flush=True)
with (run/'logs/verification.log').open('x') as log:
 subprocess.run([sys.executable,str(run/'sources/recheck.py'),'verify','--workers','4'],env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
print((run/'results.json').read_text(),flush=True)
