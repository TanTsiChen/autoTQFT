"""Consumer controls, not evidence for a microscopic topological phase."""
from copy import deepcopy
from types import SimpleNamespace
import unittest

from autotqft.realization.comparison_program import assessment_facts, finite_quantity_comparison
from autotqft.realization.spectral_window import screen
from autotqft.realization.study_handoff_test import comparison_args, json_text


def spectrum(energies=(0., .03, 1., 1.1), error=1e-14):
    return screen({'status': 'computed', 'dimension': len(energies), 'energies': list(energies),
        'quality': {'status': 'passed_finite_matrix_checks', 'coverage': 'complete_unreduced_finite_product_space',
                    'ordered_energy_error_estimate': error}}, {'multiplet_ratio_max': .1})


def dimension_prediction(q):
    # Supplied finite count for consumer testing, not a category certificate.
    return {'status': 'interpreted', 'derived_data': {
        'closed_surface_ground_space': {'examples': [{'genus': 1, 'dimension': q}]}}}


def discrimination(quantities):
    keys = ['quantities/q0001.json', 'quantities/q0002.json']
    resources = {key: json_text({**value, 'observation': {'resource': 'inputs/spectrum.json'}}).encode()
                 for key, value in zip(keys, quantities)}
    resources['inputs/alternative.json'] = b'{}'
    session = SimpleNamespace(index={'numerical_resources': {}, 'numerical': {}}, resources=resources,
        kinds={'inputs/interpretation.json': 'physical_interpretation', 'inputs/alternative.json': 'reference'},
        ledger={'quantity_comparisons': [{'resource': key} for key in keys]})
    args = comparison_args()
    args['comparisons'][0].update(relation='compatible', evidence_resources=[keys[0]])
    args['comparisons'].append({**deepcopy(args['comparisons'][0]), 'relation': 'tension',
        'target_resources': ['inputs/alternative.json'], 'evidence_resources': [keys[1]]})
    args['summary']['assessment']['discrimination'] = 'DISTINGUISHES_TARGET_WITHIN_TESTED_SET'
    args['tested_alternatives'] = [{'hypothesis_resource': 'inputs/alternative.json',
                                   'comparison_indices': [1], 'result': 'disfavored'}]
    return assessment_facts(args, session)


class FiniteSpectralComparisonTest(unittest.TestCase):
    model = {'instance': {'shape': [2, 2], 'periodic': [True, True]}}

    def compare(self, observation, q=2, **options):
        return finite_quantity_comparison('closed_surface_dimension', dimension_prediction(q),
                                          observation, self.model, **options)

    def test_available_estimates_are_not_a_positive_gap_or_allocation_gate(self):
        for energies, error in (((0., .03, 1., 1.1), 1e-14), ((0., 1., 1., 2.), .1),
                                ((0., 1., 1.+1e-9, 2.), 1e-7)):
            observed = spectrum(energies, error)
            observed['candidate_q'] = []
            original = deepcopy(observed)
            result = self.compare(observed)
            self.assertEqual(result['status'], 'compared')
            self.assertEqual(result['hypothesis_analysis']['status'], 'finite_spectral_estimates_available')
            self.assertFalse(result['hypothesis_analysis']['blind_screen_candidate'])
            self.assertEqual(observed, original)
        self.assertFalse(result['hypothesis_analysis']['finite_gap_resolved'])

    def test_missing_coverage_and_exterior_levels_keep_the_prediction(self):
        full = spectrum()
        unordered = deepcopy(full)
        unordered['prefixes'][1]['gap_assessment']['spectral_prefix_supported'] = False
        cases = [({}, 2, 'prefix_not_returned'), (full, 5, 'prefix_not_returned'),
                 (full, 4, 'exterior_gap_unavailable'), (unordered, 2, 'ordered_spectrum_unresolved'),
                 ({**full, 'sector': {'parity': 'even'}}, 2, 'global_sector_ordering_unavailable'),
                 ({**full, 'prefix_basis': 'complete_selected_sector'}, 2, 'global_sector_ordering_unavailable')]
        for observed, q, status in cases:
            with self.subTest(status=status, q=q):
                result = self.compare(observed, q)
                self.assertEqual(result['status'], 'observation_unavailable')
                self.assertEqual(result['predicted_dimension'], q)
                self.assertEqual(result['hypothesis_analysis']['status'], status)
                self.assertEqual([p['q'] for p in result['prefixes']], [p['q'] for p in observed.get('prefixes', [])])
        result = finite_quantity_comparison('closed_surface_dimension', dimension_prediction(2), full,
            {'instance': {'shape': [4], 'periodic': [True]}})
        self.assertEqual(result['hypothesis_analysis']['status'], 'geometry_unsupported')
        self.assertEqual(result['status'], 'observation_unavailable')

    def test_parity_predictions_need_the_corresponding_whole_parity_spectrum(self):
        # Explicit supplied spin-space coordinates for a consumer control.
        prediction = {'status': 'interpreted', 'physical_scope': {'type': 'fermionic_spin_torus'},
            'derived_data': {'sectors': {'11': {'dimensions': {'even': 2, 'odd': 2, 'total': 4}}},
                             'spin_convention': 'test coordinates', 'surface_assumptions': 'conditional count'}}
        full = spectrum((0., .03, 1., 1.1, 2.))
        union = {**full, 'prefix_basis': 'compared_sector_union',
                 'sector': {'physical_full_dimension': 8, 'scoped_dimension': 8}}
        restricted = {**full, 'sector': {'selection': {
            'charges': [{'kind': 'product', 'local_values': [[1, -1]]*3}], 'label': [1]}}}
        def compare(observed, parity='even', **extra):
            return finite_quantity_comparison('closed_surface_dimension', prediction, observed, self.model,
                spin_surface={'sector': '11', 'parity': parity, 'physical_interpretation':
                    'Declared test identification; not inferred from a product symmetry.', **extra})
        for parity in ('even', 'odd'):
            for observed in (full, union):
                self.assertEqual(compare(observed, parity)['hypothesis_analysis']['status'], 'parity_unresolved')
            selected = {**full, 'sector': {'parity': parity}}
            self.assertEqual(compare(selected, parity)['status'], 'compared')
            self.assertEqual(compare(selected, 'odd' if parity == 'even' else 'even')
                             ['hypothesis_analysis']['status'], 'parity_mismatch')
            self.assertEqual(compare(selected, 'total')['status'], 'observation_unavailable')
        self.assertEqual(compare(union, 'total')['status'], 'compared')
        self.assertEqual(compare(restricted)['hypothesis_analysis']['status'], 'parity_unresolved')
        self.assertEqual(compare(restricted, even_product_eigenvalue=1)['status'], 'compared')
        self.assertEqual(compare(restricted, even_product_eigenvalue=-1)['hypothesis_analysis']['status'], 'parity_mismatch')
        for extra in ({'translation': {'axes': [0], 'momenta': [0]}},
                      {'charges': restricted['sector']['selection']['charges']*2, 'label': [1, 1]}):
            selected = deepcopy(restricted)
            selected['sector']['selection'].update(extra)
            self.assertEqual(compare(selected, even_product_eigenvalue=1)['status'], 'observation_unavailable')

    def test_unavailable_counts_cannot_distinguish_even_with_old_outer_status(self):
        full = spectrum()
        for observed, counts in (({}, (2, 3)), (full, (6, 7)),
                                 ({**full, 'sector': {'parity': 'odd'}}, (2, 3)),
                                 (full, (5, 2)), (full, (2, 5))):
            records = [self.compare(observed, q) for q in counts]
            for old_status in (False, True):
                if old_status:
                    records = [{**r, 'status': 'compared'} for r in records]
                with self.subTest(counts=counts, old_status=old_status), self.assertRaisesRegex(ValueError, 'unavailable|Unavailable'):
                    discrimination(records)
        self.assertEqual(discrimination([self.compare(full, q) for q in (2, 3)])['target_comparison_indices'], [0])

    def test_series_discrimination_uses_only_available_points(self):
        records = []
        for q in (2, 3):
            good = self.compare(spectrum(), 2)
            missing = self.compare({}, q)
            records.append({'quantity': 'closed_surface_dimension', 'status': 'compared',
                'predicted_dimension': 2, 'hypothesis_series': [
                    {'plan': 'p0001', 'hypothesis_analysis': good['hypothesis_analysis']},
                    {'plan': 'p0002', 'hypothesis_analysis': missing['hypothesis_analysis']}]})
        with self.assertRaisesRegex(ValueError, 'Equal measured coarse'):
            discrimination(records)
        # A higher count exists only in the unavailable part of a series.
        records[1]['predicted_dimension'] = 3
        records[1]['hypothesis_series'][0]['hypothesis_analysis']['status'] = 'prefix_not_returned'
        with self.assertRaisesRegex(ValueError, 'unavailable'):
            discrimination(records)


if __name__ == '__main__':
    unittest.main()
