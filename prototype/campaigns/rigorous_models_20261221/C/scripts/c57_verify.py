"""Public, full NFR call on the file as written, with a monitored Julia runtime."""
import budget
from pathlib import Path
import os,sys,time,json,hashlib
from autotqft.verification import category
root=Path('results/r4').resolve()
s=Path('scripts').resolve()
assert os.access(s/'c57_julia_guard.sh',os.X_OK)
stem='c57_mirror' if globals().get('conjugate_input',False) else 'c57'
env=dict(os.environ,JULIA_BIN=str(s/'c57_julia_guard.sh'), C57_SCRIPT_DIR=str(s), C57_LOG=str(root/(stem+'_rss.log')), JULIA_NUM_THREADS='1', JULIA_NUM_PRECOMPILE_TASKS='1')
raw=(root/(stem+'_nfr.json')).read_bytes()
with open(root/(stem+'_progress.log'),'w',buffering=1) as p:
    r=category.verify(raw,braided=True,environment=env,deadline=time.monotonic()+800,progress=lambda x:print(x,file=p))
print(json.dumps(dict(sha256=hashlib.sha256(raw).hexdigest(),outcome=r.outcome,scope=r.scope,checks=r.checks,runtime=r.runtime),indent=2))
assert r.scope=='NFR' and r.outcome=='PROVED'
