"""Compatibility-only short-spine mechanics for isolated test fixtures.

The public entry point is deliberately fail-closed: ``spine@v1`` short
addresses cannot supply the local-validity, full-identity, current-scope, or
atomic-writer evidence required for a released KB mutation.  The retained
legacy implementation is reachable only through an explicitly injected OS
temporary fixture and exists for collision and migration regression tests.
"""
import json
import os
import re
import sys
import tempfile

import jsonschema

import canonical_identity as CI
import db_schema
import kb_identity_v2 as K2
import kb_ingest
import kb_validity

JOINT_GAUGE_RULESET = "equivalence@v1-joint-fr-gauge@2"
SPINE_ID = re.compile(r"^SP-[0-9a-f]{16}$")
_SOLVED_ENTRY_ID = re.compile(
    r"^SOLVED:(.+)/([1-9][0-9]*)(?:/R([1-9][0-9]*))?$")
_SPINE_STATION_FIELDS = {"minted_by", "relations", "residual_gauge"}
_F_MEMBER_TYPES = frozenset(
    {"pentagon_PROVED"} | db_schema.CURRENT_BRAIDED_TERMINAL_VERDICTS)
_R_MEMBER_TYPES = db_schema.CURRENT_BRAIDED_TERMINAL_VERDICTS
_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.realpath(os.path.dirname(_HERE))
_CANONICAL_KB = os.path.realpath(os.path.join(_REPO, "kb"))


class SpineWriterCompatibilityOnly(ValueError):
    """Legacy short-spine mutation is not a released product writer."""


def _compatibility_fixture_root(fixture_kb):
    """Return one explicitly injected, OS-temporary fixture KB.

    The legacy mutation implementation remains useful for collision and
    migration regression tests, but it must be mechanically incapable of
    selecting either the repository KB or a configured KB by default.  A
    keyword-only caller supplies an existing directory below the resolved
    system temporary directory; symlinks back into a real KB fail this check.
    """
    if not isinstance(fixture_kb, str) or not fixture_kb:
        raise SpineWriterCompatibilityOnly(
            "compatibility mutation requires an explicit temporary fixture_kb")
    if not os.path.isabs(fixture_kb):
        raise SpineWriterCompatibilityOnly(
            "compatibility fixture_kb must be an absolute path")
    kb = os.path.realpath(fixture_kb)
    temporary_root = os.path.realpath(tempfile.gettempdir())
    configured_roots = {
        _CANONICAL_KB,
        os.path.realpath(kb_ingest.KB),
        os.path.realpath(kb_validity.KB),
    }
    try:
        inside_temporary_root = (
            os.path.commonpath([temporary_root, kb]) == temporary_root)
    except ValueError:
        inside_temporary_root = False

    def overlaps(left, right):
        try:
            common = os.path.commonpath([left, right])
        except ValueError:
            return False
        return common in {left, right}

    configured_overlap = any(
        overlaps(kb, configured) for configured in configured_roots)
    if (kb == temporary_root or not inside_temporary_root or
            overlaps(kb, _REPO) or configured_overlap or
            not os.path.isdir(kb)):
        raise SpineWriterCompatibilityOnly(
            "compatibility mutation target is not an isolated temporary KB")
    return kb


def _fixture_path(kb, *parts):
    """Resolve a fixture child and reject symlink or component escape."""
    path = os.path.realpath(os.path.join(kb, *parts))
    try:
        inside = os.path.commonpath([kb, path]) == kb
    except ValueError:
        inside = False
    if not inside or path == kb:
        raise SpineWriterCompatibilityOnly(
            "compatibility fixture path escapes the temporary KB")
    return path


def _fixture_next_seq(events_path):
    if not os.path.exists(events_path):
        return 1
    sequence = 0
    for line in open(events_path, encoding="utf-8"):
        if line.strip():
            sequence = _loads_json_no_duplicates(line)["seq"]
    return sequence + 1


def _save_fixture_entry(kb, filename, entry):
    if (not isinstance(filename, str) or
            filename != os.path.basename(filename)):
        raise SpineWriterCompatibilityOnly(
            "compatibility fixture entry filename escapes its namespace")
    if (entry.get("classification", {}).get("type") ==
            "no_categorification" and
            entry.get("window", {}).get("ruleset") == kb_ingest.RULESET):
        db_schema.validate_nocat_grade(
            entry.get("grades", {}).get("no_categorification"))
    jsonschema.validate(
        entry,
        kb_ingest.KB_SCHEMA_V2
        if entry.get("schema") == "kb-entry@v2"
        else kb_ingest.KB_SCHEMA)
    with open(
            _fixture_path(kb, "objects", filename), "w",
            encoding="utf-8") as fh:
        json.dump(entry, fh, indent=1, sort_keys=True)


def _loads_json_no_duplicates(text):
    def object_pairs(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("duplicate JSON key in spine input")
            result[key] = value
        return result

    return json.loads(text, object_pairs_hook=object_pairs)


def _load_json_no_duplicates(path):
    with open(path, encoding="utf-8") as fh:
        return _loads_json_no_duplicates(fh.read())


def _spine_identity_projection(doc):
    """All persisted fields except explicitly mutable station evidence.

    The released v1 address is still truncated and does not retain its full
    canonical preimage.  Equality of this projection therefore does not close
    ADR 0023, but inequality is enough to detect and refuse a possible short-ID
    collision before any canonical write.
    """
    if (not isinstance(doc, dict) or
            doc.get("schema") != "spine@v1" or
            not isinstance(doc.get("spine_id"), str)):
        raise ValueError("existing spine document has invalid identity shape")
    return {
        key: value for key, value in doc.items()
        if key not in _SPINE_STATION_FIELDS
    }


def _load_entry_map(kb, objdir):
    """Load the exact object namespace and reject ambiguous legacy state."""
    entries = {}
    for filename in sorted(os.listdir(objdir)):
        if not filename.endswith(".json"):
            continue
        entry = _load_json_no_duplicates(
            _fixture_path(kb, "objects", filename))
        schema = entry.get("schema")
        if schema == "kb-entry@v2":
            jsonschema.validate(entry, kb_ingest.KB_SCHEMA_V2)
            kb_ingest._validate_v2_payload_digest(entry)
        elif schema == "kb-entry@v1":
            jsonschema.validate(entry, kb_ingest.KB_SCHEMA)
        else:
            raise ValueError("object namespace contains an unknown KB schema")
        entry_id = entry.get("id")
        if entry_id in entries:
            raise ValueError("object namespace contains a duplicate entry id")
        entries[entry_id] = (filename, entry)
    return entries


def _entry_object(entry):
    return entry["payload"]["object"]


def _validate_spine_member_admission(
        entry_id, level, entries, folded_validity, kb):
    resolved = entries.get(entry_id)
    if resolved is None:
        raise ValueError("spine member does not resolve in the exact object set")
    filename, entry = resolved
    if entry.get("schema") != "kb-entry@v2":
        raise ValueError(
            "legacy kb-entry@v1 cannot enter the content-bound spine path")
    match = _SOLVED_ENTRY_ID.fullmatch(entry_id)
    if match is None:
        raise ValueError("current spine member is not a SOLVED v2 address")
    expected_filename = "SOLVED__%s__%s%s.json" % (
        match.group(1), match.group(2),
        "__R%s" % match.group(3) if match.group(3) else "")
    if filename != expected_filename:
        raise ValueError("spine member filename does not bind its entry id")
    evidence_state = kb_validity.status_for_entry(
        entry, kb=kb, repo=os.path.dirname(kb),
        folded=folded_validity)
    if evidence_state != "VALID":
        raise ValueError(
            "spine member lacks an explicit VALID evidence event")
    allowed = _F_MEMBER_TYPES if level == "F" else _R_MEMBER_TYPES
    classification = entry.get("classification") or {}
    type_tag = classification.get("type")
    expected_profile = (
        "fusion_cat@v1" if type_tag == "pentagon_PROVED" else
        "modular@v1" if type_tag == "MTC_pseudounitary" else
        "braided@v1")
    if (type_tag not in allowed or
            classification.get("profile") != expected_profile):
        raise ValueError(
            "spine member has no registered positive category routing")
    return entry


def _validate_spine_member(
        entry_id, level, entries, folded_validity, kb, based_ring_identity):
    entry = _validate_spine_member_admission(
        entry_id, level, entries, folded_validity, kb)
    obj = _entry_object(entry)
    expected_based_ring = K2.mint_based_ring_identity(
        obj["labels"], obj["unit"], obj["N"])
    if not CI.compare_identity_for_write(
            expected_based_ring, based_ring_identity):
        raise ValueError("spine member belongs to a different based ring")
    return entry


def _validate_spine_row(row, rows_by_id, entries, folded_validity, kb):
    level = row.get("level")
    if level == "NOCAT":
        raise ValueError(
            "NOCAT spine requires content-bound independent replay and remint")
    if level not in {"F", "R"}:
        raise ValueError("unknown spine level")
    members = row.get("members")
    if (not isinstance(members, list) or not members or
            members != sorted(set(members)) or
            any(not isinstance(member, str) or not member for member in members) or
            row.get("representative") not in members or
            isinstance(row.get("orbit_size"), bool) or
            not isinstance(row.get("orbit_size"), int) or
            row["orbit_size"] <= 0):
        raise ValueError("spine row has invalid membership evidence")
    identity = row.get("canonical_identity")
    K2.validate_spine_identity(identity, expected_level=level)
    based_ring_identity = identity["payload"]["based_ring_identity"]
    resolved_members = {
        member: _validate_spine_member(
            member, level, entries, folded_validity, kb,
            based_ring_identity)
        for member in members
    }
    if level == "R":
        if row.get("equivalence_ruleset") != JOINT_GAUGE_RULESET:
            raise ValueError(
                "R-spine lacks the corrected joint F/R gauge ruleset")
        parent_short_id = row.get("parent_spine")
        parent_row = rows_by_id.get(parent_short_id)
        if parent_row is None or parent_row.get("level") != "F":
            raise ValueError("R spine lacks its exact same-batch F parent")
        expected_parent = K2.expected_f_parent_identity(identity)
        parent_identity = parent_row.get("canonical_identity")
        K2.validate_spine_identity(parent_identity, expected_level="F")
        if (row.get("parent_spine_identity_id") != expected_parent["id"] or
                not CI.compare_identity_for_write(
                    expected_parent, parent_identity)):
            raise ValueError("R spine parent is not its exact F projection")
        parent_members = set(parent_row.get("members") or [])
        for entry in resolved_members.values():
            if (entry.get("parent_id") not in parent_members or
                    entry.get("parent_payload_sha256") !=
                    entries[entry["parent_id"]][1].get("payload_sha256")):
                raise ValueError(
                    "R spine member lacks an exact admitted F-parent binding")
    return resolved_members


def ingest_spines(_records_path):
    raise SpineWriterCompatibilityOnly(
        "spine@v1 short-address ingestion is compatibility-only: routing and "
        "identity-shape checks do not provide local-validity, admission, full "
        "identity persistence, current-scope or atomic product authority")


def _ingest_spines_compatibility_debug(records_path, *, fixture_kb=None):
    """Exercise legacy mechanics only in an explicitly injected temp KB."""
    kb = _compatibility_fixture_root(fixture_kb)
    spdir = _fixture_path(kb, "spine")
    objdir = _fixture_path(kb, "objects")
    events_path = _fixture_path(kb, "events.jsonl")
    run = kb_ingest._run_pin(records_path, "spine_mint.jl records (ADR 0016 D5/D7)")
    rows = [
        _loads_json_no_duplicates(line)
        for line in open(records_path, encoding="utf-8")
        if line.strip()
    ]
    raw = [r for r in rows if r.get("kind") == "spine"]
    errors = [r for r in rows if r.get("kind") == "spine_error"]
    byid = {}
    for r in raw:                                          # identical re-emissions (error-rerun
        spine_id = r.get("spine_id")
        if not isinstance(spine_id, str) or not SPINE_ID.fullmatch(spine_id):
            raise SystemExit(
                "INGEST REFUSED: malformed released spine id")
        prev = byid.setdefault(spine_id, r)                 # overlap) collapse; DIFFERING content
        if prev != r:                                      # under one id is a D5 violation
            raise SystemExit("INGEST REFUSED: spine id %s minted with differing content"
                             % spine_id)
    spines = list(byid.values())
    try:
        entries = _load_entry_map(kb, objdir)
        folded_validity = kb_validity.current_validity(
            kb=kb, repo=os.path.dirname(kb))
        # Validate the complete incoming graph before planning the first
        # object, spine or event write.  In particular, a same-batch R row
        # cannot invent an F parent, and a producer cannot disguise a
        # negative/nonterminal object behind an F/R filename or level.
        full_identity_addresses = {}
        member_owners = {}
        for row in spines:
            resolved = _validate_spine_row(
                row, byid, entries, folded_validity, kb)
            full_id = row["canonical_identity"]["id"]
            previous_short = full_identity_addresses.setdefault(
                full_id, row["spine_id"])
            if previous_short != row["spine_id"]:
                raise ValueError(
                    "one full spine identity has multiple legacy addresses")
            for member in resolved:
                key = (row["level"], member)
                previous_owner = member_owners.setdefault(
                    key, row["spine_id"])
                if previous_owner != row["spine_id"]:
                    raise ValueError(
                        "one entry is assigned to multiple same-level spines")
    except (KeyError, TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise SystemExit("INGEST REFUSED: %s" % exc) from exc
    entry_files = {entry_id: filename
                   for entry_id, (filename, _entry) in entries.items()}
    plan_spines, plan_entries, changed = {}, {}, []
    for r in spines:
        if r.get("level") == "NOCAT":
            # Historical compact grades and their producer replay booleans do
            # not supply consumer-side certificate-content replay.  Refuse a
            # precomputed record as well as the Julia minter path; otherwise a
            # caller could bypass the scientific gate by writing JSONL.
            raise SystemExit(
                "INGEST REFUSED: NOCAT spine requires content-bound "
                "independent replay and successor-profile remint")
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
        old = _fixture_path(kb, "spine", fn)
        if os.path.exists(old):
            try:
                prev = _load_json_no_duplicates(old)
                previous_identity = _spine_identity_projection(prev)
                incoming_identity = _spine_identity_projection(doc)
            except ValueError as exc:
                raise SystemExit(
                    "INGEST REFUSED: existing spine %s is malformed: %s" %
                    (r["spine_id"], exc))
            if previous_identity != incoming_identity:
                raise SystemExit(
                    "INGEST REFUSED: existing spine short id %s has "
                    "different immutable content" % r["spine_id"])
            # STATION fields survive a re-mint: the spine id is content-derived, so an
            # identity-projection match preserves edges/residuals computed for that orbit.
            # A short ID alone is never treated as equality.  (The bug this also avoids:
            # a re-ingest of mint records clobbered every relations[] and residual_gauge
            # written by the edges station.)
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
            e = plan_entries.get(fn_e) or _load_json_no_duplicates(
                _fixture_path(kb, "objects", fn_e))
            if e.get("schema") != "kb-entry@v2" or e.get("spine_id") == r["spine_id"]:
                continue
            e["spine_id"] = r["spine_id"]
            e.setdefault("history", []).append({"seq": None, "changed": ["spine_id"], "run": run})
            plan_entries[fn_e] = e
    if not plan_spines and not plan_entries:
        print("kb_spine: nothing new (idempotent, no event)")
        return
    seq = _fixture_next_seq(events_path)
    os.makedirs(spdir, exist_ok=True)
    with open(events_path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"seq": seq, "op": "spine-mint.intent", "run": run,
                             "n_spines": len(plan_spines)}, sort_keys=True) + "\n")
    for fn, doc in plan_spines.items():
        with open(
                _fixture_path(kb, "spine", fn), "w",
                encoding="utf-8") as fh:
            json.dump(doc, fh, indent=1, sort_keys=True)
    for fn, e in plan_entries.items():
        for h in e.get("history", []):
            if h.get("seq") is None:
                h["seq"] = seq
        _save_fixture_entry(kb, fn, e)
    with open(events_path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"seq": seq, "op": "spine-mint", "run": run,
                             "n_spines": len(plan_spines), "n_entries_stamped": len(plan_entries),
                             "n_mint_errors": len(errors),
                             "error_rings": sorted(r["ring"] for r in errors)}, sort_keys=True) + "\n")
    print("kb_spine: %d spine files, %d entries stamped, %d mint errors (event seq %d)"
          % (len(plan_spines), len(plan_entries), len(errors), seq))


def ingest_edges(_records_path):
    raise SpineWriterCompatibilityOnly(
        "spine@v1 edge mutation is compatibility-only; normalized immutable "
        "receipt-bound edges must be assembled by the guarded writer")


def _ingest_edges_compatibility_debug(records_path, *, fixture_kb=None):
    """Apply spine_edges.jl rows to the spine canon: residual_gauge on F-spines, D4 relation
    edges on R-spines (deduped; reverse_absent targets recorded with other_present=false --
    catalogue-coverage information).  Idempotent, intent-first event."""
    kb = _compatibility_fixture_root(fixture_kb)
    spdir = _fixture_path(kb, "spine")
    objdir = _fixture_path(kb, "objects")
    events_path = _fixture_path(kb, "events.jsonl")
    run = kb_ingest._run_pin(records_path, "spine_edges.jl records (ADR 0016 D4 + residual gauge)")
    rows = [
        _loads_json_no_duplicates(line)
        for line in open(records_path, encoding="utf-8")
        if line.strip()
    ]
    try:
        entries = _load_entry_map(kb, objdir)
        folded_validity = kb_validity.current_validity(
            kb=kb, repo=os.path.dirname(kb))
    except (KeyError, TypeError, ValueError,
            jsonschema.ValidationError) as exc:
        raise SystemExit("EDGE INGEST REFUSED: %s" % exc) from exc
    plan = {}
    def load(sid):
        if not isinstance(sid, str) or not SPINE_ID.fullmatch(sid):
            raise SystemExit(
                "EDGE INGEST REFUSED: malformed released spine id")
        fn = sid + ".json"
        if fn not in plan:
            p = _fixture_path(kb, "spine", fn)
            if not os.path.exists(p):
                return None
            try:
                spine = _load_json_no_duplicates(p)
                if (spine.get("schema") != "spine@v1" or
                        spine.get("spine_id") != sid):
                    raise ValueError(
                        "edge target has invalid spine identity shape")
                level = spine.get("level")
                if level == "NOCAT":
                    raise ValueError(
                        "historical NOCAT spine has no content-replayed authority")
                members = spine.get("members")
                if (level not in {"F", "R"} or
                        not isinstance(members, list) or not members or
                        members != sorted(set(members))):
                    raise ValueError(
                        "edge target has invalid spine membership shape")
                for entry_id in members:
                    _validate_spine_member_admission(
                        entry_id, level, entries, folded_validity, kb)
            except (KeyError, TypeError, ValueError,
                    jsonschema.ValidationError) as exc:
                raise SystemExit("EDGE INGEST REFUSED: %s" % exc) from exc
            plan[fn] = spine
        return plan[fn]
    changed = set()
    for r in rows:
        if r.get("kind") == "spine_residual":
            s = load(r["spine_id"])
            if s is not None and s.get("residual_gauge") != r["residual_gauge"]:
                s["residual_gauge"] = r["residual_gauge"]
                changed.add(r["spine_id"])
        elif r.get("kind") == "spine_edge":
            other = r.get("other")
            if not isinstance(other, str) or not SPINE_ID.fullmatch(other):
                raise SystemExit(
                    "EDGE INGEST REFUSED: malformed related spine id")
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
    seq = _fixture_next_seq(events_path)
    with open(events_path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"seq": seq, "op": "spine-edges.intent", "run": run,
                             "n_changed": len(changed)}, sort_keys=True) + "\n")
    for fn, doc in plan.items():
        if fn.replace(".json", "") in changed:
            doc["relations"] = sorted(doc.get("relations", []), key=lambda e: (e["kind"], e["other"]))
            with open(
                    _fixture_path(kb, "spine", fn), "w",
                    encoding="utf-8") as fh:
                json.dump(doc, fh, indent=1, sort_keys=True)
    with open(events_path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"seq": seq, "op": "spine-edges", "run": run,
                             "n_changed": len(changed)}, sort_keys=True) + "\n")
    print("kb_spine edges: %d spine files updated (event seq %d)" % (len(changed), seq))


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "edges":
        ingest_edges(sys.argv[2])
    else:
        ingest_spines(sys.argv[1])
