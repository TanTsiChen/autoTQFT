"""Continue from immutable indexed candidates, keeping the failed attempt intact."""
from pathlib import Path
import hashlib,json,os,shutil,subprocess,sys,time

run=Path(__file__).resolve().parents[1]
previous=Path(os.environ['ANYONWIKI_PREVIOUS_RUN'])
base=previous.parent
env=dict(os.environ,ANYONWIKI_RECHECK_RUN=str(run),ANYONWIKI_DIR=str(base/'external'),
         AUTOTQFT_SOURCE_ROOT=str(base/'source'),PYTHONPATH=str(base/'source/prototype'),
         JULIA_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',
         MKL_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
for name in ('inputs','results','logs','scratch'):(run/name).mkdir(exist_ok=True)
manifest=json.loads((previous/'source-manifest.json').read_text())
for path,digest in manifest['files'].items():
    assert hashlib.sha256((base/'source'/path).read_bytes()).hexdigest()==digest,path
receipt={}
for name in ('inventory.json','numeric-pairs.json','component-indexed-pairs.json'):
    raw=(previous/name).read_bytes()
    with (run/name).open('xb') as stream:stream.write(raw)
    receipt[name]=hashlib.sha256(raw).hexdigest()
(run/'retained-inputs.json').write_text(json.dumps(receipt,indent=2)+'\n')
(run/'source-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
def execute(name,args):
    print(json.dumps({'phase':name,'status':'started','time':time.time()}),flush=True)
    with (run/'logs'/(name+'.log')).open('x') as log:
        subprocess.run(args,cwd=run,env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
    print(json.dumps({'phase':name,'status':'complete','time':time.time()}),flush=True)
julia=[env['JULIA_BIN'],'--startup-file=no','--project='+env['JULIA_VERIFY_PROJECT']]
execute('proximity',julia+[str(run/'sources/proximity.jl'),str(run/'component-indexed-pairs.json'),
        str(run/'numeric-pairs.json'),str(run/'proximity.json')])
values=json.loads((run/'component-indexed-pairs.json').read_text())
proximity=json.loads((run/'proximity.json').read_text())
for index in proximity['failed_indices']:values['values'][index]=None
with (run/'indexed-pairs.json').open('x') as stream:json.dump(values,stream)
execute('preparation',[sys.executable,str(run/'sources/recheck.py'),'prepare'])
execute('verification',[sys.executable,str(run/'sources/recheck.py'),'verify','--workers','3'])
print(json.dumps(json.loads((run/'results.json').read_text())['summary']),flush=True)
