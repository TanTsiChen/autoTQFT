"""Local foreground resource guard, adapted from Thread A's phys3_guard based on C57.
Pass the original project, sysimage and kernel arguments through unchanged.
"""
import ctypes, os, json, sys, time, subprocess, resource
from pathlib import Path
if sys.platform=='darwin':
    lib=ctypes.CDLL('/usr/lib/libproc.dylib')
    def rss(pid):
        b=(ctypes.c_uint64*12)()
        n=lib.proc_pidinfo(pid,4,0,b,ctypes.sizeof(b))
        return b[1] if n>=16 else 0
else:
    def rss(pid):
        try:return int(Path(f'/proc/{pid}/statm').read_text().split()[1])*os.sysconf('SC_PAGE_SIZE')
        except OSError:return 0
conf=Path.home()/'.julia/juliaup/juliaup.json'
julia='julia'
if conf.exists():
    c=json.loads(conf.read_bytes())
    julia=conf.parent/c['InstalledVersions'][c['InstalledChannels'][c['Default']]['Version']]['BinaryPath']
cmd=[julia,'--heap-size-hint=370M','--threads=1','--gcthreads=1','--compiled-modules=existing','--pkgimages=existing','-O0',*sys.argv[1:]]
start=time.monotonic()
with open(Path(os.environ['D11_SCRIPT_DIR']).parent/'results/r11/verify_rss.log','w',buffering=1) as out:
    with subprocess.Popen(cmd) as child:
        peak=0; last=-10
        while child.poll() is None:
            elapsed=time.monotonic()-start
            n=sum(rss(p) for p in (child.pid,os.getpid(),os.getppid()))
            peak=max(n,peak)
            if elapsed-last>=10:
                print('s=%d resident=%d peak=%d'%(elapsed,n,peak),file=out)
                last=elapsed
            if n>=1360000000 or elapsed>=765:
                print('resource stop',n,elapsed,file=out)
                child.kill()
                child.wait()
                break
            time.sleep(.025)
        print('rc',child.returncode,'peak aggregate sample bytes',peak,'child peak native',resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,file=out)
        sys.exit(max(child.returncode,0) if child.returncode>=0 else 1)
