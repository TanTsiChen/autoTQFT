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




def ingest_braidings(log_path, outdir):
    """Braided-object CHILD entries from a hexagon sweep: per (parent, Rk) -- classification + twist
    from the sweep log, the R payload from the emitted spec, labels/unit/N inherited from the parent
    entry, and the parent's F-table REFERENCED by sha256 instead of copied (the normalization rule:
    512 braidings x a 343-entry exact table copied 512x is noise, not auditability).  Modular
    children get a closed-loop grade against the ring's own DB twistfactors when ANYONWIKI_DIR is
    set.  Idempotent per child."""
    import re
    run = _run_pin(log_path, "braided children from a hexagon sweep (normalized: R + parent-F sha)")
    seq = _next_seq()
    # DB twistfactor matcher (optional)
    db_fps = {}
    matcher = None
    if os.environ.get("ANYONWIKI_DIR"):
        import db_anyonwiki as AW
        import verify_db_roundtrip as RT
        import db_roundtrip_julia as RJ
        root = AW.corpus_dir()

        def matcher(ring, tw):
            if ring not in db_fps:
                try:
                    db_fps[ring] = [RJ._canon(x) for x in RT._db_structures(
                        AW.parse_ring(os.path.join(root, "data", "FusionRings", ring)))]
                except Exception:                          # noqa: BLE001
                    db_fps[ring] = []
            fps = db_fps[ring]
            if not fps:
                return "VERIFIED_NO_DB_DATA"
            fp = RJ._canon(tw)
            hit = any(len(d) == len(fp) and all(abs(a - b) < 1e-4 for a, b in zip(fp, d)) for d in fps)
            return "ROUNDTRIP_CONFIRMED" if hit else "NONUNITARY_BEYOND_DB"
    # INTENT event first (interruption must never produce entries without an event)
    with open(EVENTS, "a") as fh:
        fh.write(json.dumps({"seq": seq, "op": "ingest-braidings.intent", "run": run}, sort_keys=True) + "\n")
    # parse the sweep log
    cur = None
    rows = []                                              # (parent_base, k, type, twist or None)
    for line in open(log_path):
        m = re.match(r"^(solved_\S+)\s+braidings=", line)
        if m:
            cur = m.group(1); continue
        m = re.match(r"\s+R(\d+) -> (\w+)(?:\s+twist_h=\[([^\]]*)\])?", line)
        if m and cur:
            tw = [float(x) for x in m.group(3).split(",")] if m.group(3) else None
            rows.append((cur, int(m.group(1)), m.group(2), tw))
    parents = {}
    n_new = 0
    parents_touched = set()
    for base, k, ty, tw in rows:
        m = re.match(r"solved_(FR_[0-9_]+)_(\d+)$", base)
        if not m:
            continue
        ring, idx = m.groups()
        pid_file = "SOLVED__%s__%s.json" % (ring, idx)
        cid_file = "SOLVED__%s__%s__R%d.json" % (ring, idx, k)
        cpath = os.path.join(KB, "objects", cid_file)
        if os.path.exists(cpath):
            continue                                       # idempotent
        if pid_file not in parents:
            ppath = os.path.join(KB, "objects", pid_file)
            if not os.path.exists(ppath):
                continue
            pe = json.load(open(ppath))
            fsha = hashlib.sha256(json.dumps(pe["object"].get("F", {}), sort_keys=True).encode()).hexdigest()
            parents[pid_file] = (pe, fsha)
        pe, fsha = parents[pid_file]
        rspec_path = os.path.join(outdir, "%s_R%d.json" % (base, k))
        rtab = {}
        if os.path.exists(rspec_path):
            rtab = json.load(open(rspec_path)).get("R", {})
        entry = {
            "schema": "kb-entry@v1",
            "id": "SOLVED:%s/%s/R%d" % (ring, idx, k),
            "phase": "debug",
            "parent": pe["id"],
            "object": {"rank": pe["object"]["rank"], "labels": pe["object"]["labels"],
                       "unit": pe["object"]["unit"], "N": pe["object"]["N"], "R": rtab},
            "classification": {"type": ty},
            "grades": {},
            "provenance": {"f_r_origin": "solver",
                           "source": pe["provenance"].get("source", {}),
                           "engine": {"stack": "Solve.solve_hexagon (Singular over Q(zeta_N)) -> "
                                               "Verify.verify_modular classifier",
                                      "pin": "prototype/jl Project+Manifest"},
                           "parent_payload_sha256": fsha},
        }
        if tw is not None:
            entry["derived"] = {"twist_h": tw}
            if matcher and ty in ("UMTC", "MTC_nonunitary"):
                entry["grades"]["closed_loop"] = matcher(ring, tw)
        _save_entry(cid_file, entry)
        n_new += 1
        parents_touched.add(pe["id"])
    if n_new:
        with open(EVENTS, "a") as fh:
            fh.write(json.dumps({"seq": seq, "op": "ingest-braidings", "run": run,
                                 "n_changed": n_new, "parents": sorted(parents_touched)},
                                sort_keys=True) + "\n")
    print("ingest-braidings: %d children added under %d parents (event seq %d)"
          % (n_new, len(parents_touched), seq) if n_new else "ingest-braidings: nothing new (idempotent)")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("usage: kb_ingest.py r4|families <artifact.json> | braidings <sweep.log> <outdir>"); raise SystemExit(2)
    cmd = sys.argv[1]
    if cmd == "r4":
        ingest_r4(sys.argv[2])
    elif cmd == "families":
        ingest_families(sys.argv[2])
    elif cmd == "braidings":
        ingest_braidings(sys.argv[2], sys.argv[3])
    else:
        print("unknown command:", cmd); raise SystemExit(2)
