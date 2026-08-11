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
        assert KV.status_for_entry(
            entry, kb=kb, repo=root) == "NOT_ESTABLISHED"
        assert KV.historical_nocat_disposition(
            entry, kb=kb, repo=root) == "UNDER_REVIEW"
        unadmitted_positive = dict(entry)
        unadmitted_positive["id"] = "SOLVED:R1_test/1"
        unadmitted_positive["classification"] = {
            "type": "pentagon_PROVED"}
        assert KV.status_for_entry(
            unadmitted_positive, kb=kb, repo=root) == "NOT_ESTABLISHED"
        try:
            KV.historical_nocat_disposition(
                unadmitted_positive, kb=kb, repo=root)
        except ValueError:
            pass
        else:
            raise AssertionError(
                "NOCAT recertification disposition generalized to a category")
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

        exact_evidence = os.path.join(
            root, "evidence", "exact_counterexample.json")
        exact_entry = dict(entry)
        exact_entry["id"] = "NOCAT:R1_exact"
        _write(
            os.path.join(kb, "objects", "NOCAT__R1_exact.json"),
            exact_entry)
        exact_spec = dict(spec)
        exact_spec.update({
            "schema": "spec@v3",
            "indexing": "scalar@v1",
            "ring": "R1_exact",
            "cat": "exact-counterexample",
        })
        _write(exact_evidence, exact_spec)
        exact_verified = []
        exact = KV.invalidate_nocat(
            "R1_exact", exact_evidence, kb=kb, repo=root,
            verify_counterexample=lambda path: exact_verified.append(path))
        assert exact["evidence_validity"] == "INVALIDATED"
        assert exact_verified == [os.path.realpath(exact_evidence)]
        assert len(KV.load_events(kb=kb, repo=root)) == 3

        # Evidence bytes are part of live validity; drift fails closed.
        spec["cat"] = "tampered"
        _write(evidence, spec)
        try:
            KV.load_events(kb=kb, repo=root)
        except ValueError as exc:
            assert "missing or has changed" in str(exc)
        else:
            raise AssertionError("changed validity evidence was accepted")

    # The historical EV-<24 hex> format is still released.  Until ADR 0023
    # migrates it, both writer and consumer must at least reject a detectable
    # equal-prefix/different-body collision instead of cross-linking events.
    original_event_digest = KV._event_digest
    KV._event_digest = lambda _body: "a" * 64
    try:
        with tempfile.TemporaryDirectory() as root:
            kb = os.path.join(root, "kb")
            evidence_dir = os.path.join(root, "evidence")
            obj = {
                "rank": 1, "labels": ["1"], "unit": "1",
                "N": [["1", "1", "1", 1]],
            }
            payload_sha = KV._payload_sha(obj)
            evidence_paths = {}
            for ring in ("R1_collision_a", "R1_collision_b"):
                entry = {
                    "id": "NOCAT:" + ring,
                    "classification": {"type": "no_categorification"},
                    "payload": {
                        "object_schema": "umtc-v1", "object": obj},
                    "payload_sha256": payload_sha,
                }
                _write(
                    os.path.join(
                        kb, "objects", "NOCAT__%s.json" % ring),
                    entry)
                evidence_path = os.path.join(
                    evidence_dir, ring + ".json")
                _write(evidence_path, {
                    "schema": "spec@v1",
                    "ring": ring,
                    "cat": "counterexample",
                    "labels": ["1"],
                    "unit": "1",
                    "N": obj["N"],
                    "F": {},
                    "R": {},
                    "unrecognised": [],
                    "multiplicity_free": True,
                })
                evidence_paths[ring] = evidence_path

            first = KV.invalidate_nocat(
                "R1_collision_a",
                evidence_paths["R1_collision_a"],
                kb=kb,
                repo=root,
                verify_counterexample=lambda _path: None)
            assert first["event_id"] == "EV-" + "a" * 24
            events_path = os.path.join(kb, KV.EVENTS_NAME)
            before_collision = open(events_path, "rb").read()
            try:
                KV.invalidate_nocat(
                    "R1_collision_b",
                    evidence_paths["R1_collision_b"],
                    kb=kb,
                    repo=root,
                    verify_counterexample=lambda _path: None)
            except ValueError as exc:
                assert "short-ID collision" in str(exc)
            else:
                raise AssertionError(
                    "validity writer appended an ambiguous event ID")
            assert open(events_path, "rb").read() == before_collision
            assert len(KV.load_events(kb=kb, repo=root)) == 1

            # Consumer-side defense is independent of the writer: a crafted
            # second row with the same short ID and another canonical body
            # invalidates the entire registry.
            crafted = dict(first)
            crafted["seq"] = 2
            crafted["subject_id"] = "NOCAT:R1_collision_b"
            crafted["evidence"] = [{
                "path": os.path.relpath(
                    evidence_paths["R1_collision_b"], root),
                "sha256": KV._sha256_file(
                    evidence_paths["R1_collision_b"]),
                "profile": "fusion_category@v1",
                "outcome": "PROVED",
            }]
            with open(events_path, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(crafted, sort_keys=True) + "\n")
            try:
                KV.load_events(kb=kb, repo=root)
            except ValueError as exc:
                assert "multiple canonical bodies" in str(exc)
            else:
                raise AssertionError(
                    "validity consumer accepted an ambiguous event ID")
    finally:
        KV._event_digest = original_event_digest

    try:
        KV._loads_json_no_duplicates('{"seq":1,"seq":2}')
    except ValueError as exc:
        assert "duplicate JSON key" in str(exc)
    else:
        raise AssertionError(
            "validity consumer overwrote a duplicate JSON key")

    print("kb_validity_test: append-only invalidation and evidence binding pass")


if __name__ == "__main__":
    main()
