#!/usr/bin/env python3
"""Controls for the dsh allocation controller: method metrics from manifests plus worker ledgers, the evidence threshold, the floor, and the decision rule."""

import importlib.util
import json
import os
from pathlib import Path
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
MODULE_PATH = os.path.join(HERE, "dsh_allocation_controller.py")
EXAMPLE = os.path.join(HERE, "..", "integrations", "dsh", "contracts", "examples", "v4_s1_fake_provider.autotqft-dsh-run.json")


def _load_module():
    spec = importlib.util.spec_from_file_location("dsh_allocation_controller_under_test", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _write_run(root, name, program, slots, state="completed"):
    """One run root: `slots` is a list of (producer_kind, outcome, identity_id or None, cpu)."""
    with open(EXAMPLE, encoding="utf-8") as handle:
        document = json.load(handle)
    body = document["body"]
    body["program"]["name"] = program
    body["terminal"]["state"] = state
    document["run_record_id"] = "autotqft-dsh-run-sha256:" + ("%064x" % abs(hash(name)))
    candidates, validations = [], []
    for ordinal, (kind, outcome, identity, cpu) in enumerate(slots, start=1):
        record = "theory-candidate-sha256:" + ("%064x" % (ordinal + 7 * len(name)))
        candidates.append({"ordinal": ordinal, "candidate_record_id": record, "artifact": "candidates/%04d-candidate.json" % ordinal,
                           "outcome": outcome if outcome != "proposed" else "proposed", "producer_kind": kind,
                           "ruleset": "deterministic-x@v1" if kind == "deterministic_enumerator" else "dsh-tools-on-x@v1",
                           "identity": {"status": "distinct" if identity else "not_computed", "retained_root_reference": "r%d" % ordinal if identity else None}})
        if outcome != "proposed":
            validations.append({"ordinal": len(validations) + 1, "candidate_record_id": record, "outcome": outcome, "seconds": 30.0,
                                "verifier_cpu_seconds": cpu, "identity": {"id": identity, "domain": "SP2"} if identity else None})
    body["candidates"] = candidates
    body["validation_requests"] = []
    run = Path(root) / name
    (run / "worker").mkdir(parents=True)
    (run / "autotqft-dsh-run.json").write_text(json.dumps(document), encoding="utf-8")
    (run / "worker" / "ledger.json").write_text(json.dumps({"validations": validations, "candidates": []}), encoding="utf-8")
    return run


POS = "verifier_positive_identity_terminal"
DET, MOD = "deterministic_enumerator", "untrusted_worker"


class DshAllocationControllerTest(unittest.TestCase):
    def test_calibration_split_is_kept_until_both_methods_have_terminal_evidence(self):
        module = _load_module()
        with tempfile.TemporaryDirectory() as root:
            _write_run(root, "a", "finite-symmetry", [(DET, POS, "SP2-1", 30.0), (DET, POS, "SP2-2", 30.0), (MOD, POS, "SP2-3", 30.0)])
            document = module.build(list(module.find_manifests([root])), "finite-symmetry", 4, 1, 4)
            self.assertFalse(document["changed"])
            self.assertEqual(document["allocation"], {"deterministic_slots": 2, "model_slots": 2})
            self.assertIn("insufficient terminal evidence", document["reason"])
            self.assertEqual(document["evidence"]["methods"]["deterministic"]["terminal"], 2)

    def test_discretionary_slots_move_to_the_higher_yield_method_above_the_floor(self):
        module = _load_module()
        with tempfile.TemporaryDirectory() as root:
            # Deterministic enumeration repeats the same two identities across runs; the model finds four distinct ones.
            _write_run(root, "d1", "finite-symmetry", [(DET, POS, "SP2-1", 30.0), (DET, POS, "SP2-2", 30.0), (DET, POS, "SP2-1", 30.0), (DET, POS, "SP2-2", 30.0)])
            _write_run(root, "m1", "finite-symmetry", [(MOD, POS, "SP2-3", 31.0), (MOD, POS, "SP2-4", 29.0), (MOD, "verifier_rejection", None, 5.0), (MOD, POS, "SP2-5", 30.0)])
            _write_run(root, "ignored-failed", "finite-symmetry", [(MOD, POS, "SP2-9", 30.0)] * 4, state="failed")
            _write_run(root, "other-program", "extension", [(MOD, POS, "SP2-8", 30.0)] * 4)
            document = module.build(list(module.find_manifests([root])), "finite-symmetry", 4, 1, 4)
            self.assertTrue(document["changed"])
            self.assertEqual(document["allocation"], {"deterministic_slots": 1, "model_slots": 3})
            methods = document["evidence"]["methods"]
            self.assertEqual((methods["deterministic"]["distinct_identities"], methods["model"]["distinct_identities"]), (2, 3))
            self.assertEqual(methods["model"]["verifier_rejections"], 1)
            self.assertEqual(methods["model"]["runs"], 1)
            self.assertTrue(any("terminal failed" in reason for _, reason in document["evidence"]["skipped"]))
            self.assertIn("model selection yields", document["reason"])
            self.assertFalse(document["scientific_authority"])

    def test_floor_and_tie_break_rules(self):
        module = _load_module()
        equal = {"deterministic": {"terminal": 4, "distinct_identities_per_slot": 0.5, "validation_cpu_per_distinct_identity": 60.0},
                 "model": {"terminal": 4, "distinct_identities_per_slot": 0.5, "validation_cpu_per_distinct_identity": 90.0}}
        decision = module.decide(equal, 4, 1, 4)
        self.assertEqual((decision["deterministic_slots"], decision["model_slots"], decision["changed"]), (3, 1, True))
        with self.assertRaises(ValueError):
            module.decide(equal, 4, 2, 4)
        with self.assertRaises(ValueError):
            module.decide(equal, 4, 0, 4)

    def test_python_parent_cost_changes_equal_yield_allocation(self):
        module = _load_module()
        with tempfile.TemporaryDirectory() as root:
            slow = _write_run(root, "python", "symmetry", [(MOD, POS, "SP2-model", 0.0)])
            _write_run(root, "native", "symmetry", [(DET, POS, "SP2-native", 5.0)])
            path = slow / "worker/ledger.json"
            ledger = json.loads(path.read_text())
            ledger["validations"][0]["cpu_seconds"] = 20.0
            path.write_text(json.dumps(ledger))
            result = module.build(list(module.find_manifests([root])), "symmetry", 4, 1, 1)
            metrics = result["evidence"]["methods"]
            self.assertEqual(metrics["model"]["validation_cpu_seconds"], 20.0)
            self.assertEqual(metrics["model"]["verifier_cpu_seconds"], 0.0)
            self.assertEqual(result["allocation"], {"deterministic_slots": 3, "model_slots": 1})
            self.assertIn("validation CPU", result["reason"])

    def test_all_attempt_cost_is_charged_once_for_repeated_candidate_rows(self):
        module = _load_module()
        with tempfile.TemporaryDirectory() as root:
            run = _write_run(root, "repeated", "symmetry", [(MOD, POS, "SP2-model", 4.0)])
            ledger_path = run / "worker/ledger.json"
            ledger = json.loads(ledger_path.read_text())
            latest = ledger["validations"][0]
            latest["cpu_seconds"] = 3.0
            ledger["validations"].insert(0, {**latest, "outcome": "unresolved",
                                            "cpu_seconds": 2.0, "verifier_cpu_seconds": 0.0,
                                            "identity": None})
            ledger_path.write_text(json.dumps(ledger))
            manifest_path = run / module.MANIFEST
            document = json.loads(manifest_path.read_text())
            document["body"]["candidates"].append(dict(document["body"]["candidates"][0], ordinal=2))
            manifest_path.write_text(json.dumps(document))
            metrics, _ = module.observe([manifest_path], "symmetry")
            self.assertEqual(metrics["model"]["validation_cpu_seconds"], 9.0)
            self.assertEqual(metrics["model"]["verifier_cpu_seconds"], 4.0)
            self.assertEqual(metrics["model"]["proposed"], 2)
            self.assertEqual(metrics["model"]["distinct_identities"], 1)


if __name__ == "__main__":
    unittest.main()
