"""General DB-verification framework: run the full Julia/Oscar ladder (pentagon -> hexagon ->
modular) over a rank range of the AnyonWiki corpus and report the capability envelope.

  Python phase : recognise every (ring, cat) at full precision -> JSON specs (export_spec).
  Julia  phase : one process loads the ladder once and verifies every spec (jl/verify_batch.jl).
  Aggregate    : modular/premodular/fusion classification, plus operational outcomes.

Usage: python3 db_verify_julia.py <lo-hi> <batch_dir> [cap_cats]
       (env: JULIA_DEPOT_PATH, ANYONWIKI_DIR)

`cap_cats` is an explicitly incomplete diagnostic prefix per ring. The export
phase writes `source_enumeration.json`; no capped run may be described as
full-corpus coverage.
"""
import glob
import json
import os
import subprocess
import sys
from collections import Counter

import db_anyonwiki as AW
from autotqft.evidence import category_contract as DBS
import classification_semantics as CS
import export_spec

_HERE = os.path.dirname(os.path.abspath(__file__))


def export_phase(lo, hi, batch_dir, cap_cats=0):
    root = AW.corpus_dir()
    if not root:
        raise RuntimeError("ANYONWIKI_DIR does not contain the expected corpus")
    if cap_cats < 0:
        raise ValueError("cap_cats must be nonnegative")
    ncroot = os.path.join(root, "data", "NumericCategories")
    rings = sorted(d for d in os.listdir(ncroot)
                   if d.startswith("FR_") and lo <= int(d.split("_")[1]) <= hi
                   and glob.glob(os.path.join(ncroot, d, "cat_*")))
    os.makedirs(batch_dir, exist_ok=True)
    rows = []
    for ring in rings:
        cats = sorted(glob.glob(os.path.join(ncroot, ring, "cat_*")))
        selected = cats[:cap_cats] if cap_cats else cats
        selected_set = set(selected)
        for cdir in cats:
            cat = os.path.basename(cdir)
            source_id = "%s/%s" % (ring, cat)
            if cdir not in selected_set:
                rows.append({
                    "source_id": source_id,
                    "status": "NOT_SELECTED_DIAGNOSTIC_CAP",
                })
                continue
            try:
                detail = export_spec.export(
                    ring,
                    os.path.join(
                        batch_dir, "%s__%s.json" % (ring, cat)),
                    cat)
                rows.append({
                    "source_id": source_id,
                    "status": "EXPORTED",
                    "unrecognised": detail["unrecognised"],
                })
            except Exception as exc:                                  # noqa: BLE001
                rows.append({
                    "source_id": source_id,
                    "status": "EXPORT_ERROR",
                    "error": "%s: %s" % (type(exc).__name__, exc),
                })
    total = len(rows)
    exported = sum(r["status"] == "EXPORTED" for r in rows)
    omitted = sum(
        r["status"] == "NOT_SELECTED_DIAGNOSTIC_CAP" for r in rows)
    errors = [r for r in rows if r["status"] == "EXPORT_ERROR"]
    manifest = {
        "schema": "external-source-enumeration@v1",
        "source": "AnyonWiki/NumericCategories",
        "rank_range": [lo, hi],
        "selection": {
            "cap_cats_per_ring": cap_cats,
            "kind": (
                "full" if omitted == 0
                else "diagnostic_prefix_per_ring"),
            "scope_complete": omitted == 0 and not errors,
        },
        "counts": {
            "rings": len(rings),
            "source_categorifications": total,
            "exported": exported,
            "not_selected": omitted,
            "export_errors": len(errors),
        },
        "rows": rows,
    }
    manifest_path = os.path.join(batch_dir, "source_enumeration.json")
    with open(manifest_path, "w") as fh:
        json.dump(manifest, fh, indent=2, sort_keys=True)
    print(
        "export phase: %d/%d source categorifications exported from %d rings "
        "(ranks %d-%d; omitted=%d, errors=%d)"
        % (exported, total, len(rings), lo, hi, omitted, len(errors)))
    if errors:
        sample = "; ".join(
            "%s: %s" % (r["source_id"], r["error"])
            for r in errors[:3])
        raise RuntimeError(
            "%d source categorification(s) failed export; "
            "source_enumeration.json retains every row; %s"
            % (len(errors), sample))
    return manifest


def verify_phase(batch_dir, out_json, jobs=None, chunk_budget=None, spec_budget=None):
    """Classify via the COMMITTED parallel driver (the general-rules instantiation with the
    honest TIMEOUT lane) -- the serial verify_batch call retired per the parallelism ruling."""
    import verify_parallel
    verify_parallel.main(batch_dir, out_json, jobs, chunk_budget, spec_budget)


def aggregate(out_json):
    res = DBS.load_verdicts(out_json)                        # consumer-authoritative: validate verdicts@v1
    effective = {f: CS.effective_verdict(v) for f, v in res.items()}
    agg = Counter(effective.values())
    source_manifest_path = os.path.join(
        os.path.dirname(out_json), "source_enumeration.json")
    source_manifest = (
        json.load(open(source_manifest_path))
        if os.path.exists(source_manifest_path) else None)
    scope_complete = bool(
        source_manifest and
        source_manifest["selection"]["scope_complete"] and
        source_manifest["counts"]["exported"] == len(res) and
        set(res) == {
            row["source_id"].replace("/", "__") + ".json"
            for row in source_manifest["rows"] if row["status"] == "EXPORTED"})
    heading = (
        "full selected-source capability envelope"
        if scope_complete else
        "INCOMPLETE DIAGNOSTIC capability sample")
    print("\n=== %s (%d categorifications) ===" % (heading, len(res)))
    if source_manifest:
        print("  source enumeration:", source_manifest["counts"])
    else:
        print("  source enumeration: UNRECORDED (no coverage claim)")
    for k, v in sorted(agg.items(), key=lambda kv: -kv[1]):
        print("  %-18s %d" % (k, v))
    modular = [f for f, verdict in effective.items()
               if CS.is_current_modular(verdict)]
    print("  -> %d verified modular categories (%d pseudo-unitary; unitarizability separate)"
          % (len(modular),
             sum(effective[f] == "MTC_pseudounitary" for f in modular)))
    return agg


if __name__ == "__main__":
    lo, hi = (int(x) for x in sys.argv[1].split("-"))
    batch = sys.argv[2]
    cap = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    out = os.path.join(batch, "verdicts.json")
    export_phase(lo, hi, batch, cap)
    verify_phase(batch, out)
    aggregate(out)
