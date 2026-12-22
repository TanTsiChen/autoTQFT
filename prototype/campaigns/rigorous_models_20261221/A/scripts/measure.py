"""Resource accounting in case Darwin time -l cannot read kern.clockrate."""
import atexit
import json
import resource
import signal
import sys
import time

def begin():
    start = time.monotonic()
    signal.alarm(840)
    def finish():
        r = resource.getrusage(resource.RUSAGE_SELF)
        c = resource.getrusage(resource.RUSAGE_CHILDREN)
        print(json.dumps(dict(script=sys.argv,wall_seconds=time.monotonic()-start,
                self_peak_rss_bytes=r.ru_maxrss,child_peak_rss_bytes=c.ru_maxrss,platform=sys.platform)),file=sys.stderr,flush=True)
    atexit.register(finish)
