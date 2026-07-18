"""Export an AnyonWiki category to JSON for the Julia/Oscar verifier (Phase 0 bridge).
Reads the RAW ~63-digit pentagon-solution data and recognises each F-symbol at FULL precision
(`db_numeric_categories.recognize_minpoly_hp`) to the TRUE minimal polynomial + value -- NOT the
loose-tolerance fit that violates the axioms by ~1e-30. Each value is {"rat":[p,q]} or
{"coeffs":[ascending int minpoly],"re":..,"im":0.0}; Julia rebuilds it exactly. Recognition is
untrusted (propose); the exact verify happens in Julia."""
import json, os, glob, sys
import db_anyonwiki as AW, db_numeric_categories as DNC

def export(ring_id, out, cat=None):
    root = AW.corpus_dir()
    ncdir = os.path.join(root, "data", "NumericCategories", ring_id)
    cdir = os.path.join(ncdir, cat) if cat else sorted(glob.glob(os.path.join(ncdir, "cat_*")))[0]
    sc = DNC._rows(os.path.join(ncdir, ring_id + "_structconst.txt"))         # labels/N (cheap)
    labels = sorted({int(t) for row in sc for t in row[:3]})
    N = [[str(int(a)), str(int(b)), str(int(c)), 1] for a, b, c in (row[:3] for row in sc)]
    cid = os.path.basename(cdir).replace("cat_", "")
    F, R, unrec = {}, {}, []
    for row in DNC._rows(os.path.join(cdir, cid + "_pentsol.txt")):
        if len(row) < 8:
            continue
        key = "|".join(row[:6]); r = DNC.recognize_minpoly_hp(row[6], row[7])
        (unrec.append("F[%s]" % key) if r is None else F.__setitem__(key, r))
    hexp = os.path.join(cdir, cid + "_hexsol.txt")                    # R-symbols (for hexagon)
    if os.path.exists(hexp):
        for row in DNC._rows(hexp):
            if len(row) < 5:
                continue
            key = "|".join(row[:3]); r = DNC.recognize_minpoly_hp(row[3], row[4])
            (unrec.append("R[%s]" % key) if r is None else R.__setitem__(key, r))
    o = {"ring": ring_id, "labels": [str(a) for a in labels], "unit": "1", "N": N,
         "F": F, "R": R, "unrecognised": unrec}
    json.dump(o, open(out, "w"))
    nalg = sum(1 for x in F.values() if "coeffs" in x)
    print("exported %s cat=%s -> %d F (%d alg), %d R, %d unrecognised"
          % (ring_id, os.path.basename(cdir), len(F), nalg, len(R), len(unrec)))
    return len(unrec)

if __name__ == "__main__":
    export(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
