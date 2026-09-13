"""Accuracy, multiplicity, allocation and retention controls for adaptive D."""

from pathlib import Path
from copy import deepcopy
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from autotqft.lattice import load
from autotqft.realization import (block_ritz, dense_reference as dense, low_energy as low,
                                 low_energy_run as run, pauli_count, spectral_window)
from autotqft.realization.matrix_free import Hamiltonian
from autotqft.realization.matrix_free_test import EXAMPLES, MEMORY


def tiny_document():
    doc = load(EXAMPLES / "edge-qubits.json")
    doc["instance"]["parameters"].update(hx={"rational": [1, 10000]}, hz={"rational": [7, 100000]})
    return doc


class AdaptiveLowEnergyTest(unittest.TestCase):
    def test_precision_recovery_preserves_crowded_frames_and_resolved_prefixes(self):
        from autotqft.realization import ed_qualification as eq
        for family, seed, qubits, required in (
                ('crowded_exterior', 52000, 7, {1, 2}),
                ('log_ladder', 96000, 8, set(range(1, 9)))):
            with self.subTest(family=family):
                # Retain the original campaign Hamiltonian, window, solver
                # allocation, cluster cuts and independent reference tolerance.
                case = eq.make_case(family, seed, qubits=qubits)
                checked, summary = eq.run_case(case)
                self.assertEqual(checked['errors'], [])
                self.assertEqual(checked['eigenpair_comparison']['status'], 'passed')
                self.assertTrue(required.issubset(checked['accepted_counts']))
                if family == 'crowded_exterior':
                    self.assertTrue(any(a.get('precision_refinement_iteration_allocation')
                                        for a in summary['attempts']))
                for frame_seed in {a['seed'] for a in summary['attempts']}:
                    attempts = [a for a in summary['attempts'] if a['seed'] == frame_seed]
                    charged = sum(len(a['subspace_history']) if 'subspace_history' in a
                                  else a['max_iterations'] for a in attempts)
                    self.assertLessEqual(charged, summary['window']['iteration_allocation_per_start_max'])
                run.validate_prefix_evidence(summary)

    def test_failed_polishing_cannot_trade_away_an_accurate_low_prefix(self):
        from autotqft.realization import ed_qualification as eq
        case = eq.make_case('log_ladder', 96000, qubits=8)
        native, degraded = low.lobpcg, []
        def biased_polishing(operator, initial, **kwargs):
            energies, states, history = native(operator, initial, **kwargs)
            if kwargs['maxiter'] > 40:
                # A refinement may improve the tail while damaging a fine
                # low-energy cut. Its real physical residual, not the native
                # history, must decide whether it can replace the old frame.
                theta = 4*case['options']['subspace_tolerance']
                states[:, [1, 2]] = states[:, [1, 2]] @ np.array([
                    [np.cos(theta), -np.sin(theta)], [np.sin(theta), np.cos(theta)]])
                energies = np.sum(states.conj()*(operator @ states), axis=0).real
                degraded.append(True)
            return energies, states, history
        with patch.object(low, 'lobpcg', side_effect=biased_polishing):
            checked, summary = eq.run_case(case)
        self.assertTrue(degraded)
        self.assertEqual(checked['errors'], [])
        self.assertEqual(checked['eigenpair_comparison']['status'], 'passed')
        self.assertIn(2, checked['accepted_counts'])
        self.assertTrue(any(2 in a.get('retained_previous_precision_counts', [])
                            for a in summary['attempts']))
        run.validate_prefix_evidence(summary)

    def test_uncounted_real_subspaces_refine_after_pair_only_recovery(self):
        from autotqft.realization import ed_qualification as eq
        case = eq.make_case('qutrit_clock', 52001, sites=6)
        for representation in ('sparse', 'matrix_free'):
            with self.subTest(representation=representation):
                result = low.solve_iterative(case['document'], **case['options'], representation=representation)
                checked = eq.assess_case(case, result)
                self.assertEqual(checked['errors'], [])
                self.assertTrue({3, 6, 12}.issubset(checked['accepted_counts']))
                self.assertEqual(result.states.dtype, np.dtype('float64'))
                self.assertTrue(any(a.get('precision_refinement_iteration_allocation')
                                    for a in result.attempts))
                for seed in {a['seed'] for a in result.attempts}:
                    attempts = [a for a in result.attempts if a['seed'] == seed]
                    # A completed residual call releases only its unspent
                    # iterations. Native calls retain their full allocations.
                    charged = sum(len(a['subspace_history']) if 'subspace_history' in a
                                  else a['max_iterations'] for a in attempts)
                    self.assertLessEqual(charged, result.window['iteration_allocation_per_start_max'])
                    self.assertLessEqual(sum(a['method'].startswith('scipy.') for a in attempts),
                                         result.window['native_calls_per_start_max'])
                run.validate_prefix_evidence(result.summary())

    def test_native_checkpoint_keeps_the_remaining_iteration_budget_for_recovery(self):
        document = load(EXAMPLES / "edge-qubits.json")
        exact = dense.solve(document, max_dimension=256, tolerance=1e-8)
        def inaccurate_native(operator, initial, **kwargs):
            width = initial.shape[1]
            return exact.energies[:width]+1, exact.states[:, :width].copy(), [np.ones(width)]
        def recovered(operator, initial, **kwargs):
            width = initial.shape[1]
            return exact.energies[:width].copy(), exact.states[:, :width].copy(), [{"residuals": [0.]*width}]
        with patch.object(low, "lobpcg", side_effect=inaccurate_native), \
             patch.object(block_ritz, "solve", side_effect=recovered):
            result = low.solve_iterative(document, initial_count=2, max_count=8,
                memory_bytes=MEMORY, solver="adaptive", count_max_sectors=256, max_iterations=200)
        for seed in (0, 1):
            attempts = [a for a in result.attempts if a["seed"] == seed]
            self.assertEqual([a["max_iterations"] for a in attempts], [40, 8, 352])
            self.assertEqual([a["status"] for a in attempts],
                ["failed_returned_pair_checks", "failed_returned_pair_checks", "passed_returned_pair_checks"])
        self.assertEqual(result.window["diagnostic_candidates"], [4])
        run.validate_prefix_evidence(result.summary())

    def test_counted_span_requires_independence_and_normalization_even_with_loose_pair_tolerance(self):
        repeated = np.array([[1., 1.], [0., 0.]])
        with self.assertRaises(dense.NumericalQualityFailed):
            low.validate_pairs(np.diag([0., 1.]), np.array([0., 0.]), repeated, tolerance=2.)
        interval = {"count": 2, "threshold": {"rational": [1, 2]},
                    "outside_lower_bound": {"rational": [1, 1]}}
        quality = {"status": "passed_returned_pair_checks", "residuals": [0., 0., 0.],
                   "orthonormality_frobenius_error": 1.4}
        checks, _ = low.counted_frame_checks([0., 0., 2.], quality, 0., [interval], subspace_tolerance=1e-5)
        self.assertEqual(checks[0]["status"], "unresolved")
        self.assertIsNone(checks[0]["span_orthonormalization_factor"])
        # Scaling two independent vectors down cannot make their span's
        # leakage smaller. The former unnormalized residual bound did so.
        quality.update(residuals=[0., 3.2e-5, 0.],
                       orthonormality_frobenius_error=float(np.sqrt(2)*.36))
        checks, _ = low.counted_frame_checks([0., 1.6e-9, 2.], quality, 0., [interval], subspace_tolerance=3.5e-5)
        self.assertEqual(checks[0]["status"], "unresolved")
        self.assertGreater(checks[0]["leakage_frobenius_estimate"], 3.5e-5)

    def test_count_hint_expands_only_when_its_band_fits_the_user_ceiling(self):
        for maximum, expected in ((12, 8), (3, 2)):
            result = low.solve_iterative(tiny_document(), initial_count=2, max_count=maximum,
                memory_bytes=MEMORY, solver="adaptive", count_max_sectors=256)
            self.assertEqual(result.attempts[0]['requested_count'], expected)
            self.assertTrue(all(a['requested_count'] <= maximum for a in result.attempts))
            self.assertEqual(result.window['initial_allocation']['configured_count'], 2)
            self.assertEqual(result.window['initial_allocation']['effective_count'], expected)
            if maximum == 3:
                # An isolated four-state band is not a fourfold ground-state
                # proof. Preserve a comparison for possible finer cuts.
                self.assertNotIn(4, result.window['diagnostic_candidates'])
                self.assertEqual(result.window['initial_allocation']['unused_count_hint']['available_count'], 3)

    def test_counted_subspace_refines_pairs_before_spending_a_larger_window(self):
        doc = tiny_document()
        exact = dense.solve(doc, max_dimension=256, tolerance=1e-8)
        calls = []
        def native(operator, initial, **kwargs):
            width = initial.shape[1]
            vectors = exact.states[:, :width].copy()
            energies = exact.energies[:width].copy()
            if not calls:
                theta = 1e-6
                vectors[:, 0] = np.cos(theta)*vectors[:, 0] + np.sin(theta)*exact.states[:, width]
                energies[0] = (np.cos(theta)**2*energies[0] +
                               np.sin(theta)**2*exact.energies[width])
            calls.append({'initial':initial.copy(), 'tol':kwargs['tol']})
            return energies, vectors, [np.zeros(width)]
        with patch.object(low, 'lobpcg', side_effect=native), \
             patch.object(block_ritz, 'solve', side_effect=AssertionError('continuation is enough')):
            result = low.solve_iterative(doc, initial_count=2, max_count=12,
                memory_bytes=MEMORY, solver='adaptive', count_max_sectors=256,
                tolerance=1e-5, subspace_tolerance=1e-8, max_iterations=10)
        self.assertEqual([a['seed'] for a in result.attempts], [0, 0, 1])
        self.assertEqual(result.attempts[0]['status'], 'passed_returned_pair_checks')
        self.assertEqual(result.attempts[0]['counted_subspace_precision']['status'], 'unresolved')
        self.assertLess(calls[1]['tol'], calls[0]['tol'])
        self.assertEqual([a['requested_count'] for a in result.attempts], [8, 8, 8])
        self.assertEqual(result.window['reason'], 'independent_finite_interval_count')
        evidence = result.quality['stability']['observed_prefixes'][3]['evidence']
        self.assertEqual(evidence['expanded_block_status'], 'unavailable')
        self.assertTrue(evidence['empirical_candidate'])
        self.assertLess(np.linalg.norm(result.states[:, :4] - exact.states[:, :4] @
                                       (exact.states[:, :4].conj().T @ result.states[:, :4])), 1e-10)
        run.validate_prefix_evidence(result.summary())
        forged = deepcopy(result.summary())
        forged['quality']['stability'].pop('counted_interval_stop_rule')
        with self.assertRaises(ValueError):
            run.validate_prefix_evidence(forged)

    def test_requested_window_above_dimension_remains_invalid(self):
        document = load(EXAMPLES / "square-fermion.json")
        for initial_count in (40, 65):
            with self.subTest(initial_count=initial_count), \
                 patch.object(low, "compile_hamiltonian", side_effect=AssertionError("invalid window cannot compile")), \
                 self.assertRaisesRegex(ValueError, "Requested window exceeds the complete finite dimension"):
                low.solve_iterative(document, initial_count=initial_count, max_count=65,
                                      memory_bytes=MEMORY, solver="adaptive")

    def test_repeated_stability_does_not_resolve_an_inaccurate_counted_subspace(self):
        doc = tiny_document()
        exact = dense.solve(doc, max_dimension=256, tolerance=1e-8)
        def biased(width):
            vectors = exact.states[:, :width].copy()
            energies = exact.energies[:width].copy()
            theta = 1e-6
            vectors[:, 0] = np.cos(theta)*vectors[:, 0] + np.sin(theta)*exact.states[:, 100]
            energies[0] = np.cos(theta)**2*energies[0] + np.sin(theta)**2*exact.energies[100]
            return energies, vectors
        def native(operator, initial, **kwargs):
            return *biased(initial.shape[1]), [np.zeros(initial.shape[1])]
        def fallback(operator, initial, **kwargs):
            return *biased(initial.shape[1]), [{'residuals':[0.]*initial.shape[1]}]
        with patch.object(low, 'lobpcg', side_effect=native), \
             patch.object(block_ritz, 'solve', side_effect=fallback):
            result = low.solve_iterative(doc, initial_count=2, max_count=12,
                memory_bytes=MEMORY, solver='adaptive', count_max_sectors=256,
                tolerance=1e-5, subspace_tolerance=1e-8, max_iterations=10)
        self.assertEqual(result.quality['status'], 'passed_returned_pair_checks')
        check = result.quality['interval_count_evidence']['frame_checks'][0]
        self.assertEqual(check['status'], 'unresolved')
        self.assertGreater(check['leakage_frobenius_estimate'], 1e-8)
        self.assertNotIn(4, result.window['diagnostic_candidates'])
        self.assertEqual(result.window['status'], 'unresolved')
        run.validate_prefix_evidence(result.summary())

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
            result = low.solve_iterative(doc, initial_count=4, max_count=4,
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
            result = low.solve_iterative(doc, initial_count=2, max_count=8, minimum_count=8,
                                          memory_bytes=MEMORY, solver="adaptive")
        seeds = [a['seed'] for a in result.attempts]
        self.assertEqual(seeds, sorted(seeds))
        self.assertEqual(list(dict.fromkeys(seeds)), [0, 2, 4, 5])
        self.assertTrue(all(a['requested_count'] == {0: 2, 2: 4, 4: 8, 5: 8}[a['seed']]
                            for a in result.attempts))
        self.assertIn(4, result.window["diagnostic_candidates"])
        for q in (1, 3):
            evidence = result.quality["stability"]["observed_prefixes"][q-1]["evidence"]
            self.assertTrue(evidence["spectral_candidate"])
            if q in result.window['diagnostic_candidates']:
                self.assertEqual(evidence['subspace_precision_status'], 'passed')
                span = reference.states[:, :q]
                self.assertLess(np.linalg.norm(result.states[:, :q]-span @
                    (span.conj().T @ result.states[:, :q])), 1e-5)
            else:
                self.assertEqual(evidence['subspace_precision_status'], 'unresolved')
        self.assertEqual(result.window["search_assessment"]["status"], "partially_checked")
        self.assertEqual(result.window["search_assessment"]["checked_prefix_count"], 4)
        self.assertEqual(result.window["search_assessment"]["complement_search"]["termination"],
                         "retained_probe_reassessment")
        run.validate_prefix_evidence(result.summary())
        changed = deepcopy(result.summary())
        changed["costs"]["complement_searches"][-1].pop("evidence")
        with self.assertRaises(ValueError):
            run.validate_prefix_evidence(changed)

    def test_automatic_working_width_and_physical_count_floor(self):
        result = low.solve_iterative(tiny_document(), initial_count=2, max_count=12,
            memory_bytes=MEMORY, solver="adaptive", count_max_sectors=262144)
        self.assertEqual(result.window["minimum_count"], 2)
        self.assertEqual(result.window["observation_floor"], 6)
        self.assertEqual(result.window["block_padding"], 0)
        self.assertIn(4, result.window["diagnostic_candidates"])
        self.assertGreaterEqual(len(result.energies), 8)
        self.assertTrue(all(a["working_count"] == 2*a["requested_count"] for a in result.attempts
                            if a.get("role") != "complement_search"))
        run.validate_prefix_evidence(result.summary())

    def test_tiny_excited_window_uses_fallback_and_reopens_without_recomputation(self):
        doc = tiny_document()
        events = []
        result = low.solve_iterative(doc, initial_count=2, max_count=12, minimum_count=8,
            memory_bytes=MEMORY, block_padding=8, solver="adaptive", count_max_sectors=262144,
            observer=events.append)
        reference = dense.solve(doc, max_dimension=256, tolerance=1e-8)
        self.assertGreaterEqual(len(result.energies), 8)
        self.assertIn(4, result.window["diagnostic_candidates"])
        self.assertIn("solver_fallback", [event["phase"] for event in events])
        self.assertIn("solver_continuation", [event["phase"] for event in events])
        self.assertIn("block_ritz_iteration", [event["phase"] for event in events])
        self.assertIn("count_characters", [event["phase"] for event in events])
        self.assertTrue(any(a["status"] == "failed_returned_pair_checks" for a in result.attempts))
        for seed in {attempt["seed"] for attempt in result.attempts}:
            self.assertLessEqual(sum(a["max_iterations"] for a in result.attempts if a["seed"] == seed), 400)
        np.testing.assert_allclose(result.energies, reference.energies[:len(result.energies)], atol=1e-9)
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
        result = low.solve_iterative(tiny_document(), initial_count=4, max_count=4,
            memory_bytes=MEMORY, block_padding=4, solver="adaptive", max_iterations=1)
        self.assertEqual(result.window["status"], "unresolved")
        self.assertEqual(result.states.shape, (256, 0))
        self.assertEqual([a["requested_count"] for a in result.attempts], [4, 4])
        self.assertTrue(all(a["status"] == "failed_returned_pair_checks" for a in result.attempts))
        model = dense.interpret(low.prepare_numerical_input(tiny_document()))
        budget = low.iterative_storage_estimate(model, 4, working_count=8)["estimated_peak_bytes"] + 4000
        with patch.object(low, "lobpcg", side_effect=ValueError("native failure")), \
             patch.object(block_ritz, "solve", side_effect=AssertionError("unallocated workspace")):
            refused = low.solve_iterative(tiny_document(), initial_count=4, max_count=4,
                memory_bytes=budget, block_padding=4, solver="adaptive", subspace_max_basis=15)
        self.assertEqual(refused.states.shape[1], 0)
        self.assertEqual(refused.attempts[0]["fallback"], "residual_search_workspace_unavailable")

    def test_nested_prefix_can_recover_but_consistent_bias_stays_unresolved(self):
        doc = tiny_document()
        doc["instance"]["parameters"].update(hx={"rational": [1, 100]}, hz={"rational": [7, 1000]})
        reference = dense.solve(doc, max_dimension=256, tolerance=1e-8)
        calls = []
        native = low.lobpcg
        def rotated(operator, initial, **kwargs):
            if kwargs.get("Y") is not None:
                return native(operator, initial, **kwargs)
            k = initial.shape[1]
            v = reference.states[:, :k].copy()
            if len(calls) % 2:
                theta = 2e-5
                v[:, :2] = v[:, :2] @ np.array([[np.cos(theta), -np.sin(theta)], [np.sin(theta), np.cos(theta)]])
            calls.append(k)
            return reference.energies[:k].copy(), v, [np.zeros(k)]
        with patch.object(low, "lobpcg", side_effect=rotated):
            result = low.solve_iterative(doc, initial_count=4, max_count=16, memory_bytes=MEMORY, solver="adaptive")
        # Keep the original alternating-fault input. Same-start refinement now
        # obtains a correct direction, independently checked against full ED.
        self.assertIn(1, result.window['diagnostic_candidates'])
        self.assertLess(np.linalg.norm(result.states[:, :1]-reference.states[:, :1] @
            (reference.states[:, :1].conj().T @ result.states[:, :1])), 1e-5)
        def always_biased(operator, initial, **kwargs):
            calls[:] = [1]
            return rotated(operator, initial, **kwargs)
        def unchanged_residual_frame(operator, initial, **kwargs):
            action = operator @ initial
            energies = np.real(np.sum(initial.conj()*action, axis=0))
            residuals = np.linalg.norm(action-initial*energies, axis=0)
            return energies, initial.copy(), [{'residuals': residuals.tolist()}]
        with patch.object(low, 'lobpcg', side_effect=always_biased), \
             patch.object(block_ritz, 'solve', side_effect=unchanged_residual_frame):
            result = low.solve_iterative(doc, initial_count=4, max_count=16, memory_bytes=MEMORY, solver='adaptive')
        self.assertEqual(result.window["status"], "partially_stable")
        self.assertEqual(len(result.energies), 8)
        self.assertIn(4, result.window["diagnostic_candidates"])
        self.assertNotIn(1, result.window["diagnostic_candidates"])
        rows = low.empirical_prefixes(result.summary(), ratio_limit=.1)
        self.assertFalse(rows[0]["empirical_eligible"])
        self.assertTrue(rows[3]["empirical_eligible"])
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

    def test_real_block_search_matches_complete_spectrum_and_complex_search(self):
        rng = np.random.default_rng(402)
        u = np.linalg.qr(rng.normal(size=(80, 80)))[0]
        exact = np.r_[[-9.]*5, [-1.]*4, np.linspace(0, 9, 71)]
        matrix = (u*exact) @ u.T
        initial = rng.normal(size=(80, 10))
        options = dict(wanted=9, basis_limit=60, max_iterations=150, tolerance=1e-10)
        for dtype in (np.float64, np.complex128):
            e, v, _ = block_ritz.solve(matrix, initial.astype(dtype), **options)
            low.validate_pairs(matrix, e[:9], v[:, :9], tolerance=1e-8)
            self.assertEqual(v.dtype, np.dtype(dtype))
            np.testing.assert_allclose(e[:9], exact[:9], atol=1e-10)
            self.assertLess(np.linalg.norm(v[:, :5]-u[:, :5] @ (u[:, :5].T @ v[:, :5])), 1e-8)

    def test_preconditioning_changes_search_cost_without_changing_the_eigenproblem(self):
        exact = np.r_[[-3.]*4, [-2.99]*4, np.linspace(0, 20, 120)]
        matrix = np.diag(exact)
        initial = np.random.default_rng(379).normal(size=(128, 8))
        options = dict(wanted=4, basis_limit=32, max_iterations=200, tolerance=1e-10)
        lengths = []
        for scaling in (None, np.diag(.1/(exact+3.1))):
            e, v, history = block_ritz.solve(matrix, initial, **options, preconditioner=scaling)
            low.validate_pairs(matrix, e[:4], v[:, :4], tolerance=1e-8)
            np.testing.assert_allclose(e[:4], exact[:4], atol=1e-10)
            self.assertLess(np.linalg.norm(v[4:, :4]), 1e-8)
            lengths.append(len(history))
        self.assertLess(lengths[1], lengths[0])


class AdversarialWindowTest(unittest.TestCase):
    """Known full spectra challenge the policy, independently of lattice parsing.

    Only the operator factory is replaced. Real block solvers, residual checks,
    expansion decisions and orthogonal searches execute on the selected matrix.
    These are numerical-method controls, not physical realization studies.
    """

    def solve_matrix(self, matrix, *, seed=0, initial=2, minimum=8, maximum=24, ratio=.1):
        document = tiny_document()
        operator = Hamiltonian(dense.interpret(low.prepare_numerical_input(document)), {},
            {"status": "exact", "method": "controlled_Hermitian_test_matrix"},
            memory_bytes=MEMORY, chunk_rows=256, observer=None)
        operator._matmat = lambda vectors: matrix @ vectors
        operator.dtype = matrix.dtype
        operator.diagonal = lambda: np.diag(matrix).real
        operator.norm_bound = float(np.linalg.norm(matrix, np.inf))
        with patch.object(low, "compile_hamiltonian", return_value=operator):
            return low.solve_iterative(document, initial_count=initial, minimum_count=minimum,
                max_count=maximum, memory_bytes=MEMORY, max_iterations=160,
                solver="adaptive", seed=seed, ratio_limit=ratio)

    def test_ground_multiplicity_exceeds_initial_working_block(self):
        e = np.r_[np.zeros(12), np.linspace(1, 4, 244)]
        for seed in (0, 7, 23):
            with self.subTest(seed=seed):
                result = self.solve_matrix(np.diag(e), seed=seed)
                self.assertGreaterEqual(len(result.energies), 14)
                np.testing.assert_allclose(result.energies[:12], 0, atol=1e-8)
                self.assertIn(12, result.window["diagnostic_candidates"])
                self.assertEqual(result.window["search_assessment"]["status"], "empirically_checked")
                self.assertIsNone(result.window["search_assessment"]["selected_manifold_count"])
                run.validate_prefix_evidence(result.summary())

    def test_degeneracy_beyond_allocation_never_closes_the_window(self):
        e = np.r_[np.zeros(40), np.linspace(1, 4, 216)]
        for seed in (1, 9, 31):
            with self.subTest(seed=seed):
                result = self.solve_matrix(np.diag(e), seed=seed, maximum=16)
                self.assertEqual(result.window["status"], "unresolved")
                self.assertEqual(result.window["diagnostic_candidates"], [])
                self.assertEqual(result.window["search_assessment"]["checked_prefix_count"], 0)
                self.assertTrue(result.window["search_assessment"]["upper_edge_open"])

    def test_same_omission_across_all_unconstrained_starts_is_challenged(self):
        e = np.r_[-5., np.linspace(0, 4, 255)]
        native = low.lobpcg
        calls = []
        def omit(operator, initial, **kwargs):
            calls.append(kwargs.get("Y") is not None)
            if kwargs.get("Y") is not None:
                return native(operator, initial, **kwargs)
            k = initial.shape[1]
            return e[1:k+1].copy(), np.eye(256, dtype=np.float64)[:, 1:k+1], [np.zeros(k)]
        with patch.object(low, "lobpcg", side_effect=omit):
            result = self.solve_matrix(np.diag(e), initial=4, minimum=4, maximum=16)
        self.assertFalse(any(calls))
        self.assertEqual(result.window["search_assessment"]["complement_search"]["method"],
                         spectral_window.POLYNOMIAL_METHOD)
        self.assertEqual(result.window["search_assessment"]["reason"], "additional_low_direction_observed")
        self.assertEqual(result.window["diagnostic_candidates"], [])
        self.assertEqual(result.window["status"], "unresolved")
        self.assertLess(result.window["search_assessment"]["complement_search"]["history"][-1]["rayleigh_upper"], -4.9)
        run.validate_prefix_evidence(result.summary())

    def test_failed_later_expansion_keeps_the_original_complement_boundary(self):
        e = np.r_[-5., np.linspace(0, 4, 255)]
        native = low.lobpcg
        def omit_then_fail(operator, initial, **kwargs):
            if kwargs.get("Y") is not None:
                return native(operator, initial, **kwargs)
            k = initial.shape[1]
            if k > 16:
                raise ValueError("bounded larger-frame failure")
            return e[1:k+1].copy(), np.eye(256, dtype=np.float64)[:, 1:k+1], [np.zeros(k)]
        with patch.object(low, "lobpcg", side_effect=omit_then_fail), \
             patch.object(block_ritz, "solve", side_effect=ValueError("bounded fallback failure")):
            result = self.solve_matrix(np.diag(e), initial=4, minimum=4, maximum=16)
        self.assertEqual(len(result.energies), 8)
        self.assertEqual(result.window["status"], "unresolved")
        self.assertEqual(result.window["search_assessment"]["checked_prefix_count"], 4)
        self.assertEqual(result.window["search_assessment"]["complement_search"]["status"],
                         "additional_low_direction_observed")
        run.validate_prefix_evidence(result.summary())

    def test_allocation_limited_prefix_needs_its_own_complement_check(self):
        e = np.r_[np.zeros(4), np.ones(36), np.linspace(2, 4, 216)]
        def bounded(operator, initial, **kwargs):
            k = initial.shape[1]
            if k > 16:
                raise ValueError("Larger excited frame exceeds this solve allocation")
            return e[:k].copy(), np.eye(256, dtype=np.float64)[:, :k], [np.zeros(k)]
        with patch.object(low, "lobpcg", side_effect=bounded), \
             patch.object(block_ritz, "solve", side_effect=ValueError("No larger converged frame")):
            result = self.solve_matrix(np.diag(e), initial=2, minimum=8, maximum=12)
        assessment = result.window["search_assessment"]
        self.assertEqual(result.window["status"], "partially_stable")
        self.assertEqual(assessment["status"], "partially_checked")
        self.assertFalse(assessment["whole_observation_window_checked"])
        self.assertEqual(assessment["checked_prefix_count"], 4)
        self.assertEqual(result.window["diagnostic_candidates"], [4])
        self.assertTrue(assessment["at_allocation_limit"])
        self.assertIsNone(assessment["selected_manifold_count"])
        self.assertTrue(any(a["status"] == "failed_returned_pair_checks" for a in result.attempts))
        run.validate_prefix_evidence(result.summary())

    def test_nonuniform_near_degenerate_and_nested_clusters_keep_all_boundaries(self):
        e = [0., 1e-8, 2e-8, .002, .007, .017, .024, .037, .6, .61, 1.7]
        cuts, clusters = spectral_window.boundaries(e, [1e-7]*len(e), 0.)
        self.assertEqual(clusters[0]["count"], 3)
        # q=8 is a legitimate competing low-energy cut despite an uneven
        # internal ladder. Neither the largest gap nor a fixed ratio elects q.
        self.assertTrue(cuts[7]["resolved_in_returned_frame"])
        self.assertTrue(cuts[9]["resolved_in_returned_frame"])
        self.assertEqual(len(cuts), len(e)-1)
        self.assertTrue(clusters[-1]["touches_upper_edge"])

    def test_energy_offset_cannot_create_false_gap_resolution(self):
        cuts, _ = spectral_window.boundaries([1e12, 1e12+1e-4], [1e-12, 1e-12], 0.)
        self.assertFalse(cuts[0]["resolved_in_returned_frame"])
        cuts, clusters = spectral_window.boundaries([0., 1e-10, 1.], [1e-8]*3, 0.)
        self.assertEqual(clusters[0]["count"], 2)
        self.assertTrue(cuts[1]["resolved_in_returned_frame"])

    def test_accurate_boundary_vectors_do_not_hide_internal_prefix_uncertainty(self):
        energies = [1e5, 1e5+.2, 1e5+.4, 1e5+.4001, 1e5+1]
        residuals = [4e-4, 1e-10, 1e-10, 1e-10, 1e-10]
        cuts, _ = spectral_window.boundaries(energies, residuals, 0.)
        self.assertTrue(cuts[2]["resolved_in_returned_frame"])
        self.assertFalse(spectral_window.prefix_separated(energies, residuals, 0., 3))

    def test_gap_ratio_does_not_select_or_stop_a_nonuniform_low_energy_ladder(self):
        e = np.r_[[0., .01, .04, .09, .13, .21, .27, .32], np.linspace(.8, 4, 248)]
        results = [self.solve_matrix(np.diag(e), initial=4, minimum=4, ratio=ratio)
                   for ratio in (.001, .9)]
        self.assertEqual(results[0].window["diagnostic_candidates"], results[1].window["diagnostic_candidates"])
        self.assertEqual(results[0].window["search_assessment"], results[1].window["search_assessment"])
        for result in results:
            self.assertIn(4, result.window["diagnostic_candidates"])
            self.assertEqual([a["seed"] for a in result.attempts], [a["seed"] for a in results[0].attempts])
            # Downstream partial probes use the retained candidate rule, too.
            self.assertIn(4, [r["q"] for r in low.empirical_prefixes(result.summary(), ratio_limit=.001)
                              if r["empirical_eligible"]])
            run.validate_prefix_evidence(result.summary())

    def test_rotated_cluster_and_small_exterior_gap_against_complete_spectrum(self):
        rng = np.random.default_rng(95)
        u = np.linalg.qr(rng.normal(size=(256, 256)) + 1j*rng.normal(size=(256, 256)))[0]
        for gap in (1., 1e-5):
            with self.subTest(gap=gap):
                e = np.r_[np.linspace(0, 3e-9, 7), gap+np.linspace(0, 4, 249)]
                matrix = (u*e) @ u.conj().T
                result = self.solve_matrix(matrix, seed=16)
                if result.quality["status"] == "passed_returned_pair_checks":
                    np.testing.assert_allclose(result.energies, e[:len(result.energies)], atol=2e-8)
                if 7 in result.window["diagnostic_candidates"]:
                    v = result.states[:, :7]
                    self.assertLess(np.linalg.norm(v-u[:, :7]@(u[:, :7].conj().T@v)), 1e-5)
                self.assertIsNone(result.window["search_assessment"]["selected_manifold_count"])

    def test_reopened_metadata_cannot_promote_an_unchecked_complement(self):
        result = self.solve_matrix(np.diag(np.linspace(0, 4, 256)), initial=4, minimum=4)
        summary = result.summary()
        self.assertEqual(summary["window"]["search_assessment"]["status"], "empirically_checked")
        for mutation in ("cut", "decision", "orthogonality", "unique_q"):
            with self.subTest(mutation=mutation):
                changed = deepcopy(summary)
                audit = changed["window"]["search_assessment"]
                if mutation == "cut":
                    audit["boundaries"][0]["resolved_in_returned_frame"] = False
                elif mutation == "decision":
                    audit["checked_prefix_count"] += 1
                elif mutation == "orthogonality":
                    audit["complement_search"]["parameters"]["orthogonality_frobenius"] = .1
                else:
                    audit["selected_manifold_count"] = 1
                with self.assertRaises(ValueError):
                    run.validate_prefix_evidence(changed)


if __name__ == "__main__":
    unittest.main()
