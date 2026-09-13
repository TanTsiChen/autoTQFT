"""Complete small Hermitian references for the standard native calling boundary.

Run this suite in each installed real-double and complex-double PETSc runtime.
The production ED job boundary, not a dtype cast, separates native scalar builds.
"""

import unittest
from unittest.mock import patch
import tempfile
from pathlib import Path

import numpy as np
from scipy.sparse.linalg import LinearOperator

from autotqft.realization import ed_qualification, low_energy, slepc_solver


class StandardHermitianSolverTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from petsc4py import PETSc
        cls.dtype = np.dtype(PETSc.ScalarType)
        if cls.dtype not in (np.dtype('float64'), np.dtype('complex128')):
            raise AssertionError('Native qualification must use double arithmetic.')

    def problem(self, *, degenerate=False):
        rng = np.random.default_rng(216004)
        z = rng.standard_normal((120, 120))
        if self.dtype.kind == 'c':
            z = z+1j*rng.standard_normal(z.shape)
        basis = np.linalg.qr(z)[0]
        energies = (np.r_[np.zeros(7), np.ones(9), np.linspace(2., 5., 104)]
                    if degenerate else np.linspace(-2., 5., 120))
        h = (basis*energies) @ basis.conj().T
        h = (h+h.conj().T)/2
        exact, states = np.linalg.eigh(h)
        return h, exact, states

    def solve(self, h, count, method, **kwargs):
        rng = np.random.default_rng(216005)
        initial = rng.standard_normal((len(h), count))
        if self.dtype.kind == 'c':
            initial = initial+1j*rng.standard_normal(initial.shape)
        return slepc_solver.solve(h, initial, count, method=method,
            absolute_tolerance=kwargs.pop('absolute_tolerance', 1e-12),
            max_iterations=kwargs.pop('max_iterations', 800), seed=216006, **kwargs)

    def compare(self, h, energies, states, reference, count):
        result = ed_qualification.assess_eigenpairs(energies, states, *reference,
            requested_count=count, energy_tolerance=1e-8, subspace_tolerance=2e-7,
            cluster_tolerance=1e-9, hamiltonian=h, residual_tolerance=1e-10)
        self.assertEqual(result['status'], 'passed', result)

    def test_both_standard_methods_match_the_complete_small_spectrum(self):
        h, exact, reference = self.problem()
        for method in ('lobpcg', 'gd'):
            with self.subTest(method=method):
                energies, states, native = self.solve(h, 8, method)
                self.assertEqual(native['status'], 'returned', native)
                self.assertEqual(states.dtype, self.dtype)
                self.assertEqual(energies.dtype, np.dtype('float64'))
                self.compare(h, energies, states, (exact, reference), 8)

    def test_complete_degenerate_clusters_and_a_cut_cluster(self):
        h, exact, reference = self.problem(degenerate=True)
        for count in (4, 16):
            with self.subTest(count=count):
                energies, states, native = self.solve(h, count, 'gd')
                self.assertEqual(native['status'], 'returned', native)
                self.compare(h, energies, states, (exact, reference), count)

    def test_retained_initial_spaces_expand_to_the_correct_lowest_states(self):
        # The old window cuts the seven-fold ground cluster and then the
        # nine-fold excited cluster. Every call must recover the actual
        # lowest k, including new directions within those degenerate spaces.
        for degenerate in (False, True):
            h, exact, reference = self.problem(degenerate=degenerate)
            for method in ('lobpcg', 'gd'):
                states = None
                for count in (4, 8, 16):
                    with self.subTest(degenerate=degenerate, method=method, count=count):
                        operator = LinearOperator(h.shape, dtype=self.dtype,
                            matvec=lambda x: h @ x, matmat=lambda x: h @ x)
                        operator.norm_bound = float(np.linalg.norm(h, np.inf))
                        operator.energy_origin = lambda: 0.
                        operator.hermiticity = {'status': 'exact', 'method': 'controlled_Hermitian_test_matrix'}
                        retained = 0 if states is None else states.shape[1]
                        old = None if states is None else states.copy()
                        energies, states, quality, attempt = low_energy._iterative_frame(
                            operator, count, seed=216005+count, tolerance=1e-10,
                            absolute_residual_target=1e-12, max_iterations=800,
                            observer=None, kernel=method, initial_states=states)
                        self.assertEqual(attempt['native']['status'], 'returned', attempt)
                        self.assertEqual(quality['status'], 'passed_returned_pair_checks')
                        self.assertEqual(attempt['initial_space']['retained_state_count'], retained)
                        self.compare(h, energies, states, (exact, reference), count)
                        if old is not None:
                            self.assertLess(np.linalg.norm(old-states @ (states.conj().T @ old)), 2e-7)

    def test_small_gd_window_expansion_preserves_degenerate_multiplicity(self):
        for seed in range(4):
            rng = np.random.default_rng(83100+seed)
            raw = rng.normal(size=(8, 8))
            if self.dtype.kind == 'c':
                raw = raw+1j*rng.normal(size=raw.shape)
            u = np.linalg.qr(raw)[0]
            h = (u*np.repeat([-.7, -.1, .4, .5], 2)) @ u.conj().T
            h = (h+h.conj().T)/2
            exact, reference = np.linalg.eigh(h)
            operator = LinearOperator(h.shape, dtype=self.dtype,
                matvec=lambda x: h @ x, matmat=lambda x: h @ x)
            operator.norm_bound = float(np.linalg.norm(h, np.inf))
            operator.energy_origin = lambda: 0.
            operator.hermiticity = {'status': 'exact', 'method': 'controlled_Hermitian_test_matrix'}
            states = None
            for count in (3, 5, 6):
                with self.subTest(seed=seed, count=count):
                    energies, states, quality, attempt = low_energy._iterative_frame(
                        operator, count, seed=83110+seed, tolerance=1e-10,
                        absolute_residual_target=1e-12, max_iterations=800,
                        observer=None, kernel='gd', initial_states=states)
                    self.assertEqual(attempt['native']['status'], 'returned', attempt)
                    self.assertEqual(quality['status'], 'passed_returned_pair_checks')
                    self.compare(h, energies, states, (exact, reference), count)

    def test_small_degenerate_requests_retain_the_requested_window_at_restart(self):
        # QuSpin found a missing lower doublet member for k=6 in dimension 8.
        # Exercise several full/cut cluster boundaries and unrelated rotated
        # matrices, rather than merely checking the chosen native parameter.
        for seed in range(8):
            rng = np.random.default_rng(83100+seed)
            raw = rng.normal(size=(8, 8))
            if self.dtype.kind == 'c':
                raw = raw+1j*rng.normal(size=raw.shape)
            u = np.linalg.qr(raw)[0]
            h = (u*np.repeat([-.7, -.1, .4, .5], 2)) @ u.conj().T
            h = (h+h.conj().T)/2
            exact, reference = np.linalg.eigh(h)
            for count in (3, 5, 6, 7):
                with self.subTest(seed=seed, count=count):
                    energies, states, native = self.solve(h, count, 'gd')
                    if count == 7 and native['status'] == 'native_partial_return':
                        # The near-complete request can still exhaust native
                        # iterations. It has no complete seven-state claim;
                        # every actually returned state must remain correct.
                        self.assertLess(len(energies), count)
                        self.compare(h, energies, states, (exact, reference), len(energies))
                    else:
                        self.assertEqual(native['status'], 'returned', native)
                        self.compare(h, energies, states, (exact, reference), count)

    def test_block_action_uses_the_same_physical_matmat(self):
        h, exact, reference = self.problem()
        widths = []
        def action(vectors):
            widths.append(vectors.shape[1] if vectors.ndim == 2 else 1)
            return h @ vectors
        op = LinearOperator(h.shape, matvec=action, matmat=action, dtype=self.dtype)
        # Initial block allocation is independent of the Hamiltonian wrapper.
        rng = np.random.default_rng(216007)
        initial = rng.standard_normal((len(h), 8)).astype(self.dtype)
        energies, states, native = slepc_solver.solve(op, initial, 8, method='lobpcg',
            absolute_tolerance=1e-12, max_iterations=800, seed=216008)
        self.assertGreater(native['block_actions'], 0)
        self.assertGreater(max(widths), 1)
        self.assertEqual(native['numMatvecs'], sum(widths))
        self.compare(h, energies, states, (exact, reference), 8)

    def test_progress_does_not_present_uncomputed_native_errors_as_zero_residuals(self):
        h, _, _ = self.problem()
        for method in ('lobpcg', 'gd'):
            events = []
            self.solve(h, 8, method, observer=events.append)
            rows = [e for e in events if 'estimated_residuals' in e]
            self.assertTrue(rows)
            for row in rows:
                self.assertEqual(len(row['estimated_residuals']), row['residual_prefix_count'])
                self.assertLessEqual(row['residual_prefix_count'], row['native_converged']+1)
                if method == 'gd':
                    self.assertLessEqual(row['residual_prefix_count'], row['native_converged'])

    def test_nonconvergence_remains_a_partial_return(self):
        h, _, _ = self.problem()
        for method in ('lobpcg', 'gd'):
            with self.subTest(method=method):
                energies, states, native = self.solve(h, 8, method, max_iterations=1)
                self.assertEqual(native['status'], 'native_partial_return')
                self.assertLess(len(energies), 8)
                self.assertEqual(states.shape, (len(h), len(energies)))

    def test_positive_preconditioning_preserves_the_requested_eigenspaces(self):
        h, exact, reference = self.problem()
        scale = 1/(h.diagonal().real-exact[0]+1.)
        preconditioner = LinearOperator(h.shape, dtype=np.float64,
            matvec=lambda v: scale*v, matmat=lambda v: scale[:, None]*v)
        for method in ('lobpcg', 'gd'):
            with self.subTest(method=method):
                energies, states, native = self.solve(h, 8, method, preconditioner=preconditioner)
                self.assertEqual(native['status'], 'returned', native)
                self.compare(h, energies, states, (exact, reference), 8)

    def test_robust_method_can_compute_more_than_one_fifth_of_the_spectrum(self):
        h, exact, reference = self.problem(degenerate=True)
        for count in (40, 80):
            with self.subTest(count=count):
                energies, states, native = self.solve(h, count, 'gd')
                self.assertEqual(native['status'], 'returned', native)
                self.assertEqual(native['requested_count'], count)
                self.assertLessEqual(count+native['block_size'], native['basis_limit'])
                self.compare(h, energies, states, (exact, reference), count)

    def test_nearly_complete_request_does_not_promote_a_native_partial_return(self):
        h, exact, reference = self.problem(degenerate=True)
        count = len(h)-1
        energies, states, native = self.solve(h, count, 'gd')
        self.assertEqual(native['requested_count'], count)
        comparison = ed_qualification.assess_eigenpairs(energies, states, exact, reference,
            requested_count=count, energy_tolerance=1e-8, subspace_tolerance=2e-7,
            cluster_tolerance=1e-9, hamiltonian=h, residual_tolerance=1e-10)
        if native['status'] == 'returned':
            self.assertEqual(comparison['status'], 'passed', comparison)
        else:
            self.assertEqual(native['status'], 'native_partial_return', native)
            self.assertLess(len(energies), count)
            self.assertEqual(comparison['status'], 'failed', comparison)
            self.compare(h, energies, states, (exact, reference), len(energies))

    def test_observation_failure_does_not_change_the_numerical_result(self):
        h, exact, reference = self.problem()
        def broken(event):
            raise RuntimeError('Read-only progress sink failed.')
        first = self.solve(h, 8, 'lobpcg')
        observed = self.solve(h, 8, 'lobpcg', observer=broken)
        self.assertGreater(observed[2]['observation_failures'], 0)
        self.assertEqual(first[2]['native_rng_seed'], observed[2]['native_rng_seed'])
        np.testing.assert_array_equal(first[0], observed[0])
        np.testing.assert_array_equal(first[1], observed[1])
        self.compare(h, *observed[:2], (exact, reference), 8)

    def test_original_rotated_multiplet_control_uses_the_standard_kernel(self):
        complex_ = self.dtype.kind == 'c'
        rng = np.random.default_rng(708 if complex_ else 402)
        draw = rng.normal(size=(80, 80))
        if complex_:
            draw = draw+1j*rng.normal(size=draw.shape)
        basis = np.linalg.qr(draw)[0]
        exact = (np.r_[[-9.]*4, [-1.]*6, np.linspace(0, 9, 70)] if complex_ else
                 np.r_[[-9.]*5, [-1.]*4, np.linspace(0, 9, 71)])
        matrix = (basis*exact) @ basis.conj().T
        count = 8 if complex_ else 9
        energies, states, native = self.solve(matrix, count, 'gd')
        self.assertEqual(native['status'], 'returned', native)
        self.compare(matrix, energies, states, np.linalg.eigh(matrix), count)
        ground = 4 if complex_ else 5
        self.assertLess(np.linalg.norm(states[:, :ground]-basis[:, :ground] @
            (basis[:, :ground].conj().T @ states[:, :ground])), 1e-8)

    def test_original_preconditioned_control_preserves_the_physical_subspace(self):
        exact = np.r_[[-3.]*4, [-2.99]*4, np.linspace(0, 20, 120)]
        matrix = np.diag(exact).astype(self.dtype)
        for scaling in (None, np.diag(.1/(exact+3.1))):
            energies, states, native = self.solve(matrix, 4, 'gd', preconditioner=scaling,
                absolute_tolerance=1e-10, max_iterations=200)
            self.assertEqual(native['status'], 'returned', native)
            self.compare(matrix, energies, states, np.linalg.eigh(matrix), 4)
            self.assertLess(np.linalg.norm(states[4:, :4]), 1e-8)
            self.assertGreater(native['numMatvecs'], 0)

    def test_precision_or_scalar_mismatch_is_not_silently_cast(self):
        wrong = np.dtype('float64' if self.dtype.kind == 'c' else 'complex128')
        with self.assertRaisesRegex(ValueError, 'matching real-double or complex-double'):
            slepc_solver.runtime(wrong)
        with self.assertRaises(ValueError):
            slepc_solver.runtime(np.dtype('float32'))

    def test_hamiltonian_implementation_failure_is_not_numerical_nonconvergence(self):
        h, _, _ = self.problem()
        def broken(vector):
            raise RuntimeError('Invalid physical action in control.')
        op = LinearOperator(h.shape, matvec=broken, matmat=broken, dtype=self.dtype)
        from petsc4py import PETSc
        with self.assertRaises((RuntimeError, SystemError, PETSc.Error)) as caught:
            slepc_solver.solve(op, np.ones((len(h), 8), dtype=self.dtype), 8, method='gd',
                absolute_tolerance=1e-12, max_iterations=800, seed=216009)
        self.assertIsNone(slepc_solver._numerical_failure(caught.exception, PETSc))

    def case(self, family='first_gap', **options):
        case = ed_qualification.make_case(family, 216100+int(self.dtype.kind == 'c'), qubits=7)
        case['options'].update(initial_count=4, minimum_count=8, max_count=16, **options)
        self.assertEqual(case['matrix'].dtype, self.dtype)
        return case

    def test_public_default_and_robust_paths_match_full_diagonalization(self):
        from autotqft.realization import low_energy_run
        for method in ('default', 'robust'):
            with self.subTest(method=method):
                checked, summary = ed_qualification.run_case(self.case(solver=method))
                self.assertEqual(checked['eigenpair_comparison']['status'], 'passed', checked)
                self.assertEqual(checked['errors'], [])
                for seed in {a['seed'] for a in summary['attempts']}:
                    rows = [a for a in summary['attempts'] if a['seed'] == seed]
                    self.assertLessEqual(len(rows), 2)
                    self.assertTrue(all(a['working_count'] == a['requested_count'] for a in rows))
                    if len(rows) == 2:
                        self.assertEqual(rows[0]['requested_count'], rows[1]['requested_count'])
                        self.assertEqual(rows[1]['native']['algorithm'], 'block_generalized_Davidson')
                low_energy_run.validate_prefix_evidence(summary)

    def test_nonconverged_default_uses_one_standard_recovery(self):
        native, calls = slepc_solver.solve, []
        def nonconverged(operator, initial, count, **options):
            calls.append((options['method'], count, options['seed']))
            if options['method'] == 'lobpcg':
                return np.empty(0), np.empty((operator.shape[0], 0), dtype=self.dtype), {
                    'status': 'native_partial_return', 'requested_count': count,
                    'returned_count': 0, 'numMatvecs': 0}
            return native(operator, initial, count, **options)
        with patch.object(slepc_solver, 'solve', side_effect=nonconverged):
            checked, summary = ed_qualification.run_case(self.case())
        self.assertEqual(checked['eigenpair_comparison']['status'], 'passed', checked)
        for i in range(0, len(calls), 2):
            self.assertEqual(calls[i][0], 'lobpcg')
            self.assertEqual(calls[i+1], ('gd', *calls[i][1:]))
        self.assertTrue(any(a.get('recovery_reason') for a in summary['attempts']))

    def test_failed_reused_gd_expansion_recovers_the_complete_requested_spectrum(self):
        native, inputs = slepc_solver.solve, []
        def failed_expansion(operator, initial, count, **options):
            if count == 16:
                inputs.append(initial.copy())
                if len(inputs) == 1:
                    return np.empty(0), np.empty((operator.shape[0], 0), dtype=self.dtype), {
                        'status': 'native_partial_return', 'requested_count': count,
                        'returned_count': 0, 'numMatvecs': 0}
            return native(operator, initial, count, **options)
        case = self.case(solver='robust')
        case['options']['minimum_count'] = 16
        with patch.object(slepc_solver, 'solve', side_effect=failed_expansion):
            checked, summary = ed_qualification.run_case(case)
        self.assertEqual(checked['eigenpair_comparison']['status'], 'passed', checked)
        self.assertEqual(summary['returned_count'], 16)
        attempts = [a for a in summary['attempts'] if a['requested_count'] == 16]
        self.assertEqual(attempts[0]['returned_count'], 0)
        self.assertEqual(attempts[0]['initial_space']['retained_state_count'], 8)
        self.assertEqual(attempts[1]['initial_space']['retained_state_count'], 0)
        self.assertEqual(attempts[1]['recovery_reason'], 'retained_initial_space_failed')
        self.assertEqual(attempts[0]['seed'], attempts[1]['seed'])
        self.assertFalse(np.array_equal(inputs[0], inputs[1]))
        self.assertEqual(len(summary['quality']['stability']['start_comparisons']), 1)
        for seed in {a['seed'] for a in summary['attempts']}:
            rows = [a for a in summary['attempts'] if a['seed'] == seed]
            self.assertLessEqual(len(rows), summary['window']['native_calls_per_start_max'])
            self.assertLessEqual(sum(a['max_iterations'] for a in rows),
                                 summary['window']['iteration_allocation_per_start_max'])

    def test_failed_reused_and_cold_gd_keep_the_previous_frame_without_retrying(self):
        native, calls = slepc_solver.solve, []
        def failed_expansion(operator, initial, count, **options):
            if count == 16:
                calls.append((options['method'], options['seed']))
                return np.empty(0), np.empty((operator.shape[0], 0), dtype=self.dtype), {
                    'status': 'native_partial_return', 'requested_count': count,
                    'returned_count': 0, 'numMatvecs': 0}
            return native(operator, initial, count, **options)
        case = self.case(solver='robust')
        case['options']['minimum_count'] = 16
        with patch.object(slepc_solver, 'solve', side_effect=failed_expansion):
            checked, summary = ed_qualification.run_case(case)
        self.assertEqual(len(calls), 2)
        self.assertEqual(calls[0], calls[1])
        self.assertEqual(summary['returned_count'], 8)
        self.assertEqual(summary['window']['status'], 'unresolved')
        self.assertEqual(summary['window']['reason'], 'native_partial_shorter_than_retained_window')
        self.assertEqual(checked['accepted_counts'], [])

    def test_failure_of_both_methods_keeps_the_whole_request_unresolved(self):
        calls = []
        def nonconverged(operator, initial, count, **options):
            calls.append(options['method'])
            return np.empty(0), np.empty((operator.shape[0], 0), dtype=self.dtype), {
                'status': 'native_partial_return', 'requested_count': count,
                'returned_count': 0, 'numMatvecs': 0}
        case = self.case()
        case['options'].update(initial_count=8, max_count=8)
        with patch.object(slepc_solver, 'solve', side_effect=nonconverged):
            checked, summary = ed_qualification.run_case(case)
        self.assertEqual(calls, ['lobpcg', 'gd'])
        self.assertEqual(checked['eigenpair_comparison']['status'], 'failed')
        self.assertEqual(summary['window']['status'], 'unresolved')
        self.assertEqual(summary['returned_count'], 0)
        self.assertEqual(checked['accepted_counts'], [])

    def test_small_residual_does_not_hide_an_omitted_lowest_state(self):
        case = self.case()
        case['fault'] = 'omit_lowest'
        checked, summary = ed_qualification.run_case(case)
        self.assertEqual(checked['eigenpair_comparison']['status'], 'failed')
        self.assertEqual(checked['accepted_counts'], [])
        self.assertTrue(all(a['status'] == 'passed_returned_pair_checks' for a in summary['attempts']))

    def test_public_code_failure_is_not_converted_to_robust_recovery(self):
        calls = []
        def broken(*args, **kwargs):
            calls.append(kwargs['method'])
            raise RuntimeError('Injected implementation failure.')
        with patch.object(slepc_solver, 'solve', side_effect=broken):
            with self.assertRaisesRegex(RuntimeError, 'implementation failure'):
                ed_qualification.run_case(self.case())
        self.assertEqual(calls, ['lobpcg'])

    def test_physical_archive_reopens_with_the_same_real_or_complex_frame(self):
        from autotqft.realization import low_energy, low_energy_run, dense_reference
        axis = 'X' if self.dtype.kind == 'f' else 'Y'
        document = ed_qualification._document(7, [(2**j, 64, [(j, axis)]) for j in range(7)])
        reference = dense_reference.solve(document, max_dimension=128, tolerance=1e-10)
        result = low_energy.solve_iterative(document, initial_count=4, max_count=8,
            memory_bytes=2**30, solver='robust', tolerance=1e-10, count_max_sectors=128)
        self.assertEqual(result.quality['stability']['counted_interval_stop_rule'], 'count_and_independent_start')
        self.assertTrue(result.window['diagnostic_candidates'])
        self.compare(reference.matrix, result.energies, result.states,
                     (reference.energies, reference.states), len(result.energies))
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/'frame'
            binding = low_energy_run.save(result, path)
            reopened, _ = low_energy_run.reopen(path,
                expected_manifest_sha256=binding['sha256'], memory_bytes=2**30)
        np.testing.assert_array_equal(reopened.energies, result.energies)
        np.testing.assert_array_equal(reopened.states, result.states)
        self.assertEqual(reopened.states.dtype, self.dtype)


if __name__ == '__main__':
    unittest.main()
