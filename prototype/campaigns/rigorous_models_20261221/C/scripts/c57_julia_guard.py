import os,sys,subprocess,time,resource
from c57_rss import rss
from pathlib import Path
# Invoke the installed default binary directly so we monitor the process doing the work.
import json
base=Path.home()/'.julia/juliaup'
if (base/'juliaup.json').exists():
    info=json.loads((base/'juliaup.json').read_text())
    j=base/info['InstalledVersions'][info['InstalledChannels'][info['Default']]['Version']]['BinaryPath']
else: j=os.environ.get("C57_JULIA","julia")
cmd=[str(j),'--heap-size-hint=370M','--threads=1','--gcthreads=1','--compiled-modules=existing','--pkgimages=existing','-O0',*sys.argv[1:]]
parent=os.getppid()
with open(os.environ['C57_LOG'],'w',buffering=1) as out:
    with subprocess.Popen(cmd) as p:
        peak=0
        last=0
        start=time.monotonic()
        while p.poll() is None:
            t=time.monotonic()-start
            used=sum(rss(i) or 0 for i in (parent,os.getpid(),p.pid))
            peak=max(peak,used)
            if t>=last:
                print('s=%d resident=%d peak=%d'%(t,used,peak),file=out)
                last=t+10
            if used>1360000000 or t>765:
                print('resource stop at',t,used,file=out)
                p.kill()
                p.wait()
                break
            time.sleep(.025)
        print('rc',p.returncode,'peak aggregate sample bytes',peak,'child peak native',resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,file=out)
        sys.exit(p.returncode if p.returncode>=0 else 1)
