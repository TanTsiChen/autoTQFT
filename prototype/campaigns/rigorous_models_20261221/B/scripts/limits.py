"""Report process RSS as a fallback where Darwin sysctl blocks /usr/bin/time -l."""

import atexit
import resource
import signal
import sys


def report():
    print(
        "getrusage self maximum RSS (Darwin bytes)",
        resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        file=sys.stderr,
    )


signal.alarm(840)
atexit.register(report)
