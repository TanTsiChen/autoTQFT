"""Real/complex double eigensolves and rejection of precision contamination."""

from dataclasses import replace
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from scipy.sparse.linalg import LinearOperator

from autotqft.lattice.expressions import load
from autotqft.realization import block_ritz, dense_reference as dense, observables as obs
from autotqft.realization import low_energy as low, low_energy_run as run, matrix_free as mf
from autotqft.realization import pauli_block_counts, pauli_reference, spectral_guard
from autotqft.realization.numerical_precision import PrecisionError, double_array


EXAMPLES = Path(__file__).resolve().parents[3] / 'harness/contracts/examples/lattice-v2'
MEMORY = 512 * 2**20


def document(complex_action=False):
    doc = load(EXAMPLES / 'binary-cell.json')
    doc['local_spaces']['Q']['operators']['Y'] = {
        'matrix': [[0, {'complex': [0, -1]}], [{'complex': [0, 1]}, 0]]}
    doc['terms'].append({'id': 'yy', 'domain': 'cells', 'coefficient': 1,
        'operators': [['Q', 'Y', 'a'], ['Q', 'Y', 'b']]})
    if complex_action:
        doc['terms'].append({'id': 'y', 'domain': 'cells', 'coefficient': {'rational': [1, 17]},
                            'operators': [['Q', 'Y', 'a']]})
    return doc


class NumericalPrecisionTest(unittest.TestCase):
    def test_dense_sparse_and_matrix_free_native_arithmetic_matches_exact_action(self):
        # A PETSc process has one scalar type. Exercise both actual native
        # paths in separate processes, as the numerical job boundary does.
        for complex_action in (False, True):
            code = ("from autotqft.realization.numerical_precision_test import NumericalPrecisionTest\n"
                    "case = NumericalPrecisionTest()\n"
                    f"case._check_native_arithmetic({complex_action!r})\n")
            child = subprocess.run([sys.executable, '-B', '-c', code], capture_output=True, text=True)
            self.assertEqual(child.returncode, 0, child.stdout + child.stderr)

    def _check_native_arithmetic(self, complex_action):
        native_dense, native_block, native_slepc = np.linalg.eigh, low.lobpcg, low.slepc_solver.solve
        dtype = np.dtype(np.complex128 if complex_action else np.float64)
        doc, seen = document(complex_action), []
        def dense_call(matrix, *args, **kwargs):
            self.assertEqual(matrix.dtype, dtype)
            result = native_dense(matrix, *args, **kwargs)
            self.assertEqual(result[0].dtype, np.dtype(np.float64))
            self.assertEqual(result[1].dtype, dtype)
            seen.append('dense')
            return result
        def block_call(operator, initial, **kwargs):
            self.assertEqual(operator.dtype, dtype)
            self.assertEqual(initial.dtype, dtype)
            result = native_block(operator, initial, **kwargs)
            self.assertEqual(result[0].dtype, np.dtype(np.float64))
            self.assertEqual(result[1].dtype, dtype)
            seen.append('block')
            return result
        def slepc_call(operator, initial, count, **kwargs):
            self.assertEqual(operator.dtype, dtype)
            self.assertEqual(initial.dtype, dtype)
            result = native_slepc(operator, initial, count, **kwargs)
            self.assertEqual(result[0].dtype, np.dtype(np.float64))
            self.assertEqual(result[1].dtype, dtype)
            seen.append('slepc')
            return result
        with patch.object(np.linalg, 'eigh', side_effect=dense_call):
            reference = dense.solve(doc, max_dimension=16, tolerance=1e-8)
        with patch.object(low, 'lobpcg', side_effect=block_call):
            explicit = low.solve(doc, initial_count=2, max_count=2, memory_bytes=MEMORY,
                                 coverage_memory_bytes=MEMORY, max_iterations=150)
        with patch.object(low.slepc_solver, 'solve', side_effect=slepc_call):
            implicit = low.solve_iterative(doc, initial_count=2, max_count=2,
                                            memory_bytes=MEMORY, max_iterations=150)
        self.assertEqual(seen[0], 'dense')
        self.assertGreaterEqual(seen.count('block'), 1)
        self.assertGreaterEqual(seen.count('slepc'), 1)
        for result in (reference, explicit, implicit):
            self.assertEqual(result.matrix.dtype, dtype)
            self.assertEqual(result.states.dtype, dtype)
            self.assertEqual(result.energies.dtype, np.dtype(np.float64))
        np.testing.assert_allclose(explicit.energies, reference.energies[:2], atol=1e-9)
        np.testing.assert_allclose(implicit.energies, reference.energies[:2], atol=1e-9)
        # Complex observables remain legitimate on real eigensystems.
        projection, _ = dense.local_projection(reference, reference.model.geometry.factors[0], 'Y', q=2)
        self.assertEqual(projection.dtype, np.dtype(np.complex128))


    def test_exact_nonhermitian_input_is_refused_by_every_representation(self):
        doc = document()
        doc['terms'].append({'id': 'antihermitian', 'domain': 'cells',
                            'coefficient': {'complex': [0, 1]}, 'operators': [['Q', 'Y', 'a']]})
        for assemble in (lambda: dense.assemble(doc, max_dimension=16),
                         lambda: low.assemble(doc, count=2, memory_bytes=MEMORY),
                         lambda: mf.compile_hamiltonian(doc, memory_bytes=MEMORY)):
            with self.assertRaises(dense.PhysicalCheckFailed):
                assemble()

    def test_absolute_construction_check_is_independent_of_solver_accuracy(self):
        from scipy import sparse
        for scale in (1., 1e9):
            for convert in (np.asarray, sparse.csr_array):
                good = convert(np.array([[scale, 2.+2e-11], [2., -scale]]))
                check = dense.check_numeric_hermiticity(good, roundoff_allowance=0.)
                self.assertAlmostEqual(check['construction_tolerance'], 1e-10)
                self.assertGreater(check['hermiticity_frobenius_error'], 0.)
                bad = convert(np.array([[scale, 2.+2e-9], [2., -scale]]))
                with self.assertRaisesRegex(dense.NumericalQualityFailed, 'construction tolerance'):
                    dense.check_numeric_hermiticity(bad, roundoff_allowance=1.)
        model, matrix, conversion = dense.assemble(document(), max_dimension=16)
        matrix[0, 1] += 2e-11
        with patch.object(dense, 'assemble', return_value=(model, matrix, conversion)):
            accepted = dense.solve(document(), max_dimension=16, tolerance=1e-8)
            self.assertGreater(accepted.quality['coefficient_conversion_frobenius_error_estimate'], 1e-11)
            with self.assertRaisesRegex(dense.NumericalQualityFailed, 'Complete-spectrum error'):
                dense.solve(document(), max_dimension=16, tolerance=1e-14)

    def test_realness_uses_absolute_entries_and_retains_operator_error(self):
        from scipy import sparse
        from autotqft.realization.numerical_precision import real_numeric_matrix, REALNESS_TOLERANCE
        real = np.eye(3)
        self.assertIs(real_numeric_matrix(real)[0], real)
        physical = np.array([[0., 1e-15j], [-1e-15j, 0.]])
        self.assertIs(real_numeric_matrix(physical, physical_imaginary=True)[0], physical)
        for background in (1., 1e9):
            for imaginary in (2e-14, 2e-9):
                original = np.array([[background, 1.+1j*imaginary], [1.-1j*imaginary, -background]])
                for matrix in (original, sparse.csr_array(original)):
                    selected, error = real_numeric_matrix(matrix)
                    selected = selected.toarray() if sparse.issparse(selected) else selected
                    self.assertEqual(selected.dtype.kind, 'f' if imaginary < REALNESS_TOLERANCE else 'c')
                    self.assertLessEqual(np.linalg.norm(original-selected, 2), error+1e-30)
                    np.testing.assert_allclose(np.linalg.eigvalsh(selected), np.linalg.eigvalsh(original),
                                               atol=error, rtol=1e-15)

    def test_unresolved_symbolic_reality_uses_the_local_numeric_bound(self):
        doc = document()
        doc['instance']['shape'] = [1, 1]
        doc['terms'].append({'id': 'residue', 'domain': 'cells',
            'coefficient': {'rational': [1, 10**14]}, 'operators': [['Q', 'Y', 'a']]})
        expected = mf.compile_operator(doc, memory_bytes=MEMORY) @ np.eye(4, dtype=np.complex128)
        # Qualify the numerical fallback separately from the exact proof owner.
        with patch.object(mf, '_real_sum', return_value=None):
            action = mf.compile_hamiltonian(doc, memory_bytes=MEMORY)
            products = mf.compile_local_products(doc, memory_bytes=MEMORY, hermitian=True, real_factors=True)
        self.assertEqual(action.dtype, np.dtype('float64'))
        self.assertEqual(products.dtype, np.dtype('float64'))
        represented = np.zeros((4, 4), np.float64)
        for c, factors in products.terms:
            locals = dict(factors)
            represented += c*np.kron(locals.get(0, np.eye(2)), locals.get(1, np.eye(2)))
        np.testing.assert_allclose(action @ np.eye(4), represented, atol=1e-15)
        self.assertLessEqual(np.linalg.norm(expected-represented, 2), products.conversion_error)
        doc['terms'][-1]['coefficient'] = {'rational': [1, 10**8]}
        with patch.object(mf, '_real_sum', return_value=None):
            self.assertEqual(mf.compile_hamiltonian(doc, memory_bytes=MEMORY).dtype, np.dtype('complex128'))

    def test_known_physical_imaginary_terms_survive_dense_sparse_matrix_free_and_mpo(self):
        from copy import deepcopy
        doc = document()
        doc['instance']['shape'] = [1, 1]
        doc['terms'].append({'id': 'residue', 'domain': 'cells',
            'coefficient': {'rational': [1, 10**14]}, 'operators': [['Q', 'Y', 'a']]})
        exact = mf.compile_operator(doc, memory_bytes=MEMORY)
        expected = exact @ np.eye(4, dtype=np.complex128)
        model, reference, error = dense.assemble(doc, max_dimension=4)
        action = mf.compile_hamiltonian(doc, memory_bytes=MEMORY)
        self.assertEqual(action.dtype, np.dtype('complex128'))
        self.assertEqual(reference.dtype, np.dtype('complex128'))
        for matrix, allowance in ((reference, error), (action @ np.eye(4), action.conversion_error)):
            self.assertLessEqual(np.linalg.norm(expected-matrix, 2), allowance*1.01)
            np.testing.assert_allclose(np.linalg.eigvalsh(matrix), np.linalg.eigvalsh(expected), atol=allowance, rtol=1e-15)
        action.materialize()
        np.testing.assert_allclose(action._sparse_matrix.toarray(), reference, atol=0.)
        products = mf.compile_local_products(doc, memory_bytes=MEMORY, hermitian=True, real_factors=True)
        self.assertEqual(products.dtype, np.dtype('complex128'))
        self.assertGreater(products.conversion_error, 0.)
        # Unrelated large real terms cannot erase a physically resolved Y field.
        local = deepcopy(doc)
        local['terms'][-1]['coefficient'] = {'rational': [1, 10**8]}
        local['terms'][0]['coefficient'] = 10**9
        self.assertEqual(mf.compile_hamiltonian(local, memory_bytes=MEMORY).dtype, np.dtype('complex128'))
        # Check larger local-product input without enumerating a dense matrix.
        doc['instance']['shape'] = [4, 2]
        with patch.object(type(model), 'full_basis', side_effect=AssertionError('No dense dtype probe')):
            large = mf.compile_hamiltonian(doc, memory_bytes=MEMORY)
        self.assertEqual(large.dtype, np.dtype('complex128'))
        vector = np.random.default_rng(6301).normal(size=large.shape[0])
        vector /= np.linalg.norm(vector)
        self.assertTrue(np.all(np.isfinite(large @ vector)))

    def test_low_precision_is_rejected_even_when_residuals_are_exactly_zero(self):
        h, e, v = np.diag([0., 0., 1., 2.]), np.array([0., 0., 1., 2.]), np.eye(4)
        for dtype in (np.float16, np.float32, np.complex64):
            for index in range(3):
                inputs = [h, e, v]
                inputs[index] = inputs[index].astype(dtype)
                for validate in (dense.validate_eigensystem, low.validate_pairs):
                    with self.assertRaises(PrecisionError):
                        validate(*inputs, tolerance=1e-8)
        # This splitting is representable in binary64 and lost in binary32.
        split = np.array([-1., -1.+2.**-35])
        self.assertGreater(np.diff(split)[0], 0)
        self.assertEqual(np.diff(split.astype(np.float32))[0], 0)
        with self.assertRaises(PrecisionError):
            dense.validate_eigensystem(np.diag(split), split.astype(np.float32), np.eye(2), tolerance=1e-8)
        with self.assertRaises(PrecisionError):
            double_array([0., np.float32(1)], 'Nested numerical input')

    def test_operators_preconditioners_observables_and_exact_proof_coordinates_refuse_single(self):
        operator = mf.compile_hamiltonian(document(), memory_bytes=MEMORY)
        with self.assertRaises(PrecisionError):
            operator @ np.ones((16, 2), dtype=np.float32)
        with self.assertRaises(PrecisionError):
            obs.subsystem_columns(operator.model, np.ones((16, 2), dtype=np.complex64), [0])
        with self.assertRaises(PrecisionError):
            pauli_reference.transform(np.eye(16, dtype=np.float32), 4, [])
        with self.assertRaises(PrecisionError):
            pauli_block_counts.congruence_rows(np.eye(4, dtype=np.int64), np.zeros((4, 4), dtype=np.int64),
                                              np.eye(4, dtype=np.float32))
        with self.assertRaises(PrecisionError):
            spectral_guard.probe(operator, np.eye(16, 2, dtype=np.float32), boundary_energy=0.,
                boundary_residual=0., conversion=0., seed=[1], max_degree=4,
                failure_probability=.01, tolerance=1e-8)
        bad = LinearOperator((32, 32), dtype=np.float64,
            matvec=lambda v: np.asarray(v, dtype=np.float32),
            matmat=lambda v: np.asarray(v, dtype=np.float32))
        h = np.diag(np.arange(32, dtype=np.float64))
        start = np.random.default_rng(1100).normal(size=(32, 3))
        for a, preconditioner in ((bad, None), (h, bad)):
            with self.assertRaises(PrecisionError):
                block_ritz.solve(a, start, wanted=2, basis_limit=12, max_iterations=3,
                                 tolerance=1e-12, preconditioner=preconditioner)

    def test_native_single_output_cannot_become_an_accepted_frame_or_archive(self):
        doc = document()
        reference = dense.solve(doc, max_dimension=16, tolerance=1e-8)
        def corrupted(operator, initial, k, **kwargs):
            return (reference.energies[:k].astype(np.float32),
                    reference.states[:, :k].astype(np.float32), {'status': 'returned'})
        with patch.object(low.slepc_solver, 'solve', side_effect=corrupted), self.assertRaises(PrecisionError):
            low.solve_iterative(doc, initial_count=2, max_count=2, memory_bytes=MEMORY)
        result = low.solve_iterative(doc, initial_count=2, max_count=2, memory_bytes=MEMORY)
        with tempfile.TemporaryDirectory() as root:
            target = Path(root)/'bad'
            with self.assertRaises(PrecisionError):
                run.save(replace(result, states=result.states.astype(np.complex64)), target)
            self.assertFalse(target.exists())

    def test_real_and_historical_complex_double_archives_reopen(self):
        result = low.solve_iterative(document(), initial_count=2, max_count=2, memory_bytes=MEMORY)
        self.assertEqual(result.states.dtype, np.dtype(np.float64))
        with tempfile.TemporaryDirectory() as root:
            for dtype in (np.float64, np.complex128):
                current = replace(result, states=result.states.astype(dtype))
                target = Path(root)/np.dtype(dtype).name
                binding = run.save(current, target)
                reopened, _ = run.reopen(target, expected_manifest_sha256=binding['sha256'], memory_bytes=MEMORY)
                np.testing.assert_array_equal(reopened.states, current.states)


if __name__ == '__main__':
    unittest.main()
