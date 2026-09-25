"""Joint symmetry benchmarks against the qualified unblocked physical owner."""

from copy import deepcopy
from itertools import product
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from scipy import linalg

from autotqft.lattice.model import interpret
from autotqft.realization import conserved_sectors, matrix_free, observables, translation_sectors
from autotqft.realization.conserved_sectors_test import model_for
from autotqft.realization.dense_reference import ReferenceUnavailable


def periodic_model(family, shape=(3,), *, complex_hopping=False, reverse=False):
    doc, original = model_for(family)
    dimension = len(shape)
    doc['lattice'] = {'vectors': np.eye(dimension, dtype=int).tolist(),
                      'basis': [{'id': 'q', 'position': [0]*dimension}]}
    doc['assignment'] = {'q': 'Q'}
    doc['reference_order'] = {'axes': list(range(dimension))[::-1] if reverse else list(range(dimension)), 'basis': ['q']}
    doc['instance'] = {'shape': list(shape), 'periodic': [True]*dimension, 'parameters': {}}
    records = []
    for cell in product(*(range(n) for n in shape)):
        for axis in range(dimension):
            other = list(cell)
            other[axis] = (other[axis]+1) % shape[axis]
            records.append({'id': f'r{len(records)}', 'members': {
                'a': {'basis': 'q', 'cell': list(cell)}, 'b': {'basis': 'q', 'cell': other}}})
    doc['domains'] = {'bond': {'members': ['a', 'b'], 'records': records}}
    pairs = [('ud', 'u'), ('dd', 'd')] if family == 'spinful_fermion' else [
        ('plus', 'minus')] if family.startswith('spin_') and 'fermion' not in family else [('ad', 'a')]
    doc['terms'] = [{'id': f'h{i}', 'domain': 'bond', 'coefficient': {'complex': [1, {'rational': [1, 3]}]} if complex_hopping else 1,
                     'operators': [['Q', a, 'a'], ['Q', b, 'b']], 'hc': True} for i, (a, b) in enumerate(pairs)]
    n = int(np.prod(shape))
    charges = [{'kind': 'sum', 'local_values': [original[0]['local_values'][0]]*n}]
    if family == 'spinful_fermion':
        charges = [{'kind': 'sum', 'local_values': [[0, 1, 0, 1]]*n},
                   {'kind': 'sum', 'local_values': [[0, 0, 1, 1]]*n}]
    return doc, charges


class TranslationSectorTest(unittest.TestCase):
    def test_joint_translation_with_large_physical_labels_preserves_the_charge_spectrum(self):
        # Only 66 one-particle coordinates and two 33-dimensional momentum
        # blocks are allocated; the unreduced dimension is 2^66.
        doc, charges = periodic_model('spinless_fermion', (2, 33), complex_hopping=True)
        parent = matrix_free.compile_hamiltonian(doc, memory_bytes=2**29)
        charge = conserved_sectors.prepare(parent, {'charges': charges, 'label': [1]}, memory_bytes=2**29)
        self.assertEqual(charge.shape, (66, 66))
        energies, frames = [], []
        for k in (0, 1):
            selection = {'charges': charges, 'label': [1], 'translation': {'axes': [0], 'momenta': [k]}}
            block = conserved_sectors.prepare(parent, selection, memory_bytes=2**29)
            self.assertEqual(block.shape, (33, 33))
            values, vectors = linalg.eigh(block.matrix.toarray())
            states = block.physical_states(vectors)
            np.testing.assert_allclose(charge.matrix @ states, states*values, atol=2e-12)
            energies.extend(values); frames.append(states)
        np.testing.assert_allclose(sorted(energies), linalg.eigvalsh(charge.matrix.toarray()), atol=2e-12)
        frame = np.column_stack(frames)
        np.testing.assert_allclose(frame @ frame.conj().T, np.eye(66), atol=2e-12)

    def test_cylinder_uses_only_its_periodic_translation_and_restores_the_charge_span(self):
        doc, charges = periodic_model('hardcore_boson', (2, 3))
        doc['instance']['periodic'] = [True, False]
        doc['domains']['bond'] = {'members': ['a', 'b'], 'patterns': [
            {'id': str(i), 'members': {'a': {'basis': 'q', 'offset': [0, 0]},
                                     'b': {'basis': 'q', 'offset': offset}}}
            for i, offset in enumerate(([1, 0], [0, 1]))]}
        model = interpret(doc)
        full = np.asarray(model.matrix(model.full_basis()), np.float64)
        parent = matrix_free.compile_hamiltonian(doc, memory_bytes=2**30)
        physical = conserved_sectors.select(parent, charges, [3], memory_bytes=2**30)['sectors'][(3,)]
        energies = linalg.eigvalsh(full[np.ix_(physical, physical)])
        values, frames = [], []
        for k in range(2):
            selection = {'charges': charges, 'label': [3], 'translation': {'axes': [0], 'momenta': [k]}}
            operator = conserved_sectors.prepare(parent, selection, memory_bytes=2**30)
            e, v = linalg.eigh(operator.matrix.toarray())
            lifted = operator.physical_states(v)
            np.testing.assert_allclose(full[np.ix_(physical, physical)]@lifted, lifted*e, atol=2e-12)
            values.extend(e); frames.append(lifted)
        np.testing.assert_allclose(sorted(values), energies, atol=2e-12)
        v = np.column_stack(frames)
        np.testing.assert_allclose(v@v.T, np.eye(len(physical)), atol=2e-12)

    def test_progress_and_failure_are_visible_without_changing_science(self):
        from autotqft.realization.numerical_program import progress_event
        doc, charges = periodic_model('hardcore_boson', (4,))
        selection = {'charges': charges, 'label': [2], 'translation': {'axes': [0], 'momenta': [0]}}
        events = []
        parent = matrix_free.compile_hamiltonian(doc, memory_bytes=2**30, observer=events.append)
        first = conserved_sectors.prepare(parent, selection, memory_bytes=2**30)
        phases = {e['phase'] for e in events if progress_event(e) is not None}
        self.assertTrue({'sector_indices_start', 'sector_indices_return', 'translation_basis_start',
            'translation_basis_characters', 'translation_basis_return', 'translation_matrix_start',
            'translation_matrix_rows', 'translation_matrix_return'} <= phases)
        def failed_observer(event):
            raise RuntimeError('Observation is unavailable.')
        other = matrix_free.compile_hamiltonian(doc, memory_bytes=2**30, observer=failed_observer)
        second = conserved_sectors.prepare(other, selection, memory_bytes=2**30)
        np.testing.assert_array_equal(first.matrix.toarray(), second.matrix.toarray())
        with patch.object(translation_sectors, '_matrix', side_effect=RuntimeError('injected assembly failure')):
            with self.assertRaises(RuntimeError):
                conserved_sectors.prepare(parent, selection, memory_bytes=2**30)
        self.assertEqual(progress_event(events[-1])['phase'], 'translation_preparation_failure')

    def test_weighted_orbit_cost_bounds_every_materialized_transition(self):
        for family in ['spinless_fermion', 'spinful_fermion', 'boson', 'spin_one']:
            doc, charges = periodic_model(family)
            parent = matrix_free.compile_hamiltonian(doc, memory_bytes=2**30)
            split = conserved_sectors.partition(parent, charges, memory_bytes=2**30)
            label = max(split['sectors'], key=lambda k: len(split['sectors'][k]))
            selection = {'charges': charges, 'label': list(label), 'translation': {'axes': [0], 'momenta': [0]}}
            counted = translation_sectors.count(parent, selection)
            bound = translation_sectors.representative_transition_bound(parent, selection, counted)
            self.assertIsNotNone(bound)
            for k, d in counted['momentum_dimensions'].items():
                if not d:
                    continue
                chosen = {**selection, 'translation': {'axes': [0], 'momenta': list(k)}}
                block = conserved_sectors.prepare(parent, chosen, memory_bytes=2**30)
                actual = 0
                # Form each whole tensor term, independently of the sparse
                # representative-row iterator and cycle-count convolution.
                for coefficient, factors, _ in parent.terms:
                    factors = dict(factors)
                    term = np.array([[coefficient]], np.complex128)
                    for i, dim in enumerate(parent.dimensions):
                        term = np.kron(term, factors.get(i, np.eye(dim)))
                    actual += np.count_nonzero(term[block.orbits.representatives])
                self.assertLessEqual(actual, bound)
                self.assertLessEqual(block.matrix.nnz, actual)
                self.assertLessEqual(block.assembly_cost['transition_entries'], actual)

    def test_standard_default_and_robust_retain_physical_states(self):
        from autotqft.realization.matrix_free_test import solve_isolated
        from autotqft.realization import low_energy
        doc, charges = periodic_model('spinless_fermion', (10,), complex_hopping=True)
        selection = {'charges': charges, 'label': [5], 'translation': {'axes': [0], 'momenta': [1]}}
        reference = low_energy.solve_sector_dense(doc, sector=selection, memory_bytes=2**30)
        for solver in ['default', 'robust']:
            result = solve_isolated(doc, initial_count=2, max_count=4, minimum_count=2,
                                    memory_bytes=2**30, solver=solver, sector=selection)
            self.assertEqual(result.quality['status'], 'passed_returned_pair_checks')
            np.testing.assert_allclose(result.energies, reference.energies[:len(result.energies)], atol=1e-8)
            self.assertEqual(result.states.shape[0], 252)
            compressed = result.matrix.solver_states(result.states)
            np.testing.assert_allclose(result.matrix.physical_states(compressed), result.states, atol=1e-12)
            np.testing.assert_allclose(result.matrix@compressed, compressed*result.energies, atol=1e-8)

    def test_sparse_projection_roundoff_counts_active_addends(self):
        # A one-particle square torus has four hopping contributions per row,
        # irrespective of the many terms and unoccupied sites in its definition.
        doc, charges = periodic_model('hardcore_boson', (4, 4), complex_hopping=True)
        parent = matrix_free.compile_hamiltonian(doc, memory_bytes=2**30)
        selection = {'charges':charges, 'label':[1], 'translation':{'axes':[0], 'momenta':[1]}}
        block = conserved_sectors.prepare(parent, selection, memory_bytes=2**30)
        self.assertEqual(block.assembly_cost['maximum_row_contributions'], 4)
        self.assertEqual(block.assembly_cost['maximum_local_factor_count'], 2)
        previous = (128*np.finfo(np.float64).eps*parent.norm_bound*
            (1+len(parent.terms)+len(parent.dimensions))*2)
        self.assertLess(block.assembly_cost['projection_roundoff_operator_norm_estimate'], previous/2)
        charge = conserved_sectors.prepare(parent, {'charges':charges, 'label':[1]}, memory_bytes=2**30)
        q = block.physical_states(np.eye(block.shape[0], dtype=block.dtype))
        self.assertLessEqual(linalg.norm(charge.matrix @ q - q @ block.matrix, 2), block.conversion_error)

    def test_dense_and_cancelling_local_terms_keep_their_roundoff_scale(self):
        for dense in (False, True):
            doc, charges = periodic_model('hardcore_boson', (4,), complex_hopping=True)
            if dense:
                # Exact unitary rotation of a and its adjoint; four local
                # transitions per term, with no diagonal charge restriction.
                r = lambda a: {'rational':[a, 25]}
                z = lambda a: {'complex':[0, r(a)]}
                doc['local_spaces']['Q']['operators']['a'] = {'matrix':[
                    [z(-12), r(9)], [r(16), z(12)]]}
                doc['local_spaces']['Q']['operators']['ad'] = {'matrix':[
                    [z(12), r(16)], [r(9), z(-12)]]}
                selection = {'charges':[], 'label':[], 'translation':{'axes':[0], 'momenta':[0]}}
            else:
                # mu*(sum(n)-2) vanishes in this charge block, but its large
                # contributions still participate in floating assembly.
                doc['local_spaces']['Q']['operators']['I'] = {'matrix':[[1,0],[0,1]]}
                doc['terms'] += [
                    {'id':'density', 'domain':'bond', 'coefficient':10**12, 'operators':[['Q','n','a']]},
                    {'id':'origin', 'domain':'bond', 'coefficient':-5*10**11, 'operators':[['Q','I','a']]}]
                selection = {'charges':charges, 'label':[2], 'translation':{'axes':[0], 'momenta':[0]}}
            parent = matrix_free.compile_hamiltonian(doc, memory_bytes=2**30)
            block = conserved_sectors.prepare(parent, selection, memory_bytes=2**30)
            if dense:
                self.assertGreater(block.assembly_cost['maximum_row_contributions'], len(parent.terms))
            else:
                self.assertLess(linalg.norm(block.matrix.toarray(), 2), 10.)
                self.assertGreater(block.conversion_error, 1e-3)
            model = interpret(doc)
            physical = np.asarray(model.matrix(model.full_basis()), np.complex128)
            physical = physical[np.ix_(block.physical_indices, block.physical_indices)]
            q = block.physical_states(np.eye(block.shape[0], dtype=block.dtype))
            self.assertLessEqual(linalg.norm(physical @ q - q @ block.matrix, 2), block.conversion_error)

    def test_complete_archive_reopen_and_physical_measurements(self):
        from types import SimpleNamespace
        from autotqft.realization import low_energy, low_energy_run
        doc, charges = periodic_model('spinless_fermion', (6,), complex_hopping=True)
        selection = {'charges': charges, 'label': [3], 'translation': {'axes': [0], 'momenta': [1]}}
        result = low_energy.solve_sector_dense(doc, sector=selection, memory_bytes=2**30)
        self.assertEqual(result.summary()['dimension'], 3)
        self.assertEqual(result.states.shape, (20, 3))
        self.assertEqual(result.sector['physical_coordinate_count'], 20)
        # The physical rounding budget includes the character basis, not
        # only native residuals and exact-to-double coefficient conversion.
        parent = matrix_free.compile_hamiltonian(doc, memory_bytes=2**30)
        block = conserved_sectors.prepare(parent, selection, memory_bytes=2**30)
        q = block.physical_states(np.eye(3, dtype=block.dtype))
        physical = np.asarray(interpret(doc).matrix(interpret(doc).full_basis()), np.complex128)
        expected = q.conj().T@physical[np.ix_(block.physical_indices, block.physical_indices)]@q
        error = float(linalg.norm(block.matrix.toarray()-expected, 2))
        self.assertLessEqual(error, block.assembly_cost['projection_roundoff_operator_norm_estimate'])
        self.assertGreater(block.conversion_error, parent.conversion_error)
        full = SimpleNamespace(model=result.model, energies=result.energies, quality=result.quality,
            states=conserved_sectors.lift(result.states, result.physical_indices, 64))
        expected = observables.ordinary_entanglement(full, [1, 3], regions=[[0, 2, 5]], memory_bytes=2**30)
        actual = observables.ordinary_entanglement(result, [1, 3], regions=[[0, 2, 5]], memory_bytes=2**30)
        for a, b in zip(actual['regions'][0]['states'], expected['regions'][0]['states']):
            self.assertAlmostEqual(a['entropy_nats'], b['entropy_nats'], places=12)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)/'run'
            binding = low_energy_run.save(result, root)
            original = {p.name: p.read_bytes() for p in root.iterdir()}
            reopened, _ = low_energy_run.reopen(root, expected_manifest_sha256=binding['sha256'], memory_bytes=2**30)
            np.testing.assert_array_equal(reopened.states, result.states)
            self.assertEqual(reopened.summary(), result.summary())
            self.assertEqual(original, {p.name: p.read_bytes() for p in root.iterdir()})

    def test_all_seven_families_joint_spectrum_subspaces_and_physical_actions(self):
        for family in ['spinless_fermion', 'spinful_fermion', 'hardcore_boson', 'boson',
                       'spin_half', 'spin_one', 'spin_three_half']:
            with self.subTest(family=family):
                doc, charges = periodic_model(family, complex_hopping=True)
                model = interpret(doc)
                # Independent column interpreter, no sparse row or orbit path.
                full = np.asarray(model.matrix(model.full_basis()), np.complex128)
                energies, vectors = linalg.eigh(full)
                parent = matrix_free.compile_hamiltonian(doc, memory_bytes=2**30)
                diagonal = conserved_sectors.partition(parent, charges, memory_bytes=2**30)
                all_energies, all_states = [], []
                for label, physical in diagonal['sectors'].items():
                    first = {'charges': charges, 'label': list(label), 'translation': {'axes': [0], 'momenta': [0]}}
                    counted = translation_sectors.count(parent, first)
                    self.assertEqual(sum(counted['momentum_dimensions'].values()), len(physical))
                    for k, dim in counted['momentum_dimensions'].items():
                        if not dim:
                            continue
                        selection = {**first, 'translation': {'axes': [0], 'momenta': list(k)}}
                        operator = conserved_sectors.prepare(parent, selection, memory_bytes=2**30)
                        q = operator.physical_states(np.eye(dim))
                        lifted = conserved_sectors.lift(q, operator.physical_indices, len(full))
                        np.testing.assert_allclose(lifted.conj().T@lifted, np.eye(dim), atol=2e-13)
                        np.testing.assert_allclose(full @ lifted, lifted @ operator.matrix.toarray(), atol=2e-12)
                        self.assertLessEqual(linalg.norm(full @ lifted - lifted @ operator.matrix, 2),
                                             operator.conversion_error)
                        np.testing.assert_allclose(operator.solver_states(q), np.eye(dim), atol=2e-13)
                        e, v = linalg.eigh(operator.matrix.toarray())
                        all_energies.extend(e)
                        all_states.append(lifted@v)
                        order = counted['orders'][1]
                        parities = [model.spaces[s].parities for s in model.assignment]
                        moved = observables.reorder_factors(lifted, parent.dimensions, parities, order)
                        np.testing.assert_allclose(moved, np.exp(2j*np.pi*k[0]/3)*lifted, atol=2e-12)
                sorting = np.argsort(all_energies)
                measured = np.asarray(all_energies)[sorting]
                frame = np.column_stack(all_states)[:, sorting]
                np.testing.assert_allclose(measured, energies, atol=2e-12)
                self.assertEqual(len(measured), len(full))
                starts = np.r_[0, np.flatnonzero(np.diff(energies) > 1e-9)+1, len(full)]
                for a, b in zip(starts[:-1], starts[1:]):
                    np.testing.assert_allclose(frame[:, a:b]@frame[:, a:b].conj().T,
                                               vectors[:, a:b]@vectors[:, a:b].conj().T, atol=2e-11)

    def test_two_dimensional_geometry_and_no_diagonal_charge(self):
        for family in ['spinless_fermion', 'hardcore_boson']:
            for reverse in [False, True]:
                doc, _ = periodic_model(family, (2, 3), reverse=reverse)
                parent = matrix_free.compile_hamiltonian(doc, memory_bytes=2**30)
                full, _ = parent.sparse_matrix(memory_bytes=2**30)
                energies, vectors = linalg.eigh(full.toarray())
                actual, frames = [], []
                for k in product(range(2), range(3)):
                    selection = {'charges': [], 'label': [], 'translation': {'axes': [0, 1], 'momenta': list(k)}}
                    operator = conserved_sectors.prepare(parent, selection, memory_bytes=2**30)
                    e, v = linalg.eigh(operator.matrix.toarray())
                    actual.extend(e)
                    frame = operator.physical_states(v)
                    frames.append(frame)
                    np.testing.assert_allclose(full@frame, frame*e, atol=2e-12)
                    self.assertEqual(operator.dtype, np.float64 if k[1] == 0 else np.complex128)
                np.testing.assert_allclose(sorted(actual), energies, atol=2e-12)
                frame = np.column_stack(frames)
                np.testing.assert_allclose(frame @ frame.conj().T, np.eye(len(full.toarray())), atol=2e-12)

    def test_broken_symmetry_open_axes_noncommuting_charges_and_empty_sectors(self):
        doc, charges = periodic_model('spinless_fermion')
        selection = {'charges': charges, 'label': [1], 'translation': {'axes': [0], 'momenta': [0]}}
        bad = deepcopy(doc)
        bad['domains']['bond']['records'].pop()
        with self.assertRaises(ReferenceUnavailable):
            conserved_sectors.prepare(matrix_free.compile_hamiltonian(bad, memory_bytes=2**30), selection, memory_bytes=2**30)
        bad = deepcopy(doc)
        bad['instance']['periodic'] = [False]
        with self.assertRaises(ValueError):
            conserved_sectors.prepare(matrix_free.compile_hamiltonian(bad, memory_bytes=2**30), selection, memory_bytes=2**30)
        parent = matrix_free.compile_hamiltonian(doc, memory_bytes=2**30)
        empty = {**selection, 'label': [0], 'translation': {'axes': [0], 'momenta': [1]}}
        self.assertEqual(translation_sectors.count(parent, empty)['dimension'], 0)
        with self.assertRaisesRegex(ValueError, 'empty'):
            conserved_sectors.prepare(parent, empty, memory_bytes=2**30)
        zero = deepcopy(doc)
        zero['terms'] = []
        asymmetric = {**selection, 'charges': [{'kind': 'sum', 'local_values': [[0, 1], [0, 2], [0, 3]]}]}
        with self.assertRaisesRegex(ValueError, 'commute'):
            conserved_sectors.prepare(matrix_free.compile_hamiltonian(zero, memory_bytes=2**30), asymmetric, memory_bytes=2**30)


if __name__ == '__main__':
    unittest.main()
