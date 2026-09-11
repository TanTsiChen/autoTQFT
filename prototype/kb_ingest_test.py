"""Historical C4 registry release and public no-category-write boundaries."""
import hashlib
import json
import os
import tempfile

import kb_ingest as KI
from db_schema_test import (
    _ring_result_empty,
    _ring_result_solved,
)


def _write_json(path, doc):
    with open(path, "w") as fh:
        json.dump(doc, fh, sort_keys=True)


def main():
    old_kb, old_events = KI.KB, KI.EVENTS
    try:
        with tempfile.TemporaryDirectory() as td:
            kb = os.path.join(td, "kb")
            objdir = os.path.join(kb, "objects")
            regdir = os.path.join(kb, "registry")
            rundir = os.path.join(td, "run")
            proofdir = os.path.join(rundir, "nocat")
            for path in (objdir, regdir, proofdir):
                os.makedirs(path)
            released_registry = json.load(open(os.path.join(
                os.path.dirname(os.path.abspath(__file__)), "..", "kb",
                "registry", "profiles.json")))
            registry = {
                "schema": "profiles-registry@v1",
                "current": KI.PREVIOUS_RULESET,
                "rulesets": {
                    KI.PREVIOUS_RULESET:
                        released_registry["rulesets"][KI.PREVIOUS_RULESET]
                },
            }
            _write_json(os.path.join(regdir, "profiles.json"), registry)
            open(os.path.join(kb, "events.jsonl"), "w").close()
            KI.KB = kb
            KI.EVENTS = os.path.join(kb, "events.jsonl")

            mutated_registry = json.loads(json.dumps(registry))
            mutated_registry["rulesets"][KI.PREVIOUS_RULESET][
                "profiles"]["fusion_cat@v1"].append(
                    "fusion_cat/forged_requirement")
            _write_json(
                os.path.join(regdir, "profiles.json"), mutated_registry)
            try:
                KI.release_c4_ruleset()
            except RuntimeError as exc:
                assert "mutated predecessor" in str(exc)
            else:
                raise AssertionError(
                    "mutated predecessor published the current rule-set ID")
            assert open(KI.EVENTS).read() == ""
            _write_json(os.path.join(regdir, "profiles.json"), registry)

            KI.release_c4_ruleset()
            release_events = open(KI.EVENTS).readlines()
            assert len(release_events) == 2
            reg = json.load(open(os.path.join(regdir, "profiles.json")))
            assert reg["current"] == KI.RULESET
            assert "proof_admission" in reg["rulesets"][KI.RULESET]
            with open(KI.EVENTS, "w") as fh:
                fh.write(release_events[0])
            KI.release_c4_ruleset()
            assert len(open(KI.EVENTS).readlines()) == 2
            release_events = open(KI.EVENTS).readlines()
            KI.release_c4_ruleset()
            assert open(KI.EVENTS).readlines() == release_events

            witness_path = os.path.join(proofdir, "slice_empty.json")
            with open(witness_path, "wb") as fh:
                fh.write(b"replay-bound witness bytes\n")
            digest = hashlib.sha256(open(witness_path, "rb").read()).hexdigest()
            doc = _ring_result_empty()
            doc["pentagon"]["proof"]["slice"]["witness"]["sha256"] = digest
            result_path = os.path.join(rundir, "ring_result.json")
            _write_json(result_path, doc)

            events_before_empty = open(KI.EVENTS).readlines()
            try:
                KI.ingest_ring_result(result_path, rundir)
            except KI.NativeIngestNoIndependentNocatReplay:
                pass
            else:
                raise AssertionError(
                    "producer EMPTY self-attestation minted a NOCAT theorem")
            entry_path = os.path.join(objdir, "NOCAT__R4_999.json")
            assert not os.path.exists(entry_path)
            assert open(KI.EVENTS).readlines() == events_before_empty

            with open(witness_path, "ab") as fh:
                fh.write(b"tamper\n")
            try:
                KI.ingest_ring_result(result_path, rundir)
            except KI.NativeIngestNoIndependentNocatReplay:
                pass
            else:
                raise AssertionError("EMPTY no-ingest boundary was bypassed")
            assert not os.path.exists(entry_path)
            assert open(KI.EVENTS).readlines() == events_before_empty

            # This is a producer-envelope control, not category evidence.
            # Even a schema-valid positive summary must not open spec files or
            # create a category entry under the unreleased payload contract.
            solved_path = os.path.join(rundir, "solved_ring_result.json")
            _write_json(solved_path, _ring_result_solved(coverage_complete=True))
            events_before_positive = open(KI.EVENTS).readlines()
            try:
                KI.ingest_ring_result(solved_path, rundir)
            except KI.NativeIngestCategoryContractNotWritable:
                pass
            else:
                raise AssertionError("producer positive summary minted a category")
            assert open(KI.EVENTS).readlines() == events_before_positive
            assert os.listdir(objdir) == []
    finally:
        KI.KB, KI.EVENTS = old_kb, old_events
    print("kb_ingest_test: C4 registry recovery and no-category-write boundaries pass")


if __name__ == "__main__":
    main()
