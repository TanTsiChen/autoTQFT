"""Exact interval geometry, range sensitivity and spectral-coverage controls."""
from copy import deepcopy
from fractions import Fraction as F
import json
import math
import unittest

import numpy as np
from scipy.optimize import linprog

from autotqft.realization import finite_size
from autotqft.realization import spectral_window
from autotqft.realization import finite_size as fs


def rational(value):
    return F(*value['rational'])


def comparison(values):
    return {'series': [{'q': 1, 'points': [{'shape': [i+4], 'gap_assessment': {
        'q': 1, 'spectral_prefix_supported': True, 'subspace_supported': True,
        'gap_interval_estimate': [value, value]}} for i, value in enumerate(values)]}]}


def model(powers=(), amplitude=0, remainder=3):
    return {'id': 'declared', 'powers': list(powers), 'remainder_amplitude': amplitude,
            'remainder_power': remainder}


class FiniteSizeTests(unittest.TestCase):
    def test_entropy_intercept_uses_all_selected_data(self):
        lengths = [8., 2., 6., 4., 10.]
        points = [{'value_nats': .7*l-math.log(2)} for l in lengths]
        before = deepcopy(points)
        result = fs.entropy_area_law(points, boundary_lengths=lengths,
                                    assumptions='Analytic area-law control, one cut and fixed sector.')
        self.assertEqual(points, before)
        self.assertTrue(result['complete_requested_ranges'])
        for fit in result['fits']:
            x = np.array([lengths[i] for i in fit['point_indices']])
            # Independent closed form for an ordinary linear-fit intercept.
            weights = 1/len(x)-x.mean()*(x-x.mean())/np.sum((x-x.mean())**2)
            intercept = sum(w*points[i]['value_nats'] for w, i in zip(weights, fit['point_indices']))
            self.assertAlmostEqual(fit['constant_term_nats'], -math.log(2), places=13)
            self.assertAlmostEqual(fit['slope_nats_per_length'], .7, places=14)
            self.assertAlmostEqual(fit['constant_term_nats'], intercept, places=13)
            self.assertNotIn('constant_state_error_allowance_nats', fit)
        self.assertIsNone(result['thermodynamic_gamma'])
        # Historical optional error fields do not affect a new empirical fit.
        old_points = [{**p, 'state_error_allowance_nats': .001*(i+1)} for i, p in enumerate(points)]
        self.assertEqual(fs.entropy_area_law(old_points, boundary_lengths=lengths,
                         assumptions=result['assumptions']), result)
        scaled = fs.entropy_area_law(points, boundary_lengths=[l*1e10 for l in lengths], assumptions='Changed length unit.')
        self.assertAlmostEqual(scaled['fits'][0]['constant_term_nats'], -math.log(2), places=13)
        json.dumps(result, allow_nan=False)

    def test_entropy_range_drift_and_false_constant_are_not_tee(self):
        x = np.arange(2., 16., 2.)
        points = [{'value_nats': .4*l-math.log(2)+.6*np.exp(-l/3)} for l in x]
        result = fs.entropy_area_law(points, boundary_lengths=x.tolist(),
                                    assumptions='Known exponential correction, not fitted away.', drop_smallest=[0, 1, 2])
        self.assertGreater(result['constant_range_spread_nats'], .02)
        offsets = [abs(f['constant_term_nats']+math.log(2)) for f in result['fits']]
        self.assertGreater(offsets[0], offsets[-1])
        wrong = fs.entropy_area_law([{'value_nats': .4*l-1.5} for l in x],
            boundary_lengths=x.tolist(), assumptions='A perfectly linear finite control with no topological premises.')
        self.assertLess(wrong['constant_range_spread_nats'], 1e-13)
        self.assertIsNone(wrong['thermodynamic_gamma'])

    def test_entropy_missing_values_and_short_ranges_remain_visible(self):
        points = [{'value_nats': v} for v in [None, 1., 2., 3.]]
        result = fs.entropy_area_law(points, boundary_lengths=[2., 4., 6., 8.], assumptions='Missing smallest sample.',
                                    drop_smallest=[0, 1, 2, 3, 8])
        self.assertEqual([f['status'] for f in result['fits']],
                         ['missing_values', 'fitted', 'fitted', 'insufficient_points', 'insufficient_points'])
        self.assertFalse(result['complete_requested_ranges'])
        self.assertTrue(result['fits'][1]['residual_tests_model'])
        self.assertFalse(result['fits'][2]['residual_tests_model'])
        self.assertEqual(result['fits'][2]['residual_degrees_of_freedom'], 0)
        self.assertEqual(result['fits'][0]['missing_point_indices'], [0])
        points[0]['value_nats'] = 0.
        result = fs.entropy_area_law(points, boundary_lengths=[2., 4., 6., 8.], assumptions='Completed sample series.')
        self.assertTrue(result['complete_requested_ranges'])

    def test_entropy_rank_and_invalid_coordinates(self):
        points = [{'value_nats': 1.}]*3
        result = fs.entropy_area_law(points, boundary_lengths=[1., 1.+2e-16, 1.+4e-16],
                                    assumptions='Unresolved length differences.', drop_smallest=[0])
        self.assertEqual(result['fits'][0]['status'], 'rank_deficient')
        for lengths in ([1, 2], [1, 2, 2], [1, 2, float('nan')], [True, 2, 3], [0, 2, 3],
                        [1, 2, 10**400], [2**60, 2**60+1, 2**60+2]):
            with self.subTest(lengths=lengths), self.assertRaises(ValueError):
                fs.entropy_area_law(points, boundary_lengths=lengths, assumptions='Invalid coordinates.')
        for drops in ([], [-1], [0, 0], [True]):
            with self.subTest(drops=drops), self.assertRaises(ValueError):
                fs.entropy_area_law(points, boundary_lengths=[1., 2., 3.], assumptions='Invalid range.', drop_smallest=drops)

    def test_absent_screen_metadata_does_not_assert_coverage_or_reject_a_prefix(self):
        screen = {'prefixes': [{'q': 1, 'splitting': 0., 'exterior_gap': .2,
                               'exterior_covered': True}]}
        original = deepcopy(screen)
        attempts = [{'plan': 'legacy', 'shape': [2], 'size_role': 'spectrum',
                     'status': 'computed', 'screen': screen}]
        schedule = [{'instance': {'shape': [2]}, 'size_role': 'spectrum', 'availability': 'ready'}]
        point = fs.size_comparison(attempts, schedule, candidates=[1])['series'][0]['points'][0]
        self.assertIsNone(point['candidate_at_this_size'])
        self.assertIsNone(point['coverage'])
        self.assertIsNone(point['prefix_basis'])
        self.assertTrue(point['exterior_covered'])
        self.assertNotIn('gap_assessment', point)
        self.assertEqual(screen, original)
        self.assertEqual(fs.size_comparison(attempts, schedule)['series'], [])

    def test_equal_area_shapes_are_contrasts_not_a_growth_sequence(self):
        from autotqft.realization.observables_test import two_spins
        document = two_spins()
        document['lattice']['vectors'] = [[3, 0], [1, 2]]
        shapes = [[6, 2], [3, 4], [4, 3], [8, 3]]
        schedule = [{'instance': {'shape': shape}, 'size_role': 'spectrum',
                     'availability': 'ready'} for shape in shapes]
        computed = {(3, 4), (4, 3), (8, 3)}
        geometry = fs.geometry_comparison(document, schedule, computed)
        group, = geometry['equal_cell_count_families']
        self.assertEqual(group['cell_count'], 12)
        self.assertEqual(group['requested_shapes'], shapes[:3])
        self.assertEqual(group['computed_shapes'], [[3, 4], [4, 3]])
        series = [{'q': 3, 'points': [
            {'shape': shape, 'gap_assessment': {'spectral_prefix_supported': True,
                'splitting_interval_estimate': [split, split], 'gap_interval_estimate': [.5, .5]}}
            for shape, split in [([3, 4], .1), ([4, 3], .2)]]}]
        source = deepcopy((series, geometry))
        contrasts = [row for row in fs.manifold_changes(series, geometry)
                     if row['geometry_kind'] == 'equal_cell_count_families']
        self.assertEqual((series, geometry), source)
        contrast, = contrasts
        self.assertEqual(contrast['comparison_kind'], 'shape_contrast')
        steps = contrast['series'][0]['steps']
        self.assertEqual([(r['from_shape'], r['to_shape']) for r in steps],
                         [([3, 4], [4, 3]), ([3, 4], [6, 2]), ([4, 3], [6, 2])])
        self.assertEqual(steps[0]['internal_splitting']['status'], 'resolved_increase')
        self.assertEqual(steps[0]['exterior_gap']['status'], 'unresolved_change')
        self.assertTrue(all(r['exterior_gap']['status'] == 'unavailable' for r in steps[1:]))
        self.assertIn('not size growth', contrast['scope'])

    def test_shape_contrast_keeps_every_q_and_unsupported_intervals(self):
        geometry = {'equal_cell_count_families': [
            {'cell_count': 12, 'requested_shapes': [[4, 3], [6, 2]]}]}
        series = [{'q': q, 'points': [
            {'shape': shape, 'gap_assessment': {'spectral_prefix_supported': supported,
                'splitting_interval_estimate': [.1, .2], 'gap_interval_estimate': [1., 2.]}}
            for shape, supported in [([4, 3], True), ([6, 2], q == 1)]]} for q in (1, 3)]
        rows = fs.manifold_changes(series, geometry)[0]['series']
        self.assertEqual([r['q'] for r in rows], [1, 3])
        self.assertEqual(rows[0]['steps'][0]['exterior_gap'],
                         {'status': 'unresolved_change', 'difference_interval': [-1., 1.]})
        self.assertEqual(rows[1]['steps'][0]['exterior_gap']['status'], 'unavailable')

    def test_shortest_winding_cycle_uses_physical_metric_and_boundaries(self):
        vectors = [[10, 0], [9, 1]]
        torus = fs.physical_cycles(vectors, [2, 2], [True, True])
        self.assertAlmostEqual(torus['shortest_periodic_cycle']['length'], math.sqrt(8))
        winding = torus['shortest_periodic_cycle']['winding']
        self.assertEqual(abs(winding[0]), 1)
        self.assertEqual(winding[0], -winding[1])
        cylinder = fs.physical_cycles(vectors, [2, 2], [True, False])
        self.assertEqual(cylinder['shortest_periodic_cycle']['length'], 20.)
        self.assertEqual(cylinder['shortest_periodic_cycle']['winding'], [1, 0])
        self.assertIsNone(fs.physical_cycles(vectors, [2, 2], [False, False])['shortest_periodic_cycle'])

    def test_internal_splitting_and_exterior_gap_are_distinct_fit_quantities(self):
        source = comparison([F(2)]*6)
        for point in source['series'][0]['points']:
            length = point['shape'][0]
            point['gap_assessment']['splitting_interval_estimate'] = [1./length, 1./length]
        kwargs = {'coordinates': [{'shape': [l], 'length': l} for l in range(4, 10)],
                  'models': [{'id': 'inverse_length', 'powers': [1], 'remainder_amplitude': 1,
                              'remainder_power': 4}]}
        split = fs.assess(source, quantity='internal_splitting', **kwargs)
        gap = fs.assess(source, **kwargs)
        self.assertEqual(split['series'][0]['status'], 'zero_limit_compatible')
        self.assertEqual(gap['series'][0]['status'], 'positive_within_declared_checks')
        self.assertEqual(split['quantity'], 'internal_splitting')
        self.assertIsNone(split['selected_q'])

    def test_missing_and_uncovered_endpoints_do_not_become_plateaux(self):
        series = [{'q': 2, 'points': [
            {'shape': [2, 3], 'gap_assessment': {'spectral_prefix_supported': True,
                'splitting_interval_estimate': [.1, .2], 'gap_interval_estimate': [1., 2.]}},
            {'shape': [2, 4], 'gap_assessment': {'spectral_prefix_supported': False,
                'splitting_interval_estimate': [.1, .2], 'gap_interval_estimate': [1., 2.]}}]}]
        geometry = {'uniform_growth_families': [], 'fixed_transverse_extent_families': [
            {'requested_shapes': [[2, 3], [2, 4], [2, 5]]}]}
        steps = fs.manifold_changes(series, geometry)[0]['series'][0]['steps']
        self.assertTrue(all(step['exterior_gap']['status'] == 'unavailable' for step in steps))
        self.assertTrue(all(step['internal_splitting']['status'] == 'unavailable' for step in steps))

    def test_exact_constant_and_closing_laws(self):
        for mass, powers in [(F(2), (1,)), (F(), (2,))]:
            points = [{'length': l, 'interval': [mass+F(3, l**powers[0])]*2} for l in range(4, 10)]
            result = fs.fit_intervals(points, powers=powers, remainder_amplitude=0, remainder_power=3)
            self.assertEqual(result['status'], 'compatible')
            self.assertEqual(list(map(rational, result['limit_interval'])), [mass, mass])
            self.assertEqual(result['zero_limit_compatible'], mass == 0)
            self.assertEqual(result['checked_vertices'], result['planned_vertices'])

    def test_physical_cosine_correction_requires_a_declared_remainder(self):
        for mass in [0., .25]:
            points = [{'length': l, 'interval': [mass+2*(1-math.cos(math.pi/l))-1e-13,
                                                mass+2*(1-math.cos(math.pi/l))+1e-13]}
                      for l in range(7, 12)]
            bare = fs.fit_intervals(points, powers=(2,), remainder_amplitude=0, remainder_power=4)
            bounded = fs.fit_intervals(points, powers=(2,), remainder_amplitude=9, remainder_power=4)
            self.assertEqual(bare['status'], 'incompatible_with_intervals')
            lower, upper = map(rational, bounded['limit_interval'])
            self.assertLessEqual(lower, F(mass))
            self.assertGreaterEqual(upper, F(mass))

    def test_independent_linear_programming_bounds(self):
        rng = np.random.default_rng(431)
        for powers in [(), (1,), (2,), (1, 2)]:
            for _ in range(8):
                lengths = np.arange(3, 10)
                design = np.array([[1., *(float(l)**(-p) for p in powers)] for l in lengths])
                coefficients = np.r_[rng.uniform(.1, 1.), rng.uniform(-.2, .2, len(powers))]
                center = design @ coefficients
                width = rng.uniform(.001, .01, len(lengths))
                points = [{'length': int(l), 'interval': [float(c-w), float(c+w)]}
                          for l, c, w in zip(lengths, center, width)]
                actual = fs.fit_intervals(points, powers=powers, remainder_amplitude=0, remainder_power=3)
                constraints = np.r_[design, -design]
                bounds = np.r_[center+width, width-center]
                objective = np.r_[1., np.zeros(len(powers))]
                expected = []
                for sign in [1, -1]:
                    result = linprog(sign*objective, A_ub=constraints, b_ub=bounds,
                                     bounds=[(0, None)]+[(None, None)]*len(powers), method='highs')
                    self.assertTrue(result.success)
                    expected.append(sign*result.fun)
                np.testing.assert_allclose([float(rational(x)) for x in actual['limit_interval']],
                                           expected, atol=1e-9, rtol=1e-9)

    def test_incompatible_and_resource_refusals_are_distinct(self):
        points = [{'length': l, 'interval': [F(l), F(l)]} for l in range(4, 10)]
        self.assertEqual(fs.fit_intervals(points, powers=(), remainder_amplitude=0,
                                         remainder_power=1)['status'], 'incompatible_with_intervals')
        refused = fs.fit_intervals(points, powers=(1, 2), remainder_amplitude=0,
                                   remainder_power=3, max_vertices=1)
        self.assertEqual(refused['status'], 'resource_limit')
        self.assertEqual(refused['checked_vertices'], 0)
        self.assertIsNone(refused['limit_interval'])

    def test_ranges_coverage_and_candidate_dimensions_remain_visible(self):
        source = comparison([F(2)]*6)
        coordinates = [{'shape': [l], 'length': l} for l in range(4, 10)]
        passed = fs.assess(source, coordinates=coordinates, models=[model()])
        self.assertEqual(passed['series'][0]['status'], 'positive_within_declared_checks')
        self.assertIsNone(passed['bulk_gap'])
        self.assertIsNone(passed['selected_q'])
        for action in ['missing', 'uncovered', 'one_sided']:
            changed = deepcopy(source)
            if action == 'missing':
                changed['series'][0]['points'].pop()
            elif action == 'uncovered':
                changed['series'][0]['points'][-1]['gap_assessment']['spectral_prefix_supported'] = False
            else:
                changed['series'][0]['points'][-1]['gap_assessment']['gap_interval_estimate'] = None
            actual = fs.assess(changed, coordinates=coordinates, models=[model()])
            row = actual['series'][0]
            self.assertEqual(row['status'], 'unresolved_model_range_or_coverage')
            self.assertEqual(row['fits'][0]['missing_shapes'], [[9]])
            self.assertEqual(len(row['points']), 6)
        extra = deepcopy(source['series'][0]); extra['q'] = 3
        for point in extra['points']:
            point['gap_assessment']['q'] = 3
        source['series'].append(extra)
        actual = fs.assess(source, coordinates=coordinates, models=[model()])
        self.assertEqual([x['q'] for x in actual['series']], [1, 3])
        self.assertIsNone(actual['selected_q'])

    def test_failed_range_or_model_is_not_dropped(self):
        coordinates = [{'shape': [l], 'length': l} for l in range(4, 10)]
        source = comparison([F(3), *[F(2)]*5])
        actual = fs.assess(source, coordinates=coordinates, models=[model()])
        row = actual['series'][0]
        self.assertEqual([f['status'] for f in row['fits']], ['incompatible_with_intervals', 'compatible'])
        self.assertEqual(row['status'], 'unresolved_model_range_or_coverage')
        self.assertEqual(row['fits'][1]['excluded_shapes'], [[4]])

    def test_a_finite_plateau_cannot_assert_its_unknown_tail(self):
        # These positive observations can be continued either to a positive
        # constant or to zero after the largest observed length.
        source = comparison([F(1)]*6)
        actual = fs.assess(source, coordinates=[{'shape': [l], 'length': l} for l in range(4, 10)],
                           models=[model()])
        self.assertEqual(actual['series'][0]['status'], 'positive_within_declared_checks')
        self.assertIsNone(actual['bulk_gap'])
        self.assertIn('conditional', actual['scope'])

    def test_uncertainty_and_state_support_survive_serialization(self):
        source = comparison([1]*6)
        for point in source['series'][0]['points']:
            point['gap_assessment'].update(gap_interval_estimate=[0, 2], subspace_supported=False)
        actual = fs.assess(source, coordinates=[{'shape': [l], 'length': F(l)} for l in range(4, 10)],
                           models=[model(amplitude=F(1, 10))])
        reopened = json.loads(json.dumps(actual, allow_nan=False))
        row = reopened['series'][0]
        self.assertEqual(row['status'], 'zero_limit_compatible')
        self.assertFalse(any(point['subspace_supported'] for point in row['points']))
        lower, upper = map(rational, row['compatible_limit_envelope'])
        self.assertEqual(lower, 0)
        self.assertGreaterEqual(upper, 2)

    def test_existing_public_size_comparison_is_consumed_without_rewriting_it(self):
        attempts, schedule = [], []
        for length in range(4, 10):
            # Scalar counted-band fixture exercises the matrix-free consumer;
            # separate shared-consumer tests cover complete dense inputs.
            summary = {'method': 'adaptive_matrix_free_block', 'energies': [0., 1+1/length, 3.],
                'window': {'status': 'unresolved'},
                'quality': {'status': 'passed_returned_pair_checks', 'coverage': 'unresolved',
                    'ordered_energy_error_estimate': None, 'residuals': [1e-10]*3,
                    'orthonormality_frobenius_error': 0., 'interval_count_evidence': {
                        'frame_checks': [{'count': 2, 'status': 'counted_subspace_numerically_checked'}],
                        'intervals': [{'count': 2, 'outside_lower_bound': {'rational': [2, 1]}}]}},
                'costs': {'operator': {'conversion_operator_norm_error_estimate': 0.}}}
            attempts.append({'plan': str(length), 'shape': [length], 'status': 'computed',
                             'size_role': 'spectrum', 'screen': spectral_window.screen(summary, {"multiplet_ratio_max": 0.1})})
            schedule.append({'instance': {'shape': [length]}, 'size_role': 'spectrum', 'availability': 'ready'})
        retained = finite_size.size_comparison(attempts, schedule)
        before = deepcopy(retained)
        result = fs.assess(retained, coordinates=[{'shape': [l], 'length': l} for l in range(4, 10)],
                           models=[model(powers=(1,))])
        self.assertEqual(retained, before)
        self.assertEqual([s['q'] for s in result['series']], [s['q'] for s in retained['series']])
        q1 = next(s for s in result['series'] if s['q'] == 1)
        lower, upper = map(rational, q1['compatible_limit_envelope'])
        self.assertLessEqual(lower, 1)
        self.assertGreaterEqual(upper, 1)
        self.assertEqual(q1['status'], 'positive_within_declared_checks')
        self.assertIsNone(result['bulk_gap'])

    def test_historical_dense_series_without_gap_records_remain_unresolved(self):
        attempts, schedule = [], []
        for length in range(4, 10):
            summary = {'energies': [0., 1., 3.], 'dimension': 3,
                'quality': {'status': 'passed_finite_matrix_checks',
                            'ordered_energy_error_estimate': 1e-10,
                            'coverage': 'complete_unreduced_finite_product_space'}}
            screen = spectral_window.screen(summary, {"multiplet_ratio_max": 0.1})
            # A completed pre-adapter report keeps its original bytes. The
            # fitter must not reconstruct missing assurance from adjacent gaps.
            for row in screen['prefixes']:
                row.pop('gap_assessment')
            attempts.append({'plan': str(length), 'shape': [length], 'status': 'computed',
                             'size_role': 'spectrum', 'screen': screen})
            schedule.append({'instance': {'shape': [length]}, 'size_role': 'spectrum', 'availability': 'ready'})
        result = fs.assess(finite_size.size_comparison(attempts, schedule),
                          coordinates=[{'shape': [l], 'length': l} for l in range(4, 10)], models=[model()])
        self.assertTrue(result['series'])
        self.assertTrue(all(s['status'] == 'unresolved_model_range_or_coverage' for s in result['series']))
        self.assertTrue(all(p['interval'] is None for s in result['series'] for p in s['points']))

    def test_invalid_declarations_and_wrong_prefixes(self):
        points = [{'length': l, 'interval': [1, 1]} for l in range(4, 10)]
        for powers in [(0,), (2, 1), (1, 1), (1, 2, 3)]:
            with self.assertRaises(ValueError):
                fs.fit_intervals(points, powers=powers, remainder_amplitude=0, remainder_power=4)
        for replacement in [True, float('nan'), {'rational': [1, True]}, {'rational': [-1, -2]}]:
            bad = deepcopy(points); bad[0]['length'] = replacement
            with self.assertRaises(ValueError):
                fs.fit_intervals(bad, powers=(), remainder_amplitude=0, remainder_power=1)
        source = comparison([1]*6); source['series'][0]['points'][0]['gap_assessment']['q'] = 2
        with self.assertRaises(ValueError):
            fs.assess(source, coordinates=[{'shape': [l], 'length': l} for l in range(4, 10)], models=[model()])


if __name__ == '__main__':
    unittest.main()
