"""Compiled local rows against the independent small physical Hamiltonian."""

from itertools import product
import importlib.util
import sys
import unittest
from unittest.mock import patch

import numpy as np

from autotqft.lattice import interpret
from autotqft.numerical.hamiltonian import Hamiltonian
from autotqft.numerical.hamiltonian_test import reference
from autotqft.numerical.translations_test import periodic
from autotqft.numerical import binary_rows
from autotqft.numerical.binary_rows import compile_action


@unittest.skipUnless(importlib.util.find_spec('numba'), 'Optional Numba runtime is absent.')
class CompiledRows(unittest.TestCase):
    def test_thread_counts_preserve_each_row_and_shared_inputs(self):
        from numba import config, get_num_threads, set_num_threads

        if config.NUMBA_NUM_THREADS < 2:
            self.skipTest('This process was allocated only one Numba thread.')
        original_threads = get_num_threads()
        rng = np.random.default_rng(193)
        try:
            for family, complex_hopping in [('hardcore_boson', False), ('spinless_fermion', True)]:
                h = Hamiltonian(interpret(periodic(family, length=22, complex_hopping=complex_hopping)))
                selection = {'charges': [[0, 1]]*22, 'target': [5]}
                plain, _ = h.sector(**selection)
                space = h.translations([0], **selection)
                for action in (plain, space.sector([0])[0], space.sector([1])[0]):
                    for dtype, order in product((np.float64, np.complex128), ('C', 'F')):
                        values = rng.normal(size=(action.shape[0], 6)).astype(dtype, order=order)
                        if dtype == np.complex128:
                            values += 1j*rng.normal(size=values.shape)
                        before = values.copy()
                        # Strided columns exercise the same entry as PETSc block
                        # actions, independently of its chosen storage order.
                        for block in (values[:, 0], values, values[:, ::2]):
                            set_num_threads(1)
                            expected = action @ block
                            for threads in sorted({2, min(4, config.NUMBA_NUM_THREADS)}):
                                set_num_threads(threads)
                                for _ in range(2):
                                    np.testing.assert_array_equal(action @ block, expected)
                        np.testing.assert_array_equal(values, before)
        finally:
            set_num_threads(original_threads)

    def test_plain_charge_action_matches_full_tensor_action_without_translation(self):
        from autotqft.numerical import product_rows
        rng = np.random.default_rng(815)
        for family, hopping, boundary in product(
                ('spinless_fermion', 'hardcore_boson', 'spin_half'), (False, True), (False, True)):
            doc = periodic(family, length=14, complex_hopping=hopping)
            doc['instance']['periodic'] = [boundary]
            h = Hamiltonian(interpret(doc))
            operator, rows = h.sector([[0, 1]]*14, [7])
            self.assertGreaterEqual(len(rows), 1024)
            for dtype in (np.float64, np.complex128):
                values = rng.normal(size=(len(rows), 2)).astype(dtype, order='F')
                if dtype == np.complex128:
                    values += 1j*rng.normal(size=values.shape)
                full = np.zeros((2**14, 2), dtype=dtype)
                full[rows] = values
                expected = (h.action()@full)[rows]
                actual = operator@values
                self.assertEqual(actual.dtype, np.result_type(h.dtype, dtype))
                np.testing.assert_allclose(actual, expected, atol=4e-12, rtol=0)
                np.testing.assert_allclose(operator@values[:, 0], expected[:, 0], atol=4e-12, rtol=0)
            with patch.object(binary_rows, '_compiled', None), \
                 patch.object(product_rows, '_compiled', None), \
                 patch.dict(sys.modules, {'numba': None}):
                fallback, fallback_rows = h.sector([[0, 1]]*14, [7])
                np.testing.assert_array_equal(fallback_rows, rows)
                np.testing.assert_allclose(fallback@values, actual, atol=4e-12, rtol=0)

    def test_plain_charge_cancellation_and_parity_fallback(self):
        doc = periodic('spin_half', length=12)
        doc['terms'] = [{'id': name, 'domain': 'bonds', 'coefficient': 1,
                         'operators': [['q', name, 'a'], ['q', name, 'b']]}
                        for name in ('x', 'y')]
        h = Hamiltonian(interpret(doc))
        rng = np.random.default_rng(49)
        # The parity support is large enough for optional compilation, but
        # cannot use the fixed-population rank. It retains the general action.
        operator, rows = h.sector([[0, 1]]*12, [0], moduli=[2])
        values = rng.normal(size=(len(rows), 2))
        full = np.zeros((2**12, 2)); full[rows] = values
        np.testing.assert_allclose(operator@values, (h.action()@full)[rows], atol=4e-12, rtol=0)
        doc['instance']['shape'] = [14]
        h = Hamiltonian(interpret(doc))
        operator, rows = h.sector([[0, 1]]*14, [7])
        values = rng.normal(size=(len(rows), 2))
        full = np.zeros((2**14, 2)); full[rows] = values
        self.assertEqual(operator.dtype, np.dtype('float64'))
        self.assertEqual((operator@values).dtype, np.dtype('float64'))
        np.testing.assert_allclose(operator@values, (h.action()@full)[rows], atol=4e-12, rtol=0)

    def test_fock_signs_real_complex_short_orbits_and_input_layouts(self):
        rng = np.random.default_rng(274)
        for family, hopping, length in product(
                ('spinless_fermion', 'hardcore_boson', 'spin_half'), (False, True), (4, 6)):
            h = Hamiltonian(interpret(periodic(family, length=length, complex_hopping=hopping)))
            space = h.translations([0], charges=[[0, 1]]*length, target=[length//2])
            full = reference(h.model)[np.ix_(space.indices, space.indices)]
            for k in range(length):
                operator, q = space.sector([k]); n = operator.shape[0]
                frame = q.expand(np.eye(n, dtype=operator.dtype))
                dense = frame.conj().T @ full @ frame
                apply = compile_action(space._binary, space.indices, q.representatives,
                    q.sizes, q.columns, q.amplitudes, sites=length,
                    dtype=np.result_type(operator.dtype, space._product_dtype))
                self.assertIsNotNone(apply)
                for dtype, order in product((np.float64, np.complex128), ('C', 'F')):
                    v = rng.normal(size=(n, 3)).astype(dtype, order=order)
                    if dtype == np.complex128:
                        v += 1j*rng.normal(size=v.shape)
                    np.testing.assert_allclose(apply(v), dense@v, atol=4e-12, rtol=0)
                    np.testing.assert_allclose(apply(v[:, :1]), dense@v[:, :1], atol=4e-12, rtol=0)

    def test_support_restrictions_and_generic_products_keep_general_action(self):
        h = Hamiltonian(interpret(periodic(length=6)))
        for selection in ({}, {'charges': [[0, 1]]*6, 'target': [1], 'moduli': [2]},
                          {'charges': [[[0, 0], [1, i % 2]] for i in range(6)],
                           'target': [2, 1]}):
            # The last support uses two-site translation, which preserves the
            # joint charge. It cannot be ranked as the entire N=2 sector.
            if len(selection.get('target', [])) == 2:
                rows = np.array([3, 6, 9, 12], np.int64)
                terms = [(0, 0, 0, 0, 1.)]
                result = compile_action(terms, rows, rows, np.ones(4), np.arange(4),
                                        np.ones(4), sites=4, dtype=np.dtype('float64'))
            else:
                space = h.translations([0], **selection); _, q = space.sector([0])
                result = compile_action(space._binary, space.indices, q.representatives,
                    q.sizes, q.columns, q.amplitudes, sites=6, dtype=np.dtype('float64'))
            self.assertIsNone(result)
        rows = np.array([1, 2, 4], np.int64)
        self.assertIsNone(compile_action([None], rows, rows, np.ones(3), np.arange(3),
                                        np.ones(3), sites=3, dtype=np.dtype('float64')))
        self.assertIsNone(compile_action([], rows.astype(object), rows, np.ones(3), np.arange(3),
                                        np.ones(3), sites=70, dtype=np.dtype('float64')))

    def test_ranking_across_bytes_near_empty_and_full_int64_support(self):
        for length, particles in ((17, 2), (17, 15), (63, 1), (63, 62)):
            h = Hamiltonian(interpret(periodic('hardcore_boson', length=length)))
            space = h.translations([0], charges=[[0, 1]]*length, target=[particles])
            for k in (0, 1):
                action, q = space.sector([k])
                apply = compile_action(space._binary, space.indices, q.representatives,
                    q.sizes, q.columns, q.amplitudes, sites=length,
                    dtype=np.result_type(action.dtype, space._product_dtype))
                values = np.arange(1, 1+action.shape[0], dtype=np.float64)[:, None]
                np.testing.assert_allclose(apply(values), action@values, atol=4e-12, rtol=0)

    def test_charge_cancellation_is_lowered_before_binary_ranking(self):
        document = periodic('spin_half', length=6)
        document['terms'] = [{'id': name, 'domain': 'bonds', 'coefficient': 1,
                             'operators': [['q', name, 'a'], ['q', name, 'b']]}
                            for name in ('x', 'y')]
        h = Hamiltonian(interpret(document))
        space = h.translations([0], charges=[[0, 1]]*6, target=[3])
        physical = reference(h.model)[np.ix_(space.indices, space.indices)]
        for k in range(6):
            action, q = space.sector([k])
            apply = compile_action(space._binary, space.indices, q.representatives,
                q.sizes, q.columns, q.amplitudes, sites=6,
                dtype=np.result_type(action.dtype, space._product_dtype))
            unit = np.eye(action.shape[0], dtype=action.dtype)
            frame = q.expand(unit)
            np.testing.assert_allclose(apply(unit), frame.conj().T@physical@frame,
                                       atol=4e-12, rtol=0)

    def test_large_public_action_matches_charge_action_without_hamiltonian_storage(self):
        for family, complex_hopping in [('hardcore_boson', False), ('spinless_fermion', True)]:
            h = Hamiltonian(interpret(periodic(family, length=22, complex_hopping=complex_hopping)))
            selection = {'charges': [[0, 1]]*22, 'target': [5]}
            with patch.object(binary_rows, 'compile_action', return_value=None):
                sector, rows = h.sector(**selection)
            space = h.translations([0], **selection)
            for k in (0, 1, 11):
                operator, q = space.sector([k])
                self.assertGreaterEqual(operator.shape[0], 1024)
                np.testing.assert_array_equal(rows, q.indices)
                rng = np.random.default_rng(83)
                v = rng.normal(size=(operator.shape[0], 2)).astype(operator.dtype)
                if operator.dtype.kind == 'c':
                    v += 1j*rng.normal(size=v.shape)
                got = operator@v
                self.assertEqual(got.dtype, operator.dtype)
                np.testing.assert_allclose(q.expand(got), sector @ q.expand(v), atol=4e-12, rtol=0)
                # Optional compilation never makes a previously supported
                # physical action unavailable or changes its coordinate basis.
                with patch.object(binary_rows, '_compiled', None), \
                     patch.dict(sys.modules, {'numba': None}):
                    fallback, other = space.sector([k])
                    np.testing.assert_allclose(fallback@v, got, atol=4e-12, rtol=0)
                    np.testing.assert_array_equal(q.columns, other.columns)


if __name__ == '__main__':
    unittest.main()
