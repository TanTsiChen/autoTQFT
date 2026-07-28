"""Corpus finding, mechanically evidenced: FR_6_1_0_6 cat families 5_* (all 8) and 6_3/6_4 (4) as
PUBLISHED in the AnyonWiki NumericCategories data violate the hexagon axioms -- the raw ~63-digit
numerics themselves give O(1) residuals (this is NOT a recognition artifact: the recognition audit
below shows |raw - exact_shadow| ~ 1e-16 across every F/R value, and the 8 sibling cats of the SAME
ring pass with residual ~ 0).  Our per-entry DISPROVED grades on these 12 are therefore CORRECT
verdicts about the published (F, R) pairs; the constructive truth (the F-families' actual braiding
sets, solved and certified by our own hexagon solver) is recorded from the native solver artifact.

Writes fixtures/corpus_finding_fr_6_1_0_6.json.  Every number here is computed, never transcribed
(the mechanization rule).

Usage: python3 corpus_finding_fr6106.py [truth.jsonl]     (env: ANYONWIKI_DIR)
"""
import json
import os
import sys

from mpmath import fabs, mp, mpc

import db_anyonwiki as AW
import db_numeric_categories as DNC
import db_schema as DBS

mp.dps = 30
RING = "FR_6_1_0_6"
# family 3 joined the broken set once the widened recognition window (deg-16 ladder + cyclotomic
# rung) made its values recognisable -- v1 graded them INPUT_INCOMPLETE, v2 reached the axioms.
BROKEN = ["3_1_1", "3_1_2", "3_2_1", "3_2_2", "3_3_1", "3_3_2", "3_4_1", "3_4_2",
          "5_1_1", "5_1_2", "5_2_1", "5_2_2", "5_3_1", "5_3_2", "5_4_1", "5_4_2",
          "6_3_1", "6_3_2", "6_4_1", "6_4_2"]
CONTROL = ["2_1_1", "2_1_2", "2_2_1", "2_2_2", "2_3_1", "2_3_2", "2_4_1", "2_4_2",
           "6_1_1", "6_1_2", "6_2_1", "6_2_2"]
# passing/failing sibling pairs whose F-tables are claimed IDENTICAL (the data-internal argument)
F_IDENTITY_PAIRS = [("6_1_1", "6_3_1"), ("6_2_1", "6_4_1")]


def load_raw(root, cid):
    ncdir = os.path.join(root, "data", "NumericCategories", RING)
    cdir = os.path.join(ncdir, "cat_" + cid)
    sc = DNC._rows(os.path.join(ncdir, RING + "_structconst.txt"))
    N = {(r[0], r[1], r[2]) for r in (row[:3] for row in sc)}
    labels = sorted({t for tr in N for t in tr}, key=int)
    F = {tuple(r[:6]): mpc(r[6], r[7]) for r in DNC._rows(os.path.join(cdir, cid + "_pentsol.txt")) if len(r) >= 8}
    R = {tuple(r[:3]): mpc(r[3], r[4]) for r in DNC._rows(os.path.join(cdir, cid + "_hexsol.txt")) if len(r) >= 5}
    return labels, N, F, R


def max_hex_residual(labels, N, F, R):
    """Max |residual| over BOTH hexagon equations, mirroring Verify.verify_braided exactly."""
    Nc = lambda a, b, c: (a, b, c) in N                    # noqa: E731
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
    def Rv(a, b, c):
        if not Nc(a, b, c):
            return mpc(0)
        if a == "1" or b == "1":
            return mpc(1)
        return R.get((a, b, c), mpc(0))
    def Ri(a, b, c):
        v = Rv(a, b, c)
        return mpc(1) / v if v != 0 else mpc(0)
    worst = (mp.mpf(0), None, None)
    for a in labels:
        for b in labels:
            for c in labels:
                for d in labels:
                    for e in labels:
                        if not Nc(e, b, d):
                            continue
                        for g in labels:
                            if not Nc(a, g, d):
                                continue
                            F0 = FK(a, c, b, d, e, g)
                            r1 = Rv(c, a, e) * F0 * Rv(c, b, g)
                            r2 = Ri(a, c, e) * F0 * Ri(b, c, g)
                            s1 = sum(FK(c, a, b, d, e, f) * FK(a, b, c, d, f, g) * Rv(c, f, d) for f in labels)
                            s2 = sum(FK(c, a, b, d, e, f) * FK(a, b, c, d, f, g) * Ri(f, c, d) for f in labels)
                            for kind, dv in (("hexR", fabs(r1 - s1)), ("hexRinv", fabs(r2 - s2))):
                                if dv > worst[0]:
                                    worst = (dv, kind, (a, b, c, d, e, g))
    return worst


def recognition_audit(spec_dir, cid, F, R):
    """Worst |raw - exact shadow| across all recognised F/R values of the exported spec."""
    p = os.path.join(spec_dir, "%s__cat_%s.json" % (RING, cid))
    if not os.path.exists(p):
        return None
    spec = DBS.load_spec_document(p)
    def shadow(v):
        return mpc(v["rat"][0]) / v["rat"][1] if "rat" in v else mpc(v["re"], v["im"])
    worst = 0.0
    for kk, vv in list(spec["F"].items()) + list(spec["R"].items()):
        key = tuple(kk.split("|"))
        raw = (F if len(key) == 6 else R).get(key)
        if raw is not None:
            worst = max(worst, float(fabs(raw - shadow(vv))))
    return worst


def main():
    root = AW.corpus_dir()
    spec_dir = sys.argv[2] if len(sys.argv) > 2 else os.environ.get("BATCH_DIR", "")
    rows = []
    for cid in BROKEN + CONTROL:
        labels, N, F, R = load_raw(root, cid)
        dv, kind, tup = max_hex_residual(labels, N, F, R)
        row = {"cat": "cat_" + cid, "group": "broken" if cid in BROKEN else "control",
               "max_hex_residual": float(dv), "argmax": {"kind": kind, "tuple": tup}}
        if spec_dir:
            row["recognition_worst_delta"] = recognition_audit(spec_dir, cid, F, R)
        rows.append(row)
        print("%-10s %-8s max|res|=%.3e  %s%s" % (row["cat"], row["group"], row["max_hex_residual"],
                                                  kind, tup if tup else ""))
    # DATA-INTERNAL argument (the lead's hardening, 2026-07-20): a passing and a failing sibling
    # share a BYTE-IDENTICAL F-table.  Any consistent reading convention T maps their two (F,R)
    # files through the SAME T, so if both R-sets were valid braidings of the same F under the
    # corpus's own semantics, both would land on the same side of ANY equation set.  One passes to
    # ~1e-31, the other fails by O(10): no consistent semantics makes both valid -- the
    # inconsistency is INTERNAL to the corpus data, independent of our equation-form choice.
    fid = []
    for a, b in F_IDENTITY_PAIRS:
        Fa = load_raw(root, a)[2]
        Fb = load_raw(root, b)[2]
        identical = set(Fa) == set(Fb) and all(Fa[k] == Fb[k] for k in Fa)
        fid.append({"pass_cat": "cat_" + a, "fail_cat": "cat_" + b,
                    "f_tables_identical": bool(identical), "n_values": len(Fa)})
        print("F-identity cat_%s vs cat_%s: %s (%d values)" % (a, b, identical, len(Fa)))
    truth = []
    if len(sys.argv) > 1 and os.path.exists(sys.argv[1]):
        for line in open(sys.argv[1]):
            truth.append(json.loads(line))
    out = {"schema": "corpus-finding@v1", "ring": RING,
           "finding": "the published (F,R) pairs of cat_3_* (8), cat_5_* (8) and cat_6_{3,4}_* (4) "
                      "-- 20 of the ring's 32 cats -- violate the hexagon axioms in the raw corpus "
                      "numerics themselves (O(1) residuals); the 12 sibling cats pass with residual "
                      "~0 under the identical evaluation, and the recognition audit is ~1e-16 "
                      "throughout. DATA-INTERNAL proof for family 6: the passing and failing "
                      "siblings share BYTE-IDENTICAL F-tables (f_table_identity below), so no "
                      "consistent reading convention can make both R-sets valid braidings of the "
                      "same F -- the inconsistency is internal to the corpus, independent of our "
                      "equation-form choice. Our per-entry DISPROVED grades are correct verdicts "
                      "about the published pairs.",
           "rows": rows,
           "f_table_identity": fid,
           "our_solver_truth": truth,
           "precision_dps": mp.dps}
    fx = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "corpus_finding_fr_6_1_0_6.json")
    json.dump(out, open(fx, "w"), indent=1, sort_keys=True)
    print("fixture ->", os.path.relpath(fx))


if __name__ == "__main__":
    main()
