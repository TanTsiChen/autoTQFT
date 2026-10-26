"""Bounded D qualification: independent full spectra and adversarial omissions."""

from copy import deepcopy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from scipy import sparse

from autotqft.lattice.expressions import DefinitionError, load
from autotqft.lattice.interpretation_test import square_source
from autotqft.lattice.model import InterpretedModel
from autotqft.realization import dense_reference as dense, low_energy as low
from autotqft.realization import observables as obs
from autotqft.lattice.numerical_input import prepare_numerical_input


ROOT = Path(__file__).resolve().parents[3]
EXAMPLES = ROOT / "harness/contracts/examples/lattice-v2"
MEMORY = 512 * 2**20
OPTIONS = dict(initial_count=2, max_count=12, memory_bytes=MEMORY,
               coverage_memory_bytes=256 * 2**20, tolerance=1e-8)


def physical(name):
    return prepare_numerical_input(load(EXAMPLES / (name + ".json")))


class LowEnergyTest(unittest.TestCase):
    def test_sparse_action_matches_complete_and_independent_graded_formula(self):
        for name in ("binary-cell", "square-fermion", "edge-qubits"):
            with self.subTest(model=name):
                document = physical(name)
                original = deepcopy(document)
                result = low.solve(document, **OPTIONS)
                complete = dense.solve(document, max_dimension=256, tolerance=1e-8)
                np.testing.assert_allclose(result.matrix.toarray(), complete.matrix, atol=1e-14)
                np.testing.assert_allclose(result.energies, complete.energies[:len(result.energies)], atol=1e-8)
                self.assertEqual(result.quality["coverage"], "numerically_checked_lowest_prefix")
                self.assertEqual(result.window["status"], "ready")
                self.assertLess(len(result.energies), result.model.dimension)
                self.assertEqual(document, original)
                json.dumps(result.summary(), allow_nan=False)
                if name == "square-fermion":
                    basis = list(result.model.full_basis())
                    rows = {ket: i for i, ket in enumerate(basis)}
                    expected = np.zeros((64, 64), dtype=complex)
                    for j, ket in enumerate(basis):
                        for bra, value in square_source(ket).items():
                            expected[rows[bra], j] = complex(value)
                    np.testing.assert_allclose(result.matrix.toarray(), expected, atol=1e-14)

    def test_actual_block_solver_recovers_degeneracy_by_window_growth(self):
        result = low.solve(physical("edge-qubits"), **OPTIONS)
        self.assertEqual([a["requested_count"] for a in result.attempts], [2, 4, 8])
        self.assertTrue(all(a["method"] == "scipy.sparse.linalg.lobpcg_block" for a in result.attempts))
        self.assertEqual(result.window["allocated_candidates"], [4])
        self.assertTrue(result.quality["index_guard"]["algorithm_independent_of_eigenvectors"])
        full = dense.solve(physical("edge-qubits"), max_dimension=256, tolerance=1e-8)
        actual, expected = result.states[:, :4], full.states[:, :4]
        np.testing.assert_allclose(actual @ actual.conj().T, expected @ expected.conj().T, atol=1e-8)
        records = low.observe(result, max_probe_elements=10**6)
        json.dumps(records, allow_nan=False)
        old = obs.local_diagnostics(full, [4])
        a, b = records["local"]["manifolds"][0], old["manifolds"][0]
        self.assertAlmostEqual(a["maximum_onsite_scalar_deviation"], b["maximum_onsite_scalar_deviation"], places=7)
        # Compare entire projected matrices after the independently determined
        # within-manifold basis rotation, not just their diagonal entries.
        rotation = expected.conj().T @ actual
        for x, y in zip(a["onsite"], b["onsite"]):
            decode = lambda row: np.array(row["real"]) + 1j * np.array(row["imaginary"])
            np.testing.assert_allclose(decode(x["projected_matrix"]),
                                       rotation.conj().T @ decode(y["projected_matrix"]) @ rotation, atol=1e-8)
        np.testing.assert_allclose([x["connected"] for x in a["connected_correlations"]],
                                   [x["connected"] for x in b["connected_correlations"]], atol=1e-8)
        self.assertIsNone(records["entanglement"]["gamma"])

    def test_partial_state_entanglement_agrees_for_unique_ground(self):
        document = physical("square-fermion")
        result = low.solve(document, **OPTIONS)
        full = dense.solve(document, max_dimension=64, tolerance=1e-8)
        self.assertGreater(full.energies[1] - full.energies[0], 1e-4)
        a = obs.ordinary_entanglement(result, [1])
        b = obs.ordinary_entanglement(full, [1])
        for x, y in zip(a["regions"], b["regions"]):
            np.testing.assert_allclose(x["states"][0]["schmidt_probabilities"],
                                       y["states"][0]["schmidt_probabilities"], atol=1e-8)
            self.assertAlmostEqual(x["states"][0]["entropy_nats"], y["states"][0]["entropy_nats"], places=7)

    def test_zero_residual_does_not_prove_lowest_index_or_multiplicity(self):
        for diagonal, indices in (([0, 1, 2, 3], [1, 2]), ([0, 0, 1, 2], [0, 2])):
            h = sparse.diags_array(np.array(diagonal, dtype=float))
            e, v = np.array(diagonal)[indices], np.eye(4)[:, indices]
            quality = low.validate_pairs(h, e, v, tolerance=1e-8)
            self.assertEqual(quality["residuals"], [0, 0])
            self.assertEqual(quality["coverage"], "unresolved")
            guard = low.index_coverage(h, e, quality, conversion_error=0, memory_bytes=MEMORY)
            self.assertEqual(guard["status"], "failed")
            self.assertEqual(guard["reason"], "returned_frame_misses_lowest_indices")

    def test_duplicate_mismatched_nonfinite_and_unordered_pairs_fail(self):
        h = sparse.diags_array(np.array([0., 1, 2, 3]))
        bad = [([0., 0], np.eye(4)[:, [0, 0]]), ([0., 1], np.eye(4)[:, [0, 2]]),
               ([1., 0], np.eye(4)[:, [1, 0]]), ([0., np.nan], np.eye(4)[:, :2]),
               ([0., 1], np.zeros((4, 2)))]
        for e, v in bad:
            with self.subTest(energies=e), self.assertRaises(dense.NumericalQualityFailed):
                low.validate_pairs(h, e, v, tolerance=1e-8)

    def test_near_degeneracy_keeps_competing_prefixes_and_unobserved_range(self):
        e = np.array([0., 1e-6, 1, 2])
        h = sparse.diags_array(np.r_[e, 3., 4.])
        quality = low.validate_pairs(h, e, np.eye(6)[:, :4], tolerance=1e-8)
        guard = low.index_coverage(h, e, quality, conversion_error=0, memory_bytes=MEMORY)
        quality.update(coverage="numerically_checked_lowest_prefix",
                       ordered_energy_error_estimate=guard["ordered_energy_error_estimate"])
        rows = low.prefixes({"energies": e.tolist(), "dimension": 6, "quality": quality}, ratio_limit=.1)
        self.assertEqual([x["q"] for x in rows["prefixes"] if x["probe_allocation"]], [1, 2])
        self.assertEqual(rows["omitted_prefixes"], {"first": 5, "last": 6})
        self.assertIsNone(rows["bulk_gap"])

    def test_allocation_exhaustion_and_unavailable_coverage_remain_unresolved(self):
        result = low.solve(physical("edge-qubits"), **{**OPTIONS, "max_count": 4})
        self.assertEqual(result.window["reason"], "window_allocation_exhausted")
        self.assertEqual(result.quality["coverage"], "numerically_checked_lowest_prefix")
        missing = low.solve(physical("edge-qubits"), **{**OPTIONS, "coverage_memory_bytes": 0})
        self.assertEqual(missing.window["reason"], "index_check_not_requested")
        self.assertEqual(low.observe(missing, max_probe_elements=10**6)["status"], "no_qualified_probe_prefix")
        self.assertIsNone(missing.quality["ordered_energy_error_estimate"])

    def test_complete_finite_spectrum_does_not_fulfill_unavailable_exterior_count(self):
        document = load(EXAMPLES / "binary-cell.json")
        document["instance"]["shape"] = [1, 1]
        document["terms"] = [document["terms"][-1]]
        result = low.solve(prepare_numerical_input(document), **{**OPTIONS, "max_count": 4})
        self.assertEqual(result.window["allocated_candidates"], [3])
        self.assertEqual(result.states.shape, (4, 4))
        self.assertEqual(result.window["desired_count"], 5)
        self.assertEqual(result.window["reason"], "complete_spectrum_has_insufficient_exterior_levels")
        self.assertEqual(result.window["status"], "unresolved")

    def test_nonconvergence_is_retained_without_candidate_promotion(self):
        result = low.solve(physical("square-fermion"), **{**OPTIONS, "max_iterations": 1})
        self.assertEqual(result.quality["status"], "failed_returned_pair_checks")
        self.assertEqual(result.window["status"], "unresolved")
        self.assertTrue(result.attempts[0]["residual_history"])
        self.assertLess(result.attempts[0]["residual_converged_count"], 2)
        self.assertEqual(low.observe(result, max_probe_elements=10**6)["status"], "no_qualified_probe_prefix")

    def test_nonfinite_solver_output_is_a_serializable_failed_attempt(self):
        def nonfinite(matrix, initial, **kwargs):
            return np.full(initial.shape[1], np.nan), initial, [np.full(initial.shape[1], np.inf)]
        with patch.object(low, "lobpcg", side_effect=nonfinite):
            result = low.solve(physical("binary-cell"), **OPTIONS)
        summary = json.loads(json.dumps(result.summary(), allow_nan=False))
        self.assertEqual(summary["quality"]["status"], "failed_returned_pair_checks")
        self.assertEqual(summary["returned_count"], 0)
        self.assertEqual(result.states.shape, (16, 0))
        self.assertEqual(summary["attempts"][0]["returned_count"], 2)
        self.assertEqual(summary["attempts"][0]["returned_energy_diagnostic"]["real"], [None, None])
        self.assertEqual(summary["attempts"][0]["residual_history"][0]["real"], [None, None])
        self.assertEqual(low.observe(result, max_probe_elements=10**6)["status"], "no_qualified_probe_prefix")

    def test_failed_expansion_preserves_the_previous_checked_frame(self):
        original = low.lobpcg
        def fail_larger(matrix, initial, **kwargs):
            e, v, history = original(matrix, initial, **kwargs)
            if initial.shape[1] > 2:
                v[:, 1] = v[:, 0]
            return e, v, history
        with patch.object(low, "lobpcg", side_effect=fail_larger):
            result = low.solve(physical("edge-qubits"), **OPTIONS)
        self.assertEqual(result.window["reason"], "window_growth_quality_failed")
        self.assertEqual(result.states.shape, (256, 2))
        self.assertEqual(result.quality["coverage"], "numerically_checked_lowest_prefix")
        self.assertEqual(result.attempts[-1]["status"], "quality_failed")

    def test_native_solver_and_guard_failures_are_visible_and_unresolved(self):
        events = []
        with patch.object(low, "lobpcg", side_effect=np.linalg.LinAlgError("controlled solver failure")):
            result = low.solve(physical("edge-qubits"), **OPTIONS, observer=events.append)
        self.assertEqual(result.attempts[0]["status"], "solver_failed")
        self.assertEqual(result.states.shape, (256, 0))
        self.assertIn("eigensolve_quality_failure", [e["phase"] for e in events])
        with patch.object(low.linalg, "eigh", side_effect=np.linalg.LinAlgError("controlled guard failure")):
            result = low.solve(physical("edge-qubits"), **OPTIONS, observer=events.append)
        self.assertEqual(result.window["reason"], "index_guard_solver_failed")
        self.assertEqual(result.quality["coverage"], "unresolved")
        self.assertIn("index_guard_failure", [e["phase"] for e in events])

    def test_preallocation_and_physical_failures_precede_basis_or_solver(self):
        self.assertGreater(len(low.solve(physical("binary-cell"), **{**OPTIONS, "memory_bytes": 1}).energies), 0)
        with patch.object(InterpretedModel, "full_basis", side_effect=AssertionError("must not allocate")):
            with self.assertRaisesRegex(DefinitionError, "General-boson occupation spaces are unsupported"):
                low.solve(physical("ordinary-boson"), **OPTIONS)
            with self.assertRaises(ValueError):
                low.solve(physical("binary-cell"), **{**OPTIONS, "max_count": 100})
        document = load(EXAMPLES / "binary-cell.json")
        document["local_spaces"]["Q"]["operators"]["n"]["matrix"] = [[0, 1], [0, 0]]
        with patch.object(low, "lobpcg", side_effect=AssertionError("must not solve")):
            with self.assertRaises(dense.PhysicalCheckFailed):
                low.solve(prepare_numerical_input(document), **OPTIONS)

    def test_pilot_plan_is_physical_bounded_and_does_not_transfer_geometry_blindly(self):
        document = physical("binary-cell")
        pilot = dense.solve(document, max_dimension=16, tolerance=1e-8)
        larger = deepcopy(document)
        larger["instance"]["shape"] = [4, 1]
        plan = low.pilot_plan([pilot], larger, max_count=12)
        json.dumps(plan, allow_nan=False)
        self.assertEqual(plan["initial_count"], 3)
        self.assertEqual(plan["target_data_consumed"], [])
        self.assertEqual(len(plan["pilots"][0]["physical_input_sha256"]), 64)
        self.assertIsNone(low.pilot_plan([pilot], larger, max_count=2)["initial_count"])
        changed = deepcopy(larger)
        changed["instance"]["shape"] = [3, 1]
        with self.assertRaisesRegex(ValueError, "parity"):
            low.pilot_plan([pilot], changed, max_count=12)
        changed = deepcopy(larger)
        changed["instance"]["parameters"]["p0"] = 3
        with self.assertRaisesRegex(ValueError, "differ beyond shape"):
            low.pilot_plan([pilot], changed, max_count=12)
        partial = low.solve(document, **OPTIONS)
        with self.assertRaisesRegex(ValueError, "complete dense"):
            low.pilot_plan([partial], larger, max_count=12)

    def test_pilot_request_executes_on_next_size_and_matches_its_complete_spectrum(self):
        document = physical("binary-cell")
        pilot = dense.solve(document, max_dimension=16, tolerance=1e-8)
        larger = deepcopy(document)
        larger["instance"]["shape"] = [4, 1]
        plan = low.pilot_plan([pilot], larger, max_count=12)
        result = low.solve(larger, **{**OPTIONS, "initial_count": plan["initial_count"]})
        full = dense.solve(larger, max_dimension=256, tolerance=1e-8)
        self.assertEqual(result.model.dimension, 256)
        self.assertEqual(result.window["status"], "ready")
        self.assertEqual(result.costs["method"], "scipy.sparse.linalg.lobpcg_block")
        np.testing.assert_allclose(result.energies, full.energies[:len(result.energies)], atol=1e-8)

    def test_growth_estimate_changes_preserve_the_requested_spectrum(self):
        reference = low.solve(physical("edge-qubits"), **OPTIONS)
        original = low.storage_estimate
        def revised(model, count, **kwargs):
            estimate = original(model, count, **kwargs)
            if count > 2:
                estimate["estimated_peak_bytes"] = MEMORY + 1
            return estimate
        with patch.object(low, "storage_estimate", side_effect=revised):
            result = low.solve(physical("edge-qubits"), **OPTIONS)
        np.testing.assert_allclose(result.energies, reference.energies, atol=1e-10)
        self.assertEqual(result.states.shape, reference.states.shape)
        self.assertEqual(result.window, reference.window)
        self.assertTrue(all(a['status'] != 'resource_refused' for a in result.attempts))

    def test_probe_budget_defers_complete_families_and_observer_is_non_authoritative(self):
        a = low.solve(physical("binary-cell"), **OPTIONS)
        def broken_observer(event):
            raise RuntimeError("observer unavailable")
        b = low.solve(physical("binary-cell"), **OPTIONS, observer=broken_observer)
        np.testing.assert_array_equal(a.energies, b.energies)
        np.testing.assert_array_equal(a.states, b.states)
        self.assertEqual(a.window, b.window)
        limited = low.observe(b, max_probe_elements=1)
        json.dumps(low.observe(b, max_probe_elements=10**6), allow_nan=False)
        self.assertEqual(limited["local"]["status"], "resource_unavailable")
        self.assertEqual(limited["entanglement"]["status"], "resource_unavailable")
        self.assertIn("indexed_small_problem", a.costs["method"])

    def test_fresh_process_consumes_only_physical_input_and_needs_no_target_modules(self):
        worker = """import json, sys
from autotqft.realization.low_energy import solve
r = solve(json.load(sys.stdin), initial_count=2, max_count=12,
          memory_bytes=2**29, coverage_memory_bytes=2**28)
print(json.dumps({'result': r.summary(), 'modules': list(sys.modules)}, allow_nan=False))
"""
        environment = {"PATH": os.defpath, "PYTHONPATH": str(ROOT / "prototype"),
                       "OPENBLAS_NUM_THREADS": "4", "OMP_NUM_THREADS": "4", "VECLIB_MAXIMUM_THREADS": "4"}
        source = load(EXAMPLES / "binary-cell.json")
        with tempfile.TemporaryDirectory() as directory:
            completed = subprocess.run([sys.executable, "-B", "-c", worker], cwd=directory, env=environment,
                                       input=json.dumps(prepare_numerical_input(source)), text=True,
                                       capture_output=True, check=True)
        output = json.loads(completed.stdout)
        self.assertEqual(output["result"]["target_data_consumed"], [])
        for prefix in ("autotqft.search", "autotqft.evidence", "autotqft.realization.category", "autotqft.realization.proposal"):
            self.assertFalse(any(name.startswith(prefix) for name in output["modules"]))
        self.assertNotIn(source["id"], completed.stdout)
        self.assertNotIn("source_map", completed.stdout)


if __name__ == "__main__":
    unittest.main()
