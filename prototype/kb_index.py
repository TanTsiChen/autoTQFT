"""kb_index: the DERIVED query index (ADR 0014) -- an UNCOMMITTED SQLite database rebuilt at
will from the canonical text layer (kb/objects, kb/spine, kb/events.jsonl).  Never a source of
truth: dropping it loses nothing; disagreement with canon is a rebuild, not a repair.

Usage: python3 kb_index.py [out.sqlite]        (default kb/index.sqlite -- gitignored)
"""
import json
import os
import sqlite3
import sys

import classification_semantics as CS
import kb_validity

_HERE = os.path.dirname(os.path.abspath(__file__))
KB = os.environ.get("KB_DIR", os.path.join(os.path.dirname(_HERE), "kb"))

DDL = """
DROP TABLE IF EXISTS entries;
DROP TABLE IF EXISTS spine;
DROP TABLE IF EXISTS spine_members;
DROP TABLE IF EXISTS events;
CREATE TABLE entries(
  id TEXT PRIMARY KEY, file TEXT, schema TEXT, phase TEXT, ring TEXT, rank INTEGER,
  class_type TEXT, class_type_asserted TEXT, profile TEXT, spine_id TEXT, parent_id TEXT, payload_sha TEXT,
  ruleset TEXT, reach_rung TEXT, reach_completeness TEXT, evidence_validity TEXT);
CREATE TABLE spine(
  spine_id TEXT PRIMARY KEY, level TEXT, ring TEXT, representative TEXT,
  orbit_size INTEGER, parent_spine TEXT, aut_order INTEGER,
  equivalence_ruleset TEXT);
CREATE TABLE spine_members(spine_id TEXT, entry_id TEXT);
CREATE TABLE events(seq INTEGER, op TEXT, ring TEXT, raw TEXT);
CREATE INDEX ix_entries_ring ON entries(ring);
CREATE INDEX ix_entries_spine ON entries(spine_id);
CREATE INDEX ix_members_entry ON spine_members(entry_id);
"""


def _ring_of(eid):
    body = eid.split(":", 1)[-1]
    return body.split("/", 1)[0]


def build(out):
    con = sqlite3.connect(out)
    con.executescript(DDL)
    validity = kb_validity.current_validity(
        kb=KB, repo=os.path.dirname(KB))
    objdir = os.path.join(KB, "objects")
    n_e = 0
    for fn in sorted(os.listdir(objdir)):
        if not fn.endswith(".json"):
            continue
        e = json.load(open(os.path.join(objdir, fn)))
        v2 = e.get("schema") == "kb-entry@v2"
        obj = e["payload"]["object"] if v2 else e.get("object", {})
        w = e.get("window", {})
        asserted_type = e.get("classification", {}).get("type")
        effective_type = CS.effective_kb_type(e)
        con.execute("INSERT OR REPLACE INTO entries VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (e["id"], fn, e.get("schema"), e.get("phase"), _ring_of(e["id"]),
                     obj.get("rank"), effective_type, asserted_type,
                     e.get("classification", {}).get("profile"),
                     e.get("spine_id"), e.get("parent_id") or e.get("parent"),
                     e.get("payload_sha256"), w.get("ruleset"),
                     w.get("reach", {}).get("rung"),
                     w.get("reach", {}).get("completeness"),
                     kb_validity.status_for_entry(
                         e, kb=KB, repo=os.path.dirname(KB),
                         folded=validity)))
        n_e += 1
    spdir = os.path.join(KB, "spine")
    n_s = 0
    n_quarantined_r = 0
    if os.path.isdir(spdir):
        for fn in sorted(os.listdir(spdir)):
            if not fn.endswith(".json"):
                continue
            s = json.load(open(os.path.join(spdir, fn)))
            if (s.get("level") == "R" and
                    s.get("equivalence_ruleset") !=
                    "equivalence@v1-joint-fr-gauge@2"):
                n_quarantined_r += 1
                continue
            con.execute("INSERT OR REPLACE INTO spine VALUES (?,?,?,?,?,?,?,?)",
                        (s["spine_id"], s["level"], s["ring"], s["representative"],
                         s["orbit_size"], s.get("parent_spine"), s.get("aut_order"),
                         s.get("equivalence_ruleset")))
            con.executemany("INSERT INTO spine_members VALUES (?,?)",
                            [(s["spine_id"], m) for m in s["members"]])
            n_s += 1
    ev = os.path.join(KB, "events.jsonl")
    if os.path.exists(ev):
        for line in open(ev):
            if line.strip():
                r = json.loads(line)
                con.execute("INSERT INTO events VALUES (?,?,?,?)",
                            (r.get("seq"), r.get("op"), r.get("ring"), line.strip()))
    con.commit()
    q = lambda sql: con.execute(sql).fetchone()[0]
    print("kb_index: %d entries, %d spines -> %s" % (n_e, n_s, out))
    if n_quarantined_r:
        print("  quarantined stale R spines:", n_quarantined_r,
              "(remint under equivalence@v1-joint-fr-gauge@2)")
    print("  by level:", con.execute("SELECT level, COUNT(*) FROM spine GROUP BY level").fetchall())
    print("  v2 entries:", q("SELECT COUNT(*) FROM entries WHERE schema='kb-entry@v2'"),
          " stamped:", q("SELECT COUNT(*) FROM entries WHERE spine_id IS NOT NULL"))
    con.close()


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else os.path.join(KB, "index.sqlite"))
