"""Check identical multiplicity-one data through existing native-field matrix equations."""
from pathlib import Path
import hashlib,json,os,subprocess,sys
from autotqft.evidence import category_contract as C,exact_json as J,category_record as R
from autotqft.backends.category_execution import CategoryVerificationSession
run=Path(__file__).resolve().parents[1];source=Path(os.environ['ANYONWIKI_COMPILED_RUN'])
for name in ('inputs','results','logs'):(run/name).mkdir(exist_ok=True)
for name in ('inventory.json','source-manifest.json','field-binding.json'):(run/name).write_bytes((source/name).read_bytes())
manifest=json.loads((run/'source-manifest.json').read_text())
for path,sha in manifest['files'].items():assert hashlib.sha256((Path(os.environ['AUTOTQFT_SOURCE_ROOT'])/path).read_bytes()).hexdigest()==sha
bindings=[];converted={}
def transform(path,braided):
 oldraw=Path(path).read_bytes();oldid=hashlib.sha256(oldraw).hexdigest()
 if oldid in converted:return converted[oldid]
 original=json.loads(oldraw);assert original['indexing']=='scalar@v1' and all(row[3]==1 for row in original['N'])
 out=dict(original,indexing='multiplicity@v2',F={k+'|1|1|1|1':v for k,v in original['F'].items()},R={k+'|1|1':v for k,v in original['R'].items()})
 back=dict(out,indexing='scalar@v1',F={k.rsplit('|',4)[0]:v for k,v in out['F'].items()},R={k.rsplit('|',2)[0]:v for k,v in out['R'].items()})
 assert J.source_bytes(back)==oldraw
 C.validate_complete_spec_v3(out,braided=braided)
 raw=J.source_bytes(out);sha=hashlib.sha256(raw).hexdigest();dest=run/'inputs'/(sha+'.json')
 if not dest.exists():dest.write_bytes(raw)
 bindings.append({'scalar_sha256':oldid,'matrix_sha256':sha,'all_values_unchanged':True})
 converted[oldid]=(str(dest),sha);return converted[oldid]
full=json.loads((source/'prepared.json').read_text());groups=[]
for g in full['groups']:
 nfpath,nfid=transform(g['nf_input'],False);members=[]
 for old in g['members']:
  row=dict(old,nf_id=nfid,matrix_source_nf_id=old['nf_id'])
  if old.get('nfr_input'):
   row['matrix_source_nfr_id']=old['nfr_id'];row['nfr_input'],row['nfr_id']=transform(old['nfr_input'],True)
  row['coordinate_conversion']='Append four F and two R multiplicity indices equal to one; every value is unchanged.'
  members.append(row)
 groups.append({'nf_id':nfid,'nf_input':nfpath,'members':members})
(run/'matrix-binding.json').write_text(json.dumps(bindings,indent=2)+'\n')
(run/'prepared.json').write_text(json.dumps({'groups':groups,'positions':[r for g in groups for r in g['members']]},separators=(',',':'))+'\n')
# Qualify the actual native-field representation before the heavier equations.
fib=next(g for g in groups if any(r['id']=='FR_2_1_0_2__cat_1_1_1' for r in g['members']))
spec=json.loads(Path(fib['nf_input']).read_text());cases=[]
for name in ('positive_fibonacci_NF','zero_nonunit_F','zero_all_F'):
 candidate=json.loads(Path(fib['nf_input']).read_text())
 if name!='positive_fibonacci_NF':
  for key in candidate['F']:
   if name=='zero_all_F' or candidate['unit'] not in key.split('|')[:3]:candidate['F'][key]={'rat':[0,1]}
 cases.append((name,J.source_bytes(candidate),{'positive_fibonacci_NF':'PROVED','zero_nonunit_F':'DISPROVED','zero_all_F':'INPUT_INVALID'}[name]))
env=dict(os.environ,ANYONWIKI_RECHECK_RUN=str(run),JULIA_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
with (run/'logs/controls.log').open('xb',buffering=0) as log:
 with CategoryVerificationSession(environment=env) as session:records=session.verify_many([raw for _,raw,_ in cases],braided=False,progress=log.write)
control_rows=[]
for (name,raw,expected),record in zip(cases,records):
 assert record.outcome==expected,(name,record.checks)
 R.retain(record,run/'results'/(name+'-CATEGORY.json'))
 control_rows.append({'name':name,'expected':expected,'outcome':record.outcome,'record_sha256':hashlib.sha256(record.raw).hexdigest(),'input_sha256':hashlib.sha256(raw).hexdigest(),'checks':record.checks})
(run/'controls.json').write_text(json.dumps(control_rows,indent=2)+'\n');print(json.dumps({'controls_passed':len(control_rows)}),flush=True)
with (run/'logs/verification.log').open('x') as log:
 subprocess.run([sys.executable,str(run/'sources/recheck.py'),'verify','--workers','3'],env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
x=json.loads((run/'results.json').read_text());byid={r['id']:r for r in x['positions']}
for c in ('FR_1_1_0_1__cat_1_1_1','FR_2_1_0_2__cat_1_1_1','FR_3_1_0_1__cat_1_1_1','FR_5_1_0_4__cat_2_0_1'):assert byid[c]['outcome']=='PROVED'
print(json.dumps(x['summary']),flush=True)
