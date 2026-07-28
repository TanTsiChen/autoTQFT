"""Fail-closed collision controls for the released short-ID spine writer."""

import json
import os
import tempfile

import kb_ingest
import kb_spine


def _write_jsonl(path, rows):
    with open(path, "w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row, sort_keys=True) + "\n")


def _refuses(function, label):
    try:
        function()
    except SystemExit as exc:
        assert "INGEST REFUSED" in str(exc), (label, exc)
        return
    raise AssertionError("short-ID spine collision was accepted: " + label)


def main():
    old_kb = kb_ingest.KB
    old_events = kb_ingest.EVENTS
    try:
        with tempfile.TemporaryDirectory() as root:
            kb = os.path.join(root, "kb")
            spines = os.path.join(kb, "spine")
            objects = os.path.join(kb, "objects")
            os.makedirs(objects)
            kb_ingest.KB = kb
            kb_ingest.EVENTS = os.path.join(kb, "events.jsonl")

            base = {
                "kind": "spine",
                "spine_id": "SP-1111111111111111",
                "level": "F",
                "ring": "R-test",
                "representative": "SOLVED:R-test/F-a",
                "members": ["SOLVED:R-test/F-a"],
                "orbit_size": 1,
                "aut_order": 1,
                "equivalence_ruleset": "equivalence@v1-gauge@1",
            }
            conflicting = dict(base)
            conflicting["representative"] = "SOLVED:R-test/F-b"
            conflicting["members"] = ["SOLVED:R-test/F-b"]

            malformed_id = dict(base)
            malformed_id["spine_id"] = "../outside"
            malformed_id_input = os.path.join(
                root, "malformed-id.jsonl")
            _write_jsonl(malformed_id_input, [malformed_id])
            _refuses(
                lambda: kb_spine.ingest_spines(malformed_id_input),
                "malformed released spine address")
            assert not os.path.exists(kb_ingest.EVENTS)
            assert not os.path.exists(
                os.path.join(root, "outside.json"))

            # Detect all duplicate addresses before creating the first target
            # record or event, even when a distinct row precedes the conflict.
            other = dict(base)
            other["spine_id"] = "SP-2222222222222222"
            other["representative"] = "SOLVED:R-test/F-other"
            other["members"] = ["SOLVED:R-test/F-other"]
            within_batch = os.path.join(root, "within-batch.jsonl")
            _write_jsonl(within_batch, [other, base, conflicting])
            _refuses(
                lambda: kb_spine.ingest_spines(within_batch),
                "within one incoming batch")
            assert not os.path.exists(kb_ingest.EVENTS)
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
                lambda: kb_spine.ingest_spines(malformed_input),
                "duplicate-key existing spine")
            assert open(malformed_path, "rb").read() == malformed
            assert not os.path.exists(kb_ingest.EVENTS)

            initial = os.path.join(root, "initial.jsonl")
            _write_jsonl(initial, [base])
            kb_spine.ingest_spines(initial)
            spine_path = os.path.join(
                spines, base["spine_id"] + ".json")
            original_spine = open(spine_path, "rb").read()
            original_events = open(kb_ingest.EVENTS, "rb").read()

            # The exact same immutable projection remains idempotent even when
            # the run artifact name changes.
            repeat = os.path.join(root, "repeat.jsonl")
            _write_jsonl(repeat, [base])
            kb_spine.ingest_spines(repeat)
            assert open(spine_path, "rb").read() == original_spine
            assert open(kb_ingest.EVENTS, "rb").read() == original_events

            # A planned new spine must not leak when a later existing-file
            # short-ID collision aborts the transaction.
            existing_collision = os.path.join(
                root, "existing-collision.jsonl")
            _write_jsonl(existing_collision, [other, conflicting])
            _refuses(
                lambda: kb_spine.ingest_spines(existing_collision),
                "against an existing spine file")
            assert open(spine_path, "rb").read() == original_spine
            assert open(kb_ingest.EVENTS, "rb").read() == original_events
            assert not os.path.exists(
                os.path.join(spines, other["spine_id"] + ".json"))
    finally:
        kb_ingest.KB = old_kb
        kb_ingest.EVENTS = old_events

    print(
        "kb_spine_test: short-ID within-batch and existing-state "
        "collisions fail closed before writes")


if __name__ == "__main__":
    main()
