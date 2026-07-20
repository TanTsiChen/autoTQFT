"""Parallel exact-classify driver -- an INSTANTIATION of the GENERAL parallelism rules of
docs/design/ring-pipeline.md (Parallelism): the rules are stated there in execution-model terms
(dependency-DAG independence, trust edges, evidence-based isolation grain, partition safety,
set-level barriers, single-writer sinks, determinism, boundary contracts) and are independent of
any particular corpus structure; this driver projects them onto ONE work shape -- a directory of
independent spec files through the batch classifier.  PRIORITY ORDER (the lead's ruling): result
SAFETY / CORRECTNESS is the first principle; efficiency is subordinate.  Parallel execution runs
ONLY through committed rule-embodying machinery -- never ad-hoc per-occasion orchestration.

The rules this instantiation encodes as HARD CHECKS, not comments:
  1. DISJOINT EXHAUSTIVE PARTITION -- asserted before anything launches (chunk union == input set,
     no duplicates); round-robin by file size only for balance, never affecting membership.
  2. ONE OS PROCESS PER CHUNK -- the Singular-isolation correctness grain (kernel global state);
     chunks share nothing, so results are independent of the chunking by construction.
  3. PER-CHUNK ARTIFACTS SURVIVE -- each chunk writes its own verdicts + log; a failed chunk
     names itself instead of losing everything (the single-process design's fragility).
  4. MERGE REFUSES overlap AND missing coverage -- every input spec must carry exactly one
     verdict; a crashed chunk can never silently drop entries (merge_verdicts.py + the coverage
     assert here).
  5. verdicts@v1 schema validation at every boundary (chunk outputs and the merged result).

Usage: python3 verify_parallel.py <spec_dir> <out_verdicts.json> [jobs]
Env:   JULIA_VERIFY_PROJECT (default prototype/jl), JULIA_BIN, JULIA_DEPOT_PATH pass through.
"""
import json
import os
import subprocess
import sys

import merge_verdicts

_HERE = os.path.dirname(os.path.abspath(__file__))


def main(spec_dir, out_json, jobs=6):
    spec_dir = os.path.abspath(spec_dir)
    specs = sorted(f for f in os.listdir(spec_dir) if f.endswith(".json") and f != "verdicts.json")
    if not specs:
        raise SystemExit("no specs in %s" % spec_dir)
    ordered = sorted(specs, key=lambda f: os.path.getsize(os.path.join(spec_dir, f)), reverse=True)
    chunks = [ordered[i::jobs] for i in range(jobs)]
    chunks = [c for c in chunks if c]
    # rule 1: disjoint exhaustive partition, asserted BEFORE launch
    flat = [f for c in chunks for f in c]
    assert len(flat) == len(set(flat)) == len(specs) and set(flat) == set(specs), \
        "partition is not a disjoint exhaustive cover -- refusing to launch"
    croot = spec_dir + "_chunks"
    os.makedirs(croot, exist_ok=True)
    julia = os.environ.get("JULIA_BIN", "julia")
    project = os.environ.get("JULIA_VERIFY_PROJECT", os.path.join(_HERE, "jl"))
    procs = []
    for i, chunk in enumerate(chunks):
        cdir = os.path.join(croot, "chunk_%d" % i)
        os.makedirs(cdir, exist_ok=True)
        for f in os.listdir(cdir):
            os.remove(os.path.join(cdir, f))
        for f in chunk:
            os.symlink(os.path.join(spec_dir, f), os.path.join(cdir, f))
        log = open(os.path.join(cdir, "classify.log"), "w")
        p = subprocess.Popen([julia, "--project=%s" % project,
                              os.path.join(_HERE, "jl", "verify_batch.jl"),
                              cdir, os.path.join(cdir, "verdicts.json")],
                             stdout=log, stderr=subprocess.STDOUT)
        procs.append((i, cdir, p, log))
        print("chunk %d: %d specs -> %s" % (i, len(chunk), cdir))
    failed = []
    for i, cdir, p, log in procs:
        rc = p.wait()
        log.close()
        if rc != 0 or not os.path.exists(os.path.join(cdir, "verdicts.json")):
            failed.append((i, cdir))
    if failed:
        for i, cdir in failed:
            print("CHUNK %d FAILED -- see %s/classify.log" % (i, cdir))
        raise SystemExit("refusing to merge: %d chunk(s) failed (coverage would be incomplete)"
                         % len(failed))
    # rules 4+5: merge (overlap = hard error, schema-validated) + full-coverage assert
    merge_verdicts.main(out_json, [os.path.join(c, "verdicts.json")
                                   for _, c, _, _ in procs])
    results = json.load(open(out_json))["results"]
    missing = [f for f in specs if f not in results]
    if missing:
        raise SystemExit("COVERAGE HOLE: %d spec(s) have no verdict: %s ..."
                         % (len(missing), missing[:5]))
    print("parallel classify COMPLETE: %d specs, %d chunks, coverage verified" % (len(specs), len(chunks)))


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit("usage: verify_parallel.py <spec_dir> <out_verdicts.json> [jobs]")
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 6)
