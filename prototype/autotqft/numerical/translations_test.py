"""Physical spectra/projectors and retained-state composition of ED blocks."""

from copy import deepcopy
from itertools import product
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from scipy import linalg
from scipy.sparse.linalg import LinearOperator

from autotqft.lattice import interpret
from autotqft.numerical import ed, vectors, mes, modular
from autotqft.numerical.hamiltonian import Hamiltonian
from autotqft.numerical.hamiltonian_test import chain, reference


def periodic(family='spinless_fermion', length=3, *, complex_hopping=False, **options):
    doc = chain(family, length, **options)
    doc['instance']['periodic'] = [True]
    if complex_hopping:
        doc['terms'][0]['coefficient'] = {'complex': [{'rational': [-3, 5]}, {'rational': [1, 7]}]}
    return doc


def physical_translation(basis, shape, axis):
    """Independent Fock-basis permutation, not the production reorder helper."""
    factors = list(basis.factors)
    destination = []
    for cell, label in factors:
        moved = list(cell); moved[axis] = (moved[axis]+1) % shape[axis]
        destination.append(factors.index((tuple(moved), label)))
    matrix = np.zeros((basis.dimension,)*2, np.float64)
    digits = list(product(*(range(d) for d in basis.dimensions)))
    locations = {row: i for i, row in enumerate(digits)}
    for column, row in enumerate(digits):
        moved = [0]*len(row)
        occupied = []
        for i, digit in enumerate(row):
            moved[destination[i]] = digit
            if basis.parities[i][digit] == -1:
                occupied.append(destination[i])
        inversions = sum(a > b for i, a in enumerate(occupied) for b in occupied[i+1:])
        matrix[locations[tuple(moved)], column] = (-1)**inversions
    return matrix


class ScalarBlockComposition(unittest.TestCase):
    def test_all_single_particle_blocks_solve_save_and_measure_without_native_iteration(self):
        for length in (2, 3, 4):
            h = Hamiltonian(interpret(periodic('hardcore_boson', length=length)))
            space = h.translations([0], charges=[[0, 1]]*length, target=[1])
            physical = reference(h.model)[np.ix_(space.indices, space.indices)]
            energies, columns = [], []
            with tempfile.TemporaryDirectory() as directory:
                for k in range(length):
                    action, q = space.sector([k])
                    self.assertEqual(action.shape, (1, 1))
                    for method in ('lobpcg', 'gd'):
                        with patch.object(ed.slepc_solver, 'solve', side_effect=AssertionError('no iteration')):
                            workspace = ed.solver_workspace_bytes(1, 1, action.dtype, method=method)
                            e, v, diagnostic = ed.solve(action, 1, method=method)
                        self.assertGreater(workspace, v.nbytes+e.nbytes)
                        self.assertEqual(diagnostic['native']['algorithm'], 'scalar_action')
                        self.assertTrue(all(diagnostic['residual_tolerance_met']))
                        self.assertEqual(v.dtype, action.dtype)
                    archive = Path(directory)/f'{k}.npz'
                    vectors.save(archive, q.expand(v), h.basis, indices=q.indices)
                    states, basis, rows = vectors.load(archive)
                    archive.unlink()
                    entropy = vectors.entropy(states, basis, indices=rows, region=[0])
                    self.assertTrue(np.isfinite(entropy['states'][0]['entropy_nats']))
                    self.assertLess(np.linalg.norm(physical @ states-states*e), 1e-12)
                    energies.extend(e); columns.append(states)
            frame = np.column_stack(columns)
            np.testing.assert_allclose(sorted(energies), linalg.eigvalsh(physical), atol=1e-12, rtol=0)
            np.testing.assert_allclose(frame @ frame.conj().T, np.eye(length), atol=1e-12, rtol=0)

    def test_scalar_retained_input_observation_and_validity(self):
        for dtype in (np.float64, np.complex128):
            action = LinearOperator((1, 1), matvec=lambda x: -2*x, dtype=dtype)
            initial = np.zeros((1, 1), dtype=dtype)
            def broken(event):
                raise OSError('observation failed')
            e, v, record = ed.solve(action, 1, initial=initial, observer=broken)
            np.testing.assert_array_equal(e, [-2.])
            np.testing.assert_array_equal(v, [[1.]])
            self.assertEqual(record['retained_initial_columns'], 1)
            self.assertEqual(record['native']['observation_failures'], 1)
            np.testing.assert_array_equal(initial, [[0.]])
            for options in ({'initial': np.ones((2, 1), dtype=dtype)},
                            {'initial': np.ones((1, 2), dtype=dtype)}, {'max_iterations': 0},
                            {'seed': -1}, {'residual_tolerance': 0}, {'method': 'unknown'}):
                with self.assertRaises(ValueError):
                    ed.solve(action, 1, **options)
            for count in (0, 2, 1., True):
                with self.assertRaises(ValueError):
                    ed.solve(action, count)
                with self.assertRaises(ValueError):
                    ed.solver_workspace_bytes(1, count, dtype)
        for value in (1+1e-3j, np.nan+0j):
            action = LinearOperator((1, 1), matvec=lambda x: value*x, dtype=np.complex128)
            with self.assertRaises((ValueError, FloatingPointError)):
                ed.solve(action, 1)


class TranslationBlocks(unittest.TestCase):
    def test_numpy_integer_selections_preserve_physical_spectra_and_measurements(self):
        h = Hamiltonian(interpret(periodic(length=4)))
        charges = np.tile(np.array([0, 1], dtype=np.int64), (4, 1))
        physical_full = reference(h.model)
        for integer in (np.int8, np.int16, np.int32, np.int64,
                        np.uint8, np.uint16, np.uint32, np.uint64):
            with self.subTest(integer=integer):
                target = np.array([2], dtype=integer)
                action, rows = h.sector(charges, target, moduli=np.array([1], dtype=integer))
                physical = physical_full[np.ix_(rows, rows)]
                np.testing.assert_allclose(action @ np.eye(len(rows)), physical, atol=1e-12, rtol=0)
                family = h.translations(np.array([0], dtype=integer), charges=charges,
                    target=target, moduli=np.array([1], dtype=integer))
                translation = physical_translation(h.basis, [4], 0)[np.ix_(rows, rows)]
                energies = []
                for k in range(4):
                    # The arithmetic caller produces array scalars, as in a
                    # symmetry-related momentum obtained by a matrix product.
                    momentum = np.eye(1, dtype=integer) @ np.array([k], dtype=integer)
                    block, coordinates = family.sector(momentum)
                    self.assertTrue(all(type(value) is int for value in coordinates.momenta))
                    q = coordinates.expand(np.eye(block.shape[0], dtype=block.dtype))
                    projector = sum(np.exp(-2j*np.pi*k*r/4)*np.linalg.matrix_power(translation, r)
                                    for r in range(4))/4
                    np.testing.assert_allclose(q @ q.conj().T, projector, atol=1e-12, rtol=0)
                    matrix = block @ np.eye(block.shape[0], dtype=block.dtype)
                    e, v = linalg.eigh(matrix)
                    np.testing.assert_allclose(physical @ q, q @ matrix, atol=1e-12, rtol=0)
                    energies.extend(e)
                    if not len(e):
                        continue
                    columns = coordinates.expand(v)
                    with tempfile.TemporaryDirectory() as directory:
                        path = Path(directory)/'states.npz'
                        vectors.save(path, columns, h.basis, indices=rows)
                        loaded, basis, retained_rows = vectors.load(path)
                        np.testing.assert_array_equal(loaded, columns)
                        measured = vectors.entropy(loaded, basis, indices=retained_rows, region=[0])
                    p = np.sum(abs(loaded[((rows//8) % 2) == 1])**2, axis=0)
                    expected = -sum(np.where(x > 0, x*np.log(np.maximum(x, 1e-300)), 0.)
                                    for x in (p, 1-p))
                    np.testing.assert_allclose([s['entropy_nats'] for s in measured['states']],
                                               expected, atol=1e-12, rtol=0)
                np.testing.assert_allclose(sorted(energies), linalg.eigvalsh(physical), atol=1e-12, rtol=0)

    def test_integer_normalization_preserves_signed_and_large_modular_charges(self):
        h = Hamiltonian(interpret(periodic(length=4)))
        _, signed = h.sector([[-1, 1]]*4, np.array([-2], dtype=np.int64))
        _, ordinary = h.sector([[0, 1]]*4, [1])
        np.testing.assert_array_equal(signed, ordinary)
        action, modular = h.sector([[0, 1]]*4, np.array([1], dtype=np.uint64),
                                  moduli=np.array([2**63], dtype=np.uint64))
        np.testing.assert_array_equal(modular, ordinary)
        np.testing.assert_allclose(action @ np.eye(4), reference(h.model)[np.ix_(ordinary, ordinary)],
                                   atol=1e-12, rtol=0)

    def test_symmetry_integer_inputs_reject_nonintegers_and_invalid_ranges(self):
        h = Hamiltonian(interpret(periodic(length=4)))
        charges = [[0, 1]]*4
        family = h.translations([0], charges=charges, target=[2])
        for value in (True, False, np.bool_(True), 1., np.float64(1.), '1',
                      np.nan, np.array([1])):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    family.sector([value])
                with self.assertRaises(ValueError):
                    h.translations([value], charges=charges, target=[2])
                with self.assertRaises(ValueError):
                    h.sector(charges, [value])
                with self.assertRaises(ValueError):
                    h.sector(charges, [2], moduli=[value])
        for value in (np.int64(-1), np.int64(4), np.uint64(2**63)):
            with self.assertRaises(ValueError):
                family.sector([value])
        for value in (np.int64(0), np.int64(-2)):
            with self.assertRaises(ValueError):
                h.sector(charges, [2], moduli=[value])
        for axes in (np.array([0, 0]), np.array([1]), np.array([-1])):
            with self.assertRaises(ValueError):
                h.translations(axes, charges=charges, target=[2])

    def compare(self, document, axes, **selection):
        model = interpret(document); h = Hamiltonian(model)
        full = reference(model)
        family = h.translations(axes, **selection)
        rows = family.indices; physical = full[np.ix_(rows, rows)]
        operators = [physical_translation(h.basis, model.geometry.shape, axis)[np.ix_(rows, rows)]
                     for axis in axes]
        energies, frames = [], []
        for momenta in product(*(range(p) for p in family.periods)):
            action, coordinates = family.sector(momenta)
            n = action.shape[0]
            q = coordinates.expand(np.eye(n, dtype=action.dtype))
            expected_projector = np.eye(len(rows), dtype=np.complex128)
            for translation, k, period in zip(operators, momenta, family.periods):
                expected_projector = expected_projector @ sum(
                    np.exp(-2j*np.pi*k*r/period)*np.linalg.matrix_power(translation, r)
                    for r in range(period))/period
            np.testing.assert_allclose(q @ q.conj().T, expected_projector, atol=2e-13, rtol=0)
            np.testing.assert_allclose(q.conj().T @ q, np.eye(n), atol=2e-13, rtol=0)
            for translation, k, period in zip(operators, momenta, family.periods):
                np.testing.assert_allclose(translation @ q, np.exp(2j*np.pi*k/period)*q, atol=2e-13, rtol=0)
            if not n:
                continue
            block = action @ np.eye(n, dtype=action.dtype)
            np.testing.assert_allclose(block, q.conj().T @ physical @ q, atol=3e-12, rtol=0)
            np.testing.assert_allclose(physical @ q, q @ block, atol=3e-12, rtol=0)
            np.testing.assert_allclose(block, block.conj().T, atol=3e-12, rtol=0)
            rng = np.random.default_rng(31); draw = rng.normal(size=(n, 2))+1j*rng.normal(size=(n, 2))
            np.testing.assert_allclose(action @ draw, block @ draw, atol=4e-12, rtol=0)
            np.testing.assert_allclose(action @ draw[:, 0], block @ draw[:, 0], atol=4e-12, rtol=0)
            np.testing.assert_allclose(coordinates.compress(coordinates.expand(draw)), draw, atol=2e-13, rtol=0)
            e, v = linalg.eigh(block); energies.extend(e); frames.append(q @ v)
        e, v = linalg.eigh(physical); order = np.argsort(energies); united = np.column_stack(frames)[:, order]
        np.testing.assert_allclose(np.sort(energies), e, atol=3e-12, rtol=0)
        for start in range(len(e)):
            if start and abs(e[start]-e[start-1]) < 1e-9:
                continue
            stop = start+1
            while stop < len(e) and abs(e[stop]-e[start]) < 1e-9:
                stop += 1
            np.testing.assert_allclose(united[:, start:stop] @ united[:, start:stop].conj().T,
                                       v[:, start:stop] @ v[:, start:stop].conj().T, atol=3e-10, rtol=0)
        return h, family

    def test_seven_local_spaces_and_general_spin_joint_charges(self):
        for name, options in [('spinless_fermion', {}), ('spinful_fermion', {}),
                              ('hardcore_boson', {}), ('boson', {'cutoff': 2}),
                              ('spin_half', {}), ('spin_one', {}), ('spin_three_half', {}),
                              ('spin', {'twice_spin': 5})]:
            for complex_hopping in (False, True):
                with self.subTest(family=name, complex=complex_hopping):
                    doc = periodic(name, complex_hopping=complex_hopping, **options)
                    d = len(interpret(doc).spaces['q'].labels)
                    if name == 'spinful_fermion':
                        charges, target = [[[0, 0], [1, 0], [0, 1], [1, 1]]]*3, [1, 1]
                    else:
                        charges, target = [list(range(d))]*3, [3*(d-1)//2]
                    self.compare(doc, [0], charges=charges, target=target)

    def test_full_space_and_fermionic_short_orbits(self):
        self.compare(periodic(length=4), [0])
        h, family = self.compare(periodic(length=4), [0], charges=[[0, 1]]*4, target=[2])
        row = np.searchsorted(family.indices, 5)  # 0101: two-step fermionic sign -1.
        for k in range(4):
            action, q = family.sector([k])
            self.assertEqual(q.columns[row] >= 0, k % 2 == 1)
            self.assertEqual(action.dtype.kind, 'f' if k % 2 == 0 else 'c')

    def test_two_axes_reversed_chain_order_and_cylinder(self):
        doc = periodic(); doc['lattice']['vectors'] = [[1, 0], [0, 1]]
        doc['lattice']['basis'][0]['position'] = [0, 0]
        doc['instance'] = {'shape': [2, 3], 'periodic': [True, True]}
        doc['reference_order'] = {'axes': [0, 1], 'basis': ['s']}
        doc['domains']['sites']['patterns'][0]['members']['a']['offset'] = [0, 0]
        doc['domains']['bonds']['patterns'] = [{'id': str(axis), 'members': {
            'a': {'basis': 's', 'offset': [0, 0]},
            'b': {'basis': 's', 'offset': [int(i == axis) for i in range(2)]}}} for axis in range(2)]
        self.compare(doc, [1, 0], charges=[[0, 1]]*6, target=[2])
        doc['instance']['periodic'][0] = False
        self.compare(doc, [1], charges=[[0, 1]]*6, target=[2])
        with self.assertRaisesRegex(ValueError, 'periodic'):
            Hamiltonian(interpret(doc)).translations([0])

    def test_cyclic_charge_and_zero_dimensional_block(self):
        doc = periodic(length=4)
        self.compare(doc, [0], charges=[[0, 1]]*4, target=[1], moduli=[2])
        family = Hamiltonian(interpret(doc)).translations([0], charges=[[0, 1]]*4, target=[0])
        self.assertEqual([family.sector([k])[0].shape[0] for k in range(4)], [1, 0, 0, 0])
        empty, _ = family.sector([1])
        self.assertEqual((empty @ np.empty((0, 2))).shape, (0, 2))

    def test_permuted_redundant_and_modular_equations_preserve_the_space(self):
        for name, options in [('spinless_fermion', {}), ('spin_one', {}),
                              ('boson', {'cutoff': 2})]:
            doc = periodic(name, length=4, **options)
            doc['terms'] = doc['terms'][1:]  # Density terms conserve each local equation.
            d = len(interpret(doc).spaces['q'].labels)
            # Translation exchanges even/odd sums. The redundant doubled-even
            # equation has no literal translated counterpart, but adds no new
            # restriction. Acceptance concerns the physical space, not syntax.
            tables = [[[s*int(i % 2 == 0), s*int(i % 2 == 1), s,
                        2*s*int(i % 2 == 0)] for s in range(d)] for i in range(4)]
            for moduli, target in [([1, 1, 1, 1], [d-1, d-1, 2*(d-1), 2*(d-1)]),
                                    ([2, 2, 2, 4], [1, 1, 0, 2])]:
                with self.subTest(family=name, moduli=moduli):
                    _, space = self.compare(doc, [0], charges=tables, target=target, moduli=moduli)
                    expected = []
                    for index, digits in enumerate(product(range(d), repeat=4)):
                        values = np.sum([tables[i][s] for i, s in enumerate(digits)], axis=0)
                        if all((v == t if m == 1 else (v-t) % m == 0)
                               for v, t, m in zip(values, target, moduli)):
                            expected.append(index)
                    np.testing.assert_array_equal(space.indices, expected)

    def test_local_domain_conditions_with_fermionic_translation_signs(self):
        from autotqft.lattice.physical_conditions import resolve_charges
        from autotqft.lattice.physical_conditions_test import square, pair_conditions
        for fermion in (False, True):
            with self.subTest(fermion=fermion):
                doc = square((2, 3), fermion=fermion)
                # Horizontal hopping in each pair; translation cycles the
                # three pair-number equations. Both axes remain symmetries.
                doc['domains']['bonds']['patterns'] = doc['domains']['bonds']['patterns'][:1]
                selection = resolve_charges(interpret(doc), pair_conditions())
                _, space = self.compare(doc, [0, 1], **selection)
                self.assertEqual(len(space.indices), 8)

    def test_nonuniform_targets_reject_the_actual_noninvariant_space(self):
        doc = periodic(length=4); doc['terms'] = doc['terms'][1:]
        h = Hamiltonian(interpret(doc))
        tables = [[[0, 0], [int(i % 2 == 0), int(i % 2 == 1)]] for i in range(4)]
        for moduli in ([1, 1], [2, 2]):
            for target in ([0, 1], [1, 0]):
                with self.subTest(moduli=moduli, target=target):
                    with self.assertRaisesRegex(ValueError, 'physical support'):
                        h.translations([0], charges=tables, target=target, moduli=moduli)

    def test_generic_local_rows_and_charge_cancellations(self):
        doc = periodic('spin_one')
        doc['local_spaces']['q']['operators']['mixed'] = {'matrix': [[1, 2, 3], [2, 0, 1], [3, 1, -1]]}
        doc['terms'] = [{'id': 'mixed', 'domain': 'bonds', 'coefficient': 1,
                         'operators': [['q', 'mixed', 'a'], ['q', 'mixed', 'b']]}]
        self.compare(doc, [0])
        doc = periodic('spin_half', length=4)
        doc['terms'] = [{'id': name, 'domain': 'bonds', 'coefficient': 1,
                         'operators': [['q', name, 'a'], ['q', name, 'b']]} for name in ('x', 'y')]
        self.compare(doc, [0], charges=[[0, 1]]*4, target=[2])

    def test_binary_terms_compose_with_general_local_rows(self):
        doc = periodic('spin_half', length=4)
        doc['local_spaces']['q']['operators']['mixed'] = {'matrix': [
            [1, {'complex': [2, -1]}], [{'complex': [2, 1]}, 3]]}
        doc['terms'].append({'id': 'mixed_field', 'domain': 'sites', 'coefficient': {'rational': [2, 9]},
                             'operators': [['q', 'mixed', 'a']]})
        self.compare(doc, [0])

    def test_boundary_twist_does_not_invent_ordinary_translation(self):
        doc = periodic(length=4)
        doc['boundary'] = {'q': [{'unitary': [[1, 0], [0, {'complex': [0, 1]}]]}]}
        with self.assertRaisesRegex(ValueError, 'not invariant'):
            Hamiltonian(interpret(doc)).translations([0], charges=[[0, 1]]*4, target=[2])

    def test_noninvariant_and_incompatible_inputs_are_not_projected(self):
        doc = periodic(length=4); doc['domains']['one'] = {'members': ['a'], 'records': [
            {'id': 'one', 'members': {'a': {'basis': 's', 'cell': [0]}}}]}
        doc['terms'][1]['domain'] = 'one'
        with self.assertRaisesRegex(ValueError, 'not invariant'):
            Hamiltonian(interpret(doc)).translations([0])
        doc = periodic(length=4); doc['terms'] = doc['terms'][1:]
        h = Hamiltonian(interpret(doc))
        with self.assertRaisesRegex(ValueError, 'physical support'):
            h.translations([0], charges=[[0, 1], [0, 0]]*2, target=[1])
        for axes in ([], [0, 0], [1]):
            with self.assertRaises(ValueError): h.translations(axes)
        family = h.translations([0])
        for k in ([], [4], [1.0], [-1]):
            with self.assertRaises(ValueError): family.sector(k)

    def test_inapplicable_translation_does_not_materialize_support(self):
        from autotqft.numerical import hamiltonian
        doc = periodic(length=8)
        doc['domains']['one'] = {'members': ['a'], 'records': [
            {'id': 'one', 'members': {'a': {'basis': 's', 'cell': [0]}}}]}
        doc['terms'][1]['domain'] = 'one'
        h = Hamiltonian(interpret(doc))
        native_arange = np.arange
        def without_full_support(*args, **kwargs):
            if args == (h.basis.dimension,):
                raise AssertionError('Allocated full support for an inapplicable translation')
            return native_arange(*args, **kwargs)
        with patch.object(hamiltonian.np, 'arange', side_effect=without_full_support):
            with self.assertRaisesRegex(ValueError, 'not invariant'):
                h.translations([0])
        with patch.object(hamiltonian.product_indices, 'array',
                          side_effect=AssertionError('Materialized charge support')):
            with self.assertRaisesRegex(ValueError, 'not invariant'):
                h.translations([0], charges=[[0, 1]]*8, target=[4])

        # A site-dependent charge table alone cannot prove incompatibility:
        # translation may permute equations while preserving their intersection.
        # Actual support refusal is covered separately after enumeration.

    def test_shared_construction_and_exact_large_product_labels(self):
        h = Hamiltonian(interpret(periodic(length=70)))
        family = h.translations([0], charges=[[0, 1]]*70, target=[1])
        with patch.object(h, '_sector_rows', side_effect=AssertionError('re-enumeration')), \
             patch.object(h, 'action', side_effect=AssertionError('ambient action')):
            for k in (0, 1, 35, 69):
                action, q = family.sector([k])
                self.assertEqual(action.shape, (1, 1)); self.assertEqual(q.indices.dtype, object)
                expected = 2/7-6/5*np.cos(2*np.pi*k/70)
                np.testing.assert_allclose(action @ np.ones(1), [expected], atol=2e-13, rtol=0)
                self.assertAlmostEqual(np.linalg.norm(q.expand(np.ones((1, 1)))), 1.)

    def test_native_solve_reuse_and_detached_measurements(self):
        h = Hamiltonian(interpret(periodic(length=10, complex_hopping=True)))
        family = h.translations([0], charges=[[0, 1]]*10, target=[4])
        action, q = family.sector([2]); block = action @ np.eye(action.shape[0], dtype=action.dtype)
        reference_e, reference_v = linalg.eigh(block)
        e, c, first = ed.solve(action, 2, method='gd', residual_tolerance=1e-9)
        with tempfile.TemporaryDirectory() as root:
            path = Path(root)/'physical.npz'; vectors.save(path, q.expand(c), h.basis, indices=q.indices)
            v, b, rows = vectors.load(path)
            e, c, expanded = ed.solve(action, 4, initial=q.compress(v), method='gd', residual_tolerance=1e-9)
            np.testing.assert_allclose(e, reference_e[:4], atol=1e-9, rtol=0)
            np.testing.assert_allclose(c @ c.conj().T, reference_v[:, :4] @ reference_v[:, :4].conj().T, atol=1e-8, rtol=0)
            self.assertEqual(expanded['retained_initial_columns'], 2)
            physical = q.expand(c)
            result = vectors.entropy(physical, b, indices=rows, region=[0, 2, 4])
            self.assertEqual(len(result['states']), 4)
            candidates = mes.minimize_entropy(physical[:, :2], b, indices=rows, region=[0, 2, 4], starts=3)
            self.assertEqual(candidates['coordinates'].shape, (2, 3))
            overlap = candidates['coordinates'].conj().T @ candidates['coordinates']
            raw = overlap[:2, :2]
            fixed = modular.phase_fixed_overlap(raw)
            np.testing.assert_allclose(abs(fixed['matrix']), abs(raw), atol=1e-14)


class RetainedTranslationDiagnostics(unittest.TestCase):
    """Actual energy eigenstates need not be translation eigenrays or complete."""

    def control(self, family='hardcore_boson', length=4, particles=1):
        h = Hamiltonian(interpret(periodic(family, length=length)))
        space = h.translations([0], charges=[[0, 1]]*length, target=[particles])
        rows = space.indices
        matrix = reference(h.model)[np.ix_(rows, rows)]
        translation = physical_translation(h.basis, (length,), 0)[np.ix_(rows, rows)]
        order = [h.basis.factors.index((((cell[0]-1) % length,), label))
                 for cell, label in h.basis.factors]
        return h, space, matrix, translation, order

    def test_closed_degenerate_frame_still_needs_eigenray_resolution(self):
        h, space, matrix, translation, order = self.control()
        energies, states = linalg.eigh(matrix)
        self.assertAlmostEqual(energies[1], energies[2], places=13)
        rng = np.random.default_rng(57)
        for _ in range(6):
            rotation, _ = linalg.qr(rng.normal(size=(2, 2))+1j*rng.normal(size=(2, 2)))
            frame = states[:, 1:3] @ rotation
            image, _, rows = vectors.permute(frame, h.basis, order, indices=space.indices)
            np.testing.assert_allclose(image, translation @ frame, atol=1e-13, rtol=0)
            record = vectors.project(frame, image, h.basis,
                                     indices=space.indices, image_indices=rows)
            self.assertLess(record['leakage_frobenius'], 1e-12)
            diagonal = np.diag(record['matrix'])
            # Closing the span does not make a rotated original column a ray.
            self.assertGreater(np.linalg.norm(image-frame*diagonal), 0.1)
            triangular, coordinates = linalg.schur(record['matrix'], output='complex')
            resolved = frame @ coordinates
            np.testing.assert_allclose(translation @ resolved,
                                       resolved*np.diag(triangular), atol=1e-12, rtol=0)
            np.testing.assert_allclose(matrix @ resolved, resolved*energies[1], atol=1e-12, rtol=0)

    def test_truncated_exact_multiplet_rejects_rounded_phase_and_reuses_vectors(self):
        for family in ('hardcore_boson', 'spinless_fermion'):
            with self.subTest(family=family):
                h, space, matrix, translation, order = self.control(family)
                energies, states = linalg.eigh(matrix)
                # A real standing wave is an exact eigenstate in the +/-k doublet.
                retained = states[:, 1:2]
                np.testing.assert_allclose(matrix @ retained, retained*energies[1], atol=1e-12, rtol=0)
                with tempfile.TemporaryDirectory() as directory:
                    path = Path(directory)/'retained.npz'
                    vectors.save(path, retained, h.basis, indices=space.indices)
                    retained, basis, rows = vectors.load(path)
                image, _, image_rows = vectors.permute(retained, basis, order, indices=rows)
                record = vectors.project(retained, image, basis, indices=rows, image_indices=image_rows)
                self.assertGreater(record['leakage_frobenius'], 0.99)
                projected = record['matrix'][0, 0]
                guessed = int(np.rint(np.angle(projected)*4/(2*np.pi))) % 4
                self.assertGreater(np.linalg.norm(image-np.exp(2j*np.pi*guessed/4)*retained), 0.99)

                components, recovered = [], []
                with patch.object(ed, 'solve', side_effect=AssertionError('No new solve needed')):
                    for k in range(4):
                        _, coordinates = space.sector([k])
                        component = coordinates.expand(coordinates.compress(retained))
                        independent = sum(np.exp(-2j*np.pi*k*n/4)
                                          *np.linalg.matrix_power(translation, n) @ retained
                                          for n in range(4))/4
                        np.testing.assert_allclose(component, independent, atol=1e-13, rtol=0)
                        components.append(component)
                        weight = float(np.linalg.norm(component)**2)
                        if k in (1, 3):
                            self.assertAlmostEqual(weight, 0.5, places=12)
                            ray = component/np.sqrt(weight)
                            np.testing.assert_allclose(translation @ ray, np.exp(2j*np.pi*k/4)*ray,
                                                       atol=1e-12, rtol=0)
                            np.testing.assert_allclose(matrix @ ray, energies[1]*ray, atol=1e-12, rtol=0)
                            recovered.append(ray)
                        else:
                            self.assertLess(weight, 1e-24)
                np.testing.assert_allclose(sum(components), retained, atol=1e-13, rtol=0)
                frame = np.column_stack(recovered)
                np.testing.assert_allclose(frame @ frame.conj().T,
                                           states[:, 1:3] @ states[:, 1:3].conj().T,
                                           atol=1e-12, rtol=0)

    def test_projection_does_not_recover_absent_degenerate_characters(self):
        document = periodic(length=4)
        document['terms'] = [document['terms'][1]]  # Fixed-number energy is constant.
        h = Hamiltonian(interpret(document))
        space = h.translations([0], charges=[[0, 1]]*4, target=[1])
        full = reference(h.model)[np.ix_(space.indices, space.indices)]
        energies = linalg.eigvalsh(full)
        np.testing.assert_allclose(energies, energies[0], atol=1e-14, rtol=0)
        # One existing character contains no information about the other three.
        retained = np.ones((4, 1), np.float64)/2
        components = []
        for k in range(4):
            _, coordinates = space.sector([k])
            components.append(coordinates.expand(coordinates.compress(retained)))
        np.testing.assert_allclose(components[0], retained, atol=1e-14, rtol=0)
        for component in components[1:]:
            self.assertLess(np.linalg.norm(component), 1e-14)
        self.assertEqual(np.linalg.matrix_rank(np.column_stack(components), tol=1e-12), 1)

    def test_two_axis_window_recovery_checks_both_physical_generators(self):
        document = periodic('hardcore_boson')
        document['lattice']['vectors'] = [[1, 0], [0, 1]]
        document['lattice']['basis'][0]['position'] = [0, 0]
        document['instance'] = {'shape': [2, 3], 'periodic': [True, True]}
        document['reference_order'] = {'axes': [0, 1], 'basis': ['s']}
        document['domains']['sites']['patterns'][0]['members']['a']['offset'] = [0, 0]
        document['domains']['bonds']['patterns'] = [{'id': str(axis), 'members': {
            'a': {'basis': 's', 'offset': [0, 0]},
            'b': {'basis': 's', 'offset': [int(i == axis) for i in range(2)]}}} for axis in range(2)]
        h = Hamiltonian(interpret(document))
        # Momentum tuple ordering follows the requested axes, not sorted axes.
        space = h.translations([1, 0], charges=[[0, 1]]*6, target=[1])
        rows = space.indices
        matrix = reference(h.model)[np.ix_(rows, rows)]
        generators = [physical_translation(h.basis, (2, 3), axis)[np.ix_(rows, rows)]
                      for axis in (1, 0)]
        energies, states = linalg.eigh(matrix)
        self.assertAlmostEqual(energies[1], energies[2], places=12)
        seed = states[:, 1:2]
        recovered = []
        for momenta in product(range(3), range(2)):
            _, coordinates = space.sector(list(momenta))
            component = coordinates.expand(coordinates.compress(seed))
            weight = np.linalg.norm(component)**2
            if weight < 1e-24:
                continue
            ray = component/np.sqrt(weight)
            for translation, k, period in zip(generators, momenta, (3, 2)):
                np.testing.assert_allclose(translation @ ray, np.exp(2j*np.pi*k/period)*ray,
                                           atol=1e-12, rtol=0)
            np.testing.assert_allclose(matrix @ ray, energies[1]*ray, atol=1e-12, rtol=0)
            recovered.append(ray)
        self.assertEqual(len(recovered), 2)
        frame = np.column_stack(recovered)
        np.testing.assert_allclose(frame @ frame.conj().T,
                                   states[:, 1:3] @ states[:, 1:3].conj().T, atol=1e-12, rtol=0)

    def test_small_projection_weight_can_amplify_state_error(self):
        h, space, matrix, translation, _ = self.control(length=6)
        x = np.arange(6)
        first = np.exp(2j*np.pi*x/6).reshape(-1, 1)/np.sqrt(6)
        second = np.exp(4j*np.pi*x/6).reshape(-1, 1)/np.sqrt(6)
        e1 = float((first.conj().T @ matrix @ first)[0, 0].real)
        e2 = float((second.conj().T @ matrix @ second)[0, 0].real)
        seed = (first+1e-7*second)/np.sqrt(1+1e-14)
        self.assertLess(np.linalg.norm(matrix @ seed-e1*seed), 2e-7)
        # Find the small nonzero character without assuming the physical row orientation.
        projected = []
        for k in range(6):
            _, coordinates = space.sector([k])
            component = coordinates.expand(coordinates.compress(seed))
            weight = np.linalg.norm(component)**2
            if 1e-16 < weight < 1e-12:
                ray = component/np.sqrt(weight)
                projected.append(ray)
                self.assertLess(np.linalg.norm(translation @ ray-np.exp(2j*np.pi*k/6)*ray), 1e-8)
                # The projected ray has a good character but not the source energy.
                self.assertGreater(np.linalg.norm(matrix @ ray-e1*ray), 1.)
                self.assertLess(np.linalg.norm(matrix @ ray-e2*ray), 1e-8)
        self.assertEqual(len(projected), 1)

    def test_good_momentum_does_not_certify_an_energy_eigenstate(self):
        h, space, matrix, translation, _ = self.control('spinless_fermion', length=6, particles=2)
        for k in range(6):
            _, coordinates = space.sector([k])
            q = coordinates.expand(np.eye(len(coordinates.sizes), dtype=np.float64))
            if q.shape[1] < 2:
                continue
            energies, states = linalg.eigh(q.conj().T @ matrix @ q)
            if energies[-1]-energies[0] < 0.1:
                continue
            ray = q @ (states[:, :1]+states[:, -1:])/np.sqrt(2)
            mean = float((ray.conj().T @ matrix @ ray)[0, 0].real)
            self.assertLess(np.linalg.norm(translation @ ray-np.exp(2j*np.pi*k/6)*ray), 1e-12)
            self.assertGreater(np.linalg.norm(matrix @ ray-mean*ray), 0.05)
            return
        self.fail('Control must contain distinct energies in one momentum sector.')

    def test_periodic_noninvariant_hamiltonian_is_not_given_momentum_sectors(self):
        document = periodic(length=4)
        document['domains']['defect'] = {'members': ['a'], 'records': [
            {'id': 'r', 'members': {'a': {'basis': 's', 'cell': [0]}}}]}
        document['terms'][1]['domain'] = 'defect'
        h = Hamiltonian(interpret(document))
        translation = physical_translation(h.basis, (4,), 0)
        full = reference(h.model)
        self.assertGreater(np.linalg.norm(full @ translation-translation @ full), 0.1)
        with self.assertRaisesRegex(ValueError, 'not invariant'):
            h.translations([0], charges=[[0, 1]]*4, target=[1])


if __name__ == '__main__':
    unittest.main()
