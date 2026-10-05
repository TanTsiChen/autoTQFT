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
    candidates, validations, occurrences = [], [], []
    for ordinal, (kind, outcome, identity, cpu) in enumerate(slots, start=1):
        if outcome == "malformed_or_off_stratum":
            occurrences.append({"ordinal": ordinal, "outcome": outcome, "producer_kind": kind,
                                "ruleset": "deterministic-x@v1" if kind == "deterministic_enumerator" else "dsh-tools-on-x@v1"})
            continue
        record = "theory-candidate-sha256:" + ("%064x" % (ordinal + 7 * len(name)))
        candidates.append({"ordinal": ordinal, "candidate_record_id": record, "artifact": "candidates/%04d-candidate.json" % ordinal,
                           "outcome": outcome if outcome != "proposed" else "proposed", "producer_kind": kind,
                           "ruleset": "deterministic-x@v1" if kind == "deterministic_enumerator" else "dsh-tools-on-x@v1",
                           "identity": {"status": "distinct" if identity else "not_computed", "retained_root_reference": "r%d" % ordinal if identity else None}})
        occurrences.append(candidates[-1])
        if outcome != "proposed":
            validations.append({"ordinal": len(validations) + 1, "candidate_record_id": record, "outcome": outcome, "seconds": 30.0,
                                "cpu_seconds": 0.0, "verifier_cpu_seconds": cpu,
                                "identity": {"id": identity, "domain": "SP2"} if identity else None})
    body["candidates"] = candidates
    body["validation_requests"] = []
    run = Path(root) / name
    (run / "worker").mkdir(parents=True)
    (run / "autotqft-dsh-run.json").write_text(json.dumps(document), encoding="utf-8")
    (run / "worker" / "ledger.json").write_text(json.dumps({"validations": validations, "candidates": occurrences}), encoding="utf-8")
    return run


POS = "verifier_positive_identity_terminal"
DET, MOD = "deterministic_enumerator", "untrusted_worker"


class DshAllocationControllerTest(unittest.TestCase):
    def test_complete_proof_is_terminal_without_inventing_identity_yield(self):
        module = _load_module()
        with tempfile.TemporaryDirectory() as root:
            run = _write_run(root, "complete", "finite-symmetry", [("untrusted_worker", "verifier_positive", None, 2.0)])
            result = module.build([run / "autotqft-dsh-run.json"], "finite-symmetry", 4, 1, 4)
            row = result["evidence"]["methods"]["model"]
            self.assertEqual((row["terminal"], row["terminal_positive"], row["distinct_identities"], row["unresolved"]), (1, 1, 0, 0))

    def test_input_roots_find_deep_runs_once_for_reporting_and_allocation(self):
        from dsh_yield_report import report
        module = _load_module()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            deterministic = _write_run(root, "near/run", "finite-symmetry",
                [(DET, POS, "SP2-d", 3.0)] * 4)
            model = _write_run(root, "a/b/c/d/run", "finite-symmetry",
                [(MOD, POS, "SP2-m%d" % i, 4.0) for i in range(4)])
            alias = root / "same-deterministic-run"
            alias.symlink_to(deterministic, target_is_directory=True)
            expected_paths = sorted([deterministic / "autotqft-dsh-run.json",
                                     model / "autotqft-dsh-run.json"])
            original = {path: path.read_bytes() for path in root.rglob("*.json")}
            expected = module.build(expected_paths, "finite-symmetry", 4, 1, 4)
            expected_report = report(expected_paths)
            self.assertTrue(expected["changed"])
            for roots in ([root], [root, deterministic, model],
                          [deterministic, deterministic, model],
                          [alias, model, deterministic], [model, root, alias]):
                with self.subTest(roots=[str(path.relative_to(root)) for path in roots]):
                    paths = list(module.find_manifests(roots))
                    self.assertEqual(len(paths), 2)
                    actual = module.build(paths, "finite-symmetry", 4, 1, 4)
                    self.assertEqual(actual["evidence"]["methods"], expected["evidence"]["methods"])
                    self.assertEqual(actual["evidence"]["skipped"], [])
                    self.assertEqual(actual["allocation"], expected["allocation"])
                    self.assertEqual(actual["changed"], expected["changed"])
                    self.assertEqual(report(paths), expected_report)
            self.assertTrue(all(path.read_bytes() == raw for path, raw in original.items()))

    def test_discovery_stops_at_run_artifacts_unless_nested_root_is_selected(self):
        module = _load_module()
        with tempfile.TemporaryDirectory() as directory:
            outer = _write_run(directory, "outer", "finite-symmetry", [])
            nested = _write_run(outer, "artifacts/recorded-run", "finite-symmetry", [])
            outer_manifest = (outer / "autotqft-dsh-run.json").resolve()
            nested_manifest = (nested / "autotqft-dsh-run.json").resolve()
            self.assertEqual(list(module.find_manifests([directory])), [outer_manifest])
            self.assertEqual(list(module.find_manifests([directory, nested])),
                             sorted([outer_manifest, nested_manifest]))

    def test_preterminal_launch_cannot_disappear_from_allocation(self):
        module = _load_module()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            _write_run(root, "d", "finite-symmetry", [(DET, POS, "D", 1.0)] * 4)
            _write_run(root, "m", "finite-symmetry", [(MOD, POS, "M%d" % i, 1.0) for i in range(4)])
            self.assertTrue(module.build(list(module.find_manifests([root])), "finite-symmetry", 4, 1, 4)["changed"])
            unfinished = _write_run(root, "unfinished", "finite-symmetry", [(MOD, "unresolved", None, 100.0)])
            manifest = unfinished / module.MANIFEST
            manifest.unlink()
            launch = unfinished / "launch.json"
            for raw, selected in ((json.dumps({"mode": "run", "program": "finite-symmetry"}), True),
                                  ("{", True), ("null", True),
                                  (json.dumps({"mode": "run", "program": "stacking"}), False),
                                  (json.dumps({"mode": "web", "program": "finite-symmetry"}), False)):
                with self.subTest(raw=raw):
                    launch.write_text(raw)
                    original = {p: p.read_bytes() for p in root.rglob("*.json")}
                    result = module.build(list(module.find_manifests([root])), "finite-symmetry", 4, 1, 4)
                    self.assertEqual(result["changed"], not selected)
                    if selected:
                        self.assertEqual(result["allocation"], {"deterministic_slots": 2, "model_slots": 2})
                        self.assertFalse(result["evidence"]["methods"]["model"]["comparison_eligible"])
                        self.assertIn((str(manifest), "missing terminal run manifest"), result["evidence"]["skipped"])
                    self.assertTrue(all(p.read_bytes() == data for p, data in original.items()))
                    self.assertFalse(manifest.exists())

    def test_launch_boundary_does_not_scan_staging_as_runs(self):
        module = _load_module()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            (root / "launch.json").write_text(json.dumps({"mode": "run", "program": "finite-symmetry"}))
            nested = _write_run(root, "artifacts/run", "finite-symmetry", [])
            self.assertEqual(list(module.find_manifests([root])), [root / module.MANIFEST])
            self.assertEqual(list(module.find_manifests([root, nested])),
                             sorted([root / module.MANIFEST, nested / module.MANIFEST]))
            with self.assertRaises(ValueError):
                list(module.find_manifests([root, root / "absent-selected-root"]))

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
            _write_run(root, "other-program", "extension", [(MOD, POS, "SP2-8", 30.0)] * 4, state="failed")
            document = module.build(list(module.find_manifests([root])), "finite-symmetry", 4, 1, 4)
            self.assertTrue(document["changed"])
            self.assertEqual(document["allocation"], {"deterministic_slots": 1, "model_slots": 3})
            methods = document["evidence"]["methods"]
            self.assertEqual((methods["deterministic"]["distinct_identities"], methods["model"]["distinct_identities"]), (2, 3))
            self.assertEqual(methods["model"]["verifier_rejections"], 1)
            self.assertEqual(methods["model"]["runs"], 1)
            self.assertIn("model selection yields", document["reason"])
            self.assertFalse(document["scientific_authority"])

    def test_unfinished_runs_cannot_be_discarded_to_favor_a_method(self):
        module = _load_module()
        for state in ("failed", "profile_drift", "budget_exhausted", "interrupted", "accounting_mismatch"):
            for kind, method in ((DET, "deterministic"), (MOD, "model")):
                with self.subTest(state=state, method=method), tempfile.TemporaryDirectory() as root:
                    _write_run(root, "d", "finite-symmetry", [(DET, POS, "D%d" % (i % 2), 1.0) for i in range(4)])
                    _write_run(root, "m", "finite-symmetry", [(MOD, POS, "M%d" % i, 1.0) for i in range(4)])
                    failed = _write_run(root, "unfinished", "finite-symmetry",
                                        [(kind, "unresolved", None, 100.0)] * 8, state=state)
                    original = {p.relative_to(failed): p.read_bytes() for p in failed.rglob("*") if p.is_file()}
                    result = module.build(list(module.find_manifests([root])), "finite-symmetry", 4, 1, 4)
                    self.assertFalse(result["changed"])
                    self.assertEqual(result["allocation"], {"deterministic_slots": 2, "model_slots": 2})
                    metrics = result["evidence"]["methods"][method]
                    self.assertEqual((metrics["runs"], metrics["proposed"], metrics["validation_requests"]), (2, 12, 12))
                    self.assertEqual((metrics["unresolved"], metrics["validation_cpu_seconds"]), (8, 804.0))
                    self.assertFalse(metrics["comparison_eligible"])
                    self.assertIsNone(metrics["distinct_identities_per_slot"])
                    self.assertTrue(any("terminal " + state in reason for _, reason in result["evidence"]["skipped"]))
                    self.assertEqual({p.relative_to(failed): p.read_bytes() for p in failed.rglob("*") if p.is_file()}, original)

    def test_unreadable_selected_manifest_is_not_a_zero_cost_run(self):
        module = _load_module()
        with tempfile.TemporaryDirectory() as root:
            _write_run(root, "d", "finite-symmetry", [(DET, POS, "D", 1.0)] * 4)
            _write_run(root, "m", "finite-symmetry", [(MOD, POS, "M%d" % i, 1.0) for i in range(4)])
            unreadable = Path(root) / "unreadable.json"
            for raw in ("null", "{"):
                unreadable.write_text(raw)
                result = module.build([*module.find_manifests([root]), unreadable], "finite-symmetry", 4, 1, 4)
                self.assertFalse(result["changed"])
                self.assertTrue(any(reason == "not a run manifest" for _, reason in result["evidence"]["skipped"]))
                self.assertEqual(unreadable.read_text(), raw)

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

    def test_parameter_failures_change_yield_without_becoming_verified_terminals(self):
        module = _load_module()
        with tempfile.TemporaryDirectory() as root:
            _write_run(root, "d", "finite-symmetry", [(DET, POS, "D1", 1.0), (DET, POS, "D2", 1.0)] * 2)
            run = _write_run(root, "m", "finite-symmetry", [(MOD, POS, "M%d" % i, 1.0) for i in range(4)] +
                             [(MOD, "malformed_or_off_stratum", None, 0.0)] * 8)
            original = (run / "worker/ledger.json").read_bytes()
            result = module.build(list(module.find_manifests([root])), "finite-symmetry", 4, 1, 4)
            model = result["evidence"]["methods"]["model"]
            self.assertEqual((model["proposed"], model["proposal_failures"], model["terminal"], model["distinct_identities"]), (12, 8, 4, 4))
            self.assertEqual(model["distinct_identities_per_slot"], 0.3333)
            self.assertEqual(result["allocation"], {"deterministic_slots": 3, "model_slots": 1})
            self.assertEqual((run / "worker/ledger.json").read_bytes(), original)

    def test_missing_contradictory_or_unattributed_accounting_cannot_change_allocation(self):
        module = _load_module()
        for damage in ("missing", "empty", "duplicate_ordinal", "unattributed", "mismatched_kind"):
            with self.subTest(damage=damage), tempfile.TemporaryDirectory() as root:
                _write_run(root, "d", "finite-symmetry", [(DET, POS, "D", 1.0)] * 4)
                run = _write_run(root, "m", "finite-symmetry", [(MOD, POS, "M%d" % i, 1.0) for i in range(4)] +
                                 [(MOD, "malformed_or_off_stratum", None, 0.0)])
                path = run / "worker/ledger.json"
                ledger = json.loads(path.read_bytes())
                if damage == "missing":
                    path.unlink()
                else:
                    if damage == "empty":
                        ledger["candidates"] = []
                    elif damage == "duplicate_ordinal":
                        ledger["candidates"][-1]["ordinal"] = 1
                    elif damage == "unattributed":
                        del ledger["candidates"][-1]["producer_kind"]
                    else:
                        ledger["candidates"][0]["producer_kind"] = DET
                    path.write_text(json.dumps(ledger), encoding="utf-8")
                result = module.build(list(module.find_manifests([root])), "finite-symmetry", 4, 1, 4)
                self.assertFalse(result["changed"])
                self.assertEqual(result["allocation"], {"deterministic_slots": 2, "model_slots": 2})
                self.assertIsNone(result["evidence"]["methods"]["model"]["distinct_identities_per_slot"])

    def test_incomparable_run_labels_do_not_drive_an_allocation(self):
        module = _load_module()
        with tempfile.TemporaryDirectory() as root:
            _write_run(root, "d", "finite-symmetry", [(DET, POS, "D", 1.0)] * 4)
            run = _write_run(root, "m", "finite-symmetry", [(MOD, POS, "M%d" % i, 1.0) for i in range(4)])
            path = run / "autotqft-dsh-run.json"
            document = json.loads(path.read_bytes())
            document["body"]["program"]["method_label"]["model"] = "different-control-label"
            path.write_text(json.dumps(document), encoding="utf-8")
            result = module.build(list(module.find_manifests([root])), "finite-symmetry", 4, 1, 4)
            self.assertFalse(result["changed"])
            self.assertTrue(any("incomparable" in reason for _, reason in result["evidence"]["skipped"]))

    def test_retries_and_python_cpu_are_not_free_in_equal_yield_comparisons(self):
        module = _load_module()
        for case in ("retry", "python_cpu"):
            with self.subTest(case=case), tempfile.TemporaryDirectory() as root:
                _write_run(root, "d", "finite-symmetry", [(DET, POS, "D%d" % i, 10.0) for i in range(4)])
                run = _write_run(root, "m", "finite-symmetry", [(MOD, POS, "M%d" % i, 1.0) for i in range(4)])
                path = run / "worker/ledger.json"
                ledger = json.loads(path.read_text())
                rows = []
                for validation in ledger["validations"]:
                    if case == "retry":
                        rows.append({**validation, "ordinal": len(rows) + 1, "outcome": "unresolved",
                                     "identity": None, "verifier_cpu_seconds": 100.0})
                    rows.append({**validation, "ordinal": len(rows) + 1,
                                 "cpu_seconds": 100.0 if case == "python_cpu" else 0.0})
                ledger["validations"] = rows
                original = json.dumps(ledger).encode()
                path.write_bytes(original)
                result = module.build(list(module.find_manifests([root])), "finite-symmetry", 4, 1, 4)
                model = result["evidence"]["methods"]["model"]
                self.assertEqual(result["allocation"], {"deterministic_slots": 3, "model_slots": 1})
                self.assertEqual((model["proposed"], model["validated"], model["terminal"], model["distinct_identities"]), (4, 4, 4, 4))
                self.assertEqual(model["validation_requests"], 8 if case == "retry" else 4)
                self.assertEqual(model["validation_cpu_seconds"], 404.0)
                self.assertEqual(model["verifier_cpu_seconds"], 404.0 if case == "retry" else 4.0)
                self.assertEqual(path.read_bytes(), original)

    def test_unknown_cpu_keeps_an_equal_yield_comparison_in_calibration(self):
        module = _load_module()
        for value in (None, -1.0, float("inf"), float("nan"), "1.0", True):
            with self.subTest(value=value), tempfile.TemporaryDirectory() as root:
                _write_run(root, "d", "finite-symmetry", [(DET, POS, "D%d" % i, 10.0) for i in range(4)])
                run = _write_run(root, "m", "finite-symmetry", [(MOD, POS, "M%d" % i, 1.0) for i in range(4)])
                path = run / "worker/ledger.json"
                ledger = json.loads(path.read_text())
                if value is None:
                    del ledger["validations"][0]["cpu_seconds"]
                else:
                    ledger["validations"][0]["cpu_seconds"] = value
                path.write_text(json.dumps(ledger))
                result = module.build(list(module.find_manifests([root])), "finite-symmetry", 4, 1, 4)
                self.assertFalse(result["changed"])
                self.assertIsNone(result["evidence"]["methods"]["model"]["validation_cpu_seconds"])
                self.assertEqual(result["evidence"]["methods"]["model"]["distinct_identities_per_slot"], 1.0)

    def test_final_candidate_disposition_is_not_inflated_by_retries(self):
        module = _load_module()
        with tempfile.TemporaryDirectory() as root:
            run = _write_run(root, "m", "finite-symmetry", [(MOD, POS, "M", 1.0)])
            path = run / "worker/ledger.json"
            ledger = json.loads(path.read_text())
            ledger["validations"].append({**ledger["validations"][0], "ordinal": 2,
                                          "outcome": "unresolved", "identity": None})
            ledger["candidates"][0]["outcome"] = "unresolved"
            path.write_text(json.dumps(ledger))
            manifest = run / module.MANIFEST
            document = json.loads(manifest.read_text())
            document["body"]["candidates"][0]["outcome"] = "unresolved"
            manifest.write_text(json.dumps(document))
            result = module.build([manifest], "finite-symmetry", 4, 1, 4)
            model = result["evidence"]["methods"]["model"]
            self.assertEqual((model["terminal"], model["distinct_identities"], model["validation_requests"]), (0, 0, 2))
            self.assertEqual(model["validation_cpu_seconds"], 2.0)
            # Contradictory history is not an allocation observation.
            ledger["validations"][1]["candidate_record_id"] = []
            path.write_text(json.dumps(ledger))
            result = module.build([manifest], "finite-symmetry", 4, 1, 4)
            self.assertFalse(result["evidence"]["methods"]["model"]["comparison_eligible"])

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
            latest["ordinal"] = 2
            ledger["candidates"].append(dict(ledger["candidates"][0], ordinal=2))
            ledger_path.write_text(json.dumps(ledger))
            manifest_path = run / module.MANIFEST
            document = json.loads(manifest_path.read_text())
            document["body"]["candidates"].append(dict(document["body"]["candidates"][0], ordinal=2))
            manifest_path.write_text(json.dumps(document))
            metrics, _ = module.observe([manifest_path], "symmetry")
            self.assertEqual(metrics["model"]["validation_cpu_seconds"], 9.0)
            self.assertEqual(metrics["model"]["verifier_cpu_seconds"], 4.0)
            self.assertEqual(metrics["model"]["proposed"], 2)
            self.assertEqual(metrics["model"]["validation_requests"], 2)
            self.assertEqual(metrics["model"]["distinct_identities"], 1)
            self.assertTrue(metrics["model"]["comparison_eligible"])


if __name__ == "__main__":
    unittest.main()
