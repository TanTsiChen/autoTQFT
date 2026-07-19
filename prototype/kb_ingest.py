"""The DYNAMIC KB: append-only ingestion + upgrade semantics -- the LIVING database (task #41; the
data layer of the autonomous-production north star).

`kb_assemble.py` builds snapshots; THIS engine keeps the KB alive between them: run artifacts flow
IN as incremental UPGRADES, every change is an append-only EVENT in `kb/events.jsonl` (committed)
carrying the run pin (artifact sha256), and each touched entry accumulates a `history` item --
supersession, never erasure.  Ingestions are IDEMPOTENT (re-running the same artifact changes
nothing and appends no event) and deterministic given the same artifact sequence.  At the ledger
genesis the event log replays into the ADR 0003 store.

Commands:
  python3 kb_ingest.py r4 <r4_certificates.json>
      grades.completeness -> every SOLVED:<ring>/* entry of a ring whose enumeration is certified
  (next: braidings <sweep log + outdir> -> braided CHILD entries (parent links);
         verdicts <verdicts@v1> -> classification upgrades; union <union_ledger.json> -> back-refs)
"""
import hashlib
import json
import os
import sys

import jsonschema

_HERE = os.path.dirname(os.path.abspath(__file__))
KB = os.environ.get("KB_DIR", os.path.join(os.path.dirname(_HERE), "kb"))
KB_SCHEMA = json.load(open(os.path.join(_HERE, "schemas", "kb_entry.schema.json")))
EVENTS = os.path.join(KB, "events.jsonl")


def _next_seq():
    if not os.path.exists(EVENTS):
        return 1
    n = 0
    for line in open(EVENTS):
        if line.strip():
            n = json.loads(line)["seq"]
    return n + 1


def _run_pin(path, note):
    return {"artifact": os.path.basename(path),
            "sha256": hashlib.sha256(open(path, "rb").read()).hexdigest(),
            "note": note}


def _save_entry(fn, e):
    jsonschema.validate(e, KB_SCHEMA)
    with open(os.path.join(KB, "objects", fn), "w") as fh:
        json.dump(e, fh, indent=1, sort_keys=True)


def ingest_r4(cert_path):
    """Ring-level R4 certificates -> grades.completeness on the ring's SOLVED entries."""
    doc = json.load(open(cert_path))
    run = _run_pin(cert_path, "R4 completeness certificates (vdim == extracted per ring)")
    seq = _next_seq()
    changed = []
    for row in doc["results"]:
        if not row.get("certified"):
            continue
        ring = row["ring"]
        status = ("CERTIFIED_COMPLETE_SLICE: ring-level vdim == extracted == %d (%s)"
                  % (row["extracted"], row["method"]))
        prefix = "SOLVED__%s__" % ring
        for fn in sorted(os.listdir(os.path.join(KB, "objects"))):
            if not fn.startswith(prefix):
                continue
            e = json.load(open(os.path.join(KB, "objects", fn)))
            if e.get("grades", {}).get("completeness") == status:
                continue                                   # idempotent
            e.setdefault("grades", {})["completeness"] = status
            e.setdefault("history", []).append({"seq": seq, "changed": ["grades.completeness"], "run": run})
            _save_entry(fn, e)
            changed.append(e["id"])
    if changed:
        with open(EVENTS, "a") as fh:
            fh.write(json.dumps({"seq": seq, "op": "ingest-r4", "run": run,
                                 "field": "grades.completeness", "n_changed": len(changed),
                                 "changed": changed}, sort_keys=True) + "\n")
    print("ingest-r4: %d entries upgraded (event seq %d)" % (len(changed), seq) if changed
          else "ingest-r4: nothing to change (idempotent)")




_FAM = [
    (r"^km([A-G])(\d+)_(\d+)-?$", lambda m: "WZW (Kac-Moody) %s%s level %s" % (m.group(1), m.group(2), m.group(3))),
    (r"^finiteGr-(\d+)-(\d+)-(\d+)$", lambda m: "finite-group MTC (Drinfeld-double family) [%s-%s-%s]" % m.groups()),
    (r"^ising(\d+)-?$", lambda m: "Ising family (#%s)" % m.group(1)),
    (r"^qs(\d+)-?$", lambda m: "abelian quantum-subgroup family qs%s" % m.group(1)),
    (r"^qn(\d+)-?$", lambda m: "abelian quantum-subgroup family qn%s" % m.group(1)),
    (r"^lee_yang-?$", lambda m: "Lee-Yang family (GH naming; the unitary member IS Fibonacci)"),
    (r"^trivial$", lambda m: "trivial MTC"),
]


def _family_name(gh_id):
    import re
    for pat, fn in _FAM:
        m = re.match(pat, gh_id)
        if m:
            return fn(m)
    return "GH:" + gh_id


def ingest_families(gh_grades_path):
    """R5 Tier-C family tags from the committed GH one-by-one grades (REPRODUCED rows carry
    matched_ours KB ids): each match becomes a family tag at the FINGERPRINT level (necessary-not-
    sufficient, MS caveat recorded in the schema), with the Kac-common-mode independence flag."""
    doc = json.load(open(gh_grades_path))
    run = _run_pin(gh_grades_path, "R5 family tags from GH fingerprint matches (level: fingerprint-match)")
    seq = _next_seq()
    changed = []
    byfile = {}
    for fn in os.listdir(os.path.join(KB, "objects")):
        e = json.load(open(os.path.join(KB, "objects", fn)))
        byfile[e["id"]] = (fn, e)
    for row in doc["rows"]:
        if row["grade"] != "REPRODUCED_BY_OURS" or not row.get("matched_ours"):
            continue
        tag = {"name": _family_name(row["id"]), "via": "GH:" + row["id"],
               "level": "fingerprint-match", "kac_common_mode": bool(row["kac_common_mode"])}
        for kid in row["matched_ours"]:
            if kid not in byfile:
                continue
            fn, e = byfile[kid]
            fams = e.setdefault("characterization", {}).setdefault("families", [])
            if any(f["via"] == tag["via"] for f in fams):
                continue                                   # idempotent
            fams.append(tag)
            if kid not in changed:
                e.setdefault("history", []).append({"seq": seq, "changed": ["characterization.families"], "run": run})
                changed.append(kid)
            _save_entry(fn, e)
    if changed:
        with open(EVENTS, "a") as fh:
            fh.write(json.dumps({"seq": seq, "op": "ingest-families", "run": run,
                                 "field": "characterization.families", "n_changed": len(changed),
                                 "changed": sorted(changed)}, sort_keys=True) + "\n")
    print("ingest-families: %d entries tagged (event seq %d)" % (len(changed), seq) if changed
          else "ingest-families: nothing to change (idempotent)")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("usage: kb_ingest.py r4|families <artifact.json>"); raise SystemExit(2)
    cmd = sys.argv[1]
    if cmd == "r4":
        ingest_r4(sys.argv[2])
    elif cmd == "families":
        ingest_families(sys.argv[2])
    else:
        print("unknown command:", cmd); raise SystemExit(2)
