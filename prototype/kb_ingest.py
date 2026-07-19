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


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("usage: kb_ingest.py r4 <r4_certificates.json>"); raise SystemExit(2)
    cmd = sys.argv[1]
    if cmd == "r4":
        ingest_r4(sys.argv[2])
    else:
        print("unknown command:", cmd); raise SystemExit(2)
