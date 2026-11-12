"""Adverse complete-input controls for the retained coefficient-field representation."""
from pathlib import Path
import hashlib,json,os
from autotqft.evidence import category_record as R,exact_json as J
from autotqft.backends.category_execution import CategoryVerificationSession
run=Path(__file__).resolve().parents[1];source=Path(os.environ['ANYONWIKI_COMPILED_RUN'])
prepared=json.loads((source/'prepared.json').read_text())
g=next(g for g in prepared['groups'] if any(r['id']=='FR_2_1_0_2__cat_1_1_1' for r in g['members']))
parent=R.reopen(source/'results'/g['nf_id']/R.FILE);assert parent.outcome=='PROVED'
spec=json.loads(parent.input_bytes);assert 'coefficient_field' in spec
cases=[]
for name in ('zero_nonunit_F','zero_all_F'):
 candidate=json.loads(parent.input_bytes)
 for key in candidate['F']:
  if name=='zero_all_F' or candidate['unit'] not in key.split('|')[:3]:candidate['F'][key]={'rat':[0,1]}
 cases.append((name,J.source_bytes(candidate),'DISPROVED' if name=='zero_nonunit_F' else 'INPUT_INVALID'))
(run/'results').mkdir(exist_ok=True);(run/'logs').mkdir(exist_ok=True)
with (run/'logs/controls.log').open('xb',buffering=0) as log:
 with CategoryVerificationSession(environment=dict(os.environ,JULIA_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')) as session:
  records=session.verify_many([raw for _,raw,_ in cases],braided=False,progress=log.write)
rows=[]
for (name,raw,expected),record in zip(cases,records):
 assert record.outcome==expected,(name,record.checks)
 R.retain(record,run/'results'/(name+'-CATEGORY.json'))
 rows.append({'name':name,'expected':expected,'outcome':record.outcome,'input_sha256':hashlib.sha256(raw).hexdigest(),'record_sha256':hashlib.sha256(record.raw).hexdigest(),'checks':record.checks})
(run/'controls.json').write_text(json.dumps({'source_positive_record_sha256':hashlib.sha256(parent.raw).hexdigest(),'controls':rows},indent=2)+'\n')
print(json.dumps({'controls_passed':len(rows)}),flush=True)
