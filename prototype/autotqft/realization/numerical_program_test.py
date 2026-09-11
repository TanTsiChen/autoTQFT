"""Physical execution, failure retention and access controls for the numerical role."""

from copy import deepcopy
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from autotqft.dshworker import Worker, WorkerRefused
from autotqft.lattice.expressions import load
from autotqft.realization import dense_reference as dense, numerical_program as numerical


ROOT = Path(__file__).resolve().parents[3]
EXAMPLES = ROOT / "harness/contracts/examples/lattice-v2"
POLICY = {"max_dimension": 256, "max_cells": 8, "max_runs": 3, "quality_tolerance": 1e-9}


class NumericalProgramTest(unittest.TestCase):
    def test_progress_keeps_numerical_residuals_and_subspace_counts_without_private_context(self):
        event = {'phase': 'block_ritz_iteration', 'iteration': 2,
                 'relative_residuals': [1e-3, 1e-8], 'candidates': [2, 5], 'stable_candidates': [2],
                 'passed': False, 'detail': 'PRIVATE_NATIVE_CONTEXT'}
        self.assertEqual(numerical.progress_event(event), {k: v for k, v in event.items() if k != 'detail'})
        invalid = numerical.progress_event({'phase': 'native_solver_progress',
            'candidate_energy': float('nan'), 'candidate_residual_norm': -1., 'kernel': 'PRIVATE_NATIVE_CONTEXT'})
        self.assertNotIn('candidate_energy', invalid)
        self.assertEqual(invalid['invalid_numeric_fields'], ['candidate_energy', 'candidate_residual_norm'])
        self.assertEqual(numerical.progress_event(invalid), invalid)

    def test_majorana_progress_preserves_counts_without_native_context(self):
        for phase in ("majorana_count_start", "majorana_count_sectors", "majorana_count_return", "majorana_count_failure"):
            result = numerical.progress_event({"phase": phase, "total": 32, "completed": 16,
                "single_particle_dimension": 8, "elapsed_seconds": .25, "detail": "PRIVATE_NATIVE_CONTEXT"})
            self.assertEqual(result["phase"], phase)
            self.assertEqual((result["completed"], result["total"]), (16, 32))
            self.assertEqual(result["single_particle_dimension"], 8)
            self.assertNotIn("detail", result)

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.source = self.root / "private-model.json"
        self.document = load(EXAMPLES / "binary-cell.json")
        self.document["id"] = "RESTRICTED_TARGET_CANARY"
        self.document["source_map"] = {"private_path": "RESTRICTED_SOURCE_CANARY"}
        self.source.write_bytes(numerical.encoded(self.document))
        numerical.prepare_task(self.source, self.root / "input", POLICY)
        self.worker = Worker(self.root / "run", "numerical-study", numerical_task=self.root / "input")

    def call(self, verb, **params):
        return self.worker.dispatch("numerical-study." + verb, params)

    def test_physical_plan_full_execution_and_frozen_analysis(self):
        self.assertEqual([p["name"] for p in self.worker.hello({})["programs"]], ["numerical-study"])
        p = self.call("plan", shape=[1, 1], reason="Finite input and complete-spectrum check.")
        self.assertEqual(p["dimension"], 4)
        result = self.call("run", plan=p["plan"])
        self.assertEqual(result["status"], "computed")
        raw = self.worker.numerical_session.resources[result["arrays"]["resource"]]
        arrays = np.load(io.BytesIO(raw), allow_pickle=False)
        reference = deepcopy(self.document)
        reference["instance"]["shape"] = [1, 1]
        expected = dense.solve(reference, max_dimension=4, tolerance=1e-9)
        np.testing.assert_array_equal(arrays["hamiltonian"], expected.matrix)
        np.testing.assert_allclose(arrays["energies"], expected.energies, atol=1e-12)
        record = self.call("analyze", observations="Complete finite results retained.",
                           limitations="One finite instance does not establish bulk physics.", next_questions="Size dependence.")
        self.assertEqual(record["status"], "frozen")
        for verb, args in (("plan", {"reason": "late"}), ("run", {"plan": "p0001"}),
                           ("analyze", {"observations": "replace", "limitations": "none", "next_questions": "none"})):
            with self.assertRaisesRegex(WorkerRefused, "frozen"):
                self.call(verb, **args)
        exported = b"\n".join(self.worker.numerical_session.resources.values())
        self.assertNotIn(b"RESTRICTED_TARGET_CANARY", exported)
        self.assertNotIn(b"RESTRICTED_SOURCE_CANARY", exported)
        self.assertEqual(json.loads(self.source.read_bytes()), self.document)

    def test_no_paths_indirect_references_or_other_role_calls(self):
        for key in (str(self.source), "../private-model.json", "file://" + str(self.source),
                    "inputs/../private-model.json", "inputs/%2e%2e/private-model.json", "inputs/category.json",
                    "inputs/model.json#/source_map", "worker/ledger.json"):
            with self.assertRaises(WorkerRefused) as caught:
                self.call("read", resource=key)
            self.assertNotIn(key, str(caught.exception))
        for method in ("finite-symmetry.propose", "lattice-proposal.read"):
            with self.assertRaisesRegex(WorkerRefused, "not served"):
                self.worker.dispatch(method, {})
        with self.assertRaises(WorkerRefused):
            self.call("plan", reason="unsupported code", code="open('private-model.json').read()")
        with self.assertRaises(WorkerRefused):
            self.call("plan", reason="unknown parameter", parameters={"target": 4})

    def test_progress_output_failure_preserves_complete_dense_results(self):
        plan = self.call("plan", shape=[1, 1], reason="Observation failure must not change science.")
        original = self.call("run", plan=plan["plan"])
        repeated = self.call("plan", shape=[1, 1], reason="Same physical input with unavailable progress output.")
        with patch("builtins.print", side_effect=BrokenPipeError("No progress reader")):
            observed_failure = self.call("run", plan=repeated["plan"])
        self.assertEqual(original["status"], "computed")
        self.assertEqual(observed_failure["status"], "computed")
        resources = self.worker.numerical_session.resources
        with np.load(io.BytesIO(resources[original["arrays"]["resource"]]), allow_pickle=False) as expected, \
                np.load(io.BytesIO(resources[observed_failure["arrays"]["resource"]]), allow_pickle=False) as actual:
            self.assertEqual(actual.files, expected.files)
            for name in actual.files:
                self.assertEqual(actual[name].dtype, expected[name].dtype)
                np.testing.assert_array_equal(actual[name], expected[name])

    def test_inputs_are_an_exact_catalogue_without_aliases_or_metadata(self):
        root = self.root / "input"
        (root / "category.json").write_text("{}")
        with self.assertRaisesRegex(ValueError, "only"):
            numerical.Session(self.root / "run", root)
        (root / "category.json").unlink()
        (root / "model.json").unlink()
        (root / "model.json").symlink_to(self.source)
        with self.assertRaisesRegex(ValueError, "regular"):
            numerical.Session(self.root / "run", root)
        (root / "model.json").unlink()
        (root / "model.json").hardlink_to(self.source)
        with self.assertRaisesRegex(ValueError, "regular"):
            numerical.Session(self.root / "run", root)
        (root / "model.json").unlink()
        (root / "model.json").write_bytes(self.source.read_bytes())
        with self.assertRaisesRegex(ValueError, "physical-only"):
            numerical.Session(self.root / "run", root)

    def test_snapshot_and_pagination_preserve_complete_input(self):
        session = self.worker.numerical_session
        (self.root / "input/model.json").write_text("{}")
        first = self.call("read", resource="inputs/model.json", characters=13)
        second = self.call("read", resource="inputs/model.json", offset=first["next_offset"], characters=100000)
        self.assertIsNone(second["next_offset"])
        self.assertEqual((first["text"] + second["text"]).encode(), session.resources["inputs/model.json"])

    def test_large_read_remains_complete_through_explicit_pages(self):
        content = "\x01" * (numerical.PAGE_CHARACTERS + 10)
        self.worker.numerical_session.store("long.txt", content.encode())
        first = self.call("read", resource="long.txt", characters=1000000)
        self.assertEqual(first["next_offset"], numerical.PAGE_CHARACTERS)
        self.assertLess(len(json.dumps(first).encode()), 50000)
        second = self.call("read", resource="long.txt", offset=first["next_offset"], characters=1000000)
        self.assertIsNone(second["next_offset"])
        self.assertEqual(first["text"] + second["text"], content)

    def test_inapplicable_budget_and_admitted_failures_remain_distinct(self):
        with self.assertRaisesRegex(WorkerRefused, "cell budget"):
            self.call("plan", shape=[1000000, 1000000], reason="Budget refusal before expansion.")
        for exception, status in ((dense.ReferenceUnavailable("unsupported reference"), "unavailable"),
                                  (dense.PhysicalCheckFailed("not Hermitian"), "physical_check_failed"),
                                  (dense.NumericalQualityFailed("bad eigenbasis"), "quality_failed")):
            plan = self.call("plan", reason="Typed failure retention control.")
            with patch.object(dense, "solve", side_effect=exception):
                result = self.call("run", plan=plan["plan"])
            self.assertEqual(result["status"], status)
        plan = self.call("plan", reason="Over session budget.")
        with self.assertRaisesRegex(WorkerRefused, "budget"):
            self.call("run", plan=plan["plan"])
        self.call("analyze", observations="All three attempts failed for separate reasons.",
                  limitations="No computed spectrum.", next_questions="Resolve the respective consumer failures.")
        analysis = json.loads(self.worker.numerical_session.resources["analysis.json"])
        self.assertEqual(len(analysis["runs"]), 3)

    def test_implementation_failure_is_retained_without_private_diagnostics(self):
        plan = self.call("plan", reason="Unexpected backend failure control.")
        with patch.object(dense, "solve", side_effect=RuntimeError(str(self.source))):
            result = self.call("run", plan=plan["plan"])
        self.assertEqual(result["status"], "implementation_failure")
        self.assertNotIn(str(self.source), json.dumps(result))
        self.call("analyze", observations="The only admitted attempt failed operationally.",
                  limitations="No spectrum was obtained.", next_questions="Repair the consumer.")
        analysis = json.loads(self.worker.numerical_session.resources["analysis.json"])
        self.assertEqual(analysis["runs"][0]["sha256"], result["sha256"])

    def test_dimension_refusal_precedes_assembly(self):
        plan = self.call("plan", shape=[4, 2], reason="Check applicability before matrix allocation.")
        self.assertEqual(plan["availability"], "dimension_budget_exceeded")
        with patch.object(dense, "solve", side_effect=AssertionError("must not solve")):
            result = self.call("run", plan=plan["plan"])
        self.assertEqual(result["status"], "unavailable")

    def test_policy_rejects_target_fields_and_nonfinite_numbers(self):
        for policy in ({**POLICY, "target_rank": 4}, {**POLICY, "quality_tolerance": float("inf")},
                       {**POLICY, "max_dimension": True}):
            with self.assertRaises(Exception):
                numerical.validate_policy(policy)

    def test_all_prefixes_preserve_final_missing_exterior(self):
        result = dense.spectral_prefixes({"energies": [0, 0.0001, 1, 2],
                                         "quality": {"ordered_energy_error_estimate": 1e-6}})
        rows = result["prefixes"]
        self.assertEqual([r["q"] for r in rows], [1, 2, 3, 4])
        self.assertEqual(rows[0]["splitting_plus_error"], 0)
        self.assertAlmostEqual(rows[1]["exterior_gap_minus_error"], 0.999898)
        self.assertIsNone(rows[-1]["exterior_gap"])
        self.assertFalse(rows[-1]["exterior_covered"])


if __name__ == "__main__":
    unittest.main()
