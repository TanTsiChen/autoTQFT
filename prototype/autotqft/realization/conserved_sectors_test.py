"""Full physical-spectrum and eigenstate accounting across conserved sectors."""

from copy import deepcopy
import unittest

import numpy as np
from scipy import linalg

from autotqft.lattice.operators import standard_local_space
from autotqft.realization import conserved_sectors as sectors, matrix_free, ed_qualification
from autotqft.realization.dense_reference import ReferenceUnavailable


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
