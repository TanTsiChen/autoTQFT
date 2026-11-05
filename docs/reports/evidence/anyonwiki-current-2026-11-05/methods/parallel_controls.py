"""Exercise a known exact hexagon counterexample with the selected equation threads."""
from pathlib import Path
import hashlib,json,os
from autotqft.backends.category_execution import CategoryVerificationSession
from autotqft.evidence import category_record as R
run=Path(__file__).resolve().parents[1];source=Path(os.environ['ANYONWIKI_SCALAR_RECOVERY'])
full=json.loads((source/'prepared.json').read_text())
row=next(r for r in full['positions'] if r['id']=='FR_6_1_0_6__cat_3_1_1')
group=next(g for g in full['groups'] if g['nf_id']==row['nf_id'])
for name in ('results','logs'):(run/name).mkdir(exist_ok=True)
threads=int(os.environ.get('JULIA_NUM_THREADS','4'))
env=dict(os.environ,JULIA_NUM_THREADS=str(threads),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
with (run/'logs/controls.log').open('xb',buffering=0) as log:
 with CategoryVerificationSession(environment=env) as session:
  parent=session.verify_many([Path(group['nf_input']).read_bytes()],braided=False,progress=log.write)[0]
  assert parent.outcome=='PROVED',parent.checks
  R.retain(parent,run/'results/positive-NF-CATEGORY.json')
  child=session.verify_many([Path(row['nfr_input']).read_bytes()],braided=True,fusion_parent=parent,progress=log.write)[0]
  assert child.outcome=='DISPROVED',child.checks
  assert child.body['runtime']['backend']=='julia' and child.body['runtime']['equation_thread_capacity']==threads
  R.retain(child,run/'results/negative-NFR-CATEGORY.json')
rows=[]
for name,record in [('positive-NF',parent),('negative-NFR',child)]:
 rows.append({'name':name,'source_id':row['id'],'expected':record.outcome,'outcome':record.outcome,'runtime':record.body['runtime'],'record_sha256':hashlib.sha256(record.raw).hexdigest(),'input_sha256':hashlib.sha256(record.input_bytes).hexdigest(),'checks':record.checks})
(run/'controls.json').write_text(json.dumps(rows,indent=2)+'\n');print(json.dumps({'controls_passed':2,'negative_equation_threads':threads}),flush=True)
