"""Multi-dimensional test harness: use the DB corpus to TEST OUR VERIFIER (the goal is the verifier;
the DB is the graded answer key, never the deliverable).

For each DB fusion ring we feed the EXACT integer fusion tensor to our full pipeline
(`discover._resolve_ring`: categorify L1 -> braid L2 -> collect pseudo-unitary
MTC presentations) in a time-budgeted child
process, and score it on several dimensions against the answer key (the DB's own modular structures,
annotated by the Kac signature-corroboration helpers in verified_local_db):

  capability   -- which ladder rung it reaches (based / fusion(F) / braided(R) / modular) and where
                  it stops and why (UNRESOLVED = Groebner frontier / timeout / crash).
  completeness -- does its COUNT of modular categorifications match the DB's number of modular
                  structures for that ring (e.g. the Ising ring must yield 8), and is the count
                  independently certified (0-dim Groebner + Singular vdim)?
  correctness  -- do the central charges (and, deeper, the twist multisets) it computes match the
                  DB's?  Kac signature agreement strengthens the oracle but does not identify a
                  categorical object; every disagreement remains a finding to adjudicate.
  stability    -- wall time, timeout, crash/exception, determinism (optional second run).

This is a TEST of the verifier: every run is a probe for a capability gap, a correctness bug, or an
instability -- not an attempt to bless the DB.  Findings feed back into hardening the verifier.
"""
import json
import multiprocessing as mp
import os
import time
import traceback

import sympy

import db_anyonwiki as AW
import discover as DISC
import verify_modular as MOD
from verified_local_db import gauss_c_mod8, modular_fingerprint, _dims_key

_HERE = os.path.dirname(os.path.abspath(__file__))


def _our_c_mod8(c_gauss):
    return float(sympy.arg(sympy.N(sympy.sympify(c_gauss))) * 4 / sympy.pi) % 8


def answer_key(record):
    """The DB's listed modular-data structures for this fusion ring.

    They are a regression oracle, not a complete category-equivalence quotient.
    """
    expected = []
    for block in record["twist_blocks"]:
        for row in block:
            if row is None:
                continue
            expected.append({"c_mod8": round(gauss_c_mod8(record["dims"], row), 4),
                             "twist_fp": [str(x) for x in modular_fingerprint(row)],
                             "dims": _dims_key(record["dims"])})
    return expected


def _resolve_child(spec, q):
    try:
        import identity as ID
        entry, presentations = DISC._resolve_ring(spec)
        # Merge only when an explicit F/R-gauge witness proves equivalence.
        # Equal modular data are not a complete invariant and therefore cannot
        # justify a count-reducing quotient.
        distinct = []
        quotient_certified = True
        for (_fk, gauss_phase, pspec) in presentations:
            merged = False
            for _phase, representative in distinct:
                modular = ID.modular_equivalent(pspec, representative)
                if modular["outcome"] == ID.DISTINCT:
                    continue
                gauge = ID.gauge_equivalent(pspec, representative)
                if gauge["outcome"] == ID.EQUIVALENT:
                    merged = True
                    break
                quotient_certified = False
            if not merged:
                distinct.append((gauss_phase, pspec))
        found = []
        for (gauss_phase, pspec) in distinct:
            m = MOD.check(pspec)
            tw = list(m["data"]["twists"].values()) if m["outcome"] == MOD.PROVED else []
            found.append({"c_mod8": round(_our_c_mod8(gauss_phase), 4),
                          "twist_fp": _numeric_twist_fp(tw)})
        q.put({"ok": True, "entry": entry, "found": found,
               "n_raw": len(presentations),
               "quotient_certified": quotient_certified})
    except Exception:                                                   # noqa: BLE001
        q.put({"ok": False, "error": traceback.format_exc().splitlines()[-1]})


def _numeric_twist_fp(twists):
    """Numeric twist fingerprint (h mod 1, rounded) of OUR exact twists, comparable to the DB's."""
    out = []
    for th in twists:
        a = complex(sympy.N(sympy.sympify(th)))
        import cmath
        h = (cmath.phase(a) / (2 * 3.141592653589793)) % 1.0
        out.append(round(h, 6))
    return sorted(out)


def test_ring(record, time_budget=60):
    """Run our verifier on one DB ring and score it across dimensions vs the answer key."""
    if time_budget < 0:
        raise ValueError("time_budget must be nonnegative")
    spec = AW.to_based_ring_spec(record)
    expected = answer_key(record)
    ctx = mp.get_context("fork")
    q = ctx.Queue()
    p = ctx.Process(target=_resolve_child, args=(spec, q))
    t0 = time.time()
    p.start()
    p.join(None if time_budget == 0 else time_budget)
    elapsed = time.time() - t0
    result = {"id": record["id"], "rank": record["rank"], "elapsed_s": round(elapsed, 1),
              "n_expected": len(expected)}

    if p.is_alive():                                                    # stability: timeout
        p.terminate(); p.join()
        result.update(stability="TIMEOUT", capability="timeout(>%ds)" % time_budget,
                      correctness=None, completeness=None)
        return result
    out = q.get() if not q.empty() else {"ok": False, "error": "no result"}
    if not out["ok"]:                                                  # stability: crash
        result.update(stability="CRASH", capability="crash", correctness=None,
                      completeness=None, error=out["error"])
        return result

    entry, found = out["entry"], out["found"]
    # capability: highest rung reached
    rung = "based"
    if entry["categorify"] != "UNRESOLVED":
        rung = "fusion(F)"
        if any(b["outcome"] != "UNRESOLVED" for b in entry["braidings"]):
            rung = "braided(R)"
        if found:
            rung = "modular(S,T)"
    result.update(stability="ok",
                  capability=rung + ("" if not entry["unresolved"] else " [UNRESOLVED present]"),
                  count_certified=entry["count_certified"])

    # A count comparison is a scientific completeness claim only after both the
    # presentation enumeration and category-equivalence quotient close.
    result["n_found"] = len(found)
    result["n_raw_braidings"] = out.get("n_raw")
    result["classification_quotient_certified"] = out["quotient_certified"]
    count_comparison = ("match" if len(found) == len(expected)
                        else "MISMATCH(%d found / %d listed)" %
                        (len(found), len(expected)))
    result["count_comparison_to_db"] = count_comparison
    if entry.get("enumeration_complete") and out["quotient_certified"]:
        result["completeness"] = count_comparison
    else:
        result["completeness"] = (
            "UNRESOLVED (presentation enumeration or equivalence quotient open)")

    # Corroboration: every candidate phase should occur in the DB answer key.
    # Extra presentations do not become an error merely because the quotient is open.
    exp_c = sorted(e["c_mod8"] for e in expected)
    our_c = sorted(f["c_mod8"] for f in found)

    def _close_one(x, y):
        return abs((x - y) % 8) < 1e-3 or abs((x - y) % 8 - 8) < 1e-3

    corroborated = all(any(_close_one(x, y) for y in exp_c) for x in our_c)
    result["correctness_c"] = "match" if corroborated else "MISMATCH"
    if result["correctness_c"] == "MISMATCH":
        result["c_detail"] = {"ours": our_c, "db": exp_c}
    return result


def run(records, time_budget=60):
    return [test_ring(r, time_budget) for r in records]


if __name__ == "__main__":
    import sys
    root = AW.corpus_dir()
    if not root:
        print("ANYONWIKI_DIR not set; the corpus is a local, un-bundled third-party input.")
        raise SystemExit(0)
    spec = sys.argv[1] if len(sys.argv) > 1 else "1-5"       # "N" (=1..N) or "LO-HI"
    lo, hi = (int(x) for x in spec.split("-")) if "-" in spec else (1, int(spec))
    budget = int(sys.argv[2]) if len(sys.argv) > 2 else 60
    records = [r for r in AW.iter_corpus(root)
               if "error" not in r and r["has_modular_data"] and lo <= r["rank"] <= hi]
    print("Testing our verifier on %d DB modular rings (rank %d-%d, budget %ds/ring):"
          % (len(records), lo, hi, budget))
    reports = []
    for r in records:
        res = test_ring(r, budget)
        reports.append(res)
        print("  %-14s r%d  %-22s cap=%-24s cnt=%-22s c=%-8s %5.1fs"
              % (res["id"], res["rank"], res["stability"], res.get("capability", "-"),
                 res.get("completeness", "-"), res.get("correctness_c", "-"), res["elapsed_s"]))
    out = os.path.join(_HERE, "fixtures", "verifier_test_report.json")
    with open(out, "w") as fh:
        json.dump({"schema": "VerifierTestReport@v0", "rank_range": [lo, hi], "budget_s": budget,
                   "reports": reports}, fh, indent=2)
    # aggregate: capability frontier + any correctness/completeness failure (the findings)
    fails = [r for r in reports if r.get("correctness_c") == "MISMATCH"
             or r.get("completeness") != "match"
             or r["stability"] != "ok"]
    print("\n%d/%d clean; %d need attention (correctness/completeness/stability):"
          % (len(reports) - len(fails), len(reports), len(fails)))
    for r in fails:
        print("  %-14s %s" % (r["id"], {k: r[k] for k in ("stability", "completeness",
              "correctness_c", "c_detail") if k in r and r[k] not in ("ok", "match")}))
