"""C4 KB-boundary regression: ruleset release, witness-byte binding, and idempotent ingest."""
import hashlib
import json
import os
import tempfile

import jsonschema

import db_schema
import kb_ingest as KI
from db_schema_test import (
    _ring_result_braided_complete,
    _ring_result_empty,
    _ring_result_solved,
)


def _write_json(path, doc):
    with open(path, "w") as fh:
        json.dump(doc, fh, sort_keys=True)


def _z2_n():
    return [
        ["1", "1", "1", 1],
        ["1", "x", "x", 1],
        ["x", "1", "x", 1],
        ["x", "x", "1", 1],
    ]


def _semion_spec(ring, cat, *, braided):
    return {
        "schema": "spec@v3", "indexing": "scalar@v1",
        "ring": ring, "cat": cat,
        "labels": ["1", "x"], "unit": "1", "N": _z2_n(),
        "F": {"x|x|x|x|1|1": {"rat": [-1, 1]}},
        "R": ({
            "x|x|1": {
                "coeffs": [1, 0, 1],
                "root_order": "real_imag_lex_exact@v1",
                "root_index": 2,
            },
        } if braided else {}),
        "unrecognised": [], "multiplicity_free": True,
    }


def _semion_positive_row(spec_name, *, f_k=1, k=1):
    # This row is the exact scientific profile of the positive-chirality
    # semion (theta_s=i, Gauss phase 1/8, c=1 mod 8), not a shape-only fake.
    return {
        "f_k": f_k, "k": k, "spec": spec_name,
        "verdict": "MTC_pseudounitary",
        "detail": (
            "rank=2 e^{2πic/8}={a4: 0.707107 + 0.707107*im} "
            "pseudo_unitary=true; full unitarizability unresolved"),
        "seconds": 0.1, "rank": 2,
        "pseudo_unitary": True, "unitarizability": "UNRESOLVED",
        "spherical_structure": "PROVED",
        "spherical_structure_origin": "canonical_from_pseudounitarity",
        "ribbon_structure": "PROVED",
        "ribbon_structure_origin":
            "canonical_spherical_structure_plus_braiding",
        "muger_center_kind": "trivial",
        "muger_center_simple_labels": ["1"],
        "global_dimension": "{a1: 2.00000}",
        "fp_global_dimension": "{a1: 2.00000}",
        "twist_h": [0.0, 0.25],
        "twist_h_exact": ["0", "1/4"],
        "twist_h_by_label_exact": {"1": "0", "x": "1/4"},
        "gauss": [0.7071067811865476, 0.7071067811865476],
        "gauss_phase_exact": "1/8",
        "central_charge_mod_8_exact": "1",
    }


def _bind_z2_object(result):
    result["object"] = {
        "rank": 2, "labels": ["1", "x"], "unit": "1", "N": _z2_n(),
    }
    return result


def main():
    old_kb, old_events = KI.KB, KI.EVENTS
    old_contract_gate = KI._native_category_contract_gate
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

            # Producer R4 and completeness summaries remain in the exact
            # ring_result artifact. Byte binding alone is not independent
            # certificate replay and therefore grants no KB authority grade.
            solved = _bind_z2_object(
                _ring_result_solved(coverage_complete=True))
            positive_proofdir = os.path.join(rundir, "f_completeness")
            os.makedirs(positive_proofdir)
            positive_witness = os.path.join(positive_proofdir, "slice_vdim.json")
            with open(positive_witness, "wb") as fh:
                fh.write(b"replayed positive slice witness bytes\n")
            positive_digest = hashlib.sha256(open(positive_witness, "rb").read()).hexdigest()
            solved["r4"]["witness"]["sha256"] = positive_digest
            solved_path = os.path.join(rundir, "solved_ring_result.json")
            _write_json(solved_path, solved)
            _write_json(
                os.path.join(rundir, "solved.json"),
                _semion_spec("R2_999", "solved", braided=False))
            events_before_positive = open(KI.EVENTS).readlines()
            try:
                KI.ingest_ring_result(solved_path, rundir)
            except KI.NativeIngestCategoryContractNotWritable:
                pass
            else:
                raise AssertionError(
                    "current exact scalar result crossed the stale KB contract")
            assert open(KI.EVENTS).readlines() == events_before_positive
            assert not os.path.exists(os.path.join(
                objdir, "SOLVED__R2_999__1.json"))

            # Test-only fault injection exercises the retained candidate tail
            # in this isolated KB. It is not a released writer path.
            KI._native_category_contract_gate = lambda: None
            KI.ingest_ring_result(solved_path, rundir)
            parent = json.load(open(os.path.join(objdir, "SOLVED__R2_999__1.json")))
            assert parent["window"]["reach"]["completeness"] == "none"
            assert "completeness" not in parent["grades"]
            assert "completeness_witness" not in parent["grades"]
            assert "slice_completeness" not in parent["grades"]
            assert "slice_completeness_witness" not in parent["grades"]

            # Local hexagon counts remain run evidence.  Even an independently
            # replayed count cannot populate a braiding-completeness grade
            # without full F coverage, raw-pair accounting, and the joint
            # quotient.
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
            assert "braiding_completeness" not in parent["grades"]
            assert "braiding_completeness_witness" not in parent["grades"]

            # A current positive scientific terminal verdict may reach this
            # debug category-reference writer only through its strict native
            # boundary.  This is not release/product admission.  All negative,
            # operational, or unknown outcomes remain only in ring_result.
            positive_ring = "R2_NATIVE_POSITIVE"
            positive = _bind_z2_object(_ring_result_solved())
            positive["ring"] = positive_ring
            positive["f_classes"][0]["spec"] = "positive_parent.json"
            positive_row = _semion_positive_row("solved_R1.json")
            positive["braidings"] = [positive_row]
            _write_json(
                os.path.join(rundir, "positive_parent.json"),
                _semion_spec(positive_ring, "positive_parent", braided=False))
            positive_spec = _semion_spec(
                positive_ring, "solved_R1", braided=True)
            _write_json(os.path.join(rundir, positive_row["spec"]), positive_spec)
            positive_path = os.path.join(rundir, "positive_braiding.json")
            _write_json(positive_path, positive)
            KI.ingest_ring_result(positive_path, rundir)
            child_path = os.path.join(
                objdir, "SOLVED__%s__1__R1.json" % positive_ring)
            child = json.load(open(child_path))
            assert child["classification"]["type"] == "MTC_pseudounitary"

            blocked_verdicts = [
                "DISPROVED",
                "INPUT_INVALID",
                "GATE_FAILED",
                "UNRESOLVED",
                "UNSUPPORTED",
                "future_scientific_tag",
            ]
            blocked = _bind_z2_object(_ring_result_solved())
            blocked["ring"] = positive_ring
            blocked["f_classes"][0]["spec"] = "positive_parent.json"
            blocked["braidings"] = []
            for k, verdict in enumerate(blocked_verdicts, 2):
                spec_name = "blocked_R%d.json" % k
                blocked_spec = json.loads(json.dumps(positive_spec))
                blocked_spec["cat"] = "blocked_R%d" % k
                _write_json(os.path.join(rundir, spec_name), blocked_spec)
                blocked["braidings"].append({
                    "f_k": 1,
                    "k": k,
                    "spec": spec_name,
                    "verdict": verdict,
                    "detail": "adversarial non-positive classifier outcome",
                })
            blocked_path = os.path.join(rundir, "blocked_braidings.json")
            _write_json(blocked_path, blocked)
            blocked_bytes = open(blocked_path, "rb").read()
            classifier_calls = []
            original_classifier = KI._classification_from_verdict
            try:
                def track_classifier(row, profile):
                    classifier_calls.append(row["verdict"])
                    return original_classifier(row, profile)

                KI._classification_from_verdict = track_classifier
                KI.ingest_ring_result(blocked_path, rundir)
            finally:
                KI._classification_from_verdict = original_classifier
            assert classifier_calls == []
            assert open(blocked_path, "rb").read() == blocked_bytes
            for k, verdict in enumerate(blocked_verdicts, 2):
                assert not os.path.exists(os.path.join(
                    objdir, "SOLVED__%s__1__R%d.json" %
                    (positive_ring, k))), verdict

            # FULL_DATA has a separate writer branch.  Exercise it under independent ring
            # identifiers so an existing ordinary-lane parent or child cannot mask admission.
            full_positive = _bind_z2_object(_ring_result_solved())
            full_positive["ring"] = "R2_FULL_POSITIVE"
            full_positive["pentagon"] = {"status": "FULL_DATA", "seconds": 0.0}
            full_positive["f_classes"] = []
            full_positive_row = json.loads(json.dumps(positive_row))
            full_positive_row["spec"] = "full_positive.json"
            full_positive["braidings"] = [full_positive_row]
            full_positive_spec = json.loads(json.dumps(positive_spec))
            full_positive_spec.update({
                "ring": full_positive["ring"],
                "cat": "full_positive",
            })
            _write_json(os.path.join(rundir, full_positive_row["spec"]),
                        full_positive_spec)
            full_positive_path = os.path.join(rundir, "full_positive_result.json")
            _write_json(full_positive_path, full_positive)
            KI.ingest_ring_result(full_positive_path, rundir)
            full_parent_path = os.path.join(
                objdir, "SOLVED__R2_FULL_POSITIVE__1.json")
            full_child_path = os.path.join(
                objdir, "SOLVED__R2_FULL_POSITIVE__1__R1.json")
            assert os.path.exists(full_parent_path)
            assert json.load(open(full_child_path))["classification"]["type"] == (
                "MTC_pseudounitary")

            full_blocked = _bind_z2_object(_ring_result_solved())
            full_blocked["ring"] = "R2_FULL_BLOCKED"
            full_blocked["pentagon"] = {"status": "FULL_DATA", "seconds": 0.0}
            full_blocked["f_classes"] = []
            full_blocked_row = json.loads(json.dumps(positive_row))
            full_blocked_row.update({
                "spec": "full_blocked.json",
                "verdict": "future_full_data_scientific_tag",
            })
            full_blocked["braidings"] = [full_blocked_row]
            full_blocked_spec = json.loads(json.dumps(positive_spec))
            full_blocked_spec.update({
                "ring": full_blocked["ring"],
                "cat": "full_blocked",
            })
            _write_json(os.path.join(rundir, full_blocked_row["spec"]),
                        full_blocked_spec)
            full_blocked_path = os.path.join(rundir, "full_blocked_result.json")
            _write_json(full_blocked_path, full_blocked)
            full_blocked_bytes = open(full_blocked_path, "rb").read()
            classifier_calls = []
            original_classifier = KI._classification_from_verdict
            try:
                def track_full_classifier(row, profile):
                    classifier_calls.append(row["verdict"])
                    return original_classifier(row, profile)

                KI._classification_from_verdict = track_full_classifier
                try:
                    KI.ingest_ring_result(full_blocked_path, rundir)
                except (ValueError, jsonschema.ValidationError):
                    pass
                else:
                    raise AssertionError(
                        "FULL_DATA with a future classifier tag was accepted")
            finally:
                KI._classification_from_verdict = original_classifier
            assert classifier_calls == []
            assert open(full_blocked_path, "rb").read() == full_blocked_bytes
            assert not os.path.exists(os.path.join(
                objdir, "SOLVED__R2_FULL_BLOCKED__1.json"))
            assert not os.path.exists(os.path.join(
                objdir, "SOLVED__R2_FULL_BLOCKED__1__R1.json"))
    finally:
        KI.KB, KI.EVENTS = old_kb, old_events
        KI._native_category_contract_gate = old_contract_gate
    print("kb_ingest_test: C4, positive-F, and braided-admission boundaries pass")


if __name__ == "__main__":
    main()
