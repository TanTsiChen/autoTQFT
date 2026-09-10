"""Matched physical families, independent action and analytic-size controls."""
from copy import deepcopy
from fractions import Fraction
import math
import unittest

import numpy as np

from autotqft.realization import ed_size_controls as controls, ed_qualification, matrix_free


class MatchedSizeControlsTests(unittest.TestCase):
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
