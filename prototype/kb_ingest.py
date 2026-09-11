"""Historical debug-KB grades and explicit no-write category boundaries.

The S2, R4, family-grade and C4 registry commands retain their limited legacy
semantics. Native ring-result and braiding-log intake do not mint categories;
complete verification and retained evidence use the public theory stages.
Existing records, events and payload readers are preserved. A future released
writer must consume the selected typed scientific evidence, not this retired
candidate transaction implementation.
"""
import hashlib
import json
import math
import os
import stat
import sys
from copy import deepcopy

import jsonschema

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
RULESET_BODY_SHA256 = (
    "be70a7084eaa0bf1aeb25bd27f67dee82760dbbc00305106b8aa003a95a729b5")


class NativeIngestCompatibilityOnly(ValueError):
    """A readable legacy producer artifact has no current category authority."""


class NativeIngestRepresentationNotWritable(ValueError):
    """A current exact representation lacks a truthful debug-KB payload type."""


class NativeIngestNoIndependentNocatReplay(ValueError):
    """An EMPTY producer claim lacks an independent content-replay adapter."""


class NativeIngestCategoryContractNotWritable(ValueError):
    """Exact scalar evidence lacks a truthful released KB category contract."""


def _parse_strict_json_bytes(raw):
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError("native ingest artifact is not UTF-8") from exc

    def unique_object(pairs):
        out = {}
        for key, value in pairs:
            if key in out:
                raise ValueError("duplicate JSON key %r in native ingest artifact" % key)
            out[key] = value
        return out

    def reject_constant(value):
        raise ValueError("non-finite JSON constant %r in native ingest artifact" % value)

    def finite_float(value):
        parsed = float(value)
        if not math.isfinite(parsed):
            raise ValueError("non-finite JSON number in native ingest artifact")
        return parsed

    try:
        document = json.loads(
            text, object_pairs_hook=unique_object,
            parse_float=finite_float,
            parse_constant=reject_constant)
    except (TypeError, json.JSONDecodeError) as exc:
        raise ValueError("invalid native ingest JSON: %s" % exc) from exc
    return raw, document, hashlib.sha256(raw).hexdigest()


def _read_regular_fd_once(fd):
    def snapshot(info):
        return (
            info.st_dev, info.st_ino, info.st_size,
            getattr(info, "st_mtime_ns", int(info.st_mtime * 10 ** 9)),
            getattr(info, "st_ctime_ns", int(info.st_ctime * 10 ** 9)),
        )

    before = os.fstat(fd)
    if not stat.S_ISREG(before.st_mode):
        raise ValueError("native ingest requires a regular artifact file")
    chunks = []
    while True:
        chunk = os.read(fd, 1024 * 1024)
        if not chunk:
            break
        chunks.append(chunk)
    raw = b"".join(chunks)
    if snapshot(before) != snapshot(os.fstat(fd)):
        raise ValueError("native ingest artifact changed while it was read")
    return raw


def _strict_json_bytes(path):
    """Read one regular, non-symlink JSON artifact exactly once."""
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
    try:
        fd = os.open(path, flags)
    except OSError as exc:
        raise ValueError("native ingest cannot open a regular artifact file") from exc
    try:
        raw = _read_regular_fd_once(fd)
    finally:
        os.close(fd)
    return _parse_strict_json_bytes(raw)


def _validate_v2_payload_digest(entry):
    if entry.get("schema") != "kb-entry@v2":
        return
    actual = hashlib.sha256(
        json.dumps(entry["payload"], sort_keys=True).encode()).hexdigest()
    if entry.get("payload_sha256") != actual:
        raise ValueError("native ingest encountered an invalid KB payload digest")


def _ruleset_body_sha256(body):
    return hashlib.sha256(json.dumps(
        body, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False, allow_nan=False).encode("utf-8")).hexdigest()


def _registry_current():
    _raw, reg, _digest = _strict_json_bytes(
        os.path.join(KB, "registry", "profiles.json"))
    if (not isinstance(reg, dict) or
            reg.get("schema") != "profiles-registry@v1" or
            not isinstance(reg.get("rulesets"), dict)):
        raise RuntimeError("native ingest registry is malformed or unversioned")
    cur = reg.get("current")
    if cur != RULESET:
        raise RuntimeError("registry current=%s != writer RULESET=%s (release the rule-set "
                           "before ingesting under it)" % (cur, RULESET))
    body = reg["rulesets"].get(RULESET)
    if not isinstance(body, dict):
        raise RuntimeError("native ingest registry lacks the current rule-set body")
    body_sha256 = _ruleset_body_sha256(body)
    if body_sha256 != RULESET_BODY_SHA256:
        raise RuntimeError(
            "native ingest current rule-set body differs from its immutable "
            "scientific contract")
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
    if _ruleset_body_sha256(new) != RULESET_BODY_SHA256:
        raise RuntimeError(
            "cannot release a mutated predecessor as the immutable current rule-set")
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




def ingest_ring_result(result_path, specs_dir):
    """Validate the producer envelope, then refuse unavailable KB authority.

    The released debug vocabulary predates the six-tag classifier and
    ``pentagon_PROVED`` parent type; its ``umtc-v1`` payload cannot type every
    F-only or braided/nonmodular category truthfully.  No native writer is
    implemented here.  Complete verification and retained evidence belong to
    the public theory stages, not a gate-bypassed candidate KB transaction.
    ``specs_dir`` is retained for the existing caller; no spec is opened.
    """
    import db_schema
    _raw, result_document, _digest = _strict_json_bytes(result_path)
    doc = db_schema.validate_ring_result(result_document)
    ring = doc["ring"]
    status = doc["pipeline_status"]
    if status == "EMPTY":
        raise NativeIngestNoIndependentNocatReplay(
            "native EMPTY ingestion is disabled: witness bytes are bound but not "
            "independently replayed")
    if status != "OK":
        print("ingest-ring-result: %s is %s -- nothing to ingest" % (ring, status))
        return
    _registry_current()
    raise NativeIngestCategoryContractNotWritable(
        "native scalar category minting is disabled until an append-only "
        "six-tag/pentagon ruleset and truthful profile-typed payload/current-"
        "view contract are released")


def ingest_braidings(log_path, outdir):
    """Refuse the retired log bridge without reading or writing an artifact."""
    raise NativeIngestCompatibilityOnly(
        "retired braiding-log ingestion is compatibility-only: parsed narration "
        "and separately located R files cannot mint a category child; retain the "
        "archive as proposal evidence and use content-bound exact replay")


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
