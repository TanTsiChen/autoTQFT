"""Frozen complete-catalogue calculation, resumed from retained recognition rows."""
from pathlib import Path
import hashlib,json,os,subprocess,sys,time

run=Path(__file__).resolve().parents[1];base=run.parent
env=dict(os.environ,ANYONWIKI_RECHECK_RUN=str(run),ANYONWIKI_DIR=str(base/'external'),
         AUTOTQFT_SOURCE_ROOT=str(base/'source'),PYTHONPATH=str(base/'source/prototype'),
         JULIA_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',
         MKL_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
for name in ('inputs','results','logs','scratch','extension'):(run/name).mkdir(exist_ok=True)
manifest=json.loads((run/'source-manifest.json').read_text())
for path,digest in manifest['files'].items():
    if hashlib.sha256((base/'source'/path).read_bytes()).hexdigest()!=digest:
        raise ValueError('frozen source differs: '+path)
def execute(name,args,environment=env):
    print(json.dumps({'phase':name,'status':'started','time':time.time()}),flush=True)
    with (run/'logs'/(name+'.log')).open('x') as log:
        subprocess.run(args,cwd=run,env=environment,stdout=log,stderr=subprocess.STDOUT,check=True)
    print(json.dumps({'phase':name,'status':'complete','time':time.time()}),flush=True)
python=sys.executable
julia=[env['JULIA_BIN'],'--startup-file=no','--project='+env['JULIA_VERIFY_PROJECT']]
execute('qualification',[python,str(run/'sources/qualify.py')])
execute('recognition',[python,str(run/'sources/recheck.py'),'recognize','--workers','4'])
execute('indexing',julia+[str(run/'sources/index_roots.jl'),str(run/'recognized-pairs.json'),str(run/'baseline-indexed-pairs.json')])
execute('components',[python,str(run/'sources/extend_pairs.py')],
        dict(env,ANYONWIKI_BASE_RUN=str(run),ANYONWIKI_RECHECK_RUN=str(run/'extension')))
execute('component-indexing',julia+[str(run/'sources/index_components.jl'),str(run/'baseline-indexed-pairs.json'),
        str(run/'extension/components.json'),str(run/'component-indexed-pairs.json')])
execute('proximity',julia+[str(run/'sources/proximity.jl'),str(run/'component-indexed-pairs.json'),
        str(run/'numeric-pairs.json'),str(run/'proximity.json')])
values=json.loads((run/'component-indexed-pairs.json').read_text())
proximity=json.loads((run/'proximity.json').read_text())
for index in proximity['failed_indices']:values['values'][index]=None
with (run/'indexed-pairs.json').open('x') as stream:json.dump(values,stream)
execute('preparation',[python,str(run/'sources/recheck.py'),'prepare'])
execute('verification',[python,str(run/'sources/recheck.py'),'verify','--workers','3'])
print((run/'results.json').read_text()[:1200],flush=True)
