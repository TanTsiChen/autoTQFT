"""Validate and consume only finished complete field rewrites, not solver state."""
from pathlib import Path
import hashlib,json,os,subprocess,sys
from autotqft.evidence.exact_json import source_bytes
run=Path(__file__).resolve().parents[1];source=Path(os.environ['ANYONWIKI_SCALAR_RECOVERY']);rewriter=Path(os.environ['ANYONWIKI_COMPLETED_REWRITES'])
for name in ('inputs','results','logs'):(run/name).mkdir(exist_ok=True)
for name in ('source-manifest.json','inventory.json'):(run/name).write_bytes((source/name).read_bytes())
manifest=json.loads((run/'source-manifest.json').read_text())
for p,sha in manifest['files'].items():assert hashlib.sha256((Path(os.environ['AUTOTQFT_SOURCE_ROOT'])/p).read_bytes()).hexdigest()==sha
completed={}
for p in sorted((rewriter/'logs').glob('field-*.log')):
 for line in p.read_text().splitlines():
  try:r=json.loads(line)
  except json.JSONDecodeError:continue
  if r.get('outcome')=='EXACT_REWRITE':completed[r['nf_id']]=r
full=json.loads((source/'prepared.json').read_text());groups=[];pairs={}
for g in full['groups']:
 if g['nf_id'] not in completed:continue
 r=completed[g['nf_id']];mapping={}
 for old,new in r['files'].items():
  oldraw=Path(old).read_bytes();newraw=source_bytes(json.loads(Path(new).read_text()));sha=hashlib.sha256(newraw).hexdigest();path=run/'inputs'/(sha+'.json')
  if not path.exists():path.write_bytes(newraw)
  mapping[old]=(str(path),sha)
  pairs[(hashlib.sha256(oldraw).hexdigest(),sha)]={'original':old,'rewritten':str(path),'original_sha256':hashlib.sha256(oldraw).hexdigest(),'rewritten_sha256':sha}
 nfpath,nfid=mapping[g['nf_input']];members=[]
 for old in g['members']:
  if old.get('nfr_input') and old['nfr_input'] not in mapping:continue
  row=dict(old,nf_id=nfid,source_exact_nf_id=old['nf_id'],exact_rewrite={'field_degree':r['field_degree'],'pointwise_binding':'field-binding.json'})
  if old.get('nfr_input'):
   row['source_exact_nfr_id']=old['nfr_id'];row['nfr_input'],row['nfr_id']=mapping[old['nfr_input']]
  members.append(row)
 groups.append({'nf_id':nfid,'nf_input':nfpath,'members':members})
(run/'binding-inputs.local.json').write_text(json.dumps(list(pairs.values())))
(run/'prepared.json').write_text(json.dumps({'groups':groups,'positions':[r for g in groups for r in g['members']]},separators=(',',':'))+'\n')
env=dict(os.environ,ANYONWIKI_RECHECK_RUN=str(run),JULIA_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
with (run/'logs/field-binding.log').open('x') as log:
 subprocess.run([env['JULIA_BIN'],'--startup-file=no','--project='+env['JULIA_VERIFY_PROJECT'],str(run/'sources/bind_field_inputs.jl'),str(run/'binding-inputs.local.json'),str(run/'field-binding.json')],env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
with (run/'logs/verification.log').open('x') as log:
 subprocess.run([sys.executable,str(run/'sources/recheck.py'),'verify','--workers','3'],env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
x=json.loads((run/'results.json').read_text());byid={r['id']:r for r in x['positions']}
for c in ('FR_1_1_0_1__cat_1_1_1','FR_2_1_0_2__cat_1_1_1','FR_3_1_0_1__cat_1_1_1','FR_5_1_0_4__cat_2_0_1'):assert byid[c]['outcome']=='PROVED'
print(json.dumps(x['summary']),flush=True)
