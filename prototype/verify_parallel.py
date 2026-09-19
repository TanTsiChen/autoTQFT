"""Parallel exact-classify driver -- an INSTANTIATION of the GENERAL parallelism rules of
docs/design/ring-pipeline.md (Parallelism): the rules are stated there in execution-model terms
(dependency-DAG independence, trust edges, evidence-based isolation grain, partition safety,
set-level barriers, single-writer sinks, determinism, boundary contracts) and are independent of
any particular corpus structure; this driver projects them onto ONE work shape -- a directory of
independent spec files through the batch classifier.  PRIORITY ORDER (the lead's ruling): result
SAFETY / CORRECTNESS is the first principle; efficiency is subordinate.  Parallel execution runs
ONLY through committed rule-embodying machinery -- never ad-hoc per-occasion orchestration.

Hard checks (rules 3+4+7+8): disjoint exhaustive partition asserted before launch; one OS process
per chunk (Singular isolation); per-chunk artifacts survive (verify_batch rewrites its verdicts
file after EVERY spec, so a budget-killed chunk keeps all completed work); merge refuses overlap
AND missing coverage; worker count is an efficiency parameter ONLY -- results are invariant under
jobs/chunking by construction.
Every invocation requires fresh output and scratch paths. Completed results
remain unchanged; this driver does not resume old chunks or certify closure.

BUDGETS (the honest TIMEOUT lane): --chunk-budget kills a chunk at its wall deadline and harvests
its partial verdicts; every unfinished spec is retried ALONE under --spec-budget; a spec that
exceeds that too receives a first-class `TIMEOUT` verdict (resumable, never silent).  With no
budgets the driver waits indefinitely (previous behaviour).

JOBS: default = min(cpu_count - 2, n_specs), explicit value always wins (machine resources are
the lead's domain); the number actually used is recorded in the run manifest (<out>.run.json).

Usage: python3 verify_parallel.py <spec_dir> <out_verdicts.json> [jobs] [chunk_budget_s] [spec_budget_s]
Env:   JULIA_VERIFY_PROJECT (default prototype/jl), JULIA_BIN, JULIA_DEPOT_PATH pass through.
"""
import json
import os
import subprocess
import sys
import time

from autotqft.evidence import category_contract as db_schema

_HERE = os.path.dirname(os.path.abspath(__file__))


def _auto_jobs(n_items):
    return max(1, min((os.cpu_count() or 4) - 2, n_items))


def _watchdog_seconds(value, name):
    if value is None or value == 0:
        return None
    if value < 0:
        raise ValueError("%s must be nonnegative" % name)
    return value


def _launch(cdir, out, julia, project):
    log = open(os.path.join(cdir, "classify.log"), "a")
    p = subprocess.Popen([julia, "--project=%s" % project,
                          os.path.join(_HERE, "jl", "verify_batch.jl"), cdir, out],
                         stdout=log, stderr=subprocess.STDOUT)
    return p, log


def _partial_results(vpath):
    """Check each returned envelope; an absent or interrupted JSON write is empty."""
    if not os.path.exists(vpath):
        return {}
    try:
        with open(vpath) as handle:
            document = json.load(handle)
    except ValueError:
        return {}
    return db_schema.validate_verdicts(document)["results"]


def main(spec_dir, out_json, jobs=None, chunk_budget=None, spec_budget=None):
    spec_dir = os.path.abspath(spec_dir)
    if os.path.lexists(out_json) or os.path.lexists(out_json + ".run.json"):
        raise FileExistsError("fresh classifier output required")
    specs = sorted(f for f in os.listdir(spec_dir) if f.endswith(".json")
                   and f not in {"verdicts.json", "source_enumeration.json"})
    if not specs:
        raise SystemExit("no specs in %s" % spec_dir)
    if jobs is not None and jobs < 0:
        raise ValueError("jobs must be nonnegative")
    jobs = jobs or _auto_jobs(len(specs))
    raw_chunk_budget = chunk_budget
    raw_spec_budget = spec_budget
    chunk_budget = _watchdog_seconds(chunk_budget, "chunk_budget")
    spec_budget = _watchdog_seconds(spec_budget, "spec_budget")
    # SMALLEST-FIRST within every chunk: with budgets, the guillotine must fall on the expensive
    # tail, never queue the cheap majority behind a front-loaded monster (largest-first burned a
    # whole chunk phase on six stuck heads). Order affects only scheduling, never results (rule 7).
    ordered = sorted(specs, key=lambda f: os.path.getsize(os.path.join(spec_dir, f)))
    chunks = [c for c in (ordered[i::jobs] for i in range(jobs)) if c]
    # rule 4: disjoint exhaustive partition, asserted BEFORE launch
    flat = [f for c in chunks for f in c]
    assert len(flat) == len(set(flat)) == len(specs) and set(flat) == set(specs), \
        "partition is not a disjoint exhaustive cover -- refusing to launch"
    croot = spec_dir + "_chunks"
    os.makedirs(croot)
    julia = os.environ.get("JULIA_BIN", "julia")
    project = os.environ.get("JULIA_VERIFY_PROJECT", os.path.join(_HERE, "jl"))
    manifest = {"schema": "verify-parallel-run@v1", "jobs": jobs, "n_specs": len(specs),
                "chunk_budget_s": raw_chunk_budget,
                "spec_budget_s": raw_spec_budget,
                "chunks": [], "chunk_timeouts": [], "spec_timeouts": [],
                "spec_failures": []}

    procs = []
    for i, chunk in enumerate(chunks):
        cdir = os.path.join(croot, "chunk_%d" % i)
        os.mkdir(cdir)
        for f in chunk:
            os.symlink(os.path.join(spec_dir, f), os.path.join(cdir, f))
        p, log = _launch(cdir, os.path.join(cdir, "verdicts.json"), julia, project)
        procs.append({"i": i, "cdir": cdir, "chunk": chunk, "p": p, "log": log})
        manifest["chunks"].append({"i": i, "n": len(chunk)})
        print("chunk %d: %d specs" % (i, len(chunk)))
    deadline = time.time() + chunk_budget if chunk_budget else None
    for e in procs:
        if deadline is None:
            e["p"].wait()
        else:
            left = deadline - time.time()
            try:
                e["p"].wait(timeout=max(0.1, left))
            except subprocess.TimeoutExpired:
                e["p"].kill(); e["p"].wait()
                manifest["chunk_timeouts"].append(e["i"])
                print("chunk %d: BUDGET EXPIRED (%ds) -- partial results harvested" % (e["i"], chunk_budget))
        e["log"].close()

    # harvest: partial chunk results survive by construction (incremental verdicts file)
    results = {}
    for e in procs:
        part = _partial_results(os.path.join(e["cdir"], "verdicts.json"))
        if set(part) - set(e["chunk"]):
            raise ValueError("worker result is outside its assigned input set")
        for k, v in part.items():
            assert k not in results, "OVERLAP across chunks: %s" % k
            results[k] = v
    unfinished = [f for f in specs if f not in results]

    # honest lane: retry every unfinished spec ALONE under the per-spec budget; then TIMEOUT verdicts
    if unfinished:
        if not (chunk_budget or spec_budget):
            for e in procs:
                if any(f in unfinished for f in e["chunk"]):
                    print("CHUNK %d incomplete -- see %s/classify.log" % (e["i"], e["cdir"]))
            raise SystemExit("refusing to merge: %d spec(s) unfinished and no budgets set" % len(unfinished))
        sb = (
            spec_budget if raw_spec_budget is not None
            else chunk_budget)
        sb_label = "off" if sb is None else "%ds" % sb
        print("singleton retries: %d unfinished specs, watchdog=%s, %d concurrent"
              % (len(unfinished), sb_label, jobs))
        import concurrent.futures

        def _single(f):
            sdir = os.path.join(croot, "single_%s" % f.replace(".json", ""))
            os.mkdir(sdir)
            os.symlink(os.path.join(spec_dir, f), os.path.join(sdir, f))
            p, log = _launch(sdir, os.path.join(sdir, "verdicts.json"), julia, project)
            timed_out = False
            try:
                p.wait(timeout=sb)
            except subprocess.TimeoutExpired:
                timed_out = True
                p.kill(); p.wait()
            log.close()
            got = _partial_results(os.path.join(sdir, "verdicts.json"))
            if set(got) - {f}:
                raise ValueError("singleton result is outside its assigned input set")
            return f, got, timed_out

        with concurrent.futures.ThreadPoolExecutor(max_workers=jobs) as pool:
            for f, got, timed_out in pool.map(_single, unfinished):   # threads only WAIT on subprocesses
                if f in got:
                    results[f] = got[f]
                elif not timed_out:
                    results[f] = {
                        "verdict": "UNRESOLVED",
                        "detail": (
                            "singleton worker exited without a verdict; "
                            "no watchdog timeout occurred"),
                        "time": 0.0,
                    }
                    manifest["spec_failures"].append(f)
                    print("  %s -> UNRESOLVED (worker exited without verdict)" % f)
                else:
                    results[f] = {"verdict": "TIMEOUT",
                                  "detail": "exceeded per-spec budget %ds (resumable)" % sb,
                                  "time": float(sb)}
                    manifest["spec_timeouts"].append(f)
                    print("  %s -> TIMEOUT (%ds, honest lane)" % (f, sb))

    # rules 4+8: full coverage, schema-validated envelope
    missing = [f for f in specs if f not in results]
    if missing:
        raise SystemExit("COVERAGE HOLE: %d spec(s) have no verdict: %s ..." % (len(missing), missing[:5]))
    # Returned rows were checked at their worker boundary. Only the locally
    # generated operational rows still need the same complete value check.
    operational = manifest["spec_timeouts"] + manifest["spec_failures"]
    if operational:
        db_schema.validate_verdicts({"schema": "verdicts@v1",
                                    "results": {f: results[f] for f in operational}})
    doc = {"schema": "verdicts@v1", "results": results}
    json.dump(doc, open(out_json, "w"))
    manifest["all_specs_accounted"] = True
    manifest["operational_residual_count"] = (
        len(manifest["spec_timeouts"]) + len(manifest["spec_failures"]))
    manifest["resource_limits_are_scientifically_nonsemantic"] = True
    json.dump(manifest, open(out_json + ".run.json", "w"), indent=1, sort_keys=True)
    print("parallel classify ACCOUNTED: %d specs, %d chunks (jobs=%d), %d chunk-timeouts, %d TIMEOUT verdicts"
          % (len(specs), len(chunks), jobs, len(manifest["chunk_timeouts"]), len(manifest["spec_timeouts"])))


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit("usage: verify_parallel.py <spec_dir> <out_verdicts.json> [jobs] [chunk_budget_s] [spec_budget_s]")
    a = sys.argv + [None] * 6
    main(a[1], a[2],
         int(a[3]) if a[3] else None,
         int(a[4]) if a[4] else None,
         int(a[5]) if a[5] else None)
