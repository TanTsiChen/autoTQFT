"""Corpus finding #2, mechanically evidenced: FR_7_1_2_12's ENTIRE published categorification data
(all 4 cats -- the ring has no others in the corpus) violates the PENTAGON axiom in the raw
~63-digit numerics themselves.  Companion to corpus_finding_fr6106.py (hexagon findings); same
protocol: evaluate the checker's failing equation directly on the raw corpus data (no recognition
in the loop), audit recognition separately, record our solver's constructive truth (what the ring's
certified categorifications ACTUALLY are, from the ring_pipeline N-only run).

Writes fixtures/corpus_finding_fr_7_1_2_12.json.  Every number computed, never transcribed.

Usage: python3 corpus_finding_fr71212.py [ring_result.json]     (env: ANYONWIKI_DIR, BATCH_DIR)
"""
import json
import os
import sys

from mpmath import fabs, mp, mpc

import db_anyonwiki as AW
import db_numeric_categories as DNC
import db_schema as DBS

mp.dps = 30
RING = "FR_7_1_2_12"
CATS = ["1_0_1", "1_0_2", "2_0_1", "2_0_2"]
# the exact checker's reported violation for all four: pentagon (a,b,c,d,e,f | g,k,l)
TUP = ("3", "6", "2", "4", "6", "6", "7", "7", "4")


def load_raw(root, cid):
    ncdir = os.path.join(root, "data", "NumericCategories", RING)
    cdir = os.path.join(ncdir, "cat_" + cid)
    sc = DNC._rows(os.path.join(ncdir, RING + "_structconst.txt"))
    N = {(r[0], r[1], r[2]) for r in (row[:3] for row in sc)}
    F = {tuple(r[:6]): mpc(r[6], r[7]) for r in DNC._rows(os.path.join(cdir, cid + "_pentsol.txt")) if len(r) >= 8}
    labels = sorted({t for tr in N for t in tr}, key=int)
    return labels, N, F


def pentagon_residual(labels, N, F, tup):
    """The checker's pentagon residual at (a,b,c,d,e,f | g,k,l), mirroring verify_fusion_category."""
    Nc = lambda x, y, z: (x, y, z) in N                    # noqa: E731
    def FK(a, b, c, d, e, f):
        if not (Nc(a, b, e) and Nc(e, c, d) and Nc(b, c, f) and Nc(a, f, d)):
            return mpc(0)
        if a == "1":
            return mpc(1) if (e == b and f == d) else mpc(0)
        if b == "1":
            return mpc(1) if (e == a and f == c) else mpc(0)
        if c == "1":
            return mpc(1) if (e == d and f == b) else mpc(0)
        return F.get((a, b, c, d, e, f), mpc(0))
    a, b, c, d, e, f, g, k, l = tup
    lhs = FK(f, c, d, e, g, l) * FK(a, b, l, e, f, k)
    rhs = sum(FK(a, b, c, g, f, h) * FK(a, h, d, e, g, k) * FK(b, c, d, k, h, l) for h in labels)
    return fabs(lhs - rhs)


def recognition_audit(spec_dir, cid, F):
    p = os.path.join(spec_dir, "%s__cat_%s.json" % (RING, cid))
    if not os.path.exists(p):
        return None
    spec = DBS.load_spec_document(p)
    def shadow(v):
        return mpc(v["rat"][0]) / v["rat"][1] if "rat" in v else mpc(v["re"], v["im"])
    worst = 0.0
    for kk, vv in spec["F"].items():
        raw = F.get(tuple(kk.split("|")))
        if raw is not None:
            worst = max(worst, float(fabs(raw - shadow(vv))))
    return worst


def main():
    root = AW.corpus_dir()
    spec_dir = os.environ.get("BATCH_DIR", "")
    rows = []
    for cid in CATS:
        labels, N, F = load_raw(root, cid)
        dv = pentagon_residual(labels, N, F, TUP)
        row = {"cat": "cat_" + cid, "pentagon_residual_at_reported_tuple": float(dv),
               "tuple": {"abcdef": TUP[:6], "gkl": TUP[6:]}}
        if spec_dir:
            row["recognition_worst_delta"] = recognition_audit(spec_dir, cid, F)
        rows.append(row)
        print("%-10s |pentagon residual| = %.6e   recognition worst = %s"
              % (row["cat"], row["pentagon_residual_at_reported_tuple"], row.get("recognition_worst_delta")))
    truth = None
    if len(sys.argv) > 1 and os.path.exists(sys.argv[1]):
        r = json.load(open(sys.argv[1]))
        truth = {"pipeline_status": r["pipeline_status"], "pentagon": r.get("pentagon"),
                 "r4": r.get("r4"), "gauge": r.get("gauge"),
                 "f_classes": [{k: c.get(k) for k in ("k", "verdict", "gauge_class")} for c in r.get("f_classes", [])],
                 "braidings": [{k: b.get(k) for k in ("f_k", "k", "verdict", "status", "twist_h")}
                               for b in r.get("braidings", [])]}
    out = {"schema": "corpus-finding@v1", "ring": RING,
           "finding": "ALL 4 published cats of this ring (its entire corpus categorification data) "
                      "violate the pentagon axiom in the raw corpus numerics themselves; the exact "
                      "checker's DISPROVED grades are correct verdicts about the published F-tables. "
                      "The ring's actual certified categorifications are recorded from the "
                      "ring_pipeline N-only solve (our_solver_truth).",
           "rows": rows, "our_solver_truth": truth, "precision_dps": mp.dps}
    fx = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "corpus_finding_fr_7_1_2_12.json")
    json.dump(out, open(fx, "w"), indent=1, sort_keys=True)
    print("fixture ->", os.path.relpath(fx))


if __name__ == "__main__":
    main()
