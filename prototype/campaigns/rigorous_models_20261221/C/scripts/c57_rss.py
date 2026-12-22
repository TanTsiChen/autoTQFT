"""Darwin read-only RSS monitor for our own foreground verifier subprocess."""
import os,sys,ctypes as c
from pathlib import Path
def rss(pid):
    if sys.platform=='darwin':
        p=c.CDLL('/usr/lib/libproc.dylib',use_errno=True)
        buf=(c.c_uint64*12)()
        r=p.proc_pidinfo(pid,4,0,buf,c.sizeof(buf)) # PROC_PIDTASKINFO
        return buf[1] if r>=16 else None
    try: return int(Path('/proc/%d/statm'%pid).read_text().split()[1])*os.sysconf("SC_PAGE_SIZE")
    except OSError: return None
if __name__=='__main__':
    import subprocess,time
    with subprocess.Popen(['/bin/sleep','0.15']) as p:
        time.sleep(.05)
        print('self',rss(os.getpid()),'own child',rss(p.pid))
