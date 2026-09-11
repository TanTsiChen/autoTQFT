"""Matched physical families, independent action and analytic-size controls."""
from copy import deepcopy
from fractions import Fraction
import math
import unittest

import numpy as np

from autotqft.realization import ed_size_controls as controls, ed_qualification, matrix_free, finite_size


class MatchedSizeControlsTests(unittest.TestCase):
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


if __name__ == '__main__':
    unittest.main()
