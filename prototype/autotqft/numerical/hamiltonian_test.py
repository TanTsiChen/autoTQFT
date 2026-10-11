"""Independent ED matrix elements, symmetry blocks and solve/measurement paths."""
from copy import deepcopy
from pathlib import Path
import math
import tempfile
import unittest
from unittest.mock import patch
import numpy as np
import sympy as sp
from autotqft.lattice import interpret, load, interpretation_test
from autotqft.lattice.operators import standard_local_space
from autotqft.lattice.interpretation_test import square_source
from autotqft.numerical.basis import reorder_factors
from autotqft.numerical.hamiltonian import Hamiltonian
from autotqft.numerical import ed, vectors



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


class Construction(unittest.TestCase):
    def check_paths(self, document):
        exact = interpret(document)
        h = Hamiltonian(exact)
        matrix = reference(exact)
        eye = np.eye(len(matrix), dtype=h.dtype)
        np.testing.assert_allclose(h.action() @ eye, matrix, atol=2e-12, rtol=0)
        random = np.random.default_rng(21)
        ray = random.normal(size=len(matrix))+1j*random.normal(size=len(matrix))
        np.testing.assert_allclose(h.action() @ ray, matrix @ ray, atol=3e-12, rtol=0)
        return h, matrix

    def test_seven_local_spaces_and_general_spin(self):
        for family, options in [
                ('spinless_fermion', {}), ('spinful_fermion', {}), ('hardcore_boson', {}),
                ('boson', {'cutoff': 2}), ('spin_half', {}), ('spin_one', {}),
                ('spin_three_half', {}), ('spin', {'twice_spin': 5})]:
            with self.subTest(family=family):
                self.check_paths(chain(family, length=2, **options))

    def test_complex_fermion_source_and_twisted_boundary(self):
        path = Path(__file__).resolve().parents[3]/'harness/contracts/examples/lattice-v2/square-fermion.json'
        for twist in (False, True):
            document = load(path)
            if twist:
                document['boundary'] = {'F': [
                    {'unitary': [[1, 0], [0, {'complex': [0, 1]}]]},
                    {'unitary': [[1, 0], [0, 1]]}]}
            model = interpret(document)
            h, matrix = self.check_paths(document)
            basis = list(model.full_basis())
            positions = {state: i for i, state in enumerate(basis)}
            independent = np.zeros_like(matrix)
            for j, state in enumerate(basis):
                for new, value in square_source(state, twist=twist).items():
                    independent[positions[new], j] = complex(value.evalf())
            np.testing.assert_allclose(matrix, independent, atol=2e-12, rtol=0)
            self.assertEqual(h.dtype, np.dtype(np.complex128))

    def test_yy_is_real_and_local_imaginary_term_is_not_hidden(self):
        document = chain('spin_half', 3)
        document['terms'] = [{'id': 'yy', 'domain': 'bonds', 'coefficient': 1,
                             'operators': [['q', 'y', 'a'], ['q', 'y', 'b']]}]
        h, _ = self.check_paths(document)
        self.assertEqual(h.dtype, np.dtype(np.float64))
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

    def test_compact_complex_products_match_direct_tensor_action(self):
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
        action, rows = h.sector([[0, 1]]*4, [0], moduli=[2])
        for operator, matrix in ((h.action(), expected), (action, expected[np.ix_(rows, rows)])):
            for dtype in (np.float64, np.complex128):
                vectors = np.random.default_rng(52).normal(size=(len(matrix), 2)).astype(dtype)
                if dtype == np.complex128:
                    vectors *= 1+2j
                actual = operator @ vectors
                self.assertEqual(actual.dtype, dtype)
                np.testing.assert_allclose(actual, matrix @ vectors, atol=1e-14)

    def test_dependent_factorization_cancellation_and_zero_action(self):
        document = chain('spin_half', 2)
        ops = document['local_spaces']['q']['operators']
        ops['xz'] = {'expression': {'sum': [{'operator': 'x'}, {'operator': 'z'}]}}
        document['terms'] = [
            {'id': name, 'domain': 'sites', 'coefficient': {'complex': [0, sign]},
             'operators': [['q', name, 'a']]} for name, sign in [('xz', 1), ('x', -1), ('z', -1)]]
        h, matrix = self.check_paths(document)
        self.assertEqual(h.dtype, np.dtype(np.float64))
        np.testing.assert_array_equal(matrix, 0.)

    def test_hermiticity_uses_absolute_local_units_and_no_repair(self):
        document = chain()
        document['terms'] = [{'id': 'field', 'domain': 'sites',
            'coefficient': {'complex': [10**12, {'rational': [1, 10**7]}]},
            'operators': [['q', 'n', 'a']]}]
        with self.assertRaisesRegex(ValueError, 'Hermiticity'):
            Hamiltonian(interpret(document))
        document['terms'][0]['coefficient'] = {'complex': [1, {'rational': [1, 10**12]}]}
        h = Hamiltonian(interpret(document))
        self.assertGreater(h.construction['hermiticity_difference_bound'], 0.)
        np.testing.assert_array_equal(h.action() @ np.eye(8), reference(interpret(document)))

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
        h, old = self.check_paths(document)
        document['reference_order'] = {'axes': [0], 'basis': ['right', 'middle', 'left']}
        _, new = self.check_paths(document)
        transform = reorder_factors(np.eye(12), h.basis.dimensions, h.basis.parities, (2, 1, 0))
        np.testing.assert_allclose(new, transform @ old @ transform.T, atol=1e-13)
        unsigned = np.eye(12).reshape(2, 3, 2, 12).transpose(2, 1, 0, 3).reshape(12, 12)
        self.assertGreater(np.linalg.norm(new-unsigned @ old @ unsigned.T), 1.)

    def test_joint_charges_and_parity(self):
        document = chain('spinful_fermion', 3)
        document['terms'] += [{'id': 'down', 'domain': 'bonds', 'coefficient': -1,
                              'operators': [['q', 'dd', 'a'], ['q', 'd', 'b']], 'hc': True}]
        charges = [[[0, 0], [1, 0], [0, 1], [1, 1]]]*3
        h, matrix = self.check_paths(document)
        sector, rows = h.sector(charges, [1, 1])
        self.assertEqual(len(rows), 9)
        np.testing.assert_allclose(sector @ np.eye(len(rows)), matrix[np.ix_(rows, rows)], atol=1e-13)
        action, parity_rows = h.sector([[0, 1, 1, 0]]*3, [1], moduli=[2])
        np.testing.assert_allclose(action @ np.eye(len(parity_rows)),
                                   matrix[np.ix_(parity_rows, parity_rows)], atol=1e-13)


    def test_spin_charge_cancellation_is_not_termwise_rejection(self):
        document = chain('spin_half', 4)
        document['terms'] = [{'id': a, 'domain': 'bonds', 'coefficient': 1,
            'operators': [['q', a, 'a'], ['q', a, 'b']]} for a in ('x', 'y')]
        h, matrix = self.check_paths(document)
        sector, rows = h.sector([[1, -1]]*4, [0])
        np.testing.assert_allclose(sector @ np.eye(len(rows)), matrix[np.ix_(rows, rows)], atol=1e-13)
        document['terms'].pop()
        invalid = Hamiltonian(interpret(document))
        with self.assertRaisesRegex(ValueError, 'does not conserve'):
            invalid.sector([[1, -1]]*4, [0])

    def test_cyclic_charge_representatives_agree_with_full_reference(self):
        h, matrix = self.check_paths(chain('boson', 2, cutoff=2))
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
