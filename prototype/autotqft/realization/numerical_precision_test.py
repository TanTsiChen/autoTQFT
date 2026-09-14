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
    def test_checked_sector_native_precision_is_preserved_before_reconstruction(self):
        from autotqft.backends.symbolic import scalar_expression
        from autotqft.lattice import interpret
        from autotqft.realization.lattice_task import binding, json_text

        native = np.linalg.eigh
        for complex_action in (False, True):
            doc = document(complex_action)
            model = interpret(doc)
            basis = list(model.full_basis())
            columns = [model.column(ket) for ket in basis]
            dimension = model.dimension
            data = {'context_mode': 'physical-only', 'specialization': {},
                'basis': {'kind': 'model_reference_product_basis', 'last_factor_varies_fastest': True,
                          'local_dimensions': [model.spaces[s].dimension for s in model.assignment]},
                'sectors': [{'label': 0, 'dimension': dimension,
                    'map': [[int(i == j) for j in range(dimension)] for i in range(dimension)],
                    'hamiltonian': [[scalar_expression(column.get(ket, 0)) for column in columns] for ket in basis]}]}
            handoff = {'model_binding': binding(json_text(doc).encode()),
                'data_binding': binding(json_text(data).encode()), 'data': data,
                'request_binding': binding(b'consumer control'), 'check_binding': binding(b'consumer control')}
            dtype = np.dtype(np.complex128 if complex_action else np.float64)
            def checked(matrix):
                self.assertEqual(matrix.dtype, dtype)
                return native(matrix)
            with patch.object(np.linalg, 'eigh', side_effect=checked):
                result = dense.solve(doc, max_dimension=16, tolerance=1e-8, decomposition=handoff)
            self.assertEqual(result.states.dtype, dtype)
            for damaged in ('energies', 'states'):
                def corrupted(matrix):
                    energies, states = native(matrix)
                    if damaged == 'energies':
                        energies = energies.astype(np.float32)
                    else:
                        states = states.astype(np.complex64 if complex_action else np.float32)
                    return energies, states
                with self.subTest(complex_action=complex_action, damaged=damaged), \
                        patch.object(np.linalg, 'eigh', side_effect=corrupted), self.assertRaises(PrecisionError):
                    dense.solve(doc, max_dimension=16, tolerance=1e-8, decomposition=handoff)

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
