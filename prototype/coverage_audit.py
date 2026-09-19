"""coverage_audit: the NO-LEAK accounting invariant, mechanized.

EVERY tracked quantifier set must partition EXHAUSTIVELY into
    DEFINITIVE (verified at its rung, or refuted)  +  DEFERRED (a NAMED wall, per item)
with ZERO items in any third state.  "Deferred" is legitimate (a wall waiting for a new
algorithm/technique); "unaccounted" is a leak and FAILS the audit.

NO-LEAK GREEN is only an accounting statement. `audited_scope_complete`
additionally requires zero deferred obligations in the sets actually listed by
this report. It is still not a Track-T or whole-project completion claim. A
resource exit may be named and therefore accounting-green, but it remains
unfinished work. Run this after every checkpoint and before every closure.

Usage: python3 coverage_audit.py [--json out.json]      exit 0 iff zero unaccounted anywhere
Env: PROD_RUN (production run dir), S2_RESULTS (merged s2 results), defaults to committed
fixtures only for the sets those cover.
"""
import glob
import json
import os
import sys

from autotqft.evidence import category_contract as db_schema
import kb_validity

_HERE = os.path.dirname(os.path.abspath(__file__))
KB = os.environ.get("KB_DIR", os.path.join(os.path.dirname(_HERE), "kb"))
FIX = os.path.join(_HERE, "fixtures")
JOINT_GAUGE_RULESET = "equivalence@v1-joint-fr-gauge@2"


def _set(name, total, definitive, deferred, unaccounted_items, note=""):
    return {"set": name, "total": total, "definitive": definitive, "deferred": deferred,
            "unaccounted": len(unaccounted_items),
            "unaccounted_sample": sorted(unaccounted_items)[:8], "note": note}


def _nocat_admitted(entry, validity):
    # The historical grade validates a compact producer-declared envelope and
    # byte digests, not the algebra inside its witness.  Until a content-bound
    # independent replay adapter and remint are released, no such row can
    # close a production/census obligation.
    # This is deliberately not a configuration flag.  A successor must add a
    # versioned evidence profile and explicit content-replay dispatch before
    # admission can become reachable.
    return False


def _hex_admitted(row):
    """A hexagon count reaches the release-facing lane only by theorem or replay."""
    if not row.get("certified"):
        return False
    if row.get("trust") == "theorem":
        return True
    return (row.get("trust") == "witnessed" and
            isinstance(row.get("replay"), dict) and
            row["replay"].get("replayed") is True)


def _spine_partition(spines):
    """Separate current identity evidence from named-deferred stale R mints."""
    current_members = set()
    stale_r_members = set()
    n_current = 0
    n_stale_r = 0
    for spine in spines:
        if (spine.get("level") == "R" and
                spine.get("equivalence_ruleset") != JOINT_GAUGE_RULESET):
            n_stale_r += 1
            stale_r_members.update(spine.get("members", []))
            continue
        n_current += 1
        current_members.update(spine.get("members", []))
    return {
        "current_members": current_members,
        "stale_r_members": stale_r_members,
        "n_current": n_current,
        "n_stale_r": n_stale_r,
    }


def _spine_coverage(entry_ids, spines):
    """Classify each KB entry under only the released equivalence ruleset."""
    partition = _spine_partition(spines)
    entry_ids = set(entry_ids)
    covered = entry_ids & partition["current_members"]
    uncovered = entry_ids - covered
    stale_r = uncovered & partition["stale_r_members"]
    rank8_tail = {
        eid for eid in uncovered - stale_r
        if eid.split(":", 1)[-1].split("/", 1)[0] ==
        "FR_8_1_0_1"
    }
    deferred = stale_r | rank8_tail
    return {
        **partition,
        "covered": covered,
        "stale_r": stale_r,
        "rank8_tail": rank8_tail,
        "deferred": deferred,
        "unaccounted": uncovered - deferred,
    }


def _summary(sets):
    """Separate exhaustive accounting from completion of the audited sets."""
    leaks_total = sum(row["unaccounted"] for row in sets)
    deferred_total = sum(row["deferred"] for row in sets)
    accounting_green = leaks_total == 0
    return {
        # Backward-compatible alias for old dashboard/receipts. New closure
        # code must read audited_scope_complete, never infer it from green.
        "green": accounting_green,
        "accounting_green": accounting_green,
        "audited_scope_complete": accounting_green and deferred_total == 0,
        "leaks_total": leaks_total,
        "deferred_total": deferred_total,
    }


def _union_ring_coverage(section):
    """The historical summary supplies a denominator, not per-ring evidence."""
    count = section["count"]
    if not isinstance(count, int) or isinstance(count, bool) or count < 0:
        raise ValueError("union ring count must be a nonnegative integer")
    return _set(
        "union.rings", count, 0, count, [],
        "named deferred evidence: historical declared ring count has no "
        "per-ring checked result binding; prose verdict is not verification")


def audit():
    out = []
    try:
        validity_events = kb_validity.load_events(
            kb=KB, repo=os.path.dirname(KB))
        validity = kb_validity.current_validity(
            kb=KB, repo=os.path.dirname(KB))
        out.append(_set(
            "kb.evidence_validity", len(validity_events),
            len(validity_events), 0, [],
            "append-only events, payload identities and evidence hashes validated"))
    except Exception as exc:                              # noqa: BLE001
        validity = None
        out.append(_set(
            "kb.evidence_validity", 1, 0, 0,
            ["invalid registry: %s" % str(exc)[:120]],
            "invalid validity state fails every current scientific view closed"))

    # 1. Historical union ring denominator. No bound row-level evidence is
    # supplied here; do not turn the prose verdict into verified coverage.
    led = json.load(open(os.path.join(FIX, "union_ledger.json")))
    out.append(_union_ring_coverage(led["sections"]["rings"]))

    # 2. T-fingerprint rows: this partitions the corroboration ledger only.
    # It is not an object-level modular-category union because T is not a
    # complete invariant and one fingerprint row can contain several objects.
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
    out.append(_set("union.t_fingerprint_rows", len(rows), definitive, deferred, leaks,
                    "fingerprint-corroboration accounting only; null-wall rows are leaks"))
    out.append(_set(
        "union.modular_object_resolution", 1, 0, 1, [],
        "named deferred capability: enumerate source-local objects and resolve "
        "identity using N/S/explicit mappings; T fingerprints cannot certify "
        "object coverage or categorical equivalence"))

    # 3. own-canon production rings (from the campaign manifest + run results)
    prod = os.environ.get("PROD_RUN", "")
    man_p = os.path.join(prod, "..", "prod_specs", "campaign_manifest.json") if prod else ""
    if prod and os.path.exists(os.path.join(prod, "..", "prod_specs", "campaign_manifest.json")):
        man = json.load(open(man_p))
        want = {r["ring"] for r in man["rings"]}
        got_def_names, got_wall_names = set(), set()
        # Legacy debug KB rows have no generic admission baseline.  They are
        # historical/calibration assertions, never definitive production
        # evidence merely because a filename exists.
        for rr in glob.glob(os.path.join(prod, "*", "ring_result.json")):
            try:
                doc = db_schema.validate_ring_result(json.load(open(rr)))
            except Exception:                              # noqa: BLE001
                continue
            st = doc.get("pipeline_status")
            ring = doc.get("ring")
            if st in (
                    "OK", "EMPTY", "GATE_FAILED", "UNSUPPORTED",
                    "UNRESOLVED", "TIMEOUT_BUDGET"):
                # ring_result@v2 is producer evidence.  Until the appropriate
                # content-replay/admission receipt is released, every terminal
                # or operational producer status remains a named wall here.
                got_wall_names.add(ring)
        qp = os.path.join(prod, "quarantine.jsonl")
        if os.path.exists(qp):
            for line in open(qp):
                if line.strip():
                    row = json.loads(line)
                    if row.get("ring") in want and row.get("reason"):
                        got_wall_names.add(row["ring"])
        got_wall_names -= got_def_names
        missing = want - got_def_names - got_wall_names
        out.append(_set("canon.production_rings", len(want), len(got_def_names),
                        len(got_wall_names),
                        sorted(missing),
                        "set partition: released receipt-admitted results + named "
                        "producer/quarantine walls; debug KB filenames grant no authority"))

    # 4. Product NOCAT proof admission (C4).  A filename or bare engine dim=-1 is not definitive.
    nocat = []
    admitted = []
    invalidated = []
    for fn in sorted(glob.glob(os.path.join(KB, "objects", "NOCAT__*.json"))):
        entry = json.load(open(fn))
        status = ("UNDER_REVIEW" if validity is None else
                  kb_validity.historical_nocat_disposition(
                      entry, kb=KB, repo=os.path.dirname(KB),
                      folded=validity))
        if status == "INVALIDATED":
            invalidated.append(entry["id"])
            continue
        nocat.append(entry["id"])
        if _nocat_admitted(entry, validity):
            admitted.append(entry["id"])
    out.append(_set("kb.nocat_proof_admission", len(nocat), len(admitted), 0,
                    sorted(set(nocat) - set(admitted)),
                    "historical rows remain non-admitted until a content-bound "
                    "independent no-completion replay and remint are released; "
                    "invalidated assertions remain excluded"))

    # 5. KB entries vs spine membership. Read the canonical text layer directly: index.sqlite is
    # derived and may be absent or stale, so it cannot be the evidence source for a closure gate.
    entries = {}
    for fn in sorted(glob.glob(os.path.join(KB, "objects", "*.json"))):
        entry = json.load(open(fn))
        entries[entry["id"]] = entry
    spines = []
    for fn in sorted(glob.glob(os.path.join(KB, "spine", "*.json"))):
        spines.append(json.load(open(fn)))
    spine_coverage = _spine_coverage(entries, spines)
    out.append(_set(
        "kb.spine_ruleset",
        spine_coverage["n_current"] + spine_coverage["n_stale_r"],
        spine_coverage["n_current"], spine_coverage["n_stale_r"], [],
        "F-spines remain current; historical R-spines are named-deferred "
        "until reminted under %s" % JOINT_GAUGE_RULESET))
    out.append(_set(
        "kb.spine_membership", len(entries), len(spine_coverage["covered"]),
        len(spine_coverage["deferred"]),
        sorted(spine_coverage["unaccounted"]),
        "canonical object/spine scan under the released equivalence ruleset; "
        "%d members of stale R-spines and %d additional FR_8_1_0_1 tail "
        "entries are named-deferred; any other uncovered entry is a leak"
        % (len(spine_coverage["stale_r"]),
           len(spine_coverage["rank8_tail"]))))

    # 6. S2 strata (23 ring targets) + hex (235 specs)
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
                        sum(1 for r in hx if _hex_admitted(r)),
                        sum(1 for r in hx if r.get("status") == "TIMEOUT_BUDGET"),
                        [r["input"] for r in hx
                         if not _hex_admitted(r) and r.get("status") != "TIMEOUT_BUDGET"]))

    doc = {
        "schema": "coverage-audit@v1",
        **_summary(out),
        "sets": out,
        "invariant": (
            "accounting_green means every element is DEFINITIVE or NAMED-DEFERRED; "
            "audited_scope_complete additionally requires zero deferred "
            "obligations in these listed sets and is not a whole-project claim"),
    }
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
    print(
        "NO-LEAK ACCOUNTING:",
        "GREEN" if doc["accounting_green"] else
        "RED (%d leaks)" % doc["leaks_total"])
    print(
        "AUDITED COVERAGE SCOPE:",
        "COMPLETE" if doc["audited_scope_complete"] else
        "OPEN (%d deferred, %d unaccounted)" %
        (doc["deferred_total"], doc["leaks_total"]))
    sys.exit(0 if doc["accounting_green"] else 1)
