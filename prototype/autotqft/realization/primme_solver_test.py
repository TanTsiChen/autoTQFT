"""Requested-count, partial-return and arithmetic controls for optional PRIMME."""

from importlib.util import find_spec
from copy import deepcopy
import tempfile
import unittest
from unittest.mock import Mock, patch

import numpy as np
from scipy.sparse.linalg import LinearOperator

from autotqft.realization import (block_ritz, dense_reference, low_energy, low_energy_run,
                                 primme_solver, spectral_window, majorana_reference,
                                 pauli_count, pauli_reference, pauli_block_counts)
from autotqft.realization.adaptive_low_energy_test import tiny_document


@unittest.skipUnless(find_spec("primme"), "Optional requirements-primme.txt is not installed")
class NativePRIMMETest(unittest.TestCase):
    def test_adaptive_native_widths_retain_their_workspace_allowance_and_requested_states(self):
        from autotqft.realization.matrix_free_test import physical
        document = physical("binary-cell")
        exact = dense_reference.solve(document, max_dimension=256, tolerance=1e-8)
        result = low_energy.solve_matrix_free(document, initial_count=2, max_count=8, minimum_count=8,
            memory_bytes=2**29, solver="adaptive", native_solver="primme", preconditioner="none",
            count_max_sectors=0, max_iterations=80)
        self.assertEqual(len(result.energies), 8)
        np.testing.assert_allclose(result.energies, exact.energies[:8], rtol=0, atol=1e-8)
        attempts = [a for a in result.attempts if "native" in a]
        self.assertEqual(attempts[0]["estimate"]["retained_workspace_bytes"], 0)
        self.assertGreater(attempts[-1]["estimate"]["retained_workspace_bytes"], 0)
        for first, second in zip(attempts, attempts[1:]):
            if first["requested_count"] == second["requested_count"]:
                self.assertEqual(first["estimate"], second["estimate"])
        low_energy_run.validate_metadata(document, result.summary(),
            {"format":"matrix-free-low-energy-run@v1", "files":dict.fromkeys(low_energy_run.FILES)})

    def test_degenerate_real_and_complex_native_work_remains_double(self):
        for complex_ in (False, True):
            with self.subTest(complex=complex_):
                rng = np.random.default_rng(1400)
                basis = rng.normal(size=(128, 128))
                initial = rng.normal(size=(128, 12))
                if complex_:
                    basis = basis + 1j*rng.normal(size=basis.shape)
                    initial = initial + 1j*rng.normal(size=initial.shape)
                basis = np.linalg.qr(basis)[0]
                initial = np.linalg.qr(initial)[0]
                values = np.r_[np.zeros(8), np.linspace(1, 4, 120)]
                matrix = (basis*values) @ basis.conj().T
                calls = []
                native = primme_solver.runtime().eigsh

                def observed(*args, **kwargs):
                    calls.append((kwargs["k"], kwargs["v0"].shape, kwargs["ncv"]))
                    return native(*args, **kwargs)

                with patch.object(primme_solver.runtime(), "eigsh", side_effect=observed):
                    energies, states, stats = primme_solver.solve(matrix, initial, 12,
                        basis_limit=72, max_matvecs=6000, absolute_tolerance=5e-10)
                self.assertEqual(calls, [(12, (128, 12), 72)])
                self.assertEqual(stats["native_driver"], "zprimme" if complex_ else "dprimme")
                self.assertEqual(stats["internal_precision_observed"], [3])
                self.assertEqual(states.dtype, np.complex128 if complex_ else np.float64)
                low_energy.validate_pairs(matrix, energies, states, tolerance=1e-8)
                np.testing.assert_allclose(energies, values[:12], atol=1e-10, rtol=0)
                span = states[:, :8]
                self.assertLess(np.linalg.norm(span-basis[:, :8] @ (basis[:, :8].conj().T @ span)), 1e-8)

    def test_actual_budget_return_is_partial_and_can_continue(self):
        matrix = np.diag(np.arange(128, dtype=np.float64))
        initial = np.random.default_rng(1400).normal(size=(128, 8))
        initial[:, 0] = np.eye(128)[:, 0]
        initial = np.linalg.qr(initial)[0]
        energies, states, stats = primme_solver.solve(matrix, initial, 8,
            basis_limit=48, max_matvecs=24, absolute_tolerance=5e-10)
        self.assertGreater(len(energies), 0)
        self.assertLess(len(energies), 8)
        self.assertEqual(stats["completion"], "partial_count")
        low_energy.validate_pairs(matrix, energies, states, tolerance=1e-8)
        energies, states, stats = primme_solver.solve(matrix, states, 8,
            basis_limit=48, max_matvecs=6000, absolute_tolerance=5e-10)
        self.assertEqual(len(energies), 8)
        low_energy.validate_pairs(matrix, energies, states, tolerance=1e-8)
        np.testing.assert_allclose(energies, np.arange(8), atol=1e-10, rtol=0)

    def test_native_callback_cannot_silently_widen_single_or_complexify_real_work(self):
        for bad_dtype in (np.float32, np.complex128):
            with self.subTest(dtype=bad_dtype):
                operator = LinearOperator((64, 64), dtype=np.float64,
                    matvec=lambda x: x.astype(bad_dtype), matmat=lambda x: x.astype(bad_dtype))
                with self.assertRaisesRegex(ValueError, "PRIMME native solve failed"):
                    primme_solver.solve(operator, np.eye(64, 4), 4,
                        basis_limit=24, max_matvecs=100, absolute_tolerance=1e-10)
        with self.assertRaisesRegex(ValueError, "Hamiltonian's real/complex"):
            primme_solver.solve(np.eye(64), np.eye(64, 4, dtype=np.complex128), 4,
                basis_limit=24, max_matvecs=100, absolute_tolerance=1e-10)

    def test_observer_failure_does_not_change_scientific_output(self):
        matrix = np.diag(np.arange(128, dtype=np.float64))
        initial = np.linalg.qr(np.random.default_rng(1400).normal(size=(128, 6)))[0]
        seen = []

        def broken(event):
            seen.append(event)
            raise OSError("synthetic observer failure")

        options = dict(basis_limit=48, max_matvecs=6000, absolute_tolerance=5e-10)
        a, av, _ = primme_solver.solve(matrix, initial, 6, **options)
        b, bv, _ = primme_solver.solve(matrix, initial, 6, **options, observer=broken)
        self.assertTrue(seen)
        self.assertTrue(all(event['candidate_residual_norm'] >= 0. and
                            np.isfinite(event['candidate_energy']) and
                            event['absolute_residual_target'] == 5e-10 for event in seen))
        np.testing.assert_array_equal(a, b)
        np.testing.assert_array_equal(av, bv)

    def test_narrow_internal_subspaces_refine_beyond_native_pair_convergence(self):
        from autotqft.realization import ed_qualification
        for family, seed, size, required in (
                ("nested", 1400, {"qubits": 8}, [1, 3, 7]),
                ("nested", 1401, {"qubits": 8}, [1, 2]),
                ("spin_one", 1401, {"sites": 5}, [1, 3, 11])):
            with self.subTest(family=family, seed=seed):
                case = ed_qualification.make_case(family, seed=seed, **size)
                case["options"]["native_solver"] = "primme"
                case["required_counts"] = sorted(set(case["required_counts"] + required))
                assessed, summary = ed_qualification.run_case(case)
                self.assertEqual(assessed["errors"], [])
                self.assertTrue(any(a.get("returned_gap_precision", {}).get("refinement_candidates")
                                    for a in summary["attempts"]))
                self.assertTrue(any(a.get("absolute_residual_target", 1.) < 5e-10 for a in summary["attempts"]))
                refinements = [a for a in summary["attempts"] if "precision_refinement_work_limit" in a]
                self.assertTrue(refinements)
                for attempt in refinements:
                    self.assertLessEqual(attempt["precision_refinement_work_limit"], attempt["native"]["numMatvecs"])


class PartialReturnPolicyTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.document = tiny_document()
        cls.exact = dense_reference.solve(cls.document, max_dimension=256, tolerance=1e-8)

    def native_output(self, count, used):
        return (self.exact.energies[:count].copy(), self.exact.states[:, :count].copy(),
                {"numMatvecs": used, "rnorms": [0.]*count, "returned_count": count})

    def solve(self, native, **options):
        with patch.object(primme_solver, "runtime"), patch.object(primme_solver, "solve", side_effect=native), \
             patch.object(low_energy, "lobpcg", side_effect=AssertionError("No implicit solver substitution")), \
             patch.object(block_ritz, "solve", side_effect=AssertionError("No custom solver in PRIMME policy")):
            return low_energy.solve_matrix_free(self.document, initial_count=2, max_count=8,
                memory_bytes=2**30, solver="adaptive", native_solver="primme",
                count_max_sectors=256, native_max_matvecs=100, **options)

    def test_partial_candidates_seed_same_start_with_only_remaining_budget(self):
        calls = []

        def native(operator, initial, count, **options):
            calls.append((initial.copy(), count, options["max_matvecs"]))
            return self.native_output(6 if len(calls) == 1 else count, 30)

        result = self.solve(native)
        self.assertEqual([a[1:] for a in calls], [(8, 100), (8, 70), (8, 100)])
        np.testing.assert_array_equal(calls[1][0], self.exact.states[:, :6])
        self.assertEqual([a["seed"] for a in result.attempts], [0, 0, 1])
        self.assertEqual(result.attempts[0]["returned_count"], 6)
        self.assertEqual(result.attempts[0]["status"], "passed_returned_pair_checks")
        self.assertEqual(result.window["native_request_completion"], "full_count")
        self.assertIn(4, result.window["diagnostic_candidates"])
        low_energy_run.validate_prefix_evidence(result.summary())

    def test_exhausted_partial_window_keeps_checked_states_without_claiming_completion(self):
        result = self.solve(lambda operator, initial, count, **options: self.native_output(6, 101))
        self.assertEqual(len(result.energies), 6)
        self.assertEqual(result.window["requested_count"], 8)
        self.assertEqual(result.window["native_request_completion"], "partial_count")
        self.assertEqual(result.window["status"], "unresolved")
        self.assertEqual(result.window["reason"], "native_requested_count_incomplete")
        self.assertEqual(len(result.attempts), 2)
        self.assertIn(4, result.window["diagnostic_candidates"])
        low_energy_run.validate_prefix_evidence(result.summary())
        spectral_window.validate(result.summary())
        forged = deepcopy(result.summary())
        forged["window"]["native_request_completion"] = "full_count"
        with self.assertRaisesRegex(ValueError, "native partial return"):
            low_energy_run.validate_prefix_evidence(forged)
        with tempfile.TemporaryDirectory() as root:
            directory = root + "/partial"
            binding = low_energy_run.save(result, directory)
            with patch.object(primme_solver, "solve", side_effect=AssertionError("No solve during reopening")), \
                 patch.object(low_energy, "lobpcg", side_effect=AssertionError("No solve during reopening")):
                reopened, _ = low_energy_run.reopen(directory,
                    expected_manifest_sha256=binding["sha256"], memory_bytes=2**30)
            np.testing.assert_array_equal(reopened.states, result.states)
            self.assertEqual(reopened.window["native_request_completion"], "partial_count")

    def test_partial_returns_cannot_hide_a_missing_ground_partner(self):
        def missing(operator, initial, count, **options):
            energies, states, stats = self.native_output(7, 101)
            return energies[1:], states[:, 1:], stats
        result = self.solve(missing)
        self.assertEqual(result.quality["status"], "passed_returned_pair_checks")
        self.assertNotIn(4, result.window["diagnostic_candidates"])
        self.assertEqual(result.window["status"], "unresolved")
        self.assertTrue(result.quality["interval_count_evidence"]["frame_conflict"])

    def test_bad_partial_is_checked_and_remains_nonpositive(self):
        def biased(operator, initial, count, **options):
            energies, states, stats = self.native_output(6, 101)
            energies += .01
            return energies, states, stats
        result = self.solve(biased)
        self.assertEqual(len(result.energies), 0)
        self.assertEqual(result.quality["status"], "failed_returned_pair_checks")
        self.assertFalse(result.window["diagnostic_candidates"])

    def test_disabling_preconditioning_preserves_the_separate_block_counter(self):
        document = deepcopy(self.document)
        document["instance"]["shape"] = [2, 3]
        reference = Mock(storage_bytes=0)
        reference.statistics.return_value = {"calls": 0}
        unavailable = {"intervals": [], "status": "unavailable"}
        with patch.object(majorana_reference, "interval_counts", return_value=deepcopy(unavailable)), \
             patch.object(pauli_count, "interval_counts", return_value=deepcopy(unavailable)), \
             patch.object(pauli_reference, "prepare", return_value=reference), \
             patch.object(pauli_block_counts, "interval_counts", return_value=deepcopy(unavailable)) as counter, \
             patch.object(low_energy, "lobpcg", side_effect=ValueError("controlled nonconvergence")), \
             patch.object(block_ritz, "solve", side_effect=ValueError("controlled nonconvergence")):
            result = low_energy.solve_matrix_free(document, initial_count=2, max_count=2,
                memory_bytes=2**30, solver="adaptive", count_max_sectors=256,
                preconditioner="none", max_iterations=1)
        self.assertIs(counter.call_args.args[0], reference)
        self.assertTrue(all("preconditioner" not in a for a in result.attempts))
        self.assertEqual(result.costs["reference_preconditioner"]["evidence"]["calls"], 0)
        self.assertEqual(result.window["status"], "unresolved")


if __name__ == "__main__":
    unittest.main()
