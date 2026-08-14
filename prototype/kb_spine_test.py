"""Fail-closed identity, member-admission and collision controls."""

import copy
import hashlib
import json
import os
import tempfile

import kb_identity_v2 as K2
import kb_ingest
import kb_spine
import kb_validity


_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)


def _write_jsonl(path, rows):
    with open(path, "w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row, sort_keys=True) + "\n")


def _refuses(function, label, contains=None):
    try:
        function()
    except SystemExit as exc:
        assert "INGEST REFUSED" in str(exc), (label, exc)
        if contains is not None:
            assert contains in str(exc), (label, exc)
        return
    raise AssertionError("unsafe compatibility mutation was accepted: " + label)


def _compatibility_only(function, label):
    try:
        function()
    except kb_spine.SpineWriterCompatibilityOnly:
        return
    raise AssertionError("compatibility writer target was accepted: " + label)


def _tree_digest(root):
    digest = hashlib.sha256()
    for directory, subdirs, filenames in os.walk(root):
        subdirs.sort()
        for filename in sorted(filenames):
            path = os.path.join(directory, filename)
            relative = os.path.relpath(path, root).replace(os.sep, "/")
            digest.update(relative.encode("utf-8") + b"\0")
            with open(path, "rb") as fh:
                for block in iter(lambda: fh.read(1024 * 1024), b""):
                    digest.update(block)
    return digest.hexdigest()


def _admit_fixture_entry(root, kb, entry):
    evidence_dir = os.path.join(root, "evidence")
    os.makedirs(evidence_dir, exist_ok=True)
    evidence_name = hashlib.sha256(
        entry["id"].encode("utf-8")).hexdigest() + ".json"
    evidence_path = os.path.join(evidence_dir, evidence_name)
    evidence_raw = json.dumps(
        {"fixture_subject": entry["id"]},
        sort_keys=True, separators=(",", ":")).encode("utf-8")
    with open(evidence_path, "wb") as fh:
        fh.write(evidence_raw)
    events_path = os.path.join(kb, kb_validity.EVENTS_NAME)
    if os.path.exists(events_path):
        with open(events_path, encoding="utf-8") as fh:
            seq = sum(1 for line in fh if line.strip()) + 1
    else:
        seq = 1
    event = {
        "schema": kb_validity.SCHEMA,
        "seq": seq,
        "subject_id": entry["id"],
        "subject_payload_sha256": entry["payload_sha256"],
        "evidence_validity": "VALID",
        "reason_code": "isolated_test_fixture_exact_replay",
        "evidence": [{
            "path": os.path.relpath(
                evidence_path, root).replace(os.sep, "/"),
            "sha256": hashlib.sha256(evidence_raw).hexdigest(),
            "profile": "fixture_exact_replay@v1",
            "outcome": "PROVED",
        }],
    }
    event["event_id"] = kb_validity._event_id(event)
    kb_validity._validate_event(event, expected_seq=seq, repo=root)
    with open(events_path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(event, sort_keys=True) + "\n")


def _source_parent(ring):
    path = os.path.join(
        _REPO, "kb", "objects", "SOLVED__%s__1.json" % ring)
    entry = json.load(open(path))
    entry["spine_id"] = None
    entry.pop("history", None)
    return entry


def _f_row(entry, spine_id):
    obj = entry["payload"]["object"]
    return {
        "kind": "spine",
        "spine_id": spine_id,
        "level": "F",
        "ring": entry["id"].split(":", 1)[1].split("/", 1)[0],
        "representative": entry["id"],
        "members": [entry["id"]],
        "orbit_size": 1,
        "aut_order": 1,
        "canonical_identity": K2.mint_spine_identity(
            "F", obj["labels"], obj["unit"], obj["N"],
            canonical_f_orbit_signature="[]"),
    }


def main():
    with tempfile.TemporaryDirectory() as root:
        kb = os.path.join(root, "kb")
        spines = os.path.join(kb, "spine")
        objects = os.path.join(kb, "objects")
        events = os.path.join(kb, "events.jsonl")
        os.makedirs(objects)

        parent_a = _source_parent("R1_001")
        parent_b = _source_parent("R2_001")
        parent_c = _source_parent("R3_003")
        for filename, entry in (
                ("SOLVED__R1_001__1.json", parent_a),
                ("SOLVED__R2_001__1.json", parent_b),
                ("SOLVED__R3_003__1.json", parent_c)):
            with open(
                    os.path.join(objects, filename), "w",
                    encoding="utf-8") as handle:
                json.dump(entry, handle, indent=1, sort_keys=True)

        base = _f_row(parent_a, "SP-1111111111111111")
        other = _f_row(parent_b, "SP-2222222222222222")
        conflicting = _f_row(parent_c, base["spine_id"])
        public_input = os.path.join(root, "public.jsonl")
        _write_jsonl(public_input, [base])

        # Public entrypoints and compatibility helpers without an explicitly
        # injected fixture never select any configured KB.
        _compatibility_only(
            lambda: kb_spine.ingest_spines(public_input), "public spine writer")
        _compatibility_only(
            lambda: kb_spine._ingest_spines_compatibility_debug(public_input),
            "implicit compatibility spine target")
        _compatibility_only(
            lambda: kb_spine._ingest_edges_compatibility_debug(public_input),
            "implicit compatibility edge target")

        # An explicit repository/configured target is rejected before input
        # loading.  Hash the complete canonical tree around both debug helpers
        # to make the zero-write property adversarially observable.
        real_kb = os.path.join(_REPO, "kb")
        real_before = _tree_digest(real_kb)
        _compatibility_only(
            lambda: kb_spine._ingest_spines_compatibility_debug(
                public_input, fixture_kb=real_kb),
            "repository KB spine target")
        real_edges = os.path.join(root, "real-edges.jsonl")
        _write_jsonl(real_edges, [{
            "kind": "spine_residual",
            "spine_id": base["spine_id"],
            "residual_gauge": {"fixture": True},
        }])
        _compatibility_only(
            lambda: kb_spine._ingest_edges_compatibility_debug(
                real_edges, fixture_kb=real_kb),
            "repository KB edge target")
        assert _tree_digest(real_kb) == real_before

        # Canonical-shaped persistence requires an explicit VALID event;
        # absence is NOT_ESTABLISHED and must fail before any mutation event.
        _refuses(
            lambda: kb_spine._ingest_spines_compatibility_debug(
                public_input, fixture_kb=kb),
            "NOT_ESTABLISHED positive member")
        assert not os.path.exists(events)
        assert not os.path.exists(spines)

        for entry in (parent_a, parent_b, parent_c):
            _admit_fixture_entry(root, kb, entry)

        nocat = dict(base)
        nocat.update({
            "spine_id": base["spine_id"],
            "level": "NOCAT",
            "representative": "NOCAT:R-test",
            "members": ["NOCAT:R-test"],
            "equivalence_ruleset": "autotqft-rules@0.2",
        })
        nocat_input = os.path.join(root, "nocat.jsonl")
        _write_jsonl(nocat_input, [nocat])
        _refuses(
            lambda: kb_spine._ingest_spines_compatibility_debug(
                nocat_input, fixture_kb=kb),
            "historical compact NOCAT spine",
            "content-bound independent replay and remint")
        assert not os.path.exists(events)
        assert not os.path.exists(spines) or not os.listdir(spines)

        malformed_id = dict(base)
        malformed_id["spine_id"] = "../outside"
        malformed_id_input = os.path.join(root, "malformed-id.jsonl")
        _write_jsonl(malformed_id_input, [malformed_id])
        _refuses(
            lambda: kb_spine._ingest_spines_compatibility_debug(
                malformed_id_input, fixture_kb=kb),
            "malformed released spine address")
        assert not os.path.exists(events)
        assert not os.path.exists(os.path.join(root, "outside.json"))

        # A filename/level cannot disguise a negative or nonterminal
        # classification as a positive category member, even with an explicit
        # fixture validity event.
        negative_entry = copy.deepcopy(parent_a)
        negative_entry["id"] = "SOLVED:R1_negative/1"
        negative_entry["classification"] = {
            "type": "no_categorification",
            "profile": "fusion_cat@v1",
        }
        with open(
                os.path.join(objects, "SOLVED__R1_negative__1.json"), "w",
                encoding="utf-8") as handle:
            json.dump(negative_entry, handle, indent=1, sort_keys=True)
        _admit_fixture_entry(root, kb, negative_entry)
        negative_row = _f_row(negative_entry, base["spine_id"])
        negative_input = os.path.join(root, "negative-disguise.jsonl")
        _write_jsonl(negative_input, [negative_row])
        _refuses(
            lambda: kb_spine._ingest_spines_compatibility_debug(
                negative_input, fixture_kb=kb),
            "negative classification disguised as an F member",
            "no registered positive category routing")

        nonterminal_entry = copy.deepcopy(parent_a)
        nonterminal_entry["id"] = "SOLVED:R1_nonterminal/1"
        nonterminal_entry["classification"] = {
            "type": "INPUT_INCOMPLETE",
            "profile": "fusion_cat@v1",
        }
        with open(
                os.path.join(objects, "SOLVED__R1_nonterminal__1.json"), "w",
                encoding="utf-8") as handle:
            json.dump(nonterminal_entry, handle, indent=1, sort_keys=True)
        _admit_fixture_entry(root, kb, nonterminal_entry)
        nonterminal_row = _f_row(
            nonterminal_entry, base["spine_id"])
        nonterminal_input = os.path.join(root, "nonterminal.jsonl")
        _write_jsonl(nonterminal_input, [nonterminal_row])
        _refuses(
            lambda: kb_spine._ingest_spines_compatibility_debug(
                nonterminal_input, fixture_kb=kb),
            "nonterminal classification disguised as an F member",
            "no registered positive category routing")

        unresolved = copy.deepcopy(base)
        unresolved["spine_id"] = base["spine_id"]
        unresolved["representative"] = "SOLVED:missing/1"
        unresolved["members"] = ["SOLVED:missing/1"]
        unresolved_input = os.path.join(root, "unresolved-member.jsonl")
        _write_jsonl(unresolved_input, [unresolved])
        _refuses(
            lambda: kb_spine._ingest_spines_compatibility_debug(
                unresolved_input, fixture_kb=kb),
            "unresolved spine member",
            "does not resolve in the exact object set")
        assert not os.path.exists(events)

        # Detect all duplicate addresses before creating the first target
        # record or event, even when a distinct row precedes the conflict.
        within_batch = os.path.join(root, "within-batch.jsonl")
        _write_jsonl(within_batch, [other, base, conflicting])
        _refuses(
            lambda: kb_spine._ingest_spines_compatibility_debug(
                within_batch, fixture_kb=kb),
            "within one incoming batch")
        assert not os.path.exists(events)
        assert not os.path.exists(spines) or not os.listdir(spines)

        malformed_row = dict(other)
        malformed_row["spine_id"] = "SP-3333333333333333"
        malformed_path = os.path.join(
            spines, malformed_row["spine_id"] + ".json")
        os.makedirs(spines, exist_ok=True)
        malformed = (
            b'{"schema":"spine@v1",'
            b'"spine_id":"SP-3333333333333333",'
            b'"spine_id":"SP-3333333333333333"}')
        with open(malformed_path, "wb") as fh:
            fh.write(malformed)
        malformed_input = os.path.join(root, "malformed-existing.jsonl")
        _write_jsonl(malformed_input, [malformed_row])
        _refuses(
            lambda: kb_spine._ingest_spines_compatibility_debug(
                malformed_input, fixture_kb=kb),
            "duplicate-key existing spine")
        assert open(malformed_path, "rb").read() == malformed
        assert not os.path.exists(events)

        # Explicit temporary-fixture injection retains the compatibility
        # mechanics, including entry stamping and event generation.
        initial = os.path.join(root, "initial.jsonl")
        _write_jsonl(initial, [base])
        kb_spine._ingest_spines_compatibility_debug(
            initial, fixture_kb=kb)
        spine_path = os.path.join(spines, base["spine_id"] + ".json")
        assert os.path.isfile(spine_path)
        stamped_parent = json.load(open(os.path.join(
            objects, "SOLVED__R1_001__1.json"), encoding="utf-8"))
        assert stamped_parent["spine_id"] == base["spine_id"]

        # The edge compatibility helper also remains available only against
        # the explicit temporary fixture.
        edge_input = os.path.join(root, "fixture-edge.jsonl")
        residual = {"fixture_orbit": [base["spine_id"]]}
        _write_jsonl(edge_input, [{
            "kind": "spine_residual",
            "spine_id": base["spine_id"],
            "residual_gauge": residual,
        }])
        kb_spine._ingest_edges_compatibility_debug(
            edge_input, fixture_kb=kb)
        assert json.load(open(spine_path, encoding="utf-8"))[
            "residual_gauge"] == residual

        # Edge mutation is canonical-shaped persistence too: removing the
        # explicit validity registry makes the same member NOT_ESTABLISHED and
        # must block the station update without changing any target bytes.
        validity_path = os.path.join(kb, kb_validity.EVENTS_NAME)
        validity_raw = open(validity_path, "rb").read()
        os.remove(validity_path)
        unadmitted_edge = os.path.join(root, "unadmitted-edge.jsonl")
        _write_jsonl(unadmitted_edge, [{
            "kind": "spine_residual",
            "spine_id": base["spine_id"],
            "residual_gauge": {"unadmitted": True},
        }])
        spine_before = open(spine_path, "rb").read()
        events_before = open(events, "rb").read()
        _refuses(
            lambda: kb_spine._ingest_edges_compatibility_debug(
                unadmitted_edge, fixture_kb=kb),
            "NOT_ESTABLISHED edge target")
        assert open(spine_path, "rb").read() == spine_before
        assert open(events, "rb").read() == events_before
        with open(validity_path, "wb") as fh:
            fh.write(validity_raw)

        # A malicious edge ID that previously resolved through
        # spine/../objects is rejected before any event, object or spine write.
        traversal_input = os.path.join(root, "edge-traversal.jsonl")
        traversal_sid = "../objects/SOLVED__R1_001__1"
        _write_jsonl(traversal_input, [{
            "kind": "spine_residual",
            "spine_id": traversal_sid,
            "residual_gauge": {"overwrite": True},
        }])
        object_path = os.path.join(objects, "SOLVED__R1_001__1.json")
        object_before = open(object_path, "rb").read()
        spine_before = open(spine_path, "rb").read()
        events_before = open(events, "rb").read()
        _refuses(
            lambda: kb_spine._ingest_edges_compatibility_debug(
                traversal_input, fixture_kb=kb),
            "edge spine/../objects traversal")
        assert open(object_path, "rb").read() == object_before
        assert open(spine_path, "rb").read() == spine_before
        assert open(events, "rb").read() == events_before

        original_spine = open(spine_path, "rb").read()
        original_events = open(events, "rb").read()

        # The exact same immutable projection remains idempotent even when
        # the run artifact name changes; station fields survive re-mint.
        repeat = os.path.join(root, "repeat.jsonl")
        _write_jsonl(repeat, [base])
        kb_spine._ingest_spines_compatibility_debug(
            repeat, fixture_kb=kb)
        assert open(spine_path, "rb").read() == original_spine
        assert open(events, "rb").read() == original_events

        # A planned new spine must not leak when a later existing-file
        # short-ID collision aborts the transaction.
        existing_collision = os.path.join(root, "existing-collision.jsonl")
        _write_jsonl(existing_collision, [other, conflicting])
        _refuses(
            lambda: kb_spine._ingest_spines_compatibility_debug(
                existing_collision, fixture_kb=kb),
            "against an existing spine file")
        assert open(spine_path, "rb").read() == original_spine
        assert open(events, "rb").read() == original_events
        assert not os.path.exists(
            os.path.join(spines, other["spine_id"] + ".json"))

    print(
        "kb_spine_test: real-KB writes and traversal fail closed; short-ID "
        "collisions fail closed before writes; explicit VALID temporary "
        "fixture mechanics PASS")


if __name__ == "__main__":
    main()
