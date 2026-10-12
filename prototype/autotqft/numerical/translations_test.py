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


if __name__ == '__main__':
    unittest.main()
