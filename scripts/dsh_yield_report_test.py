#!/usr/bin/env python3
"""Controls for the dsh yield report: grouping, counting, distinct identities, and denials."""

import copy
import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import tempfile
import unittest


HERE = os.path.dirname(os.path.abspath(__file__))
MODULE_PATH = os.path.join(HERE, "dsh_yield_report.py")
EXAMPLE = os.path.join(HERE, "..", "integrations", "dsh", "contracts", "examples", "v4_s1_fake_provider.autotqft-dsh-run.json")


def _load_module():
    spec = importlib.util.spec_from_file_location("dsh_yield_report_under_test", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _manifest(program, model, effort, validations, candidates, cpu, state="completed", feedback=1):
    with open(EXAMPLE, encoding="utf-8") as handle:
        document = json.load(handle)
    body = document["body"]
    body["program"]["name"] = program
    body["program"]["method_label"].update({"program": program, "model": model, "route": "relay-test", "feedback_round_count": feedback})
    body["dsh"]["model"] = model
    body["dsh"]["reasoning_effort"] = effort
    body["validation_requests"] = validations
    allowed = [request for request in validations if request["policy_decision"] == "allow"]
    for request in allowed:
        request["cpu_seconds"] += cpu / len(allowed)
    body["candidates"] = candidates
    body["terminal"]["state"] = state
    body["terminal"]["verifier_cpu_seconds"] = cpu
    return document


def _validation(ordinal, outcome, decision="allow"):
    return {"ordinal": ordinal, "candidate_record_id": "theory-candidate-sha256:" + ("%064x" % ordinal), "requested_by": "model",
            "stage": "verification", "outcome": outcome, "seconds": 1.0, "cpu_seconds": 1.0, "policy_decision": decision}


def _candidate(ordinal, outcome, reference=None):
    return {"ordinal": ordinal, "candidate_record_id": "theory-candidate-sha256:" + ("%064x" % ordinal),
            "artifact": "candidates/%04d-candidate.json" % ordinal, "outcome": outcome,
            "identity": {"status": "distinct" if reference else "not_computed", "retained_root_reference": reference}}


class DshYieldReportTest(unittest.TestCase):
    def test_complete_proof_without_identity_counts_validity_not_distinctness(self):
        module = _load_module()
        with tempfile.TemporaryDirectory() as root:
            candidate = _candidate(1, "verifier_positive")
            candidate.update(candidate_record_id="complete-input:1", artifact="candidates/0001-input.json")
            candidate["identity"]["retained_root_reference"] = "receipt-id"
            validation = dict(_validation(1, "verifier_positive"), candidate_record_id="complete-input:1",
                              verification_proved=True, complete_verification_root="verification/0001")
            document = _manifest("method-development", "test", "max", [validation], [candidate], 0.0)
            path = Path(root) / module.MANIFEST
            path.write_text(json.dumps(document))
            row, = module.report([path])["groups"]
            self.assertEqual((row["terminal_positive"], row["distinct_identities"], row["unresolved"]), (1, 0, 0))

    def test_cli_discloses_preterminal_and_invalid_manifests_without_zero_cost(self):
        module = _load_module()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ("complete", "preterminal", "invalid", "web"):
                (root / name).mkdir()
            (root / "complete" / module.MANIFEST).write_text(json.dumps(_manifest("finite-symmetry", "test", "max", [], [], 0.0)))
            (root / "preterminal/launch.json").write_text(json.dumps({"mode": "run", "program": "finite-symmetry"}))
            (root / "invalid" / module.MANIFEST).write_text("{")
            (root / "web/launch.json").write_text(json.dumps({"mode": "web", "program": "finite-symmetry"}))
            original = {p: p.read_bytes() for p in root.rglob("*.json")}
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                self.assertEqual(module.main([str(root), "--json"]), 0)
            report = json.loads(output.getvalue())
            self.assertEqual(report.get("selected_run_count"), 3)
            self.assertFalse(report["manifest_intake_complete"])
            self.assertEqual(sum(row["runs"] for row in report["groups"]), 1)
            self.assertEqual({row["reason"] for row in report["unaccounted_runs"]},
                             {"missing terminal run manifest", "not a run manifest"})
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                self.assertEqual(module.main([str(root)]), 0)
            self.assertIn("missing terminal run manifest", output.getvalue())
            self.assertIn("not a run manifest", output.getvalue())
            self.assertIn("unknown, not zero", output.getvalue())
            self.assertTrue(all(p.read_bytes() == data for p, data in original.items()))
            self.assertFalse((root / "preterminal" / module.MANIFEST).exists())

    def test_groups_by_program_and_method_label_and_counts(self):
        module = _load_module()
        sample = _manifest("finite-symmetry", "gpt-x", "high", [], [], 0.0)["body"]
        label = sample["program"]["method_label"]
        label["configured_tools"] = ["validate", "propose"]
        original_key = module.group_key(sample)
        label["configured_tools"].reverse()
        self.assertEqual(module.group_key(sample), original_key)
        self.assertEqual(original_key[-1], ("propose", "validate"))
        label["configured_tools"].append("feedback")
        self.assertNotEqual(module.group_key(sample), original_key)
        with tempfile.TemporaryDirectory() as root:
            runs = Path(root) / "runs"
            positive = "verifier_positive_identity_terminal"
            specs = [
                ("a", "finite-symmetry", "gpt-x", "high", [_validation(1, positive)], [_candidate(1, positive, "r1")], 30.0, ["SP2-1"]),
                ("b", "finite-symmetry", "gpt-x", "high", [_validation(1, positive), _validation(2, "budget_exhausted", "deny")], [_candidate(1, positive, "r2"), _candidate(2, "proposed")], 28.0, ["SP2-1"]),
                ("c", "finite-symmetry", "gpt-x", "high", [_validation(1, "verifier_rejection")], [_candidate(1, "verifier_rejection")], 5.0, []),
                ("d", "stacking", "gpt-x", "high", [_validation(1, positive)], [_candidate(1, positive, "r3")], 100.0, ["SP2-9"]),
                ("e", "finite-symmetry", "other", None, [], [_candidate(1, "proposed")], 0.0, []),
            ]
            for name, program, model, effort, validations, candidates, cpu, ids in specs:
                run = runs / name
                (run / "worker").mkdir(parents=True)
                (run / module.MANIFEST).write_text(json.dumps(_manifest(program, model, effort, validations, candidates, cpu)), encoding="utf-8")
                ledger = {"validations": [{"outcome": positive, "identity": {"id": i}} for i in ids]}
                if name == "a":
                    ledger["fusion_comparisons"] = [
                        {"outcome":"EQUIVALENT", "cpu_seconds":1.0, "native_cpu_seconds":4.0},
                        {"outcome":"DISTINCT", "cpu_seconds":2.0, "native_cpu_seconds":8.0},
                        {"outcome":"unresolved", "cpu_seconds":3.0, "native_cpu_seconds":12.0}]
                if name == "b":
                    ledger["matrix_comparisons"] = []
                (run / "worker" / "ledger.json").write_text(json.dumps(ledger), encoding="utf-8")
            (runs / "not-a-run").mkdir()
            (runs / "not-a-run" / module.MANIFEST).write_text("{not json", encoding="utf-8")
            summary = module.report(list(module.find_manifests([root])))
            rows = summary["groups"]
        by_key = {(r["program"], r["model"]): r for r in rows}
        self.assertEqual(set(by_key), {("finite-symmetry", "gpt-x"), ("stacking", "gpt-x"), ("finite-symmetry", "other")})
        fs = by_key[("finite-symmetry", "gpt-x")]
        self.assertEqual(fs["runs"], 3)
        self.assertEqual(fs["candidates"], 4)
        self.assertEqual(fs["validation_requests"], 3)
        self.assertEqual(fs["validation_denials"], 1)
        self.assertEqual(fs["terminal_positive"], 2)
        self.assertEqual(fs["verifier_rejections"], 1)
        self.assertEqual(fs["distinct_identities"], 1)
        self.assertEqual(fs["verifier_cpu_seconds"], 63.0)
        self.assertEqual(fs["verifier_cpu_per_terminal_positive"], 31.5)
        self.assertEqual(fs["validation_cpu_seconds"], 66.0)
        self.assertEqual(fs["validation_cpu_per_terminal_positive"], 33.0)
        self.assertEqual(fs["matrix_comparisons"], 3)
        self.assertEqual(fs["matrix_comparison_cpu_seconds"], 30.0)
        self.assertEqual(fs["matrix_comparison_outcomes"], {"EQUIVALENT":1,"DISTINCT":1,"unresolved":1})
        self.assertEqual(fs["reasoning_effort"], "high")
        other = by_key[("finite-symmetry", "other")]
        self.assertEqual(other["terminal_positive"], 0)
        self.assertIsNone(other["verifier_cpu_per_terminal_positive"])
        self.assertIsNone(other["validation_cpu_per_terminal_positive"])
        self.assertEqual(other["reasoning_effort"], "-")
        table = module.render(summary)
        self.assertIn("| finite-symmetry | relay-test | gpt-x | high | 1 | 3 |", table)
        self.assertEqual(fs["feedback_round_count"], 1)
        self.assertIn("authority: none", table)
        self.assertFalse(fs["proposal_accounting_complete"])
        self.assertIsNone(fs["proposal_occurrences"])

    def test_generated_method_versions_are_attributed_from_the_worker_ledger(self):
        module = _load_module()
        positive = "verifier_positive_identity_terminal"
        with tempfile.TemporaryDirectory() as root:
            run = Path(root) / "run"
            (run / "worker").mkdir(parents=True)
            (run / module.MANIFEST).write_text(json.dumps(_manifest("method-development", "gpt-x", "high", [_validation(1, positive)], [_candidate(1, positive, "r1")], 1.0)), encoding="utf-8")
            cid = lambda n: "theory-candidate-sha256:" + ("%064x" % n)
            ledger = {
                "candidates": [{"candidate_record_id": cid(1), "ruleset": "dsh-generated-method@v1:m@v1"},
                               {"candidate_record_id": cid(2), "ruleset": "dsh-generated-method@v1:m@v1"},
                               {"candidate_record_id": cid(3), "ruleset": "dsh-generated-method@v1:m@v2"},
                               {"candidate_record_id": cid(4), "ruleset": "dsh-reused-generated-method@v1:m@v2"}],
                "validations": [
                    {"candidate_record_id": cid(1), "outcome": "verifier_rejection", "stage": "verification",
                     "verification_outcome": "DISPROVED", "verification_receipt_id": "original-receipt",
                     "complete_verification_root": "verification/0001",
                     "reason": "the exact pentagon equation fails", "cpu_seconds": 0.75, "verifier_cpu_seconds": 0.5},
                    {"candidate_record_id": cid(2), "outcome": "verifier_rejection", "stage": "completion",
                     "reason": "FiniteSymmetryCompletionRejected: parameter bytes changed", "cpu_seconds": 1.25, "verifier_cpu_seconds": 0.0},
                    {"candidate_record_id": cid(3), "outcome": positive, "identity": {"id": "SP2-a"}, "cpu_seconds": 3.0, "verifier_cpu_seconds": 0.0},
                    {"candidate_record_id": cid(4), "outcome": positive, "identity": {"id": "SP2-a"}, "verifier_cpu_seconds": 1.0}],
                "method_development": {
                    "versions": [{"name": "m", "version": 1},
                                 {"name": "m", "version": 2}],
                    "reuses": [{"reuse_of": "other:m@v2", "name": "m", "version": 2, "method_root": "other", "inputs": 1},
                               {"reuse_of": "third:m@v2", "name": "m", "version": 2, "method_root": "third", "inputs": 1}],
                    "experiments": [
                        {"name": "m", "version": 1, "reference": "v0001/0001", "classification": "candidate_written", "candidate_record_id": cid(1), "reuse_of": None},
                        {"name": "m", "version": 1, "reference": "v0001/0002", "classification": "candidate_written", "candidate_record_id": cid(2), "reuse_of": None},
                        {"name": "m", "version": 1, "reference": "v0001/0003", "classification": "implementation_failure", "candidate_record_id": None, "reuse_of": None},
                        {"name": "m", "version": 2, "reference": "v0002/0001", "classification": "candidate_written", "candidate_record_id": cid(3), "reuse_of": None},
                        {"name": "m", "version": 2, "reference": "v0002/0002", "classification": "resource_stop", "candidate_record_id": None, "reuse_of": None},
                        {"name": "m", "version": 2, "reference": "v0002/0001", "classification": "candidate_written", "candidate_record_id": cid(4), "reuse_of": "other:m@v2"},
                        {"name": "m", "version": 2, "reference": "v0002/0001", "classification": "resource_stop", "candidate_record_id": None, "reuse_of": "third:m@v2"}],
                    "diagnoses": [{"name": "m", "reference": "v0001/0001", "reuse_of": None, "cpu_seconds": 0.25}],
                },
            }
            (run / "worker" / "ledger.json").write_text(json.dumps(ledger), encoding="utf-8")
            rows = module.method_report(list(module.find_manifests([root])))
            original = copy.deepcopy(ledger["validations"][0])
            prose = "rejected (receipt outcome DISPROVED)"
            controls = [(dict(original, reason=reason), 1, 1, 0)
                        for reason in ("", None, prose, "different human wording")]
            controls += [(dict(original, reason=prose, **{field: value}), 0, 2, 0)
                         for field in ("verification_outcome", "verification_receipt_id", "complete_verification_root")
                         for value in (None, "")]
            controls += [(dict(original, reason=prose, verification_outcome="INPUT_INVALID"), 0, 2, 0),
                         (dict(original, reason=prose, stage="completion"), 0, 2, 0),
                         (dict(original, reason=prose, outcome="unresolved"), 0, 1, 1)]
            for record, counterexamples, rejections, unresolved in controls:
                with self.subTest(record=record):
                    ledger["validations"][0] = record
                    raw = json.dumps(ledger).encode()
                    (run / "worker" / "ledger.json").write_bytes(raw)
                    checked = module.method_report([run / module.MANIFEST])
                    row = next(r for r in checked if r["ruleset"] == "dsh-generated-method@v1:m@v1")
                    self.assertEqual((row["counterexamples"], row["contract_rejections"], row["unresolved"]),
                                     (counterexamples, rejections, unresolved))
                    self.assertEqual((row["experiments"], row["candidates"], row["failed_executions"]), (3, 2, 1))
                    self.assertEqual((row["validation_cpu_seconds"], row["verifier_cpu_seconds"]), (2.5, 0.5))
                    self.assertEqual((run / "worker" / "ledger.json").read_bytes(), raw)
            for status in ("unsupported", "unresolved"):
                ledger["validations"][0] = dict(original, outcome=status, stage="identity",
                                                verification_proved=True, verification_outcome="PROVED")
                raw = json.dumps(ledger).encode()
                (run / "worker" / "ledger.json").write_bytes(raw)
                checked = module.method_report([run / module.MANIFEST])
                row = next(r for r in checked if r["ruleset"] == "dsh-generated-method@v1:m@v1")
                self.assertEqual((row["complete_verified_identity_unresolved"], row["terminal_positive"],
                                  row["distinct_identities"], row["counterexamples"]), (1, 0, 0, 0))
                self.assertEqual(sum(row[c] for c in module.OUTCOME_COLUMNS), row["candidates"])
                self.assertEqual((run / "worker" / "ledger.json").read_bytes(), raw)
            ledger["validations"][0] = original
            # A missing or invalid parent/child/diagnostic measurement must
            # not give a method an apparently free validation or diagnosis.
            for field in ("cpu_seconds", "verifier_cpu_seconds", "diagnostic_cpu_seconds"):
                for value in (None, -1, True, "1", float("nan"), float("inf"), 10**400):
                    with self.subTest(field=field, value=value):
                        ledger["validations"][3].update(cpu_seconds=0.5, verifier_cpu_seconds=1.0)
                        ledger["method_development"]["diagnoses"][0]["cpu_seconds"] = 0.25
                        if field == "diagnostic_cpu_seconds":
                            ledger["method_development"]["diagnoses"][0]["cpu_seconds"] = value
                        else:
                            ledger["validations"][3][field] = value
                        (run / "worker" / "ledger.json").write_text(json.dumps(ledger), encoding="utf-8")
                        checked = module.method_report([run / module.MANIFEST])
                        ruleset = "dsh-generated-method@v1:m@v1" if field == "diagnostic_cpu_seconds" else "dsh-reused-generated-method@v1:m@v2"
                        row = next(r for r in checked if r["ruleset"] == ruleset and r["source"] != "third:m@v2")
                        self.assertIsNone(row["diagnostic_cpu_seconds" if field == "diagnostic_cpu_seconds" else "validation_cpu_seconds"])
                        if field == "verifier_cpu_seconds":
                            self.assertIsNone(row["verifier_cpu_seconds"])
            ledger["method_development"]["experiments"].append({"name":"m", "version":2,
                "classification":"research_report", "reuse_of":None, "candidate_record_id":None})
            raw = json.dumps(ledger).encode()
            (run / "worker" / "ledger.json").write_bytes(raw)
            analysed = next(r for r in module.method_report([run / module.MANIFEST])
                            if r["ruleset"] == "dsh-generated-method@v1:m@v2")
            self.assertEqual((analysed["experiments"], analysed["research_reports"],
                              analysed["failed_executions"], analysed["candidates"]), (3,1,1,1))
            self.assertEqual((run / "worker" / "ledger.json").read_bytes(), raw)
        by_ruleset = {(r["ruleset"], r["source"]): r for r in rows}
        self.assertEqual(set(by_ruleset), {("dsh-generated-method@v1:m@v1", "own"), ("dsh-generated-method@v1:m@v2", "own"),
                                           ("dsh-reused-generated-method@v1:m@v2", "other:m@v2"), ("dsh-reused-generated-method@v1:m@v2", "third:m@v2")})
        by_ruleset = {key[0]: row for key, row in by_ruleset.items() if key[1] != "third:m@v2"}
        self.assertEqual(module.candidate_outcome([{"outcome": positive}, {"outcome": "verifier_rejection", "stage": "completion", "reason": "x"}])[0], "contract_rejection")
        v1 = by_ruleset["dsh-generated-method@v1:m@v1"]
        self.assertEqual((v1["experiments"], v1["failed_executions"], v1["candidates"]), (3, 1, 2))
        self.assertEqual((v1["counterexamples"], v1["contract_rejections"], v1["terminal_positive"]), (1, 1, 0))
        self.assertEqual(v1["experiment_classes"], {"candidate_written": 2, "implementation_failure": 1})
        self.assertEqual(v1["diagnostic_cpu_seconds"], 0.25)
        self.assertEqual(v1["validation_cpu_seconds"], 2.5)
        self.assertEqual(v1["verifier_cpu_seconds"], 0.5)
        self.assertNotIn("qualified_runs", v1)
        self.assertNotIn("version_id", v1)
        v2 = by_ruleset["dsh-generated-method@v1:m@v2"]
        self.assertEqual(v2["validation_cpu_seconds"], 3.0)
        self.assertEqual(v2["verifier_cpu_seconds"], 0.0)
        reused = by_ruleset["dsh-reused-generated-method@v1:m@v2"]
        self.assertIsNone(reused["validation_cpu_seconds"])
        self.assertEqual(reused["verifier_cpu_seconds"], 1.0)
        self.assertIn("validation_cpu_seconds", module.render_methods(rows))
        self.assertEqual((v2["terminal_positive"], v2["distinct_identities"], v2["failed_executions"], v2["verifier_cpu_seconds"]), (1, 1, 1, 0.0))
        reused = by_ruleset["dsh-reused-generated-method@v1:m@v2"]
        self.assertEqual((reused["terminal_positive"], reused["distinct_identities"], reused["runs"]), (1, 1, 1))
        self.assertEqual((reused["source"], v2["source"]), ("other:m@v2", "own"))
        table = module.render_methods(rows)
        self.assertIn("| dsh-generated-method@v1:m@v1 | run | own | 1 | 3 | 1 | 0 | 2 | 0 | 0 | 1 | 1 |", table)
        # A second run with a different implementation under the same name and number stays a separate row.
        with tempfile.TemporaryDirectory() as root:
            for run_name in ("one", "two"):
                run = Path(root) / run_name
                (run / "worker").mkdir(parents=True)
                (run / module.MANIFEST).write_text(json.dumps(_manifest("method-development", "gpt-x", "high", [], [], 0.0)), encoding="utf-8")
                ledger = {"candidates": [], "validations": [],
                          "method_development": {"versions": [{"name": "m", "version": 1}],
                                                 "experiments": [{"name": "m", "version": 1, "reference": "v0001/0001", "classification": "resource_stop", "candidate_record_id": None, "reuse_of": None}],
}}
                (run / "worker" / "ledger.json").write_text(json.dumps(ledger), encoding="utf-8")
            rows = module.method_report(list(module.find_manifests([root])))
            self.assertEqual(len(rows), 2)
            self.assertEqual({r["run"] for r in rows}, {"one", "two"})

    def test_example_manifest_is_a_valid_input(self):
        module = _load_module()
        rows = module.report([EXAMPLE])["groups"]
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["runs"], 1)

    def test_complete_occurrences_include_failures_and_preserve_unknown_old_method_labels(self):
        module = _load_module()
        with tempfile.TemporaryDirectory() as root:
            run = Path(root)
            (run / "worker").mkdir()
            first, second = _candidate(1, "proposed"), _candidate(3, "proposed")
            first["producer_kind"], second["producer_kind"] = "deterministic_enumerator", "untrusted_worker"
            candidates = [first, second]
            ledger = {"candidates": [first,
                {"ordinal": 2, "outcome": "malformed_or_off_stratum", "producer_kind": "untrusted_worker"},
                second, {"ordinal": 4, "outcome": "unresolved"}], "validations": []}
            manifest = run / module.MANIFEST
            manifest.write_text(json.dumps(_manifest("finite-symmetry", "gpt-x", "high", [], candidates, 0.0)), encoding="utf-8")
            (run / "worker/ledger.json").write_text(json.dumps(ledger), encoding="utf-8")
            original = (run / "worker/ledger.json").read_bytes()
            row = module.report([manifest])["groups"][0]
            self.assertTrue(row["proposal_accounting_complete"])
            self.assertEqual((row["candidates"], row["proposal_occurrences"], row["proposal_failures"]), (2, 4, 2))
            self.assertEqual((row["deterministic_occurrences"], row["model_occurrences"], row["unattributed_occurrences"]), (1, 2, 1))
            self.assertEqual((row["terminal_positive"], row["distinct_identities"]), (0, 0))
            self.assertEqual((run / "worker/ledger.json").read_bytes(), original)
            for broken in (None, {}, {"candidates": []}, {"candidates": [first, first]},
                           {"candidates": [dict(first, outcome="verifier_positive_identity_terminal"), *ledger["candidates"][1:]]}):
                self.assertIsNone(module.proposal_occurrences(json.loads(manifest.read_bytes())["body"], broken))

    def test_all_allowed_request_cpu_includes_retries_and_preserves_missing_measurements(self):
        module = _load_module()
        with tempfile.TemporaryDirectory() as root:
            manifest = Path(root) / module.MANIFEST
            requests = [_validation(1, "unresolved"), _validation(2, module.TERMINAL_POSITIVE),
                        _validation(3, "budget_exhausted", "deny")]
            requests[1]["candidate_record_id"] = requests[0]["candidate_record_id"]
            document = _manifest("finite-symmetry", "gpt-x", "high", requests,
                                 [_candidate(1, module.TERMINAL_POSITIVE)], 20.0)
            manifest.write_text(json.dumps(document))
            row = module.report([manifest])["groups"][0]
            self.assertEqual((row["validation_requests"], row["validation_denials"], row["terminal_positive"]), (2, 1, 1))
            self.assertEqual(row["validation_cpu_seconds"], 22.0)
            del document["body"]["validation_requests"][0]["cpu_seconds"]
            manifest.write_text(json.dumps(document))
            original = manifest.read_bytes()
            self.assertIsNone(module.report([manifest])["groups"][0]["validation_cpu_seconds"])
            self.assertEqual(manifest.read_bytes(), original)

    def test_original_python_and_mixed_request_costs_do_not_add_terminal_cpu_again(self):
        module = _load_module()
        positive = "verifier_positive_identity_terminal"
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / module.MANIFEST
            requests = [_validation(1, positive), _validation(2, "unresolved"),
                        _validation(3, "budget_exhausted", "deny")]
            requests[0]["cpu_seconds"] = 11.0  # Python-only completed validation.
            requests[1]["cpu_seconds"] = 7.0   # Parent 3 plus child 4.
            requests[2]["cpu_seconds"] = 0.0
            document = _manifest("symmetry", "test", "max", requests,
                                 [_candidate(1, positive)], 0.0)
            document["body"]["terminal"]["verifier_cpu_seconds"] = 4.0
            for has_total in (False, True):
                if has_total:
                    document["body"]["terminal"]["validation_cpu_seconds"] = 18.0
                path.write_text(json.dumps(document))
                original = path.read_bytes()
                row = module.report([path])["groups"][0]
                self.assertEqual(row["validation_cpu_seconds"], 18.0)
                self.assertEqual(row["validation_cpu_per_terminal_positive"], 18.0)
                self.assertEqual(row["verifier_cpu_seconds"], 4.0)
                self.assertEqual(path.read_bytes(), original)


if __name__ == "__main__":
    unittest.main()
