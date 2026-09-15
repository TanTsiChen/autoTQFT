"""Historical request receiving preserves bytes without inheriting pass authority."""

from copy import deepcopy
import json
import unittest

from autotqft.realization import symbolic_evidence as evidence
from autotqft.realization.lattice_task import binding, json_text


def encoded(value):
    return json_text(value).encode()


def receipt(operation, *, extra=None):
    """A transport fixture, not a mathematical verification fixture."""
    request = {"operation": operation, "domain": {}, "problem": {}}
    request["problem"].update(extra or {})
    execution = {"status": "completed"}
    result = {"status": "fixture_only", "execution": execution}
    subject = binding(b"controlled subject")
    source = b"# Retained source is evidence, never executed by the reader.\n"
    source_bindings = {"driver.jl": binding(source)}
    report = {"subject": {"subject_binding": subject, "request_binding": binding(encoded(request))},
        "checker": {"name": "transport fixture", "source_binding": binding(encoded(source_bindings))},
        "phase_assessment": "not_assessed", "checks": [{"id": "fixture", "area": "physical_constraint",
        "status": "passed", "claim": "historical fixture label", "scope": "transport only", "findings": result}]}
    payloads = {"request.json": encoded(request), "result.json": encoded(result),
        "check.json": encoded(report), "checker-sources.json": encoded(source_bindings),
        "backend/request.json": encoded(request), "backend/output-result.json": encoded({"status": "fixture_only"}),
        "backend/driver.jl": source}
    resources = {"research/0001/" + name: raw for name, raw in payloads.items()}
    refs = [{"resource": key, **binding(raw)} for key, raw in resources.items()]
    record = {"operation": "symbolic_check", "subject_binding": subject,
              "request_binding": binding(encoded(request)), "files": refs}
    return record, resources, subject, report


class SymbolicEvidenceTest(unittest.TestCase):
    def test_old_pass_and_scope_defect_are_separate_and_original_bytes_survive(self):
        for operation in ("stabilizers", "transform", "quadratic", "decompose", "projected_paths"):
            record, resources, subject, report = receipt(operation, extra={"relations": [{"left": 1, "right": 0}]})
            original = deepcopy(resources)
            self.assertEqual(evidence.read_check(record, resources, subject), report)
            audit = evidence.audit_check(record, resources)
            self.assertEqual(audit["status"], "scope_defect")
            self.assertIn("relations", audit["defects"][0])
            self.assertEqual(resources, original)

    def test_integrity_failure_is_not_hidden_by_narrative_audit(self):
        record, resources, subject, _ = receipt("check")
        key = "research/0001/backend/output-result.json"
        resources[key] = encoded({"status": "different_output"})
        with self.assertRaises(ValueError):
            evidence.read_check(record, resources, subject)
        # Even rebinding a substituted output cannot change the original report.
        next(ref for ref in record["files"] if ref["resource"] == key).update(binding(resources[key]))
        with self.assertRaisesRegex(ValueError, "original Julia mathematical output"):
            evidence.read_check(record, resources, subject)

    def test_no_detected_defect_does_not_requalify_historical_mathematics(self):
        record, resources, subject, report = receipt("projected_paths")
        self.assertEqual(evidence.read_check(record, resources, subject), report)
        audit = evidence.audit_check(record, resources)
        self.assertEqual(audit["status"], "not_requalified")
        self.assertTrue(any("complete effective Hamiltonian" in value for value in audit["limitations"]))
        self.assertEqual(audit["defects"], [])


if __name__ == "__main__":
    unittest.main()
