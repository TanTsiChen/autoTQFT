"""Independent finite-array controls; no physical phase is established."""

from copy import deepcopy
import json
import math
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from autotqft.realization.comparison_program import fermion_orbit_comparison as compare
from autotqft.realization.observables import matrix_from_record
from autotqft.realization.tqft_interpretation_test import (
    cyclic_sixth_root_presentation, semion_fermion_presentation)
from autotqft.verification.tqft import derive_pointed, FERMIONIC_POINTED_PROFILE, POINTED_PROFILE


class FermionOrbitComparisonTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.targets = [derive_pointed(spec, profile=FERMIONIC_POINTED_PROFILE) for spec in
                       (cyclic_sixth_root_presentation(2), semion_fermion_presentation(),
                        cyclic_sixth_root_presentation())]

    @staticmethod
    def independent_arrays(q):
        if q == 2:
            return np.array([[1., 1.], [1., -1.]])/math.sqrt(2), np.array([1., -1.])
        labels = np.arange(q)
        return (np.exp(-2j*np.pi*labels[:, None]*labels[None, :]/q)/math.sqrt(q),
                np.exp(2j*np.pi*labels**2/q))

    @staticmethod
    def correspondence(target, order=None, *, partners=False, s_direction='forward',
                       twist_direction='forward', parent_normalization=False):
        pairs = target['derived_data']['fermion_pairs']
        order = list(range(len(pairs))) if order is None else order
        return {
            'representatives': [pairs[i][int(partners)] for i in order],
            'basis': 'Independent algebra control: original labels, including the explicit vacuum orbit. No physical realization claim.',
            's': {'direction': s_direction,
                  'normalization': 'normalized_super_modular_parent' if parent_normalization else 'unitary_fermion_orbits',
                  'physical_interpretation': 'Synthetic fixed-sector cycle operation with its declared orientation and original phase convention.'},
            'twist_squares': {'direction': twist_direction,
                  'physical_interpretation': 'Synthetic vacuum-relative squared twists; no inference from raw overlaps or unidentified spin-sector maps.'}}

    def test_independent_arrays_ranks_representatives_directions_and_normalization(self):
        for target in self.targets:
            q = len(target['derived_data']['reduced']['representatives'])
            s, t2 = self.independent_arrays(q)
            for order in (list(range(q)), list(reversed(range(q)))):
                for inverse in (False, True):
                    for parent in (False, True):
                        observed_s = (s.conj().T if inverse else s)[np.ix_(order, order)]
                        if parent:
                            observed_s = observed_s / math.sqrt(2)
                        observed_t2 = (t2.conj() if inverse else t2)[order]
                        correspondence = self.correspondence(target, order, partners=True,
                            s_direction='inverse' if inverse else 'forward',
                            twist_direction='inverse' if inverse else 'forward', parent_normalization=parent)
                        before = deepcopy(target), deepcopy(correspondence), observed_s.copy(), observed_t2.copy()
                        result = compare(target, s=observed_s, twist_squares=observed_t2,
                                         correspondence=correspondence, tolerance=2e-14)
                        self.assertEqual(result['status'], 'compared')
                        self.assertEqual(result['predicted_vacuum_column'], order.index(0))
                        for key in ('s', 'twist_squares'):
                            self.assertTrue(result['quantities'][key]['within_comparison_tolerance'])
                        self.assertEqual(target, before[0])
                        self.assertEqual(correspondence, before[1])
                        np.testing.assert_array_equal(observed_s, before[2])
                        np.testing.assert_array_equal(observed_t2, before[3])
                        json.dumps(result, allow_nan=False)

    def test_wrong_normalization_or_direction_is_not_fitted(self):
        target = self.targets[2]
        s, t2 = self.independent_arrays(3)
        for observed_s, observed_t2 in ((s/math.sqrt(2), t2), (s.conj(), t2.conj())):
            result = compare(target, s=observed_s, twist_squares=observed_t2,
                             correspondence=self.correspondence(target), tolerance=1e-12)
            self.assertFalse(result['quantities']['s']['within_comparison_tolerance'])
            np.testing.assert_array_equal(matrix_from_record(result['quantities']['s']['observed']), observed_s)
        self.assertFalse(result['quantities']['twist_squares']['within_comparison_tolerance'])
        result = compare(target, s=s, twist_squares=t2.conj(), tolerance=1e-12,
                         correspondence=self.correspondence(target, twist_direction='inverse'))
        self.assertTrue(all(row['within_comparison_tolerance'] for row in result['quantities'].values()))

    def test_original_opaque_labels_and_noncanonical_order(self):
        spec = cyclic_sixth_root_presentation()
        renamed = {'0': 'vacuum', '1': 'é', '2': 'e\u0301', '3': 'fermion', '4': 'object-four', '5': 'object-five'}
        spec['labels'] = [renamed[a] for a in ['5', '4', '3', '2', '1', '0']]
        spec['unit'] = renamed[spec['unit']]
        spec['N'] = [[renamed[a], renamed[b], renamed[c], n] for a, b, c, n in spec['N']]
        for key in ('F', 'R'):
            spec[key] = {'|'.join(renamed[a] for a in coordinate.split('|')): value
                         for coordinate, value in spec[key].items()}
        target = derive_pointed(spec, profile=FERMIONIC_POINTED_PROFILE)
        s, t2 = self.independent_arrays(3)
        correspondence = self.correspondence(target)
        correspondence['representatives'] = [renamed[a] for a in ['0', '1', '2']]
        result = compare(target, s=s, twist_squares=t2, correspondence=correspondence, tolerance=1e-12)
        self.assertEqual(result['status'], 'compared')
        self.assertTrue(all(row['within_comparison_tolerance'] for row in result['quantities'].values()))
        self.assertEqual(result['correspondence']['representatives'], ['vacuum', 'é', 'e\u0301'])

    def test_whitespace_labels_survive_verified_retained_interpretation_and_comparison(self):
        from autotqft.backends.category_execution import verify_record
        from autotqft.evidence import category_record
        from autotqft.realization.category_input import export_category_input
        from autotqft.realization.tqft_interpretation import interpret_category_input

        spec = cyclic_sixth_root_presentation(2)
        renamed = {'0': ' ', '1': '\t'}
        spec['labels'] = [renamed[a] for a in spec['labels']]
        spec['unit'] = renamed[spec['unit']]
        spec['N'] = [[renamed[a], renamed[b], renamed[c], n] for a, b, c, n in spec['N']]
        for key in ('F', 'R'):
            spec[key] = {'|'.join(renamed[a] for a in coordinate.split('|')): value
                         for coordinate, value in spec[key].items()}
        proof = verify_record(json.dumps(spec).encode(), braided=True)
        self.assertEqual(proof.outcome, 'PROVED')
        with tempfile.TemporaryDirectory() as temporary:
            category_record.retain(proof, Path(temporary) / category_record.FILE)
            category = export_category_input(temporary)
            self.assertEqual(category['complete_presentation'], spec)
            target = interpret_category_input(category, profile=FERMIONIC_POINTED_PROFILE)
        self.assertEqual(target['status'], 'interpreted')
        for representative in spec['labels']:
            with self.subTest(representative=representative):
                correspondence = self.correspondence(target)
                correspondence['representatives'] = [representative]
                before = deepcopy(target), deepcopy(correspondence)
                result = compare(target, s=[[1.0]], twist_squares=[1.0],
                                 correspondence=correspondence, tolerance=1e-12)
                self.assertEqual(result['status'], 'compared')
                self.assertEqual(result['correspondence']['representatives'], [representative])
                for row in result['quantities'].values():
                    self.assertEqual(row['max_entry_discrepancy'], 0.)
                    np.testing.assert_array_equal(matrix_from_record(row['observed']), [[1.0]])
                self.assertEqual((target, correspondence), before)
                self.assertEqual(json.loads(json.dumps(result)), result)

    def test_explanatory_prose_still_requires_nonblank_text(self):
        target = self.targets[0]
        for field in ('basis', 's', 'twist_squares'):
            for blank in ('', ' ', '\t'):
                with self.subTest(field=field, blank=blank):
                    correspondence = self.correspondence(target)
                    if field == 'basis':
                        correspondence[field] = blank
                    else:
                        correspondence[field]['physical_interpretation'] = blank
                    with self.assertRaisesRegex(ValueError, 'Invalid fermion-orbit correspondence'):
                        compare(target, s=[[1.0]], twist_squares=[1.0], correspondence=correspondence)

    def test_raw_magnitudes_phases_and_given_twist_values_survive(self):
        target = self.targets[2]
        s, _ = self.independent_arrays(3)
        observed_s = .8*np.exp(.37j)*s
        # Unsquared object twists supplied as if they were squared: the
        # comparer must not silently square or renormalize this wrong input.
        supplied = np.exp(1j*np.pi*np.arange(3)**2/3)
        result = compare(target, s=observed_s, twist_squares=supplied,
                         correspondence=self.correspondence(target), tolerance=1e-12)
        for key, value in [('s', observed_s), ('twist_squares', supplied[:, None])]:
            row = result['quantities'][key]
            self.assertFalse(row['within_comparison_tolerance'])
            np.testing.assert_array_equal(matrix_from_record(row['observed']), value)

    def test_missing_physical_correspondence_and_independent_observable_scope(self):
        target = self.targets[2]
        s, t2 = self.independent_arrays(3)
        for correspondence in (None, {k: v for k, v in self.correspondence(target).items()
                                     if k not in ('s', 'twist_squares')}):
            result = compare(target, s=s, twist_squares=t2, correspondence=correspondence)
            self.assertEqual(result['status'], 'unresolved')
            for row in result['quantities'].values():
                self.assertIsNone(row['predicted'])
                self.assertIsNone(row['within_comparison_tolerance'])
        correspondence = self.correspondence(target)
        del correspondence['twist_squares']
        result = compare(target, s=s, twist_squares=t2, correspondence=correspondence)
        self.assertEqual(result['status'], 'partially_compared')
        self.assertEqual(result['quantities']['twist_squares']['status'], 'correspondence_unresolved')
        self.assertEqual(result['quantities']['s']['status'], 'compared_conditionally')
        self.assertIsNone(result['quantities']['s']['within_comparison_tolerance'])

    def test_twist_only_does_not_decode_unrequested_matrix(self):
        target = deepcopy(self.targets[2])
        target['derived_data']['reduced']['normalized_S'] = {'unavailable': 'not loaded for this observation'}
        _, t2 = self.independent_arrays(3)
        correspondence = self.correspondence(target)
        del correspondence['s']
        result = compare(target, twist_squares=t2, correspondence=correspondence, tolerance=1e-12)
        self.assertEqual(result['status'], 'compared')
        self.assertNotIn('s', result['quantities'])
        self.assertTrue(result['quantities']['twist_squares']['within_comparison_tolerance'])

    def test_prediction_or_observation_nonresults_do_not_refute_a_category(self):
        target = self.targets[2]
        s, _ = self.independent_arrays(3)
        for other in ({'status': 'inapplicable'},
                      {**target, 'profile': 'unqualified-nonpointed-scope'},
                      {**target, 'derived_data': {}}):
            result = compare(other, s=s)
            self.assertEqual(result['status'], 'prediction_unavailable')
            self.assertEqual(result['quantities']['s']['status'], 'prediction_unavailable')
            np.testing.assert_array_equal(matrix_from_record(result['quantities']['s']['observed']), s)
        self.assertEqual(compare(target)['status'], 'observation_unavailable')
        result = compare(target, s=np.eye(2), correspondence=self.correspondence(target))
        self.assertEqual(result['status'], 'unresolved')
        self.assertEqual(result['quantities']['s']['status'], 'dimension_mismatch')
        from autotqft.backends import exact_algebraic
        with patch.object(exact_algebraic.LiteralDecoder, '__call__',
                          side_effect=exact_algebraic.ProductExactAlgebraicOperationalUnavailable('control')):
            result = compare(target, s=s, correspondence=self.correspondence(target))
        self.assertEqual(result['quantities']['s']['status'], 'prediction_unavailable')

    def test_bad_orbit_selection_and_incomplete_interpretation_are_rejected(self):
        target = self.targets[2]
        s, _ = self.independent_arrays(3)
        for chosen in (['0', '3', '1'], ['0', '1'], ['0', '1', 'absent'],
                       ['0', '1', ''], ['0', '1', '\t'], ['0', '1', 2], ['0', '1', '1']):
            correspondence = self.correspondence(target)
            correspondence['representatives'] = chosen
            with self.assertRaises(ValueError):
                compare(target, s=s, correspondence=correspondence)
        for key in ('direction', 'normalization', 'physical_interpretation'):
            correspondence = self.correspondence(target)
            del correspondence['s'][key]
            with self.assertRaises(ValueError):
                compare(target, s=s, correspondence=correspondence)

    def test_shapes_precision_nonfinite_values_and_tolerance(self):
        target = self.targets[2]
        for value in (np.ones(3), np.ones((2, 3)), np.eye(3, dtype=np.float32),
                      np.full((3, 3), np.nan), np.full((3, 3), np.inf)):
            with self.assertRaises(ValueError):
                compare(target, s=value)
        for value in (np.ones((3, 1)), np.ones(3, dtype=np.complex64), np.array([1., np.inf])):
            with self.assertRaises(ValueError):
                compare(target, twist_squares=value)
        for tolerance in (True, 0, -1, float('nan'), float('inf')):
            with self.assertRaises(ValueError):
                compare(target, tolerance=tolerance)

    def test_unrepresentable_discrepancy_remains_serializable(self):
        target = self.targets[0]
        result = compare(target, twist_squares=np.array([complex(1.7e308, 1.7e308)]),
                         correspondence=self.correspondence(target))
        row = result['quantities']['twist_squares']
        self.assertEqual(row['status'], 'arithmetic_unavailable')
        self.assertIsNone(row['difference'])
        json.dumps(result, allow_nan=False)

    def test_equal_reduced_data_and_bare_fermion_do_not_identify_a_phase(self):
        target = self.targets[2]
        bosonic = derive_pointed(cyclic_sixth_root_presentation(3, 2), profile=POINTED_PROFILE)
        self.assertEqual(target['derived_data']['reduced']['normalized_S'], bosonic['derived_data']['normalized_S'])
        for target in (target, self.targets[0]):
            q = len(target['derived_data']['reduced']['representatives'])
            s, t2 = self.independent_arrays(q)
            result = compare(target, s=s, twist_squares=t2, correspondence=self.correspondence(target))
            self.assertEqual(result['status'], 'compared')
            self.assertEqual(result['physical_regime'], 'not_established_by_this_comparison')
            self.assertEqual(result['prediction_conventions']['spin_TQFT'], 'not_specified')
            for key in ('ground_state_degeneracy', 'tee_gamma', 'total_quantum_dimension', 'phase_identified'):
                self.assertNotIn(key, result)
        self.assertEqual(compare(bosonic, s=np.eye(3))['status'], 'prediction_unavailable')


if __name__ == '__main__':
    unittest.main()
