"""Compile the TeX report with a per-process 3 GiB RSS watchdog."""
import json
import os
from pathlib import Path
import subprocess
import time
import resource
import psutil

ROOT=Path(__file__).resolve().parents[1]
env=os.environ.copy()
env['TECTONIC_CACHE_DIR']=str(ROOT/'results/qa/cache')
env['TECTONIC_CONFIG_DIR']=str(ROOT/'results/qa/config')
limit=3*1024**3
started=time.monotonic();peak=0;live_monitor=True
with (ROOT/'results/qa/round7_compile.log').open('w') as log:
    p=subprocess.Popen([str(ROOT/'results/qa/tools/tectonic'),'-X','compile',
        '--outdir','results/qa','--keep-logs','K14_REPORT.tex'],cwd=ROOT,env=env,
        stdout=log,stderr=subprocess.STDOUT)
    proc=psutil.Process(p.pid)
    while p.poll() is None:
        try:
            rss=proc.memory_info().rss;peak=max(peak,rss)
            if rss>=limit:
                p.kill();raise RuntimeError('Report compiler exceeded RSS limit')
        except psutil.NoSuchProcess:pass
        except (psutil.AccessDenied,PermissionError):live_monitor=False
        time.sleep(.02)
    if p.returncode:raise subprocess.CalledProcessError(p.returncode,p.args)
peak=max(peak,resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
assert peak<limit
record=dict(status='PASS',elapsed_seconds=time.monotonic()-started,
            compiler_peak_rss_bytes=peak,rss_watchdog_bytes=limit,
            live_rss_monitor_available=live_monitor)
(ROOT/'results/resources/report_compiler.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps(record))
