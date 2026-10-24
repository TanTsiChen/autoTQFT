"""Independent matrix elements and actual action/MPO/solve/measurement paths."""

from copy import deepcopy
from pathlib import Path
import math
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import sympy as sp

from autotqft.lattice import interpret, load
from autotqft.lattice.operators import standard_local_space
from autotqft.lattice import interpretation_test
from autotqft.lattice.interpretation_test import square_source
from autotqft.numerical.basis import reorder_factors
from autotqft.numerical.hamiltonian import Hamiltonian, mpo
from autotqft.numerical import ed, mps, vectors


def chain(family='spinless_fermion', length=3, **local_options):
    local = standard_local_space(family, **local_options)
    spin = family == 'spin' or family.startswith('spin_')
    pair = ['plus', 'minus'] if spin else ['ad', 'a']
    diagonal = 'z' if spin else 'n'
    if family == 'spinful_fermion':
        pair, diagonal = ['ud', 'u'], 'nu'
    return {'format': 'lattice-model@v2', 'units': {'energy': 'E', 'length': 'a'},
        'lattice': {'vectors': [[1]], 'basis': [{'id': 's', 'position': [0]}]},
        'local_spaces': {'q': local}, 'assignment': {'s': 'q'},
        'domains': {
            'sites': {'members': ['a'], 'patterns': [{'id': 'r', 'members': {
                'a': {'basis': 's', 'offset': [0]}}}]},
            'bonds': {'members': ['a', 'b'], 'patterns': [{'id': 'b', 'members': {
                'a': {'basis': 's', 'offset': [0]}, 'b': {'basis': 's', 'offset': [1]}}}]}},
        'terms': [
            {'id': 'hop', 'domain': 'bonds', 'coefficient': {'rational': [-3, 5]},
             'operators': [['q', pair[0], 'a'], ['q', pair[1], 'b']], 'hc': True},
            {'id': 'field', 'domain': 'sites', 'coefficient': {'rational': [2, 7]},
             'operators': [['q', diagonal, 'a']]},
            {'id': 'interaction', 'domain': 'bonds', 'coefficient': {'rational': [1, 11]},
             'operators': [['q', diagonal, 'a'], ['q', diagonal, 'b']]}],
        'instance': {'shape': [length], 'periodic': [False]}}


def reference(model):
    # The exact interpreter applies the original ordered operators to kets;
    # it does not lower tensor products or invoke the numerical compiler.
    return np.array(model.matrix(list(model.full_basis())).evalf(), dtype=np.complex128)


def native_matrix(model):
    from tenpy.algorithms.exact_diag import ExactDiag
    exact = ExactDiag(model)
    exact.build_full_H_from_mpo()
    # ExactDiag's combined LegPipe sorts charge sectors. Split it back into
    # physical legs before comparing entries in the original product order.
    full = exact.full_H.split_legs().to_ndarray()
    dimension = math.prod(site.dim for site in model.H_MPO.sites)
    return full.reshape(dimension, dimension)


class Construction(unittest.TestCase):
    def check_paths(self, document, *, charges=None, moduli=None):
        exact = interpret(document)
        h = Hamiltonian(exact)
        matrix = reference(exact)
        eye = np.eye(len(matrix), dtype=h.dtype)
        np.testing.assert_allclose(h.action() @ eye, matrix, atol=2e-12, rtol=0)
        native = mpo(h.model, charges=charges, moduli=moduli)
        np.testing.assert_allclose(native_matrix(native), matrix, atol=2e-12, rtol=0)
        self.assertIn(np.dtype(native.H_MPO.dtype), (np.dtype(np.float64), np.dtype(np.complex128)))
        random = np.random.default_rng(21)
        ray = random.normal(size=len(matrix))+1j*random.normal(size=len(matrix))
        np.testing.assert_allclose(h.action() @ ray, matrix @ ray, atol=3e-12, rtol=0)
        return h, matrix, native

    def test_seven_local_spaces_and_general_spin(self):
        for family, options in [
                ('spinless_fermion', {}), ('spinful_fermion', {}), ('hardcore_boson', {}),
                ('boson', {'cutoff': 2}), ('spin_half', {}), ('spin_one', {}),
                ('spin_three_half', {}), ('spin', {'twice_spin': 5})]:
            with self.subTest(family=family):
                _, _, native = self.check_paths(chain(family, length=2, **options))
                self.assertEqual(native.H_MPO.dtype, np.dtype(np.float64))

    def test_complex_fermion_source_and_twisted_boundary(self):
        path = Path(__file__).resolve().parents[3]/'harness/contracts/examples/lattice-v2/square-fermion.json'
        for twist in (False, True):
            document = load(path)
            if twist:
                document['boundary'] = {'F': [
                    {'unitary': [[1, 0], [0, {'complex': [0, 1]}]]},
                    {'unitary': [[1, 0], [0, 1]]}]}
            model = interpret(document)
            h, matrix, native = self.check_paths(document, charges=[[0, 1]]*6)
            basis = list(model.full_basis())
            positions = {state: i for i, state in enumerate(basis)}
            independent = np.zeros_like(matrix)
            for j, state in enumerate(basis):
                for new, value in square_source(state, twist=twist).items():
                    independent[positions[new], j] = complex(value.evalf())
            np.testing.assert_allclose(matrix, independent, atol=2e-12, rtol=0)
            self.assertEqual(h.dtype, np.dtype(np.complex128))
            self.assertEqual(native.H_MPO.dtype, np.dtype(np.complex128))

    def test_yy_is_real_and_local_imaginary_term_is_not_hidden(self):
        document = chain('spin_half', 3)
        document['terms'] = [{'id': 'yy', 'domain': 'bonds', 'coefficient': 1,
                             'operators': [['q', 'y', 'a'], ['q', 'y', 'b']]}]
        h, _, native = self.check_paths(document)
        self.assertEqual(h.dtype, np.dtype(np.float64))
        self.assertEqual(native.H_MPO.dtype, np.dtype(np.float64))
        document['terms'] += [
            {'id': 'background', 'domain': 'sites', 'coefficient': 10**12, 'operators': []},
            {'id': 'weak', 'domain': 'sites', 'coefficient': {'rational': [1, 10**14]},
             'operators': [['q', 'y', 'a']]}]
        h = Hamiltonian(interpret(document))
        self.assertEqual(h.dtype, np.dtype(np.complex128))
        self.assertGreater(np.max(np.abs((h.action() @ np.eye(8)).imag)), 0.)

    def test_phase_roundoff_is_removed_before_full_and_sector_action(self):
        phase = {'phase_pi': {'rational': [2, 3]}}
        real_sum = {'add': [phase, {'conjugate': phase}]}
        for placement in ('coefficient', 'matrix'):
            with self.subTest(placement=placement):
                document = chain('hardcore_boson', 3)
                expected = deepcopy(document)
                if placement == 'coefficient':
                    document['terms'][1]['coefficient'] = real_sum
                    expected['terms'][1]['coefficient'] = -1
                else:
                    document['local_spaces']['q']['operators']['n'] = {
                        'matrix': [[1, 0], [0, real_sum]]}
                    expected['local_spaces']['q']['operators']['n'] = {
                        'matrix': [[1, 0], [0, -1]]}
                h = Hamiltonian(interpret(document))
                exact = reference(interpret(expected)).real
                native = mpo(interpret(document), charges=[[0, 1]]*3)
                self.assertEqual(native.H_MPO.dtype, np.dtype(np.float64))
                np.testing.assert_allclose(native_matrix(native), exact, atol=2e-15, rtol=0)
                self.assertEqual(h.dtype, np.dtype(np.float64))
                self.assertGreater(h.construction['imaginary_residue_bound'], 0.)
                self.assertLessEqual(h.construction['imaginary_residue_bound'],
                                     h.construction['realness_tolerance'])
                sector, rows = h.sector([[0, 1]]*3, [1])
                for action, matrix in ((h.action(), exact), (sector, exact[np.ix_(rows, rows)])):
                    self.assertEqual(action.dtype, np.dtype(np.float64))
                    actual = action @ np.eye(len(matrix))
                    self.assertEqual(actual.dtype, np.dtype(np.float64))
                    np.testing.assert_allclose(actual, matrix, atol=2e-15, rtol=0)
                    np.testing.assert_allclose(np.linalg.eigvalsh(actual),
                                               np.linalg.eigvalsh(matrix), atol=4e-15, rtol=0)
                    columns = np.random.default_rng(73).normal(size=(len(matrix), 2)).astype(np.complex128)
                    columns += 2j*columns.real
                    np.testing.assert_allclose(action @ columns, matrix @ columns, atol=4e-15, rtol=0)

    def test_weak_physical_imaginary_hopping_survives_unresolved_real_expression(self):
        phase = {'phase_pi': {'rational': [2, 3]}}
        for imaginary in ({'rational': [1, 10**14]}, {'rational': [1, 10**8]}):
            document = chain('spinless_fermion', 3)
            document['terms'][0]['coefficient'] = {
                'add': [phase, {'conjugate': phase}, {'complex': [0, imaginary]}]}
            document['terms'].append({'id': 'background', 'domain': 'sites',
                                     'coefficient': 10**12, 'operators': []})
            h = Hamiltonian(interpret(document))
            self.assertEqual(h.dtype, np.dtype(np.complex128))
            self.assertEqual(h.construction['imaginary_residue_bound'], 0.)
            expected = deepcopy(document)
            expected['terms'][0]['coefficient'] = {'complex': [-1, imaginary]}
            exact = reference(interpret(expected))
            native = mpo(interpret(document), charges=[[0, 1]]*3)
            self.assertEqual(native.H_MPO.dtype, np.dtype(np.complex128))
            np.testing.assert_allclose(native_matrix(native).imag, exact.imag, rtol=2e-15, atol=1e-20)
            sector, rows = h.sector([[0, 1]]*3, [1])
            for action, matrix in ((h.action(), exact), (sector, exact[np.ix_(rows, rows)])):
                actual = action @ np.eye(len(matrix))
                self.assertEqual(actual.dtype, np.dtype(np.complex128))
                # Compare the weak part separately: the large real background
                # must not mask its loss in a relative allclose criterion.
                # Symbolic phase evaluation itself leaves about 1e-21 error;
                # this allowance is still six orders below the weak coupling.
                np.testing.assert_allclose(actual.imag, matrix.imag, rtol=2e-15, atol=1e-20)
                self.assertGreater(np.max(np.abs(actual.imag)), 0.)

    def test_realness_residue_bound_includes_local_product_amplification(self):
        from autotqft.numerical.hamiltonian import _numeric, _remove_imaginary_residue
        phase = sp.exp(2*sp.I*sp.pi/3)
        coefficient = sp.simplify(phase+sp.conjugate(phase))
        for scale in (1, 10**12):
            terms = ((coefficient, ((0, sp.ImmutableMatrix([[0, scale], [scale, 0]])),)),)
            original = _numeric(terms)[0]
            matrix = original[0]*original[1][0][1]
            selected, error = _remove_imaginary_residue(terms)
            converted = _numeric(selected)[0]
            represented = converted[0]*converted[1][0][1]
            if scale == 1:
                self.assertEqual(represented.dtype, np.dtype(np.float64))
                self.assertLessEqual(np.linalg.norm(matrix-represented, 2), error)
                self.assertLessEqual(error, 1e-12)
            else:
                np.testing.assert_array_equal(represented, matrix)
                self.assertEqual(error, 0.)

    def test_compact_complex_products_match_native_mpo_and_direct_tensor_action(self):
        local = np.array([[0., .5-.5j], [.5+.5j, 0.]], np.complex128)
        for length in (2, 4, 8):
            document = chain('spin_half', length)
            document['local_spaces']['q']['operators']['xy'] = {'expression': {
                'sum': [{'operator': 'x'}, {'operator': 'y'}]}}
            members = {str(i): {'basis': 's', 'cell': [i]} for i in range(length)}
            document['domains'] = {'whole': {'members': list(members),
                'records': [{'id': 'r', 'members': members}]}}
            document['terms'] = [{'id': 'product', 'domain': 'whole', 'coefficient': 1,
                'operators': [['q', 'xy', str(i)] for i in range(length)]}]
            h = Hamiltonian(interpret(document))
            self.assertEqual(len(h.products), 1)
            expected = local
            for _ in range(length-1):
                expected = np.kron(expected, local)
            native = mpo(h.model)
            self.assertLessEqual(max(native.H_MPO.chi), 3)
            np.testing.assert_allclose(native_matrix(native), expected, atol=1e-14)
            ray = np.random.default_rng(43).normal(size=2**length)
            np.testing.assert_allclose(h.action() @ ray, expected @ ray, atol=1e-14)

    def test_real_operator_can_keep_compact_complex_factors_without_complex_ed(self):
        document = chain('spin_half', 4)
        ops = document['local_spaces']['q']['operators']
        ops['mixed_plus'] = {'expression': {'sum': [{'operator': 'x'}, {'operator': 'y'}]}}
        ops['mixed_minus'] = {'matrix': [[0, {'complex': [{'rational': [1, 2]}, {'rational': [1, 2]}]}],
                                  [{'complex': [{'rational': [1, 2]}, {'rational': [-1, 2]}]}, 0]]}
        members = {str(i): {'basis': 's', 'cell': [i]} for i in range(4)}
        document['domains'] = {'whole': {'members': list(members), 'records': [{'id': 'r', 'members': members}]}}
        document['terms'] = [{'id': op, 'domain': 'whole', 'coefficient': 1,
            'operators': [['q', op, str(i)] for i in range(4)]} for op in ('mixed_plus', 'mixed_minus')]
        model = interpret(document)
        h = Hamiltonian(model)
        expected = reference(model)
        self.assertEqual(h.dtype, np.float64)
        self.assertEqual(len(h.products), 2)
        np.testing.assert_array_equal(expected.imag, 0.)
        native = mpo(h.model)
        np.testing.assert_allclose(native_matrix(native), expected, atol=1e-14)
        action, rows = h.sector([[0, 1]]*4, [0], moduli=[2])
        for operator, matrix in ((h.action(), expected), (action, expected[np.ix_(rows, rows)])):
            for dtype in (np.float64, np.complex128):
                vectors = np.random.default_rng(52).normal(size=(len(matrix), 2)).astype(dtype)
                if dtype == np.complex128:
                    vectors *= 1+2j
                actual = operator @ vectors
                self.assertEqual(actual.dtype, dtype)
                np.testing.assert_allclose(actual, matrix @ vectors, atol=1e-14)

    def test_dependent_factorization_cancellation_and_zero_mpo(self):
        document = chain('spin_half', 2)
        ops = document['local_spaces']['q']['operators']
        ops['xz'] = {'expression': {'sum': [{'operator': 'x'}, {'operator': 'z'}]}}
        document['terms'] = [
            {'id': name, 'domain': 'sites', 'coefficient': {'complex': [0, sign]},
             'operators': [['q', name, 'a']]} for name, sign in [('xz', 1), ('x', -1), ('z', -1)]]
        h, matrix, _ = self.check_paths(document)
        self.assertEqual(h.dtype, np.dtype(np.float64))
        np.testing.assert_array_equal(matrix, 0.)

    def test_hermiticity_uses_absolute_local_units_and_no_repair(self):
        document = chain()
        document['terms'] = [{'id': 'field', 'domain': 'sites',
            'coefficient': {'complex': [10**12, {'rational': [1, 10**7]}]},
            'operators': [['q', 'n', 'a']]}]
        with self.assertRaisesRegex(ValueError, 'Hermiticity'):
            Hamiltonian(interpret(document))
        with self.assertRaisesRegex(ValueError, 'Hermiticity'):
            mpo(interpret(document))
        document['terms'][0]['coefficient'] = {'complex': [1, {'rational': [1, 10**12]}]}
        h = Hamiltonian(interpret(document))
        self.assertGreater(h.construction['hermiticity_difference_bound'], 0.)
        np.testing.assert_array_equal(h.action() @ np.eye(8), reference(interpret(document)))
        np.testing.assert_array_equal(native_matrix(mpo(h.model)), reference(h.model))

    def test_action_preserves_small_transitions_and_strided_columns(self):
        document = chain('spin_half', 3)
        tiny = {'rational': [1, 10**14]}
        document['local_spaces']['q']['operators']['nearly_diagonal'] = {
            'matrix': [[1, tiny], [tiny, -1]]}
        document['terms'] = [
            {'id': 'field', 'domain': 'sites', 'coefficient': 1,
             'operators': [['q', 'nearly_diagonal', 'a']]},
            {'id': 'interaction', 'domain': 'bonds', 'coefficient': 2,
             'operators': [['q', 'z', 'a'], ['q', 'z', 'b']]},
            {'id': 'constant', 'domain': 'sites', 'coefficient': 3, 'operators': []}]
        model = interpret(document)
        action = Hamiltonian(model).action()
        exact = reference(model)
        column = action @ np.eye(8)[:, 0]
        # A small physical off-diagonal entry is not a diagonalization tolerance.
        self.assertEqual(column[1], 1e-14)
        random = np.random.default_rng(53)
        for dtype in (np.float64, np.complex128):
            storage = random.normal(size=(8, 6)).astype(dtype)
            if dtype == np.complex128:
                storage += 1j * random.normal(size=storage.shape)
            original = storage.copy()
            columns = storage[:, ::2]
            result = action @ columns
            self.assertEqual(result.dtype, dtype)
            np.testing.assert_allclose(result, exact @ columns, atol=2e-13, rtol=0)
            np.testing.assert_array_equal(storage, original)

    def test_mixed_parity_operators_and_repeated_factor(self):
        document = chain()
        document['local_spaces']['q']['operators']['mixed'] = {'expression': {'sum': [
            {'operator': 'a'}, {'operator': 'n'}]}}
        document['terms'] = [{'id': 'mixed', 'domain': 'bonds', 'coefficient': 1,
            'operators': [['q', 'mixed', 'b'], ['q', 'ad', 'a'], ['q', 'a', 'a']], 'hc': True}]
        self.check_paths(document)

    def test_mixed_dimensions_pairing_and_changed_chain_order(self):
        document = interpretation_test.Composition().mixed_model()
        h, old, _ = self.check_paths(document)
        document['reference_order'] = {'axes': [0], 'basis': ['right', 'middle', 'left']}
        _, new, _ = self.check_paths(document)
        transform = reorder_factors(np.eye(12), h.basis.dimensions, h.basis.parities, (2, 1, 0))
        np.testing.assert_allclose(new, transform @ old @ transform.T, atol=1e-13)
        unsigned = np.eye(12).reshape(2, 3, 2, 12).transpose(2, 1, 0, 3).reshape(12, 12)
        self.assertGreater(np.linalg.norm(new-unsigned @ old @ unsigned.T), 1.)

    def test_joint_charges_and_native_site_order(self):
        document = chain('spinful_fermion', 3)
        document['terms'] += [{'id': 'down', 'domain': 'bonds', 'coefficient': -1,
                              'operators': [['q', 'dd', 'a'], ['q', 'd', 'b']], 'hc': True}]
        charges = [[[0, 0], [1, 0], [0, 1], [1, 1]]]*3
        h, matrix, native = self.check_paths(document, charges=charges)
        for site in native.H_MPO.sites:
            np.testing.assert_array_equal(site.leg.to_qflat(), charges[0])
            np.testing.assert_array_equal(site.JW.to_ndarray(), np.diag([1., -1., -1., 1.]))
            np.testing.assert_array_equal(site.charge_to_JW_signs(site.leg.to_qflat()), [1, -1, -1, 1])
        sector, rows = h.sector(charges, [1, 1])
        self.assertEqual(len(rows), 9)
        np.testing.assert_allclose(sector @ np.eye(len(rows)), matrix[np.ix_(rows, rows)], atol=1e-13)
        action, parity_rows = h.sector([[0, 1, 1, 0]]*3, [1], moduli=[2])
        np.testing.assert_allclose(action @ np.eye(len(parity_rows)),
                                   matrix[np.ix_(parity_rows, parity_rows)], atol=1e-13)

    def test_native_parity_map_is_derived_from_local_tables_not_charge_names(self):
        document = chain('spinful_fermion', 2)
        document['terms'] = [document['terms'][1]]  # Diagonal occupation, all local charges conserved.
        h = Hamiltonian(interpret(document))
        # These two Z2 charges encode parity through the second coordinate.
        tables = [[0, 0], [1, 1], [0, 1], [1, 0]]
        native = mpo(h.model, charges=[tables]*2, moduli=[2, 2])
        for site in native.H_MPO.sites:
            np.testing.assert_array_equal(site.charge_to_JW_signs(site.leg.to_qflat()), [1, -1, -1, 1])
        spinless = Hamiltonian(interpret(chain(length=2)))
        for charges, moduli in (([[0, 1]]*2, [3]), ([[1, 0]]*2, [1])):
            native = mpo(spinless.model, charges=charges, moduli=moduli)
            self.assertTrue(all(not hasattr(site, 'charge_to_JW_parity') for site in native.H_MPO.sites))

    def test_spin_charge_cancellation_is_not_termwise_rejection(self):
        document = chain('spin_half', 4)
        document['terms'] = [{'id': a, 'domain': 'bonds', 'coefficient': 1,
            'operators': [['q', a, 'a'], ['q', a, 'b']]} for a in ('x', 'y')]
        h, matrix, _ = self.check_paths(document, charges=[[1, -1]]*4)
        sector, rows = h.sector([[1, -1]]*4, [0])
        np.testing.assert_allclose(sector @ np.eye(len(rows)), matrix[np.ix_(rows, rows)], atol=1e-13)
        document['terms'].pop()
        invalid = Hamiltonian(interpret(document))
        with self.assertRaisesRegex(ValueError, 'does not conserve'):
            invalid.sector([[1, -1]]*4, [0])
        with self.assertRaisesRegex(ValueError, 'does not conserve'):
            mpo(invalid.model, charges=[[1, -1]]*4)

    def test_cyclic_charge_representatives_agree_in_ed_and_native_mpo(self):
        h, matrix, native = self.check_paths(chain('boson', 2, cutoff=2),
            charges=[[0, 1, 2], [-2, -1, 0]], moduli=[2])
        for site in native.H_MPO.sites:
            np.testing.assert_array_equal(site.leg.to_qflat(), [[0], [1], [0]])
        action, rows = h.sector([[0, 1, 2], [-2, -1, 0]], [3], moduli=[2])
        np.testing.assert_allclose(action @ np.eye(len(rows)), matrix[np.ix_(rows, rows)], atol=1e-13)
        with self.assertRaisesRegex(ValueError, 'sector is empty'):
            h.sector([[0, 1, 2]]*2, [5])

    def test_sector_above_int64_does_not_expand_the_ambient_space(self):
        model = interpret(chain(length=70))
        with patch.object(model, 'matrix', side_effect=AssertionError('no global matrix')):
            h = Hamiltonian(model)
            action, rows = h.sector([[0, 1]]*70, [1])
        self.assertEqual(rows.dtype, np.dtype(object))
        self.assertEqual(len(rows), 70)
        expected = np.diag(np.full(70, 2/7.))
        expected += np.diag(np.full(69, -.6), 1)+np.diag(np.full(69, -.6), -1)
        np.testing.assert_allclose(action @ np.eye(70), expected, atol=1e-13)


class ExactChargeSupport(unittest.TestCase):
    def test_compiled_and_no_compiler_paths_preserve_exact_physical_support(self):
        import sys
        from autotqft.numerical import hamiltonian
        rng = np.random.default_rng(528)
        documents = [chain('spinless_fermion', 6), chain('boson', 5, cutoff=2)]
        mixed = chain('hardcore_boson', 3)
        mixed['local_spaces']['r'] = standard_local_space('boson', cutoff=2)
        mixed['lattice']['basis'].append({'id': 'b', 'position': [{'rational': [1, 2]}]})
        mixed['assignment']['b'] = 'r'
        documents.append(mixed)
        with patch.object(hamiltonian, '_COMPILED_CHARGE_SUPPORT_MIN_ROWS', 0):
            for document in documents:
                document['terms'] = [document['terms'][1]]
                h = Hamiltonian(interpret(document))
                digits = np.array(list(np.ndindex(*h.basis.dimensions)))
                full_action = h.action() @ np.ones(h.basis.dimension)
                for moduli in ([1], [1, 2], [3, 5], [1, 1, 7]):
                    for trial in range(4):
                        with self.subTest(dimensions=h.basis.dimensions, moduli=moduli, trial=trial):
                            tables = [rng.integers(-4, 5, (d, len(moduli))) for d in h.basis.dimensions]
                            # Repeated charge labels still label distinct physical states.
                            tables[0][:] = tables[0][0]
                            total = sum(table[digits[:, i]] for i, table in enumerate(tables))
                            target = total[int(rng.integers(len(total)))].copy()
                            valid = np.ones(len(digits), bool)
                            for j, modulus in enumerate(moduli):
                                if modulus == 1:
                                    valid &= total[:, j] == target[j]
                                else:
                                    target[j] -= 4*modulus
                                    valid &= (total[:, j]-target[j]) % modulus == 0
                            expected = np.flatnonzero(valid)
                            selection = {'charges': [t.tolist() for t in tables],
                                         'target': target.tolist(), 'moduli': moduli}
                            action, compiled = h.sector(**selection)
                            np.testing.assert_array_equal(compiled, expected)
                            self.assertFalse(compiled.flags.writeable)
                            np.testing.assert_allclose(action @ np.ones(len(compiled)),
                                                       full_action[expected], atol=1e-13)
                            with patch.object(hamiltonian, '_compiled_charge_support', None), \
                                 patch.dict(sys.modules, {'numba': None}):
                                fallback_action, fallback = h.sector(**selection)
                            np.testing.assert_array_equal(fallback, expected)
                            np.testing.assert_array_equal(fallback_action @ np.ones(len(fallback)),
                                                          action @ np.ones(len(compiled)))

    def test_native_index_boundary_large_charge_labels_and_empty_support(self):
        from autotqft.numerical import hamiltonian
        with patch.object(hamiltonian, '_COMPILED_CHARGE_SUPPORT_MIN_ROWS', 0):
            for length in (63, 64, 70):
                document = chain(length=length)
                document['terms'] = [document['terms'][1]]
                h = Hamiltonian(interpret(document))
                charges = [[0, 1]]*length
                if length == 63:
                    _, rows = h.sector(charges, [1])
                    self.assertEqual(rows.dtype, np.int64)
                else:
                    with patch.object(hamiltonian, '_compile_charge_support',
                                      side_effect=AssertionError('native integer overflow')), \
                         patch.object(hamiltonian, '_compiled_charge_support', None):
                        _, rows = h.sector(charges, [1])
                    self.assertEqual(rows.dtype, object)
                self.assertEqual(rows.tolist(), [1 << i for i in range(length)])
                self.assertFalse(rows.flags.writeable)
                _, full = h.sector(charges, [length])
                self.assertEqual(full.tolist(), [(1 << length)-1])
            h = Hamiltonian(interpret(chain(length=4)))
            large = 2**63
            _, rows = h.sector(np.array([[0, large]]*4, dtype=np.uint64), [2*large])
            self.assertEqual(rows.tolist(), [3, 5, 6, 9, 10, 12])
            for moduli in ([1], [3]):
                with patch.object(hamiltonian, '_compile_charge_support',
                                  side_effect=AssertionError('empty support compiled')):
                    with self.assertRaisesRegex(ValueError, 'sector is empty'):
                        h.sector([[0, 0]]*4, [1], moduli=moduli)

    def test_many_local_conditions_do_not_expand_unrelated_charge_targets(self):
        from autotqft.numerical import hamiltonian
        n = 70
        document = chain(length=n)
        document['terms'] = [document['terms'][1]]
        h = Hamiltonian(interpret(document))
        charges = np.stack([np.zeros((n,n),int),np.eye(n,dtype=int)],axis=1).tolist()
        target = [i % 2 for i in range(n)]
        calls = 0
        reduce = hamiltonian._reduce_charge
        def bounded(values, moduli):
            nonlocal calls
            calls += 1
            # Stop a reintroduced exponential expansion before this regression
            # control itself consumes unbounded memory. No walltime criterion.
            self.assertLess(calls,10000)
            return reduce(values,moduli)
        with patch.object(hamiltonian,'_reduce_charge',side_effect=bounded):
            action, rows = h.sector(charges,target)
        self.assertEqual(rows.tolist(),[int(''.join(map(str,target)),2)])
        np.testing.assert_allclose(action @ np.ones(1),[sum(target)*2/7.],atol=1e-13)

    def test_target_bounds_preserve_exhaustive_mixed_charge_supports(self):
        rng = np.random.default_rng(472)
        for family, length, options in [('spinless_fermion',6,{}),('boson',4,{'cutoff':2})]:
            document = chain(family,length,**options)
            document['terms'] = [document['terms'][1]]
            h = Hamiltonian(interpret(document))
            digits = np.array(list(np.ndindex(*h.basis.dimensions)))
            diagonal = digits.sum(axis=1)*2/7.
            for moduli in ([1,1],[2,3],[1,2,5]):
                for _ in range(6):
                    tables = [rng.integers(-4,5,(d,len(moduli))) for d in h.basis.dimensions]
                    total = sum(tab[digits[:,i]] for i,tab in enumerate(tables))
                    target = total[int(rng.integers(len(total)))].copy()
                    for j,m in enumerate(moduli):
                        if m>1:
                            total[:,j] %= m
                            target[j] += 3*m  # Equivalent, noncanonical representative.
                    required = [int(t if m==1 else t % m) for t,m in zip(target,moduli)]
                    expected = np.flatnonzero(np.all(total==required,axis=1))
                    action, rows = h.sector([t.tolist() for t in tables],target.tolist(),moduli=moduli)
                    np.testing.assert_array_equal(rows,expected)
                    np.testing.assert_allclose(action @ np.ones(len(rows)),diagonal[rows],atol=1e-13)
                    # Redundant equations must not change the physical support.
                    redundant = [np.column_stack([t,t[:,0]]).tolist() for t in tables]
                    _, repeated = h.sector(redundant,[*target.tolist(),int(target[0])],
                                           moduli=[*moduli,moduli[0]])
                    np.testing.assert_array_equal(repeated,expected)
            for modulus in (1,2,7):
                with self.assertRaisesRegex(ValueError,'sector is empty'):
                    h.sector([[0]*d for d in h.basis.dimensions],[1],moduli=[modulus])
            with self.assertRaisesRegex(ValueError,'sector is empty'):
                # Both component ranges contain their targets, but the joint
                # equations disagree. Bounds alone cannot accept this sector.
                h.sector([[[s,s] for s in range(d)] for d in h.basis.dimensions],[1,2])


class NativeMPOConstruction(unittest.TestCase):
    def test_hermitian_method_premise_is_independent_of_real_complex_storage(self):
        # The physical contract can describe all four cases. Only the two
        # Hermitian ones belong to the current ED/DMRG construction path.
        for operator, coefficient, hermitian, dtype in (
                ('z', 1, True, np.float64),
                ('y', 1, True, np.complex128),
                ('plus', 1, False, np.float64),
                ('z', {'complex': [0, 1]}, False, np.complex128)):
            with self.subTest(operator=operator, coefficient=coefficient):
                document = chain('spin_half', length=2)
                document['terms'] = [{'id': 'field', 'domain': 'sites',
                    'coefficient': coefficient, 'operators': [['q', operator, 'a']]}]
                unchanged = deepcopy(document)
                model = interpret(document)
                expected = reference(model)
                defect = np.linalg.norm(expected-expected.conj().T, 2)
                self.assertEqual(defect == 0., hermitian)
                if hermitian:
                    compiled, native = Hamiltonian(model), mpo(model)
                    self.assertEqual(compiled.dtype, np.dtype(dtype))
                    self.assertEqual(native.H_MPO.dtype, np.dtype(dtype))
                    np.testing.assert_array_equal(compiled.action() @ np.eye(len(expected)), expected)
                    np.testing.assert_array_equal(native_matrix(native), expected)
                else:
                    for build in (Hamiltonian, mpo):
                        with self.assertRaisesRegex(ValueError, 'Hermiticity for the current ED/DMRG methods'):
                            build(model)
                self.assertEqual(document, unchanged)
                np.testing.assert_array_equal(reference(model), expected)

    def test_local_adjoint_defect_is_not_normalized_by_a_real_energy_shift(self):
        for background in (0, 10**12):
            with self.subTest(background=background):
                document = chain('spin_half', length=4)
                # A single physical defect, beside a separate extensive real
                # energy shift; do not normalize away the construction check.
                document['domains']['defect'] = {'members': ['a'], 'records': [
                    {'id': 'r', 'members': {'a': {'basis': 's', 'cell': [0]}}}]}
                document['terms'] = [
                    {'id': 'z', 'domain': 'sites', 'coefficient': 1,
                     'operators': [['q', 'z', 'a']]},
                    {'id': 'background', 'domain': 'sites', 'coefficient': background, 'operators': []},
                    {'id': 'imaginary', 'domain': 'defect',
                     'coefficient': {'complex': [0, {'rational': [1, 10**7]}]},
                     'operators': [['q', 'z', 'a']]}]
                model = interpret(document)
                matrix = reference(model)
                self.assertAlmostEqual(np.linalg.norm(matrix-matrix.conj().T, 2), 1e-7, places=15)
                for build in (Hamiltonian, mpo):
                    with self.assertRaisesRegex(ValueError, 'Hermiticity for the current ED/DMRG methods'):
                        build(model)

    def test_mpo_constructs_without_ed_action_or_global_realness_proof(self):
        model = interpret(chain(length=4))
        expected = reference(model)
        with patch.object(Hamiltonian, '__init__', side_effect=AssertionError('no ED construction')), \
             patch.object(model, 'matrix', side_effect=AssertionError('no global matrix')), \
             patch('autotqft.numerical.hamiltonian._zero_operator',
                   side_effect=AssertionError('ordinary Hermitian terms need no global proof')):
            native = mpo(model, charges=[[0, 1]]*4)
        self.assertEqual(native.H_MPO.dtype, np.dtype(np.float64))
        np.testing.assert_allclose(native_matrix(native), expected, atol=1e-14, rtol=0)

    def test_exactly_real_native_buffers_convert_without_changing_charge_or_values(self):
        from tenpy.models.model import MPOModel
        from tenpy.networks.mpo import MPO
        from autotqft.numerical.hamiltonian import _real_storage

        native = mpo(interpret(chain(length=4)), charges=[[0, 1]]*4)
        original = native.H_MPO
        self.assertIs(_real_storage(original), original)
        promoted = MPO(original.sites, [w.astype(np.complex128) for w in original._W],
            original.bc, IdL=original.IdL, IdR=original.IdR,
            max_range=original.max_range, mps_unit_cell_width=original.unit_cell_width)
        converted = _real_storage(promoted)
        self.assertEqual(converted.dtype, np.dtype(np.float64))
        self.assertEqual(promoted.dtype, np.dtype(np.complex128))
        for name in ('bc', 'IdL', 'IdR', 'chi', 'max_range', 'explicit_plus_hc', 'unit_cell_width'):
            self.assertEqual(getattr(converted, name), getattr(original, name))
        for old, new, source in zip(original._W, converted._W, promoted._W):
            self.assertEqual(new.dtype, np.dtype(np.float64))
            np.testing.assert_array_equal(new.to_ndarray(), old.to_ndarray())
            np.testing.assert_array_equal(source.to_ndarray(), old.to_ndarray())
            for old_leg, new_leg in zip(old.legs, new.legs):
                old_leg.test_equal(new_leg)
            self.assertFalse(any(np.shares_memory(a, b) for a in new._data for b in source._data))
        np.testing.assert_array_equal(native_matrix(MPOModel(native.lat, converted)), native_matrix(native))

    def test_real_hamiltonian_does_not_authorize_real_parts_of_complex_mpo_tensors(self):
        from tenpy.models.lattice import TrivialLattice
        from tenpy.models.model import MPOModel
        from tenpy.networks.mpo import MPO, MPOGraph
        from tenpy.networks.site import SpinHalfSite
        from tenpy.networks.terms import TermList
        from autotqft.numerical.hamiltonian import _real_storage

        sites = [SpinHalfSite(conserve=None)]*4
        lattice = TrivialLattice(sites, bc_MPS='finite', bc='open')
        matrices = []
        for terms in ((('Sx', 'Sx', 1.), ('Sy', 'Sy', 1.), ('Sz', 'Sz', .7)),
                      (('Sp', 'Sm', .5), ('Sm', 'Sp', .5), ('Sz', 'Sz', .7))):
            entries = [[(left, i), (right, i+1)] for i in range(3) for left, right, _ in terms]
            strengths = [c for i in range(3) for _, _, c in terms]
            operator = MPOGraph.from_term_list(TermList(entries, strengths), sites, 'finite',
                                               unit_cell_width=4).build_MPO()
            self.assertIs(_real_storage(operator), operator)
            matrices.append(native_matrix(MPOModel(lattice, operator)))
            if operator.dtype.kind == 'c':
                # This is a native, ordinary XXZ representation of a real H.
                # Applying real() tensor by tensor would delete the Sy Sy term.
                wrong = MPO(sites, [w.unary_blockwise(np.real) for w in operator._W],
                            'finite', IdL=operator.IdL, IdR=operator.IdR, mps_unit_cell_width=4)
                self.assertGreater(np.linalg.norm(native_matrix(MPOModel(lattice, wrong))-matrices[-1]), 1.)
            else:
                self.assertEqual(operator.dtype, np.dtype(np.float64))
        np.testing.assert_array_equal(matrices[0].imag, 0.)
        np.testing.assert_array_equal(matrices[0], matrices[1])


class EDSectors(unittest.TestCase):
    """Full independent matrices versus immutable matrix-free sector action."""

    def test_diagonal_sector_includes_scalar_shift_for_many_rows(self):
        length, particles = 18, 9
        document = chain(length=length)
        document['terms'] = document['terms'][1:] + [
            {'id': 'constant', 'domain': 'sites', 'coefficient': {'rational': [-5, 13]},
             'operators': []}]
        action, rows = Hamiltonian(interpret(document)).sector([[0, 1]]*length, [particles])
        self.assertEqual(len(rows), math.comb(length, particles))
        # Independent occupation-basis energies for chemical potential,
        # nearest-neighbor density interaction and a scalar energy shift.
        energies = np.array([particles*2/7 + (int(row) & (int(row) >> 1)).bit_count()/11
                             - length*5/13 for row in rows], np.float64)
        rng = np.random.default_rng(105)
        for dtype in (np.float64, np.complex128):
            storage = rng.normal(size=(len(rows), 4)).astype(dtype)
            if dtype == np.complex128:
                storage += 1j*rng.normal(size=storage.shape)
            original = storage.copy()
            for columns in (storage[:, 0], storage[:, ::2]):
                expected = energies*columns if columns.ndim == 1 else energies[:, None]*columns
                actual = action @ columns
                self.assertEqual(actual.dtype, dtype)
                np.testing.assert_allclose(actual, expected, atol=3e-13, rtol=0)
            np.testing.assert_array_equal(storage, original)

    def test_sector_columns_for_finite_spaces_and_simultaneous_charges(self):
        cases = [
            (chain('spinless_fermion', 4), [[0, 1]]*4, [2], None),
            (chain('hardcore_boson', 4), [[0, 1]]*4, [2], None),
            (chain('boson', 3, cutoff=2), [[0, 1, 2]]*3, [3], None),
            (chain('spin_half', 4), [[1, -1]]*4, [0], None),
            (chain('spin_one', 3), [[-2, 0, 2]]*3, [0], None),
            (chain('spin_three_half', 2), [[-3, -1, 1, 3]]*2, [0], None),
            (chain('spin', 2, twice_spin=5), [[-5, -3, -1, 1, 3, 5]]*2, [0], None),
            (chain('boson', 2, cutoff=2), [[0, 1, 2], [-2, -1, 0]], [3], [2])]
        joint = chain('spinful_fermion', 3)
        joint['terms'].append({'id': 'down', 'domain': 'bonds',
            'coefficient': {'complex': [-1, {'rational': [1, 7]}]},
            'operators': [['q', 'dd', 'a'], ['q', 'd', 'b']], 'hc': True})
        cases.append((joint, [[[0, 0], [1, 0], [0, 1], [1, 1]]]*3, [1, 1], None))
        for document, charges, target, moduli in cases:
            with self.subTest(local_dimension=len(charges[0]), target=target, moduli=moduli):
                model = interpret(document)
                h = Hamiltonian(model)
                action, rows = h.sector(charges, target, moduli=moduli)
                matrix = reference(model)[np.ix_(rows, rows)]
                self.assertFalse(rows.flags.writeable)
                np.testing.assert_allclose(action @ np.eye(len(rows)), matrix, atol=2e-13, rtol=0)
                for dtype in (np.float64, np.complex128):
                    storage = np.random.default_rng(103).normal(size=(len(rows), 6)).astype(dtype)
                    if dtype == np.complex128:
                        storage += 1j*np.random.default_rng(104).normal(size=storage.shape)
                    original = storage.copy()
                    for _ in range(2):
                        np.testing.assert_allclose(action @ storage[:, ::2], matrix @ storage[:, ::2],
                                                   atol=3e-13, rtol=0)
                    np.testing.assert_array_equal(storage, original)

    def test_conservation_is_established_before_returning_the_action(self):
        document = chain('spin_half', 4)
        document['terms'] = [{'id': a, 'domain': 'bonds', 'coefficient': 1,
            'operators': [['q', a, 'a'], ['q', a, 'b']]} for a in ('x', 'y')]
        model = interpret(document)
        action, rows = Hamiltonian(model).sector([[1, -1]]*4, [0])
        matrix = reference(model)[np.ix_(rows, rows)]
        np.testing.assert_allclose(action @ np.eye(len(rows)), matrix, atol=1e-14, rtol=0)
        document['terms'].pop()
        with self.assertRaisesRegex(ValueError, 'does not conserve'):
            Hamiltonian(interpret(document)).sector([[1, -1]]*4, [0])


class SolveComposition(unittest.TestCase):
    def test_physical_regions_survive_ed_dmrg_files_and_changed_chain_orders(self):
        from tenpy.networks.mps import MPS
        from autotqft.numerical.entanglement import entropy_subtraction
        path = Path(__file__).resolve().parents[3]/'harness/contracts/examples/lattice-v2/square-fermion.json'
        physical_regions = [[((0, 0), 'A')], [((1, 0), 'A')], [((0, 1), 'A')]]
        physical_cut = [((0, 0), 'A'), ((1, 1), 'A')]
        observations = []
        for axes in ([1, 0], [0, 1]):
            with self.subTest(axes=axes), tempfile.TemporaryDirectory() as temp:
                document = load(path)
                document['reference_order'] = {'axes': axes, 'basis': ['A']}
                h = Hamiltonian(interpret(document))
                native = mpo(h.model, charges=[[0, 1]]*6)
                action, rows = h.sector([[0, 1]]*6, [2])
                exact_energy, exact_vectors = np.linalg.eigh(reference(h.model)[np.ix_(rows, rows)])
                np.testing.assert_allclose(action @ exact_vectors[:, 0],
                    exact_energy[0]*exact_vectors[:, 0], atol=1e-12, rtol=0)
                initial = MPS.from_product_state(native.H_MPO.sites, [1, 0, 0, 1, 0, 0],
                    bc='finite', dtype=native.H_MPO.dtype, unit_cell_width=1)
                energy, state, _ = mps.solve(native, initial, options={
                    'mixer': True, 'max_sweeps': 16, 'max_E_err': 1e-12,
                    'max_S_err': 1e-10, 'trunc_params': {'chi_max': 8, 'svd_min': 1e-13}})
                self.assertLess(abs(energy-exact_energy[0]), 1e-9)
                mps.save(Path(temp)/'state.h5', state, h.basis)
                vectors.save(Path(temp)/'vectors.npz', exact_vectors[:, :1], h.basis, indices=rows)
                restored, basis = mps.load(Path(temp)/'state.h5')
                columns, ed_basis, indices = vectors.load(Path(temp)/'vectors.npz')
                self.assertEqual(basis, ed_basis)
                expected = vectors.entropy(columns, ed_basis,
                    region=ed_basis.indices(physical_cut), indices=indices)['states'][0]['entropy_nats']
                measured = mps.entropy(restored, basis, region=basis.indices(physical_cut))['entropy_nats']
                self.assertLess(abs(measured-expected), 1e-8)
                moved, moved_basis, _ = mps.reorder(restored, basis, (5, 0, 3, 1, 4, 2),
                    trunc_params={'chi_max': None, 'svd_min': None, 'trunc_cut': None})
                new_indices = moved_basis.indices(physical_cut)
                self.assertNotEqual(set(new_indices), set(basis.indices(physical_cut)))
                self.assertLess(abs(mps.entropy(moved, moved_basis, region=new_indices)['entropy_nats']
                                    - expected), 1e-8)
                # Qualify the seven region contractions/subtraction, not the
                # physical suitability of a six-site sample for TEE.
                before = entropy_subtraction(lambda r: vectors.entropy(columns, ed_basis,
                    region=r, indices=indices)['states'][0]['entropy_nats'],
                    regions=[ed_basis.indices(r) for r in physical_regions])
                after = entropy_subtraction(lambda r: mps.entropy(moved, moved_basis,
                    region=r)['entropy_nats'], regions=[moved_basis.indices(r) for r in physical_regions])
                self.assertLess(abs(before['gamma_finite_nats']-after['gamma_finite_nats']), 1e-8)
                observations.append((energy, expected, before['gamma_finite_nats']))
        np.testing.assert_allclose(observations[0], observations[1], atol=1e-8, rtol=0)

    def test_long_finite_mpo_does_not_turn_chain_length_into_ring_width(self):
        from scipy.linalg import eigh
        from tenpy.networks.mps import MPS
        from autotqft.numerical.basis import ProductBasis
        length = 20
        for periodic in (False, True):
            with self.subTest(periodic=periodic):
                document = chain(length=length)
                document['terms'] = document['terms'][:2]  # Independent free-fermion reference.
                document['instance']['periodic'] = [periodic]
                hopping = -.6
                if periodic:
                    # A nondegenerate complex ring also checks that finite MPO
                    # ends do not silently drop physical periodic couplings.
                    hopping += .14j
                    document['terms'][0]['coefficient'] = {'complex': [
                        {'rational': [-3, 5]}, {'rational': [7, 50]}]}
                physical = interpret(document)
                native = mpo(physical, charges=[[0, 1]]*length)
                initial = MPS.from_product_state(native.H_MPO.sites,
                    [int(i in (0, length//2)) for i in range(length)], bc='finite',
                    dtype=native.H_MPO.dtype, unit_cell_width=1)
                energy, state, record = mps.solve(native, initial, options={
                    'trunc_params': {'chi_max': 8}, 'max_sweeps': 16, 'min_sweeps': 4,
                    'mixer': True, 'max_E_err': 1e-12, 'max_S_err': 1e-10})
                one_body = np.diag(np.full(length, 2/7)).astype(native.H_MPO.dtype)
                for i in range(length if periodic else length-1):
                    j = (i+1) % length
                    one_body[i, j] = hopping
                    one_body[j, i] = np.conjugate(hopping)
                energies, orbitals = eigh(one_body)
                self.assertLess(abs(energy-sum(energies[:2])), 1e-10)
                self.assertEqual(record['physical_charge'], [2])
                # Entanglement from occupied one-body orbitals, no many-body ket.
                occupied = orbitals[:10, :2]
                occupations = eigh(occupied @ occupied.conj().T, eigvals_only=True)
                occupations = occupations[(occupations > 1e-14) & (occupations < 1-1e-14)]
                expected = -sum(occupations*np.log(occupations)+(1-occupations)*np.log1p(-occupations))
                observed = mps.entropy(state, ProductBasis.from_model(physical), region=list(range(10)))
                self.assertLess(abs(observed['entropy_nats']-expected), 1e-8)

    def test_native_dmrg_from_constructed_charge_mpo_and_saved_measurement(self):
        from tenpy.networks.mps import MPS
        from tenpy.linalg import np_conserved as npc
        document = chain(length=6)
        document['terms'][0]['coefficient'] = {'complex': [-1, {'rational': [1, 5]}]}
        h = Hamiltonian(interpret(document))
        native = mpo(h.model, charges=[[0, 1]]*6)
        initial = MPS.from_product_state(native.H_MPO.sites, [0, 1]*3, bc='finite',
                                        dtype=native.H_MPO.dtype, unit_cell_width=6)
        action, rows = h.sector([[0, 1]]*6, [3])
        reference_matrix = reference(interpret(document))[np.ix_(rows, rows)]
        exact_energy, exact_vectors = np.linalg.eigh(reference_matrix)
        energy, state, _ = mps.solve(native, initial, options={'mixer': True, 'max_sweeps': 12,
            'max_E_err': 1e-11, 'max_S_err': 1e-9, 'max_N_for_ED': 4,
            'trunc_params': {'chi_max': 12, 'svd_min': 1e-13}})
        self.assertLess(abs(energy-exact_energy[0]), 1e-9)
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)/'state.h5'
            mps.save(path, state, h.basis)
            restored, basis = mps.load(path)
            # Exercise the actual compiler -> solver -> file -> measurement
            # path. Native-site-only fixtures did not catch the missing map.
            with patch.object(npc.Array, 'to_ndarray', side_effect=AssertionError('charge metadata suffice')), \
                 patch.object(MPS, 'test_sanity', side_effect=AssertionError('already loaded native state')):
                for cut in (1, 2, 3):
                    actual = mps.entropy(restored, basis, region=list(range(cut, 6)))
                    expected = vectors.entropy(exact_vectors[:, :1], basis,
                        region=list(range(cut, 6)), indices=rows)['states'][0]
                    self.assertEqual(actual['method'], 'bond')
                    self.assertNotIn('rearrangement', actual)
                    self.assertAlmostEqual(actual['entropy_nats'], expected['entropy_nats'], places=8)
                self.assertEqual(mps.parity(restored, basis)['odd_weight'], 1.)
            for region in ([1, 2], [1, 2, 3], [0, 2, 4]):
                measured = mps.entropy(restored, basis, region=region)
                direct = vectors.entropy(exact_vectors[:, :1], h.basis, region=region, indices=rows)
                self.assertLess(abs(measured['entropy_nats']-direct['states'][0]['entropy_nats']), 1e-8)
        np.testing.assert_allclose(action @ exact_vectors[:, 0],
                                   exact_energy[0]*exact_vectors[:, 0], atol=1e-12)

    def test_standard_ed_from_constructed_action_save_and_measure(self):
        from petsc4py import PETSc
        document = chain(length=7)
        complex_runtime = np.dtype(PETSc.ScalarType).kind == 'c'
        if complex_runtime:
            document['terms'][0]['coefficient'] = {'complex': [-1, {'rational': [1, 7]}]}
        h = Hamiltonian(interpret(document))
        action, rows = h.sector([[0, 1]]*7, [3])
        small = reference(interpret(document))[np.ix_(rows, rows)]
        exact_energy, exact_vectors = np.linalg.eigh(small)
        energies, states, diagnostics = ed.solve(action, 3, method='gd', residual_tolerance=1e-10)
        np.testing.assert_allclose(energies, exact_energy[:3], atol=1e-9, rtol=0)
        self.assertLess(np.linalg.norm(states @ states.conj().T-
            exact_vectors[:, :3] @ exact_vectors[:, :3].conj().T), 1e-8)
        self.assertTrue(all(diagnostics['residual_tolerance_met']))
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)/'vectors.npz'
            vectors.save(path, states, h.basis, indices=rows)
            restored, basis, support = vectors.load(path)
            measured = vectors.entropy(restored[:, :1], basis, region=[0, 2], indices=support)
            direct = vectors.entropy(exact_vectors[:, :1], basis, region=[0, 2], indices=rows)
        self.assertLess(abs(measured['states'][0]['entropy_nats']-direct['states'][0]['entropy_nats']), 1e-8)


if __name__ == '__main__':
    unittest.main()
