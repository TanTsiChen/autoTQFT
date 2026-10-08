"""Independent action/spectrum controls and adversarial empirical coverage."""

from copy import deepcopy
from contextlib import ExitStack
import gc
import json
import multiprocessing
import os
from pathlib import Path
import threading
import unittest
from unittest.mock import patch
import weakref

import numpy as np
from scipy import sparse
import sympy as sp

from autotqft.lattice.expressions import load
from autotqft.lattice.model import InterpretedModel, interpret
from autotqft.lattice import interpretation_test as lattice_controls
from autotqft.realization import dense_reference as dense, low_energy as low, matrix_free as mf


EXAMPLES = Path(__file__).resolve().parents[3] / "harness/contracts/examples/lattice-v2"
MEMORY = 512 * 2**20
OPTIONS = dict(initial_count=2, max_count=12, memory_bytes=MEMORY)


def physical(name):
    return low.prepare_numerical_input(load(EXAMPLES / (name + ".json")))


def native_frame(energies, states, requested, *, status=None):
    """Explicit test candidates; no native-library qualification claim."""
    return energies, states, {'status': status or ('returned' if len(energies) == requested else
        'native_partial_return'), 'requested_count': requested,
        'returned_count': len(energies), 'numMatvecs': 0}


def failed_native(operator, initial, count, **unused):
    return native_frame(np.empty(0), np.empty((operator.shape[0], 0), dtype=operator.dtype),
                        count, status='native_numerical_failure')


def _physical_control(document, options, forbid_assembly):
    with ExitStack() as stack:
        if forbid_assembly:
            for owner, name in ((InterpretedModel, 'full_basis'), (InterpretedModel, 'column'),
                                (low, 'index_coverage'), (sparse, 'csr_array')):
                stack.enter_context(patch.object(owner, name, side_effect=AssertionError('No global assembly')))
        result = low.solve_iterative(document, **options)
    # Pass physical data, never a native action or its runtime handles.
    return result.model.document, {key: getattr(result, key) for key in low.LowEnergyResult.__dataclass_fields__
                                   if key not in {'model', 'matrix'}}


def solve_isolated(document, *, forbid_assembly=False, **options):
    """One finite test case per native scalar process, as for ordinary ED jobs."""
    worker = multiprocessing.get_context('spawn').Pool(1)
    try:
        physical_document, fields = worker.apply(_physical_control, (document, options, forbid_assembly))
    finally:
        worker.close()
        worker.join()
    operator = mf.compile_hamiltonian(physical_document, memory_bytes=options['memory_bytes'])
    if fields['sector'] is not None:
        from autotqft.realization import conserved_sectors
        operator = conserved_sectors.prepare(operator, fields['sector']['selection'],
                                            memory_bytes=options['memory_bytes'])
        np.testing.assert_array_equal(operator.physical_indices, fields['physical_indices'])
    return low.LowEnergyResult(model=operator.model, matrix=operator, **fields)


def checked_boundary_result():
    """Compared tiny-field frame with failed, finite larger-block controls.

    Observe the four-state frame with independent starts before deliberately
    failing its expansion; this fixture tests retention, not skipped starts.
    """
    doc = load(EXAMPLES / "edge-qubits.json")
    doc["instance"]["parameters"].update(hx={"rational": [1, 10000]}, hz={"rational": [7, 100000]})
    reference = dense.solve(doc, max_dimension=256, tolerance=1e-8)
    def spoiled_exterior(operator, initial, count, **kwargs):
        k = initial.shape[1]
        states = reference.states[:, :k].copy()
        if k > 4:
            states[:, -1] = (states[:, -1] + reference.states[:, -1]) / np.sqrt(2)
        return reference.energies[:k].copy(), states, {
            'status': 'returned', 'requested_count': count, 'returned_count': k, 'numMatvecs': 0}
    with patch.object(low.slepc_solver, "solve", side_effect=spoiled_exterior):
        result = low.solve_iterative(doc, **{**OPTIONS, 'initial_count': 4}, minimum_count=4)
    return result, reference


class MatrixFreeTest(unittest.TestCase):
    def test_complex_action_uses_a_complete_nonzero_gram_row(self):
        document = load(EXAMPLES / 'binary-cell.json')
        document['instance']['shape'] = [2, 1]
        document['local_spaces']['Q']['operators']['Y'] = {
            'matrix': [[0, {'complex': [0, -1]}], [{'complex': [0, 1]}, 0]]}
        document['terms'] = [{'id': 'imaginary', 'domain': 'cells', 'coefficient': 1,
                              'operators': [['Q', 'Y', 'a']]}]
        events = []
        operator = mf.compile_hamiltonian(document, memory_bytes=MEMORY, observer=events.append)
        self.assertEqual(operator.dtype, np.dtype('complex128'))
        returned = next(event for event in events if event['phase'] == 'reality_gram_return')
        self.assertLess(returned['completed'], returned['total'])
        local = np.kron([[0, -1j], [1j, 0]], np.eye(2))
        expected = np.kron(local, np.eye(4)) + np.kron(np.eye(4), local)
        np.testing.assert_allclose(operator @ np.eye(16), expected, atol=1e-15)

    def test_cancelling_gram_rows_preserve_real_and_complex_actions(self):
        document = load(EXAMPLES / 'binary-cell.json')
        document['instance']['shape'] = [1, 1]
        document['local_spaces']['Q']['operators'].update({
            'X': {'matrix': [[0, 1], [1, 0]]},
            'Y': {'matrix': [[0, {'complex': [0, -1]}], [{'complex': [0, 1]}, 0]]},
            'P0': {'matrix': [[1, 0], [0, 0]]},
            'P1': {'matrix': [[0, 0], [0, 1]]}})
        document['terms'] = [
            {'id': 'part0', 'domain': 'cells', 'coefficient': 1, 'operators': [['Q', 'Y', 'a'], ['Q', 'P0', 'b']]},
            {'id': 'part1', 'domain': 'cells', 'coefficient': 1, 'operators': [['Q', 'Y', 'a'], ['Q', 'P1', 'b']]},
            {'id': 'subtract', 'domain': 'cells', 'coefficient': -1, 'operators': [['Q', 'Y', 'a']]}]
        for extra in (False, True):
            with self.subTest(complex_action=extra):
                selected = deepcopy(document)
                if extra:
                    selected['terms'].append({'id': 'unseen_entry', 'domain': 'cells', 'coefficient': 1,
                                              'operators': [['Q', 'Y', 'a'], ['Q', 'X', 'b']]})
                events = []
                operator = mf.compile_hamiltonian(selected, memory_bytes=MEMORY, observer=events.append)
                self.assertTrue(any(event['phase'] == 'reality_gram_start' for event in events))
                self.assertEqual(operator.dtype, np.dtype('complex128' if extra else 'float64'))
                expected = np.kron([[0, -1j], [1j, 0]], [[0, 1], [1, 0]]) if extra else np.zeros((4, 4))
                np.testing.assert_allclose(operator @ np.eye(4), expected, atol=1e-15)

    def test_sparse_storage_counts_coalesced_positions_and_native_dtype(self):
        from autotqft.realization.mps_test import document
        for complex_action in (False, True):
            with self.subTest(complex_action=complex_action):
                doc = document('spin_half', n=4, complex_action=complex_action)
                operator = mf.compile_hamiltonian(doc, memory_bytes=512*2**20)
                plan = operator.sparse_storage_estimate()
                matrix, _ = operator.sparse_matrix(memory_bytes=512*2**20)
                self.assertEqual(matrix.dtype, np.dtype(np.complex128 if complex_action else np.float64))
                self.assertLessEqual(matrix.nnz, plan['matrix_entries_upper_bound'])
                self.assertLess(plan['matrix_entries_upper_bound'], plan['transition_entries_upper_bound'])
                stored = matrix.data.nbytes+matrix.indices.nbytes+matrix.indptr.nbytes
                self.assertLessEqual(stored, plan['matrix_bytes_upper_bound'])
                reference = dense.solve(doc, max_dimension=256, tolerance=1e-10)
                np.testing.assert_allclose(matrix.toarray(), reference.matrix, atol=1e-13)

    def test_optional_normalization_cache_preserves_near_budget_requests(self):
        document = physical('binary-cell')
        reference = dense.solve(document, max_dimension=256, tolerance=1e-10)
        budget = 129*2**20
        operator = mf.compile_hamiltonian(document, memory_bytes=budget)
        np.testing.assert_allclose(operator @ np.eye(operator.shape[0]), reference.matrix, atol=1e-13)
        normalizer, reserve = mf._normalizer([2], budget)
        matrix = sp.ImmutableMatrix([[0, 2], [2, 0]])
        expected = mf._canonical_matrix(matrix)
        self.assertEqual(normalizer(matrix), expected)
        self.assertEqual(reserve(budget-1), 0)
        self.assertEqual(normalizer(matrix), expected)
        underestimated = mf.compile_hamiltonian(document, memory_bytes=1)
        np.testing.assert_allclose(underestimated @ np.eye(underestimated.shape[0]), reference.matrix, atol=1e-13)

    def test_real_sum_of_complex_off_diagonal_terms_matches_full_diagonalization(self):
        rng = np.random.default_rng(1294)
        for diagonal in (0, 1):
            with self.subTest(dense_local_factor=bool(diagonal)):
                document = load(EXAMPLES/'binary-cell.json')
                document['instance']['shape'] = [1, 1]
                document['local_spaces']['Q']['operators']['A'] = {'matrix': [
                    [diagonal, {'complex': [1, 1]}], [{'complex': [2, 1]}, 2*diagonal]]}
                document['terms'] = [{'id': 'real_sum', 'domain': 'cells', 'coefficient': 1,
                                     'operators': [['Q', 'A', 'a']], 'hc': True}]
                expected = np.kron([[2.*diagonal, 3.], [3., 4.*diagonal]], np.eye(2))
                with patch.object(InterpretedModel, 'full_basis', side_effect=AssertionError('No full matrix proof')):
                    operator = mf.compile_hamiltonian(document, memory_bytes=MEMORY, chunk_rows=3)
                self.assertEqual(operator.dtype, np.dtype('float64'))
                self.assertEqual(operator.real_arithmetic_evidence, 'exact_conjugation_local_product_norm_identity')
                reference = dense.solve(document, max_dimension=4, tolerance=1e-12)
                np.testing.assert_allclose(reference.matrix, expected, atol=1e-15)
                for complex_input in (False, True):
                    vectors = rng.normal(size=(4, 3))
                    if complex_input:
                        vectors = vectors + 1j*rng.normal(size=vectors.shape)
                    np.testing.assert_allclose(operator @ vectors, expected @ vectors, atol=4e-15)
                operator.materialize()
                self.assertEqual(operator._sparse_matrix.dtype, np.dtype('float64'))
                np.testing.assert_allclose(operator._sparse_matrix.toarray(), reference.matrix, atol=1e-15)
                energies, states = np.linalg.eigh(operator._sparse_matrix.toarray())
                np.testing.assert_allclose(energies, reference.energies, atol=1e-14)
                np.testing.assert_allclose(states[:, :2] @ states[:, :2].T,
                                           reference.states[:, :2] @ reference.states[:, :2].T, atol=1e-14)
                # A local imaginary action above the absolute representation
                # threshold survives independently of requested solve accuracy.
                document['local_spaces']['Q']['operators']['Y'] = {
                    'matrix': [[0, {'complex': [0, -1]}], [{'complex': [0, 1]}, 0]]}
                document['terms'].append({'id': 'small_imaginary', 'domain': 'cells',
                    'coefficient': {'rational': [1, 10**9]}, 'operators': [['Q', 'Y', 'a']]})
                complex_operator = mf.compile_hamiltonian(document, memory_bytes=MEMORY)
                self.assertEqual(complex_operator.dtype, np.dtype('complex128'))
                complex_operator.materialize()
                imaginary = complex_operator._sparse_matrix.toarray().imag
                np.testing.assert_allclose(imaginary, np.kron([[0., -1e-9], [1e-9, 0.]], np.eye(2)), atol=1e-24)

    def test_raw_assembly_defect_is_rejected_before_hermitian_repair_or_solve(self):
        document = physical('binary-cell')
        operator = mf.compile_hamiltonian(document, memory_bytes=MEMORY)
        raw, cost = mf.ProductOperator.sparse_matrix(operator, memory_bytes=MEMORY, raw=True)
        broken = raw.toarray()
        broken[0, 1] += .001
        with patch.object(mf.ProductOperator, 'sparse_matrix', return_value=(sparse.csr_array(broken), cost)):
            with self.assertRaisesRegex(dense.NumericalQualityFailed, 'Raw Hamiltonian defect'):
                operator.materialize()
        self.assertFalse(hasattr(operator, '_sparse_matrix'))
        with patch.object(dense, 'assemble', return_value=(operator.model, broken, 0.)), \
             patch.object(np.linalg, 'eigh', side_effect=AssertionError('Must inspect both triangles first')):
            with self.assertRaisesRegex(dense.NumericalQualityFailed, 'Raw Hamiltonian defect'):
                dense.solve(document, max_dimension=256, tolerance=1e-8)

    def test_complex_diagonal_products_use_the_proved_real_hamiltonian_action(self):
        from autotqft.realization.ed_local_controls import make_model
        rng = np.random.default_rng(291)
        for seed in (52000, 52001, 52002, 52003):
            with self.subTest(seed=seed):
                document, expected, _ = make_model('qutrit_clock', seed, 4)
                with patch.object(InterpretedModel, 'matrix', side_effect=AssertionError('No full matrix proof')):
                    operator = mf.compile_hamiltonian(document, memory_bytes=MEMORY, chunk_rows=7)
                self.assertEqual(operator.dtype, np.dtype('float64'))
                self.assertEqual(operator.statistics()['real_arithmetic_evidence'],
                                 'exact_real_off_diagonal_products_and_Hermiticity')
                self.assertTrue(any(m.dtype == np.complex128 for _, factors, _ in operator.terms for _, m in factors))
                self.assertEqual(float(np.max(np.abs(expected.imag))), 0.)
                for complex_input in (False, True):
                    vectors = rng.normal(size=(81, 3))
                    if complex_input:
                        vectors = vectors+1j*rng.normal(size=vectors.shape)
                    value = operator @ vectors
                    self.assertEqual(value.dtype, vectors.dtype)
                    np.testing.assert_allclose(value, expected @ vectors, atol=2e-14, rtol=2e-14)
                centered, shift = operator.centered()
                self.assertEqual(centered.dtype, np.dtype('float64'))
                np.testing.assert_allclose(centered @ vectors + shift*vectors,
                                           expected @ vectors, atol=2e-14, rtol=2e-14)
                np.testing.assert_allclose(operator.diagonal(), expected.diagonal().real, atol=2e-14)
                planned = operator.sparse_storage_estimate()
                matrix, cost = operator.sparse_matrix(memory_bytes=MEMORY)
                self.assertEqual(matrix.dtype, np.dtype('float64'))
                self.assertEqual((matrix-matrix.T).nnz, 0)
                np.testing.assert_allclose(matrix.toarray(), expected, atol=2e-14, rtol=2e-14)
                self.assertLessEqual(cost['estimated_peak_bytes'], planned['estimated_peak_bytes'])
                operator.materialize()
                self.assertLessEqual(operator.matrix_storage_bytes, planned['matrix_bytes_upper_bound'])
                np.testing.assert_allclose(operator @ vectors, expected @ vectors, atol=2e-14, rtol=2e-14)

    def test_real_diagonal_proof_preserves_complex_factors_and_general_observables(self):
        document = load(EXAMPLES/'binary-cell.json')
        document['instance']['shape'] = [1, 1]
        document['local_spaces']['Q']['operators'].update({
            'X': {'matrix': [[1, 1], [1, 2]]}, 'I': {'matrix': [[1, 0], [0, 1]]}})
        document['local_spaces']['Q']['operators']['D'] = {'matrix': [
            [{'complex': [1, 1]}, 0], [0, {'complex': [2, -1]}]]}
        document['terms'] = [
            {'id': 'potential', 'domain': 'cells', 'coefficient': {'complex': [1, 2]},
             'operators': [['Q', 'D', 'a'], ['Q', 'D', 'b']], 'hc': True},
            {'id': 'kinetic', 'domain': 'cells', 'coefficient': 1,
             'operators': [['Q', 'X', 'a']]},
            {'id': 'origin', 'domain': 'cells', 'coefficient': 100,
             'operators': [['Q', 'I', 'a']]}]
        local = np.diag([1+1j, 2-1j]).astype(np.complex128)
        raw = (1+2j)*np.kron(local, local)
        expected = (raw+raw.conj().T).real+np.kron([[1., 1.], [1., 2.]], np.eye(2))+100*np.eye(4)
        vectors = np.random.default_rng(941).normal(size=(4, 3))+1j*np.random.default_rng(942).normal(size=(4, 3))
        operator = mf.compile_hamiltonian(document, memory_bytes=MEMORY, chunk_rows=3)
        self.assertEqual(operator.dtype, np.dtype('float64'))
        self.assertTrue(any(m is None for _, _, m in operator.generic_terms))
        np.testing.assert_allclose(operator @ vectors, expected @ vectors, atol=1e-13)
        centered, shift = operator.centered()
        self.assertEqual(centered.dtype, np.dtype('float64'))
        np.testing.assert_allclose(centered @ vectors+shift*vectors, expected @ vectors, atol=1e-13)
        rows = np.array([0, 2, 3], np.int64)
        restricted, _ = operator.sparse_matrix(rows, memory_bytes=MEMORY)
        np.testing.assert_array_equal(restricted.toarray(), expected[np.ix_(rows, rows)])
        complex_document = deepcopy(document)
        complex_document['local_spaces']['Q']['operators']['Y'] = {
            'matrix': [[0, {'complex': [0, -1]}], [{'complex': [0, 1]}, 0]]}
        complex_document['terms'].append({'id': 'complex_hopping', 'domain': 'cells',
            'coefficient': 1, 'operators': [['Q', 'Y', 'a']]})
        complex_operator = mf.compile_hamiltonian(complex_document, memory_bytes=MEMORY, chunk_rows=3)
        self.assertEqual(complex_operator.dtype, np.dtype('complex128'))
        complex_expected = expected+np.kron([[0, -1j], [1j, 0]], np.eye(2))
        np.testing.assert_allclose(complex_operator @ vectors, complex_expected @ vectors, atol=1e-13)
        document['terms'] = [document['terms'][0]]
        document['terms'][0].pop('hc')
        observable = mf.compile_operator(document, memory_bytes=MEMORY, chunk_rows=3)
        self.assertEqual(observable.dtype, np.dtype('complex128'))
        np.testing.assert_allclose(observable @ vectors, raw @ vectors, atol=1e-13)
        np.testing.assert_allclose(observable.H @ vectors, raw.conj().T @ vectors, atol=1e-13)
        matrix, _ = observable.sparse_matrix(memory_bytes=MEMORY)
        np.testing.assert_array_equal(matrix.toarray(), raw)
        with self.assertRaises(dense.PhysicalCheckFailed):
            mf.compile_hamiltonian(document, memory_bytes=MEMORY)

    def test_sparse_progress_observes_success_and_failure_without_changing_science(self):
        operator = mf.compile_hamiltonian(physical('binary-cell'), memory_bytes=MEMORY)
        events = []
        operator.observer = events.append
        matrix, _ = operator.sparse_matrix(memory_bytes=MEMORY)
        self.assertEqual(events[0]['phase'], 'sparse_assembly_start')
        self.assertEqual(events[-1]['phase'], 'sparse_hermiticity_return')
        events.clear()
        with patch.object(sparse, 'coo_array', side_effect=RuntimeError('assembly failure')):
            with self.assertRaisesRegex(RuntimeError, 'assembly failure'):
                operator.sparse_matrix(memory_bytes=MEMORY)
        self.assertEqual(events[-1]['phase'], 'sparse_assembly_failure')
        def failed_observer(event):
            raise OSError('observation failure')
        operator.observer = failed_observer
        repeated, _ = operator.sparse_matrix(memory_bytes=MEMORY)
        np.testing.assert_array_equal(repeated.data, matrix.data)
        np.testing.assert_array_equal(repeated.indices, matrix.indices)
        np.testing.assert_array_equal(repeated.indptr, matrix.indptr)

    def test_diagonal_grouping_preserves_finite_space_actions_without_global_diagonal(self):
        from autotqft.realization.conserved_sectors_test import model_for
        for family in ('spinless_fermion', 'spinful_fermion', 'hardcore_boson', 'boson',
                       'spin_half', 'spin_one', 'spin_three_half'):
            for complex_hopping in (False, True):
                with self.subTest(family=family, complex=complex_hopping):
                    document, _ = model_for(family, complex_hopping=complex_hopping)
                    operator = mf.compile_hamiltonian(document, memory_bytes=MEMORY, chunk_rows=7)
                    expected = np.asarray(operator.model.matrix(operator.model.full_basis()), np.complex128)
                    vectors = np.random.default_rng(941).normal(size=(len(expected), 5))
                    vectors = vectors+1j*np.random.default_rng(942).normal(size=vectors.shape)
                    np.testing.assert_allclose(operator @ vectors, expected @ vectors, atol=2e-14, rtol=2e-14)
                    if family in ('boson', 'spin_one', 'spin_three_half'):
                        self.assertGreater(len(operator.diagonal_terms), 1)
                    self.assertFalse(any(isinstance(v, np.ndarray) and v.shape == (len(expected),)
                                         for v in vars(operator).values()))
                    plan = operator.sparse_storage_estimate()
                    entries = 0
                    for coefficient, factors, _ in operator.terms:
                        matrices = dict(factors)
                        product = np.ones((1, 1), dtype=np.float64)
                        for axis, dimension in enumerate(operator.dimensions):
                            product = np.kron(product, matrices.get(axis, np.eye(dimension)))
                        entries += np.count_nonzero(coefficient*product)
                    self.assertEqual(plan['transition_entries_upper_bound'], entries)
                    # An arbitrary physical restriction can discard entries,
                    # and may select the densest rows. The bound covers both.
                    rows = np.arange(0, len(expected), 2, dtype=np.int64)
                    restricted, restricted_cost = operator.sparse_matrix(rows, memory_bytes=MEMORY)
                    restricted_plan = operator.sparse_storage_estimate(len(rows))
                    self.assertLessEqual(restricted.nnz, restricted_plan['transition_entries_upper_bound'])
                    self.assertLessEqual(restricted_cost['estimated_peak_bytes'], restricted_plan['estimated_peak_bytes'])
                    np.testing.assert_allclose(restricted.toarray(), expected[np.ix_(rows, rows)], atol=2e-14)
                    operator.materialize()
                    np.testing.assert_allclose(operator @ vectors, expected @ vectors, atol=2e-14, rtol=2e-14)
                    np.testing.assert_allclose(operator.diagonal(), expected.diagonal().real, atol=2e-14)
                    self.assertEqual(operator._sparse_matrix.dtype, np.complex128 if complex_hopping else np.float64)
                    self.assertLessEqual(operator.matrix_storage_bytes, plan['matrix_bytes_upper_bound'])
                    self.assertLessEqual(operator.assembly_cost['estimated_peak_bytes'], plan['estimated_peak_bytes'])
                    self.assertTrue(operator.statistics()['global_matrix_materialized'])
                    self.assertEqual((operator._sparse_matrix-operator._sparse_matrix.conj().T).nnz, 0)
                    with self.assertRaises(ValueError):
                        operator @ vectors.astype(np.complex64)

    def test_sparse_hermiticity_pairing_keeps_both_triangles_identical(self):
        from autotqft.realization import ed_local_controls
        document, independent, _ = ed_local_controls.make_model('qutrit_clock', 52001, 6)
        operator = mf.compile_hamiltonian(document, memory_bytes=MEMORY)
        raw, _ = mf.ProductOperator.sparse_matrix(operator, memory_bytes=MEMORY, raw=True)
        operator.materialize()
        matrix = operator._sparse_matrix
        self.assertEqual(matrix.dtype, np.dtype('float64'))
        self.assertEqual((matrix-matrix.conj().T).nnz, 0)
        np.testing.assert_allclose(matrix.toarray(), ((raw.toarray()+raw.toarray().conj().T)/2).real, atol=0, rtol=0)
        np.testing.assert_allclose(matrix.toarray(), independent, atol=3e-14, rtol=0)
        self.assertEqual(operator.assembly_cost['assembly_skew_frobenius'], float(sparse.linalg.norm(raw-raw.conj().T)))
        # Ordered non-Hermitian observables retain their complete action.
        model = interpret(physical('binary-cell'))
        raising = sp.ImmutableMatrix([[0, 1], [0, 0]])
        observable = mf.ProductOperator(model, {((0, raising),): sp.Integer(1)}, None,
            memory_bytes=MEMORY, chunk_rows=17, observer=None)
        value, _ = observable.sparse_matrix(memory_bytes=MEMORY)
        self.assertGreater(sparse.linalg.norm(value-value.conj().T), 1.)

    def test_coo_buffers_end_before_the_hermitian_check_phase(self):
        import weakref
        operator = mf.compile_hamiltonian(physical('edge-qubits'), memory_bytes=MEMORY)
        coo_buffers = []
        original_coo, original_check = sparse.coo_array, mf.check_numeric_hermiticity
        def record_coo(arg, **options):
            data, (rows, columns) = arg
            coo_buffers.extend(weakref.ref(value) for value in (data, rows, columns))
            return original_coo(arg, **options)
        def check_after_assembly(matrix, **options):
            self.assertEqual(len(coo_buffers), 3)
            self.assertTrue(all(ref() is None for ref in coo_buffers))
            return original_check(matrix, **options)
        # A Mock would itself retain the COO arguments and change this lifetime.
        with patch.object(sparse, 'coo_array', new=record_coo), \
             patch.object(mf, 'check_numeric_hermiticity', new=check_after_assembly):
            actual, cost = operator.sparse_matrix(memory_bytes=MEMORY)
        self.assertEqual((actual-actual.conj().T).nnz, 0)
        self.assertGreaterEqual(cost['estimated_peak_bytes'], actual.data.nbytes+actual.indices.nbytes+actual.indptr.nbytes)

    def test_sparse_selection_accounts_for_assembly_before_allocating(self):
        document = physical('binary-cell')
        document['instance']['shape'] = [4, 1]
        model = interpret(document)
        local = sp.ImmutableMatrix([[1, 2], [2, 3]])
        terms = {tuple((i, local) for i in range(8)): sp.Integer(1)}
        operator = mf.Hamiltonian(model, terms, {'status': 'exact'},
            memory_bytes=MEMORY, chunk_rows=17, observer=None)
        options = dict(representation='auto', initial_count=2, max_count=4, solver='default',
            max_iterations=40, chunk_rows=17, tolerance=1e-8)
        plan = low.representation_plan(operator, memory_bytes=MEMORY, **options)
        self.assertEqual(plan['selected'], 'sparse')
        budget = plan['sparse_assembly']['estimated_peak_bytes']-1
        self.assertLess(plan['native_workspace_upper_estimate'], budget)
        smaller = low.representation_plan(operator, memory_bytes=budget, **options)
        self.assertEqual(smaller['selected'], 'matrix_free')
        self.assertFalse(hasattr(operator, '_sparse_matrix'))
        matrix, _ = operator.sparse_matrix(memory_bytes=1)
        np.testing.assert_allclose(matrix.toarray(), operator @ np.eye(operator.shape[0]), atol=1e-13)

    def test_conjugate_rational_phase_collisions_are_exactly_real_hermitian(self):
        from autotqft.lattice.operators import standard_local_space
        document = load(EXAMPLES/'binary-cell.json')
        document['instance']['shape'] = [1, 1]
        document['local_spaces']['Q'] = standard_local_space('hardcore_boson')
        for denominator in [5, 7, 8]:
            document['terms'] = [{'id': 't'+str(i), 'domain': 'cells',
                'coefficient': {'phase_pi': {'rational': [2, denominator]}},
                'operators': [['Q', 'ad', a], ['Q', 'a', b]], 'hc': True}
                for i, (a, b) in enumerate([('a', 'b'), ('b', 'a')])]
            operator = mf.compile_hamiltonian(document, memory_bytes=MEMORY)
            self.assertEqual(operator.dtype, np.dtype('float64'))
            expected = np.zeros((4, 4), np.float64)
            expected[1, 2] = expected[2, 1] = 2*np.cos(2*np.pi/denominator)
            np.testing.assert_allclose(operator @ np.eye(4), expected, atol=1e-15)
            self.assertEqual(operator.hermiticity['status'], 'exact')

    def test_exact_centering_removes_large_local_scalar_before_contraction(self):
        model = interpret(physical('binary-cell'))
        origin = sp.Integer(2)**40
        identity = sp.eye(2)
        z, x = sp.diag(1, -1), sp.ImmutableMatrix([[0, 1], [1, 0]])
        terms = {((0, sp.ImmutableMatrix(origin*identity+z)),
                  (1, sp.ImmutableMatrix(identity+x/origin))): sp.Integer(1)}
        operator = mf.Hamiltonian(model, terms, {'status': 'exact', 'method': 'explicit_Hermitian_factors'},
            memory_bytes=MEMORY, chunk_rows=17, observer=None)
        centered, shift = operator.centered()
        self.assertEqual(shift, float(origin))
        small = np.kron(np.array(z, dtype=float), np.eye(2)) + np.kron(np.eye(2), np.array(x, dtype=float))
        small += np.kron(np.array(z, dtype=float), np.array(x, dtype=float))/float(origin)
        expected = np.kron(small, np.eye(model.dimension//4))
        np.testing.assert_allclose(centered @ np.eye(model.dimension), expected, atol=1e-15, rtol=0)
        self.assertIs(operator.centered()[0], centered)
        self.assertEqual(centered.dtype, np.dtype('float64'))
        operator.materialize()
        centered, _ = operator.centered()
        self.assertTrue(centered.statistics()['global_matrix_materialized'])
        np.testing.assert_allclose(centered @ np.eye(model.dimension), expected, atol=1e-15, rtol=0)

    def test_row_layout_and_parallel_chunks_preserve_real_complex_and_local_actions(self):
        from autotqft.realization.ed_local_controls import make_model
        cases=[physical('binary-cell'),physical('square-fermion'),physical('edge-qubits')]
        cases += [make_model(family, 2302, sites)[0] for family, sites in
                  (('qutrit_clock', 4), ('mixed_qudit', 5),
                   ('fermion_pairing', 6), ('spin_one', 4))]
        for document in cases:
            expected=dense.solve(document,max_dimension=256,tolerance=1e-8)
            with patch.dict(os.environ,{'AUTOTQFT_EXECUTION_THREADS':'4'}):
                op=mf.compile_hamiltonian(document,memory_bytes=MEMORY,chunk_rows=17)
            rng=np.random.default_rng(2302)
            for complex_input in (False,True):
                x=rng.standard_normal((op.shape[0],5),dtype=np.float64)
                if complex_input: x=x+1j*rng.standard_normal(x.shape,dtype=np.float64)
                for layout in ('C','F'):
                    value=np.array(x,order=layout);value.setflags(write=False)
                    with patch.object(mf,'ROW_TASK_BYTES',2**60):
                        serial=op.matmat(value)
                    with patch.object(mf,'ROW_TASK_BYTES',1):
                        parallel=op.matmat(value)
                    self.assertTrue(np.array_equal(parallel,serial))
                    self.assertEqual(parallel.dtype,np.result_type(op.dtype,x.dtype))
                    np.testing.assert_allclose(parallel,expected.matrix@x,rtol=1e-13,atol=1e-13)
                    self.assertTrue(np.array_equal(value,x))
                    self.assertFalse(np.shares_memory(value,parallel))
            self.assertEqual(op.statistics()['maximum_action_workers'],4)

    def test_row_workers_follow_grants_and_work_size_without_a_dimension_veto(self):
        events=[]
        with patch.dict(os.environ,{'AUTOTQFT_EXECUTION_THREADS':'2','OMP_NUM_THREADS':'8'}):
            op=mf.compile_hamiltonian(physical('binary-cell'),memory_bytes=MEMORY,observer=events.append)
        self.assertEqual(op.thread_budget,2)
        # The same finite dimension can have a small or substantial RHS block.
        op.matmat(np.ones((op.shape[0],1),dtype=np.float64))
        self.assertEqual(op.maximum_action_workers,1)
        columns=(2*mf.ROW_TASK_BYTES)//(op.shape[0]*8)+1
        result=op.matmat(np.ones((op.shape[0],columns),dtype=np.float64))
        self.assertEqual(op.maximum_action_workers,2)
        self.assertEqual(result.shape,(op.shape[0],columns))
        returned=[e for e in events if e['phase']=='matrix_free_action_return']
        self.assertEqual([e['action_threads'] for e in returned],[1,2])
        self.assertEqual([e['columns'] for e in returned],[1,columns])
        for raw in ('0','-1','1.5','nan'):
            with patch.dict(os.environ,{'AUTOTQFT_EXECUTION_THREADS':raw}),self.assertRaises(ValueError):
                mf.compile_hamiltonian(physical('binary-cell'),memory_bytes=MEMORY)
        with patch.dict(os.environ,{},clear=True),patch.object(mf.os,'sched_getaffinity',return_value=set(range(6)),create=True):
            self.assertEqual(mf.execution_threads(),6)

    def test_row_failure_waits_for_writers_and_observation_loss_does_not_change_values(self):
        with patch.dict(os.environ,{'AUTOTQFT_EXECUTION_THREADS':'4'}):
            op=mf.compile_hamiltonian(physical('binary-cell'),memory_bytes=MEMORY)
        x=np.ones((op.shape[0],3),dtype=np.float64)
        native=op._row_partition
        barrier=threading.Barrier(4,timeout=5)
        finished=[]
        def fail_one(vectors,result,ordinal,chunk,workers):
            barrier.wait()
            if ordinal==0: raise RuntimeError('injected row failure')
            count=native(vectors,result,ordinal,chunk,workers)
            finished.append(ordinal)
            return count
        with patch.object(mf,'ROW_TASK_BYTES',1),patch.object(op,'_row_partition',side_effect=fail_one),self.assertRaisesRegex(RuntimeError,'injected row failure'):
            op.matmat(x)
        self.assertEqual(set(finished),{1,2,3})
        expected=op.matmat(x)
        op.observer=lambda event: (_ for _ in ()).throw(OSError('injected observer loss'))
        with patch.object(mf,'ROW_TASK_BYTES',1):
            self.assertTrue(np.array_equal(op.matmat(x),expected))

    def test_completed_parallel_action_does_not_keep_the_operator_alive(self):
        with patch.dict(os.environ,{'AUTOTQFT_EXECUTION_THREADS':'2'}):
            op=mf.compile_hamiltonian(physical('binary-cell'),memory_bytes=MEMORY)
        with patch.object(mf,'ROW_TASK_BYTES',1):
            op.matmat(np.ones((op.shape[0],3),dtype=np.float64))
        reference=weakref.ref(op)
        del op
        gc.collect()
        self.assertIsNone(reference())

    def test_general_column_failure_waits_for_writers_and_preserves_the_next_action(self):
        from autotqft.realization.ed_local_controls import make_model
        with patch.dict(os.environ, {'AUTOTQFT_EXECUTION_THREADS': '4'}):
            op = mf.compile_hamiltonian(make_model('spin_one', 2302, 4)[0], memory_bytes=MEMORY)
        self.assertTrue(any(m is None for _, _, m in op.generic_terms))
        x = np.random.default_rng(73).normal(size=(op.shape[0], 4))
        expected = op @ x
        native, finished = op._column_partition, []
        barrier = threading.Barrier(4, timeout=5)

        def fail_one(vectors, output, first, stop, chunk):
            barrier.wait()
            if first == 0:
                raise RuntimeError('injected column failure')
            native(vectors, output, first, stop, chunk)
            finished.append(first)

        with patch.object(mf, 'ROW_TASK_BYTES', 1), patch.object(op, '_column_partition', side_effect=fail_one):
            with self.assertRaisesRegex(RuntimeError, 'injected column failure'):
                op @ x
        self.assertEqual(set(finished), {1, 2, 3})
        op.observer = lambda event: (_ for _ in ()).throw(OSError('injected observer loss'))
        with patch.object(mf, 'ROW_TASK_BYTES', 1):
            self.assertTrue(np.array_equal(op @ x, expected))
        reference = weakref.ref(op)
        del native, op
        gc.collect()
        self.assertIsNone(reference())

    def test_exact_real_products_preserve_complex_vectors_and_odd_y_stays_complex(self):
        document = load(EXAMPLES / "binary-cell.json")
        document["local_spaces"]["Q"]["operators"]["Y"] = {
            "matrix": [[0, {"complex": [0, -1]}], [{"complex": [0, 1]}, 0]]}
        document["terms"].append({"id": "yy", "domain": "cells", "coefficient": 1,
            "operators": [["Q", "Y", "a"], ["Q", "Y", "b"]]})
        rng = np.random.default_rng(81)
        real = rng.normal(size=(16, 3))
        complex_block = real + 1j*rng.normal(size=real.shape)
        for odd_y in (False, True):
            if odd_y:
                document["terms"].append({"id": "y", "domain": "cells",
                    "coefficient": {"rational": [1, 10**9]}, "operators": [["Q", "Y", "a"]]})
            operator = mf.compile_hamiltonian(document, memory_bytes=MEMORY, chunk_rows=3)
            reference = dense.solve(document, max_dimension=16, tolerance=1e-8)
            self.assertEqual(operator.dtype, np.dtype(np.complex128 if odd_y else np.float64))
            self.assertEqual((operator @ real).dtype, operator.dtype)
            for block in (real, complex_block):
                np.testing.assert_allclose(operator @ block, reference.matrix @ block, atol=1e-13)
            self.assertEqual((operator @ complex_block).dtype, np.dtype(np.complex128))

    def test_complete_action_and_block_action_match_reference(self):
        for name in ("binary-cell", "square-fermion", "edge-qubits"):
            with self.subTest(model=name):
                document = physical(name)
                original = deepcopy(document)
                full = dense.solve(document, max_dimension=256, tolerance=1e-8)
                with patch.object(InterpretedModel, "column", side_effect=AssertionError("global columns forbidden")), \
                     patch.object(InterpretedModel, "full_basis", side_effect=AssertionError("basis enumeration forbidden")):
                    op = mf.compile_hamiltonian(document, memory_bytes=MEMORY, chunk_rows=17)
                    np.testing.assert_allclose(op @ np.eye(op.shape[0]), full.matrix, atol=1e-14)
                    np.testing.assert_allclose(op.diagonal(), np.diag(full.matrix).real, atol=1e-14)
                    rng = np.random.default_rng(84)
                    block = rng.normal(size=(op.shape[0], 3)) + 1j * rng.normal(size=(op.shape[0], 3))
                    np.testing.assert_allclose(op @ block, full.matrix @ block, atol=1e-13)
                    np.testing.assert_allclose(op @ block[:, 1], full.matrix @ block[:, 1], atol=1e-13)
                    np.testing.assert_allclose(op.H @ block, full.matrix.conj().T @ block, atol=1e-13)
                self.assertEqual(document, original)
                self.assertFalse(op.statistics()["global_matrix_materialized"])

    def test_complex_fermion_winding_matches_independent_source(self):
        document = load(EXAMPLES / "square-fermion.json")
        document["boundary"] = {"F": [{"unitary": [[1, 0], [0, {"complex": [0, 1]}]]},
                                      {"unitary": [[1, 0], [0, 1]]}]}
        op = mf.compile_hamiltonian(document, memory_bytes=MEMORY, chunk_rows=11)
        basis = list(op.model.full_basis())
        index = {ket: j for j, ket in enumerate(basis)}
        expected = np.zeros(op.shape, complex)
        for j, ket in enumerate(basis):
            for bra, value in lattice_controls.square_source(ket, twist=True).items():
                expected[index[bra], j] = complex(value)
        np.testing.assert_allclose(op @ np.eye(64), expected, atol=1e-14)
        np.testing.assert_allclose(op.diagonal(), np.diag(expected).real, atol=1e-14)

    def test_mixed_dimensions_pairing_and_general_local_kernel(self):
        document = lattice_controls.Composition().mixed_model()
        document["format"] = "lattice-model@v2"
        c, n, p = np.array([[0, 1], [0, 0]]), np.diag([0, 1]), np.diag([1, -1])
        x = np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]])
        pair = (1 + 2j) * np.kron(np.kron(c.T @ p, np.eye(3)), c.T)
        expected = pair + pair.conj().T + 3 * np.kron(np.kron(n, x), n)
        for reversed_order in (False, True):
            if reversed_order:
                document["reference_order"] = {"axes": [0], "basis": ["right", "middle", "left"]}
                permutation = np.zeros((12, 12))
                for left in range(2):
                    for middle in range(3):
                        for right in range(2):
                            permutation[right * 6 + middle * 2 + left, left * 6 + middle * 2 + right] = (-1)**(left * right)
                expected = permutation @ expected @ permutation.T
            op = mf.compile_hamiltonian(document, memory_bytes=MEMORY, chunk_rows=5)
            self.assertLess(op.statistics()["monomial_terms"], op.statistics()["tensor_terms"])
            np.testing.assert_allclose(op @ np.eye(12), expected, atol=1e-14)

    def test_mixed_parity_repeated_factor_and_generated_adjoint(self):
        document = lattice_controls.Composition().mixed_model()
        document["format"] = "lattice-model@v2"
        document["local_spaces"]["F"]["operators"]["mixed"] = {"expression": {"sum": [{"operator": "c"}, {"operator": "n"}]}}
        document["terms"] = [
            {"id": "mixed", "domain": "d", "coefficient": {"complex": [2, 1]},
             "operators": [["F", "mixed", "r"], ["F", "mixed", "l"]], "hc": True},
            {"id": "same", "domain": "d", "coefficient": 3,
             "operators": [["F", "c", "l"], ["F", "c_dag", "l"]]}]
        c, n, p = np.array([[0, 1], [0, 0]]), np.diag([0, 1]), np.diag([1, -1])
        left = np.kron(np.kron(c + n, np.eye(3)), np.eye(2))
        right = np.kron(np.kron(p, np.eye(3)), c) + np.kron(np.eye(6), n)
        term = (2 + 1j) * right @ left
        expected = term + term.conj().T + 3 * np.kron(c @ c.T, np.eye(6))
        op = mf.compile_hamiltonian(document, memory_bytes=MEMORY)
        np.testing.assert_allclose(op @ np.eye(12), expected, atol=1e-14)

    def test_hermiticity_includes_dependent_terms_and_nonhermitian_refusal(self):
        doc = load(EXAMPLES / "binary-cell.json")
        operators = doc["local_spaces"]["Q"]["operators"]
        operators.update(A={"matrix": [[0, 1], [0, 0]]}, B={"matrix": [[1, 1], [0, 0]]},
                         P={"matrix": [[1, 0], [0, 0]]})
        doc["terms"] = [{"id": op, "domain": "cells", "coefficient": {"complex": [0, sign]},
                         "operators": [["Q", op, "a"]]} for op, sign in (("A", 1), ("P", 1), ("B", -1))]
        op = mf.compile_hamiltonian(doc, memory_bytes=MEMORY)
        self.assertEqual(op.hermiticity["method"], "normalized_local_product_gram_identity")
        np.testing.assert_allclose(op @ np.eye(16), 0, atol=0)
        doc["terms"] = doc["terms"][:1]
        events = []
        with self.assertRaises(dense.PhysicalCheckFailed):
            mf.compile_hamiltonian(doc, memory_bytes=MEMORY, observer=events.append)
        self.assertEqual(events[-1]["phase"], "operator_compile_failure")

    def test_local_gram_norm_matches_exact_full_product_matrix(self):
        import math
        import sympy as sp
        dimensions = [2, 3, 2]
        x = sp.ImmutableMatrix([[0, 1], [1, 0]])
        raising = sp.ImmutableMatrix([[0, 1], [0, 0]])
        diagonal = sp.ImmutableMatrix.diag(1, 2, -1)
        terms = {(): sp.Rational(1, 3), ((0, x), (2, raising)): sp.I/5,
                 ((1, diagonal),): sp.Rational(-2, 7), ((2, raising.H),): 1-sp.I}
        full = sp.zeros(math.prod(dimensions))
        for support, coefficient in terms.items():
            factors = dict(support)
            full += coefficient*sp.kronecker_product(*(factors.get(i, sp.eye(d)) for i, d in enumerate(dimensions)))
        expected = sp.simplify(sp.trace(full.H*full)/math.prod(dimensions))
        actual = mf._product_norm_squared(terms, dimensions, MEMORY, None, 'test')
        self.assertEqual(actual, expected)
        norm, zero = mf._product_gram(terms, dimensions, MEMORY, None, 'test', zero_only=True)
        self.assertIs(zero, False)
        self.assertIsNone(norm)  # A nonzero contraction is not the full norm.
        a = sp.ImmutableMatrix([[1, sp.I], [0, 2]])
        b = sp.ImmutableMatrix([[0, 2], [1-sp.I, -1]])
        coefficient = 2+sp.I
        dependent = {((0, a),): coefficient, ((0, b),): coefficient,
                     ((0, a+b),): -coefficient}
        norm, zero = mf._product_gram(dependent, [2], MEMORY, None, 'test', zero_only=True)
        self.assertIs(zero, True)
        self.assertEqual(norm, 0)

    def test_zero_identity_and_open_boundary_keep_complete_action(self):
        for name in ("binary-cell", "edge-qubits"):
            for kind in ("zero", "identity", "open"):
                doc = physical(name)
                if kind == "zero":
                    doc["terms"] = []
                elif kind == "identity":
                    doc["terms"] = [{**doc["terms"][0], "operators": [], "coefficient": 3}]
                else:
                    doc["instance"]["periodic"] = [False, False]
                ref = dense.assemble(doc, max_dimension=256)[1]
                op = mf.compile_hamiltonian(doc, memory_bytes=MEMORY, chunk_rows=19)
                np.testing.assert_allclose(op @ np.eye(len(ref)), ref, atol=1e-14)

    def test_incremental_compiler_storage_matches_full_counts_through_cancellation(self):
        from dataclasses import replace
        original = mf._compile_estimate
        counts = []
        def checked(terms, working, memory_bytes, memory_peak=None, *, elements=None, cache_reserve=None):
            reference = sum(m.rows*m.cols for key in terms for _, m in key)
            self.assertEqual(elements, reference)
            counts.append(reference)
            return original(terms, working, memory_bytes, memory_peak, elements=elements, cache_reserve=cache_reserve)
        for name in ('binary-cell', 'square-fermion', 'edge-qubits'):
            model = interpret(physical(name))
            model = replace(model, terms=model.terms+tuple(
                replace(term, coefficient=-term.coefficient) for term in model.terms))
            with patch.object(mf, '_compile_estimate', checked):
                self.assertEqual(mf._compile(model, MEMORY, None), {})
            self.assertEqual(counts[-1], 0)
        self.assertGreater(max(counts), 0)

    def test_matrix_free_solve_never_assembles_or_calls_dense_guard(self):
        for name in ("binary-cell", "square-fermion", "edge-qubits"):
            doc = physical(name)
            reference = dense.solve(doc, max_dimension=256, tolerance=1e-8)
            result = solve_isolated(doc, forbid_assembly=True, **OPTIONS)
            self.assertIn(result.window["status"], {"empirically_stable", "partially_stable"})
            self.assertTrue(result.window["diagnostic_candidates"])
            self.assertEqual(result.quality["coverage"], "unresolved")
            self.assertIsNone(result.quality["ordered_energy_error_estimate"])
            np.testing.assert_allclose(result.energies, reference.energies[:len(result.energies)], atol=1e-8)
            for q in result.window["diagnostic_candidates"]:
                a, b = result.states[:, :q], reference.states[:, :q]
                np.testing.assert_allclose(a @ a.conj().T, b @ b.conj().T, atol=1e-8)
            json.dumps(result.summary(), allow_nan=False)

    def test_degeneracy_grows_window_and_observations_require_explicit_empirical_scope(self):
        result = low.solve_iterative(physical("edge-qubits"), **OPTIONS)
        requests = [a["requested_count"] for a in result.attempts]
        self.assertEqual(requests[:6], [2, 2, 4, 4, 8, 8])
        self.assertEqual(requests, sorted(requests))
        self.assertLessEqual(max(requests), OPTIONS["max_count"])
        self.assertEqual(result.window["diagnostic_candidates"], [4])
        self.assertEqual(low.observe(result, max_probe_elements=10**6)["status"], "no_qualified_probe_prefix")
        report = low.observe(result, max_probe_elements=10**6, allow_empirical=True)
        self.assertEqual(report["prefix_basis"], "empirical_block_stability_only")
        self.assertEqual(report["local"]["status"], "computed")
        self.assertIsNone(report["entanglement"]["gamma"])
        json.dumps(report, allow_nan=False)

    def test_rotated_degenerate_frame_agrees_but_missing_partner_does_not(self):
        e, v = np.array([0., 0., 0., 1.]), np.eye(5, dtype=complex)[:, :4]
        changed = v.copy()
        changed[:, :3] = v[:, :3] @ np.linalg.qr(np.random.default_rng(3).normal(size=(3, 3)))[0]
        report = low.compare_frames(e, v, e, changed, [3], tolerance=1e-8, subspace_tolerance=1e-5)
        self.assertTrue(report["prefixes"][0]["passed"])
        changed[:, 2] = np.eye(5)[:, 4]
        report = low.compare_frames(e, v, e, changed, [3], tolerance=1e-8, subspace_tolerance=1e-5)
        self.assertTrue(report["spectrum_agrees"])
        self.assertFalse(report["prefixes"][0]["passed"])

    def test_consistently_missing_state_can_pass_stability_but_never_index_coverage(self):
        doc = physical("edge-qubits")
        ref = dense.solve(doc, max_dimension=256, tolerance=1e-8)
        def missing(operator, initial, count, **kwargs):
            # Every independent start misses one exact ground state, so this
            # adversary passes empirical comparisons while giving q=3.
            indices = [0, 1, 2, *range(4, initial.shape[1] + 1)]
            return native_frame(ref.energies[indices], ref.states[:, indices], count)
        with patch.object(low.slepc_solver, "solve", side_effect=missing):
            result = low.solve_iterative(doc, **{**OPTIONS, "initial_count": 4, "max_count": 8})
        self.assertEqual(result.window["status"], "unresolved")
        self.assertEqual(result.window["diagnostic_candidates"], [])
        self.assertEqual(result.window["search_assessment"]["reason"], "complement_search_unresolved")
        self.assertEqual(result.quality["coverage"], "unresolved")
        self.assertEqual(low.prefixes(result.summary(), ratio_limit=.1)["prefixes"], [])
        self.assertEqual(low.observe(result, max_probe_elements=10**6)["status"], "no_qualified_probe_prefix")

    def test_prefix_comparison_separates_internal_rotations_and_remote_excitations(self):
        e = np.array([0., 1e-6, 2e-6, 3e-6, 1., 1.1, 2., 3.])
        v = np.eye(10, dtype=complex)[:, :8]
        other_e, other_v = e.copy(), v.copy()
        other_e[-1] += 1
        theta = 1e-3
        other_v[:, :2] = v[:, :2] @ np.array([[np.cos(theta), -np.sin(theta)],
                                             [np.sin(theta), np.cos(theta)]])
        report = low.compare_frames(e, v, other_e, other_v, [1, 4],
                                    tolerance=1e-8, subspace_tolerance=1e-5)
        self.assertFalse(report["spectrum_agrees"])
        self.assertFalse(report["prefixes"][0]["passed"])
        self.assertTrue(report["prefixes"][1]["passed"])
        self.assertTrue(report["prefixes"][1]["exterior_spectrum_agrees"])
        other_e[4] += .1
        report = low.compare_frames(e, v, other_e, other_v, [4],
                                    tolerance=1e-8, subspace_tolerance=1e-5)
        self.assertTrue(report["prefixes"][0]["passed"])
        self.assertFalse(report["prefixes"][0]["exterior_spectrum_agrees"])

    def test_residual_margin_uses_only_the_prefix_and_its_boundary(self):
        e = [0., .001, .002, .003, 1., 2., 3.]
        quality = {"residuals": [1e-10] * 6 + [.5]}
        legacy = low.observed_prefixes(e, quality, 0, .1)
        local = low.observed_prefixes(e, quality, 0, .1, residual_scope="prefix_and_first_exterior")
        self.assertFalse(legacy[3]["diagnostic_candidate"])
        self.assertTrue(local[3]["diagnostic_candidate"])
        quality["residuals"][4] = .5
        self.assertFalse(low.observed_prefixes(e, quality, 0, .1,
                                              residual_scope="prefix_and_first_exterior")[3]["diagnostic_candidate"])

    def test_failed_expansion_checks_retained_boundary_without_accepting_failed_states(self):
        result, reference = checked_boundary_result()
        self.assertEqual(len(result.energies), 4)
        self.assertEqual(result.window["status"], "unresolved")
        np.testing.assert_array_equal(result.states, reference.states[:, :4])
        boundary = result.quality["stability"]["observed_prefixes"][3]["evidence"]
        self.assertEqual(boundary["subspace_status"], "empirically_stable")
        self.assertEqual(boundary["exterior_status"], "missing_exterior_level")
        self.assertEqual(boundary["lowest_index_coverage"], "unresolved")
        self.assertFalse(boundary["empirical_candidate"])
        failed = [a for a in result.attempts if a["status"] == "failed_returned_pair_checks"]
        self.assertEqual([a["requested_count"] for a in failed], [8, 8, 12, 12])
        self.assertTrue(all(a["retained_prefix_comparison"]["prefixes"][3]["passed"] for a in failed))
        self.assertFalse(low.empirical_prefixes(result.summary(), ratio_limit=.1)[3]["empirical_eligible"])

    def test_stable_four_state_candidate_survives_unstable_internal_singleton(self):
        doc = load(EXAMPLES / "edge-qubits.json")
        doc["instance"]["parameters"].update(hx={"rational": [1, 100]}, hz={"rational": [7, 1000]})
        reference = dense.solve(doc, max_dimension=256, tolerance=1e-8)
        calls = []
        def rotated_prefix(operator, initial, count, **kwargs):
            k = initial.shape[1]
            v = reference.states[:, :k].copy()
            if kwargs['seed'] % 2:
                theta = 2e-5
                v[:, :2] = v[:, :2] @ np.array([[np.cos(theta), -np.sin(theta)],
                                               [np.sin(theta), np.cos(theta)]])
            calls.append(k)
            return native_frame(reference.energies[:k].copy(), v, count)
        with patch.object(low.slepc_solver, "solve", side_effect=rotated_prefix):
            result = low.solve_iterative(doc, **{**OPTIONS, "initial_count": 4, "max_count": 8})
        self.assertEqual(result.window["status"], "partially_stable")
        self.assertIn(4, result.window["diagnostic_candidates"])
        self.assertNotIn(1, result.window["diagnostic_candidates"])
        rows = low.empirical_prefixes(result.summary(), ratio_limit=.1)
        self.assertFalse(rows[0]["empirical_eligible"])
        self.assertTrue(rows[3]["empirical_eligible"])
        self.assertEqual(low.observe(result, max_probe_elements=10**6)["status"], "no_qualified_probe_prefix")
        report = low.observe(result, max_probe_elements=10**6, allow_empirical=True)
        self.assertIn(4, report["candidate_q"])
        self.assertNotIn(1, report["candidate_q"])
        self.assertEqual(report["coverage"], "unresolved")

    def test_nonconvergence_and_native_failure_remain_unresolved(self):
        result = solve_isolated(physical("square-fermion"), **{**OPTIONS, "max_iterations": 1})
        self.assertEqual(result.window["status"], "unresolved")
        self.assertTrue(any(a['native']['status'] != 'returned' for a in result.attempts))
        events = []
        with patch.object(low.slepc_solver, "solve", side_effect=failed_native):
            result = low.solve_iterative(physical("edge-qubits"), **OPTIONS, observer=events.append)
        self.assertEqual(result.states.shape, (256, 0))
        self.assertIn("eigensolve_quality_failure", [e["phase"] for e in events])
        json.dumps(result.summary(), allow_nan=False)

    def test_failed_small_block_expands_without_accepting_failed_states(self):
        original = low.slepc_solver.solve
        calls = []
        def fail_small(operator, initial, count, **kwargs):
            calls.append(initial.shape[1])
            if initial.shape[1] == 2:
                return failed_native(operator, initial, count)
            return original(operator, initial, count, **kwargs)
        with patch.object(low.slepc_solver, "solve", side_effect=fail_small):
            result = low.solve_iterative(physical("edge-qubits"), **OPTIONS)
        self.assertEqual(calls, [2, 2, 4, 4, 8, 8])
        self.assertEqual(result.window["status"], "empirically_stable")
        self.assertEqual(result.attempts[0]["status"], "failed_returned_pair_checks")
        self.assertEqual(result.attempts[1]["next_count"], 4)
        self.assertEqual(result.quality["coverage"], "unresolved")
        self.assertEqual(result.window["diagnostic_candidates"], [4])

    def test_independent_failure_keeps_the_current_checked_frame(self):
        original, calls = low.slepc_solver.solve, []
        def second_fails(operator, initial, count, **kwargs):
            calls.append(initial.shape[1])
            if kwargs["seed"] == 1:
                return failed_native(operator, initial, count)
            return original(operator, initial, count, **kwargs)
        with patch.object(low.slepc_solver, "solve", side_effect=second_fails):
            result = low.solve_iterative(physical("edge-qubits"),
                **{**OPTIONS, "initial_count": 4, "max_count": 4})
        self.assertEqual(result.states.shape, (256, 4))
        self.assertEqual(result.quality["status"], "passed_returned_pair_checks")
        self.assertEqual(result.window["reason"], "independent_start_quality_failed")
        self.assertEqual(result.window["diagnostic_candidates"], [])

    def test_failed_attempt_survives_refused_growth(self):
        original = low.iterative_storage_estimate
        def refuse_growth(model, count, **kwargs):
            estimate = original(model, count, **kwargs)
            if count > 2:
                estimate["estimated_peak_bytes"] = MEMORY + 1
            return estimate
        with patch.object(low.slepc_solver, "solve", side_effect=failed_native), \
             patch.object(low, "iterative_storage_estimate", side_effect=refuse_growth):
            result = low.solve_iterative(physical("edge-qubits"), **OPTIONS)
        self.assertEqual(result.states.shape, (256, 0))
        self.assertEqual(result.quality["status"], "failed_returned_pair_checks")
        self.assertEqual(result.window["reason"], "native_requested_count_incomplete")
        self.assertTrue(all(row["status"] == "failed_returned_pair_checks" for row in result.attempts))
        self.assertGreater(result.attempts[-1]["requested_count"], 2)
        json.dumps(result.summary(), allow_nan=False)

    def test_requested_minimum_window_exposes_competing_perturbed_manifold(self):
        doc = load(EXAMPLES / "edge-qubits.json")
        doc["instance"]["parameters"].update(hx={"rational": [1,5]}, hz={"rational": [13,100]})
        reference = dense.solve(doc, max_dimension=256, tolerance=1e-8)
        def complete_prefix(operator, initial, count, **kwargs):
            k = initial.shape[1]
            return native_frame(reference.energies[:k], reference.states[:, :k], count)
        with patch.object(low.slepc_solver, "solve", side_effect=complete_prefix):
            early = low.solve_iterative(doc, **OPTIONS)
            surveyed = low.solve_iterative(doc, **OPTIONS, minimum_count=8)
        self.assertEqual(early.window["diagnostic_candidates"], [1, 2])
        self.assertEqual(len(early.energies), 4)
        self.assertIn(1, surveyed.window["diagnostic_candidates"])
        self.assertIn(4, surveyed.window["diagnostic_candidates"])
        self.assertEqual(surveyed.window["minimum_count"], 8)
        self.assertEqual(surveyed.quality["coverage"], "unresolved")
        for minimum in (True, 1, 13):
            with self.assertRaises(ValueError):
                low.solve_iterative(doc, **OPTIONS, minimum_count=minimum)

    def test_nonfinite_native_output_is_retained_as_failed_strict_json(self):
        def nonfinite(operator, initial, count, **kwargs):
            return native_frame(np.full(count, np.nan), initial, count)
        with patch.object(low.slepc_solver, "solve", side_effect=nonfinite):
            result = low.solve_iterative(physical("edge-qubits"), **OPTIONS)
        self.assertEqual(result.window["status"], "unresolved")
        self.assertEqual(result.attempts[0]["returned_energy_diagnostic"]["real"], [None, None])
        json.dumps(result.summary(), allow_nan=False)

    def test_growth_estimate_changes_preserve_requested_native_states(self):
        reference = low.solve_iterative(physical("edge-qubits"), **OPTIONS)
        original = low.iterative_storage_estimate
        def revised(model, count, **kwargs):
            estimate = original(model, count, **kwargs)
            if count > 2:
                estimate["estimated_peak_bytes"] = MEMORY + 1
            return estimate
        with patch.object(low, "iterative_storage_estimate", side_effect=revised):
            result = low.solve_iterative(physical("edge-qubits"), **OPTIONS)
        np.testing.assert_allclose(result.energies, reference.energies, atol=1e-10)
        self.assertEqual(result.states.shape, reference.states.shape)
        self.assertEqual(result.window, reference.window)
        self.assertTrue(all(a['status'] != 'resource_refused' for a in result.attempts))

    def test_window_limit_single_block_and_preallocation_refusals(self):
        self.assertGreater(len(low.solve_iterative(physical("edge-qubits"), **{**OPTIONS, "memory_bytes": 1}).energies), 0)
        result = low.solve_iterative(physical("edge-qubits"), **{**OPTIONS, "max_count": 4})
        self.assertEqual(result.window["status"], "unresolved")
        result = solve_isolated(physical("square-fermion"), **{**OPTIONS, "initial_count": 4, "max_count": 4})
        self.assertIsNone(result.quality["stability"]["expanded_block_comparison"])
        self.assertEqual(result.window["status"], "unresolved")
        with patch.object(low.slepc_solver, "solve", side_effect=AssertionError("must refuse before native allocation")):
            with self.assertRaises(dense.ReferenceUnavailable):
                low.solve_iterative(physical("ordinary-boson"), **OPTIONS)
            with self.assertRaises(dense.ReferenceUnavailable):
                low.solve_iterative(physical("binary-cell"), **{**OPTIONS, "initial_count": 16, "max_count": 16})
            with self.assertRaises(ValueError):
                low.solve_iterative(physical("binary-cell"), **{**OPTIONS, "max_count": 17})

    def test_observer_failure_preserves_scientific_output(self):
        def failed(event):
            raise RuntimeError("controlled observer failure")
        a = low.solve_iterative(physical("edge-qubits"), **OPTIONS)
        b = low.solve_iterative(physical("edge-qubits"), **OPTIONS, observer=failed)
        np.testing.assert_array_equal(a.energies, b.energies)
        np.testing.assert_array_equal(a.states, b.states)
        self.assertEqual(a.quality, b.quality)
        self.assertEqual(a.window, b.window)


    def test_requested_blocks_match_complete_real_and_complex_references(self):
        for name in ("edge-qubits", "square-fermion"):
            doc = physical(name)
            reference = dense.solve(doc, max_dimension=256, tolerance=1e-8)
            result = solve_isolated(doc, **OPTIONS)
            self.assertIn(result.window["status"], {"empirically_stable", "partially_stable"})
            self.assertTrue(result.window["diagnostic_candidates"])
            self.assertEqual(result.quality["coverage"], "unresolved")
            np.testing.assert_allclose(result.energies, reference.energies[:len(result.energies)], atol=1e-8)
            for q in result.window["diagnostic_candidates"]:
                a, b = result.states[:, :q], reference.states[:, :q]
                np.testing.assert_allclose(a @ a.conj().T, b @ b.conj().T, atol=1e-8)
            self.assertTrue(all(a["working_count"] == a["requested_count"] for a in result.attempts))


    def test_overreturned_columns_are_not_accepted_states_or_exterior_evidence(self):
        doc = physical("edge-qubits")
        reference = dense.solve(doc, max_dimension=256, tolerance=1e-8)
        def bad_auxiliary(operator, initial, count, **kwargs):
            states = reference.states[:, :8].copy()
            states[:, -1] = (states[:, -1] + reference.states[:, -1]) / np.sqrt(2)
            return native_frame(reference.energies[:8], states, count)
        with patch.object(low.slepc_solver, "solve", side_effect=bad_auxiliary):
            result = low.solve_iterative(doc, **{**OPTIONS, "initial_count": 4, "max_count": 4})
        self.assertEqual(result.states.shape, (256, 0))
        self.assertEqual(result.quality["status"], "failed_returned_pair_checks")
        self.assertEqual(result.attempts[0]["returned_working_count"], 8)
        self.assertEqual(result.window["status"], "unresolved")
        self.assertEqual(result.window["diagnostic_candidates"], [])
        self.assertEqual(low.observe(result, max_probe_elements=10**6, allow_empirical=True)["status"],
                         "no_qualified_probe_prefix")
        json.dumps(result.summary(), allow_nan=False)


    def test_invalid_or_short_return_cannot_complete_the_requested_multiplet(self):
        doc = physical("edge-qubits")
        reference = dense.solve(doc, max_dimension=256, tolerance=1e-8)
        for kind in ("requested_column", "nonfinite_column", "short_requested_block"):
            def broken(operator, initial, count, **kwargs):
                energies, states = reference.energies[:count].copy(), reference.states[:, :count].copy()
                if kind == "requested_column":
                    states[:, 0] = (states[:, 0] + reference.states[:, -1]) / np.sqrt(2)
                elif kind == "nonfinite_column":
                    energies[-1] = np.nan
                else:
                    energies, states = energies[:-1], states[:, :-1]
                return native_frame(energies, states, count)
            with self.subTest(kind=kind), patch.object(low.slepc_solver, "solve", side_effect=broken):
                result = low.solve_iterative(doc, **{**OPTIONS, "initial_count": 4, "max_count": 4})
                self.assertEqual(result.window['status'], 'unresolved')
                self.assertEqual(result.window['diagnostic_candidates'], [])
                if kind == 'short_requested_block':
                    self.assertEqual(result.states.shape, (256, 3))
                    self.assertEqual(result.window['native_request_completion'], 'partial_count')
                else:
                    self.assertEqual(result.states.shape, (256, 0))
                    self.assertEqual(result.quality["status"], "failed_returned_pair_checks")
                json.dumps(result.summary(), allow_nan=False)


    def test_robust_workspace_is_charged_and_retired_padding_is_rejected(self):
        doc = physical("edge-qubits")
        operator = mf.compile_hamiltonian(doc, memory_bytes=MEMORY)
        estimate = low.iterative_storage_estimate(operator.model, 4, working_count=4,
            max_iterations=800, dtype=operator.dtype, local_matrix_bytes=operator.local_matrix_bytes)
        result = low.solve_iterative(doc, **{**OPTIONS, 'initial_count': 4, 'max_count': 4,
                                            'memory_bytes': 1})
        reference = dense.solve(doc, max_dimension=256, tolerance=1e-8)
        self.assertEqual(len(result.energies), 4)
        np.testing.assert_allclose(result.energies, reference.energies[:4], atol=1e-8)
        self.assertGreater(estimate['estimated_peak_bytes'], 1)
        with patch.object(low.slepc_solver, 'solve', side_effect=AssertionError('No solve for invalid options')):
            for padding in (0, 8, True, -1, 1.5):
                with self.assertRaises(TypeError):
                    low.solve_iterative(doc, **OPTIONS, block_padding=padding)

    def test_storage_uses_proved_double_action_type_and_keeps_reference_workspace(self):
        model = dense.interpret(physical('edge-qubits'))
        real = low.iterative_storage_estimate(model, 4, working_count=8,
                                                reference_bytes=1234, dtype=np.float64)
        complex_ = low.iterative_storage_estimate(model, 4, working_count=8,
                                                    reference_bytes=1234, dtype=np.complex128)
        self.assertEqual(real['returned_state_bytes'], model.dimension*4*8)
        self.assertEqual(complex_['returned_state_bytes'], 2*real['returned_state_bytes'])
        self.assertEqual(real['reference_action_workspace_bytes'], complex_['reference_action_workspace_bytes'])
        self.assertEqual(real['chunk_workspace_bytes'], complex_['chunk_workspace_bytes'])
        for dtype in (np.float32, np.complex64, np.int64):
            with self.assertRaises(low.PrecisionError):
                low.iterative_storage_estimate(model, 4, dtype=dtype)

    def test_compiled_solver_estimate_follows_actual_arithmetic(self):
        from autotqft.realization.ed_local_controls import make_model
        documents = [(name, physical(name)) for name in ('edge-qubits', 'square-fermion')]
        documents.append(('complex_diagonal', make_model('qutrit_clock', 52002, 4)[0]))
        for name, document in documents:
            with self.subTest(model=name):
                result = solve_isolated(document, **OPTIONS)
                operator = mf.compile_hamiltonian(document, memory_bytes=MEMORY)
                self.assertEqual(result.costs['estimate']['vector_dtype'], operator.dtype.name)
                self.assertEqual(result.costs['estimate']['vector_bytes'],
                                 result.model.dimension*operator.dtype.itemsize)
                self.assertEqual(result.states.dtype, operator.dtype)
                if name == 'complex_diagonal':
                    self.assertEqual(result.states.dtype, np.dtype('float64'))



if __name__ == "__main__":
    unittest.main()
