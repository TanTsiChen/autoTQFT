"""Export an AnyonWiki category to JSON for the Julia/Oscar verifier (Phase 0 bridge).
Reads the RAW ~63-digit pentagon-solution data and recognises each F-symbol at FULL precision
(`db_numeric_categories.recognize_minpoly_hp`) to the TRUE minimal polynomial + value -- NOT the
loose-tolerance fit that violates the axioms by ~1e-30. Each value is {"rat":[p,q]} or
{"coeffs":[ascending int minpoly],"re":..,"im":0.0}; Julia rebuilds it exactly. Recognition is
untrusted (propose); the exact verify happens in Julia."""
import json, os, glob, sys
import db_anyonwiki as AW, db_numeric_categories as DNC
import db_schema as DBS

def export(ring_id, out, cat=None):
    root = AW.corpus_dir()
    ncdir = os.path.join(root, "data", "NumericCategories", ring_id)
    cdir = os.path.join(ncdir, cat) if cat else sorted(glob.glob(os.path.join(ncdir, "cat_*")))[0]
    sc = DNC._rows(os.path.join(ncdir, ring_id + "_structconst.txt"))         # labels/N (cheap)
    labels = sorted({int(t) for row in sc for t in row[:3]})
    N = [[str(int(a)), str(int(b)), str(int(c)), 1] for a, b, c in (row[:3] for row in sc)]
    cid = os.path.basename(cdir).replace("cat_", "")
    F, R, unrec, seen = {}, {}, [], {}
    for row in DNC._rows(os.path.join(cdir, cid + "_pentsol.txt")):
        if len(row) < 8:
            continue
        key = "|".join(row[:6]); seen[("F", key)] = seen.get(("F", key), 0) + 1
        r = DNC.recognize_minpoly_hp(row[6], row[7])
        (unrec.append("F[%s]" % key) if r is None else F.__setitem__(key, r))
    hexp = os.path.join(cdir, cid + "_hexsol.txt")                    # R-symbols (for hexagon)
    if os.path.exists(hexp):
        for row in DNC._rows(hexp):
            if len(row) < 5:
                continue
            key = "|".join(row[:3]); seen[("R", key)] = seen.get(("R", key), 0) + 1
            r = DNC.recognize_minpoly_hp(row[3], row[4])
            (unrec.append("R[%s]" % key) if r is None else R.__setitem__(key, r))
    mult_free = all(v <= 1 for v in seen.values())                   # a repeated key => matrix-valued
    o = {"schema": DBS.SPEC_V1, "ring": ring_id, "cat": os.path.basename(cdir),
         "labels": [str(a) for a in labels], "unit": "1", "N": N, "F": F, "R": R,
         "unrecognised": unrec, "multiplicity_free": mult_free}
    DBS.validate_spec(o)                          # producer-authoritative: never write an off-contract spec
    json.dump(o, open(out, "w"))
    return {"ring": ring_id, "cat": os.path.basename(cdir), "nF": len(F), "nR": len(R),
            "unrecognised": len(unrec), "multiplicity_free": mult_free}

if __name__ == "__main__":
    print(export(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None))
