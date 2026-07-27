"""Closed-loop round-trip on the DB's categorical data (ADR 0010 D2, the P2 linchpin, test tier).

For each ring that ships finite-decimal F/R data (AnyonWiki
`NumericCategories/`) and twist rows (`FusionRings/.../twistfactors`), propose an
exact F/R candidate table, verify that candidate with our exact checkers, derive
its twists, and compare the resulting numeric twist multiset with the external
decimal rows.  This corroborates our (N,F,R)->T derivation against the DB
oracle; existence rests on the exact pentagon/hexagon/profile checker, not on a
numeric database match. This legacy Python lane is TEST-tier only: it neither
proves the external decimal source's exact identity nor compares S or categorical
equivalence.  The Julia lane carries exact internally derived T phases and
compares them to explicitly labeled rational candidates.

Graded per (ring, categorification) -- the shared contract (COMPLETED / REFUTED / UNRESOLVED,
extended here with a `roundtrip` evidence field):

  LEGACY_NUMERIC_TWIST_MATCH
                       verify PROVED and the numeric derived T multiset matches
                       an external decimal row within tolerance
  LEGACY_NUMERIC_TWIST_MISMATCH
                       verify PROVED but no numeric T row matches -> a finding
  NONPSEUDOUNITARY_BRAIDED
                       valid N/F/R outside the legacy pseudo-unitary modular-data
                       profile; not rejected and not promoted to an MTC without
                       pivotal/spherical/ribbon evidence
  NOT_MODULAR          pseudo-unitary braided category with nontrivial Muger center
  REJECTED             a universal based-ring/pentagon/hexagon axiom is DISPROVED
  MULTIPLICITY         hexagon INPUT_INCOMPLETE: a multiplicity>1 ring (R matrix-valued) -- the
                       known boundary (T4), honest
  UNRECOGNISED         no exact F/R candidate was admitted
  UNRESOLVED           verify UNRESOLVED, source parse failure, or an external
                       twist row whose exact candidate recognition is unresolved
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

LEGACY_NUMERIC_TWIST_MATCH = "LEGACY_NUMERIC_TWIST_MATCH"
LEGACY_NUMERIC_TWIST_MISMATCH = "LEGACY_NUMERIC_TWIST_MISMATCH"
REJECTED = "REJECTED"
MULTIPLICITY = "MULTIPLICITY"
UNRECOGNISED = "UNRECOGNISED"
UNRESOLVED = "UNRESOLVED"
TIMEOUT = "TIMEOUT"
NONPSEUDOUNITARY_BRAIDED = "NONPSEUDOUNITARY_BRAIDED"
NOT_MODULAR = "NOT_MODULAR"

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
            if row is not None:
                fps.append(_h_fp(row))
    return fps


def _verify_cat(spec):
    """FC -> BRD -> MOD on one categorification; returns (kind, detail, our_h_fp).  kind is a
    pre-match tag: rejected / multiplicity / unresolved / modular_proved."""
    fc = FC.check(spec)
    if fc["outcome"] == FC.UNSUPPORTED:
        return ("multiplicity", "Python v1 pentagon/hexagon lane unsupported (mult>1)", None)
    if fc["outcome"] == FC.DISPROVED:
        return ("rejected", "pentagon DISPROVED", None)
    if fc["outcome"] != FC.PROVED:
        return ("unresolved", "pentagon %s" % fc["outcome"], None)
    br = BRD.check(spec)
    if br["outcome"] == BRD.UNSUPPORTED:
        return ("multiplicity", "hexagon unsupported (mult>1)", None)
    if br["outcome"] == BRD.DISPROVED:
        return ("rejected", "hexagon DISPROVED", None)
    if br["outcome"] != BRD.PROVED:
        return ("unresolved", "hexagon %s" % br["outcome"], None)
    m = MOD.check(spec)
    if m["outcome"] == MOD.NOT_UNITARY:
        return ("nonpseudounitary_braided", m.get("detail", "")[:120], None)
    if m["outcome"] == MOD.NOT_MODULAR:
        return ("not_modular", m.get("detail", "")[:120], None)
    if m["outcome"] == MOD.UNRESOLVED:
        return ("unresolved", m.get("detail", "")[:80], None)
    if m["outcome"] == MOD.DISPROVED:
        return ("rejected", "modular ladder surfaced DISPROVED", None)
    if m["outcome"] != MOD.PROVED:
        return ("unresolved", "modular profile %s" % m["outcome"], None)
    return ("modular_proved", None, list(_our_h_fp(m["data"]["twists"].values())))


def _verify_cat_child(spec, q):
    try:
        q.put(_verify_cat(spec))
    except Exception as exc:                                           # noqa: BLE001
        q.put(("error", "%s: %s" % (type(exc).__name__, exc), None))


def _select_categories(cdirs, max_cats):
    """Return a deterministic diagnostic prefix and whether it is exhaustive."""
    if max_cats < 0:
        raise ValueError("max_cats must be nonnegative")
    selected = cdirs[:max_cats] if max_cats else cdirs
    return selected, len(selected) == len(cdirs)


def roundtrip_ring(ring_id, aw_root, budget=CAT_BUDGET, max_cats=0):
    """Check every NumericCategories categorification of `ring_id`, then compare its derived
    numeric T multiset with admitted candidates from the external decimal twist rows.
    Each cat's exact verify runs in a time-budgeted child so a high-degree-field stall -> TIMEOUT
    (honest) and the batch continues.  `budget=0` disables the watchdog."""
    if budget < 0:
        raise ValueError("verification budget must be nonnegative")
    frdir = os.path.join(aw_root, "data", "FusionRings", ring_id)
    ncdir = os.path.join(aw_root, "data", "NumericCategories", ring_id)
    try:
        rec = AW.parse_ring(frdir)
        source_error = None
    except Exception as exc:                                           # noqa: BLE001
        rec = None
        source_error = "%s: %s" % (type(exc).__name__, exc)
    db_fps = _db_structures(rec) if rec else []
    n_source_rows = rec.get("n_twist_rows", 0) if rec else 0
    unadmitted = rec.get("twist_candidate_errors", []) if rec else []
    ctx = mp.get_context("fork")
    all_cdirs = sorted(glob.glob(os.path.join(ncdir, "cat_*")))
    selected_cdirs, selection_complete = _select_categories(
        all_cdirs, max_cats)
    results = []
    for cdir in selected_cdirs:
        cat = os.path.basename(cdir)
        spec, unrec = DNC.parse_category(ncdir, cdir)                  # recognition (in-process, fast)
        if unrec:
            results.append({"cat": cat, "status": UNRECOGNISED, "detail": unrec[:3]})
            continue
        q = ctx.Queue()
        p = ctx.Process(target=_verify_cat_child, args=(spec, q))
        p.start()
        p.join(None if budget == 0 else budget)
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
        elif kind == "nonpseudounitary_braided":
            results.append({"cat": cat, "status": NONPSEUDOUNITARY_BRAIDED,
                            "detail": detail})
        elif kind == "not_modular":
            results.append({"cat": cat, "status": NOT_MODULAR, "detail": detail})
        elif kind == "modular_proved":
            our_fp = tuple(our)
            matched = our_fp in db_fps
            if matched:
                status = LEGACY_NUMERIC_TWIST_MATCH
                unresolved_detail = None
            elif source_error:
                status = UNRESOLVED
                unresolved_detail = "external twist source parse failed"
            elif unadmitted:
                status = UNRESOLVED
                unresolved_detail = (
                    "unadmitted external twist rows prevent a complete comparison")
            else:
                status = LEGACY_NUMERIC_TWIST_MISMATCH
            results.append({"cat": cat,
                            "status": status,
                            **({"detail": unresolved_detail}
                               if unresolved_detail else {}),
                            "roundtrip": {"our_twist_fp": list(our_fp), "matched": matched,
                                          "n_source_twist_rows": n_source_rows,
                                          "n_admitted_candidates": len(db_fps),
                                          "n_unadmitted_rows": len(unadmitted),
                                          "via": "legacy numeric T-multiset comparison only",
                                          "external_source_identity":
                                              "UNPROVED_FROM_FINITE_DECIMALS",
                                          "not_compared": ["S", "categorical equivalence"]}})
        else:
            results.append({"cat": cat, "status": UNRESOLVED, "detail": detail})
    return {
        "ring": ring_id,
        "n_source_twist_rows": n_source_rows,
        "n_admitted_candidates": len(db_fps),
        "n_unadmitted_rows": len(unadmitted),
        "source_error": source_error,
        "source_categorifications_total": len(all_cdirs),
        "source_categorifications_selected": len(selected_cdirs),
        "selection_complete": selection_complete,
        "selection_kind": (
            "full" if selection_complete
            else "diagnostic_prefix"),
        "operational_time_limit_seconds": budget,
        "operational_residuals": sum(
            row["status"] == TIMEOUT for row in results),
        "scientific_complete": False,
        "scientific_complete_reason": (
            "legacy numeric T calibration is not the object-level external-union "
            "validation lane"),
        "results": results,
    }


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
    budget = int(sys.argv[3]) if len(sys.argv) > 3 else CAT_BUDGET   # 0 = watchdog off
    ncroot = os.path.join(root, "data", "NumericCategories")
    rings = sorted(d for d in os.listdir(ncroot)
                   if lo <= int(d.split("_")[1]) <= hi and _has_numeric_cats(root, d))
    agg, reports = {}, []
    print("Legacy external calibration (verify F/R candidate -> derive T -> compare decimal T rows):")
    if cap:
        print("  DIAGNOSTIC PREFIX: at most %d categorifications per ring; "
              "no full-source coverage claim" % cap)
    for ring_id in rings:
        rep = roundtrip_ring(
            ring_id, root, budget=budget, max_cats=cap)
        reports.append(rep)
        by = {}
        for r in rep["results"]:
            by[r["status"]] = by.get(r["status"], 0) + 1
            agg[r["status"]] = agg.get(r["status"], 0) + 1
        print("  %-14s (%d source rows; %d candidates): %s"
              % (ring_id, rep["n_source_twist_rows"], rep["n_admitted_candidates"],
                 ", ".join("%s=%d" % (k, v) for k, v in sorted(by.items()))))
        findings = [
            r for r in rep["results"]
            if r["status"] == LEGACY_NUMERIC_TWIST_MISMATCH
        ]
        for f in findings[:3]:
            print("     FINDING %s: verified but no DB T-candidate match  our_fp=%s"
                  % (f["cat"], f["roundtrip"]["our_twist_fp"]))
    print("\nTotals: " + ", ".join("%s=%d" % (k, v) for k, v in sorted(agg.items())))
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "db_roundtrip_report.json")
    source_total = sum(r["source_categorifications_total"] for r in reports)
    source_selected = sum(r["source_categorifications_selected"] for r in reports)
    with open(out, "w") as fh:
        json.dump({
            "schema": "DBRoundtripReport@v1",
            "rank_range": [lo, hi],
            "selection": {
                "cap_cats_per_ring": cap,
                "operational_time_limit_seconds": budget,
                "source_categorifications_total": source_total,
                "source_categorifications_selected": source_selected,
                "scope_complete": all(
                    r["selection_complete"] for r in reports),
                "claim_scope": (
                    "legacy numeric T-candidate calibration only; "
                    "no S, source-identity, or categorical-equivalence claim"),
            },
            "reports": reports,
        }, fh, indent=2)
