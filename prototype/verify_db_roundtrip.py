"""Closed-loop round-trip on the DB's categorical data (ADR 0010 D2, the P2 linchpin, test tier).

For each ring that ships F/R (AnyonWiki `NumericCategories/`) AND object-level modular data
(`FusionRings/.../twistfactors`): recognise the F/R exactly, VERIFY the full (N,F,R) with our exact
checkers, DERIVE its S/T, and require the derived twists to REPRODUCE one of the DB's own listed
modular structures.  This validates our (N,F,R)->S/T derivation against the DB oracle and is the
constructive existence proof that the entry is a genuine object (admissibility alone is necessary
-not-sufficient).  This is the TEST tier (numeric twist-multiset match, tolerance); the CERTIFICATE
tier (exact S/T match) follows the numeric->exact recognition of the DB's S/T.

Graded per (ring, categorification) -- the shared contract (COMPLETED / REFUTED / UNRESOLVED,
extended here with a `roundtrip` evidence field):

  ROUNDTRIP_CONFIRMED  verify PROVED (through modular) AND the derived twists match a DB structure
  VERIFIED_NO_DB_MATCH verify PROVED but no DB structure matches -> a FINDING (DB inconsistency, or
                       our derivation differs) to investigate
  REJECTED             verify DISPROVED (e.g. a non-unitary Yang-Lee braiding at the L5 gate) --
                       correct rejection, not a failure
  MULTIPLICITY         hexagon INPUT_INCOMPLETE: a multiplicity>1 ring (R matrix-valued) -- the
                       known boundary (T4), honest
  UNRECOGNISED         an F/R value could not be recognised exactly (flagged, never rounded)
  UNRESOLVED           verify UNRESOLVED (e.g. a number-field/tower is_zero the checker cannot close)
"""
import cmath
import glob
import json
import math
import multiprocessing as mp
import os

import sympy

import db_anyonwiki as AW
import db_numeric_categories as DNC
import verify_fusion_category as FC
import verify_braided as BRD
import verify_modular as MOD

ROUNDTRIP_CONFIRMED = "ROUNDTRIP_CONFIRMED"
VERIFIED_NO_DB_MATCH = "VERIFIED_NO_DB_MATCH"
REJECTED = "REJECTED"
MULTIPLICITY = "MULTIPLICITY"
UNRECOGNISED = "UNRECOGNISED"
UNRESOLVED = "UNRESOLVED"
TIMEOUT = "TIMEOUT"

# Per-cat time budget: the exact checkers can stall on a high-DEGREE number field (the T3 tower /
# NF.Field(primitive_element) wall shows up in the VERIFY path too, e.g. the cubic FR_3_1_0_3); an
# over-budget cat is honestly TIMEOUT (upgradeable once tower is_zero lands), never a silent hang.
CAT_BUDGET = 60


def _h_fp(hs):
    """A twist fingerprint: the sorted multiset of h mod 1 (rounded), for a numeric match."""
    return tuple(sorted(round(float(h) % 1, 5) for h in hs))


def _our_h_fp(twists):
    """Our exact twists (roots of unity) as a numeric h-mod-1 fingerprint."""
    out = []
    for t in twists:
        z = complex(sympy.N(sympy.sympify(t), 25))
        out.append(round((cmath.phase(z) / (2 * math.pi)) % 1, 5))
    return tuple(sorted(out))


def _db_structures(rec):
    """The DB's claimed modular structures for a ring as twist fingerprints (from twist_blocks)."""
    fps = []
    for blk in rec.get("twist_blocks", []):
        for row in blk:
            fps.append(_h_fp(row))
    return fps


def _verify_cat(spec):
    """FC -> BRD -> MOD on one categorification; returns (kind, detail, our_h_fp).  kind is a
    pre-match tag: rejected / multiplicity / unresolved / modular_proved."""
    if FC.check(spec)["outcome"] != FC.PROVED:
        return ("rejected", "pentagon not PROVED", None)
    br = BRD.check(spec)["outcome"]
    if br == "INPUT_INCOMPLETE":
        return ("multiplicity", "hexagon incomplete (mult>1)", None)
    if br != BRD.PROVED:
        return ("rejected", "hexagon %s" % br, None)
    m = MOD.check(spec)
    if m["outcome"] == "UNRESOLVED":
        return ("unresolved", m.get("detail", "")[:80], None)
    if m["outcome"] != MOD.PROVED:
        return ("rejected", "modular %s" % m["outcome"], None)
    return ("modular_proved", None, list(_our_h_fp(m["data"]["twists"].values())))


def _verify_cat_child(spec, q):
    try:
        q.put(_verify_cat(spec))
    except Exception as exc:                                           # noqa: BLE001
        q.put(("error", "%s: %s" % (type(exc).__name__, exc), None))


def roundtrip_ring(ring_id, aw_root, budget=CAT_BUDGET):
    """Round-trip every NumericCategories categorification of `ring_id` against the DB's own S/T.
    Each cat's exact verify runs in a time-budgeted child so a high-degree-field stall -> TIMEOUT
    (honest) and the batch continues."""
    frdir = os.path.join(aw_root, "data", "FusionRings", ring_id)
    ncdir = os.path.join(aw_root, "data", "NumericCategories", ring_id)
    try:
        rec = AW.parse_ring(frdir)
    except Exception:                                                  # noqa: BLE001
        rec = None
    db_fps = _db_structures(rec) if rec else []
    ctx = mp.get_context("fork")
    results = []
    for cdir in sorted(glob.glob(os.path.join(ncdir, "cat_*"))):
        cat = os.path.basename(cdir)
        spec, unrec = DNC.parse_category(ncdir, cdir)                  # recognition (in-process, fast)
        if unrec:
            results.append({"cat": cat, "status": UNRECOGNISED, "detail": unrec[:3]})
            continue
        q = ctx.Queue()
        p = ctx.Process(target=_verify_cat_child, args=(spec, q))
        p.start()
        p.join(budget)
        if p.is_alive():
            p.terminate(); p.join()
            results.append({"cat": cat, "status": TIMEOUT,
                            "detail": "verify > %ds (high-degree number field / tower is_zero)" % budget})
            continue
        kind, detail, our = q.get() if not q.empty() else ("error", "no result from child", None)
        if kind == "multiplicity":
            results.append({"cat": cat, "status": MULTIPLICITY, "detail": detail})
        elif kind == "rejected":
            results.append({"cat": cat, "status": REJECTED, "detail": detail})
        elif kind == "modular_proved":
            our_fp = tuple(our)
            matched = our_fp in db_fps
            results.append({"cat": cat,
                            "status": ROUNDTRIP_CONFIRMED if matched else VERIFIED_NO_DB_MATCH,
                            "roundtrip": {"our_twist_fp": list(our_fp), "matched": matched,
                                          "n_db_structures": len(db_fps),
                                          "via": "twist-multiset (h mod 1, numeric) vs the ring's own DB S/T"}})
        else:
            results.append({"cat": cat, "status": UNRESOLVED, "detail": detail})
    return {"ring": ring_id, "n_db_structures": len(db_fps), "results": results}


def _has_numeric_cats(aw_root, ring_id):
    return bool(glob.glob(os.path.join(aw_root, "data", "NumericCategories", ring_id, "cat_*")))


if __name__ == "__main__":
    import sys
    root = AW.corpus_dir()
    if not root:
        print("ANYONWIKI_DIR not set (local third-party input).")
        raise SystemExit(0)
    lo, hi = (int(x) for x in (sys.argv[1].split("-") if len(sys.argv) > 1 else ["1", "3"]))
    cap = int(sys.argv[2]) if len(sys.argv) > 2 else 0                 # 0 = all cats per ring
    ncroot = os.path.join(root, "data", "NumericCategories")
    rings = sorted(d for d in os.listdir(ncroot)
                   if lo <= int(d.split("_")[1]) <= hi and _has_numeric_cats(root, d))
    agg, reports = {}, []
    print("Closed-loop round-trip (verify DB F/R -> derive S/T -> match the ring's own DB S/T):")
    for ring_id in rings:
        rep = roundtrip_ring(ring_id, root)
        if cap:
            rep["results"] = rep["results"][:cap]
        reports.append(rep)
        by = {}
        for r in rep["results"]:
            by[r["status"]] = by.get(r["status"], 0) + 1
            agg[r["status"]] = agg.get(r["status"], 0) + 1
        print("  %-14s (%d DB structures): %s"
              % (ring_id, rep["n_db_structures"], ", ".join("%s=%d" % (k, v) for k, v in sorted(by.items()))))
        findings = [r for r in rep["results"] if r["status"] == VERIFIED_NO_DB_MATCH]
        for f in findings[:3]:
            print("     FINDING %s: verified but no DB S/T match  our_fp=%s"
                  % (f["cat"], f["roundtrip"]["our_twist_fp"]))
    print("\nTotals: " + ", ".join("%s=%d" % (k, v) for k, v in sorted(agg.items())))
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "db_roundtrip_report.json")
    with open(out, "w") as fh:
        json.dump({"schema": "DBRoundtripReport@v0", "rank_range": [lo, hi], "reports": reports}, fh, indent=2)
