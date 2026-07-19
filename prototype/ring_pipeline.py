"""ring_pipeline: the one-command mechanical orchestrator (docs/design/ring-pipeline.md).

intake spec@v1 (partial layers OK: N-only / N+F / N+F+R) -> schema gate -> jl/ring_runner.jl (rung-0
gate, verify present layers, solve missing ones, certify every proposal, R4, gauge classes, classify
every braiding; ONE in-process Julia run per ring) -> ring_result@v1 validation -> route
(quarantine | KB ingest) -> run summary.  Data plane only: no human/LLM connective tissue anywhere
(the mechanization ruling); anomalies FLAG-AND-CONTINUE into quarantine.jsonl, never a halt.

Idempotent resume: a ring whose valid ring_result.json exists with a terminal status is not re-run
(its ingest IS re-attempted -- ingestion is idempotent); UNRESOLVED/TIMEOUT rings re-run on resume.

Usage:
  python3 ring_pipeline.py --run <run_dir> [--budget 1800] [--no-ingest] <spec.json | dir> ...

Env:  JULIA_VERIFY_PROJECT  Julia project for the exact core (default: prototype/jl)
      JULIA_BIN             julia executable (default: julia); JULIA_DEPOT_PATH passes through
      KB_DIR                ingest target override (kb_ingest); ANYONWIKI_DIR enables the optional
                            answer-key closed-loop grade (production runs leave it unset)
"""
import argparse
import json
import os
import subprocess
import sys
import time

import jsonschema

import db_schema
import kb_ingest

_HERE = os.path.dirname(os.path.abspath(__file__))
TERMINAL = {"OK", "GATE_FAILED", "UNSUPPORTED", "EMPTY"}   # UNRESOLVED is resumable, not terminal


def _collect(paths):
    specs = []
    for p in paths:
        if os.path.isdir(p):
            specs += [os.path.join(p, f) for f in sorted(os.listdir(p)) if f.endswith(".json")]
        else:
            specs.append(p)
    return specs


def _quarantine(rundir, ring, reason, detail):
    with open(os.path.join(rundir, "quarantine.jsonl"), "a") as fh:
        fh.write(json.dumps({"ring": ring, "reason": reason, "detail": str(detail)[:500],
                             "ts": int(time.time())}, sort_keys=True) + "\n")


def run_one(spec_path, rundir, budget, julia, project, do_ingest):
    """One ring through the whole chain.  Returns the ring's status string."""
    try:
        doc = json.load(open(spec_path))
    except Exception as e:                                 # noqa: BLE001
        _quarantine(rundir, os.path.basename(spec_path), "INPUT_INVALID", "unreadable JSON: %s" % e)
        return "INPUT_INVALID"
    ring = doc.get("ring") or os.path.basename(spec_path).replace(".json", "")
    outdir = os.path.join(rundir, ring)
    rpath = os.path.join(outdir, "ring_result.json")
    if os.path.exists(rpath):                              # idempotent resume
        try:
            prev = db_schema.validate_ring_result(json.load(open(rpath)))
            if prev["pipeline_status"] in TERMINAL:
                if do_ingest and prev["pipeline_status"] in ("OK", "EMPTY"):
                    kb_ingest.ingest_ring_result(rpath, outdir)
                return "SKIP(%s)" % prev["pipeline_status"]
        except (jsonschema.ValidationError, ValueError):
            pass                                           # invalid artifact -> re-run the ring
    try:
        db_schema.validate_spec(doc)                       # the interface: spec@v1 is the ONLY door in
    except jsonschema.ValidationError as e:
        _quarantine(rundir, ring, "INPUT_INVALID", e.message)
        return "INPUT_INVALID"
    os.makedirs(outdir, exist_ok=True)
    cmd = [julia, "--project=%s" % project, os.path.join(_HERE, "jl", "ring_runner.jl"),
           os.path.abspath(spec_path), os.path.abspath(outdir)]
    with open(os.path.join(outdir, "runner.log"), "w") as log:   # log = human debris, never data
        try:
            subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, timeout=budget, check=False)
        except subprocess.TimeoutExpired:
            _quarantine(rundir, ring, "TIMEOUT_BUDGET", "budget %ds exceeded (resumable)" % budget)
            return "TIMEOUT_BUDGET"
    if not os.path.exists(rpath):
        _quarantine(rundir, ring, "RUNNER_ERROR", "no ring_result.json; see %s/runner.log" % ring)
        return "RUNNER_ERROR"
    try:
        res = db_schema.validate_ring_result(json.load(open(rpath)))
    except (jsonschema.ValidationError, ValueError) as e:
        _quarantine(rundir, ring, "CONTRACT_BREACH", getattr(e, "message", e))
        return "CONTRACT_BREACH"
    st = res["pipeline_status"]
    if st in ("GATE_FAILED", "UNSUPPORTED"):               # intake-DISPROVED semantics: annex, source-attributed
        _quarantine(rundir, ring, st, res.get("gate", {}).get("detail", ""))
    elif st in ("OK", "EMPTY") and do_ingest:              # EMPTY = a theorem: product content
        kb_ingest.ingest_ring_result(rpath, outdir)
    return st


def main():
    ap = argparse.ArgumentParser(description="the one-command mechanical ring pipeline")
    ap.add_argument("paths", nargs="+", help="intake spec@v1 files and/or directories of them")
    ap.add_argument("--run", required=True, help="run directory (artifacts, quarantine, summary)")
    ap.add_argument("--budget", type=int, default=1800, help="per-ring wall-clock budget, seconds")
    ap.add_argument("--no-ingest", action="store_true", help="stop after artifacts (no KB writes)")
    args = ap.parse_args()
    julia = os.environ.get("JULIA_BIN", "julia")
    project = os.environ.get("JULIA_VERIFY_PROJECT", os.path.join(_HERE, "jl"))
    os.makedirs(args.run, exist_ok=True)
    specs = _collect(args.paths)
    counts, rows = {}, []
    t0 = time.time()
    for sp in specs:
        st = run_one(sp, args.run, args.budget, julia, project, not args.no_ingest)
        counts[st] = counts.get(st, 0) + 1
        rows.append({"spec": os.path.basename(sp), "status": st})
        print("%-40s %s" % (os.path.basename(sp), st))
        sys.stdout.flush()
    summary = {"schema": "ring_pipeline_run@v1", "n_specs": len(specs), "counts": counts,
               "rows": rows, "budget_seconds": args.budget,
               "ingest": not args.no_ingest, "total_seconds": round(time.time() - t0, 2)}
    with open(os.path.join(args.run, "run_summary.json"), "w") as fh:
        json.dump(summary, fh, indent=1, sort_keys=True)
    print("PIPELINE DONE:", json.dumps(counts, sort_keys=True))


if __name__ == "__main__":
    main()
