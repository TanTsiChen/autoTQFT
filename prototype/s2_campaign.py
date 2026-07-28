"""s2_campaign: the isolated, resumable S2 certificate campaign driver.

The original serial s2_certify loop let one heavy strata ring stall a whole
campaign for hours.  A positive per-item wall-clock limit provides an
operational watchdog; ``--budget 0`` disables that limit without changing the
scientific proposition or admission rule.

General-parallelism-rules instantiation (docs/design/ring-pipeline.md):
  rule 3  process-per-ITEM isolation (Singular kernel per process; the budget grain IS the
          process -- a timeout is a kill, never a poisoned in-process state);
  rule 4  disjoint+exhaustive by construction (each input file is one item, submitted once);
  rule 6  single writer: each child writes its OWN fragment (RESULTS_JSONL=<frag>); the driver's
          main thread ALONE appends fragments to the campaign results file as children finish;
  rule 7  row order varies with jobs -- rows are self-identifying, harvest canonicalizes;
  rule 10 campaign isolation: launch from a code snapshot; this driver takes --code so the
          julia it runs is the SNAPSHOT's, never the mutable working tree.

Honest lanes: a budget expiry appends a TIMEOUT_BUDGET row (resumable -- rerun
with a bigger or disabled limit; the resume scan treats operational exits and
uncertified results as not-done). Resume: only items with a certified terminal
row are skipped in the proof-bearing ring/hex modes.

Child output is drained through a pipe and retained only as a bounded in-memory
error tail, so diagnostics do not create an unbounded memory or file-I/O load.

Usage:
  python3 s2_campaign.py --mode ring|hex --results <results.jsonl> --code <snapshot-prototype-dir>
                         [--jobs 0] [--budget 1800] <spec.json | dir> ...
Env: JULIA_BIN, JULIA_VERIFY_PROJECT (the julia env), JULIA_DEPOT_PATH / JULIA_SYSIMAGE /
     WITNESS_DIR pass through to children.
"""
import argparse
import collections
import concurrent.futures
import hashlib
import json
import math
import os
import signal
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


def _unique_object(pairs):
    document = {}
    for key, value in pairs:
        if key in document:
            raise ValueError(
                "duplicate JSON key %r in scientific campaign input" % key)
        document[key] = value
    return document


def _load_item_document(path):
    """Read a spec or legacy KB wrapper without duplicate-member collapse."""
    with open(path, encoding="utf-8") as handle:
        return json.load(
            handle,
            object_pairs_hook=_unique_object,
            parse_constant=lambda value: (
                (_ for _ in ()).throw(
                    ValueError(
                        "non-standard JSON constant %r in campaign input" %
                        value))))


def _collect(paths):
    out = []
    for p in paths:
        if os.path.isdir(p):
            out += [os.path.join(p, f) for f in sorted(os.listdir(p)) if f.endswith(".json")]
        else:
            out.append(p)
    return out


def _done_keys(results, mode, campaign=None, input_bindings=None):
    """Keys with a scientifically terminal row already in the results file."""
    done = set()
    if os.path.exists(results):
        for line in open(results):
            if not line.strip():
                continue
            row = json.loads(line)
            terminal = (
                row.get("kind") in _DONEKINDS[mode] and
                row.get("status") not in
                    ("TIMEOUT_BUDGET", "CHILD_ERROR", "MEM_BUDGET") and
                row.get("attempt_status", "OK") == "OK"
            )
            if mode in ("ring", "hex"):
                terminal = terminal and row.get("certified") is True
            if terminal:
                k = row.get(_KEY[mode])                    # error rows are RERUNNABLE, like timeouts
                if campaign is not None:
                    terminal = (
                        row.get("campaign") == campaign and
                        k in input_bindings and
                        row.get("input_binding") == input_bindings[k]
                    )
                if terminal and k:
                    done.add(k)
    return done


def _validate_governed_results(
        results, mode, campaign, input_bindings):
    """Reject mixed generations before a governed results sink is resumed."""
    if not os.path.exists(results):
        return
    with open(results) as handle:
        for line_number, line in enumerate(handle, 1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except ValueError as exc:
                raise ValueError(
                    "invalid governed result row %d" % line_number) from exc
            if (
                not isinstance(row, dict) or
                row.get("campaign") != campaign
            ):
                raise ValueError(
                    "governed results sink mixes a campaign, target, or input binding")
            key = row.get(_KEY[mode])
            if (
                key not in input_bindings or
                row.get("input_binding") != input_bindings[key]
            ):
                raise ValueError(
                    "governed results sink mixes a campaign, target, or input binding")


def _governed_setup(
        manifest_path, code, repo, specs, snapshot, module):
    """Resolve and bind one exact governed launch before inspecting resume state."""
    campaign = module.campaign_identity(
        manifest_path, snapshot, repo=repo, code_dir=code)
    snapshot_root = os.path.dirname(os.path.realpath(code))
    manifest = module.load_manifest(
        manifest_path, repo=snapshot_root)
    specs = module.validate_spec_paths(
        manifest_path, specs, repo=snapshot_root)
    child_env = module.algorithm_env(manifest)
    bindings = {}
    for path in specs:
        spec_doc = _load_item_document(path)
        key = spec_doc.get("ring")
        if not isinstance(key, str) or not key or key in bindings:
            raise ValueError("governed specs have missing or duplicate ring identities")
        bindings[key] = {
            "spec_sha256": _sha_file(path),
            "n_payload_sha256": module._n_payload_sha(spec_doc),
        }
    return specs, campaign, manifest, child_env, bindings


_CHILDREN = {}                                             # pid -> key (watchdog registry)
_MEM_KILLED = set()                                        # pids the watchdog terminated
_PEAK_RSS_KB = {}                                          # sampled worker-tree peak, advisory only
_LOCK = threading.Lock()
_WATCHDOG_POLL_S = 5
_OUTPUT_TAIL_CHARS = 2400


class _OutputTail:
    """Bounded diagnostic tail; scientific data never travels through stdout."""

    def __init__(self, limit=_OUTPUT_TAIL_CHARS):
        self.limit = limit
        self.parts = collections.deque()
        self.size = 0

    def append(self, text):
        if len(text) >= self.limit:
            self.parts.clear()
            self.parts.append(text[-self.limit:])
            self.size = self.limit
            return
        self.parts.append(text)
        self.size += len(text)
        while self.size > self.limit and self.parts:
            self.size -= len(self.parts.popleft())

    def text(self):
        return "".join(self.parts)[-self.limit:]


def _drain_child_output(stream, tail):
    try:
        for line in stream:
            tail.append(line)
    finally:
        stream.close()


def _timeout_seconds(budget):
    """Translate the CLI's zero sentinel to subprocess' unlimited timeout."""
    return None if budget == 0 else budget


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


def _process_snapshot():
    out = subprocess.run(
        ["ps", "-axo", "pid=,ppid=,rss="],
        capture_output=True, text=True, timeout=10, check=False).stdout
    rows = {}
    for line in out.splitlines():
        parts = line.split()
        if len(parts) == 3 and all(part.isdigit() for part in parts):
            pid, ppid, rss_kb = map(int, parts)
            rows[pid] = (ppid, rss_kb)
    return rows


def _process_tree(root_pid, snapshot=None):
    """Return root and every observed descendant as (pid, depth, RSS KiB)."""
    if root_pid <= 1 or root_pid == os.getpid():
        raise ValueError("refusing an unsafe process-tree root")
    snapshot = _process_snapshot() if snapshot is None else snapshot
    if root_pid not in snapshot:
        return []
    children = {}
    for pid, (ppid, _rss_kb) in snapshot.items():
        children.setdefault(ppid, []).append(pid)
    rows = []
    stack = [(root_pid, 0)]
    seen = set()
    while stack:
        pid, depth = stack.pop()
        if pid in seen or pid not in snapshot:
            continue
        seen.add(pid)
        rows.append((pid, depth, snapshot[pid][1]))
        stack.extend((child, depth + 1)
                     for child in children.get(pid, ()))
    return rows


def _signal_if_present(pid, sig):
    try:
        os.kill(pid, sig)
    except ProcessLookupError:
        pass


def _kill_process_tree(root_pid, snapshot=None):
    """Stop and kill exactly one worker tree."""
    first = _process_tree(root_pid, snapshot)
    depths = {pid: depth for pid, depth, _rss_kb in first}
    for pid, _depth, _rss_kb in sorted(first, key=lambda row: row[1]):
        _signal_if_present(pid, signal.SIGSTOP)
    for pid, depth, _rss_kb in _process_tree(root_pid):
        depths[pid] = max(depths.get(pid, depth), depth)
        _signal_if_present(pid, signal.SIGSTOP)
    depths.setdefault(root_pid, 0)
    for pid, _depth in sorted(
            depths.items(), key=lambda row: row[1], reverse=True):
        _signal_if_present(pid, signal.SIGKILL)


def _watchdog_sample(env_gb):
    snapshot = _process_snapshot()
    with _LOCK:
        roots = list(_CHILDREN)
    for root_pid in roots:
        tree = _process_tree(root_pid, snapshot)
        if not tree:
            continue
        rss_kb = sum(row[2] for row in tree)
        breached = False
        with _LOCK:
            if root_pid not in _CHILDREN:
                continue
            _PEAK_RSS_KB[root_pid] = max(
                _PEAK_RSS_KB.get(root_pid, 0), rss_kb)
            if env_gb and rss_kb / (1 << 20) > env_gb:
                _MEM_KILLED.add(root_pid)
                breached = True
        if breached:
            _kill_process_tree(root_pid, snapshot)


def _watchdog(env_gb, floor_gb, admission):
    """Worker-tree envelope -> MEM_BUDGET; global floor only pauses admission."""
    while True:
        time.sleep(_WATCHDOG_POLL_S)
        try:
            _watchdog_sample(env_gb)
        except Exception:                                  # noqa: BLE001
            pass
        if floor_gb:
            a = _avail_gb()
            if a is not None:
                (admission.clear if a < floor_gb else admission.set)()


def _sha_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def _stamp(row, campaign, operational, input_binding=None):
    for key, value in (
            ("campaign", campaign), ("operational", operational)):
        if key in row and row[key] != value:
            raise ValueError("child row attempted to change governed campaign metadata")
        row[key] = value
    if input_binding is not None:
        if "input_binding" in row and row["input_binding"] != input_binding:
            raise ValueError("child row attempted to change governed input binding")
        row["input_binding"] = input_binding
    return row


def _publish_governed_witnesses(base, key, attempt_root, row_docs):
    """Publish only a certified attempt into the replay root.

    Failed-attempt witness bytes remain under ``attempts`` for diagnosis and
    cannot enter the whole-set replay partition.
    """
    certified = [
        row for row in row_docs
        if row.get("kind") == "strata" and
        row.get("certified") is True and
        row.get("attempt_status") == "OK"
    ]
    if len(certified) != 1:
        return
    refs = {
        stratum["witness"]["file"]: stratum["witness"]["sha256"]
        for stratum in certified[0].get("strata", [])
    }
    source = os.path.join(attempt_root, key)
    if not os.path.isdir(source):
        raise ValueError("certified attempt did not materialize its witness directory")
    actual = {
        os.path.basename(path): _sha_file(path)
        for path in (
            os.path.join(source, name)
            for name in os.listdir(source)
            if name.endswith(".json")
        )
    }
    if actual != refs:
        raise ValueError("certified attempt witness bytes differ from its result references")
    certified_root = os.path.join(base, "certified")
    os.makedirs(certified_root, exist_ok=True)
    destination = os.path.join(certified_root, key)
    if os.path.exists(destination):
        existing = {
            os.path.basename(path): _sha_file(path)
            for path in (
                os.path.join(destination, name)
                for name in os.listdir(destination)
                if name.endswith(".json")
            )
        }
        if existing != refs:
            raise ValueError("a different certified witness set already exists for the item")
        return
    os.replace(source, destination)


def run_item(
        spec, mode, code, budget, julia, project, admission=None,
        child_env=None, campaign=None, operational=None, input_binding=None):
    """WORKER: one item in its own julia process, fragment sink; returns (key, rows, status).
    ring|hex items are spec FILES for s2_certify; spine items are RING IDS for spine_mint."""
    key = spec if mode in _RINGID_MODES else os.path.basename(spec).replace(".json", "")
    fd, frag = tempfile.mkstemp(suffix=".jsonl", prefix="s2frag_")
    os.close(fd)
    env = dict(os.environ if child_env is None else child_env)
    env["RESULTS_JSONL"] = frag
    attempt_id = "%s-%d-%d" % (key, os.getpid(), time.time_ns())
    witness_base = env.get("WITNESS_DIR")
    attempt_root = None
    if campaign is not None and witness_base:
        attempts_root = os.path.join(witness_base, "attempts")
        os.makedirs(attempts_root, exist_ok=True)
        attempt_root = tempfile.mkdtemp(
            prefix=key + "_", dir=attempts_root)
        env["WITNESS_DIR"] = attempt_root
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
    tail = _OutputTail()
    if admission is not None:
        admission.wait()                                   # rule 9a: global floor pauses admission
    proc = subprocess.Popen(cmd, cwd=code, env=env,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, bufsize=1)
    reader = threading.Thread(
        target=_drain_child_output,
        args=(proc.stdout, tail),
        daemon=True)
    reader.start()
    with _LOCK:
        _CHILDREN[proc.pid] = key
    try:
        proc.wait(timeout=_timeout_seconds(budget))
        if proc.pid in _MEM_KILLED:
            status = "MEM_BUDGET"                          # rule 9a honest lane (resumable)
        elif proc.returncode != 0:
            status = "CHILD_ERROR"
    except subprocess.TimeoutExpired:
        _kill_process_tree(proc.pid)
        proc.wait()
        status = "TIMEOUT_BUDGET"
    finally:
        reader.join()
        with _LOCK:
            _CHILDREN.pop(proc.pid, None)
            peak_rss_kb = _PEAK_RSS_KB.pop(proc.pid, 0)
            _MEM_KILLED.discard(proc.pid)
    row_docs = []
    if os.path.exists(frag):
        for line in open(frag):
            if line.strip():
                row = json.loads(line)
                row["attempt_id"] = attempt_id
                row["attempt_status"] = status
                if peak_rss_kb:
                    row["sampled_peak_rss_gb"] = round(peak_rss_kb / (1 << 20), 3)
                if campaign is not None:
                    _stamp(row, campaign, operational, input_binding)
                row_docs.append(row)
        os.unlink(frag)
    if status != "OK":
        errtail = errtail or tail.text().strip()
        row = {_KEY[mode]: key, "kind": _TKIND[mode], "status": status,
               "budget_s": budget, "detail": errtail,
               "attempt_id": attempt_id, "attempt_status": status}
        if peak_rss_kb:
            row["sampled_peak_rss_gb"] = round(peak_rss_kb / (1 << 20), 3)
        if campaign is not None:
            _stamp(row, campaign, operational, input_binding)
        row_docs.append(row)
    if campaign is not None and witness_base and attempt_root and status == "OK":
        _publish_governed_witnesses(
            witness_base, key, attempt_root, row_docs)
    rows = [json.dumps(row, sort_keys=True) for row in row_docs]
    return key, rows, status


def main():
    ap = argparse.ArgumentParser(
        description="isolated, resumable S2 certificate campaign driver")
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--mode", required=True, choices=["ring", "hex", "spine", "edges"],
                    help="ring|hex drive s2_certify on spec files; spine|edges drive "
                         "spine_mint/spine_edges on RING IDS")
    ap.add_argument("--results", required=True, help="campaign results.jsonl (single-writer: this driver)")
    ap.add_argument("--code", required=True, help="code SNAPSHOT prototype dir (rule 10: never the working tree)")
    ap.add_argument("--jobs", type=int, default=0, help="0 = mechanical default min(cpu-2, n_items)")
    ap.add_argument(
        "--budget", type=int, default=1800,
        help="per-item wall-clock limit in seconds; 0 disables the limit")
    ap.add_argument("--mem-envelope-gb", type=float, default=0,
                    help="rule 9a per-child peak-RSS ceiling; breach -> MEM_BUDGET row (0 = off)")
    ap.add_argument("--mem-floor-gb", type=float, default=0,
                    help="rule 9a global available-memory floor; breach pauses admission (0 = off)")
    ap.add_argument(
        "--manifest",
        help="governed positive-strata manifest; valid only with --mode ring")
    ap.add_argument(
        "--repo",
        help="Git repository used to verify --code; required with --manifest")
    args = ap.parse_args()
    if args.jobs < 0:
        ap.error("--jobs must be nonnegative")
    if args.budget < 0:
        ap.error("--budget must be nonnegative")
    if (
        not math.isfinite(args.mem_envelope_gb) or args.mem_envelope_gb < 0 or
        not math.isfinite(args.mem_floor_gb) or args.mem_floor_gb < 0
    ):
        ap.error("memory controls must be finite and nonnegative")
    if args.manifest and args.mode != "ring":
        ap.error("--manifest is supported only by the positive-strata ring campaign")
    if args.manifest and not args.repo:
        ap.error("--repo is required by a governed positive-strata campaign")
    julia = os.environ.get("JULIA_BIN", "julia")
    project = os.environ.get("JULIA_VERIFY_PROJECT", os.path.join(args.code, "jl"))
    campaign = operational = child_env = None
    input_bindings = {}
    if args.mode in _RINGID_MODES:
        specs = list(args.paths)                           # items ARE ring ids, not files
    else:
        specs = _collect(args.paths)
    if args.manifest:
        expected_runner = os.path.realpath(
            os.path.join(args.code, "s2_campaign.py"))
        if os.path.realpath(__file__) != expected_runner:
            ap.error("governed campaigns must execute s2_campaign.py from --code")
        expected_manifest = os.path.realpath(os.path.join(
            args.code, "campaigns", "positive_strata_v1.json"))
        if os.path.realpath(args.manifest) != expected_manifest:
            ap.error("governed campaigns must use the manifest inside --code")
        sys.path.insert(0, args.code)
        import positive_strata
        snapshot = os.environ.get("AUTOTQFT_CODE_SNAPSHOT", "")
        try:
            specs, campaign, manifest, child_env, input_bindings = (
                _governed_setup(
                    args.manifest, args.code, args.repo, specs, snapshot,
                    positive_strata))
            _validate_governed_results(
                args.results, args.mode, campaign, input_bindings)
        except ValueError as exc:
            ap.error(str(exc))
    done = _done_keys(
        args.results, args.mode, campaign=campaign,
        input_bindings=input_bindings)
    if args.mode in _RINGID_MODES:
        todo = [ring for ring in specs if ring not in done]
    else:
        todo = [
            path for path in specs
            if _load_item_document(path).get(
                "ring", os.path.basename(path).replace(".json", "")) not in done
        ]
    jobs = args.jobs or max(1, min((os.cpu_count() or 4) - 2, len(todo)))
    if campaign is not None:
        operational = {
            "budget_seconds": args.budget,
            "jobs": jobs,
            "mem_envelope_gb": args.mem_envelope_gb,
            "threads_per_worker": 1,
        }
    budget_label = "%ds" % args.budget if args.budget else "off"
    print("s2_campaign %s: %d items (%d already done), jobs=%d budget=%s code=%s"
          % (args.mode, len(todo), len(specs) - len(todo), jobs, budget_label, args.code))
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
        futs = {pool.submit(
                    run_item, s, args.mode, args.code, args.budget, julia, project,
                    admission, child_env, campaign, operational,
                    (
                        input_bindings.get(_load_item_document(s).get(
                            "ring", os.path.basename(s).replace(".json", "")))
                        if campaign is not None else None
                    )): s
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
