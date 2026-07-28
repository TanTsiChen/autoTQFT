"""C4 KB-boundary regression: ruleset release, witness-byte binding, and idempotent ingest."""
import hashlib
import json
import os
import tempfile

import db_schema
import kb_ingest as KI
from db_schema_test import _ring_result_empty, _ring_result_solved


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
            registry = {
                "schema": "profiles-registry@v1",
                "current": KI.PREVIOUS_RULESET,
                "rulesets": {
                    KI.PREVIOUS_RULESET: {
                        "profiles": {"fusion_cat@v1": ["fusion_cat/pentagon"]},
                        "verdict_types": {"lanes": ["EMPTY"]},
                    }
                },
            }
            _write_json(os.path.join(regdir, "profiles.json"), registry)
            open(os.path.join(kb, "events.jsonl"), "w").close()
            KI.KB = kb
            KI.EVENTS = os.path.join(kb, "events.jsonl")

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

            KI.ingest_ring_result(result_path, rundir)
            entry_path = os.path.join(objdir, "NOCAT__R4_999.json")
            entry = json.load(open(entry_path))
            assert entry["window"]["ruleset"] == KI.RULESET
            db_schema.validate_nocat_grade(entry["grades"]["no_categorification"])
            ingested_events = open(KI.EVENTS).readlines()
            KI.ingest_ring_result(result_path, rundir)
            assert open(KI.EVENTS).readlines() == ingested_events

            with open(witness_path, "ab") as fh:
                fh.write(b"tamper\n")
            try:
                KI.ingest_ring_result(result_path, rundir)
            except ValueError as exc:
                assert "sha256 mismatch" in str(exc)
            else:
                raise AssertionError("tampered witness bytes were accepted")
            assert open(KI.EVENTS).readlines() == ingested_events

            # R4 remains a main-slice grade.  Even an artifact with certified global gauge-orbit
            # coverage cannot populate the KB global-completeness field before the quotient
            # certificate and its own ruleset land.
            solved = _ring_result_solved(coverage_complete=True)
            positive_proofdir = os.path.join(rundir, "f_completeness")
            os.makedirs(positive_proofdir)
            positive_witness = os.path.join(positive_proofdir, "slice_vdim.json")
            with open(positive_witness, "wb") as fh:
                fh.write(b"replayed positive slice witness bytes\n")
            positive_digest = hashlib.sha256(open(positive_witness, "rb").read()).hexdigest()
            solved["r4"]["witness"]["sha256"] = positive_digest
            solved_path = os.path.join(rundir, "solved_ring_result.json")
            _write_json(solved_path, solved)
            _write_json(os.path.join(rundir, "solved.json"), {
                "schema": "spec@v3", "indexing": "scalar@v1",
                "ring": "R2_999", "cat": "solved",
                "labels": ["1", "x"], "unit": "1", "N": [], "F": {}, "R": {},
                "unrecognised": [], "multiplicity_free": True,
            })
            KI.ingest_ring_result(solved_path, rundir)
            parent = json.load(open(os.path.join(objdir, "SOLVED__R2_999__1.json")))
            assert parent["window"]["reach"]["completeness"] == "none"
            assert "completeness" not in parent["grades"]
            assert "completeness_witness" not in parent["grades"]
            assert parent["grades"]["slice_completeness"].startswith(
                "CERTIFIED_COMPLETE_SLICE:")
            assert "slice_completeness_witness" in parent["grades"]

            # Engine-cited hexagon counts remain run evidence but cannot populate
            # the production completeness grade without a run-local,
            # independently replayed witness.
            solved["hex_completeness"] = [{
                "f_k": 1, "dim": 0, "vdim": 2, "extracted": 2,
                "certified": True, "trust": "engine",
                "method": "engine-cited vdim == extracted",
            }]
            _write_json(solved_path, solved)
            KI.ingest_ring_result(solved_path, rundir)
            parent = json.load(open(os.path.join(objdir, "SOLVED__R2_999__1.json")))
            assert "braiding_completeness" not in parent["grades"]

            hexdir = os.path.join(rundir, "hex_completeness")
            os.makedirs(hexdir)
            hexpath = os.path.join(hexdir, "hex_1.json")
            with open(hexpath, "wb") as fh:
                fh.write(b"replayed hexagon completeness witness bytes\n")
            hexdigest = hashlib.sha256(open(hexpath, "rb").read()).hexdigest()
            solved["hex_completeness"][0].update({
                "trust": "witnessed",
                "witness": {
                    "file": "hex_completeness/hex_1.json",
                    "sha256": hexdigest,
                    "kind": "vdim",
                },
                "replay": {
                    "replayed": True,
                    "checks": {
                        "binding_gens_hash_encoding": True,
                        "binding_gens_sha256": True,
                        "binding_n_gens": True,
                        "binding_coefficient_field": True,
                        "cofactor_identities": True,
                        "membership_reductions": True,
                        "buchberger": True,
                        "claim_vdim": True,
                        "standard_monomials": 2,
                    },
                },
            })
            _write_json(solved_path, solved)
            KI.ingest_ring_result(solved_path, rundir)
            parent = json.load(open(os.path.join(objdir, "SOLVED__R2_999__1.json")))
            assert parent["grades"]["braiding_completeness"].startswith("CERTIFIED:")
            assert parent["grades"]["braiding_completeness_witness"]["replayed"] is True
    finally:
        KI.KB, KI.EVENTS = old_kb, old_events
    print("kb_ingest_test: C4 boundary and positive-F slice/global separation pass")


if __name__ == "__main__":
    main()
