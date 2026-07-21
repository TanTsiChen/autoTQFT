"""s2_harvest: campaign-generation harvest -- results + witness-replay rows + the generation
manifest -> ONE canonical fixture, with the COVERAGE CHECK as a hard gate (partition rule 4:
every target exactly once; overlap or missing coverage is a refusal, never a warning).

Usage: python3 s2_harvest.py <results.jsonl> <replay.jsonl|-> <gen_manifest.json>
                             <ring_spec_dir> <hex_spec_dir> <out_fixture.json>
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
    if set(ring_targets) - set(skeys) or set(hex_targets) - set(hkeys):
        raise SystemExit("HARVEST REFUSED: missing coverage: %s %s"
                         % (sorted(set(ring_targets) - set(skeys)), sorted(set(hex_targets) - set(hkeys))))

    def outcome(r):
        if r.get("status") == "TIMEOUT_BUDGET":
            return "TIMEOUT_BUDGET"
        if r.get("status") not in (None, "OK"):
            return r["status"]
        return "certified" if r.get("certified") else "not_certified"

    rep = _rows(replay)
    rep_ok = sum(1 for r in rep if r.get("replayed"))
    doc = {
        "schema": "s2-campaign-harvest@v1",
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
    print("harvest ->", out)
    print(json.dumps({k: doc[k] for k in ("coverage",)}, sort_keys=True))
    print("strata:", doc["strata"]["outcomes"], " hex:", doc["hex"]["outcomes"],
          " replay:", "%d/%d" % (rep_ok, len(rep)))


if __name__ == "__main__":
    main(*sys.argv[1:7])
