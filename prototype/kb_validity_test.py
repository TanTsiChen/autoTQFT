"""Regression tests for append-only KB evidence-validity events."""
import json
import os
import tempfile

import kb_validity as KV


def _write(path, doc):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as fh:
        json.dump(doc, fh, sort_keys=True)


def main():
    with tempfile.TemporaryDirectory() as root:
        kb = os.path.join(root, "kb")
        evidence = os.path.join(root, "evidence", "counterexample.json")
        obj = {
            "rank": 1, "labels": ["1"], "unit": "1",
            "N": [["1", "1", "1", 1]],
        }
        entry = {
            "id": "NOCAT:R1_test",
            "classification": {"type": "no_categorification"},
            "payload": {"object_schema": "umtc-v1", "object": obj},
            "payload_sha256": KV._payload_sha(obj),
        }
        _write(os.path.join(kb, "objects", "NOCAT__R1_test.json"), entry)
        spec = {
            "schema": "spec@v1", "ring": "R1_test", "cat": "counterexample",
            "labels": ["1"], "unit": "1", "N": obj["N"],
            "F": {}, "R": {}, "unrecognised": [],
            "multiplicity_free": True,
        }
        _write(evidence, spec)
        verified = []
        fake_verify = lambda path: verified.append(path)
        event = KV.invalidate_nocat(
            "R1_test", evidence, kb=kb, repo=root,
            verify_counterexample=fake_verify)
        assert event["evidence_validity"] == "INVALIDATED"
        assert event["subject_id"] == entry["id"]
        assert verified == [os.path.realpath(evidence)]
        folded = KV.current_validity(kb=kb, repo=root)
        assert KV.status_for_entry(
            entry, kb=kb, repo=root, folded=folded) == "INVALIDATED"

        # The writer is idempotent and appends no duplicate event.
        repeat = KV.invalidate_nocat(
            "R1_test", evidence, kb=kb, repo=root,
            verify_counterexample=fake_verify)
        assert repeat == event
        assert len(KV.load_events(kb=kb, repo=root)) == 1

        realization_evidence = os.path.join(
            root, "evidence", "realization.json")
        realization_entry = dict(entry)
        realization_entry["id"] = "NOCAT:R1_constructive"
        _write(
            os.path.join(
                kb, "objects", "NOCAT__R1_constructive.json"),
            realization_entry)
        realization = {
            "schema": "fusion-category-realization@v1",
            "ring": "R1_constructive",
            "labels": ["1"],
            "unit": "1",
            "N": obj["N"],
            "multiplicity_free": True,
            "construction": {
                "family": "drinfeld_double_rep",
                "group": "S3",
                "simple_map": {"1": "A"},
            },
        }
        _write(realization_evidence, realization)
        constructive_verified = []

        def fake_constructive(path):
            constructive_verified.append(path)
            return {
                "outcome": "PROVED",
                "profile": "fusion_category@v1",
            }

        constructive = KV.invalidate_nocat(
            "R1_constructive", realization_evidence, kb=kb, repo=root,
            verify_realization=fake_constructive)
        assert constructive["evidence_validity"] == "INVALIDATED"
        assert constructive_verified == [os.path.realpath(realization_evidence)]
        assert len(KV.load_events(kb=kb, repo=root)) == 2

        # Evidence bytes are part of live validity; drift fails closed.
        spec["cat"] = "tampered"
        _write(evidence, spec)
        try:
            KV.load_events(kb=kb, repo=root)
        except ValueError as exc:
            assert "missing or has changed" in str(exc)
        else:
            raise AssertionError("changed validity evidence was accepted")
    print("kb_validity_test: append-only invalidation and evidence binding pass")


if __name__ == "__main__":
    main()
