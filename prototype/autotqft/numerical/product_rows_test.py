"""Explicit-support rows against physical matrices and unchanged NumPy action."""

from copy import deepcopy
from itertools import product
import importlib.util
import math
import sys
import unittest
from unittest.mock import patch

import numpy as np

from autotqft.lattice import interpret
from autotqft.numerical import product_rows
from autotqft.numerical.hamiltonian import Hamiltonian
from autotqft.numerical.hamiltonian_test import chain, reference
from autotqft.numerical.local_products import row_products
from autotqft.numerical.translations_test import periodic


def joint_binary(family, length, *, complex_hopping=False):
    document = periodic(family, length, complex_hopping=complex_hopping)
    document['domains']['nearest'] = deepcopy(document['domains']['bonds'])
    document['domains']['bonds']['patterns'][0]['members']['b']['offset'] = [2]
    document['terms'][2]['domain'] = 'nearest'
    charges = [[[0, 0], [int(i % 2 == 0), int(i % 2 == 1)]] for i in range(length)]
    return document, {'charges': charges, 'target': [length//4]*2}


def paired_fermion(length):
    document = periodic('spinless_fermion', length, complex_hopping=True)
    document['terms'].append({'id': 'pair', 'domain': 'bonds',
        'coefficient': {'complex': [{'rational': [1, 7]}, {'rational': [2, 9]}]},
        'operators': [['q', 'ad', 'a'], ['q', 'ad', 'b']], 'hc': True})
    return document, {'charges': [[0, 1]]*length, 'target': [1], 'moduli': [2]}


def strides(dimensions):
    return [math.prod(dimensions[i+1:]) for i in range(len(dimensions))]


@unittest.skipUnless(importlib.util.find_spec('numba'), 'Optional Numba runtime is absent.')
class CompiledProducts(unittest.TestCase):
    def test_fused_supports_preserve_mixed_dimensions_and_complex_columns(self):
        rng = np.random.default_rng(632)
        dimensions = [2, 3, 4]
        indices = np.arange(math.prod(dimensions), dtype=np.int64)
        for dtype in (np.float64, np.complex128):
            products = []
            expected = np.zeros((len(indices),)*2, dtype=dtype)
            # Independent tensor products include overlapping, unsorted and
            # disconnected supports, plus a constant and an onsite term.
            for i in range(24):
                axes = [2, 0] if i < 20 else [1]
                local = []
                for axis in axes:
                    d = dimensions[axis]
                    m = rng.normal(size=(d, d)).astype(dtype)
                    if dtype == np.complex128:
                        m += 1j*rng.normal(size=(d, d))
                    m[0] = 0
                    local.append((axis, m))
                coefficient = 1/(i+1)
                products.append((coefficient, tuple(local)))
                matrices = dict(local)
                matrix = np.array([[coefficient]], dtype=dtype)
                for axis, d in enumerate(dimensions):
                    matrix = np.kron(matrix, matrices.get(axis, np.eye(d)))
                expected += matrix
            products.append((0.25, ()))
            expected += 0.25*np.eye(len(indices))
            rows = row_products(products)
            self.assertIsNotNone(product_rows._block_tables(rows, strides(dimensions), dtype))
            action = product_rows.compile_action(rows, indices, strides(dimensions), dtype)
            values = rng.normal(size=(len(indices), 6))+1j*rng.normal(size=(len(indices), 6))
            before = values.copy()
            np.testing.assert_allclose(action(values[:, ::2]), expected@values[:, ::2],
                                       atol=3e-13, rtol=0)
            np.testing.assert_array_equal(values, before)
            with patch.object(product_rows, '_block_tables', return_value=None):
                plain = product_rows.compile_action(rows, indices, strides(dimensions), dtype)
            np.testing.assert_allclose(action(values), plain(values), atol=3e-13, rtol=0)

    def test_fusion_keeps_tiny_couplings_exact_cancellation_and_constant_terms(self):
        maximum = np.iinfo(np.int64).max
        indices = np.array([0, 1, 2**40, 2**40+1, maximum-1, maximum], np.int64)
        tiny = np.array([[0., 1e-18], [1e-18, 0.]])
        products = [(1., ((0, tiny),))]*20 + [(0.25, ())]
        action = product_rows.compile_action(row_products(products), indices, [1], np.float64)
        result = action(np.eye(len(indices)))
        self.assertGreater(result[0, 1], 0.)
        np.testing.assert_allclose(result[[0,2,4],[1,3,5]], 20e-18, atol=0, rtol=1e-15)
        np.testing.assert_array_equal(np.diag(result), np.full(len(indices), .25))
        cancelled = [(sign, ((0, tiny),)) for _ in range(10) for sign in (1., -1.)]
        action = product_rows.compile_action(row_products(cancelled), indices, [1], np.float64)
        np.testing.assert_array_equal(action(np.ones((len(indices), 2))), np.zeros((len(indices), 2)))
        constant = product_rows.compile_action(row_products([(0.5, ())]*20),
                                               np.array([maximum]), [], np.float64)
        np.testing.assert_array_equal(constant(np.array([[2.,3.]])), [[20.,30.]])

    def test_fused_fermionic_momentum_action_and_physical_sector(self):
        h = Hamiltonian(interpret(periodic('spinful_fermion', 4, complex_hopping=True)))
        space = h.translations([0], charges=[[0,1,1,2]]*4, target=[3])
        physical = reference(h.model)[np.ix_(space.indices, space.indices)]
        # An equivalent deliberately redundant factorization exercises fusion
        # without changing the independently constructed graded operator.
        products = [(c/32, f) for c, f in space._terms for _ in range(32)]
        self.assertIsNotNone(product_rows._block_tables(products, space._strides, np.complex128))
        whole = product_rows.compile_action(products, space.indices, space._strides, np.complex128)
        np.testing.assert_allclose(whole(np.eye(len(space.indices))), physical, atol=5e-13, rtol=0)
        for k in range(4):
            _, q = space.sector([k])
            eye = np.eye(len(q.sizes), dtype=np.complex128)
            Q = q.expand(eye)
            action = product_rows.compile_action(products, space.indices, space._strides,
                                                 np.complex128, coordinates=q)
            np.testing.assert_allclose(action(eye), Q.conj().T@physical@Q, atol=5e-13, rtol=0)

    def test_wide_support_falls_back_without_building_local_dense_blocks(self):
        dimensions = [2]*17
        products = [(0.25, tuple((i, np.eye(2)) for i in range(17)))]*20
        rows = row_products(products)
        self.assertIsNone(product_rows._block_tables(rows, strides(dimensions), np.float64))
        action = product_rows.compile_action(rows, np.array([0,1]), strides(dimensions), np.float64)
        np.testing.assert_array_equal(action(np.eye(2)), 5*np.eye(2))

    def test_fused_complex_factors_preserve_proved_real_public_action(self):
        doc = chain('spin_one', 7)
        doc['terms'] = [{'id': f'square{i}', 'domain': 'bonds', 'coefficient': 1,
                         'operators': [['q', a, 'a'], ['q', a, 'b'],
                                       ['q', b, 'a'], ['q', b, 'b']]}
                        for i, (a, b) in enumerate(product('xyz', repeat=2))]
        h = Hamiltonian(interpret(doc))
        with patch.object(product_rows, '_compile_blocks', wraps=product_rows._compile_blocks) as dispatch, \
             patch.object(product_rows, '_blocks_compiled', None):
            action, rows = h.sector([[0, 0, 0]]*7, [0])
            dispatch.assert_called_once()
            self.assertEqual(action.dtype, np.dtype('float64'))
            values = np.random.default_rng(77).normal(size=(len(rows), 3))
            actual = action@values
        self.assertEqual(actual.dtype, np.dtype('float64'))
        np.testing.assert_allclose(actual, h.action()@values, atol=2e-13, rtol=0)

    def test_sparse_int64_endpoints_and_local_transitions(self):
        # A two-level local operator with widely separated spectator labels.
        # The last transition reaches int64's maximum; no ambient array fits.
        maximum = np.iinfo(np.int64).max
        supports = [np.array([0], dtype=np.int64),
                    np.array([maximum], dtype=np.int64),
                    np.array([0, 1, 2**40, 2**40+1, maximum-1, maximum], dtype=np.int64)]
        rng = np.random.default_rng(142)
        for indices in supports:
            products = [(0.5, ())]
            expected = 0.5*np.eye(len(indices))
            if len(indices) > 1:
                products.extend([(1.25, ((0, np.array([[0., 1.], [1., 0.]])),)),
                                 (0.75, ((0, np.diag([-1., 1.])),))])
                for i in range(0, len(indices), 2):
                    expected[i, i+1] = expected[i+1, i] = 1.25
                    expected[i, i] -= 0.75
                    expected[i+1, i+1] += 0.75
            action = product_rows.compile_action(row_products(products), indices, [1], np.float64)
            values = rng.normal(size=(len(indices), 6))+1j*rng.normal(size=(len(indices), 6))
            np.testing.assert_allclose(action(values[:, ::2]), expected@values[:, ::2],
                                       atol=1e-14, rtol=0)

    def test_small_physical_matrices_charges_grading_and_complex_inputs(self):
        cases = [
            (chain('boson', 3, cutoff=2), [[0, 1, 2]]*3, [3], None),
            (chain('boson', 3, cutoff=3), [[0, 1, 2, 3]]*3, [4], None),
            (chain('spin_one', 3), [[-2, 0, 2]]*3, [0], None),
            (chain('spin_three_half', 3), [[-3, -1, 1, 3]]*3, [1], None),
            (chain('boson', 3, cutoff=2), [[0, 1, 2]]*3, [0], [2]),
        ]
        joint = chain('spinful_fermion', 3)
        joint['instance']['periodic'] = [True]
        joint['terms'].append({'id': 'down', 'domain': 'bonds',
            'coefficient': {'complex': [-1, {'rational': [1, 7]}]},
            'operators': [['q', 'dd', 'a'], ['q', 'd', 'b']], 'hc': True})
        cases.append((joint, [[[0, 0], [1, 0], [0, 1], [1, 1]]]*3, [1, 1], None))
        for document, selection in [
                joint_binary('hardcore_boson', 4),
                joint_binary('spin_half', 4, complex_hopping=True),
                joint_binary('spinless_fermion', 6, complex_hopping=True),
                paired_fermion(4)]:
            cases.append((document, selection['charges'], selection['target'], selection.get('moduli')))
        rng = np.random.default_rng(938)
        for document, charges, target, moduli in cases:
            h = Hamiltonian(interpret(document))
            _, rows = h.sector(charges, target, moduli=moduli)
            matrix = reference(h.model)[np.ix_(rows, rows)]
            action = product_rows.compile_action(row_products(h.products), rows,
                strides(h.basis.dimensions), h._product_dtype)
            self.assertIsNotNone(action)
            np.testing.assert_allclose(action(np.eye(len(rows), dtype=h.dtype)),
                                       matrix, atol=2e-13, rtol=0)
            for dtype in (np.float64, np.complex128):
                values = rng.normal(size=(len(rows), 6)).astype(dtype, order='F')
                if dtype == np.complex128:
                    values += 1j*rng.normal(size=values.shape)
                before = values.copy()
                np.testing.assert_allclose(action(values[:, ::2]), matrix@values[:, ::2],
                                           atol=4e-13, rtol=0)
                self.assertEqual(action(values).dtype, np.result_type(dtype, h._product_dtype))
                np.testing.assert_array_equal(values, before)

    def test_mixed_dimensions_dense_factors_zero_rows_and_identity_terms(self):
        rng = np.random.default_rng(39)
        dimensions = [2, 3, 4]
        products = [(0.35, ())]
        expected = 0.35*np.eye(24, dtype=np.complex128)
        for coefficient, axes in [(0.3j, [0, 2]), (-1.2, [1]), (0.5, [0, 1, 2])]:
            local = []
            exact = np.array([[coefficient]])
            for i, d in enumerate(dimensions):
                if i in axes:
                    a = rng.normal(size=(d, d))+1j*rng.normal(size=(d, d))
                    a[0] = 0
                    local.append((i, a))
                else:
                    a = np.eye(d)
                exact = np.kron(exact, a)
            products.append((coefficient, tuple(local)))
            expected += exact
        action = product_rows.compile_action(row_products(products), np.arange(24),
                                             strides(dimensions), np.complex128)
        values = rng.normal(size=(24, 3))+1j*rng.normal(size=(24, 3))
        np.testing.assert_allclose(action(values), expected@values, atol=8e-14, rtol=0)

    def test_momentum_coordinates_against_complete_physical_projection(self):
        for family, options, charges, target in [
                ('boson', {'cutoff': 2}, [[0, 1, 2]]*4, [4]),
                ('spinful_fermion', {}, [[0, 1, 1, 2]]*4, [3])]:
            for complex_hopping in (False, True):
                h = Hamiltonian(interpret(periodic(family, 4, complex_hopping=complex_hopping, **options)))
                space = h.translations([0], charges=charges, target=target)
                physical = reference(h.model)[np.ix_(space.indices, space.indices)]
                for k in range(4):
                    operator, q = space.sector([k])
                    eye = np.eye(operator.shape[0], dtype=operator.dtype)
                    frame = q.expand(eye)
                    action = product_rows.compile_action(space._terms, space.indices,
                        space._strides, np.result_type(space._product_dtype, operator.dtype), coordinates=q)
                    np.testing.assert_allclose(action(eye), frame.conj().T@physical@frame,
                                               atol=4e-13, rtol=0)

    def test_public_larger_charge_and_momentum_actions_with_thread_scaling(self):
        from numba import config, get_num_threads, set_num_threads
        rng = np.random.default_rng(173)
        h = Hamiltonian(interpret(periodic('boson', 11, cutoff=2, complex_hopping=True)))
        selection = {'charges': [[0, 1, 2]]*11, 'target': [11]}
        action, rows = h.sector(**selection)
        space = h.translations([0], **selection)
        pairs = [(action, None)] + [space.sector([k]) for k in (0, 1)]
        original = get_num_threads()
        try:
            for action, coordinates in pairs:
                self.assertGreaterEqual(action.shape[0], 1024)
                with patch.object(product_rows, 'compile_action', return_value=None):
                    if coordinates is None:
                        fallback, other = h.sector(**selection)
                        np.testing.assert_array_equal(other, rows)
                    else:
                        fallback, other = space.sector(coordinates.momenta)
                        np.testing.assert_array_equal(other.columns, coordinates.columns)
                values = rng.normal(size=(action.shape[0], 4))+1j*rng.normal(size=(action.shape[0], 4))
                before = values.copy()
                expected = fallback@values
                set_num_threads(1)
                serial = action@values
                np.testing.assert_allclose(serial, expected, atol=3e-13, rtol=0)
                for threads in sorted({1, min(4, config.NUMBA_NUM_THREADS)}):
                    set_num_threads(threads)
                    np.testing.assert_array_equal(action@values, serial)
                np.testing.assert_allclose(action@values[:, 0], expected[:, 0], atol=3e-13, rtol=0)
                np.testing.assert_allclose(action@values[:, ::2], expected[:, ::2], atol=3e-13, rtol=0)
                np.testing.assert_array_equal(values, before)
        finally:
            set_num_threads(original)

    def test_public_binary_joint_and_parity_actions_use_explicit_support(self):
        from numba import config, get_num_threads, set_num_threads
        rng = np.random.default_rng(421)
        cases = [joint_binary('hardcore_boson', 14),
                 joint_binary('spin_half', 14, complex_hopping=True),
                 joint_binary('spinless_fermion', 14, complex_hopping=True),
                 paired_fermion(12)]
        original = get_num_threads()
        try:
            for document, selection in cases:
                h = Hamiltonian(interpret(document))
                with patch.object(product_rows, 'compile_action', wraps=product_rows.compile_action) as dispatch:
                    action, rows = h.sector(**selection)
                self.assertGreaterEqual(len(rows), 1024)
                dispatch.assert_called_once()
                with patch.object(product_rows, 'compile_action', return_value=None):
                    fallback, other = h.sector(**selection)
                np.testing.assert_array_equal(rows, other)
                for dtype in (np.float64, np.complex128):
                    values = rng.normal(size=(len(rows), 4)).astype(dtype, order='F')
                    if dtype == np.complex128:
                        values += 1j*rng.normal(size=values.shape)
                    before = values.copy()
                    full = np.zeros((h.basis.dimension, 4), dtype=dtype)
                    full[rows] = values
                    expected = (h.action() @ full)[rows]
                    set_num_threads(1)
                    serial = action @ values
                    self.assertEqual(serial.dtype, np.result_type(dtype, h.dtype))
                    np.testing.assert_allclose(serial, expected, atol=2e-12, rtol=0)
                    np.testing.assert_allclose(serial, fallback @ values, atol=2e-12, rtol=0)
                    set_num_threads(min(4, config.NUMBA_NUM_THREADS))
                    np.testing.assert_array_equal(action @ values, serial)
                    np.testing.assert_allclose(action @ values[:, 0], expected[:, 0], atol=2e-12, rtol=0)
                    np.testing.assert_allclose(action @ values[:, ::2], expected[:, ::2], atol=2e-12, rtol=0)
                    np.testing.assert_array_equal(values, before)
                with patch.object(product_rows, '_compiled', None), patch.dict(sys.modules, {'numba': None}):
                    fallback, other = h.sector(**selection)
                np.testing.assert_array_equal(rows, other)
                np.testing.assert_allclose(fallback @ values, serial, atol=2e-12, rtol=0)
        finally:
            set_num_threads(original)

    def test_optional_runtime_and_wide_coordinates_preserve_fallback(self):
        h = Hamiltonian(interpret(chain('boson', 8, cutoff=2)))
        selection = {'charges': [[0, 1, 2]]*8, 'target': [8]}
        action, rows = h.sector(**selection)
        with patch.object(product_rows, '_compiled', None), patch.dict(sys.modules, {'numba': None}):
            fallback, other = h.sector(**selection)
        np.testing.assert_array_equal(rows, other)
        values = np.random.default_rng(14).normal(size=(len(rows), 2))
        np.testing.assert_allclose(action@values, fallback@values, atol=1e-13, rtol=0)
        self.assertIsNone(product_rows.compile_action([], rows, [1], np.float64))
        self.assertIsNone(product_rows.compile_action([(1., ())],
            np.array([3**50], dtype=object), [3**49], np.float64))

    def test_proved_real_action_with_complex_local_factors(self):
        doc = chain('spin_one', 7)
        doc['terms'] = [{'id': 'yy', 'domain': 'bonds', 'coefficient': 1,
                         'operators': [['q', 'y', 'a'], ['q', 'y', 'b']]}]
        h = Hamiltonian(interpret(doc))
        action, rows = h.sector([[0, 0, 0]]*7, [0])
        self.assertEqual(action.dtype, np.dtype('float64'))
        values = np.random.default_rng(182).normal(size=(len(rows), 3))
        self.assertEqual((action@values).dtype, np.dtype('float64'))
        np.testing.assert_allclose(action@values, h.action()@values, atol=1e-13, rtol=0)

    def test_charge_changing_products_cancel_before_compilation(self):
        doc = chain('spin_one', 9)
        doc['terms'] = [{'id': op, 'domain': 'bonds', 'coefficient': 1,
                         'operators': [['q', op, 'a'], ['q', op, 'b']]}
                        for op in ('x', 'y')]
        h = Hamiltonian(interpret(doc))
        action, rows = h.sector([[-1, 0, 1]]*9, [0])
        self.assertGreaterEqual(len(rows), 1024)
        values = np.random.default_rng(281).normal(size=(len(rows), 2))
        full = np.zeros((h.basis.dimension, 2)); full[rows] = values
        np.testing.assert_allclose(action@values, (h.action()@full)[rows], atol=2e-13, rtol=0)


if __name__ == '__main__':
    unittest.main()
