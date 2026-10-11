"""Actual standard ED solves and independent measurements.

Run ED controls in separate real-double and complex-double PETSc processes.
Dense matrices below are independent small references, not iterative inputs.
"""

from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from scipy.linalg import eigh
from scipy.sparse.linalg import LinearOperator

from autotqft.numerical import ed, slepc_solver, vectors
from autotqft.numerical.states_test import basis_for, independent_schmidt


def spin_problem(dtype, *, free_pair=False, field=.41):
    n = 7
    x = np.array([[0., 1.], [1., 0.]])
    z = np.diag([1., -1.])
    terms = []
    active = n-2 if free_pair else n
    for i in range(active):
        terms += [(-field, ((i, x),)), (-.27, ((i, z),))]
        if i+1 < active:
            terms += [(-.83, ((i, z), (i+1, z)))]
        if dtype.kind == 'c':
            terms += [(.13, ((i, np.array([[0., -1j], [1j, 0.]])),))]

    def apply(columns):
        shape = columns.shape
        tensor = columns.reshape((2,)*n+(-1,))
        total = np.zeros_like(tensor)
        for coefficient, factors in terms:
            value = tensor
            for site, factor in factors:
                value = np.moveaxis(np.tensordot(factor, value, axes=(1, site)), 0, site)
            total += coefficient*value
        return total.reshape(shape)

    full = np.zeros((2**n, 2**n), dtype=dtype)
    for coefficient, factors in terms:
        value = np.ones((1, 1), dtype=dtype)
        for i in range(n):
            value = np.kron(value, dict(factors).get(i, np.eye(2)))
        full += coefficient*value
    operator = LinearOperator(full.shape, dtype=dtype, matvec=apply, matmat=apply)
    return operator, full, basis_for([2]*n)


class MatrixFreeComposition(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from petsc4py import PETSc
        cls.dtype = np.dtype(PETSc.ScalarType)

    def compare(self, h, energies, states):
        exact, reference = eigh(h)
        np.testing.assert_allclose(energies, exact[:len(energies)], atol=1e-8, rtol=0)
        self.assertLess(np.linalg.norm(h @ states-states*energies), 1e-8)
        if len(energies) and (len(energies) == len(exact) or exact[len(energies)]-exact[len(energies)-1] > 1e-7):
            self.assertLess(np.linalg.norm(states @ states.conj().T-
                                          reference[:, :len(energies)] @ reference[:, :len(energies)].conj().T), 2e-7)

    def check_residual_report(self, h, energies, states, diagnostic):
        # Independent full-matrix action, without the matrix-free callback or
        # an energy-dependent denominator from the implementation under test.
        reference = np.linalg.norm(h @ states-states*energies, axis=0)/np.linalg.norm(states, axis=0)
        np.testing.assert_allclose(diagnostic['absolute_residual_norms'], reference,
                                   rtol=1e-4, atol=1e-14)
        self.assertEqual(diagnostic['residual_tolerance_met'],
                         (reference <= diagnostic['residual_tolerance']).tolist())
        gram = np.linalg.norm(states.conj().T @ states-np.eye(len(energies)))
        self.assertAlmostEqual(diagnostic['orthonormality_frobenius_error'], gram, places=14)
        self.assertEqual(diagnostic['orthonormality_tolerance_met'], gram <= 1e-8)

    def test_cold_save_explicit_expand_same_k_robust_refine_measure(self):
        operator, h, basis = spin_problem(self.dtype, free_pair=True)
        np.testing.assert_allclose(operator @ np.eye(len(h), dtype=self.dtype), h, atol=1e-13)
        energies, states, record = ed.solve(operator, 2, residual_tolerance=1e-11)
        self.compare(h, energies, states)
        self.assertEqual(record['native']['returned_count'], 2)
        with tempfile.TemporaryDirectory() as temp:
            archive = Path(temp)/'states.npz'
            vectors.save(archive, states, basis)
            before = archive.read_bytes()
            retained, coordinates, indices = vectors.load(archive)
            original = retained.copy()
            with patch.object(slepc_solver, 'solve', wraps=slepc_solver.solve) as native:
                energies, expanded, diagnostic = ed.solve(operator, 4, initial=retained,
                    residual_tolerance=1e-11, seed=2)
            self.assertEqual(native.call_count, 1)
            self.assertEqual(diagnostic['retained_initial_columns'], 2)
            self.check_residual_report(h, energies, expanded, diagnostic)
            supplied = native.call_args.args[1]
            self.assertIs(supplied, retained)
            np.testing.assert_array_equal(original, retained)
            self.compare(h, energies, expanded)
            # A deliberately stringent solver request is not a measurement
            # embargo. The actual finite vectors and residuals remain usable.
            measured = vectors.entropy(expanded, coordinates, region=[0, 2, 4])
            self.assertTrue(all(item['entropy_nats'] is not None for item in measured['states']))
            energies, refined, diagnostic = ed.solve(operator, 4, initial=expanded,
                method='gd', residual_tolerance=1e-12)
            self.compare(h, energies, refined)
            self.assertEqual(diagnostic['retained_initial_columns'], 4)
            self.check_residual_report(h, energies, refined, diagnostic)
            self.assertTrue(all(diagnostic['residual_tolerance_met']))
            measured = vectors.entropy(refined, coordinates, indices=indices, region=[0, 2, 4])
            for i, item in enumerate(measured['states']):
                self.assertAlmostEqual(item['entropy_nats'], independent_schmidt(refined[:, i], basis, [0, 2, 4]), places=11)
            self.assertEqual(archive.read_bytes(), before)

    def test_changed_couplings_accept_the_actual_retained_vectors(self):
        operator, _, _ = spin_problem(self.dtype)
        _, initial, _ = ed.solve(operator, 3, residual_tolerance=1e-11)
        changed, full, _ = spin_problem(self.dtype, field=.67)
        energies, states, _ = ed.solve(changed, 3, initial=initial, residual_tolerance=1e-11)
        self.compare(full, energies, states)

    def test_ordinary_default_reports_accuracy_against_full_ed(self):
        operator, h, _ = spin_problem(self.dtype, free_pair=True)
        for method in ('lobpcg', 'gd'):
            energies, states, record = ed.solve(operator, 4, method=method)
            self.assertEqual(record['residual_tolerance'], 1e-8)
            self.check_residual_report(h, energies, states, record)
            if method == 'gd':
                self.assertTrue(all(record['residual_tolerance_met']))
            exact, reference = eigh(h)
            np.testing.assert_allclose(energies, exact[:4], atol=1e-8, rtol=0)
            self.assertLess(np.linalg.norm(states @ states.conj().T-reference[:, :4] @ reference[:, :4].conj().T), 2e-7)

    def test_warm_native_estimates_do_not_replace_final_residuals(self):
        operator, h, _ = spin_problem(self.dtype, free_pair=True)
        for tolerance in (1e-8, 1e-11):
            _, initial, _ = ed.solve(operator, 2, residual_tolerance=tolerance)
            for seed in (2, 3, 4):
                energies, states, record = ed.solve(operator, 4, initial=initial,
                    residual_tolerance=tolerance, seed=seed)
                self.assertEqual(len(energies), 4)
                self.check_residual_report(h, energies, states, record)
                self.assertEqual(len(record['native']['residual_estimates']), len(energies))
                exact, reference = eigh(h)
                np.testing.assert_allclose(energies, exact[:4], atol=1e-8, rtol=0)
                self.assertLess(np.linalg.norm(states @ states.conj().T-
                    reference[:, :4] @ reference[:, :4].conj().T), 2e-7)

    def test_gd_larger_window_and_repeated_calls_preserve_complete_manifolds(self):
        # Cover a larger Davidson basis and multiple complete degenerate
        # manifolds, including the next call after native basis destruction.
        operator, full, _ = spin_problem(self.dtype, free_pair=True)
        for count in (8, 4, 8):
            with self.subTest(count=count):
                energies, states, diagnostics = ed.solve(
                    operator, count, method='gd', residual_tolerance=1e-10)
                self.compare(full, energies, states)
                self.check_residual_report(full, energies, states, diagnostics)

    def test_residual_request_is_absolute_and_does_not_qualify_measurement(self):
        # Controlled returned pair: residual = 2*sin(theta), irrespective of
        # energy origin or vector normalization. Native metadata claims zero.
        n, theta = 32, 1e-6
        state = np.zeros((n, 1), dtype=self.dtype)
        state[0, 0], state[1, 0] = np.cos(theta), np.sin(theta)
        basis = basis_for([2]*5)
        reference_entropy = independent_schmidt(state[:, 0], basis, [4])
        for shift in (0., 1e6):
            diagonal = np.arange(n, dtype=np.float64)*2-1+shift
            operator = LinearOperator((n, n), dtype=self.dtype,
                matvec=lambda v: diagonal*v, matmat=lambda v: diagonal[:, None]*v)
            for tolerance in (1e-8, 1e-5):
                native_result = (np.array([diagonal[0]]), state.copy(),
                                 {'residual_estimates': [0.]})
                with patch.object(slepc_solver, 'solve', return_value=native_result) as native:
                    energies, returned, record = ed.solve(operator, 1, residual_tolerance=tolerance)
                self.assertEqual(native.call_count, 1)
                self.assertEqual(native.call_args.kwargs['absolute_tolerance'], tolerance)
                self.assertEqual(record['residual_tolerance_met'], [tolerance == 1e-5])
                self.assertAlmostEqual(record['absolute_residual_norms'][0], 2*np.sin(theta), places=10)
                self.assertTrue(record['orthonormality_tolerance_met'])
                measured = vectors.entropy(returned, basis, region=[4])
                self.assertAlmostEqual(measured['states'][0]['entropy_nats'], reference_entropy, places=13)
                np.testing.assert_array_equal(returned, state)
        # Norm and residual have separate meanings: scaling a vector preserves
        # its eigenpair residual but fails normalized-frame orthonormality.
        with patch.object(slepc_solver, 'solve', return_value=(
                np.array([diagonal[0]]), 2*state, {'residual_estimates': [0.]})):
            _, _, record = ed.solve(operator, 1)
        self.assertAlmostEqual(record['absolute_residual_norms'][0], 2*np.sin(theta), places=10)
        self.assertFalse(record['orthonormality_tolerance_met'])

    def test_native_partial_is_retained_without_hidden_recovery_or_widening(self):
        operator, _, _ = spin_problem(self.dtype)
        with patch.object(slepc_solver, 'solve', wraps=slepc_solver.solve) as native:
            energies, states, record = ed.solve(operator, 4, max_iterations=1, residual_tolerance=1e-13)
        self.assertEqual(native.call_count, 1)
        self.assertLess(len(energies), 4)
        self.assertEqual(record['native']['requested_count'], 4)
        self.assertEqual(record['native']['returned_count'], len(energies))
        self.assertEqual(states.shape, (128, len(energies)))
        self.assertEqual(len(record['residual_tolerance_met']), len(energies))

    def test_ineligible_method_bad_initial_and_precision_fail_before_native_work(self):
        operator, h, _ = spin_problem(self.dtype)
        with patch.object(slepc_solver, 'runtime', side_effect=AssertionError('no native work')):
            with self.assertRaisesRegex(ValueError, 'LOBPCG'):
                ed.solve(operator, 30)
            with self.assertRaises(TypeError):
                ed.solve(h, 4)
            with self.assertRaises(ValueError):
                ed.solve(operator, 4, initial=np.ones((len(h), 5), dtype=self.dtype))
            with self.assertRaises(ValueError):
                ed.solve(operator, 4, initial=np.ones((len(h), 2), np.float32))

    def test_native_initial_spaces_without_external_random_block_or_qr(self):
        operator, h, _ = spin_problem(self.dtype, free_pair=True)
        exact, reference = eigh(h)
        rng = np.random.default_rng(121)
        raw = rng.normal(size=(len(h), 4)).astype(self.dtype)
        if self.dtype.kind == 'c':
            raw += 1j*rng.normal(size=raw.shape)
        inputs = (None, raw[:, :0], reference[:, :2], raw,
                  np.column_stack((reference[:, 0], 2*reference[:, 0],
                                   reference[:, 1], -reference[:, 1])),
                  raw.real.copy())
        for method in ('lobpcg', 'gd'):
            for initial in inputs:
                original = None if initial is None else initial.copy()
                with self.subTest(method=method, columns=None if initial is None else initial.shape[1]):
                    # These guards forbid the avoidable full n-by-k preparation,
                    # while the native solver performs its real numerical work.
                    with patch.object(np.linalg, 'qr', side_effect=AssertionError('native initialization owns QR')), \
                         patch.object(np.random, 'default_rng', side_effect=AssertionError('native initialization owns filling')):
                        energies, states, diagnostic = ed.solve(operator, 4, initial=initial,
                            method=method, residual_tolerance=1e-9, seed=5)
                    np.testing.assert_allclose(energies, exact[:4], atol=1e-8, rtol=0)
                    self.assertLess(np.linalg.norm(states @ states.conj().T-
                        reference[:, :4] @ reference[:, :4].conj().T), 2e-7)
                    self.check_residual_report(h, energies, states, diagnostic)
                    self.assertEqual(diagnostic['retained_initial_columns'],
                                     0 if initial is None else initial.shape[1])
                    if initial is not None:
                        np.testing.assert_array_equal(initial, original)


if __name__ == '__main__':
    unittest.main()
