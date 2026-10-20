"""Use a 3 GiB RSS watchdog and OS resource limits wherever supported."""

import os
import resource
import runpy
import sys
import threading
import time
import json
from pathlib import Path

LIMIT = 3 * 1024**3
for name in ("RLIMIT_DATA", "RLIMIT_RSS"):
    try:
        resource.setrlimit(getattr(resource, name), (LIMIT, LIMIT))
    except (OSError, ValueError):
        pass  # Some managed macOS runtimes reject setrlimit; the watchdog remains.


def monitor():
    while True:
        rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        if sys.platform != "darwin":
            rss *= 1024
        if rss > LIMIT:
            os._exit(91)
        time.sleep(0.05)


threading.Thread(target=monitor, daemon=True).start()
for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"
if len(sys.argv) < 2:
    raise SystemExit("usage: python scripts/resource_guard.py SCRIPT [ARGS...]")
sys.argv = sys.argv[1:]
started = time.monotonic()
try:
    runpy.run_path(sys.argv[0], run_name="__main__")
finally:
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    if sys.platform != "darwin":
        peak *= 1024
    folder = Path(__file__).resolve().parents[1] / "results" / "resources"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / (Path(sys.argv[0]).stem + ".json")).write_text(json.dumps({
        "elapsed_seconds": time.monotonic() - started, "peak_rss_bytes": peak,
        "rss_watchdog_bytes": LIMIT, "script": sys.argv[0]
    }, indent=2) + "\n")
