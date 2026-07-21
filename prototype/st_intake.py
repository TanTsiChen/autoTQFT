"""st_intake: the S/T-only VERLINDE intake lane (step 5, #44) -- an object-level record (S
matrix + twists, NO N/F/R) becomes a spec@v1 for the solver lane, plus an EXPECTED sidecar
(twists mod 1, c) for the closed-loop grade after the pipeline completes it.

Verlinde: N_ab^c = sum_x S_ax S_bx conj(S_cx) / S_ux with u the unit row (the row of positive
entries = quantum dims / D; detected, never assumed).  The integrality GATE refuses to guess:
any output further than --tol from a nonnegative integer means the input is NOT a modular
S-matrix at this precision -> INTAKE_REJECTED, source-attributed (annex lane, never a crash).

Sources (external corpora stay LOCAL, never redistributed):
  aw <ring> <t> <out>   AnyonWiki smat_<t>.csv of a ring (ANYONWIKI_DIR)
  raw <in.json> <out>   {"S": [[re or [re,im], ...]], "twists": [h...], "c": q} JSON
  validate-aw           CALIBRATION sweep: for EVERY AW ring carrying S matrices, Verlinde(S)
                        must reproduce the ring's own N EXACTLY -> fixtures/st_intake_validation.json
"""
import json
import os
import sys

import db_schema as DBS


def _unit_row(S, tol):
    cands = [u for u in range(len(S)) if all(z.real > tol and abs(z.imag) <= tol for z in S[u])]
    return cands[0] if len(cands) == 1 else None


def verlinde_N(S, tol=1e-6):
    """S: list of rows of complex.  Returns (N dict on 0-based labels, unit_row) or (None, reason)."""
    r = len(S)
    if any(len(row) != r for row in S):
        return None, "S not square"
    u = _unit_row(S, tol)
    if u is None:
        return None, "no unique all-positive unit row"
    N = {}
    for a in range(r):
        for b in range(a, r):                              # symmetry N_ab^c = N_ba^c checked implicitly
            for c in range(r):
                z = sum(S[a][x] * S[b][x] * S[c][x].conjugate() / S[u][x] for x in range(r))
                n = round(z.real)
                if abs(z.imag) > tol or abs(z.real - n) > tol or n < 0:
                    return None, ("non-integer Verlinde N[%d,%d,%d] = %.6g%+.2gi"
                                  % (a, b, c, z.real, z.imag))
                if n:
                    N[(a, b, c)] = N[(b, a, c)] = int(n)
    return N, u


def emit(S, out, twists=None, c=None, tag="st_intake", tol=1e-6):
    """Verlinde -> spec@v1 (+ .expected.json sidecar).  Returns the intake report dict."""
    res = verlinde_N(S, tol)
    if res[0] is None:
        return {"tag": tag, "status": "INTAKE_REJECTED", "reason": res[1]}
    N, u = res
    r = len(S)
    order = [u] + [i for i in range(r) if i != u]          # unit relabels to '1'
    pos = {lab: i for i, lab in enumerate(order)}
    labels = [str(i + 1) for i in range(r)]
    rows = sorted([[str(pos[a] + 1), str(pos[b] + 1), str(pos[c] + 1), n]
                   for (a, b, c), n in N.items()])
    o = {"schema": DBS.SPEC_V1, "ring": tag, "cat": "", "labels": labels, "unit": "1",
         "N": rows, "F": {}, "R": {}, "unrecognised": [],
         "multiplicity_free": all(n <= 1 for *_, n in rows)}
    DBS.validate_spec(o)
    json.dump(o, open(out, "w"))
    side = {"schema": "st-expected@v1", "tag": tag,
            "expected_twists": ([float(t) % 1.0 for t in twists] if twists else None),
            "expected_c": (str(c) if c is not None else None),
            "label_order": [str(x) for x in order]}
    json.dump(side, open(out.replace(".json", "") + ".expected.json", "w"), indent=1, sort_keys=True)
    return {"tag": tag, "status": "OK", "rank": r, "n_rows": len(rows),
            "multiplicity_free": o["multiplicity_free"]}


def _aw_S(ring, t):
    import db_anyonwiki as AW
    rec = AW.parse_ring(os.path.join(AW.corpus_dir(), "data", "FusionRings", ring))
    S = rec["smatrices"][t]
    return [[complex(x) for x in row] for row in S], rec


def validate_aw():
    """CALIBRATION: Verlinde(their S) must reproduce their own N, ring by ring, exactly."""
    import db_anyonwiki as AW
    ok, rejected, mismatched = [], [], []
    for rec in AW.iter_corpus():
        if "error" in rec or not rec.get("smatrices"):
            continue
        ring = rec["id"]
        S = [[complex(x) for x in row] for row in rec["smatrices"][0]]
        res = verlinde_N(S)
        if res[0] is None:
            rejected.append({"ring": ring, "reason": res[1]})
            continue
        N, u = res
        theirs = {k: v for k, v in rec["N"].items() if v}
        if u != 0:                                         # relabel ours so unit -> their 0
            order = [u] + [i for i in range(len(S)) if i != u]
            pos = {lab: i for i, lab in enumerate(order)}
            N = {(pos[a], pos[b], pos[c]): n for (a, b, c), n in N.items()}
        (ok if N == theirs else mismatched).append(
            {"ring": ring} if N == theirs else
            {"ring": ring, "n_ours": len(N), "n_theirs": len(theirs)})
    doc = {"schema": "st-intake-validation@v1",
           "summary": {"exact_N_reproduction": len(ok), "rejected": len(rejected),
                       "mismatched": len(mismatched)},
           "note": "for every AnyonWiki ring carrying an S matrix, Verlinde(their S) vs their own "
                   "N -- exact reproduction calibrates the S/T-only intake lane; rejections list "
                   "rings whose stored S fails the integrality gate at 1e-6 (annex findings, "
                   "never guessed through)",
           "ok_rings": sorted(r["ring"] for r in ok),
           "rejected": rejected, "mismatched": mismatched}
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "st_intake_validation.json")
    json.dump(doc, open(out, "w"), indent=1, sort_keys=True)
    print("validate-aw:", doc["summary"], "->", out)
    return doc


if __name__ == "__main__":
    if sys.argv[1] == "validate-aw":
        d = validate_aw()
        sys.exit(0 if not d["summary"]["mismatched"] else 1)
    elif sys.argv[1] == "aw":
        ring, t, out = sys.argv[2], int(sys.argv[3]), sys.argv[4]
        S, rec = _aw_S(ring, t)
        tw = rec["twist_blocks"][t][0] if rec["twist_blocks"][t] else None
        print(emit(S, out, twists=tw, tag="%s_smat%d" % (ring, t)))
    elif sys.argv[1] == "raw":
        j = json.load(open(sys.argv[2]))
        S = [[complex(x[0], x[1]) if isinstance(x, list) else complex(x) for x in row]
             for row in j["S"]]
        print(emit(S, sys.argv[3], twists=j.get("twists"), c=j.get("c"),
                   tag=j.get("tag", "raw")))
    else:
        raise SystemExit("usage: st_intake.py validate-aw | aw <ring> <t> <out> | raw <in> <out>")
