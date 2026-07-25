"""s2_campaign: the BUDGETED S2 certificate campaign driver (closes the registered debt: the
serial s2_certify loop had no per-item budget, so one heavy strata ring stalled a whole campaign
generation for hours).

General-parallelism-rules instantiation (docs/design/ring-pipeline.md):
  rule 3  process-per-ITEM isolation (Singular kernel per process; the budget grain IS the
          process -- a timeout is a kill, never a poisoned in-process state);
  rule 4  disjoint+exhaustive by construction (each input file is one item, submitted once);
  rule 6  single writer: each child writes its OWN fragment (RESULTS_JSONL=<frag>); the driver's
          main thread ALONE appends fragments to the campaign results file as children finish;
  rule 7  row order varies with jobs -- rows are self-identifying, harvest canonicalizes;
  rule 10 campaign isolation: launch from a code snapshot; this driver takes --code so the
          julia it runs is the SNAPSHOT's, never the mutable working tree.

Honest lanes: a budget expiry appends a TIMEOUT_BUDGET row (resumable -- rerun with a bigger
budget; the resume scan treats TIMEOUT rows as not-done).  Resume: items whose key already has a
non-TIMEOUT row in --results are SKIPPED (idempotent relaunch after a generation swap).

Usage:
  python3 s2_campaign.py --mode ring|hex --results <results.jsonl> --code <snapshot-prototype-dir>
                         [--jobs 0] [--budget 1800] <spec.json | dir> ...
Env: JULIA_BIN, JULIA_VERIFY_PROJECT (the julia env), JULIA_DEPOT_PATH / JULIA_SYSIMAGE /
     WITNESS_DIR pass through to children.
"""
import argparse
import concurrent.futures
import json
import os
import subprocess
import sys
import tempfile
import threading
import time

_KEY = {"ring": "ring", "hex": "input", "spine": "ring", "edges": "ring"}
_TKIND = {"ring": "strata", "hex": "hexcert", "spine": "spine_ring_done", "edges": "edges_ring_done"}
_DONEKINDS = {"ring": ("strata",), "hex": ("hexcert",), "spine": ("spine_ring_done",),
              "edges": ("edges_ring_done",)}
_RINGID_MODES = ("spine", "edges")                         # items are RING IDS, not spec files
_SCRIPT = {"spine": "spine_mint.jl", "edges": "spine_edges.jl"}


def _collect(paths):
    out = []
    for p in paths:
        if os.path.isdir(p):
            out += [os.path.join(p, f) for f in sorted(os.listdir(p)) if f.endswith(".json")]
        else:
            out.append(p)
    return out


def _done_keys(results, mode):
    """keys with a terminal (non-TIMEOUT) row already in the campaign results file."""
    done = set()
    if os.path.exists(results):
        for line in open(results):
            if not line.strip():
                continue
            row = json.loads(line)
            if row.get("kind") in _DONEKINDS[mode] and \
                    row.get("status") not in ("TIMEOUT_BUDGET", "CHILD_ERROR", "MEM_BUDGET"):
                k = row.get(_KEY[mode])                    # error rows are RERUNNABLE, like timeouts
                if k:
                    done.add(k)
    return done


_CHILDREN = {}                                             # pid -> key (watchdog registry)
_MEM_KILLED = set()                                        # pids the watchdog terminated
_PEAK_RSS_KB = {}                                          # sampled per-child peak, advisory only
_LOCK = threading.Lock()
_WATCHDOG_POLL_S = 5


def _avail_gb():
    """macOS available memory (free+inactive pages) in GB; None if unparseable."""
    try:
        out = subprocess.run(["vm_stat"], capture_output=True, text=True, timeout=10).stdout
        page = 16384 if "page size of 16384" in out else 4096
        free = inact = 0
        for line in out.splitlines():
            if line.startswith("Pages free:"):
                free = int(line.split()[-1].rstrip("."))
            elif line.startswith("Pages inactive:"):
                inact = int(line.split()[-1].rstrip("."))
        return (free + inact) * page / (1 << 30)
    except Exception:                                      # noqa: BLE001
        return None


def _watchdog(env_gb, floor_gb, admission):
    """rule 9a: per-child RSS envelope -> kill into MEM_BUDGET; global floor -> pause admission."""
    while True:
        time.sleep(_WATCHDOG_POLL_S)
        with _LOCK:
            pids = list(_CHILDREN)
        if pids:
            try:
                out = subprocess.run(["ps", "-o", "pid=,rss=", "-p", ",".join(map(str, pids))],
                                     capture_output=True, text=True, timeout=10).stdout
                for line in out.splitlines():
                    parts = line.split()
                    if len(parts) == 2:
                        pid, rss_kb = int(parts[0]), int(parts[1])
                        with _LOCK:
                            _PEAK_RSS_KB[pid] = max(_PEAK_RSS_KB.get(pid, 0), rss_kb)
                        if env_gb and rss_kb / (1 << 20) > env_gb:
                            with _LOCK:
                                _MEM_KILLED.add(pid)
                            os.kill(pid, 15)
            except Exception:                              # noqa: BLE001
                pass
        if floor_gb:
            a = _avail_gb()
            if a is not None:
                (admission.clear if a < floor_gb else admission.set)()


def run_item(spec, mode, code, budget, julia, project, admission=None):
    """WORKER: one item in its own julia process, fragment sink; returns (key, rows, status).
    ring|hex items are spec FILES for s2_certify; spine items are RING IDS for spine_mint."""
    key = spec if mode in _RINGID_MODES else os.path.basename(spec).replace(".json", "")
    fd, frag = tempfile.mkstemp(suffix=".jsonl", prefix="s2frag_")
    os.close(fd)
    env = dict(os.environ, RESULTS_JSONL=frag)
    cmd = [julia, "--project=%s" % project]
    if os.environ.get("JULIA_SYSIMAGE"):
        cmd += ["-J", os.environ["JULIA_SYSIMAGE"]]
    if os.environ.get("JULIA_HEAP_HINT"):
        cmd += ["--heap-size-hint=%s" % os.environ["JULIA_HEAP_HINT"]]
    if mode in _RINGID_MODES:
        cmd += [os.path.join(code, "jl", _SCRIPT[mode]), spec]
    else:
        cmd += [os.path.join(code, "jl", "s2_certify.jl"), mode, os.path.abspath(spec)]
    status = "OK"
    errtail = ""
    out_s = err_s = ""
    if admission is not None:
        admission.wait()                                   # rule 9a: global floor pauses admission
    proc = subprocess.Popen(cmd, cwd=code, env=env,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    with _LOCK:
        _CHILDREN[proc.pid] = key
    try:
        out_s, err_s = proc.communicate(timeout=budget)
        if proc.pid in _MEM_KILLED:
            status = "MEM_BUDGET"                          # rule 9a honest lane (resumable)
        elif proc.returncode != 0:
            status = "CHILD_ERROR"
            errtail = (err_s or out_s or "")[-400:]        # the diagnosis must survive the child
    except subprocess.TimeoutExpired:
        proc.kill()
        out_s, err_s = proc.communicate()
        status = "TIMEOUT_BUDGET"
    finally:
        with _LOCK:
            _CHILDREN.pop(proc.pid, None)
            peak_rss_kb = _PEAK_RSS_KB.pop(proc.pid, 0)
    rows = []
    if os.path.exists(frag):
        for line in open(frag):
            if line.strip():
                row = json.loads(line)
                if peak_rss_kb:
                    row["sampled_peak_rss_gb"] = round(peak_rss_kb / (1 << 20), 3)
                rows.append(json.dumps(row, sort_keys=True))
        os.unlink(frag)
    if status != "OK":
        combined_tail = ((out_s or "")[-1200:] + "\n" + (err_s or "")[-1200:]).strip()
        errtail = errtail or combined_tail
        row = {_KEY[mode]: key, "kind": _TKIND[mode], "status": status,
               "budget_s": budget, "detail": errtail}
        if peak_rss_kb:
            row["sampled_peak_rss_gb"] = round(peak_rss_kb / (1 << 20), 3)
        rows.append(json.dumps(row, sort_keys=True))
    return key, rows, status


def main():
    ap = argparse.ArgumentParser(description="budgeted S2 certificate campaign driver")
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--mode", required=True, choices=["ring", "hex", "spine", "edges"],
                    help="ring|hex drive s2_certify on spec files; spine|edges drive "
                         "spine_mint/spine_edges on RING IDS")
    ap.add_argument("--results", required=True, help="campaign results.jsonl (single-writer: this driver)")
    ap.add_argument("--code", required=True, help="code SNAPSHOT prototype dir (rule 10: never the working tree)")
    ap.add_argument("--jobs", type=int, default=0, help="0 = mechanical default min(cpu-2, n_items)")
    ap.add_argument("--budget", type=int, default=1800, help="per-item wall-clock budget, seconds")
    ap.add_argument("--mem-envelope-gb", type=float, default=0,
                    help="rule 9a per-child peak-RSS ceiling; breach -> MEM_BUDGET row (0 = off)")
    ap.add_argument("--mem-floor-gb", type=float, default=0,
                    help="rule 9a global available-memory floor; breach pauses admission (0 = off)")
    args = ap.parse_args()
    julia = os.environ.get("JULIA_BIN", "julia")
    project = os.environ.get("JULIA_VERIFY_PROJECT", os.path.join(args.code, "jl"))
    if args.mode in _RINGID_MODES:
        specs = list(args.paths)                           # items ARE ring ids, not files
        done = _done_keys(args.results, args.mode)
        todo = [r for r in specs if r not in done]
    else:
        specs = _collect(args.paths)
        done = _done_keys(args.results, args.mode)
        todo = [s for s in specs if os.path.basename(s).replace(".json", "") not in done
                and json.load(open(s)).get("ring", os.path.basename(s).replace(".json", "")) not in done]
    jobs = args.jobs or max(1, min((os.cpu_count() or 4) - 2, len(todo)))
    print("s2_campaign %s: %d items (%d already done), jobs=%d budget=%ds code=%s"
          % (args.mode, len(todo), len(specs) - len(todo), jobs, args.budget, args.code))
    sys.stdout.flush()
    counts = {}
    t0 = time.time()
    admission = threading.Event()
    admission.set()
    if args.mem_envelope_gb or args.mem_floor_gb:          # rule 9a watchdog (daemon)
        threading.Thread(target=_watchdog,
                         args=(args.mem_envelope_gb, args.mem_floor_gb, admission),
                         daemon=True).start()
    with concurrent.futures.ThreadPoolExecutor(max_workers=jobs) as pool:
        futs = {pool.submit(run_item, s, args.mode, args.code, args.budget, julia, project,
                            admission): s
                for s in todo}
        for fut in concurrent.futures.as_completed(futs):  # main thread ALONE writes the sink
            key, rows, status = fut.result()
            with open(args.results, "a") as fh:
                for r in rows:
                    fh.write(r + "\n")
            counts[status] = counts.get(status, 0) + 1
            print("%-30s %s" % (key, status))
            sys.stdout.flush()
    print("S2 CAMPAIGN %s DONE: %s  (%.1fs)" % (args.mode, json.dumps(counts, sort_keys=True),
                                                time.time() - t0))


if __name__ == "__main__":
    main()
