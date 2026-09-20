"""st_intake: the S/T-only VERLINDE intake lane (step 5, #44) -- an object-level record (S
matrix + twists, NO N/F/R) becomes a spec@v1 for the solver lane, plus an EXPECTED sidecar
(twists mod 1, c) for the closed-loop grade after the pipeline completes it.

Verlinde: N_ab^c = sum_x S_ax S_bx conj(S_cx) / S_ux with u the unit row (the row of positive
entries = quantum dims / D; detected, never assumed). The numerical integrality
gate refuses nonfinite arithmetic and residuals outside its absolute tolerance.
INTAKE_REJECTED means no integer proposal under this numerical profile, not a
proof that the source or an underlying category is invalid.

Sources (external corpora stay LOCAL, never redistributed):
  aw <ring> <t> <out>   AnyonWiki smat_<t>.csv of a ring (ANYONWIKI_DIR)
  raw <in.json> <out>   {"S": [[re or [re,im], ...]], "twists": [h...], "c": q} JSON
  validate-aw           CALIBRATION sweep: for EVERY S block on EVERY parseable AW ring,
                        Verlinde(S) must reproduce the ring's own N tensor; every source
                        ring, parse error and not-applicable no-S ring is accounted for
                        -> fixtures/st_intake_validation.json
"""
import json
import math
import numbers
import os
import sys

from autotqft.evidence import category_contract as DBS


def _unit_row(S, tol):
    cands = [u for u in range(len(S)) if all(z.real > tol and abs(z.imag) <= tol for z in S[u])]
    return cands[0] if len(cands) == 1 else None


def verlinde_N(S, tol=1e-6):
    """S: list of rows of complex.  Returns (N dict on 0-based labels, unit_row) or (None, reason)."""
    if (isinstance(tol, bool) or not isinstance(tol, numbers.Real) or
            not math.isfinite(tol) or tol < 0):
        return None, "tolerance must be a finite nonnegative real"
    r = len(S)
    if any(len(row) != r for row in S):
        return None, "S not square"
    if any(not (math.isfinite(z.real) and math.isfinite(z.imag))
           for row in S for z in row):
        return None, "nonfinite S entry"
    u = _unit_row(S, tol)
    if u is None:
        return None, "no unique all-positive unit row"
    N = {}
    for a in range(r):
        for b in range(a, r):                              # symmetry N_ab^c = N_ba^c checked implicitly
            for c in range(r):
                z = sum(S[a][x] * S[b][x] * S[c][x].conjugate() / S[u][x] for x in range(r))
                if not (math.isfinite(z.real) and math.isfinite(z.imag)):
                    return None, "nonfinite Verlinde arithmetic at (%d,%d,%d)" % (a, b, c)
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


def validate_aw(root=None, out=None):
    """Account for the corpus and test every available S block against its N."""
    import db_anyonwiki as AW
    ok, rejected, mismatched = [], [], []
    parse_errors, rings_without_s = [], []
    n_source_rings = 0
    for rec in AW.iter_corpus(root):
        n_source_rings += 1
        if "error" in rec:
            parse_errors.append({
                "ring": rec.get("id"),
                "error": rec.get("error", "unspecified parse error"),
            })
            continue
        if not rec.get("smatrices"):
            rings_without_s.append(rec["id"])
            continue
        ring = rec["id"]
        block_ids = rec.get(
            "modular_block_ids", list(range(1, len(rec["smatrices"]) + 1)))
        for local_index, raw_s in enumerate(rec["smatrices"]):
            block = block_ids[local_index]
            S = [[complex(x) for x in row] for row in raw_s]
            res = verlinde_N(S)
            key = {"ring": ring, "smatrix_block": block}
            if res[0] is None:
                rejected.append({**key, "reason": res[1]})
                continue
            N, u = res
            theirs = {k: v for k, v in rec["N"].items() if v}
            if u != 0:                                     # relabel ours so unit -> their 0
                order = [u] + [i for i in range(len(S)) if i != u]
                pos = {lab: i for i, lab in enumerate(order)}
                N = {
                    (pos[a], pos[b], pos[c]): n
                    for (a, b, c), n in N.items()
                }
            (ok if N == theirs else mismatched).append(
                key if N == theirs else {
                    **key, "n_ours": len(N), "n_theirs": len(theirs)})
    n_s_blocks = len(ok) + len(rejected) + len(mismatched)
    source_projection_complete = n_source_rings > 0 and not parse_errors
    scientific_pass = (
        source_projection_complete and not rejected and not mismatched)
    doc = {
        "schema": "st-intake-validation@v2",
        "summary": {
            "source_rings": n_source_rings,
            "rings_without_s": len(rings_without_s),
            "s_blocks": n_s_blocks,
            "exact_N_reproduction": len(ok),
            "rejected": len(rejected),
            "mismatched": len(mismatched),
            "parse_errors": len(parse_errors),
        },
        "source_projection_complete": source_projection_complete,
        "scientific_pass": scientific_pass,
        "note": (
            "Every source ring is enumerated. For every parseable AnyonWiki S "
            "block, Verlinde(their S) is compared with the ring's own integer N "
            "tensor. The 1e-6 numerical integrality gate proposes that integer "
            "tensor; it is not an exact certificate for the external decimal S. "
            "Parse errors, rejected blocks, and mismatches fail this calibration "
            "closed; rings without S data are explicitly not applicable."),
        "ok_blocks": sorted(
            ok, key=lambda row: (row["ring"], row["smatrix_block"])),
        "rings_without_s": sorted(rings_without_s),
        "parse_errors": parse_errors,
        "rejected": rejected,
        "mismatched": mismatched,
    }
    if out is None:
        out = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "fixtures", "st_intake_validation.json")
    json.dump(doc, open(out, "w"), indent=1, sort_keys=True)
    print("validate-aw:", doc["summary"], "->", out)
    return doc


if __name__ == "__main__":
    if sys.argv[1] == "validate-aw":
        d = validate_aw()
        sys.exit(0 if d["scientific_pass"] else 1)
    elif sys.argv[1] == "aw":
        ring, t, out = sys.argv[2], int(sys.argv[3]), sys.argv[4]
        S, rec = _aw_S(ring, t)
        tw = next(
            (row for row in rec["twist_blocks"][t] if row is not None),
            None)
        print(emit(S, out, twists=tw, tag="%s_smat%d" % (ring, t)))
    elif sys.argv[1] == "raw":
        j = json.load(open(sys.argv[2]))
        S = [[complex(x[0], x[1]) if isinstance(x, list) else complex(x) for x in row]
             for row in j["S"]]
        print(emit(S, sys.argv[3], twists=j.get("twists"), c=j.get("c"),
                   tag=j.get("tag", "raw")))
    else:
        raise SystemExit("usage: st_intake.py validate-aw | aw <ring> <t> <out> | raw <in> <out>")
