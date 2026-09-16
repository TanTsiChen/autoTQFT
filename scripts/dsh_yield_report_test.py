#!/usr/bin/env python3
"""Controls for the dsh yield report: grouping, counting, distinct identities, and denials."""

import importlib.util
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
    def test_groups_by_program_and_method_label_and_counts(self):
        module = _load_module()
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
                (run / "worker" / "ledger.json").write_text(json.dumps(ledger), encoding="utf-8")
            (runs / "not-a-run").mkdir()
            (runs / "not-a-run" / module.MANIFEST).write_text("{not json", encoding="utf-8")
            rows = module.report(list(module.find_manifests([root])))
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
        self.assertEqual(fs["validation_cpu_seconds"], 3.0)
        self.assertEqual(fs["validation_cpu_per_terminal_positive"], 1.5)
        self.assertEqual(fs["reasoning_effort"], "high")
        other = by_key[("finite-symmetry", "other")]
        self.assertEqual(other["terminal_positive"], 0)
        self.assertIsNone(other["verifier_cpu_per_terminal_positive"])
        self.assertIsNone(other["validation_cpu_per_terminal_positive"])
        self.assertEqual(other["reasoning_effort"], "-")
        table = module.render(rows)
        self.assertIn("| finite-symmetry | relay-test | gpt-x | high | 1 | 3 |", table)
        self.assertEqual(fs["feedback_round_count"], 1)
        self.assertIn("authority: none", table)

    def test_example_manifest_is_a_valid_input(self):
        module = _load_module()
        rows = module.report([EXAMPLE])
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["runs"], 1)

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
                                 [_candidate(1, positive)], 4.0)
            for has_total in (False, True):
                if has_total:
                    document["body"]["terminal"]["validation_cpu_seconds"] = 18.0
                path.write_text(json.dumps(document))
                original = path.read_bytes()
                row = module.report([path])[0]
                self.assertEqual(row["validation_cpu_seconds"], 18.0)
                self.assertEqual(row["validation_cpu_per_terminal_positive"], 18.0)
                self.assertEqual(row["verifier_cpu_seconds"], 4.0)
                self.assertEqual(path.read_bytes(), original)


if __name__ == "__main__":
    unittest.main()
