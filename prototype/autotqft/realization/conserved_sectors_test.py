"""Full physical-spectrum and eigenstate accounting across conserved sectors."""

from copy import deepcopy
import math
import unittest

import numpy as np
from scipy import linalg
from scipy import sparse

from autotqft.lattice.operators import standard_local_space
from autotqft.realization import conserved_sectors as sectors, matrix_free, ed_qualification, low_energy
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
        self.assertEqual(self.combined(good, memory_bytes=1)['prefixes'], self.combined(good)['prefixes'])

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


class PartialSectorSpectrumTest(unittest.TestCase):
    dimensions = [2]*4
    charges = [{'kind': 'product', 'local_values': [[1, -1]]*4}]

    def problem(self, *, complex_values=False, counts=(3, 3), omit_lowest=False, spectra=None):
        """Independent block construction, subset EVR and full physical EVD."""
        rng = np.random.default_rng(491)
        dtype = np.complex128 if complex_values else np.float64
        matrix = np.zeros((16, 16), dtype=dtype)
        entries, frames = [], {}
        spectra = spectra or ([-4., -4., 1., 2., 3., 4., 5., 6.], [-4., -1., 1., 2., 3., 4., 5., 6.])
        for label, spectrum, count in zip((-1, 1), spectra, counts):
            rows = np.array([i for i in range(16) if (-1)**i.bit_count() == label], np.int64)
            draw = rng.normal(size=(8, 8)).astype(dtype)
            if complex_values:
                draw += 1j*rng.normal(size=draw.shape)
            unitary = linalg.qr(draw)[0]
            block = (unitary*np.array(spectrum)) @ unitary.conj().T
            matrix[np.ix_(rows, rows)] = block
            first = 1 if omit_lowest and label == -1 else 0
            values, vectors = linalg.eigh(block, subset_by_index=[first, first+count-1], driver='evr')
            quality = low_energy.validate_pairs(block, values, vectors, tolerance=1e-9)
            quality['index_guard'] = low_energy.index_coverage(sparse.csr_array(block), values, quality,
                conversion_error=0., memory_bytes=2**29)
            key = f'parity{label}'
            entries.append({'id': key, 'label': [label], 'summary': {
                'method': 'scipy_subset_evr', 'dimension': 8,
                'basis': {'local_dimensions': self.dimensions, 'sector': {
                    'dimension': 8, 'full_dimension': 16,
                    'selection': {'charges': self.charges, 'label': [label]},
                    'invariance': [dict(self.charges[0], status='exact')]}},
                'energies': values.tolist(), 'quality': quality,
                'costs': {'operator': {'conversion_operator_norm_error_estimate': 0.}}, 'window': {}}})
            lifted = np.zeros((16, count), dtype=dtype)
            lifted[rows] = vectors
            frames[key] = lifted
        return entries, frames, linalg.eigh(matrix, driver='evd')

    def combined(self, entries, qs=(1, 2, 3, 4)):
        return sectors.combine_spectra(self.dimensions, self.charges, entries,
            qs=list(qs), memory_bytes=2**29, subspace_tolerance=1e-7)

    def test_partial_spectra_match_full_order_and_complete_cluster_projectors(self):
        for complex_values in (False, True):
            with self.subTest(complex=complex_values):
                entries, frames, (energies, states) = self.problem(complex_values=complex_values)
                before = deepcopy(entries)
                result = self.combined(entries)
                self.assertEqual(entries, before)
                self.assertEqual(result['status'], 'checked_lowest_prefix')
                self.assertEqual(result['complete_spectrum_dimension'], 0)
                self.assertEqual(result['total_returned_count'], 6)
                self.assertEqual(result['lowest_indices_checked_through_count'], 6)
                np.testing.assert_allclose([r['energy'] for r in result['levels']], energies[:5], atol=2e-14)
                self.assertEqual([r['subspace_supported'] for r in result['prefixes']], [False, False, True, True])
                for q in (3, 4):
                    selected = np.column_stack([frames[r['source']][:, r['sector_index']-1]
                                                for r in result['levels'][:q]])
                    np.testing.assert_allclose(selected @ selected.conj().T,
                        states[:, :q] @ states[:, :q].conj().T, atol=3e-14)

    def test_cut_degeneracy_requests_only_the_limiting_sector(self):
        entries, _, _ = self.problem(counts=(1, 3))
        result = self.combined(entries, (3,))
        self.assertEqual(result['lowest_indices_checked_through_count'], 0)
        prefix = result['prefixes'][0]
        self.assertFalse(prefix['subspace_supported'])
        self.assertEqual([r['label'] for r in prefix['required_sectors']], [[-1]])
        self.assertEqual(prefix['required_sectors'][0]['reason'], 'extend_sector_window')
        self.assertGreater(prefix['required_sectors'][0]['next_requested_count'], 1)
        expanded, _, reference = self.problem(counts=(3, 3))
        accepted = self.combined(expanded, (3,))
        self.assertTrue(accepted['prefixes'][0]['subspace_supported'])
        np.testing.assert_allclose([r['energy'] for r in accepted['levels']], reference[0][:4], atol=2e-14)

    def test_small_residuals_and_a_wrong_lowest_k_do_not_supply_coverage(self):
        entries, _, _ = self.problem(omit_lowest=True)
        self.assertLess(max(entries[0]['summary']['quality']['residuals']), 1e-13)
        self.assertEqual(entries[0]['summary']['quality']['index_guard']['status'], 'failed')
        result = self.combined(entries, (3,))
        self.assertFalse(result['lowest_indices_checked'])
        self.assertEqual(result['prefixes'][0]['required_sectors'][0]['reason'], 'lowest_k_spectrum_error')
        for entry in entries:
            entry['summary']['quality'].pop('index_guard')
        unresolved = self.combined(entries, (3,))
        self.assertFalse(unresolved['prefixes'][0]['subspace_supported'])
        self.assertEqual(unresolved['prefixes'][0]['gap_lower_estimate'], 0.)

    def test_missing_failed_empty_and_count_conflict_are_distinct(self):
        entries, _, _ = self.problem()
        missing = self.combined(entries[:1], (3,))
        self.assertEqual(missing['prefixes'][0]['required_sectors'][0]['reason'], 'not_supplied')
        failed = deepcopy(entries)
        failed[1]['summary']['quality']['status'] = 'failed_returned_pair_checks'
        result = self.combined(failed, (3,))
        self.assertFalse(result['lowest_indices_checked'])
        self.assertFalse(result['prefixes'][0]['subspace_supported'])
        self.assertEqual(result['prefixes'][0]['required_sectors'][0]['reason'], 'failed_returned_pair_checks')
        conflict = deepcopy(entries)
        conflict[1]['summary']['quality']['interval_count_evidence'] = {'frame_conflict': True}
        result = self.combined(conflict, (3,))
        self.assertEqual(result['prefixes'][0]['required_sectors'][0]['reason'], 'interval_count_conflict')
        result = self.combined(entries+[{'id': 'empty', 'label': [0], 'summary': None}], (3,))
        self.assertTrue(result['lowest_indices_checked'])
        self.assertEqual(next(r for r in result['sectors'] if r['label'] == [0])['status'], 'empty_sector')

    def test_checked_interval_prefixes_need_no_complete_sector_spectrum(self):
        entries, _, _ = self.problem()
        for entry in entries:
            summary = entry['summary']
            quality = summary['quality']
            quality.pop('index_guard')
            # These spectra are explicitly constructed above: exactly three
            # eigenvalues lie below 3/2 and the next exact value is 2.
            intervals = [{'count': 3, 'threshold': {'rational': [3, 2]},
                          'outside_lower_bound': {'rational': [2, 1]}}]
            checks, conflict = low_energy.counted_frame_checks(np.array(summary['energies']), quality, 0., intervals,
                                                               subspace_tolerance=1e-7)
            self.assertFalse(conflict)
            quality['interval_count_evidence'] = {'intervals': intervals, 'frame_checks': checks,
                                                  'frame_conflict': conflict}
        result = self.combined(entries, (3, 4))
        self.assertTrue(result['lowest_indices_checked'])
        self.assertTrue(all(r['subspace_supported'] for r in result['prefixes']))

    def test_empirical_windows_remain_empirical_after_combining_sectors(self):
        from autotqft.realization import spectral_window
        entries, _, (reference, _) = self.problem(counts=(4, 4))
        for entry in entries:
            summary = entry['summary']
            summary['quality'].pop('index_guard')
            # Supply retained evidence with a known true comparison spectrum;
            # this tests the join's scope, not the polynomial probe algorithm.
            summary['quality']['stability'] = {'observed_prefixes': [{'q': 3,
                'evidence': {'spectral_candidate': True, 'empirical_candidate': True}}]}
            summary['window']['search_assessment'] = {'status': 'empirically_checked',
                'checked_prefix_count': 3, 'complement_search': {
                    'method': spectral_window.POLYNOMIAL_METHOD,
                    'status': 'checked_no_missing_state_observed',
                    'parameters': {'tolerance': 1e-8},
                    'history': [{'lower_estimate': 3., 'uncertainty_margin': 1e-10,
                                 'constraint_overlap': 0.}]}}
        result = self.combined(entries, (3, 4))
        self.assertEqual(result['status'], 'empirical_lowest_prefix')
        self.assertFalse(result['lowest_indices_checked'])
        self.assertEqual(result['lowest_indices_checked_through_count'], 0)
        self.assertGreaterEqual(result['empirically_supported_through_count'], 4)
        self.assertTrue(all(r['subspace_supported'] for r in result['prefixes']))
        np.testing.assert_allclose([r['energy'] for r in result['levels']], reference[:5], atol=2e-14)
        entries[0]['summary']['window']['search_assessment']['status'] = 'unresolved'
        unresolved = self.combined(entries, (3,))
        self.assertEqual(unresolved['status'], 'global_coverage_unresolved')
        self.assertFalse(unresolved['prefixes'][0]['subspace_supported'])

    def test_index_reference_resolution_limits_gap_and_subspace_claim(self):
        entries, _, _ = self.problem()
        for entry in entries:
            # A low-resolution indexed reference must not acquire the much
            # smaller Ritz residual as its ordered-energy accuracy.
            entry['summary']['quality']['tolerance'] = 2.
            entry['summary']['quality']['index_guard']['ordered_energy_error_estimate'] = 1.1
        result = self.combined(entries, (3, 4))
        self.assertEqual(result['ordered_index_error_allowance'], 1.1)
        self.assertFalse(result['prefixes'][1]['subspace_supported'])
        self.assertEqual(result['prefixes'][1]['gap_lower_estimate'], 0.)

    def test_generated_interleaved_partial_windows_against_full_diagonalization(self):
        for seed in range(40):
            rng = np.random.default_rng(31900+seed)
            spectra = [(np.sort(rng.integers(-9, 13, size=8))/4).tolist() for _ in range(2)]
            counts = tuple(int(x) for x in rng.integers(1, 8, size=2))
            with self.subTest(seed=seed, counts=counts):
                entries, frames, (energies, states) = self.problem(
                    spectra=spectra, counts=counts, complex_values=bool(seed % 2))
                result = self.combined(entries, range(1, sum(counts)+1))
                levels = result['levels']
                for row in result['prefixes']:
                    q = row['q']
                    if row.get('lowest_indices_checked'):
                        np.testing.assert_allclose([r['energy'] for r in levels[:q]], energies[:q], atol=2e-14)
                        self.assertLessEqual(row['gap_lower_estimate'], energies[q]-energies[q-1]+2e-14)
                    if row['subspace_supported']:
                        selected = np.column_stack([frames[r['source']][:, r['sector_index']-1] for r in levels[:q]])
                        np.testing.assert_allclose(selected @ selected.conj().T,
                            states[:, :q] @ states[:, :q].conj().T, atol=2e-13)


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
    def test_cheap_charge_domain_bound_covers_every_subsystem_and_charge_units(self):
        import itertools
        dimensions = [2, 3, 2, 2]
        charges = [{'kind': 'sum', 'local_values': [[-2, 1], [4, 0, -3], [1, 8], [5, 2]]},
                   {'kind': 'product', 'local_values': [[1, -1], [-1, 1, 1], [1, -1], [-1, 1]]}]
        bound = sectors.charge_table_size_bound(dimensions, charges)
        for size in range(1, 5):
            for order in itertools.permutations(range(4), size):
                entries = 1
                for begin in range(size):
                    axes = order[begin:]
                    labels = set()
                    for digits in itertools.product(*(range(dimensions[i]) for i in axes)):
                        labels.add((sum(charges[0]['local_values'][i][v] for i, v in zip(axes, digits)),
                                    math.prod(charges[1]['local_values'][i][v] for i, v in zip(axes, digits))))
                    entries += len(labels)
                self.assertLessEqual(entries, bound)
        scaled = deepcopy(charges)
        scaled[0]['local_values'] = [[-10**16*v+37*i for v in row]
                                     for i, row in enumerate(charges[0]['local_values'])]
        self.assertEqual(sectors.charge_table_size_bound(dimensions, scaled), bound)
        uniform = [{'kind': 'sum', 'local_values': [[0, 1]]*32}]
        wide = [{'kind': 'sum', 'local_values': [[0, 2**i] for i in range(32)]}]
        self.assertLess(sectors.charge_table_size_bound([2]*32, uniform), 2000)
        self.assertGreater(sectors.charge_table_size_bound([2]*32, wide), 2**32)

    def test_sector_product_initialization_uses_exact_counts_without_ed_indices(self):
        selection = {'charges': [{'kind': 'sum', 'local_values': [[0, 1]]*80}], 'label': [40]}
        first = sectors.product_state([2]*80, selection, memory_bytes=2**29, seed=19)
        self.assertEqual(first['selected_dimension'], math.comb(80, 40))
        self.assertEqual(sum(first['basis_indices']), 40)
        self.assertEqual(first, sectors.product_state([2]*80, selection, memory_bytes=2**29, seed=19))
        self.assertNotEqual(first['basis_indices'], sectors.product_state([2]*80, selection,
            memory_bytes=2**29, seed=20)['basis_indices'])
        charges = [{'kind': 'sum', 'local_values': [[0, 1, 2], [0, 1]]},
                   {'kind': 'product', 'local_values': [[1, -1, 1], [1, -1]]}]
        selection = {'charges': charges, 'label': [2, 1]}
        outcomes = set()
        for seed in range(20):
            value = sectors.product_state([3, 2], selection, memory_bytes=2**29, seed=seed)
            self.assertEqual(value['selected_dimension'], 2)
            outcomes.add(tuple(value['basis_indices']))
        self.assertEqual(outcomes, {(1, 1), (2, 0)})
        with self.assertRaisesRegex(ValueError, 'empty'):
            sectors.product_state([3, 2], dict(selection, label=[2, -1]), memory_bytes=2**29)

    def test_reused_exact_charge_evidence_stays_bound_to_charge_and_hamiltonian(self):
        document, charges = model_for('hardcore_boson', complex_hopping=True)
        events = []
        operator = matrix_free.compile_hamiltonian(document, memory_bytes=2**30, observer=events.append)
        evidence = operator.check_diagonal_charge(**charges[0])
        returned = next(event for event in events if event['phase'] == 'charge_check_return')
        self.assertTrue(returned['established'])
        self.assertEqual(returned['completed'], len(operator.exact_terms))
        self.assertEqual(returned['total'], len(operator.exact_terms))
        original = deepcopy(evidence)
        evidence['local_values'][0][1] = 17
        self.assertEqual(operator.check_diagonal_charge(**charges[0]), original)
        changed_charge = deepcopy(charges[0])
        changed_charge['local_values'][0] = [0, 2]
        with self.assertRaisesRegex(ReferenceUnavailable, 'conservation'):
            operator.check_diagonal_charge(**changed_charge)
        self.assertFalse(events[-1]['established'])
        def failed_observer(event):
            raise OSError('injected observation failure')
        independent = matrix_free.compile_hamiltonian(document, memory_bytes=2**30,
            observer=failed_observer)
        self.assertEqual(independent.check_diagonal_charge(**charges[0]), original)
        with self.assertRaisesRegex(ReferenceUnavailable, 'conservation'):
            independent.check_diagonal_charge(**changed_charge)
        document['terms'].append({'id': 'source', 'domain': 'cell', 'coefficient': 1,
            'operators': [['Q', 'ad', 'a']], 'hc': True})
        other = matrix_free.compile_hamiltonian(document, memory_bytes=2**30)
        # A same-dimensional object or changed exact expression cannot reuse
        # the earlier proof, even if its numerical arrays have not been rebuilt.
        for target in (other, operator):
            target.exact_terms = other.exact_terms
            with self.assertRaisesRegex(ReferenceUnavailable, 'conservation'):
                target.check_diagonal_charge(**charges[0])

    def test_weighted_transition_counts_match_explicit_product_rows(self):
        for family in ['spinless_fermion', 'spinful_fermion', 'hardcore_boson', 'boson',
                       'spin_half', 'spin_one', 'spin_three_half', 'spin']:
            with self.subTest(family=family):
                document, charges = model_for(family, twice_spin=4, complex_hopping=True)
                operator = matrix_free.compile_hamiltonian(document, memory_bytes=2**30)
                if family == 'spinful_fermion':
                    charges = [{'kind': 'sum', 'local_values': [[0, 1, 0, 1]]*3},
                               {'kind': 'sum', 'local_values': [[0, 0, 1, 1]]*3}]
                elif family == 'hardcore_boson':
                    charges += [{'kind': 'product', 'local_values': [[1, -1]]*3}]
                partitioned = sectors.partition(operator, charges, memory_bytes=2**30)
                # Enumerate dense tensor-product rows independently of the
                # integer charge convolution. This checks pre-cancellation
                # storage, which can exceed the final Hamiltonian's nnz.
                explicit = []
                for coefficient, factors, _ in operator.terms:
                    matrices = dict(factors)
                    term = np.array([[coefficient]], np.complex128)
                    for axis, dimension in enumerate(operator.dimensions):
                        term = np.kron(term, matrices.get(axis, np.eye(dimension)))
                    explicit.append(term)
                for label, rows in partitioned['sectors'].items():
                    selection = {'charges': charges, 'label': list(label)}
                    expected = sum(np.count_nonzero(term[rows]) for term in explicit)
                    counted = sectors.transition_count(operator, selection, memory_bytes=2**30)
                    self.assertEqual(counted['transition_entries_upper_bound'], expected)
                    before = operator.sparse_storage_estimate(len(rows))
                    after = operator.sparse_storage_estimate(len(rows), sector=selection)
                    block, cost = sectors.sparse_block(operator, partitioned, label, memory_bytes=2**30)
                    self.assertLessEqual(block.nnz, after['transition_entries_upper_bound'])
                    self.assertLessEqual(after['transition_entries_upper_bound'], before['transition_entries_upper_bound'])
                    self.assertEqual(cost['estimated_peak_bytes'], after['estimated_peak_bytes'])

    def test_large_charge_count_uses_no_physical_basis_enumeration(self):
        document = ed_qualification._document(40, [(1, 1, [(0, 'P'), (1, 'P')])])
        document['local_spaces']['Q']['operators']['P'] = {'matrix': [[0, 0], [0, 1]]}
        operator = matrix_free.compile_hamiltonian(document, memory_bytes=2**29)
        selection = {'charges': [{'kind': 'sum', 'local_values': [[0, 1]]*40}], 'label': [5]}
        counted = sectors.transition_count(operator, selection, memory_bytes=2**29)
        self.assertEqual(operator.shape[0], 2**40)
        self.assertEqual(counted['dimension'], math.comb(40, 5))
        self.assertEqual(counted['transition_entries_upper_bound'], math.comb(38, 3))
        self.assertLess(counted['estimated_counter_peak_bytes'], 2**28)

    def test_sector_storage_rejects_wrong_dimensions_and_physical_rows(self):
        document, charges = model_for('hardcore_boson')
        operator = matrix_free.compile_hamiltonian(document, memory_bytes=2**30)
        selection = {'charges': charges, 'label': [1]}
        with self.assertRaisesRegex(ValueError, 'dimension differs'):
            operator.sparse_storage_estimate(4, sector=selection)
        with self.assertRaisesRegex(ValueError, 'rows do not belong'):
            operator.sparse_matrix(np.array([0, 1, 2], np.int64), memory_bytes=2**30, sector=selection)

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
        small = sectors.partition(operator, charges, memory_bytes=1)
        self.assertEqual(small['accounted_dimension'], 64)
        for label, indices in partitioned['sectors'].items():
            np.testing.assert_array_equal(small['sectors'][label], indices)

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


class LargeProductCoordinatesTest(unittest.TestCase):
    def test_wide_coordinates_match_small_full_ed_and_physical_measurements(self):
        from types import SimpleNamespace
        from pathlib import Path
        import tempfile
        from autotqft.realization import dense_reference, observables, low_energy_run
        from autotqft.lattice.model import interpret

        for family in ('hardcore_boson', 'spinless_fermion', 'spinful_fermion',
                       'boson', 'spin_half', 'spin_one', 'spin_three_half'):
            with self.subTest(family=family):
                small, charges = model_for(family, complex_hopping=True)
                model, full, _ = dense_reference.assemble(small, max_dimension=64)
                d = model.spaces['Q'].dimension
                local = charges[0]['local_values'][0]
                target = 3*local[0]-4 if family.startswith('spin_') else 2
                rows = np.array([i for i in range(d**3)
                    if sum(local[(i//d**j) % d] for j in range(3)) == target], dtype=np.int64)
                # Complete small-space matrix assembly is independent of the
                # selected-coordinate sparse compiler under test.
                expected = full[np.ix_(rows, rows)]
                wide = deepcopy(small)
                wide['instance']['shape'] = [24]
                selection = {'charges': [
                    {'kind': 'sum', 'local_values': [local]*3+[[0]*d]*69},
                    {'kind': 'sum', 'local_values': [[0]*d]*3+[list(range(d))]*69}],
                    'label': [target, 0]}
                result = low_energy.solve_sector_dense(wide, sector=selection, memory_bytes=2**29)
                self.assertGreater(result.model.dimension, 2**64)
                self.assertEqual(result.physical_indices.dtype, object)
                self.assertEqual(result.physical_indices.tolist(), [int(i)*d**69 for i in rows])
                np.testing.assert_allclose(result.matrix.matrix.toarray(), expected, atol=2e-14)
                np.testing.assert_allclose(result.energies, linalg.eigvalsh(expected), atol=2e-14)
                self.assertLess(max(result.quality['residuals']), 2e-14)
                reference = SimpleNamespace(model=model, states=result.states,
                    energies=result.energies, quality=result.quality, physical_indices=rows)
                # Same physical columns, so degenerate eigenbasis choices
                # cannot masquerade as a change in entropy or matrix entries.
                for region in ([0], [0, 2]):
                    a = observables.ordinary_entanglement(reference, [len(rows)], regions=[region])
                    b = observables.ordinary_entanglement(result, [len(rows)], regions=[region])
                    self.assertEqual(a['regions'][0]['states'], b['regions'][0]['states'])
                    np.testing.assert_allclose(observables.region_density_matrices(reference, len(rows), region, memory_bytes=2**29),
                        observables.region_density_matrices(result, len(rows), region, memory_bytes=2**29), atol=2e-14)
                order = [2, 1, 0]
                a, ai = observables.compressed_unitary_action(model, result.states, rows,
                    [{'factor_permutation': order}], memory_bytes=2**29)
                b, bi = observables.compressed_unitary_action(result.model, result.states, result.physical_indices,
                    [{'factor_permutation': order+list(range(3, 72))}], memory_bytes=2**29)
                np.testing.assert_allclose(a, b, atol=2e-14)
                self.assertEqual(bi.tolist(), [int(i)*d**69 for i in ai])
                density = 'nu' if family == 'spinful_fermion' else 'z' if family.startswith('spin_') else 'n'
                products = [{'operators': [{'factor_index': i, 'operator': density} for i in (0, 2)]}]
                space = result.model.spaces[result.model.assignment[0]]
                wide_density = next(name for name in space.definitions if space.matrix(name) == model.spaces['Q'].matrix(density))
                wide_products = [{'operators': [{'factor_index': i, 'operator': wide_density} for i in (0, 2)]}]
                self.assertEqual(observables.product_diagnostics(reference, [len(rows)], products=products, memory_bytes=2**29)['products'][0]['prefixes'],
                    observables.product_diagnostics(result, [len(rows)], products=wide_products, memory_bytes=2**29)['products'][0]['prefixes'])
                with tempfile.TemporaryDirectory() as tmp:
                    archive = Path(tmp)/'state'
                    bound = low_energy_run.save(result, archive)
                    with np.load(archive/'states.npz', allow_pickle=False) as saved:
                        self.assertEqual(saved['physical_indices'].dtype.kind, 'U')
                        self.assertEqual(saved['states'].dtype, np.complex128)
                    loaded, _ = low_energy_run.load_frame(archive,
                        expected_manifest_sha256=bound['sha256'], memory_bytes=2**29)
                    np.testing.assert_array_equal(loaded.physical_indices, result.physical_indices)
                    np.testing.assert_array_equal(loaded.states, result.states)
                    self.assertEqual(observables.ordinary_entanglement(loaded, [1], regions=[[0]]),
                                     observables.ordinary_entanglement(result, [1], regions=[[0]]))

    def test_one_particle_sector_is_small_even_when_full_coordinates_are_not(self):
        from autotqft.realization import product_indices
        doc, _ = model_for('hardcore_boson', complex_hopping=True)
        doc['instance']['shape'] = [24]
        selection = {'charges': [{'kind': 'sum', 'local_values': [[0, 1]]*72}], 'label': [1]}
        result = low_energy.solve_sector_dense(doc, sector=selection, memory_bytes=2**29)
        self.assertEqual(result.states.shape, (72, 72))
        self.assertEqual(result.physical_indices.tolist(), [2**i for i in range(72)])
        self.assertLess(result.costs['estimate']['estimated_peak_bytes'], 2**29)
        self.assertGreater(product_indices.storage_bytes(2**72, 72), result.physical_indices.nbytes)
        with self.assertRaisesRegex(ReferenceUnavailable, 'native array indexing'):
            result.matrix.parent.materialize()
        with self.assertRaisesRegex(ReferenceUnavailable, 'native array indexing'):
            result.matrix.parent.diagonal()

    def test_standard_iterative_solvers_use_the_selected_dimension(self):
        from autotqft.realization.matrix_free_test import solve_isolated
        doc, _ = model_for('hardcore_boson', complex_hopping=True)
        doc['instance']['shape'] = [24]
        selection = {'charges': [{'kind': 'sum', 'local_values': [[0, 1]]*72}], 'label': [1]}
        reference = low_energy.solve_sector_dense(doc, sector=selection, memory_bytes=2**29)
        for solver in ('default', 'robust'):
            with self.subTest(solver=solver):
                result = solve_isolated(doc, initial_count=2, max_count=4,
                    minimum_count=2, memory_bytes=2**29, sector=selection, solver=solver)
                self.assertEqual(result.quality['status'], 'passed_returned_pair_checks')
                np.testing.assert_allclose(result.energies, reference.energies[:len(result.energies)], atol=1e-8)
                np.testing.assert_allclose(result.states[:, :1]@result.states[:, :1].conj().T,
                    reference.states[:, :1]@reference.states[:, :1].conj().T, atol=1e-7)
                self.assertEqual(result.states.shape[0], 72)
                self.assertEqual(result.physical_indices.tolist(), reference.physical_indices.tolist())

    def test_coordinate_types_and_archive_boundaries_remain_exact(self):
        from autotqft.realization import product_indices as pi
        for dimension in (2**63, 2**63+1, 2**64, 2**72, 3**72):
            rows = pi.array([0, dimension-1], dimension)
            self.assertEqual(rows.tolist(), [0, dimension-1])
            np.testing.assert_array_equal(pi.decode(pi.encode(rows, dimension), dimension), rows)
            self.assertEqual(pi.digits(rows, dimension//3, 3).dtype, np.dtype(np.intp))
        for wrong in ([0., 1.], [True, 2], [1, 0], [0, 0], [-1, 0], [0, 2**72]):
            with self.subTest(wrong=wrong), self.assertRaises((ValueError, OverflowError)):
                pi.array(wrong, 2**72)
        for wrong in (['0', '01'], ['0', '1.0'], ['0', '-1'], ['0', str(2**72)]):
            with self.subTest(archive=wrong), self.assertRaises(ValueError):
                pi.decode(np.array(wrong), 2**72)


if __name__ == '__main__':
    unittest.main()
