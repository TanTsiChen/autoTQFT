"""kb_spine: ingest spine records (spine_mint.jl output) into the KB canon -- ADR 0016 D7 +
ADR 0014 (canonical text).  Writes kb/spine/<spine-id>.json and stamps spine_id onto every
MEMBER entry that is kb-entry@v2 (v1 members are recorded in the spine file only; their own
spine_id field arrives with the genesis bulk supersession wave, per the ruled migration).

PLAN-THEN-COMMIT + intent-first events, idempotent: unchanged spine files and already-stamped
entries produce no writes and no event.  NOT concurrency-safe: callers serialize.

Usage: python3 kb_spine.py <spine_records.jsonl>
"""
import json
import os
import sys

import kb_ingest

JOINT_GAUGE_RULESET = "equivalence@v1-joint-fr-gauge@2"


def ingest_spines(records_path):
    kb = kb_ingest.KB
    spdir = os.path.join(kb, "spine")
    objdir = os.path.join(kb, "objects")
    os.makedirs(spdir, exist_ok=True)
    run = kb_ingest._run_pin(records_path, "spine_mint.jl records (ADR 0016 D5/D7)")
    rows = [json.loads(l) for l in open(records_path) if l.strip()]
    raw = [r for r in rows if r.get("kind") == "spine"]
    errors = [r for r in rows if r.get("kind") == "spine_error"]
    byid = {}
    for r in raw:                                          # identical re-emissions (error-rerun
        prev = byid.setdefault(r["spine_id"], r)           # overlap) collapse; DIFFERING content
        if prev != r:                                      # under one id is a D5 violation
            raise SystemExit("INGEST REFUSED: spine id %s minted with differing content"
                             % r["spine_id"])
    spines = list(byid.values())
    entry_files = {json.load(open(os.path.join(objdir, fn)))["id"]: fn
                   for fn in sorted(os.listdir(objdir)) if fn.endswith(".json")}
    plan_spines, plan_entries, changed = {}, {}, []
    for r in spines:
        if (r.get("level") == "R" and
                r.get("equivalence_ruleset") != JOINT_GAUGE_RULESET):
            raise SystemExit(
                "INGEST REFUSED: R-spine lacks the corrected joint F/R gauge ruleset")
        doc = {"schema": "spine@v1", "spine_id": r["spine_id"], "level": r["level"],
               "ring": r["ring"], "representative": r["representative"],
               "members": r["members"], "orbit_size": r["orbit_size"],
               "relations": [], "minted_by": run}
        for opt in (
                "parent_spine", "aut_order", "invariant_vector",
                "equivalence_ruleset"):
            if opt in r:
                doc[opt] = r[opt]
        fn = r["spine_id"] + ".json"
        old = os.path.join(spdir, fn)
        if os.path.exists(old):
            prev = json.load(open(old))
            # STATION fields survive a re-mint: the spine id is content-derived, so an
            # identical id means the same orbit -- edges/residuals computed for it stay valid.
            # (The bug this fixes: a re-ingest of mint records clobbered every relations[] and
            # residual_gauge written by the edges station.)
            if prev.get("relations"):
                doc["relations"] = prev["relations"]
            if "residual_gauge" in prev:
                doc["residual_gauge"] = prev["residual_gauge"]
            prev_cmp = {k: v for k, v in prev.items() if k != "minted_by"}
            new_cmp = {k: v for k, v in doc.items() if k != "minted_by"}
            if prev_cmp == new_cmp:
                continue                                   # idempotent re-mint
        plan_spines[fn] = doc
        changed.append(r["spine_id"])
        for eid in r["members"]:                           # stamp v2 members
            fn_e = entry_files.get(eid)
            if fn_e is None:
                continue
            e = plan_entries.get(fn_e) or json.load(open(os.path.join(objdir, fn_e)))
            if e.get("schema") != "kb-entry@v2" or e.get("spine_id") == r["spine_id"]:
                continue
            e["spine_id"] = r["spine_id"]
            e.setdefault("history", []).append({"seq": None, "changed": ["spine_id"], "run": run})
            plan_entries[fn_e] = e
    if not plan_spines and not plan_entries:
        print("kb_spine: nothing new (idempotent, no event)")
        return
    seq = kb_ingest._next_seq()
    with open(kb_ingest.EVENTS, "a") as fh:
        fh.write(json.dumps({"seq": seq, "op": "spine-mint.intent", "run": run,
                             "n_spines": len(plan_spines)}, sort_keys=True) + "\n")
    for fn, doc in plan_spines.items():
        with open(os.path.join(spdir, fn), "w") as fh:
            json.dump(doc, fh, indent=1, sort_keys=True)
    for fn, e in plan_entries.items():
        for h in e.get("history", []):
            if h.get("seq") is None:
                h["seq"] = seq
        kb_ingest._save_entry(fn, e)
    with open(kb_ingest.EVENTS, "a") as fh:
        fh.write(json.dumps({"seq": seq, "op": "spine-mint", "run": run,
                             "n_spines": len(plan_spines), "n_entries_stamped": len(plan_entries),
                             "n_mint_errors": len(errors),
                             "error_rings": sorted(r["ring"] for r in errors)}, sort_keys=True) + "\n")
    print("kb_spine: %d spine files, %d entries stamped, %d mint errors (event seq %d)"
          % (len(plan_spines), len(plan_entries), len(errors), seq))


def ingest_edges(records_path):
    """Apply spine_edges.jl rows to the spine canon: residual_gauge on F-spines, D4 relation
    edges on R-spines (deduped; reverse_absent targets recorded with other_present=false --
    catalogue-coverage information).  Idempotent, intent-first event."""
    kb = kb_ingest.KB
    spdir = os.path.join(kb, "spine")
    run = kb_ingest._run_pin(records_path, "spine_edges.jl records (ADR 0016 D4 + residual gauge)")
    rows = [json.loads(l) for l in open(records_path) if l.strip()]
    plan = {}
    def load(sid):
        fn = sid + ".json"
        if fn not in plan:
            p = os.path.join(spdir, fn)
            if not os.path.exists(p):
                return None
            plan[fn] = json.load(open(p))
        return plan[fn]
    changed = set()
    for r in rows:
        if r.get("kind") == "spine_residual":
            s = load(r["spine_id"])
            if s is not None and s.get("residual_gauge") != r["residual_gauge"]:
                s["residual_gauge"] = r["residual_gauge"]
                changed.add(r["spine_id"])
        elif r.get("kind") == "spine_edge":
            s = load(r["spine_id"])
            if s is None:
                continue
            if (s.get("level") == "R" and
                    s.get("equivalence_ruleset") != JOINT_GAUGE_RULESET):
                raise SystemExit(
                    "EDGE INGEST REFUSED: target R-spine predates the corrected "
                    "joint F/R gauge ruleset")
            edge = {"kind": r["edge"], "other": r["other"], "other_present": bool(r["other_present"])}
            if edge not in s.setdefault("relations", []):
                s["relations"].append(edge)
                changed.add(r["spine_id"])
    if not changed:
        print("kb_spine edges: nothing new (idempotent, no event)")
        return
    seq = kb_ingest._next_seq()
    with open(kb_ingest.EVENTS, "a") as fh:
        fh.write(json.dumps({"seq": seq, "op": "spine-edges.intent", "run": run,
                             "n_changed": len(changed)}, sort_keys=True) + "\n")
    for fn, doc in plan.items():
        if fn.replace(".json", "") in changed:
            doc["relations"] = sorted(doc.get("relations", []), key=lambda e: (e["kind"], e["other"]))
            with open(os.path.join(spdir, fn), "w") as fh:
                json.dump(doc, fh, indent=1, sort_keys=True)
    with open(kb_ingest.EVENTS, "a") as fh:
        fh.write(json.dumps({"seq": seq, "op": "spine-edges", "run": run,
                             "n_changed": len(changed)}, sort_keys=True) + "\n")
    print("kb_spine edges: %d spine files updated (event seq %d)" % (len(changed), seq))


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "edges":
        ingest_edges(sys.argv[2])
    else:
        ingest_spines(sys.argv[1])
