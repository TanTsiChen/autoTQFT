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
from copy import deepcopy

import jsonschema
import classification_semantics as CS
import kb_validity

_HERE = os.path.dirname(os.path.abspath(__file__))
KB = os.environ.get("KB_DIR", os.path.join(os.path.dirname(_HERE), "kb"))
KB_SCHEMA = json.load(open(os.path.join(_HERE, "schemas", "kb_entry.schema.json")))
KB_SCHEMA_V2 = json.load(open(os.path.join(_HERE, "schemas", "kb_entry_v2.schema.json")))
EVENTS = os.path.join(KB, "events.jsonl")

# the released rule-set this writer stamps into every v2 window; MUST match the registry's
# `current` (the registry is part of the KB canon -- a missing registry is a hard error, and a
# drifted one means code and canon disagree about the guarantee vocabulary: fail loudly).
RULESET = "autotqft-rules@0.2"
PREVIOUS_RULESET = "autotqft-rules@0.1"


def _classification_from_verdict(row, profile):
    asserted = row["verdict"]
    effective = CS.effective_type(asserted, row)
    out = {"type": effective, "profile": profile}
    if effective != asserted:
        out["detail"] = (
            "historical asserted type %s lacks the structured evidence required "
            "by the current profile contract" % asserted)
    return out


def _registry_current():
    reg = json.load(open(os.path.join(KB, "registry", "profiles.json")))
    cur = reg["current"]
    if cur != RULESET:
        raise RuntimeError("registry current=%s != writer RULESET=%s (release the rule-set "
                           "before ingesting under it)" % (cur, RULESET))
    return cur


def _is_solved_parent_filename(filename, ring):
    """Distinguish an F parent from its __R child after removing the ring prefix.

    Testing the complete filename for ``__R`` is wrong because canonical ring identifiers
    themselves begin with ``R``.
    """
    prefix = "SOLVED__%s__" % ring
    return filename.startswith(prefix) and "__R" not in filename[len(prefix):]


def release_c4_ruleset():
    """Mechanically append and activate rules@0.2 after the C4 human ruling.

    Existing rule-set definitions are immutable. The new release inherits 0.1 and adds the
    no-categorification proof-admission contract; intent/completion events bracket the atomic
    registry replacement. Run this writer from the frozen code snapshot used by the campaign.
    """
    path = os.path.join(KB, "registry", "profiles.json")
    reg = json.load(open(path))
    old = reg.get("rulesets", {}).get(PREVIOUS_RULESET)
    if old is None:
        raise RuntimeError("cannot release %s: missing predecessor %s" %
                           (RULESET, PREVIOUS_RULESET))
    new = deepcopy(old)
    new["proof_admission"] = {
        "no_categorification": {
            "version": "C4@v1",
            "scope": "all_categorifications",
            "routes": ["ungauged_localized", "gauge_slice_plus_strata"],
            "requirements": [
                "independently replayed emptiness identity",
                "exhaustive M1-versus-explicit-pivot partition",
                "replayed witness for every non-M1 pivot-zero stratum",
            ],
            "engine_empty_is_candidate_only": True,
        }
    }
    related = []
    if os.path.exists(EVENTS):
        for line in open(EVENTS):
            if line.strip():
                event = json.loads(line)
                if (event.get("from") == PREVIOUS_RULESET and
                        event.get("to") == RULESET and
                        event.get("op") in ("release-ruleset.intent", "release-ruleset")):
                    related.append(event)
    completed = [e for e in related if e["op"] == "release-ruleset"]
    pending = [e for e in related if e["op"] == "release-ruleset.intent" and
               not any(d["seq"] == e["seq"] for d in completed)]
    existing = reg.get("rulesets", {}).get(RULESET)
    if existing is not None:
        if existing != new:
            raise RuntimeError("%s already exists with different immutable content" % RULESET)
        if reg.get("current") != RULESET:
            raise RuntimeError("%s exists but is not current; registry state is inconsistent" %
                               RULESET)
        if not completed:
            if not pending:
                raise RuntimeError("%s is current without a writer intent event" % RULESET)
            event = dict(pending[-1])
            event["op"] = "release-ruleset"
            with open(EVENTS, "a") as fh:
                fh.write(json.dumps(event, sort_keys=True) + "\n")
            print("release-ruleset: recovered completion event for %s (event seq %d)" %
                  (RULESET, event["seq"]))
            return
        print("release-ruleset: %s already current (idempotent, no event)" % RULESET)
        return
    if reg.get("current") != PREVIOUS_RULESET:
        raise RuntimeError("cannot release %s from registry current=%s" %
                           (RULESET, reg.get("current")))

    if pending:
        event = dict(pending[-1])
        seq = event["seq"]
    else:
        seq = _next_seq()
        event = {"seq": seq, "op": "release-ruleset.intent",
                 "from": PREVIOUS_RULESET, "to": RULESET,
                 "basis": "C4 lead ruling, task ledger T-ASYS4 seq 89"}
        with open(EVENTS, "a") as fh:
            fh.write(json.dumps(event, sort_keys=True) + "\n")
    reg["rulesets"][RULESET] = new
    reg["current"] = RULESET
    tmp = path + ".tmp"
    with open(tmp, "w") as fh:
        json.dump(reg, fh, indent=1, sort_keys=True)
        fh.write("\n")
    os.replace(tmp, path)
    event["op"] = "release-ruleset"
    with open(EVENTS, "a") as fh:
        fh.write(json.dumps(event, sort_keys=True) + "\n")
    print("release-ruleset: %s -> %s (event seq %d)" %
          (PREVIOUS_RULESET, RULESET, seq))


def _window(rung, completeness, engine_stack, engine_pin, outcome="full", budget_s=None):
    """The kb-entry@v2 window stamp: the entry's self-described guarantee (S3)."""
    return {"ruleset": _registry_current(),
            "reach": {"rung": rung, "completeness": completeness,
                      "budget_s": budget_s, "outcome": outcome},
            "engine": {"stack": engine_stack, "pin": engine_pin},
            "scope_caveats": ["multiplicity-free", "skeletal"]}


def _payload(obj, object_schema="umtc-v1"):
    """Profile-typed payload + its content hash (envelope/payload split, ADR 0015 D1)."""
    p = {"object_schema": object_schema, "object": obj}
    return p, hashlib.sha256(json.dumps(p, sort_keys=True).encode()).hexdigest()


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


def _nocat_proof_grade(doc, result_path):
    """Defense-in-depth admission for product NOCAT: schema semantics already require a global,
    replayed proof; ingest additionally binds every referenced witness to bytes inside this run
    artifact.  Returns the compact KB grade."""
    proof = doc["pentagon"]["proof"]
    base = os.path.realpath(os.path.dirname(result_path))
    refs = [proof["slice"]["witness"]]
    refs += [r["witness"] for r in proof["strata"]["strata"]]
    clean = []
    for ref in refs:
        path = os.path.realpath(os.path.join(base, ref["file"]))
        if os.path.commonpath([base, path]) != base or not os.path.isfile(path):
            raise ValueError("NOCAT witness is missing or escapes the run artifact")
        digest = hashlib.sha256(open(path, "rb").read()).hexdigest()
        if digest != ref["sha256"]:
            raise ValueError("NOCAT witness sha256 mismatch: %s" % ref["file"])
        clean.append({"file": ref["file"], "sha256": digest, "kind": "empty",
                      "replayed": True})
    strata = proof["strata"]
    return {
        "scope": proof["scope"], "route": proof["route"], "replayed": True,
        "pivots": strata["pivots"], "m1_pivots": strata["m1_pivots"],
        "strata_pivots": strata["strata_pivots"],
        "m1": list(strata["m1"]),
        "strata": [r["pivot"] for r in strata["strata"]],
        "slice_witness": clean[0], "strata_witnesses": clean[1:]
    }


def _bound_run_witness(ref, result_path):
    """Return a byte-checked run-local witness reference, or None for advisory/dangling refs."""
    if not isinstance(ref, dict) or "file" not in ref or "sha256" not in ref:
        return None
    base = os.path.realpath(os.path.dirname(result_path))
    path = os.path.realpath(os.path.join(base, ref["file"]))
    if os.path.commonpath([base, path]) != base or not os.path.isfile(path):
        return None
    digest = hashlib.sha256(open(path, "rb").read()).hexdigest()
    if digest != ref["sha256"]:
        return None
    return {
        "file": ref["file"], "sha256": digest, "kind": ref.get("kind"),
    }


def _save_entry(fn, e):
    if (e.get("classification", {}).get("type") == "no_categorification" and
            e.get("window", {}).get("ruleset") == RULESET):
        import db_schema
        db_schema.validate_nocat_grade(e.get("grades", {}).get("no_categorification"))
    jsonschema.validate(e, KB_SCHEMA_V2 if e.get("schema") == "kb-entry@v2" else KB_SCHEMA)
    with open(os.path.join(KB, "objects", fn), "w") as fh:
        json.dump(e, fh, indent=1, sort_keys=True)


def ingest_s2_certs(results_path, witness_dir=None, replay_path=None):
    """S2 campaign results -> KB grades + witness references (closing the certified-but-not-
    recorded gap: certificates existed that the KB did not know about; step 5).

    strata rows  (ring-keyed)  -> grades.strata on every F-carrying entry of the ring, with
                                  per-pivot witness refs {file, sha256, replayed};
    hexcert rows (spec-keyed)  -> grades.braiding_completeness on the matching SOLVED parent,
                                  with its hexagon-vdim witness ref.
    TIMEOUT/UNRESOLVED rows make NO claim and are skipped (honest lanes).  `replayed` comes
    from the replay sweep rows (witness_replay.jl) -- a witness is only marked replayed when
    the engine-free chain verified it.  Idempotent; intent-first event."""
    import hashlib as _h
    import re as _re
    rows = [json.loads(l) for l in open(results_path) if l.strip()]
    replayed_ok = set()
    if replay_path and os.path.exists(replay_path):
        for l in open(replay_path):
            if l.strip():
                r = json.loads(l)
                if r.get("kind") == "witness_replay" and r.get("replayed"):
                    replayed_ok.add((r.get("ring") or r.get("input"), r["witness"]))
    run = _run_pin(results_path, "S2 certificate campaign results (strata + hexagon completeness)")
    objdir = os.path.join(KB, "objects")

    def wref(scope_key, subdir, fname):
        p = os.path.join(witness_dir or "", subdir, fname) if witness_dir else None
        if not (p and os.path.exists(p)):
            return None
        return {"file": fname, "sha256": _h.sha256(open(p, "rb").read()).hexdigest(),
                "replayed": (scope_key, fname) in replayed_ok}

    plan, changed = {}, []
    def touch(fn):
        if fn not in plan:
            p = os.path.join(objdir, fn)
            if not os.path.exists(p):
                return None
            plan[fn] = json.load(open(p))
        return plan[fn]

    for r in rows:
        if r.get("kind") == "strata" and r.get("certified"):
            ring = r["ring"]
            grade = ("CERTIFIED_MODULI: every {pentagon, pivot=0} locus empty after bubble "
                     "saturation (%d pivots) -- the slice reaches every nondegenerate orbit"
                     % r.get("pivots", 0))
            wits = []
            if witness_dir and os.path.isdir(os.path.join(witness_dir, ring)):
                wits = [w for w in (wref(ring, ring, f)
                                    for f in sorted(os.listdir(os.path.join(witness_dir, ring))))
                        if w]
            for fn in sorted(os.listdir(objdir)):
                if not _is_solved_parent_filename(fn, ring) \
                        and not fn.startswith("%s__cat_" % ring):
                    continue
                e = touch(fn)
                if e is None or e.get("grades", {}).get("strata") == grade:
                    continue
                e.setdefault("grades", {})["strata"] = grade
                if wits:
                    e["grades"]["strata_witnesses"] = wits
                changed.append(e["id"])
        elif (r.get("kind") == "hexcert" and r.get("certified") and
              r.get("trust") in ("theorem", "witnessed")):
            m = _re.match(r"^solved_(FR_\d+_\d+_\d+_\d+)_(\d+)$", r.get("input", ""))
            if not m:
                continue
            fn = "SOLVED__%s__%s.json" % (m.group(1), m.group(2))
            e = touch(fn)
            grade = ("CERTIFIED: hexagon vdim == extracted == %d (%s)"
                     % (r["extracted"], r["method"]))
            if e is None or e.get("grades", {}).get("braiding_completeness") == grade:
                continue
            w = wref(r["input"], "", r["input"] + "_hex.json")
            if r.get("trust") == "witnessed" and not (w and w["replayed"]):
                continue
            e.setdefault("grades", {})["braiding_completeness"] = grade
            if w:
                e["grades"]["braiding_completeness_witness"] = w
            changed.append(e["id"])

    if not changed:
        print("ingest-s2-certs: nothing new (idempotent, no event)")
        return
    seq = _next_seq()
    with open(EVENTS, "a") as fh:
        fh.write(json.dumps({"seq": seq, "op": "ingest-s2-certs.intent", "run": run,
                             "n_entries": len(set(changed))}, sort_keys=True) + "\n")
    for fn, e in plan.items():
        if e["id"] in changed:
            e.setdefault("history", []).append({"seq": seq, "changed": ["grades.s2"], "run": run})
            _save_entry(fn, e)
    with open(EVENTS, "a") as fh:
        fh.write(json.dumps({"seq": seq, "op": "ingest-s2-certs", "run": run,
                             "n_entries": len(set(changed))}, sort_keys=True) + "\n")
    print("ingest-s2-certs: %d entries upgraded (event seq %d)" % (len(set(changed)), seq))


def ingest_r4(cert_path):
    """Legacy ring-level R4 certificates -> local slice grades, never global completeness."""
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
        for fn in sorted(os.listdir(os.path.join(KB, "objects"))):
            if not _is_solved_parent_filename(fn, ring):
                continue
            e = json.load(open(os.path.join(KB, "objects", fn)))
            if e.get("grades", {}).get("slice_completeness") == status:
                continue                                   # idempotent
            e.setdefault("grades", {})["slice_completeness"] = status
            e.setdefault("history", []).append({
                "seq": seq, "changed": ["grades.slice_completeness"], "run": run})
            _save_entry(fn, e)
            changed.append(e["id"])
    if changed:
        with open(EVENTS, "a") as fh:
            fh.write(json.dumps({"seq": seq, "op": "ingest-r4", "run": run,
                                 "field": "grades.slice_completeness",
                                 "n_changed": len(changed),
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




def _make_twist_matcher():
    """Optional external T-candidate corroboration.

    Exact internally derived phases are compared to admitted rational candidates
    from the source decimals.  Numeric-only rows receive an explicitly legacy
    tolerance grade.  Neither path proves source identity, S equality, or
    categorical equivalence.
    """
    if not os.environ.get("ANYONWIKI_DIR"):
        return None
    import db_anyonwiki as AW
    import verify_db_roundtrip as RT
    import db_roundtrip_julia as RJ
    root = AW.corpus_dir()
    db_fps = {}

    def matcher(ring, tw_exact=None, tw_numeric=None):
        if ring not in db_fps:
            try:
                parsed = AW.parse_ring(
                    os.path.join(root, "data", "FusionRings", ring))
                db_fps[ring] = {
                    "exact": RJ._db_candidate_fps(parsed),
                    "numeric": [RJ._canon(x)
                                for x in RT._db_structures(parsed)],
                    "n_source_rows": parsed.get("n_twist_rows", 0),
                    "n_unadmitted_rows": len(
                        parsed.get("twist_candidate_errors", [])),
                    "source_error": None,
                }
            except Exception as exc:                       # noqa: BLE001
                db_fps[ring] = {
                    "exact": [], "numeric": [],
                    "n_source_rows": 0, "n_unadmitted_rows": 0,
                    "source_error": "%s: %s"
                                    % (type(exc).__name__, exc),
                }
        fps = db_fps[ring]
        if fps["source_error"]:
            return RJ.EXTERNAL_TWIST_RECOGNITION_UNRESOLVED
        if fps["n_source_rows"] == 0:
            return RJ.VERIFIED_NO_EXTERNAL_TWIST_DATA
        if not fps["exact"]:
            return RJ.EXTERNAL_TWIST_RECOGNITION_UNRESOLVED
        if tw_exact is not None:
            fp = RJ._canon_exact(tw_exact)
            if fp in fps["exact"]:
                return RJ.EXTERNAL_TWIST_CANDIDATE_MATCH
            return (
                RJ.EXTERNAL_TWIST_RECOGNITION_UNRESOLVED
                if fps["n_unadmitted_rows"]
                else RJ.EXTERNAL_TWIST_CANDIDATE_MISMATCH)
        fp = RJ._canon(tw_numeric)
        hit = any(len(d) == len(fp) and
                  all(abs(a - b) < RJ.TOL for a, b in zip(fp, d))
                  for d in fps["numeric"])
        if hit:
            return RJ.LEGACY_NUMERIC_TWIST_MATCH
        return (
            RJ.EXTERNAL_TWIST_RECOGNITION_UNRESOLVED
            if fps["n_unadmitted_rows"]
            else RJ.LEGACY_NUMERIC_TWIST_MISMATCH)
    return matcher


_ENGINE_PIN = "prototype/jl Project+Manifest"


def ingest_ring_result(result_path, specs_dir):
    """The ring_pipeline tail: ONE current ring_result@v2 artifact -> KB. Native artifact consumption (the
    mechanization rule: no log parsing in the production path).  Creates SOLVED parents for certified
    F-classes (gauge class recorded), attaches the local R4 slice grade, creates braided CHILD
    entries per classified braiding (normalized: R payload + parent-F sha256), and mints a NOCAT
    theorem entry only for a C4-admitted EMPTY carrying a globally scoped, independently replayed
    no-completion certificate. A bare engine dim=-1 is never ingestible product evidence.
    PLAN-THEN-COMMIT: the change set is computed first; a no-op ingest
    writes NO events (idempotent resume stays noise-free), and when there IS work the intent event
    still precedes every object write (intent-first preserved).  NOT concurrency-safe: callers
    serialize (ring_pipeline ingests from its main thread only)."""
    import db_schema
    doc = db_schema.validate_ring_result(json.load(open(result_path)))
    ring = doc["ring"]
    status = doc["pipeline_status"]
    if status not in ("OK", "EMPTY"):
        print("ingest-ring-result: %s is %s -- nothing to ingest" % (ring, status))
        return
    run = _run_pin(result_path, "ring_pipeline single-ring artifact (ring_result@v2)")
    objdir = os.path.join(KB, "objects")
    plan = {}                                              # filename -> entry (insertion-ordered)
    changed = []
    src = {k: v for k, v in doc.get("source", {}).items()
           if k in ("corpus", "git_sha", "spec_sha256")}   # only schema-known source fields pass through

    if status == "EMPTY":
        historical_path = os.path.join(
            objdir, "NOCAT__%s.json" % ring)
        if os.path.exists(historical_path):
            historical = json.load(open(historical_path))
            repo = os.path.dirname(KB)
            validity = kb_validity.status_for_entry(
                historical, kb=KB, repo=repo)
            if validity != "VALID":
                raise ValueError(
                    "%s has evidence validity %s and cannot receive new NOCAT "
                    "admission" % (historical["id"], validity))
        proof_grade = _nocat_proof_grade(doc, result_path)
        fn = "NOCAT__%s.json" % ring
        path = os.path.join(objdir, fn)
        if not os.path.exists(path):
            pay, psha = _payload(doc["object"])
            entry = {
                "schema": "kb-entry@v2", "id": "NOCAT:%s" % ring, "phase": "debug",
                "spine_id": None, "gauge_class": None,
                "classification": {"type": "no_categorification", "profile": "fusion_cat@v1",
                                   "detail": "global no-completion certificate replayed: this based "
                                             "ring admits no categorification in the declared scope"},
                "grades": {"no_categorification": proof_grade},
                "window": _window("fusion_cat", "witnessed",
                                  "Solve + Witness replay via ring_pipeline", _ENGINE_PIN,
                                  budget_s=doc.get("budget_s")),
                "provenance": {"f_r_origin": "none", "proof_artifact": run},
                "payload": pay, "payload_sha256": psha,
            }
            if src:
                entry["provenance"]["source"] = src
            plan[fn] = entry
            changed.append(entry["id"])
        else:
            entry = json.load(open(path))
            old = entry.get("grades", {}).get("no_categorification")
            if old != proof_grade or entry.get("window", {}).get("reach", {}).get("completeness") != "witnessed":
                entry["classification"] = {
                    "type": "no_categorification", "profile": "fusion_cat@v1",
                    "detail": "global no-completion certificate replayed: this based ring admits "
                              "no categorification in the declared scope"
                }
                entry.setdefault("grades", {})["no_categorification"] = proof_grade
                entry["window"] = _window("fusion_cat", "witnessed",
                                          "Solve + Witness replay via ring_pipeline", _ENGINE_PIN,
                                          budget_s=doc.get("budget_s"))
                entry.setdefault("provenance", {})["proof_artifact"] = run
                entry.setdefault("history", []).append({
                    "seq": None, "changed": [
                        "classification", "grades.no_categorification", "window", "provenance.proof_artifact"
                    ], "run": run
                })
                plan[fn] = entry
                changed.append(entry["id"])
    elif doc.get("pentagon", {}).get("status") == "FULL_DATA":
        # F_PRESENT full-data lane (step 5): an externally supplied, LADDER-VERIFIED (N,F,R)
        # becomes parent+child entries -- provenance f_r_origin=external_verified carries the
        # lane; entry shape stays uniform so spine/grade stations treat it like any slice.
        row = next((b for b in doc.get("braidings", []) if "verdict" in b), None)
        spath = os.path.join(specs_dir, row["spec"]) if row and row.get("spec") else None
        if row and spath and os.path.exists(spath):
            spec = db_schema.load_scalar_spec(spath)
            pfn, cfn = "SOLVED__%s__1.json" % ring, "SOLVED__%s__1__R1.json" % ring
            if not os.path.exists(os.path.join(objdir, pfn)):
                pay, psha = _payload({"rank": len(spec["labels"]), "labels": spec["labels"],
                                      "unit": spec["unit"], "N": spec["N"], "F": spec["F"], "R": {}})
                entry = {
                    "schema": "kb-entry@v2", "id": "SOLVED:%s/1" % ring, "phase": "debug",
                    "spine_id": None, "gauge_class": None,
                    "classification": {"type": "pentagon_PROVED", "profile": "fusion_cat@v1",
                                       "detail": "external full-data lane: fusion rung held "
                                                 "inside the verified modular ladder"},
                    "grades": {},
                    "window": _window("fusion_cat", "none",
                                      "Verify.verify_modular full-data ladder via ring_pipeline",
                                      _ENGINE_PIN, budget_s=doc.get("budget_s")),
                    "provenance": {"f_r_origin": "external_verified"},
                    "payload": pay, "payload_sha256": psha,
                }
                if src:
                    entry["provenance"]["source"] = src
                plan[pfn] = entry
                changed.append(entry["id"])
            if not os.path.exists(os.path.join(objdir, cfn)) and cfn not in plan:
                pe = plan.get(pfn) or json.load(open(os.path.join(objdir, pfn)))
                pay, psha = _payload({"rank": len(spec["labels"]), "labels": spec["labels"],
                                      "unit": spec["unit"], "N": spec["N"], "R": spec.get("R", {})})
                entry = {
                    "schema": "kb-entry@v2", "id": "SOLVED:%s/1/R1" % ring, "phase": "debug",
                    "spine_id": None, "gauge_class": None,
                    "parent_id": pe["id"], "parent_payload_sha256": pe.get("payload_sha256", ""),
                    "classification": _classification_from_verdict(row, "modular@v1"),
                    "grades": {},
                    "window": _window("modular", "none",
                                      "Verify.verify_modular full-data ladder via ring_pipeline",
                                      _ENGINE_PIN, budget_s=doc.get("budget_s")),
                    "provenance": {"f_r_origin": "external_verified",
                                   "source": pe["provenance"].get("source", {})},
                    "payload": pay, "payload_sha256": psha,
                }
                tw = row.get("twist_h")
                derived = {}
                if tw is not None:
                    derived["twist_h"] = tw
                if row.get("gauss") is not None:
                    derived["gauss"] = row["gauss"]
                derived.update(CS.explicit_profile_evidence(row))
                if derived:
                    entry["derived"] = derived
                plan[cfn] = entry
                changed.append(entry["id"])
    else:
        gauge = doc.get("gauge", {})
        nclasses = gauge.get("n_classes")
        classes = gauge.get("classes", [])
        # 1) SOLVED parents for every certified F-class (planned, not yet written)
        new_parent_fns = set()
        for row in doc["f_classes"]:
            if row["verdict"] != "PROVED":
                continue
            k = row["k"]
            fn = "SOLVED__%s__%s.json" % (ring, k)
            if os.path.exists(os.path.join(objdir, fn)):
                continue                                   # idempotent
            spath = os.path.join(specs_dir, row["spec"])
            if not os.path.exists(spath):
                continue
            spec = db_schema.load_scalar_spec(spath)
            gcls = row.get("gauge_class")
            detail = "certified by ring_pipeline (rung-0 gate + pentagon + M1)"
            gauge_class = None
            if gcls is not None and nclasses:
                detail += "; gauge class %d of %d (kernel invariants)" % (gcls, nclasses)
                members = sorted(str(m) for m in classes[gcls - 1]) if 0 < gcls <= len(classes) else [str(k)]
                gauge_class = {                            # ADR 0016 D7 structured (v2 bundle, RULED)
                    "representative": min(members, key=int),
                    "representative_rule": "min-slice-index@v0 (D4 lex-canonical arrives with spine, step 4)",
                    "members": members, "orbit_size": len(members),
                    "invariants_sha256": None,             # kernel-invariant vector not in ring_result yet
                    "residual_gauge": "unresolved"}
            pay, psha = _payload({"rank": len(spec["labels"]), "labels": spec["labels"],
                                  "unit": spec["unit"], "N": spec["N"], "F": spec["F"],
                                  "R": spec.get("R", {})})
            entry = {
                "schema": "kb-entry@v2", "id": "SOLVED:%s/%s" % (ring, k), "phase": "debug",
                "spine_id": None, "gauge_class": gauge_class,
                "classification": {"type": "pentagon_PROVED", "profile": "fusion_cat@v1",
                                   "detail": detail},
                "grades": {},
                "window": _window("fusion_cat", "none",
                                  "Solve.jl (Singular stdfglm + Nemo QQBar) -> certified by "
                                  "Verify.verify_fusion_category", _ENGINE_PIN,
                                  budget_s=doc.get("budget_s")),
                "provenance": {"f_r_origin": "solver"},
                "payload": pay, "payload_sha256": psha,
            }
            if src:
                entry["provenance"]["source"] = src
            plan[fn] = entry
            new_parent_fns.add(fn)
            changed.append(entry["id"])
        # 2) R4 is a MAIN-SLICE count only.  It may be retained as debug evidence but cannot
        #    populate the global completeness grade or window.  Global positive-F admission
        #    waits for its own released ruleset.
        cert = doc.get("r4", {})
        if cert.get("certified"):
            cstat = ("CERTIFIED_COMPLETE_SLICE: ring-level vdim == extracted == %d (%s)"
                     % (cert["extracted"], cert["method"]))
            ondisk = [fn for fn in sorted(os.listdir(objdir))
                      if _is_solved_parent_filename(fn, ring)]
            for fn in sorted(set(ondisk) | new_parent_fns):
                if fn in plan:
                    plan[fn].setdefault("grades", {})["slice_completeness"] = cstat
                    continue
                e = json.load(open(os.path.join(objdir, fn)))
                if e.get("grades", {}).get("slice_completeness") == cstat:
                    continue                               # idempotent
                e.setdefault("grades", {})["slice_completeness"] = cstat
                e.setdefault("history", []).append({
                    "seq": None, "changed": ["grades.slice_completeness"], "run": run})
                plan[fn] = e
                if e["id"] not in changed:
                    changed.append(e["id"])
        # 3) braided children per classified braiding (parents resolved from plan OR disk)
        matcher = _make_twist_matcher()
        parents = {}
        for row in doc["braidings"]:
            if "verdict" not in row or "k" not in row:
                continue                                   # honest lanes (UNRESOLVED_FIELD/...) make no entries
            fk, m = row["f_k"], row["k"]
            pfile = "SOLVED__%s__%s.json" % (ring, fk)
            cfile = "SOLVED__%s__%s__R%s.json" % (ring, fk, m)
            if os.path.exists(os.path.join(objdir, cfile)) or cfile in plan:
                continue                                   # idempotent
            if pfile not in parents:
                pe = plan.get(pfile)
                if pe is None:
                    ppath = os.path.join(objdir, pfile)
                    if not os.path.exists(ppath):
                        continue
                    pe = json.load(open(ppath))
                pobj = pe["payload"]["object"] if pe.get("schema") == "kb-entry@v2" else pe["object"]
                # v2 parent: its payload hash; v1 (pre-migration) parent: sha of object.F
                # (documented in the v2 schema; the genesis bulk wave normalizes)
                fsha = pe.get("payload_sha256") or \
                    hashlib.sha256(json.dumps(pobj.get("F", {}), sort_keys=True).encode()).hexdigest()
                parents[pfile] = (pe, pobj, fsha)
            pe, pobj, fsha = parents[pfile]
            rtab = {}
            spath = os.path.join(specs_dir, row.get("spec", ""))
            if row.get("spec") and os.path.exists(spath):
                rtab = db_schema.validate_scalar_spec(
                    json.load(open(spath))).get("R", {})
            pay, psha = _payload({"rank": pobj["rank"], "labels": pobj["labels"],
                                  "unit": pobj["unit"], "N": pobj["N"], "R": rtab})
            entry = {
                "schema": "kb-entry@v2",
                "id": "SOLVED:%s/%s/R%s" % (ring, fk, m), "phase": "debug",
                "spine_id": None, "gauge_class": None,
                "parent_id": pe["id"], "parent_payload_sha256": fsha,
                "classification": _classification_from_verdict(row, "modular@v1"),
                "grades": {},
                "window": _window("modular", "none",
                                  "Solve.solve_hexagon (Singular over Q(zeta_N)) -> "
                                  "Verify.verify_modular classifier", _ENGINE_PIN,
                                  budget_s=doc.get("budget_s")),
                "provenance": {"f_r_origin": "solver",
                               "source": pe["provenance"].get("source", {})},
                "payload": pay, "payload_sha256": psha,
            }
            tw = row.get("twist_h")
            tw_exact = row.get("twist_h_exact")
            derived = {}
            if tw is not None:
                derived["twist_h"] = tw
            if matcher and (tw_exact is not None or tw is not None) and \
                    CS.is_current_modular(entry["classification"]["type"]):
                entry["grades"]["closed_loop"] = matcher(
                    ring, tw_exact=tw_exact, tw_numeric=tw)
            if row.get("gauss") is not None:
                derived["gauss"] = row["gauss"]
            derived.update(CS.explicit_profile_evidence(row))
            if derived:
                entry["derived"] = derived
            plan[cfile] = entry
            changed.append(entry["id"])
        # 4) inline S2: hexagon-completeness grades from the production chain (step 5)
        for hc in doc.get("hex_completeness", []):
            if (not hc.get("certified") or
                    hc.get("trust") not in ("theorem", "witnessed")):
                continue
            witness = _bound_run_witness(hc.get("witness"), result_path)
            if hc.get("trust") == "witnessed":
                replay = hc.get("replay")
                if (witness is None or not isinstance(replay, dict) or
                        replay.get("replayed") is not True):
                    continue
            fn = "SOLVED__%s__%s.json" % (ring, hc["f_k"])
            e = plan.get(fn)
            if e is None:
                p = os.path.join(objdir, fn)
                if not os.path.exists(p):
                    continue
                e = json.load(open(p))
            grade = ("CERTIFIED: hexagon vdim == extracted == %d (%s)"
                     % (hc["extracted"], hc["method"]))
            if e.get("grades", {}).get("braiding_completeness") == grade:
                continue
            e.setdefault("grades", {})["braiding_completeness"] = grade
            if witness is not None:
                e["grades"]["braiding_completeness_witness"] = {
                    "file": witness["file"], "sha256": witness["sha256"],
                    "replayed": True}
            if fn not in plan:
                e.setdefault("history", []).append({"seq": None,
                                                    "changed": ["grades.braiding_completeness"],
                                                    "run": run})
            plan[fn] = e
            if e["id"] not in changed:
                changed.append(e["id"])
        cert = doc.get("r4", {})
        slice_witness = _bound_run_witness(cert.get("witness"), result_path)
        if slice_witness is not None:
            for fn in list(plan):                          # R4 witness ref rides the new parents
                if _is_solved_parent_filename(fn, ring):
                    plan[fn].setdefault("grades", {})["slice_completeness_witness"] = {
                        "file": slice_witness["file"], "sha256": slice_witness["sha256"],
                        "kind": slice_witness["kind"],
                        "scope": "main_gauge_slice",
                        "replayed": cert.get("trust") == "witnessed"}

    if not plan:
        print("ingest-ring-result: %s -> nothing new (idempotent, no event)" % ring)
        return
    # COMMIT: intent event, then every planned write, then the completion event
    seq = _next_seq()
    with open(EVENTS, "a") as fh:                          # INTENT first: no entries without an event
        fh.write(json.dumps({"seq": seq, "op": "ingest-ring-result.intent", "run": run,
                             "ring": ring}, sort_keys=True) + "\n")
    for fn, e in plan.items():
        for h in e.get("history", []):
            if h.get("seq") is None:
                h["seq"] = seq
        _save_entry(fn, e)
    with open(EVENTS, "a") as fh:
        fh.write(json.dumps({"seq": seq, "op": "ingest-ring-result", "run": run, "ring": ring,
                             "pipeline_status": status, "n_changed": len(changed),
                             "changed": sorted(changed)}, sort_keys=True) + "\n")
    print("ingest-ring-result: %s -> %d entries (event seq %d)" % (ring, len(changed), seq))


def ingest_braidings(log_path, outdir):
    """RETIRED TRANSITIONAL BRIDGE (2026-07-21): parses a hexagon sweep LOG -- the pre-JSONL era's
    data carrier.  All forward ingestion goes through ingest_ring_result (native ring_result@v2
    artifacts); this command remains ONLY to replay the archived historical sweeps and warns on
    use.  Original semantics: braided-object CHILD entries per (parent, Rk) -- classification +
    twist from the sweep log, R payload from the emitted spec, parent F referenced by sha256;
    closed-loop grade when ANYONWIKI_DIR is set; idempotent per child."""
    print("WARNING: ingest_braidings is the RETIRED log-bridge; forward ingestion uses "
          "ingest_ring_result (native artifacts). Proceeding for historical replay only.")
    import re
    run = _run_pin(log_path, "braided children from a hexagon sweep (normalized: R + parent-F sha)")
    seq = _next_seq()
    matcher = _make_twist_matcher()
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
        effective = CS.effective_type(ty)
        classification = {"type": effective}
        if effective != ty:
            classification["detail"] = (
                "retired log bridge asserted %s; current-profile re-verification "
                "is required" % ty)
        entry = {
            "schema": "kb-entry@v1",
            "id": "SOLVED:%s/%s/R%d" % (ring, idx, k),
            "phase": "debug",
            "parent": pe["id"],
            "object": {"rank": pe["object"]["rank"], "labels": pe["object"]["labels"],
                       "unit": pe["object"]["unit"], "N": pe["object"]["N"], "R": rtab},
            "classification": classification,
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
            if matcher and CS.is_current_modular(effective):
                entry["grades"]["closed_loop"] = matcher(
                    ring, tw_numeric=tw)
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
    if len(sys.argv) == 2 and sys.argv[1] == "release-c4-ruleset":
        release_c4_ruleset()
        raise SystemExit(0)
    if len(sys.argv) < 3:
        print("usage: kb_ingest.py r4|families <artifact.json> | braidings <sweep.log> <outdir> | "
              "ring-result <ring_result.json> <specs_dir> | release-c4-ruleset")
        raise SystemExit(2)
    cmd = sys.argv[1]
    if cmd == "r4":
        ingest_r4(sys.argv[2])
    elif cmd == "families":
        ingest_families(sys.argv[2])
    elif cmd == "braidings":
        ingest_braidings(sys.argv[2], sys.argv[3])
    elif cmd == "ring-result":
        ingest_ring_result(sys.argv[2], sys.argv[3])
    else:
        print("unknown command:", cmd); raise SystemExit(2)
