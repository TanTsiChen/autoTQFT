"""Timing profile aggregator -- ADVISORY engineering telemetry, never part of the trust chain.

Sweeps the committed evidence fixtures (and any ring_result.json files under the run dirs passed as
arguments) for the `seconds`/`time` fields the mechanization retrofit put at every stage boundary,
and renders per-stage, per-rank wall-clock distributions into fixtures/timing_profile.json.

Uses: (1) BUDGET CALIBRATION -- ring_pipeline per-ring budgets set from observed p90/max instead of
guesses; (2) SCALING CURVES -- where the next wall is (the engine choice itself was decided by a
timing benchmark); (3) UPGRADE BASELINES -- engine/version bumps re-validate against these numbers.
Wall-clock is machine- and load-dependent: entries are advisory, carry no machine/user identifiers,
and verdicts NEVER depend on them.

Usage: python3 timing_profile.py [run_dir ...]     (also reads R67_VERDICTS env if set)
"""
import glob
import json
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
FIX = os.path.join(_HERE, "fixtures")


def _rank_of_ring(ring):
    try:
        return int(ring.split("_")[1])
    except Exception:                                      # noqa: BLE001
        return None


def _bucket(rows):
    """rows: list of (rank, seconds) -> per-rank {n, median, p90, max} + total."""
    from statistics import median
    byrank = {}
    for rank, s in rows:
        byrank.setdefault(rank if rank is not None else "?", []).append(float(s))
    out = {}
    for rk, xs in sorted(byrank.items(), key=str):
        xs = sorted(xs)
        import math
        p90i = min(len(xs) - 1, max(0, math.ceil(0.9 * len(xs)) - 1))
        out[str(rk)] = {"n": len(xs), "median_s": round(median(xs), 2),
                        "p90_s": round(xs[p90i], 2),
                        "max_s": round(xs[-1], 2)}
    return out


def main(run_dirs):
    stages = {}

    def add(stage, rank, seconds):
        if seconds is None:
            return
        stages.setdefault(stage, []).append((rank, seconds))

    # committed solver-validation fixtures: pentagon solve+certify per ring
    for fx in ("solver_validation_r13.json", "solver_validation_r45.json", "solver_probe_89_tranche1.json"):
        p = os.path.join(FIX, fx)
        if not os.path.exists(p):
            continue
        for r in json.load(open(p))["results"]:
            if "seconds" in r:
                add("pentagon_solve+certify", _rank_of_ring(r.get("ring", "")), r["seconds"])
    # R4 completeness certificates
    p = os.path.join(FIX, "r4_completeness_certificates.json")
    if os.path.exists(p):
        for r in json.load(open(p))["results"]:
            if "seconds" in r:
                add("r4_completeness", _rank_of_ring(r.get("ring", "")), r["seconds"])
    # per-cat classifier timings (ranks 6-7 chain verdicts); when BATCH_DIR is set the bucket key
    # upgrades from rank to the PENTAGON-KEY-COUNT band -- the real cost driver (the
    # FR_7_1_0_14 lesson: density x degree, not rank)
    vp = os.environ.get("R67_VERDICTS", "")
    bd = os.environ.get("BATCH_DIR", "")
    if vp and os.path.exists(vp):
        for cat, r in json.load(open(vp))["results"].items():
            key = _rank_of_ring(cat)
            if bd:
                sp = os.path.join(bd, cat)
                if os.path.exists(sp):
                    nf = len(json.load(open(sp)).get("F", {}))
                    key = ("nF<500" if nf < 500 else "nF<1500" if nf < 1500 else
                           "nF<3000" if nf < 3000 else "nF>=3000")
            add("classify_full_ladder", key, r.get("time"))
    # ring_pipeline artifacts from run dirs
    for d in run_dirs:
        for p in glob.glob(os.path.join(d, "*", "ring_result.json")):
            r = json.load(open(p))
            rank = (r.get("object") or {}).get("rank")
            add("pipeline_total", rank, (r.get("timings") or {}).get("total_seconds"))
            pent = r.get("pentagon") or {}
            add("pipeline_pentagon", rank, pent.get("seconds"))
            if "r4" in r:
                add("pipeline_r4", rank, r["r4"].get("seconds"))
            for b in r.get("braidings", []):
                add("pipeline_hexagon+classify", rank, b.get("seconds"))

    doc = {"schema": "timing-profile@v1",
           "advisory": "wall-clock telemetry; machine/load dependent; NEVER part of the trust chain",
           "stages": {k: _bucket(v) for k, v in sorted(stages.items())}}
    out = os.path.join(FIX, "timing_profile.json")
    json.dump(doc, open(out, "w"), indent=1, sort_keys=True)
    for st, b in doc["stages"].items():
        print("%-26s %s" % (st, {rk: "n=%d med=%ss p90=%ss max=%ss" % (v["n"], v["median_s"], v["p90_s"], v["max_s"])
                                 for rk, v in b.items()}))
    print("wrote", out)


if __name__ == "__main__":
    main(sys.argv[1:])
