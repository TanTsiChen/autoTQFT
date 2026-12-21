"""Alarm and Darwin self-RSS reporting, even if time -l lacks sysctl access."""
import atexit, json, resource, signal, sys, time
start=time.monotonic()
signal.alarm(835)
@atexit.register
def report():
    print(json.dumps(dict(job=sys.argv,seconds=time.monotonic()-start,
               max_rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,platform=sys.platform)),file=sys.stderr)
