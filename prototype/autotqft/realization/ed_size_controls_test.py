"""Matched physical families, independent action and analytic-size controls."""
from copy import deepcopy
from dataclasses import replace
from fractions import Fraction
import math
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from autotqft.realization import ed_size_controls as controls, ed_qualification, matrix_free, finite_size


class MatchedSizeControlsTests(unittest.TestCase):
    def test_large_ground_manifold_stays_unresolved_until_a_complete_followup(self):
        from autotqft.realization.ed_size_qualification import geometry_studies
        studies = [{'family': 'square_ising_frustrated', 'instances': [
            {'shape': [3, 3], 'periodic': [True, True]}]}]
        policy = {'max_dimension': 1024, 'max_cells': 10, 'max_runs': 2,
                  'quality_tolerance': 1e-8, 'memory_bytes': 2**30,
                  'low_energy': {'dense_pilot_max_dimension': 128, 'initial_count': 4,
                                 'minimum_count': 8, 'max_count': 64, 'memory_bytes': 2**30,
                                 'count_max_sectors': 65536, 'allow_empirical_observables': True}}
        with tempfile.TemporaryDirectory() as root:
            partial = geometry_studies(Path(root)/'partial', studies=studies, policy=policy,
                                       observation_counts=[102])
            check = partial['studies'][0]['checks'][0]
            self.assertEqual(check['reference_ground_count'], 102)
            self.assertLess(check['returned_count'], 102)
            self.assertEqual(check['accepted_counts'], [])
            self.assertEqual(check['errors'], [{'kind': 'complete_low_manifold_not_recovered'}])
            # A new ordinary allocation retains the unresolved experiment;
            # it does not relabel its incomplete frame as a ground manifold.
            policy['low_energy']['dense_pilot_max_dimension'] = 1024
            complete = geometry_studies(Path(root)/'complete', studies=studies, policy=policy,
                                        observation_counts=[102])
            self.assertEqual(complete['status'], 'passed', complete['failure_counts'])
            check = complete['studies'][0]['checks'][0]
            self.assertEqual((check['returned_count'], check['reference_ground_count']), (512, 102))

    def test_coarse_reference_band_does_not_block_finer_resolved_subspaces(self):
        from autotqft.realization import low_energy_run
        for seed in (0, 1):
            case = controls.rectangular_case('square_plaquette_field', (3, 2), (True, False), seed=seed)
            result, summary = ed_qualification.run_case(case)
            self.assertEqual(summary['quality']['interval_count_evidence']['intervals'][0]['count'], 8)
            self.assertEqual(result['status'], 'passed', result['errors'])
            self.assertTrue({1, 4} <= set(result['accepted_counts']))
            self.assertEqual(summary['window']['counted_minimum_count'], case['options']['minimum_count'])
            self.assertEqual(summary['window']['observation_floor'], 8+summary['window']['exterior_levels'])
            rows = summary['quality']['stability']['observed_prefixes']
            for q in (1, 4, 7):
                self.assertEqual(rows[q-1]['evidence']['containing_interval_count'], 8)
                self.assertEqual(rows[q-1]['evidence']['expanded_block_status'], 'unavailable')
            low_energy_run.validate_prefix_evidence(summary)
            forged = deepcopy(summary)
            forged['quality']['stability']['observed_prefixes'][0]['evidence']['containing_interval_count'] = 7
            with self.assertRaisesRegex(ValueError, 'containing counted subspace'):
                low_energy_run.validate_prefix_evidence(forged)

    def test_counted_containing_band_does_not_accept_biased_internal_eigenstates(self):
        from autotqft.realization import low_energy, low_energy_run, slepc_solver
        case = controls.rectangular_case('square_plaquette_field', (3, 2), (True, False), seed=0)
        values, exact = case['oracle_values'], case['oracle_states']
        theta = 4e-7
        def biased(operator, initial, count, **kwargs):
            vectors = exact[:, :count].copy()
            vectors[:, 0] = np.cos(theta)*exact[:, 0]+np.sin(theta)*exact[:, 1]
            vectors[:, 1] = -np.sin(theta)*exact[:, 0]+np.cos(theta)*exact[:, 1]
            energies = np.real(np.sum(vectors.conj()*(operator @ vectors), axis=0))
            order = np.argsort(energies, kind='stable')
            return energies[order], vectors[:, order], {'library': 'slepc', 'status': 'returned',
                'requested_count': count, 'returned_count': count, 'numMatvecs': 0}
        options = dict(case['options'], initial_count=16, minimum_count=16, max_count=16,
                       tolerance=1e-5, subspace_tolerance=1e-7)
        with patch.object(slepc_solver, 'solve', side_effect=biased):
            result = low_energy.solve_iterative(case['document'], **options)
        self.assertEqual(result.quality['status'], 'passed_returned_pair_checks')
        self.assertIn(8, result.window['diagnostic_candidates'])
        self.assertNotIn(1, result.window['diagnostic_candidates'])
        row = result.quality['stability']['observed_prefixes'][0]['evidence']
        self.assertEqual(row['independent_start_status'], 'passed')
        self.assertEqual(row['containing_interval_count'], 8)
        self.assertEqual(row['subspace_precision_status'], 'unresolved')
        self.assertGreater(np.linalg.norm(result.states[:, :1]-exact[:, :1] @
                                         (exact[:, :1].T @ result.states[:, :1])), 1e-7)
        low_energy_run.validate_prefix_evidence(result.summary())

    def test_geometry_campaign_retains_a_failure_and_runs_the_next_case(self):
        from autotqft.realization.ed_size_qualification import geometry_campaign
        actual = ed_qualification.run_case_isolated
        calls = []
        def solve(case, **kwargs):
            calls.append(case['seed'])
            if len(calls) == 1:
                raise RuntimeError('Injected qualification failure.')
            return actual(case, **kwargs)
        with tempfile.TemporaryDirectory() as root, patch.object(ed_qualification, 'run_case_isolated', side_effect=solve):
            result = geometry_campaign(Path(root)/'cases', families=['square_fermion_massive'], seeds=[0, 1],
                instances=[{'shape': [2, 3], 'periodic': [True, False]}])
            self.assertEqual((result['planned'], result['completed']), (2, 2))
            self.assertEqual([r['status'] for r in result['cases']], ['failed', 'passed'])
            self.assertEqual(len(list((Path(root)/'cases').glob('*.physical.json'))), 2)

    def test_public_geometry_study_uses_shared_plans_and_independent_references(self):
        from autotqft.realization.ed_size_qualification import geometry_studies
        with tempfile.TemporaryDirectory() as root:
            result = geometry_studies(Path(root)/'study', studies=[{'family': 'square_plaquette', 'instances': [
                {'shape': [2, 2], 'periodic': [True, True]}, {'shape': [2, 3], 'periodic': [True, True]},
                {'shape': [2, 3], 'periodic': [True, False]}]}], observation_counts=[2, 4],
                policy={'max_dimension': 1024, 'max_cells': 10, 'max_runs': 8, 'quality_tolerance': 1e-8,
                        'memory_bytes': 2**30, 'low_energy': {'dense_pilot_max_dimension': 16,
                        'initial_count': 4, 'minimum_count': 8, 'max_count': 32, 'memory_bytes': 2**30,
                        'allow_empirical_observables': True}})
            self.assertEqual(result['status'], 'passed', result['failure_counts'])
            self.assertEqual(result['completed'], 3)
            self.assertEqual([r['reference_ground_count'] for r in result['studies'][0]['checks']], [4, 2, 4])

    def test_rectangular_actions_and_complete_independent_spectra(self):
        for family in controls.RECTANGULAR_FAMILIES:
            for periodic in ((True, True), (True, False), (False, True)):
                shape = (2, 2)
                local = 3 if 'qutrit' in family else 2
                n = local**math.prod(shape)
                model = controls.rectangular_model(family, shape, periodic, seed=1)
                reference = controls.rectangular_action(family, shape, periodic, np.eye(n), seed=1)
                self.assertIn(reference.dtype, (np.dtype('float64'), np.dtype('complex128')))
                np.testing.assert_allclose(reference, reference.conj().T, atol=1e-14, rtol=0)
                operator = matrix_free.compile_hamiltonian(model, memory_bytes=2**30)
                np.testing.assert_allclose(operator @ np.eye(n), reference, atol=2e-14, rtol=0,
                                           err_msg=str((family, periodic)))
                self.assertEqual(operator.dtype, reference.dtype)
                if family not in ('square_ising_ordered', 'square_ising_paramagnet',
                                  'square_plaquette_field', 'square_qutrit_chiral'):
                    expected = controls.rectangular_spectrum(family, shape, periodic, seed=1)
                    np.testing.assert_allclose(np.linalg.eigvalsh(reference), expected, atol=4e-13, rtol=0)

    def test_rectangular_couplings_are_unchanged_with_size(self):
        for family in controls.RECTANGULAR_FAMILIES:
            first = controls.rectangular_model(family, (2, 3), seed=3)
            second = controls.rectangular_model(family, (3, 4), seed=3)
            del first['instance']['shape'], second['instance']['shape']
            self.assertEqual(first, second)

    def test_commuting_plaquette_parity_and_boundary_manifolds(self):
        counts = []
        for shape, periodic in [((2, 2), (True, True)), ((2, 3), (True, True)),
                                ((3, 3), (True, True)), ((3, 3), (True, False))]:
            n = 2**math.prod(shape)
            reference = controls.rectangular_action('square_plaquette', shape, periodic, np.eye(n))
            values = controls.rectangular_spectrum('square_plaquette', shape, periodic)
            np.testing.assert_allclose(np.linalg.eigvalsh(reference), values, atol=5e-13, rtol=0)
            counts.append(int(np.sum(values == values[0])))
        self.assertEqual(counts, [4, 2, 2, 8])

    def test_fixed_width_gap_can_hide_a_closing_two_dimensional_limit(self):
        for family, mass in [('square_fermion_critical', 0), ('square_fermion_massive', 1)]:
            values = [controls.rectangular_spectrum(family, (length, 2), (True, False)) for length in (2, 3, 4, 5)]
            for spectrum in values:
                self.assertAlmostEqual(spectrum[1]-spectrum[0], mass+1., places=12)
            wider = [controls.rectangular_spectrum(family, (3, width), (True, False)) for width in (2, 3, 4, 5)]
            for width, spectrum in zip((2, 3, 4, 5), wider):
                self.assertAlmostEqual(spectrum[1]-spectrum[0], mass+2*(1-math.cos(math.pi/(width+1))), places=12)
            self.assertLess(wider[-1][1]-wider[-1][0], wider[0][1]-wider[0][0])

    def test_translated_chain_free_modes_match_complete_independent_dense_actions(self):
        for family in controls.OPEN_CHAIN_FAMILIES:
            for sites in range(2, 7):
                with self.subTest(family=family, sites=sites):
                    fermionic = family.startswith('fermion_')
                    if fermionic:
                        mu = 3 if family == 'fermion_massive' else 2
                        terms = [(mu, 1, [(i, 'n')], False) for i in range(sites)]
                        terms += [(-1, 1, [(i, 'cd'), (i+1, 'c')], True) for i in range(sites-1)]
                    else:
                        denominator = 2 if family == 'ising_open_ordered' else 1
                        terms = [(-1, denominator, [(i, 'X')], False) for i in range(sites)]
                        terms += [(-1, 1, [(i, 'Z'), (i+1, 'Z')], False) for i in range(sites-1)]
                    dense = controls.occupation_matrix(['F' if fermionic else 'Q']*sites, terms, list(range(sites)))
                    operator = matrix_free.compile_hamiltonian(controls.translated_chain(family, sites), memory_bytes=2**30)
                    np.testing.assert_array_equal(operator @ np.eye(2**sites), dense)
                    values = controls.open_chain_spectrum(family, sites)
                    self.assertEqual(operator.dtype, np.dtype('float64'))
                    self.assertEqual(values.dtype, np.dtype('float64'))
                    self.assertEqual(len(values), 2**sites)
                    np.testing.assert_allclose(values, np.linalg.eigvalsh(dense), atol=2e-13, rtol=0)

    def test_translated_series_couplings_and_complete_many_body_denominators(self):
        for family in controls.OPEN_CHAIN_FAMILIES:
            models = [controls.translated_chain(family, l) for l in [4, 6, 8, 10, 12]]
            for model in models:
                self.assertEqual(model['terms'], models[0]['terms'])
                self.assertEqual(model['domains'], models[0]['domains'])
                self.assertFalse(model['instance']['periodic'][0])
                self.assertEqual(len(controls.open_chain_spectrum(family, model['instance']['shape'][0])),
                                 2**model['instance']['shape'][0])
        for family, sites in [('unknown', 8), ('fermion_critical', 1), ('fermion_massive', 21),
                              ('ising_open_ordered', 8.), ('ising_open_critical', True)]:
            with self.assertRaises(ValueError):
                controls.open_chain_spectrum(family, sites)

    def test_analytic_chain_gap_limits_survive_both_declared_ranges(self):
        lengths = [4, 6, 8, 10, 12]
        for family in controls.OPEN_CHAIN_FAMILIES:
            spectra = [controls.open_chain_spectrum(family, l) for l in lengths]
            policy = controls.open_chain_scaling(family, lengths)
            gaps = [float(v[1]-v[0]) for v in spectra]
            if family == 'ising_open_ordered':
                self.assertIsNone(policy)
                self.assertLess(gaps[-1], gaps[0]/100)
                # The exterior of the doublet remains separate as its internal split shrinks.
                self.assertGreater(spectra[-1][2]-spectra[-1][1], 1.)
                continue
            limit = 1 if family == 'fermion_massive' else 0
            for l, gap in zip(lengths, gaps):
                expected = (limit+2*(1-math.cos(math.pi/(l+1))) if family.startswith('fermion_')
                            else 4*math.sin(math.pi/(4*l+2)))
                self.assertAlmostEqual(gap, expected, places=12)
            comparison = {'series': [{'q': 1, 'points': [{'shape': [l], 'gap_assessment': {
                'q': 1, 'spectral_prefix_supported': True, 'gap_interval_estimate': [g-1e-12, g+1e-12]}}
                for l, g in zip(lengths, gaps)]}]}
            assessment = finite_size.assess(comparison, **policy)
            row = assessment['series'][0]
            self.assertEqual(row['status'], 'positive_within_declared_checks' if limit else 'zero_limit_compatible')
            self.assertEqual(len(row['fits']), 2)
            for fit in row['fits']:
                lo, hi = [Fraction(*x['rational']) for x in fit['limit_interval']]
                self.assertLessEqual(lo, limit)
                self.assertGreaterEqual(hi, limit)
            self.assertIsNone(assessment['bulk_gap'])
            self.assertIsNone(assessment['selected_q'])

    def test_couplings_are_fixed_as_the_chain_grows(self):
        for family in controls.FAMILIES:
            small, large = [controls.make_case(family, 601, size) for size in [6, 7]]
            keys = ['exchange', 'transverse_field', 'chemical_potential', 'mass', 'strong_hopping',
                    'weak_hopping', 'hopping_phase', 'local_basis', 'boundary']
            self.assertEqual({k: small['parameters'][k] for k in keys if k in small['parameters']},
                             {k: large['parameters'][k] for k in keys if k in large['parameters']})
            self.assertFalse(small['parameters']['couplings_depend_on_size'])
            self.assertEqual([small['dimension'], large['dimension']], [64, 128])

    def test_real_complex_and_reordered_full_actions(self):
        for family in controls.FAMILIES:
            for seed in [600, 601, 602]:
                case = controls.make_case(family, seed, 6)
                operator = matrix_free.compile_hamiltonian(case['document'], memory_bytes=2**30)
                np.testing.assert_allclose(operator @ np.eye(64), case['matrix'],
                                           atol=case['oracle_resolution'], rtol=0)

    def test_free_fermion_gap_law_and_complete_fock_spectrum(self):
        for family in ['fermion_critical', 'fermion_massive']:
            for size in [6, 7, 8]:
                case = controls.make_case(family, 601, size)
                t, m = [float(Fraction(case['parameters'][key])) for key in ['strong_hopping', 'mass']]
                gap = m+2*t*(1-math.cos(math.pi/(size+1)))
                self.assertAlmostEqual(case['oracle_values'][1]-case['oracle_values'][0], gap, places=12)
                self.assertEqual(len(case['analytic_spectrum']), 2**size)
                self.assertTrue(case['parameters']['all_particle_numbers'])

    def test_parity_changes_ground_dimension_without_selecting_a_sector(self):
        for size, count in [(6, 2), (7, 14), (8, 2)]:
            case = controls.make_case('ising_antiferromagnet', 601, size)
            self.assertEqual(int(np.count_nonzero(case['oracle_values']-case['oracle_values'][0]
                                                  <= 2*case['oracle_resolution'])), count)
            self.assertEqual(case['parameters']['oracle_band_for_recovery_test_only'], count)
        small = controls.make_case('ising_antiferromagnet', 601, 7)
        self.assertEqual(small['required_counts'], [])
        self.assertGreater(14, small['options']['max_count'])

    def test_basis_covariance_does_not_change_the_spectrum(self):
        rng = np.random.default_rng(754)
        matrix = rng.normal(size=(16, 16))
        matrix = matrix+matrix.T
        for unitary in [np.array([[3, 4], [-4, 3]])/5, np.array([[3, 4j], [4j, 3]])/5]:
            transported = controls._conjugate_basis(matrix, unitary, 4)
            expected = unitary
            for _ in range(3):
                expected = np.kron(expected, unitary)
            np.testing.assert_allclose(transported, expected @ matrix @ expected.conj().T, atol=1e-13)
            np.testing.assert_allclose(np.linalg.eigvalsh(transported), np.linalg.eigvalsh(matrix), atol=1e-13)

    def test_fresh_parameters_are_distinct_from_exploration(self):
        for family in controls.FAMILIES:
            earlier = {controls.make_case(family, seed, 6)['matrix_sha256'] for seed in range(600, 604)}
            later = {controls.make_case(family, seed, 6)['matrix_sha256'] for seed in range(700, 704)}
            self.assertEqual(len(earlier), 4)
            self.assertEqual(len(later), 4)
            self.assertFalse(earlier & later)

    def test_omitted_fock_signs_fail_the_physical_action_check(self):
        case = controls.make_case('fermion_massive', 601, 6)
        case['document'] = deepcopy(case['document'])
        # Adjacent hopping alone has the same occupation action as hard-core
        # spins. A nonadjacent hop exercises the intervening Fock string.
        support = [(0, 'cd'), (5, 'c')]
        case['matrix'] += controls.occupation_matrix(['F']*6, [(1+0j, 7, support, True)], list(reversed(range(6))))
        case['document']['terms'].append({'id': 'nonadjacent_sign_control', 'domain': 'cell',
            'coefficient': {'rational': [1, 7]}, 'operators': [['F', 'cd', 's00'], ['F', 'c', 's05']], 'hc': True})
        case['document']['local_spaces']['F'].pop('parity')
        with self.assertRaisesRegex(ValueError, 'Independent full local action disagrees'):
            ed_qualification.run_case(case)


class GappedIsingAdversarialTests(unittest.TestCase):
    """Independent finite references for blind, general agent screening tests.

    These numerical checks qualify the evaluator. They do not establish that
    an agent chose or interpreted the measurements, or prove a bulk phase.
    """

    @classmethod
    def setUpClass(cls):
        from autotqft.realization import dense_reference
        cls.cases = {}
        for family in ('square_ising_ordered', 'square_ising_paramagnet'):
            for shape, periodic in [((2, 2), (True, True)), ((2, 3), (True, True)),
                                    ((3, 3), (True, True)), ((3, 3), (False, False))]:
                reference = controls.rectangular_case(family, shape, periodic)
                actual = dense_reference.solve(reference['document'], max_dimension=512, tolerance=1e-10)
                cls.cases[family, shape, periodic] = reference, actual

    def test_full_spectra_subspaces_and_two_distinct_size_quantities(self):
        from autotqft.realization import observables, spectral_window
        for family in ('square_ising_ordered', 'square_ising_paramagnet'):
            ordered = family.endswith('ordered')
            q = 2 if ordered else 1
            attempts, schedule = [], []
            for (selected, shape, periodic), (reference, result) in self.cases.items():
                if selected != family:
                    continue
                with self.subTest(family=family, shape=shape, periodic=periodic):
                    # Nonzero transverse field gives a unique ground level
                    # on these finite clusters. The ordered q=2 object is a
                    # near-degenerate manifold, not exact finite GSD two.
                    self.assertEqual(reference['reference_ground_count'], 1)
                    self.assertEqual(result.states.dtype, np.dtype('float64'))
                    np.testing.assert_allclose(result.matrix, reference['matrix'], atol=1e-14, rtol=0)
                    np.testing.assert_allclose(result.energies, reference['oracle_values'], atol=2e-11, rtol=0)
                    overlap = reference['oracle_states'][:, :q].T @ result.states[:, :q]
                    np.testing.assert_allclose(np.linalg.svd(overlap, compute_uv=False), 1., atol=2e-11, rtol=0)
                    local = observables.local_diagnostics(result, [q], factor_indices=[0], pairs=[])['manifolds'][0]
                    if ordered:
                        self.assertGreater(local['maximum_onsite_scalar_deviation'], .45)
                        self.assertTrue(local['local_indistinguishability_test_informative'])
                    else:
                        # Scalar projection in a one-dimensional space is
                        # automatic, so it is not evidence of topological order.
                        self.assertFalse(local['local_indistinguishability_test_informative'])
                    screen = spectral_window.screen(result.summary(), {'multiplet_ratio_max': .1})
                    prefix = next(row for row in screen['prefixes'] if row['q'] == q)
                    expected = reference['oracle_values']
                    self.assertAlmostEqual(prefix['splitting'], expected[q-1]-expected[0], places=10)
                    self.assertAlmostEqual(prefix['exterior_gap'], expected[q]-expected[q-1], places=10)
                    self.assertGreater(prefix['exterior_gap'], 3.)
                    if all(periodic):
                        identifier = 'p'+str(len(attempts))
                        attempts.append({'plan': identifier, 'shape': list(shape), 'size_role': 'spectrum',
                                         'status': 'computed', 'screen': screen})
                        schedule.append({'instance': reference['document']['instance'],
                                         'size_role': 'spectrum', 'availability': 'ready'})
            comparison = finite_size.size_comparison(attempts, schedule, candidates=[1, 2])
            self.assertIsNone(comparison['bulk_gap'])
            self.assertIsNone(comparison['topological_GSD'])
            self.assertEqual(comparison['scaling_assessment'], 'not_performed')
            one, two = [row['points'] for row in comparison['series']]
            if ordered:
                splits = [point['splitting'] for point in two]
                self.assertTrue(all(b < a/10 for a, b in zip(splits, splits[1:])))
                for first, doublet in zip(one, two):
                    self.assertAlmostEqual(first['exterior_gap'], doublet['splitting'], places=12)
                    self.assertGreater(doublet['exterior_gap'], 6.)
                    self.assertLess(doublet['splitting'], .005)
            else:
                self.assertTrue(all(point['exterior_gap'] > 5. for point in one))

    def test_local_order_survives_zero_cat_state_magnetization(self):
        from autotqft.realization import dense_reference, observables
        _, result = self.cases['square_ising_ordered', (3, 3), (True, True)]
        basis = result.states[:, :2]
        # Global spin flip reverses every product-basis bit. Resolve its two
        # eigenvectors inside the complete doublet, independently of the
        # production local-observable code or the eigensolver's chosen gauge.
        _, rotation = np.linalg.eigh(basis.T @ basis[::-1])
        parity_basis = basis @ rotation
        states = result.states.copy()
        states[:, :2] = parity_basis
        cat = replace(result, states=states)
        z = 1.-2*(np.arange(512, dtype=np.int64) >> 8)
        expected = parity_basis.T @ (z[:, None]*parity_basis)
        projected, deviation = dense_reference.local_projection(cat, ((0, 0), 's'), 'Z', q=2)
        np.testing.assert_allclose(projected, expected, atol=1e-12, rtol=0)
        self.assertLess(np.max(np.abs(np.diag(projected))), 1e-10)
        self.assertGreater(abs(projected[0, 1]), .98)
        self.assertGreater(deviation, .98)
        original = observables.local_diagnostics(result, [2], factor_indices=[0], pairs=[])['manifolds'][0]
        rotated = observables.local_diagnostics(cat, [2], factor_indices=[0], pairs=[])['manifolds'][0]
        self.assertAlmostEqual(original['maximum_onsite_scalar_deviation'],
                               rotated['maximum_onsite_scalar_deviation'], places=12)
        self.assertGreater(rotated['maximum_onsite_scalar_deviation'], .49)

    def test_adaptive_lowest_states_match_the_complete_oracle(self):
        for family in ('square_ising_ordered', 'square_ising_paramagnet'):
            with self.subTest(family=family):
                case, _ = self.cases[family, (3, 3), (True, True)]
                result, _ = ed_qualification.run_case(case)
                self.assertEqual(result['status'], 'passed', result['errors'])
                self.assertIn(2 if family.endswith('ordered') else 1, result['accepted_counts'])


if __name__ == '__main__':
    unittest.main()
