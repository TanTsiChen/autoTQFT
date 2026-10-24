"""Actual standard solves, retained warm starts and independent measurements.

Run ED controls in separate real-double and complex-double PETSc processes.
Dense matrices below are independent small references, not iterative inputs.
"""

from copy import deepcopy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import textwrap
import unittest
from unittest.mock import patch

import numpy as np
from scipy.linalg import eigh
from scipy.sparse.linalg import LinearOperator

from autotqft.numerical import ed, mps, slepc_solver, vectors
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

    @unittest.skipUnless(importlib.util.find_spec('numba'), 'Optional Numba runtime is absent.')
    def test_parallel_binary_action_native_solves_against_full_diagonalization(self):
        from numba import config, get_num_threads, set_num_threads
        from autotqft.lattice import interpret
        from autotqft.numerical.binary_rows import compile_action
        from autotqft.numerical.hamiltonian import Hamiltonian
        from autotqft.numerical.hamiltonian_test import reference
        from autotqft.numerical.translations_test import periodic

        complex_action = self.dtype.kind == 'c'
        h = Hamiltonian(interpret(periodic(
            'spinless_fermion' if complex_action else 'hardcore_boson',
            length=10, complex_hopping=complex_action)))
        space = h.translations([0], charges=[[0, 1]]*10, target=[5])
        action, q = space.sector([int(complex_action)])
        self.assertEqual(action.dtype, self.dtype)
        # Small full ED is the reference; explicitly compile its rows instead
        # of requiring a large Hilbert space merely to enter the optimized path.
        compiled = compile_action(space._binary, space.indices,
            q.representatives, q.sizes, q.columns, q.amplitudes, sites=10,
            dtype=np.result_type(action.dtype, space._product_dtype))
        def apply(values):
            result = compiled(values.reshape(action.shape[0], -1))
            return result.reshape(values.shape)
        operator = LinearOperator(action.shape, matvec=apply, matmat=apply, dtype=action.dtype)
        frame = q.expand(np.eye(action.shape[0], dtype=action.dtype))
        full = reference(h.model)[np.ix_(space.indices, space.indices)]
        exact = frame.conj().T @ full @ frame
        original_threads = get_num_threads()
        try:
            for threads in sorted({1, min(4, config.NUMBA_NUM_THREADS)}):
                set_num_threads(threads)
                for method in ('lobpcg', 'gd'):
                    with self.subTest(threads=threads, method=method):
                        energies, states, diagnostic = ed.solve(
                            operator, 3, method=method, residual_tolerance=1e-10)
                        self.assertEqual(len(energies), 3)
                        self.compare(exact, energies, states)
                        self.check_residual_report(exact, energies, states, diagnostic)
        finally:
            set_num_threads(original_threads)

    @unittest.skipUnless(importlib.util.find_spec('numba'), 'Optional Numba runtime is absent.')
    def test_parallel_action_recovers_complete_degenerate_ground_space(self):
        from numba import config, get_num_threads, set_num_threads
        from autotqft.lattice import interpret
        from autotqft.numerical.binary_rows import compile_action
        from autotqft.numerical.hamiltonian import Hamiltonian
        from autotqft.numerical.translations_test import periodic

        # Two identical disconnected rings, one particle: exactly two ground
        # states, with an independent exact-contract matrix for this whole sector.
        doc = periodic('spinless_fermion', length=20, complex_hopping=self.dtype.kind == 'c')
        doc['domains']['bonds']['patterns'][0]['members']['b']['offset'] = [2]
        h = Hamiltonian(interpret(doc))
        space = h.translations([0], charges=[[0, 1]]*20, target=[1])
        rows = space.indices
        exact_basis = [tuple((int(row) >> bit) & 1 for bit in reversed(range(20))) for row in rows]
        full = np.array(h.model.matrix(exact_basis).evalf(), dtype=self.dtype)
        spectrum = eigh(full, eigvals_only=True)
        self.assertLess(abs(spectrum[1]-spectrum[0]), 1e-12)
        self.assertGreater(spectrum[2]-spectrum[1], 1e-3)
        compiled = compile_action(space._binary, rows, rows, np.ones(len(rows), np.int64),
            np.arange(len(rows)), np.ones(len(rows)), sites=20, dtype=self.dtype)
        def apply(values):
            return compiled(values.reshape(len(rows), -1)).reshape(values.shape)
        operator = LinearOperator(full.shape, matvec=apply, matmat=apply, dtype=self.dtype)
        original_threads = get_num_threads()
        try:
            for threads in sorted({1, min(4, config.NUMBA_NUM_THREADS)}):
                set_num_threads(threads)
                for method in ('lobpcg', 'gd'):
                    with self.subTest(threads=threads, method=method):
                        energies, states, diagnostics = ed.solve(
                            operator, 2, method=method, residual_tolerance=1e-10)
                        self.assertEqual(len(energies), 2)
                        self.compare(full, energies, states)
                        self.check_residual_report(full, energies, states, diagnostics)
        finally:
            set_num_threads(original_threads)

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

    def test_caller_stop_retains_converged_arrays_for_measurement_and_continuation(self):
        operator, h, basis = spin_problem(self.dtype)
        exact, reference = eigh(h)
        for method in ('lobpcg', 'gd'):
            with self.subTest(method=method), tempfile.TemporaryDirectory() as directory:
                stop = Path(directory)/'stop'
                events = []
                def observe(event):
                    events.append(event)
                    if event.get('native_converged', 0) >= 1:
                        stop.touch()
                energies, states, record = ed.solve(operator, 4, method=method,
                    initial=reference[:, :1], residual_tolerance=1e-10,
                    observer=observe, stop_requested=stop.exists)
                self.assertEqual(record['native']['status'], 'stopped_by_caller')
                self.assertGreaterEqual(len(energies), 1)
                self.assertLess(len(energies), 4)
                np.testing.assert_allclose(energies, exact[:len(energies)], atol=1e-9, rtol=0)
                self.check_residual_report(h, energies, states, record)
                archive = Path(directory)/'returned.npz'
                vectors.save(archive, states, basis)
                retained, saved_basis, indices = vectors.load(archive)
                np.testing.assert_array_equal(retained, states)
                measured = vectors.entropy(retained, saved_basis, indices=indices, region=[0, 1])
                self.assertAlmostEqual(measured['states'][0]['entropy_nats'],
                    independent_schmidt(states[:, 0], basis, [0, 1]), places=12)
                completed, columns, final = ed.solve(operator, 4, method=method,
                    initial=retained, residual_tolerance=1e-10)
                self.compare(h, completed, columns)
                self.assertEqual(final['native']['status'], 'returned')
                self.assertEqual(final['retained_initial_columns'], len(energies))

    def test_cold_caller_stop_returns_actual_computed_pairs(self):
        operator, h, _ = spin_problem(self.dtype)
        for method in ('lobpcg', 'gd'):
            with self.subTest(method=method):
                events = []
                energies, states, record = ed.solve(operator, 4, method=method,
                    residual_tolerance=1e-10, observer=events.append,
                    stop_requested=lambda: any(
                        0 < event.get('native_converged', 0) < 4 for event in events))
                self.assertEqual(record['native']['status'], 'stopped_by_caller')
                self.assertGreater(len(energies), 0)
                self.assertLess(len(energies), 4)
                self.compare(h, energies, states)
                self.check_residual_report(h, energies, states, record)

    def test_stop_before_first_lock_returns_empty_candidates_without_restart(self):
        operator, _, _ = spin_problem(self.dtype)
        for method in ('lobpcg', 'gd'):
            with self.subTest(method=method):
                energies, states, record = ed.solve(operator, 4, method=method,
                    residual_tolerance=1e-13, stop_requested=lambda: True)
                self.assertEqual(len(energies), 0)
                self.assertEqual(states.shape, (128, 0))
                self.assertEqual(record['native']['requested_count'], 4)
                self.assertEqual(record['native']['returned_count'], 0)
                self.assertEqual(record['native']['status'], 'stopped_by_caller')
                self.assertEqual(record['absolute_residual_norms'], [])

    def test_false_stop_control_preserves_native_solve_and_iteration_limit(self):
        operator, _, _ = spin_problem(self.dtype)
        for method in ('lobpcg', 'gd'):
            for limit in (1, 800):
                with self.subTest(method=method, limit=limit):
                    expected = ed.solve(operator, 4, method=method, max_iterations=limit)
                    actual = ed.solve(operator, 4, method=method, max_iterations=limit,
                                      stop_requested=lambda: False)
                    np.testing.assert_array_equal(actual[0], expected[0])
                    np.testing.assert_array_equal(actual[1], expected[1])
                    self.assertEqual(actual[2], expected[2])

    def test_stop_control_errors_propagate_and_later_solve_remains_usable(self):
        operator, h, _ = spin_problem(self.dtype)
        PETSc, _ = slepc_solver.runtime(self.dtype)
        class BrokenTruth:
            def __bool__(self):
                raise error
        for method in ('lobpcg', 'gd'):
            for error in (OSError('caller control failed'), KeyboardInterrupt(), PETSc.Error(72)):
                def broken():
                    raise error
                for control in (broken, BrokenTruth):
                    with self.subTest(method=method, error=type(error), control=control):
                        with self.assertRaises(type(error)) as caught:
                            ed.solve(operator, 4, method=method, stop_requested=control)
                        self.assertIs(caught.exception, error)
            energy, states, _ = ed.solve(operator, 4, method=method,
                                        residual_tolerance=1e-10)
            self.compare(h, energy, states)
        with self.assertRaisesRegex(TypeError, 'stop_requested'):
            ed.solve(operator, 4, stop_requested=True)

    def test_repeated_control_failures_do_not_accumulate_native_workspace(self):
        # A fresh process isolates this regression from previous tests' RSS
        # high-water marks. Allow allocator warm-up, but not the native BV
        # leak (~3.6 MiB per real call at this dimension, twice for complex).
        code = textwrap.dedent('''
            import gc, json, resource, sys
            import numpy as np
            from scipy.sparse.linalg import LinearOperator
            from autotqft.numerical import ed, slepc_solver
            dtype = np.dtype(sys.argv[1])
            PETSc, _ = slepc_solver.runtime(dtype)
            diagonal = np.linspace(1., 100., 16384)
            action = LinearOperator((len(diagonal), len(diagonal)), dtype=dtype,
                matvec=lambda x: diagonal*x, matmat=lambda x: diagonal[:, None]*x)
            def broken():
                raise OSError('control unavailable')
            samples = []
            for attempt in range(20):
                try:
                    ed.solve(action, 4, method=sys.argv[2], stop_requested=broken)
                except OSError as error:
                    assert str(error) == 'control unavailable'
                else:
                    raise AssertionError('A control failure returned scientific output.')
                gc.collect()
                PETSc.garbage_cleanup()
                samples.append(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss *
                               (1 if sys.platform == 'darwin' else 1024))
            print(json.dumps(samples))
        ''')
        for method in ('lobpcg', 'gd'):
            with self.subTest(method=method):
                samples = json.loads(subprocess.check_output(
                    [sys.executable, '-B', '-c', code, self.dtype.name, method],
                    text=True, timeout=60))
                self.assertLess(samples[-1]-samples[3], 12*1024**2)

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


def fermion_problem(*, complex_hopping=False, coupling=.37):
    from tenpy.models.fermions_spinless import FermionChain
    from tenpy.networks.mps import MPS
    n = 6
    hopping = np.exp(.31j) if complex_hopping else 1.
    dtype = np.complex128 if complex_hopping else np.float64
    model = FermionChain({'L': n, 'bc_MPS': 'finite', 'conserve': 'N',
                          'J': np.full(n-1, hopping), 'V': coupling, 'mu': .17})
    initial = MPS.from_product_state(model.lat.mps_sites(), ['full', 'empty']*3,
                                     bc='finite', dtype=dtype, unit_cell_width=n)
    basis = basis_for([2]*n, [(1, -1)]*n)
    a = np.array([[0., 1.], [0., 0.]])
    z = np.diag([1., -1.])
    annihilators = []
    for i in range(n):
        value = np.ones((1, 1))
        for j in range(n):
            value = np.kron(value, z if j < i else a if j == i else np.eye(2))
        annihilators.append(value)
    number = [a.T @ a for a in annihilators]
    h = -.17*sum(number).astype(dtype)
    for i in range(n-1):
        hop = -hopping*annihilators[i].T @ annihilators[i+1]
        h += hop+hop.conj().T+coupling*number[i] @ number[i+1]
    indices = np.array([i for i in range(2**n) if i.bit_count() == 3])
    values, states = eigh(h[np.ix_(indices, indices)])
    return model, initial, basis, h, indices, values, states


def dense_mps(state):
    return state.norm*state.get_theta(0, state.L).to_ndarray().reshape(-1)


class FiniteDMRGComposition(unittest.TestCase):
    options = {'max_sweeps': 16, 'mixer': True, 'max_E_err': 1e-11,
               'max_S_err': 1e-9, 'max_N_for_ED': 4,
               'trunc_params': {'chi_max': 8, 'svd_min': 1e-13}}

    def test_native_entangled_blocks_keep_the_intended_ray_through_storage_and_entropy(self):
        from tenpy.linalg import np_conserved as npc
        from tenpy.networks.mps import MPS
        from tenpy.networks.site import SpinHalfSite
        basis = basis_for([2]*4)
        for conserved in (False, True):
            for complex_values in (False, True):
                with self.subTest(conserved=conserved, complex=complex_values):
                    site = SpinHalfSite(conserve='Sz' if conserved else None)
                    dtype = np.complex128 if complex_values else np.float64
                    phase = np.exp(.37j) if complex_values else 1.
                    vectors = [np.array([0., np.sqrt(.73), phase*np.sqrt(.27), 0.], dtype=dtype),
                               np.array([0., np.sqrt(.41), -phase*np.sqrt(.59), 0.], dtype=dtype)]
                    blocks = [MPS.from_full([site]*2,
                        npc.Array.from_ndarray(v.reshape(2, 2), [site.leg]*2,
                            labels=['p0', 'p1']),
                        bc='finite', cutoff=0., normalize=True, unit_cell_width=2)
                        for v in vectors]
                    before = [dense_mps(block).copy() for block in blocks]
                    prepared = [block.copy() for block in blocks]
                    for block, original in zip(prepared, before):
                        block.canonical_form()
                        np.testing.assert_allclose(dense_mps(block), original, atol=1e-13, rtol=0)
                    product = np.kron(*vectors)
                    for positions in ([[0, 1], [2, 3]], [[0, 2], [1, 3]]):
                        with self.subTest(positions=positions):
                            expected = product.reshape([2]*4).transpose(
                                np.argsort(np.array(positions).ravel())).reshape(-1)
                            state = MPS.from_product_mps_covering(prepared, positions,
                                bc='finite', unit_cell_width=2)
                            np.testing.assert_allclose(dense_mps(state), expected, atol=1e-13, rtol=0)
                            with tempfile.TemporaryDirectory() as directory:
                                path = Path(directory)/'blocks.h5'
                                mps.save(path, state, basis)
                                loaded, coordinates = mps.load(path)
                                np.testing.assert_allclose(dense_mps(loaded), expected, atol=1e-13, rtol=0)
                                self.assertEqual(loaded.dtype, np.dtype(dtype))
                                np.testing.assert_array_equal(loaded.get_total_charge(), state.get_total_charge())
                                for region in ([0], [0, 1], [0, 2]):
                                    measured = mps.entropy(loaded, coordinates, region=region)
                                    self.assertAlmostEqual(measured['entropy_nats'],
                                        independent_schmidt(expected, basis, region), places=12)
                    for block, original in zip(blocks, before):
                        np.testing.assert_array_equal(dense_mps(block), original)
                    # Actual research failure: from_full can return mixed forms.
                    # Relabeling its raw tensors changes the ray even after
                    # canonicalization; canonical quality is not input fidelity.
                    raw = [tensor.copy() for block in blocks for tensor in block._B]
                    singular = [s.copy() for block in blocks for s in block._S[:-1]]
                    singular.append(blocks[-1]._S[-1].copy())
                    wrong = MPS([site]*4, raw, singular, bc='finite', form='B', unit_cell_width=2)
                    wrong.canonical_form()
                    self.assertLess(np.linalg.norm(wrong.norm_test()), 1e-12)
                    self.assertLess(abs(np.vdot(product, dense_mps(wrong)))**2, .99)

    def test_block_covering_uses_explicit_coordinate_reordering(self):
        from tenpy.networks.mps import MPS
        from tenpy.networks.site import SpinHalfSite
        site = SpinHalfSite(conserve='Sz')
        block = MPS.from_product_state([site]*3, [0, 1, 0], bc='finite', unit_cell_width=3)
        before = dense_mps(block).copy()
        positions = [1, 2, 0]  # A three-cycle; a reversal alone cannot expose inversion.
        expected = before.reshape([2]*3).transpose(np.argsort(positions)).reshape(-1)
        ordered, _, _ = mps.reorder(block, basis_for([2]*3), np.argsort(positions),
            trunc_params={'chi_max': None, 'svd_min': None, 'trunc_cut': None})
        state = MPS.from_product_mps_covering([ordered], [sorted(positions)],
            bc='finite', unit_cell_width=3)
        np.testing.assert_allclose(dense_mps(state), expected, atol=1e-13, rtol=0)
        np.testing.assert_array_equal(dense_mps(block), before)
        self.assertEqual(state.expectation_value('Sz').tolist(), [.5, .5, -.5])

    def test_fermionic_block_products_use_a_graded_whole_state_reorder(self):
        from tenpy.linalg import np_conserved as npc
        from tenpy.networks.mps import MPS
        from tenpy.networks.site import FermionSite
        from autotqft.numerical.basis import ProductBasis
        site = FermionSite(conserve='N')
        for particles in (1, 2):
            width = particles+1
            length = 2*width
            positions = [list(range(0, length, 2)), list(range(1, length, 2))]
            flat = np.array(positions).ravel()
            basis = ProductBasis(tuple(((int(i),), 'f') for i in flat),
                                 (('empty', 'full'),)*length, ((1, -1),)*length)
            for complex_values in (False, True):
                with self.subTest(particles_per_block=particles, complex=complex_values):
                    dtype = np.complex128 if complex_values else np.float64
                    occupied = [i for i in range(2**width) if i.bit_count() == particles]
                    vectors, blocks = [], []
                    for block_index in range(2):
                        v = np.zeros(2**width, dtype=dtype)
                        weights = np.arange(1, width+1, dtype=np.float64)
                        if block_index:
                            weights = weights[::-1]
                        phase = (np.exp((.37-.6*block_index)*1j*np.arange(width))
                                 if complex_values else np.ones(width))
                        v[occupied] = np.sqrt(weights/weights.sum())*phase
                        block = MPS.from_full([site]*width,
                            npc.Array.from_ndarray(v.reshape([2]*width), [site.leg]*width,
                                labels=[f'p{i}' for i in range(width)]),
                            bc='finite', cutoff=0., normalize=True, unit_cell_width=width)
                        block.canonical_form()
                        vectors.append(v); blocks.append(block)
                    # Literal creation-operator order, independent of the
                    # production permutation and Jordan-Wigner helpers.
                    expected = np.zeros(2**length, dtype=dtype)
                    for a in occupied:
                        for b in occupied:
                            modes = [positions[j][i] for j, row in enumerate((a, b))
                                     for i in range(width) if row & (1 << (width-1-i))]
                            inversions = sum(x > y for i, x in enumerate(modes)
                                             for y in modes[i+1:])
                            row = sum(1 << (length-1-i) for i in modes)
                            expected[row] = (-1)**inversions*vectors[0][a]*vectors[1][b]
                    adjacent = MPS.from_product_mps_covering(blocks,
                        [list(range(width)), list(range(width, length))],
                        bc='finite', unit_cell_width=length)
                    state, coordinates, diagnostics = mps.reorder(adjacent, basis, np.argsort(flat),
                        trunc_params={'chi_max': None, 'svd_min': None, 'trunc_cut': None})
                    np.testing.assert_allclose(dense_mps(state), expected, atol=1e-13, rtol=0)
                    self.assertEqual(coordinates.factors, tuple(((i,), 'f') for i in range(length)))
                    self.assertEqual(diagnostics['discarded_weight_sum'], 0.)
                    # Direct covering is a valid amplitude product, but not
                    # this specified fermionic product at interleaved positions.
                    ordinary = MPS.from_product_mps_covering(blocks, positions,
                        bc='finite', unit_cell_width=length)
                    self.assertLess(abs(np.vdot(expected, dense_mps(ordinary)))**2, .99)
                    with tempfile.TemporaryDirectory() as directory:
                        path = Path(directory)/'fermionic-blocks.h5'
                        mps.save(path, state, coordinates)
                        loaded, loaded_basis = mps.load(path)
                        np.testing.assert_allclose(dense_mps(loaded), expected, atol=1e-13, rtol=0)
                        self.assertEqual(loaded.get_total_charge().tolist(), [2*particles])
                        # A physical block is pure in the specified product.
                        measured = mps.entropy(loaded, loaded_basis, region=positions[0])
                        self.assertAlmostEqual(measured['entropy_nats'], 0., places=12)

    def test_explicit_checkpoint_stop_save_continue_and_measure(self):
        model, initial, basis, h, indices, values, _ = fermion_problem(complex_hopping=True)
        options = deepcopy(self.options)
        options.update(max_sweeps=12, min_sweeps=4, mixer=False)
        events = []
        energy, partial, record = mps.solve(model, initial, options=options,
            observer=events.append, stop_requested=lambda: any(
                event['phase'] == 'dmrg_local_return' for event in events))
        self.assertTrue(record['stopped_by_request'])
        self.assertEqual(record['sweep_stats']['sweep'], [1])
        self.assertFalse(record['native_sweep_stable'])
        phases = [event['phase'] for event in events]
        self.assertLess(phases.index('dmrg_local_return'), phases.index('dmrg_sweep'))
        self.assertTrue(any('site_index' in event and 'discarded_weight' in event for event in events))
        ray = dense_mps(partial)
        self.assertAlmostEqual(energy, np.vdot(ray, h @ ray).real, places=11)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'partial.h5'
            mps.save(path, partial, basis)
            retained, coordinates = mps.load(path)
            final_energy, final, continued = mps.solve(model, retained, options=self.options)
            self.assertFalse(continued['stopped_by_request'])
            self.assertAlmostEqual(final_energy, values[0], places=10)
            value = mps.entropy(final, coordinates, region=[0, 1, 2])
            self.assertAlmostEqual(value['entropy_nats'],
                independent_schmidt(dense_mps(final), basis, [0, 1, 2]), places=10)

    def test_stop_control_errors_are_not_hidden_as_observation_failures(self):
        model, initial, *_ = fermion_problem()
        def broken_control():
            raise OSError('unreadable explicit stop request')
        with self.assertRaisesRegex(OSError, 'unreadable explicit stop request'):
            mps.solve(model, initial, options=self.options, stop_requested=broken_control)

    def test_partial_mixer_return_prepares_same_ray_for_multiple_measurements(self):
        from tenpy.algorithms.dmrg import TwoSiteDMRGEngine
        from tenpy.networks.mps import MPS
        native_run = TwoSiteDMRGEngine.run
        for complex_hopping in (False, True):
            with self.subTest(complex_hopping=complex_hopping):
                model, initial, basis, h, *_ = fermion_problem(complex_hopping=complex_hopping)
                options = deepcopy(self.options)
                options.update(max_sweeps=2)
                options['trunc_params']['chi_max'] = 2
                returned = {}
                def capture(engine):
                    result = native_run(engine)
                    returned.update(vector=dense_mps(result[1]).copy(),
                                    defect=float(np.linalg.norm(result[1].norm_test())))
                    return result
                with patch.object(TwoSiteDMRGEngine, 'run', capture):
                    energy, state, diagnostic = mps.solve(model, initial, options=options)
                self.assertGreater(returned['defect'], .01)
                self.assertLess(diagnostic['canonical_norm_defect'], 1e-12)
                self.assertFalse(diagnostic['native_sweep_stable'])
                ray = returned['vector']/np.linalg.norm(returned['vector'])
                np.testing.assert_allclose(dense_mps(state), ray, atol=1e-12, rtol=0)
                self.assertAlmostEqual(energy, np.vdot(ray, h @ ray).real, places=11)
                original = [b.to_ndarray().copy() for b in state._B]
                # Read-only measurements reuse preparation; no extra sweep,
                # preparation decision, or dense reference enters production.
                with patch.object(MPS, 'canonical_form', side_effect=AssertionError('prepared once')):
                    for cut in (1, 3, 5):
                        value = mps.entropy(state, basis, region=list(range(cut)))
                        self.assertAlmostEqual(value['entropy_nats'],
                            independent_schmidt(ray, basis, list(range(cut))), places=11)
                for before, tensor in zip(original, state._B):
                    np.testing.assert_array_equal(before, tensor.to_ndarray())

    def test_external_partial_mixer_archive_is_prepared_once_on_load(self):
        from tenpy.algorithms.dmrg import TwoSiteDMRGEngine
        from tenpy.networks.mps import MPS
        native_prepare = MPS.canonical_form
        for complex_hopping in (False, True):
            with self.subTest(complex_hopping=complex_hopping), tempfile.TemporaryDirectory() as temporary:
                model, initial, basis, *_ = fermion_problem(complex_hopping=complex_hopping)
                options = deepcopy(self.options)
                options.update(max_sweeps=2, N_sweeps_check=1, max_trunc_err=None)
                options['trunc_params']['chi_max'] = 2
                _, raw = TwoSiteDMRGEngine(initial.copy(), model, options).run()
                self.assertGreater(np.linalg.norm(raw.norm_test()), .01)
                vector = dense_mps(raw)
                ray = vector/np.linalg.norm(vector)
                path = Path(temporary)/'partial.h5'
                mps.save(path, raw, basis)
                content = path.read_bytes()
                calls = []
                def prepare(state, **kwargs):
                    calls.append(kwargs)
                    return native_prepare(state, **kwargs)
                with patch.object(MPS, 'canonical_form', prepare):
                    loaded, coordinates = mps.load(path)
                    for cut in (1, 3, 5):
                        value = mps.entropy(loaded, coordinates, region=list(range(cut)))
                        self.assertAlmostEqual(value['entropy_nats'],
                            independent_schmidt(ray, basis, list(range(cut))), places=11)
                self.assertEqual(calls, [{}])
                self.assertLess(np.linalg.norm(loaded.norm_test()), 1e-12)
                np.testing.assert_allclose(dense_mps(loaded), ray, atol=1e-12, rtol=0)
                np.testing.assert_array_equal(dense_mps(raw), vector)
                self.assertEqual(path.read_bytes(), content)

    def test_real_and_complex_refinement_and_measurements_match_independent_ed(self):
        for complex_hopping in (False, True):
            with self.subTest(complex_hopping=complex_hopping), tempfile.TemporaryDirectory() as temp:
                model, initial, basis, h, indices, values, reference = fermion_problem(complex_hopping=complex_hopping)
                original = dense_mps(initial).copy()
                coarse_options = deepcopy(self.options)
                coarse_options['trunc_params']['chi_max'] = 2
                coarse_energy, coarse, _ = mps.solve(model, initial, options=coarse_options)
                coarse_vector = dense_mps(coarse)
                self.assertAlmostEqual(coarse_energy, float(np.real(np.vdot(coarse_vector,
                    h @ coarse_vector)/np.vdot(coarse_vector, coarse_vector))), places=10)
                np.testing.assert_array_equal(dense_mps(initial), original)
                archive = Path(temp)/'native.h5'; mps.save(archive, coarse, basis)
                before = archive.read_bytes()
                retained, coordinates = mps.load(archive)
                old = dense_mps(retained).copy()
                events = []
                energy, refined, diagnostic = mps.solve(model, retained, options=self.options, observer=events.append)
                self.assertLess(energy, coarse_energy-1e-5)
                self.assertAlmostEqual(energy, values[0], places=10)
                vector = dense_mps(refined)
                self.assertGreater(abs(np.vdot(reference[:, 0], vector[indices])), 1.-1e-9)
                self.assertLess(np.linalg.norm(h @ vector-energy*vector), 1e-8)
                self.assertEqual(refined.dtype, np.dtype(np.complex128 if complex_hopping else np.float64))
                self.assertEqual(diagnostic['physical_charge'], [3])
                self.assertTrue(any(e['phase'] == 'dmrg_sweep' for e in events))
                for region in ([0, 1, 2], [0, 2, 4]):
                    measured = mps.entropy(refined, coordinates, region=region)
                    self.assertAlmostEqual(measured['entropy_nats'], independent_schmidt(vector, basis, region), places=10)
                np.testing.assert_array_equal(dense_mps(retained), old)
                self.assertEqual(archive.read_bytes(), before)
                # The same finite tensors are valid initialization at changed
                # coupling; no old energy, model report or session is requested.
                changed, _, _, _, changed_indices, new_values, new_ref = fermion_problem(
                    complex_hopping=complex_hopping, coupling=.59)
                final_energy, final, _ = mps.solve(changed, refined, options=self.options)
                self.assertAlmostEqual(final_energy, new_values[0], places=10)
                self.assertGreater(abs(np.vdot(new_ref[:, 0], dense_mps(final)[changed_indices])), 1.-1e-9)
                np.testing.assert_array_equal(dense_mps(refined), vector)

    def test_native_constraints_compose_with_retention_refinement_and_measurement(self):
        for complex_hopping in (False, True):
            with self.subTest(complex_hopping=complex_hopping), tempfile.TemporaryDirectory() as temp:
                model, initial, basis, h, indices, values, reference = fermion_problem(complex_hopping=complex_hopping)
                selected, archives, original_vectors = [], [], []
                for count in range(3):
                    energy, state, diagnostics = mps.solve(model, initial,
                        options=self.options, orthogonal_to=selected)
                    ray = dense_mps(state)
                    self.assertAlmostEqual(energy, values[count], places=9)
                    self.assertLess(np.linalg.norm(h @ ray-energy*ray), 1e-8)
                    self.assertGreater(abs(np.vdot(reference[:, count], ray[indices])), 1.-1e-9)
                    np.testing.assert_allclose(diagnostics['reference_overlap_magnitudes'],
                        [abs(np.vdot(old, ray)) for old in original_vectors], atol=1e-12, rtol=0)
                    self.assertTrue(all(x < 1e-8 for x in diagnostics['reference_overlap_magnitudes']))
                    archive = Path(temp)/f'state-{count}.h5'
                    mps.save(archive, state, basis)
                    selected.append(mps.load(archive)[0])
                    archives.append((archive, archive.read_bytes()))
                    # Loading prepares a fresh native gauge; retain that exact
                    # representation when checking later caller immutability.
                    np.testing.assert_allclose(dense_mps(selected[-1]), ray, atol=1e-12, rtol=0)
                    original_vectors.append(dense_mps(selected[-1]).copy())
                # A retained constrained state can itself seed its next solve.
                energy, refined, diagnostic = mps.solve(model, selected[2],
                    options=self.options, orthogonal_to=selected[:2])
                self.assertAlmostEqual(energy, values[2], places=9)
                self.assertGreater(abs(np.vdot(original_vectors[2], dense_mps(refined))), 1.-1e-9)
                measured = mps.entropy(refined, basis, region=[0, 2, 4],
                                       method='swap', trunc_params={'chi_max': 8, 'svd_min': 1e-13})
                self.assertAlmostEqual(measured['entropy_nats'],
                    independent_schmidt(dense_mps(refined), basis, [0, 2, 4]), places=10)
                gram = mps.overlap(selected, basis, selected, basis)
                self.assertLess(np.linalg.norm(gram-np.eye(3)), 1e-8)
                for old, state, (archive, content) in zip(original_vectors, selected, archives):
                    np.testing.assert_array_equal(dense_mps(state), old)
                    self.assertEqual(archive.read_bytes(), content)

    def test_native_constraints_recover_a_degenerate_subspace(self):
        from tenpy.models.spins import SpinChain
        from tenpy.networks.mps import MPS
        length = 8
        model = SpinChain({'L': length, 'bc_MPS': 'finite', 'conserve': None,
                           'Jx': 0., 'Jy': 0., 'Jz': -1., 'hz': 0.})
        selected = []
        for label in ('up', 'down'):
            initial = MPS.from_product_state(model.lat.mps_sites(), [label]*length,
                                             bc='finite', dtype=np.float64, unit_cell_width=length)
            energy, state, diagnostic = mps.solve(model, initial, options=self.options,
                                                   orthogonal_to=selected)
            self.assertAlmostEqual(energy, -(length-1)/4, places=10)
            selected.append(state)
        columns = np.column_stack([dense_mps(s) for s in selected])
        exact = np.eye(2**length)[:, [0, 2**length-1]]
        self.assertLess(np.linalg.norm(columns@columns.T-exact@exact.T), 1e-8)

    def test_stable_constrained_minimum_with_inaccurate_reference_is_not_an_eigenstate(self):
        from tenpy.linalg import np_conserved as npc
        from tenpy.networks.mps import MPS
        for complex_hopping in (False, True):
            with self.subTest(complex_hopping=complex_hopping):
                model, initial, _, h, indices, values, columns = fermion_problem(
                    complex_hopping=complex_hopping)
                sites = model.lat.mps_sites()
                theta = .25
                column = np.zeros(64, dtype=h.dtype)
                column[indices] = np.cos(theta)*columns[:, 0]+np.sin(theta)*columns[:, 1]
                tensor = npc.Array.from_ndarray(column.reshape([2]*6), [s.leg for s in sites],
                                               labels=[f'p{i}' for i in range(6)])
                reference = MPS.from_full(sites, tensor, cutoff=0., unit_cell_width=6)
                original = dense_mps(reference).copy()
                energy, candidate, diagnostic = mps.solve(model, initial,
                    options=self.options, orthogonal_to=[reference])
                ray = dense_mps(candidate)
                # The constrained optimum is known analytically from the complete
                # ED eigenbasis; it is deliberately not an eigenvector of H.
                expected_energy = np.sin(theta)**2*values[0]+np.cos(theta)**2*values[1]
                expected_residual = abs(values[1]-values[0])*np.sin(theta)*np.cos(theta)
                self.assertAlmostEqual(energy, expected_energy, places=9)
                self.assertAlmostEqual(np.linalg.norm(h@ray-energy*ray), expected_residual, places=9)
                self.assertGreater(expected_residual, .01)
                self.assertLess(diagnostic['reference_overlap_magnitudes'][0], 1e-8)
                self.assertTrue(diagnostic['native_sweep_stable'])
                _, refined_reference, _ = mps.solve(model, reference, options=self.options)
                final_energy, recovered, _ = mps.solve(model, candidate,
                    options=self.options, orthogonal_to=[refined_reference])
                self.assertAlmostEqual(final_energy, values[1], places=9)
                self.assertLess(np.linalg.norm(h@dense_mps(recovered)-final_energy*dense_mps(recovered)), 1e-8)
                self.assertGreater(abs(np.vdot(columns[:, 1], dense_mps(recovered)[indices])), 1.-1e-9)
                np.testing.assert_array_equal(dense_mps(reference), original)
                np.testing.assert_array_equal(dense_mps(candidate), ray)

    def test_native_cross_energies_and_dependent_candidate_metric_match_full_vectors(self):
        from tenpy.linalg import np_conserved as npc
        from tenpy.networks.mps import MPS
        from tenpy.networks.mpo import MPOEnvironment
        for complex_hopping in (False, True):
            with self.subTest(complex_hopping=complex_hopping):
                model, _, _, h, indices, _, columns = fermion_problem(complex_hopping=complex_hopping)
                sites = model.lat.mps_sites()
                states = []
                for combination, norm in ((columns[:, 0], 2.),
                        (columns[:, 1]+.3*columns[:, 0], .4), (columns[:, 0], 1.)):
                    column = np.zeros(64, dtype=h.dtype); column[indices] = combination
                    tensor = npc.Array.from_ndarray(column.reshape([2]*6), [s.leg for s in sites],
                                                   labels=[f'p{i}' for i in range(6)])
                    state = MPS.from_full(sites, tensor, cutoff=0., unit_cell_width=6)
                    state.norm = norm
                    states.append(state)
                v = np.column_stack([dense_mps(s) for s in states])
                gram = np.array([[a.overlap(b) for b in states] for a in states])
                projected = np.array([[np.conj(a.norm)*b.norm*
                    MPOEnvironment(a, model.H_MPO, b).full_contraction(0)
                    for b in states] for a in states])
                np.testing.assert_allclose(gram, v.conj().T@v, atol=1e-12, rtol=0)
                np.testing.assert_allclose(projected, v.conj().T@h@v, atol=1e-11, rtol=0)
                self.assertEqual(np.linalg.matrix_rank(gram, tol=1e-10), 2)
                native = MPOEnvironment(states[0], model.H_MPO, states[1]).full_contraction(0)
                self.assertGreater(abs(native-projected[0, 1]), .01)

    def test_composed_physical_seeds_recover_directions_absent_from_separate_orbits(self):
        from tenpy.models.spins import SpinChain
        from tenpy.networks.mps import MPS
        from tenpy.linalg import np_conserved as npc
        model = SpinChain({'L': 6, 'bc_MPS': 'finite', 'conserve': None,
            'Jx': 0., 'Jy': 0., 'Jz': [-4., -4., 0., -4., -4.], 'hx': .2, 'hz': 0.})
        sites = model.lat.mps_sites()
        # Two weakly fluctuating three-spin chains give a fully known low
        # quartet. This is a preparation control, not intrinsic-order evidence.
        x, z = np.array([[0., 1.], [1., 0.]]), np.diag([-1., 1.])
        def product(ops):
            out = np.ones((1, 1))
            for i in range(6):
                out = np.kron(out, ops.get(i, np.eye(2)))
            return out
        h = -sum(product({i: z, i+1: z}) for i in (0, 1, 3, 4))
        h -= .1*sum(product({i: x}) for i in range(6))
        values, columns = eigh(h)
        initial = np.zeros(64); initial[[0, 63]] = 1/np.sqrt(2)
        tensor = npc.Array.from_ndarray(initial.reshape([2]*6), [s.leg for s in sites],
                                       labels=[f'p{i}' for i in range(6)])
        source = MPS.from_full(sites, tensor, cutoff=0., unit_cell_width=6)
        original = dense_mps(source).copy()
        words = [[], [(0, 'z')], [(0, 'x'), (1, 'x'), (2, 'x')],
                 [(0, 'z'), (0, 'x'), (1, 'x'), (2, 'x')]]
        seeds = []
        for word in words:
            seed = source.copy(); exact = initial.copy()
            for i, name in word:
                seed.apply_local_op(i, 2*sites[i].get_op('Sx' if name == 'x' else 'Sz'), unitary=True)
                exact = product({i: x if name == 'x' else z})@exact
            seed.canonical_form()
            np.testing.assert_allclose(dense_mps(seed), exact, atol=1e-12, rtol=0)
            seeds.append(seed)
        old = np.column_stack([dense_mps(s) for s in seeds[:3]])
        expanded = np.column_stack([dense_mps(s) for s in seeds])
        self.assertEqual(np.linalg.matrix_rank(old), 3)
        self.assertEqual(np.linalg.matrix_rank(expanded), 4)
        # Finite transverse field breaks the Z seed operation's symmetry;
        # transforming a ray alone has not made it an eigenstate.
        for ray in expanded.T:
            self.assertGreater(np.linalg.norm(h@ray-(ray@h@ray)*ray), .1)
        selected = []
        for seed, expected_energy in zip(seeds, values):
            energy, state, _ = mps.solve(model, seed, options=self.options, orthogonal_to=selected)
            self.assertAlmostEqual(energy, expected_energy, places=9)
            self.assertLess(np.linalg.norm(h@dense_mps(state)-energy*dense_mps(state)), 1e-8)
            selected.append(state)
        v = np.column_stack([dense_mps(s) for s in selected])
        np.testing.assert_allclose(v @ v.conj().T, columns[:, :4] @ columns[:, :4].conj().T,
                                   atol=1e-9, rtol=0)
        np.testing.assert_array_equal(dense_mps(source), original)

    def test_projected_solve_preserves_external_states_with_different_virtual_gauges(self):
        from tenpy.linalg import np_conserved as npc
        from tenpy.networks.mps import MPS
        for complex_hopping in (False, True):
            model, initial, basis, h, indices, values, vectors = fermion_problem(
                complex_hopping=complex_hopping)
            _, reference, _ = mps.solve(model, initial, options=self.options)
            column = np.zeros(64, dtype=h.dtype)
            column[indices] = vectors[:, 1]
            sites = model.lat.mps_sites()
            tensor = npc.Array.from_ndarray(column.reshape([2]*6), [s.leg for s in sites],
                                           labels=[f'p{i}' for i in range(6)], cutoff=0.)
            candidate = MPS.from_full(sites, tensor, cutoff=0., unit_cell_width=6)
            candidate.gauge_total_charge(np.array([1]))
            self.assertNotEqual(candidate.outer_virtual_legs(), reference.outer_virtual_legs())
            original = [dense_mps(s).copy() for s in (candidate, reference)]
            charges = [[b.qtotal.copy() for b in s._B] for s in (candidate, reference)]
            native_copy = MPS.copy
            copied = []
            def capture(state):
                copied.append(state)
                return native_copy(state)
            with patch.object(MPS, 'copy', capture):
                energy, result, diagnostic = mps.solve(model, candidate,
                    options=self.options, orthogonal_to=[reference])
            self.assertIs(copied[0], candidate)
            self.assertNotIn(reference, copied)
            # TeNPy may retain its own resume copy at final canonicalization;
            # this boundary must not additionally clone the reference tensors.
            self.assertAlmostEqual(energy, values[1], places=10)
            self.assertLess(np.linalg.norm(h @ dense_mps(result)-energy*dense_mps(result)), 1e-8)
            self.assertLess(diagnostic['reference_overlap_magnitudes'][0], 1e-10)
            for state, old, saved in zip((candidate, reference), original, charges):
                np.testing.assert_array_equal(dense_mps(state), old)
                for tensor, charge in zip(state._B, saved):
                    np.testing.assert_array_equal(tensor.qtotal, charge)

    def test_projected_native_energy_does_not_replace_physical_energy_or_overlap(self):
        # PHP has zero modes along the excluded state. A positive physical
        # shift can therefore invalidate the native excited-state interpretation.
        # Keep physical energy/overlap distinct even when native ED reports zero.
        model, initial, basis, h, indices, values, _ = fermion_problem()
        _, ground, _ = mps.solve(model, initial, options=self.options)
        shifted, _, _, _, _, _, _ = fermion_problem()
        shifted.manually_call_init_H = True
        shifted.add_onsite(2., 0, 'Id')
        shifted.init_H_from_terms()
        options = {**self.options, 'diag_method': 'ED_block'}
        energy, candidate, diagnostics = mps.solve(shifted, initial, options=options,
                                                   orthogonal_to=[ground])
        column, reference = dense_mps(candidate), dense_mps(ground)
        self.assertAlmostEqual(energy, float(np.real(np.vdot(column, (h+12*np.eye(len(h)))@column))), places=10)
        self.assertAlmostEqual(diagnostics['reference_overlap_magnitudes'][0],
                               abs(np.vdot(reference, column)), places=12)
        # The caller explicitly selects the original energy zero again, using
        # the same native algorithm; no internal shift or reference filtering.
        energy, recovered, diagnostics = mps.solve(model, initial, options=options,
                                                   orthogonal_to=[ground, ground])
        self.assertAlmostEqual(energy, values[1], places=10)
        self.assertTrue(all(x < 1e-8 for x in diagnostics['reference_overlap_magnitudes']))

    def test_incompatible_physical_sites_and_charge_conventions_are_not_warm_starts(self):
        from tenpy.networks.mps import MPS
        from tenpy.networks.site import FermionSite, SpinHalfSite
        model, _, _, _, _, _, _ = fermion_problem()
        for site, labels in ((FermionSite(conserve='parity'), ['full', 'empty']*3),
                             (SpinHalfSite(conserve=None), ['up', 'down']*3)):
            state = MPS.from_product_state([site]*6, labels, bc='finite', dtype=np.float64, unit_cell_width=6)
            with self.assertRaises((ValueError, AssertionError)):
                mps.solve(model, state, options=self.options)

    def test_retained_native_mps_refines_with_independently_named_mpo_sites(self):
        from autotqft.lattice import interpret
        from autotqft.numerical.hamiltonian import Hamiltonian, mpo
        from autotqft.numerical.hamiltonian_test import chain

        for complex_hopping in (False, True):
            with self.subTest(complex_hopping=complex_hopping), tempfile.TemporaryDirectory() as temp:
                model, initial, _, full, indices, exact, reference = fermion_problem(
                    complex_hopping=complex_hopping)
                document = chain(length=6)
                hopping = -np.exp(.31j) if complex_hopping else -1.
                coefficients = {'hop': {'complex': [float(np.real(hopping)), float(np.imag(hopping))]},
                    'field': {'rational': [-17, 100]}, 'interaction': {'rational': [37, 100]}}
                for term in document['terms']:
                    term['coefficient'] = coefficients[term['id']]
                physical = Hamiltonian(interpret(document))
                target = mpo(physical.model, charges=[[0, 1]]*6)
                np.testing.assert_allclose(physical.action() @ np.eye(64), full, atol=1e-14, rtol=0)
                self.assertNotEqual(initial.sites[0].state_labels, target.H_MPO.sites[0].state_labels)
                coarse_options = deepcopy(self.options)
                coarse_options['trunc_params']['chi_max'] = 2
                coarse_energy, coarse, _ = mps.solve(model, initial, options=coarse_options)
                path = Path(temp)/'retained.h5'
                mps.save(path, coarse, physical.basis)
                original_file = path.read_bytes()
                retained, basis = mps.load(path)
                original_ray = dense_mps(retained).copy()
                original_labels = [dict(s.state_labels) for s in retained.sites]
                energy, refined, _ = mps.solve(target, retained, options=self.options)
                vector = dense_mps(refined)
                self.assertLess(energy, coarse_energy-1e-5)
                self.assertAlmostEqual(energy, exact[0], places=10)
                self.assertGreater(abs(np.vdot(reference[:, 0], vector[indices])), 1.-1e-9)
                self.assertLess(np.linalg.norm(full @ vector-energy*vector), 1e-8)
                result_path = Path(temp)/'refined.h5'
                mps.save(result_path, refined, basis)
                reloaded, coordinates = mps.load(result_path)
                measured = mps.entropy(reloaded, coordinates, region=[0, 2, 4])
                self.assertAlmostEqual(measured['entropy_nats'],
                                       independent_schmidt(vector, basis, [0, 2, 4]), places=10)
                np.testing.assert_array_equal(dense_mps(retained), original_ray)
                self.assertEqual([s.state_labels for s in retained.sites], original_labels)
                self.assertEqual(path.read_bytes(), original_file)

    def test_aliases_do_not_select_coordinates_and_returned_sites_own_named_operators(self):
        model, initial, basis, _, _, exact, _ = fermion_problem()
        initial = deepcopy(initial)
        # Aliases are convenient names for digits, not extra physical states.
        # A source and a destination may also define different named observables.
        for site in {id(s): s for s in initial.sites}.values():
            site.state_labels['vacuum'] = site.state_labels['empty']
            site.add_op('probe', site.N)
        for site in {id(s): s for s in model.H_MPO.sites}.values():
            site.add_op('probe', 2*site.Id-site.N)
        original_ray = dense_mps(initial).copy()
        original_probe = initial.expectation_value('probe').copy()
        energy, state, _ = mps.solve(model, initial, options=self.options)
        self.assertAlmostEqual(energy, exact[0], places=10)
        vector = dense_mps(state)
        probabilities = np.abs(vector.reshape((2,)*6))**2
        probabilities /= probabilities.sum()
        expected_probe = [1.+float(np.take(probabilities, 0, axis=i).sum()) for i in range(6)]
        np.testing.assert_allclose(state.expectation_value('probe'), expected_probe, atol=1e-9, rtol=0)
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)/'result.h5'
            mps.save(path, state, basis)
            loaded, _ = mps.load(path)
            np.testing.assert_allclose(loaded.expectation_value('probe'), expected_probe, atol=1e-9, rtol=0)
        np.testing.assert_array_equal(dense_mps(initial), original_ray)
        np.testing.assert_array_equal(initial.expectation_value('probe'), original_probe)

    def test_native_initialization_rejects_different_charge_order(self):
        from tenpy.linalg import np_conserved as npc
        from tenpy.networks.mps import MPS
        from tenpy.networks.site import Site
        model, initial, _, _, _, _, _ = fermion_problem()
        # Same dimensions and labels, but the charged physical digits differ.
        reversed_charge = Site(npc.LegCharge.from_qflat(initial.chinfo, [[1], [0]]),
            state_labels=['empty', 'full'], sort_charge=False,
            JW=np.diag(np.array([1., -1.])))
        state = MPS.from_product_state([reversed_charge]*6, ['full', 'empty']*3,
                                      bc='finite', dtype=np.float64, unit_cell_width=6)
        with patch('tenpy.algorithms.dmrg.TwoSiteDMRGEngine.run',
                   side_effect=AssertionError('incompatible charges must fail during native initialization')):
            with self.assertRaisesRegex(ValueError, 'incompatible LegCharge'):
                mps.solve(model, state, options=self.options)

    def test_generic_initial_site_helpers_do_not_add_or_remove_fermionic_strings(self):
        from tenpy.networks.mps import MPS
        from tenpy.networks.site import Site
        model, reference_initial, basis, full, _, exact, _ = fermion_problem(complex_hopping=True)
        # A coefficient tensor need not have been prepared with FermionSite.
        # The caller supplies the same physical digit order and charge legs.
        site = Site(reference_initial.sites[0].leg, state_labels=['0', '1'], sort_charge=False)
        initial = MPS.from_product_state([site]*6, [1, 0]*3, bc='finite',
                                         dtype=np.float64, unit_cell_width=6)
        np.testing.assert_array_equal(initial.sites[0].JW.to_ndarray(), np.eye(2))
        original = dense_mps(initial).copy()
        energy, state, _ = mps.solve(model, initial, options=self.options)
        self.assertAlmostEqual(energy, exact[0], places=10)
        vector = dense_mps(state); vector /= np.linalg.norm(vector)
        self.assertLess(np.linalg.norm(full @ vector-energy*vector), 1e-8)
        a, z = np.array([[0., 1.], [0., 0.]]), np.diag([1., -1.])
        annihilators = []
        for i in range(6):
            op = np.ones((1, 1))
            for j in range(6):
                op = np.kron(op, z if j < i else a if j == i else np.eye(2))
            annihilators.append(op)
        expected = np.array([[np.vdot(left @ vector, right @ vector)
                              for right in annihilators] for left in annihilators])
        np.testing.assert_allclose(state.correlation_function('Cd', 'C', autoJW=True),
                                   expected, atol=1e-9, rtol=0)
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)/'fermion.h5'
            mps.save(path, state, basis)
            loaded, _ = mps.load(path)
            np.testing.assert_allclose(loaded.correlation_function('Cd', 'C', autoJW=True),
                                       expected, atol=1e-9, rtol=0)
        np.testing.assert_array_equal(dense_mps(initial), original)
        np.testing.assert_array_equal(initial.sites[0].JW.to_ndarray(), np.eye(2))

    def test_observation_failure_does_not_discard_a_real_solve(self):
        model, initial, _, _, _, values, _ = fermion_problem()
        def failed_observer(event):
            raise OSError('test observer failure')
        energy, state, record = mps.solve(model, initial, options=self.options, observer=failed_observer)
        self.assertAlmostEqual(energy, values[0], places=10)
        self.assertGreater(record['observation_failures'], 0)
        self.assertEqual(state.bc, 'finite')

    def test_complex_hamiltonian_can_start_from_a_real_native_product_state(self):
        from tenpy.networks.mps import MPS
        model, _, _, _, _, values, _ = fermion_problem(complex_hopping=True)
        initial = MPS.from_product_state(model.lat.mps_sites(), ['full', 'empty']*3,
                                         bc='finite', dtype=np.float64, unit_cell_width=6)
        energy, state, _ = mps.solve(model, initial, options=self.options)
        self.assertAlmostEqual(energy, values[0], places=10)
        self.assertEqual(initial.dtype, np.dtype('float64'))
        self.assertEqual(state.dtype, np.dtype('complex128'))

    def test_real_mpo_preserves_complex_finite_bond_trial_states(self):
        from tenpy.models.spins import SpinChain
        from tenpy.networks.mps import MPS

        model = SpinChain({'L': 4, 'S': .5, 'Jx': 0., 'Jy': -4., 'Jz': 0.,
                           'hz': 0., 'bc_MPS': 'finite', 'conserve': None})
        self.assertEqual(model.H_MPO.dtype, np.dtype('float64'))
        y = np.array([[0., -1j], [1j, 0.]], dtype=np.complex128)
        full = np.zeros((16, 16), dtype=np.complex128)
        for bond in range(3):
            term = np.ones((1, 1), dtype=np.complex128)
            for site in range(4):
                term = np.kron(term, y if site in (bond, bond+1) else np.eye(2))
            full -= term
        np.testing.assert_array_equal(full.imag, 0.)
        self.assertAlmostEqual(eigh(full, eigvals_only=True)[0], -3., places=12)
        plus_y = np.array([1., 1j], dtype=np.complex128)/np.sqrt(2.)
        basis = basis_for([2]*4)
        # Every real product state has <Y_i Y_j> = 0. Complex products can
        # reach the ground energy; a real entangled state needs bond two here.
        for dtype, product, cap, expected in (
                (np.float64, ['up']*4, 1, 0.),
                (np.complex128, [plus_y]*4, 1, -3.),
                (np.float64, ['up']*4, 2, -3.)):
            with self.subTest(dtype=dtype, bond=cap), tempfile.TemporaryDirectory() as temp:
                initial = MPS.from_product_state(model.lat.mps_sites(), product,
                    bc='finite', dtype=dtype, unit_cell_width=1)
                original = dense_mps(initial).copy()
                options = {'max_sweeps': 6, 'min_sweeps': 1, 'mixer': False,
                           'diag_method': 'lanczos', 'trunc_params': {'chi_max': cap}}
                energy, state, _ = mps.solve(model, initial, options=options)
                self.assertEqual(state.dtype, np.dtype(dtype))
                self.assertAlmostEqual(energy, expected, places=11)
                column = dense_mps(state)
                self.assertAlmostEqual(np.vdot(column, full @ column).real, expected, places=11)
                np.testing.assert_array_equal(dense_mps(initial), original)
                path = Path(temp)/'state.h5'
                mps.save(path, state, basis)
                loaded, loaded_basis = mps.load(path)
                self.assertEqual(loaded.dtype, np.dtype(dtype))
                self.assertAlmostEqual(abs(np.vdot(column, dense_mps(loaded))), 1., places=11)
                self.assertAlmostEqual(model.H_MPO.expectation_value(loaded).real, expected, places=11)
                measured = mps.entropy(loaded, loaded_basis, region=[1, 2])['entropy_nats']
                self.assertAlmostEqual(measured, independent_schmidt(column, basis, [1, 2]), places=11)


if __name__ == '__main__':
    unittest.main()
