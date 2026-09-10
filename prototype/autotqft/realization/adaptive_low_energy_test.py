"""Accuracy, multiplicity, allocation and retention controls for adaptive D."""

from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from autotqft.lattice import load
from autotqft.realization import block_ritz, dense_reference as dense, low_energy as low, low_energy_run as run, pauli_count
from autotqft.realization.matrix_free_test import EXAMPLES, MEMORY


def tiny_document():
    doc = load(EXAMPLES / "edge-qubits.json")
    doc["instance"]["parameters"].update(hx={"rational": [1, 10000]}, hz={"rational": [7, 100000]})
    return doc


class AdaptiveLowEnergyTest(unittest.TestCase):
    def test_requested_window_above_dimension_remains_invalid(self):
        document = load(EXAMPLES / "square-fermion.json")
        for initial_count in (40, 65):
            with self.subTest(initial_count=initial_count), \
                 patch.object(low, "compile_hamiltonian", side_effect=AssertionError("invalid window cannot compile")), \
                 self.assertRaisesRegex(ValueError, "Requested window exceeds the complete finite dimension"):
                low.solve_matrix_free(document, initial_count=initial_count, max_count=65,
                                      memory_bytes=MEMORY, solver="adaptive")

    def test_continuation_reuses_whole_working_block_without_independent_start_credit(self):
        doc = load(EXAMPLES / "edge-qubits.json")
        doc["instance"]["parameters"].update(hx={"rational": [1, 20]}, hz={"rational": [3, 100]})
        reference = dense.solve(doc, max_dimension=256, tolerance=1e-8)
        initial_blocks, allocations = [], []
        failed_block = reference.states[:, :8].copy()
        theta = .01
        failed_block[:, [0, 7]] = failed_block[:, [0, 7]] @ np.array(
            [[np.cos(theta), -np.sin(theta)], [np.sin(theta), np.cos(theta)]])
        def native(operator, initial, **kwargs):
            initial_blocks.append(initial.copy())
            allocations.append(kwargs["maxiter"])
            frame = failed_block if len(initial_blocks) == 1 else reference.states[:, :8]
            return reference.energies[:8].copy(), frame.copy(), [np.zeros(8)]
        with patch.object(low, "lobpcg", side_effect=native), \
             patch.object(block_ritz, "solve", side_effect=AssertionError("continuation already passed")):
            result = low.solve_matrix_free(doc, initial_count=4, max_count=4,
                memory_bytes=MEMORY, solver="adaptive", max_iterations=10)
        np.testing.assert_array_equal(initial_blocks[1], failed_block)
        self.assertEqual(allocations, [10, 2, 10])
        self.assertEqual([a["seed"] for a in result.attempts], [0, 0, 1])
        self.assertEqual(result.attempts[0]["status"], "failed_returned_pair_checks")
        self.assertEqual(result.attempts[1]["follows_attempt"], 0)
        self.assertEqual(len(result.quality["stability"]["start_comparisons"]), 1)
        self.assertEqual(result.window["iteration_allocation_per_start_max"], 20)
        self.assertEqual(result.states.shape[1], 4)

    def test_skipped_starts_and_fallback_do_not_shift_later_random_streams(self):
        doc = tiny_document()
        reference = dense.solve(doc, max_dimension=256, tolerance=1e-8)
        failed = []
        def first_window_failure(operator, initial, **kwargs):
            width = initial.shape[1]
            if width == 16 and not failed:
                failed.append(True)
                raise ValueError("one failed native start")
            return reference.energies[:width].copy(), reference.states[:, :width].copy(), [np.zeros(width)]
        with patch.object(low, "lobpcg", side_effect=first_window_failure):
            result = low.solve_matrix_free(doc, initial_count=2, max_count=8, minimum_count=8,
                                          memory_bytes=MEMORY, solver="adaptive")
        self.assertEqual([a["seed"] for a in result.attempts], [0, 2, 4, 4, 5])
        self.assertEqual([a["requested_count"] for a in result.attempts], [2, 4, 8, 8, 8])
        self.assertIn(4, result.window["diagnostic_candidates"])

    def test_automatic_working_width_and_physical_count_floor(self):
        result = low.solve_matrix_free(tiny_document(), initial_count=2, max_count=12,
            memory_bytes=MEMORY, solver="adaptive", count_max_sectors=262144)
        self.assertEqual(result.window["minimum_count"], 2)
        self.assertEqual(result.window["observation_floor"], 6)
        self.assertEqual(result.window["block_padding"], 0)
        self.assertIn(4, result.window["diagnostic_candidates"])
        self.assertEqual(len(result.energies), 8)
        self.assertTrue(all(a["working_count"] == 2*a["requested_count"] for a in result.attempts))
        run.validate_prefix_evidence(result.summary())

    def test_complex_rotated_multiplets_and_observer_failure(self):
        rng = np.random.default_rng(708)
        u = np.linalg.qr(rng.normal(size=(80, 80)) + 1j*rng.normal(size=(80, 80)))[0]
        exact = np.array([-9.]*4 + [-1.]*6 + list(np.linspace(0, 9, 70)))
        matrix = (u * exact) @ u.conj().T
        initial = rng.normal(size=(80, 8)) + 1j*rng.normal(size=(80, 8))
        options = dict(wanted=8, basis_limit=48, max_iterations=150, tolerance=1e-9)
        e, v, history = block_ritz.solve(matrix, initial, **options)
        low.validate_pairs(matrix, e, v, tolerance=1e-8)
        np.testing.assert_allclose(e, exact[:8], atol=1e-11)
        self.assertLess(np.linalg.norm(v[:, :4]-u[:, :4]@(u[:, :4].conj().T@v[:, :4])), 1e-8)
        self.assertTrue(all(row["basis_columns"] <= 48 for row in history))
        def broken(event):
            raise RuntimeError("observation unavailable")
        replay = block_ritz.solve(matrix, initial, **options, observer=broken)
        np.testing.assert_array_equal(replay[0], e)
        np.testing.assert_array_equal(replay[1], v)

    def test_tiny_excited_window_uses_fallback_and_reopens_without_recomputation(self):
        doc = tiny_document()
        events = []
        result = low.solve_matrix_free(doc, initial_count=2, max_count=12, minimum_count=8,
            memory_bytes=MEMORY, block_padding=8, solver="adaptive", count_max_sectors=262144,
            observer=events.append)
        reference = dense.solve(doc, max_dimension=256, tolerance=1e-8)
        self.assertEqual(len(result.energies), 8)
        self.assertIn(4, result.window["diagnostic_candidates"])
        self.assertIn("solver_fallback", [event["phase"] for event in events])
        self.assertIn("solver_continuation", [event["phase"] for event in events])
        self.assertIn("block_ritz_iteration", [event["phase"] for event in events])
        self.assertIn("count_characters", [event["phase"] for event in events])
        self.assertTrue(any(a["status"] == "failed_returned_pair_checks" for a in result.attempts))
        for seed in {attempt["seed"] for attempt in result.attempts}:
            self.assertLessEqual(sum(a["max_iterations"] for a in result.attempts if a["seed"] == seed), 400)
        np.testing.assert_allclose(result.energies, reference.energies[:8], atol=1e-9)
        self.assertEqual(result.quality["interval_count_evidence"]["frame_checks"][0]["status"],
                         "counted_subspace_numerically_checked")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)/"run"
            binding = run.save(result, root)
            original = {p.name: p.read_bytes() for p in root.iterdir()}
            with patch.object(low, "lobpcg", side_effect=AssertionError("no new solve")), \
                 patch.object(block_ritz, "solve", side_effect=AssertionError("no new solve")), \
                 patch.object(pauli_count, "interval_counts", side_effect=AssertionError("no new count")):
                reopened, _ = run.reopen(root, expected_manifest_sha256=binding["sha256"], memory_bytes=MEMORY)
            self.assertEqual(reopened.summary(), result.summary())
            self.assertEqual(original, {p.name: p.read_bytes() for p in root.iterdir()})

    def test_iteration_and_workspace_exhaustion_never_accept_shorter_native_frames(self):
        result = low.solve_matrix_free(tiny_document(), initial_count=4, max_count=4,
            memory_bytes=MEMORY, block_padding=4, solver="adaptive", max_iterations=1)
        self.assertEqual(result.window["status"], "unresolved")
        self.assertEqual(result.states.shape, (256, 0))
        self.assertEqual([a["requested_count"] for a in result.attempts], [4, 4])
        self.assertTrue(all(a["status"] == "failed_returned_pair_checks" for a in result.attempts))
        model = dense.interpret(low.prepare_numerical_input(tiny_document()))
        budget = low.matrix_free_storage_estimate(model, 4, working_count=8)["estimated_peak_bytes"] + 4000
        with patch.object(low, "lobpcg", side_effect=ValueError("native failure")), \
             patch.object(block_ritz, "solve", side_effect=AssertionError("unallocated workspace")):
            refused = low.solve_matrix_free(tiny_document(), initial_count=4, max_count=4,
                memory_bytes=budget, block_padding=4, solver="adaptive", subspace_max_basis=15)
        self.assertEqual(refused.states.shape[1], 0)
        self.assertEqual(refused.attempts[0]["fallback"], "residual_search_workspace_unavailable")

    def test_stop_keeps_unresolved_nested_prefix_and_qualified_four_state_manifold(self):
        doc = tiny_document()
        doc["instance"]["parameters"].update(hx={"rational": [1, 100]}, hz={"rational": [7, 1000]})
        reference = dense.solve(doc, max_dimension=256, tolerance=1e-8)
        calls = []
        def rotated(operator, initial, **kwargs):
            k = initial.shape[1]
            v = reference.states[:, :k].copy()
            if len(calls) % 2:
                theta = 2e-5
                v[:, :2] = v[:, :2] @ np.array([[np.cos(theta), -np.sin(theta)], [np.sin(theta), np.cos(theta)]])
            calls.append(k)
            return reference.energies[:k].copy(), v, [np.zeros(k)]
        with patch.object(low, "lobpcg", side_effect=rotated):
            result = low.solve_matrix_free(doc, initial_count=4, max_count=16, memory_bytes=MEMORY, solver="adaptive")
        self.assertEqual(result.window["status"], "partially_stable")
        self.assertEqual(len(result.energies), 8)
        self.assertEqual(result.window["diagnostic_candidates"], [4])
        rows = low.empirical_prefixes(result.summary(), ratio_limit=.1)
        self.assertFalse(rows[0]["empirical_eligible"])
        self.assertTrue(rows[3]["empirical_eligible"])
        run.validate_prefix_evidence(result.summary())


if __name__ == "__main__":
    unittest.main()
