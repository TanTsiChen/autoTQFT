"""Run both finite GAP enumerations with workspace and RSS ceilings."""
import json
import os
from pathlib import Path
import subprocess
import time
import psutil

ROOT=Path(__file__).resolve().parents[1]
assert os.environ.get('CONDA_DEFAULT_ENV')=='instrMCPdev'
env=os.environ.copy()
env['DYLD_FALLBACK_LIBRARY_PATH']='/opt/homebrew/lib:/usr/lib:'+env['CONDA_PREFIX']+'/lib'
limit=3*1024**3;records=[]
for stem in ('round6_outer','round6_complement_outer'):
    path=ROOT/'results'/(stem+'_gap.log')
    start=time.monotonic();peak=0
    with path.open('w') as log:
        args=[str(ROOT.parent/'K1/gap/bin/gap'),'-A','-q','-b','-l',str(ROOT.parent/'K1/gap/share/gap'),
              '-m','64m','-o','1536m','-K','2048m','scripts/'+stem+'.g']
        p=subprocess.Popen(args,cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT)
        proc=psutil.Process(p.pid)
        while p.poll() is None:
            try:
                rss=proc.memory_info().rss;peak=max(peak,rss)
                if rss>=limit:p.kill();raise RuntimeError('GAP RSS limit')
            except psutil.NoSuchProcess:pass
            time.sleep(.02)
        assert p.returncode==0
    text=path.read_text()
    assert 'PASS ' in text and not any(x in text for x in ('Error,','pre-set memory limit','user interrupt'))
    records.append(dict(script=stem+'.g',peak_rss_bytes=peak,elapsed_seconds=time.monotonic()-start,
                        workspace_limit_bytes=2*1024**3,rss_watchdog_bytes=limit))
out=dict(status='PASS',processes=records)
(ROOT/'results/resources/round6_gap_processes.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out))
