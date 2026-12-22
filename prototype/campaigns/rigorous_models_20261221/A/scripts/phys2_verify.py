"""Reverify the rank-fifteen GLM splitting file, as a target, with the frozen NFR kernel."""
import measure
measure.begin()
import os, json, time, hashlib
from pathlib import Path
from autotqft.verification import category
src=Path('../C/results/r4/c57_nfr.json')
dest=Path('results/phys2_swap.spec.json')
if not dest.exists():
    dest.write_bytes(src.read_bytes())
data=dest.read_bytes()
digest=hashlib.sha256(data).hexdigest()
assert digest=='4283216ec29dd280b4898b1b7ce5f30204381cc6f26b6f150de1e75e3e0e6026'
folder=Path('scripts').resolve()
env=dict(os.environ,JULIA_BIN=str(folder/'phys2_guard.sh'), PHYS2_SCRIPT_DIR=str(folder),
         JULIA_NUM_THREADS='1', JULIA_NUM_PRECOMPILE_TASKS='1')
with open('results/phys2_progress.log','wb',buffering=0) as fp:
    r=category.verify(data,braided=True,environment=env,deadline=time.monotonic()+795,progress=fp.write)
print(json.dumps(dict(sha256=digest,outcome=r.outcome,scope=r.scope,checks=r.checks,runtime=r.runtime),indent=2))
assert r.scope=='NFR' and r.outcome=='PROVED'
