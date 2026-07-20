"""General DB-verification framework: run the full Julia/Oscar ladder (pentagon -> hexagon ->
modular) over a rank range of the AnyonWiki corpus and report the capability envelope.

  Python phase : recognise every (ring, cat) at full precision -> JSON specs (export_spec).
  Julia  phase : one process loads the ladder once and verifies every spec (jl/verify_batch.jl).
  Aggregate    : PROVED (UMTC) / NOT_MODULAR / DISPROVED / INPUT_INCOMPLETE / UNSUPPORTED / ERROR.

Usage: python3 db_verify_julia.py <lo-hi> <batch_dir> [cap_cats]     (env: JULIA_DEPOT_PATH, ANYONWIKI_DIR)
"""
import glob
import json
import os
import subprocess
import sys
from collections import Counter

import db_anyonwiki as AW
import db_schema as DBS
import export_spec

_HERE = os.path.dirname(os.path.abspath(__file__))


def export_phase(lo, hi, batch_dir, cap_cats=0):
    root = AW.corpus_dir()
    ncroot = os.path.join(root, "data", "NumericCategories")
    rings = sorted(d for d in os.listdir(ncroot)
                   if d.startswith("FR_") and lo <= int(d.split("_")[1]) <= hi
                   and glob.glob(os.path.join(ncroot, d, "cat_*")))
    os.makedirs(batch_dir, exist_ok=True)
    n = 0
    for ring in rings:
        cats = sorted(glob.glob(os.path.join(ncroot, ring, "cat_*")))
        for cdir in (cats[:cap_cats] if cap_cats else cats):
            cat = os.path.basename(cdir)
            try:
                export_spec.export(ring, os.path.join(batch_dir, "%s__%s.json" % (ring, cat)), cat)
                n += 1
            except Exception as exc:                                  # noqa: BLE001
                print("  export FAIL %s %s: %s" % (ring, cat, exc))
    print("export phase: %d specs from %d rings (ranks %d-%d)" % (n, len(rings), lo, hi))
    return n


def verify_phase(batch_dir, out_json, jobs=None, chunk_budget=None, spec_budget=None):
    """Classify via the COMMITTED parallel driver (the general-rules instantiation with the
    honest TIMEOUT lane) -- the serial verify_batch call retired per the parallelism ruling."""
    import verify_parallel
    verify_parallel.main(batch_dir, out_json, jobs, chunk_budget, spec_budget)


def aggregate(out_json):
    res = DBS.load_verdicts(out_json)                        # consumer-authoritative: validate verdicts@v1
    agg = Counter(v["verdict"] for v in res.values())
    print("\n=== capability envelope (%d categorifications) ===" % len(res))
    for k, v in sorted(agg.items(), key=lambda kv: -kv[1]):
        print("  %-18s %d" % (k, v))
    umtc = [f for f, v in res.items() if v["verdict"] == "PROVED"]
    print("  -> %d verified UMTCs" % len(umtc))
    return agg


if __name__ == "__main__":
    lo, hi = (int(x) for x in sys.argv[1].split("-"))
    batch = sys.argv[2]
    cap = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    out = os.path.join(batch, "verdicts.json")
    export_phase(lo, hi, batch, cap)
    verify_phase(batch, out)
    aggregate(out)
