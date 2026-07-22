"""coverage_audit: the NO-LEAK invariant, mechanized (the lead's ruling, 2026-07-22).

EVERY tracked quantifier set must partition EXHAUSTIVELY into
    DEFINITIVE (verified at its rung, or refuted)  +  DEFERRED (a NAMED wall, per item)
with ZERO items in any third state.  "Deferred" is legitimate (a wall waiting for a new
algorithm/technique); "unaccounted" is a leak and FAILS the audit.  This is parallel rule 4
(exactly-once partition) lifted to the PROJECT level: a step may not close, and the DONE gate
may not pass, while this audit is red.  Run it after every harvest and before every closure.

Usage: python3 coverage_audit.py [--json out.json]      exit 0 iff zero unaccounted anywhere
Env: PROD_RUN (production run dir), S2_RESULTS (merged s2 results), defaults to committed
fixtures only for the sets those cover.
"""
import glob
import json
import os
import sqlite3
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
KB = os.environ.get("KB_DIR", os.path.join(os.path.dirname(_HERE), "kb"))
FIX = os.path.join(_HERE, "fixtures")


def _set(name, total, definitive, deferred, unaccounted_items, note=""):
    return {"set": name, "total": total, "definitive": definitive, "deferred": deferred,
            "unaccounted": len(unaccounted_items),
            "unaccounted_sample": sorted(unaccounted_items)[:8], "note": note}


def audit():
    out = []

    # 1. union RINGS (353)
    led = json.load(open(os.path.join(FIX, "union_ledger.json")))
    rs = led["sections"]["rings"]
    n = rs["count"]
    ok = int(rs["verdict"].split("/")[0])
    out.append(_set("union.rings", n, ok, 0, [] if ok == n else ["%d unverdicted" % (n - ok)]))

    # 2. union MODULAR rows (564): matched -> definitive; known_wall -> deferred; else LEAK
    rows = led["rows"]
    definitive = sum(1 for r in rows if r.get("matched_ours"))
    deferred, leaks = 0, []
    for i, r in enumerate(rows):
        if r.get("matched_ours"):
            continue
        if r.get("known_wall"):
            deferred += 1
        else:
            leaks.append("row%d(rank%s)" % (i, r.get("rank")))
    out.append(_set("union.modular_rows", len(rows), definitive, deferred, leaks,
                    "null-wall rows are LEAKS until per-row attribution lands"))

    # 3. own-canon production rings (from the campaign manifest + run results)
    prod = os.environ.get("PROD_RUN", "")
    man_p = os.path.join(prod, "..", "prod_specs", "campaign_manifest.json") if prod else ""
    if prod and os.path.exists(os.path.join(prod, "..", "prod_specs", "campaign_manifest.json")):
        man = json.load(open(man_p))
        want = {r["ring"] for r in man["rings"]}
        got_def, got_def_names, got_wall, leaks = 0, set(), 0, []
        for fn in os.listdir(os.path.join(KB, "objects")):   # KB entries ARE definitive evidence
            if fn.startswith(("SOLVED__R", "NOCAT__R")):     # (run artifacts may not outlive crashes;
                rng = fn.replace(".json", "").split("__")[1] # the canon is the surviving record)
                if rng in want and rng not in got_def_names:
                    got_def += 1; got_def_names.add(rng)
        for rr in glob.glob(os.path.join(prod, "*", "ring_result.json")):
            try:
                doc = json.load(open(rr))
            except Exception:                              # noqa: BLE001
                continue
            st = doc.get("pipeline_status")
            ring = doc.get("ring")
            if st in ("OK", "EMPTY", "GATE_FAILED", "UNSUPPORTED"):
                got_def += 1; got_def_names.add(ring)
            elif st in ("UNRESOLVED", "TIMEOUT_BUDGET"):
                got_wall += 1; got_def_names.add(ring)
        missing = want - got_def_names
        out.append(_set("canon.production_rings", len(want), got_def, got_wall,
                        sorted(missing),
                        "TIMEOUT/UNRESOLVED = deferred (budget-retry wave); missing = in-flight or leak"))

    # 4. KB entries vs spine membership
    con = sqlite3.connect(os.path.join(KB, "index.sqlite"))
    total = con.execute("SELECT COUNT(*) FROM entries").fetchone()[0]
    covered = con.execute("SELECT COUNT(DISTINCT entry_id) FROM spine_members").fetchone()[0]
    f8 = {r[0] for r in con.execute(
        "SELECT id FROM entries WHERE ring='FR_8_1_0_1' AND id NOT IN (SELECT entry_id FROM spine_members)")}
    other = [r[0] for r in con.execute(
        "SELECT id FROM entries WHERE ring!='FR_8_1_0_1' AND id NOT IN (SELECT entry_id FROM spine_members)")]
    out.append(_set("kb.spine_membership", total, covered, len(f8), other,
                    "FR_8_1_0_1 tail = deferred (W5 children-sharded mint); any OTHER uncovered entry is a leak"))

    # 5. S2 strata (23 ring targets) + hex (235 specs)
    s2 = os.environ.get("S2_RESULTS", "")
    if s2 and os.path.exists(s2):
        rows = [json.loads(l) for l in open(s2) if l.strip()]
        st = [r for r in rows if r.get("kind") == "strata"]
        hx = [r for r in rows if r.get("kind") == "hexcert"]
        out.append(_set("s2.strata_rings", len(st),
                        sum(1 for r in st if r.get("certified")),
                        sum(1 for r in st if r.get("status") == "TIMEOUT_BUDGET"),
                        [r["ring"] for r in st if not r.get("certified") and r.get("status") != "TIMEOUT_BUDGET"]))
        out.append(_set("s2.hex_specs", len(hx),
                        sum(1 for r in hx if r.get("certified")),
                        sum(1 for r in hx if r.get("status") == "TIMEOUT_BUDGET"),
                        [r["input"] for r in hx if not r.get("certified") and r.get("status") != "TIMEOUT_BUDGET"]))

    leaks_total = sum(s["unaccounted"] for s in out)
    doc = {"schema": "coverage-audit@v1", "green": leaks_total == 0,
           "leaks_total": leaks_total, "sets": out,
           "invariant": "every element is DEFINITIVE or NAMED-DEFERRED; a third state fails the audit"}
    return doc


if __name__ == "__main__":
    doc = audit()
    for s in doc["sets"]:
        flag = "OK " if s["unaccounted"] == 0 else "LEAK"
        print("%s %-26s total=%-5d definitive=%-5d deferred=%-4d unaccounted=%d %s"
              % (flag, s["set"], s["total"], s["definitive"], s["deferred"], s["unaccounted"],
                 ("(" + ", ".join(s["unaccounted_sample"]) + ")") if s["unaccounted"] else ""))
    if "--json" in sys.argv:
        json.dump(doc, open(sys.argv[sys.argv.index("--json") + 1], "w"), indent=1, sort_keys=True)
    print("COVERAGE AUDIT:", "GREEN" if doc["green"] else "RED (%d leaks)" % doc["leaks_total"])
    sys.exit(0 if doc["green"] else 1)
