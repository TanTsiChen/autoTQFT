"""Legacy S2 campaign accounting checkpoint.

This writer records an exact target partition and operational residuals.  It is
not a scientific closure gate: the governed positive-strata replacement binds
the frozen snapshot, exact witness set, and independent replay one-for-one.
"""
import glob
import json
import os
import sys
from collections import Counter


def _rows(path):
    if path == "-" or not os.path.exists(path):
        return []
    return [json.loads(l) for l in open(path) if l.strip()]


def main(results, replay, manifest, ringdir, hexdir, out):
    rows = _rows(results)
    strata = [r for r in rows if r.get("kind") == "strata"]
    hexr = [r for r in rows if r.get("kind") == "hexcert"]
    ring_targets = sorted(os.path.basename(p)[:-5] for p in glob.glob(os.path.join(ringdir, "FR_*.json")))
    hex_targets = sorted(os.path.basename(p)[:-5] for p in glob.glob(os.path.join(hexdir, "solved_*.json")))
    skeys, hkeys = [r["ring"] for r in strata], [r["input"] for r in hexr]
    if len(skeys) != len(set(skeys)) or len(hkeys) != len(set(hkeys)):
        raise SystemExit("HARVEST REFUSED: duplicate result rows (overlap)")
    ring_missing = set(ring_targets) - set(skeys)
    ring_extra = set(skeys) - set(ring_targets)
    hex_missing = set(hex_targets) - set(hkeys)
    hex_extra = set(hkeys) - set(hex_targets)
    if ring_missing or ring_extra or hex_missing or hex_extra:
        raise SystemExit(
            "CHECKPOINT REFUSED: target partition mismatch: "
            "ring_missing=%s ring_extra=%s hex_missing=%s hex_extra=%s" %
            (sorted(ring_missing), sorted(ring_extra),
             sorted(hex_missing), sorted(hex_extra)))

    def outcome(r):
        if r.get("status") == "TIMEOUT_BUDGET":
            return "TIMEOUT_BUDGET"
        if r.get("status") not in (None, "OK"):
            return r["status"]
        return "certified" if r.get("certified") else "not_certified"

    rep = _rows(replay)
    rep_ok = sum(1 for r in rep if r.get("replayed"))
    residual_count = (
        sum(outcome(row) != "certified" for row in strata) +
        sum(outcome(row) != "certified" for row in hexr) +
        (len(rep) - rep_ok))
    doc = {
        "schema": "s2-campaign-harvest@v1",
        "artifact_role": "legacy_accounting_checkpoint",
        "scientific_complete": False,
        "scientific_complete_reason": (
            "this legacy writer does not bind the expected witness set and "
            "cannot support whole-set admission"),
        "operational_residual_count": residual_count,
        "generation": json.load(open(manifest)),
        "coverage": {"strata": "%d/%d exactly-once" % (len(strata), len(ring_targets)),
                     "hex": "%d/%d exactly-once" % (len(hexr), len(hex_targets))},
        "strata": {"outcomes": dict(Counter(outcome(r) for r in strata)),
                   "timeout_rings": sorted(r["ring"] for r in strata if outcome(r) == "TIMEOUT_BUDGET"),
                   "certified_rings": sorted(r["ring"] for r in strata if outcome(r) == "certified")},
        "hex": {"outcomes": dict(Counter(outcome(r) for r in hexr)),
                "timeout_inputs": sorted(r["input"] for r in hexr if outcome(r) == "TIMEOUT_BUDGET")},
        "witness_replay": {"total": len(rep), "replayed_ok": rep_ok,
                           "failures": sorted(r.get("witness", "?") for r in rep if not r.get("replayed")),
                           "note": "every emitted witness replayed through the engine-free "
                                   "SparsePolys chain -- no sampling"},
    }
    json.dump(doc, open(out, "w"), indent=1, sort_keys=True)
    # campaign artifacts are EVIDENCE: archive to the durable data home when configured
    # (scratch dirs die with the machine; the quarantine-durability principle, step 5)
    home = os.environ.get("AUTOTQFT_DATA")
    if home:
        import shutil
        import tarfile
        gen = json.load(open(manifest))
        tag = "s2-gen%s-%s" % (gen.get("generation", "x"), gen.get("code_snapshot", "unknown"))
        dst = os.path.join(os.path.expanduser(home), "campaigns", tag)
        os.makedirs(dst, exist_ok=True)
        for p in (results, replay, manifest, out):
            if p != "-" and os.path.exists(p):
                shutil.copy2(p, dst)
        wdir = os.path.join(os.path.dirname(results), "witnesses")
        if os.path.isdir(wdir):
            with tarfile.open(os.path.join(dst, "witnesses.tar.gz"), "w:gz") as tf:
                tf.add(wdir, arcname="witnesses")
        print("archived campaign evidence ->", dst)
    print("legacy accounting checkpoint ->", out)
    print(json.dumps({k: doc[k] for k in ("coverage",)}, sort_keys=True))
    print("strata:", doc["strata"]["outcomes"], " hex:", doc["hex"]["outcomes"],
          " replay:", "%d/%d" % (rep_ok, len(rep)))


if __name__ == "__main__":
    main(*sys.argv[1:7])
