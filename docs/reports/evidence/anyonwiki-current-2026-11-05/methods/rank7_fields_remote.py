"""Use common-field arithmetic for a selected pending rank-seven subproblem."""
from pathlib import Path
import concurrent.futures,hashlib,json,os,subprocess,sys
from autotqft.evidence.exact_json import source_bytes
run=Path(__file__).resolve().parents[1];source=Path(os.environ['ANYONWIKI_SCALAR_RECOVERY'])
for name in ('inputs','field-inputs','results','logs'):(run/name).mkdir(exist_ok=True)
for name in ('inventory.json','source-manifest.json'):(run/name).write_bytes((source/name).read_bytes())
manifest=json.loads((run/'source-manifest.json').read_text())
for p,sha in manifest['files'].items():assert hashlib.sha256((Path(os.environ['AUTOTQFT_SOURCE_ROOT'])/p).read_bytes()).hexdigest()==sha
full=json.loads((source/'prepared.json').read_text())
controls={'FR_1_1_0_1__cat_1_1_1','FR_2_1_0_2__cat_1_1_1','FR_3_1_0_1__cat_1_1_1','FR_5_1_0_4__cat_2_0_1'}
groups=[]
for g in full['groups']:
 members=[r for r in g['members'] if r['id'] in controls or r['id'].startswith(('FR_7_1_0_14__','FR_7_1_0_17__'))]
 if members:groups.append(dict(g,members=members))
assert len(groups)==11
env=dict(os.environ,ANYONWIKI_RECHECK_RUN=str(run),JULIA_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
julia=[env['JULIA_BIN'],'--startup-file=no','--project='+env['JULIA_VERIFY_PROJECT']]
def execute(name,args):
 with (run/'logs'/(name+'.log')).open('x') as log:subprocess.run(args,env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
 print(json.dumps({'completed_stage':name}),flush=True)
jobs=[]
for n in range(3):
 path=run/('field-batch-'+str(n)+'.json');path.write_text(json.dumps({'groups':groups[n::3]}))
 jobs.append(('field-'+str(n),julia+[str(run/'sources/field_groups.jl'),str(path),str(run),str(run/('field-results-'+str(n)+'.json'))]))
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
 for future in [pool.submit(execute,*job) for job in jobs]:future.result()
rewrites={r['nf_id']:r for n in range(3) for r in json.loads((run/('field-results-'+str(n)+'.json')).read_text())}
selected=[];pairs={}
for group in groups:
 r=rewrites[group['nf_id']]
 assert r['outcome']=='EXACT_REWRITE',r
 mapping={}
 for old,new in r['files'].items():
  oldraw=Path(old).read_bytes();newraw=source_bytes(json.loads(Path(new).read_text()));sha=hashlib.sha256(newraw).hexdigest();path=run/'inputs'/(sha+'.json')
  if not path.exists():path.write_bytes(newraw)
  mapping[old]=(str(path),sha)
  pairs[(hashlib.sha256(oldraw).hexdigest(),sha)]={'original':old,'rewritten':str(path),'original_sha256':hashlib.sha256(oldraw).hexdigest(),'rewritten_sha256':sha}
 nfpath,nfid=mapping[group['nf_input']];members=[]
 for old in group['members']:
  row=dict(old,nf_id=nfid,source_exact_nf_id=old['nf_id'],exact_rewrite={'field_degree':r['field_degree'],'pointwise_binding':'field-binding.json'})
  if old.get('nfr_input'):
   row['source_exact_nfr_id']=old['nfr_id'];row['nfr_input'],row['nfr_id']=mapping[old['nfr_input']]
  members.append(row)
 selected.append({'nf_id':nfid,'nf_input':nfpath,'members':members})
(run/'binding-inputs.local.json').write_text(json.dumps(list(pairs.values())))
(run/'prepared.json').write_text(json.dumps({'groups':selected,'positions':[r for g in selected for r in g['members']]},separators=(',',':'))+'\n')
execute('field-binding',julia+[str(run/'sources/bind_field_inputs.jl'),str(run/'binding-inputs.local.json'),str(run/'field-binding.json')])
execute('verification',[sys.executable,str(run/'sources/recheck.py'),'verify','--workers','3'])
x=json.loads((run/'results.json').read_text());byid={r['id']:r for r in x['positions']};assert all(byid[c]['outcome']=='PROVED' for c in controls)
print(json.dumps(x['summary']),flush=True)
