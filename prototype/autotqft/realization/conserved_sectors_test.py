"""Full physical-spectrum and eigenstate accounting across conserved sectors."""

from copy import deepcopy
import unittest

import numpy as np
from scipy import linalg

from autotqft.lattice.operators import standard_local_space
from autotqft.realization import conserved_sectors as sectors, matrix_free, ed_qualification
from autotqft.realization.dense_reference import ReferenceUnavailable


class SectorSpectrumUnionTest(unittest.TestCase):
    dimensions = [2, 2]
    charges = [{'kind': 'sum', 'local_values': [[0, 1], [0, 1]]}]

    def entry(self, label, values, *, status='passed_returned_pair_checks'):
        dimension = {0: 1, 1: 2, 2: 1}[label]
        return {'id': 'sector'+str(label), 'label': [label], 'summary': {
            'method': 'any_qualified_hermitian_solver', 'dimension': dimension,
            'basis': {'local_dimensions': self.dimensions, 'sector': {
                'dimension': dimension, 'full_dimension': 4,
                'selection': {'charges': self.charges, 'label': [label]},
                'invariance': [dict(self.charges[0], status='exact')]}},
            'energies': values, 'quality': {'status': status, 'residuals': [1e-13]*len(values),
                'orthonormality_frobenius_error': 1e-14},
            'costs': {'operator': {'conversion_operator_norm_error_estimate': 0.}}}}

    def combined(self, entries, **kwargs):
        return sectors.combine_spectra(self.dimensions, self.charges, entries,
            qs=kwargs.pop('qs', [1, 2, 4]), memory_bytes=kwargs.pop('memory_bytes', 2**29),
            subspace_tolerance=1e-7, **kwargs)

    def test_complete_partition_keeps_cross_sector_degeneracy_and_source_indices(self):
        entries = [self.entry(0, [5.]), self.entry(1, [-3., 2.]), self.entry(2, [-3.])]
        before = deepcopy(entries)
        result = self.combined(entries)
        self.assertEqual(entries, before)
        self.assertEqual(result['status'], 'complete_finite_spectrum')
        self.assertEqual([x['energy'] for x in result['levels']], [-3., -3., 2., 5.])
        self.assertEqual([(x['label'], x['sector_index']) for x in result['levels']],
                         [([1], 1), ([2], 1), ([1], 2), ([0], 1)])
        self.assertFalse(result['prefixes'][0]['subspace_supported'])
        self.assertTrue(result['prefixes'][1]['subspace_supported'])
        self.assertGreater(result['prefixes'][1]['gap_lower_estimate'], 4.999)
        self.assertTrue(result['prefixes'][2]['subspace_supported'])
        self.assertIsNone(result['selected_manifold_count'])
        self.assertEqual(result, self.combined(list(reversed(entries))))

    def test_missing_failed_or_partial_sector_never_becomes_global_coverage(self):
        good = [self.entry(0, [5.]), self.entry(1, [-3., 2.]), self.entry(2, [-3.])]
        cases = [good[:1]+good[2:], [good[0], self.entry(1, [-3.]), good[2]],
                 [good[0], self.entry(1, [-3., 2.], status='failed_returned_pair_checks'), good[2]],
                 [good[0], {'id': 'missing', 'label': [1], 'summary': None}, good[2]]]
        for entries in cases:
            with self.subTest(entries=entries):
                result = self.combined(entries)
                self.assertFalse(result['lowest_indices_checked'])
                self.assertEqual(result['unresolved_dimension'], 2)
                self.assertTrue(all(not row['subspace_supported'] for row in result['prefixes']))
                self.assertTrue(all(row.get('gap_lower_estimate', 0.) == 0. for row in result['prefixes']))

    def test_partition_mismatch_duplicate_and_missing_invariance_are_refused(self):
        good = [self.entry(0, [5.]), self.entry(1, [-3., 2.]), self.entry(2, [-3.])]
        with self.assertRaisesRegex(ValueError, 'distinct'):
            self.combined(good+[good[0]])
        for field, value in [('dimension', 2), ('full_dimension', 5), ('invariance', [])]:
            wrong = deepcopy(good); wrong[0]['summary']['basis']['sector'][field] = value
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, 'dimension accounting'):
                self.combined(wrong)
        with self.assertRaises(ReferenceUnavailable):
            self.combined(good, memory_bytes=2**20)

    def test_full_partition_count_does_not_resolve_directions_below_state_precision(self):
        entries = [self.entry(0, [5.]), self.entry(1, [-3., 2.]), self.entry(2, [-3.+1e-10])]
        entries[2]['summary']['quality']['residuals'] = [1e-8]
        result = self.combined(entries)
        self.assertTrue(result['lowest_indices_checked'])
        self.assertFalse(result['prefixes'][0]['subspace_supported'])
        self.assertTrue(result['prefixes'][1]['subspace_supported'])

    def test_uncomputed_large_space_uses_exact_counts_without_full_space_arrays(self):
        dimensions = [2]*40
        charges = [{'kind': 'sum', 'local_values': [[0, 1]]*40}]
        result = sectors.combine_spectra(dimensions, charges, [{'id': 'two', 'label': [2], 'summary': None}],
            qs=[1], memory_bytes=2**29, subspace_tolerance=1e-7)
        self.assertEqual(result['full_dimension'], 2**40)
        self.assertEqual(result['sector_count'], 41)
        self.assertEqual(next(r['dimension'] for r in result['sectors'] if r['label'] == [2]), 780)
        self.assertEqual(result['levels'], [])
        self.assertEqual(result['resource_estimate']['loaded_state_columns'], 0)


def model_for(family, *, twice_spin=None, complex_hopping=False):
    options = {'cutoff': 2} if family == 'boson' else {'twice_spin': twice_spin} if family == 'spin' else {}
    space = standard_local_space(family, **options)
    names = ['a', 'b', 'c']
    doc = {'format': 'lattice-model@v2', 'units': {'energy': 'E', 'length': 'a'},
        'lattice': {'vectors': [[1]], 'basis': [{'id': name, 'position': [i]} for i, name in enumerate(names)]},
        'local_spaces': {'Q': space}, 'assignment': {name: 'Q' for name in names},
        'reference_order': {'axes': [0], 'basis': names},
        'domains': {'cell': {'members': names, 'records': [{'id': 'r', 'members': {
            name: {'basis': name, 'cell': [0]} for name in names}}]}},
        'instance': {'shape': [1], 'periodic': [False], 'parameters': {}}, 'terms': []}
    spin = family == 'spin' or family.startswith('spin_')
    pairs = [('ud', 'u'), ('dd', 'd')] if family == 'spinful_fermion' else [('plus', 'minus')] if spin else [('ad', 'a')]
    density = 'nu' if family == 'spinful_fermion' else 'z' if spin else 'n'
    for i, (a, b) in enumerate([('a', 'b'), ('b', 'c'), ('c', 'a')]):
        for creation, annihilation in pairs:
            doc['terms'].append({'id': f't{len(doc["terms"])}', 'domain': 'cell',
                'coefficient': {'complex': [{'rational': [1, 2]}, {'rational': [i+1, 8]}]} if complex_hopping else {'rational': [1, 2]},
                'operators': [['Q', creation, a], ['Q', annihilation, b]], 'hc': True})
        doc['terms'].append({'id': f't{len(doc["terms"])}', 'domain': 'cell', 'coefficient': {'rational': [3, 8]},
            'operators': [['Q', density, a], ['Q', density, b]]})
    dimension = len(space['basis']['states'])
    local = [0, 1, 1, 2] if family == 'spinful_fermion' else list(range(dimension))
    if spin:
        local = list(range(dimension-1, -dimension, -2))
    return doc, [{'kind': 'sum', 'local_values': [local]*3}]


class ConservedSectorsTest(unittest.TestCase):
    def test_every_sector_reproduces_full_actions_spectra_and_eigenspaces(self):
        families = ['spinless_fermion', 'spinful_fermion', 'hardcore_boson', 'boson',
                    'spin_half', 'spin_one', 'spin_three_half', 'spin']
        for family in families:
            for complex_hopping in (False, True):
                with self.subTest(family=family, complex=complex_hopping):
                    document, charges = model_for(family, twice_spin=4, complex_hopping=complex_hopping)
                    operator = matrix_free.compile_hamiltonian(document, memory_bytes=2**30)
                    partitioned = sectors.partition(operator, charges, memory_bytes=2**30)
                    self.assertEqual(partitioned['accounted_dimension'], operator.shape[0])
                    matrix = np.asarray(operator.model.matrix(operator.model.full_basis()), dtype=np.complex128)
                    if not complex_hopping:
                        matrix = matrix.real.copy()
                    values, vectors = [], []
                    for label, indices in partitioned['sectors'].items():
                        selected = sectors.select(operator, charges, label, memory_bytes=2**30)
                        np.testing.assert_array_equal(selected['sectors'][label], indices)
                        self.assertEqual(sum(selected['sector_dimensions'].values()), operator.shape[0])
                        block, cost = sectors.sparse_block(operator, partitioned, label, memory_bytes=2**30)
                        self.assertEqual(block.dtype, operator.dtype)
                        np.testing.assert_allclose(block.toarray(), matrix[np.ix_(indices, indices)], atol=1e-14)
                        e, v = linalg.eigh(block.toarray(), driver='evd')
                        lifted = sectors.lift(v, indices, operator.shape[0])
                        np.testing.assert_allclose(matrix @ lifted, lifted*e, atol=2e-13)
                        values.extend(e)
                        vectors.append(lifted)
                    order = np.argsort(values)
                    e, v = linalg.eigh(matrix, driver='evd')
                    checked = ed_qualification.assess_eigenpairs(np.asarray(values)[order],
                        np.column_stack(vectors)[:, order], e, v, requested_count=len(e),
                        energy_tolerance=1e-10, subspace_tolerance=1e-8, cluster_tolerance=1e-10)
                    self.assertEqual(checked['status'], 'passed', checked)

    def test_parity_allows_pairing_while_particle_number_is_refused(self):
        document, charges = model_for('spinless_fermion', complex_hopping=True)
        document['terms'].append({'id': 'pair', 'domain': 'cell', 'coefficient': 1,
            'operators': [['Q', 'ad', 'a'], ['Q', 'ad', 'b']], 'hc': True})
        operator = matrix_free.compile_hamiltonian(document, memory_bytes=2**30)
        with self.assertRaisesRegex(ReferenceUnavailable, 'conservation'):
            sectors.partition(operator, charges, memory_bytes=2**30)
        parity = [{'kind': 'product', 'local_values': [[1, -1]]*3}]
        partitioned = sectors.partition(operator, parity, memory_bytes=2**30)
        self.assertEqual({label: len(rows) for label, rows in partitioned['sectors'].items()}, {(-1,): 4, (1,): 4})
        for label, rows in partitioned['sectors'].items():
            np.testing.assert_array_equal(sectors.select(operator, parity, label, memory_bytes=2**30)['sectors'][label], rows)
            block, _ = sectors.sparse_block(operator, partitioned, label, memory_bytes=2**30)
            identity = sectors.lift(np.eye(len(rows)), rows, 8)
            np.testing.assert_allclose(operator @ identity, sectors.lift(block.toarray(), rows, 8), atol=1e-15)
        changed = deepcopy(document)
        changed['terms'].append({'id': 'odd', 'domain': 'cell', 'coefficient': 1,
            'operators': [['Q', 'ad', 'a']], 'hc': True})
        other = matrix_free.compile_hamiltonian(changed, memory_bytes=2**30)
        with self.assertRaisesRegex(ReferenceUnavailable, 'conservation'):
            sectors.sparse_block(other, partitioned, (1,), memory_bytes=2**30)

    def test_joint_spinful_numbers_account_for_every_state(self):
        document, _ = model_for('spinful_fermion')
        operator = matrix_free.compile_hamiltonian(document, memory_bytes=2**30)
        charges = [{'kind': 'sum', 'local_values': [local]*3} for local in ([0, 1, 0, 1], [0, 0, 1, 1])]
        partitioned = sectors.partition(operator, charges, memory_bytes=2**30)
        self.assertEqual(partitioned['accounted_dimension'], 64)
        self.assertEqual(len(partitioned['sectors']), 16)
        self.assertEqual(len(partitioned['sectors'][(1, 2)]), 9)
        chosen = sectors.select(operator, charges, [1, 2], memory_bytes=2**30)
        np.testing.assert_array_equal(chosen['sectors'][(1, 2)], partitioned['sectors'][(1, 2)])
        with self.assertRaisesRegex(ReferenceUnavailable, 'memory'):
            sectors.partition(operator, charges, memory_bytes=128*2**20)

    def test_direct_sector_generation_does_not_allocate_the_unreduced_space(self):
        import math
        document = ed_qualification._document(32, [])
        document['local_spaces']['Q'] = standard_local_space('spinless_fermion')
        operator = matrix_free.compile_hamiltonian(document, memory_bytes=2**29)
        charges = [{'kind': 'sum', 'local_values': [[0, 1]]*32}]
        chosen = sectors.select(operator, charges, [2], memory_bytes=2**28)
        rows = chosen['sectors'][(2,)]
        self.assertEqual(len(rows), math.comb(32, 2))
        self.assertEqual(sum(chosen['sector_dimensions'].values()), 2**32)
        self.assertTrue(all(int(i).bit_count() == 2 for i in rows))
        self.assertLess(chosen['estimated_peak_bytes'], 2**28)
        with self.assertRaisesRegex(ValueError, 'empty'):
            sectors.select(operator, charges, [33], memory_bytes=2**28)


if __name__ == '__main__':
    unittest.main()
