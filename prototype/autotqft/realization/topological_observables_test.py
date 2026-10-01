"""Analytic and adversarial controls of finite entanglement and modular routes."""

from types import SimpleNamespace
import math
import json
import unittest
from unittest.mock import patch

import numpy as np

from autotqft.lattice.model import interpret
from autotqft.lattice.operators import standard_local_space
from autotqft.realization import ed_qualification, observables as obs, topological_observables as topo
from autotqft.realization.dense_reference import ReferenceUnavailable
from autotqft.realization.numerical_precision import coordinate_overlap_roundoff


def frame(states, sites, *, twice_spin=1):
    document = ed_qualification._document(sites, [])
    document['local_spaces']['Q'] = standard_local_space('spin', twice_spin=twice_spin)
    return SimpleNamespace(model=interpret(document), states=states,
        energies=np.zeros(states.shape[1], np.float64), quality={'tolerance': 1e-10})


class ActionFrameComparisonTest(unittest.TestCase):
    def test_cut_ray_matching_preserves_real_complex_refinement_changes(self):
        from scipy.linalg import expm
        rng = np.random.default_rng(47311)
        cycles = [[1, 0], [0, 1], [1, 1]]
        def direct(record):
            fixed = []
            for raw in record['raw_overlaps']:
                matrix = obs.matrix_from_record(raw)
                fixed.append(matrix * (matrix[:, :1].conj()/np.abs(matrix[:, :1])) *
                    (matrix[:1].conj()/np.abs(matrix[:1])) * (matrix[0, 0]/abs(matrix[0, 0])))
            return np.linalg.solve(fixed[0], fixed[1] @ fixed[2])
        for q in (2, 3, 4):
            common = np.linalg.qr(rng.normal(size=(q+4, q))+1j*rng.normal(size=(q+4, q)))[0]
            bases = [common @ np.linalg.qr(rng.normal(size=(q, q))+1j*rng.normal(size=(q, q)))[0]
                     for _ in cycles]
            changed, expected_orders, matches = [], [], []
            for basis in bases:
                perturbation = rng.normal(size=(q, q))+1j*rng.normal(size=(q, q))
                refined = basis @ expm(.01*(perturbation-perturbation.conj().T))
                order = rng.permutation(q)
                refined = refined[:, order]*np.exp(1j*rng.uniform(-np.pi, np.pi, q))
                match = topo.match_physical_rays(basis.conj().T @ basis, refined.conj().T @ refined,
                                                 basis.conj().T @ refined)
                self.assertEqual(match['status'], 'aligned')
                np.testing.assert_array_equal(match['candidate_column_order'], np.argsort(order))
                self.assertGreater(max(match['ray_distance_estimates']), .001)
                changed.append(refined); expected_orders.append(np.argsort(order).tolist()); matches.append(match)
            reference = topo.modular_s_three_bases(bases, cycles)
            candidate = topo.modular_s_three_bases(changed, cycles)
            result = topo.compare_mes_overlaps(reference, candidate,
                basis_column_orders=[row['candidate_column_order'] for row in matches], tolerance=1e-4)
            # Known input labels provide a separate physical-coordinate reference.
            ordered = topo.modular_s_three_bases([b[:, order] for b, order in zip(changed, expected_orders)], cycles)
            expected = direct(ordered)-direct(reference)
            np.testing.assert_allclose(obs.matrix_from_record(result['difference']), expected, atol=2e-13, rtol=0)
            self.assertFalse(result['within_tolerance'])
            self.assertGreater(result['max_entry_error'], .001)

    def test_physical_ray_alignment_retains_nonorthogonality_and_complex_action(self):
        rng = np.random.default_rng(47122)
        for q in (1, 2, 3, 4, 7):
            for complex_action in (False, True):
                with self.subTest(q=q, complex_action=complex_action):
                    v = rng.normal(size=(q+5, q))
                    if complex_action:
                        v = v+1j*rng.normal(size=v.shape)
                    v /= np.linalg.norm(v, axis=0)
                    u = np.linalg.qr(rng.normal(size=(q+5, q+5))+
                        (1j*rng.normal(size=(q+5, q+5)) if complex_action else 0))[0]
                    order = rng.permutation(q)
                    phases = np.exp(1j*rng.uniform(-np.pi, np.pi, q))
                    other = v[:, order]*phases
                    a, b = v.conj().T@u@v, other.conj().T@u@other
                    ga, gb = v.conj().T@v, other.conj().T@other
                    answer = topo.compare_action_frames(a, b, ga, gb, v.conj().T@other, tolerance=1e-12)
                    json.dumps(answer, allow_nan=False)
                    self.assertTrue(answer['within_tolerance'])
                    self.assertFalse(answer['assignment_tied_at_roundoff'])
                    np.testing.assert_allclose(obs.matrix_from_record(answer['aligned_matrix']), a, atol=2e-14)
                    np.testing.assert_allclose(obs.matrix_from_record(answer['aligned_gram_matrix']), ga, atol=2e-14)
                    np.testing.assert_array_equal(answer['candidate_column_order'], np.argsort(order))
                    np.testing.assert_array_equal(obs.matrix_from_record(answer['candidate_matrix']), b)

    def test_state_error_survives_alignment_and_matches_direct_vector_difference(self):
        rng = np.random.default_rng(90712)
        v = np.linalg.qr(rng.normal(size=(12, 4))+1j*rng.normal(size=(12, 4)))[0]
        other = v+0.025*(rng.normal(size=v.shape)+1j*rng.normal(size=v.shape))
        other /= np.linalg.norm(other, axis=0)
        order = np.array([2, 0, 3, 1])
        phases = np.exp(1j*np.array([0.7, -1.3, 2.4, -0.4]))
        other = other[:, order]*phases
        u = np.roll(np.eye(12), 1, axis=0)
        a, b = v.conj().T@u@v, other.conj().T@u@other
        answer = topo.compare_action_frames(a, b, v.conj().T@v, other.conj().T@other,
                                          v.conj().T@other, tolerance=1e-4)
        selected = other[:, answer['candidate_column_order']]*obs.matrix_from_record(answer['candidate_ray_phases'])[:, 0]
        expected = selected.conj().T@u@selected-a
        self.assertFalse(answer['within_tolerance'])
        np.testing.assert_allclose(obs.matrix_from_record(answer['difference']), expected, atol=2e-14)
        np.testing.assert_allclose(answer['ray_distance_squared'], np.linalg.norm(selected-v, axis=0)**2, atol=2e-14)

    def test_wrong_operator_is_not_repaired_by_identical_entry_magnitudes(self):
        a = np.diag([1., -1.])
        answer = topo.compare_action_frames(a, -a, np.eye(2), np.eye(2), np.eye(2), tolerance=1e-6)
        self.assertFalse(answer['within_tolerance'])
        self.assertEqual(answer['max_entry_error'], 2.)

    def test_ambiguous_and_orthogonal_rays_remain_explicit(self):
        v = np.eye(4)[:, :2]
        rotation = np.array([[1., 1.], [1., -1.]])/np.sqrt(2)
        other = v@rotation
        action = np.diag([1., -1., 1., -1.])
        answer = topo.compare_action_frames(v.T@action@v, other.T@action@other,
            v.T@v, other.T@other, v.T@other)
        self.assertTrue(answer['assignment_tied_at_roundoff'])
        self.assertGreater(answer['max_entry_error'], 0.9)
        orthogonal = np.eye(4)[:, 2:]
        answer = topo.compare_action_frames(v.T@action@v, orthogonal.T@action@orthogonal,
            v.T@v, orthogonal.T@orthogonal, v.T@orthogonal)
        self.assertEqual(answer['status'], 'unresolved_ray_phases')
        self.assertNotIn('aligned_matrix', answer)
        self.assertIsNone(answer['within_tolerance'])

    def test_inconsistent_physical_overlaps_are_rejected(self):
        with self.assertRaisesRegex(ValueError, 'inconsistent'):
            topo.compare_action_frames(np.eye(2), np.eye(2), np.eye(2), np.eye(2), 1.01*np.eye(2))

    def test_twist_precision_is_not_action_entry_precision(self):
        s = np.array([[1., 1.], [1., -1.]])/np.sqrt(2.)
        a = np.diag([1., 1j])@s
        b = np.diag([1., 1j*np.exp(1.2e-4j)])@s
        records = [topo.modular_generator_candidates(topo.mapping_class_matrix(np.eye(2), m),
                    word='U*S^-1') for m in (a, b)]
        alignment = topo.compare_action_frames(a, b, np.eye(2), np.eye(2), np.eye(2), tolerance=1e-4)
        self.assertTrue(alignment['within_tolerance'])
        result = topo.compare_relative_twists(*records, alignment, tolerance=1e-4)
        self.assertFalse(result['within_tolerance'])
        self.assertAlmostEqual(result['max_phase_chord_error'], abs(np.exp(1.2e-4j)-1), places=14)
        self.assertEqual(len(result['vacuum_comparisons']), 2)
        # Finite amplitude error can conversely leave relative phases unchanged.
        c = a.copy(); c[0, 1] *= 1.01
        changed = topo.modular_generator_candidates(topo.mapping_class_matrix(np.eye(2), c), word='U*S^-1')
        alignment = topo.compare_action_frames(a, c, np.eye(2), np.eye(2), np.eye(2), tolerance=1e-4)
        self.assertFalse(alignment['within_tolerance'])
        result = topo.compare_relative_twists(records[0], changed, alignment, tolerance=1e-12)
        self.assertTrue(result['within_tolerance'])
        complete_s = topo.compare_generator_s(records[0], changed, alignment, tolerance=1e-4)
        self.assertFalse(complete_s['within_tolerance'])
        self.assertGreater(complete_s['max_entry_error'], .007)
        self.assertTrue(all(row['source_statuses'][1] == 'finite_decomposition_only'
                            for row in result['vacuum_comparisons']))

    def test_twist_comparison_preserves_labels_branches_and_phase_wrapping(self):
        q = 3
        s = np.exp(2j*np.pi*np.outer(np.arange(q), np.arange(q))/q)/np.sqrt(q)
        twists = np.exp(1j*np.array([0., np.pi-1e-6, -.8]))
        a = np.diag(twists)@s.conj().T
        order = np.array([2, 0, 1]); phases = np.exp(1j*np.array([.3, -1.1, 2.]))
        v = np.eye(q, dtype=np.complex128); other = v[:, order]*phases
        b = other.conj().T@a@other
        records = [topo.modular_generator_candidates(topo.mapping_class_matrix(v, m), word='U*S^-1')
                   for m in (a, b)]
        alignment = topo.compare_action_frames(a, b, v, v, other)
        result = topo.compare_relative_twists(*records, alignment, tolerance=1e-12)
        self.assertTrue(result['within_tolerance'])
        complete_s = topo.compare_generator_s(*records, alignment, tolerance=1e-12)
        self.assertTrue(complete_s['within_tolerance'])
        self.assertEqual(complete_s['physical_correspondence'], 'measured_ray_overlaps')
        self.assertEqual([r['candidate_vacuum_column'] for r in result['vacuum_comparisons']],
                         np.argsort(order).tolist())
        changed = np.diag(np.exp(1j*np.array([0., np.pi+1e-6, -.8])))@s.conj().T
        record = topo.modular_generator_candidates(topo.mapping_class_matrix(v, changed), word='U*S^-1')
        result = topo.compare_relative_twists(records[0], record,
            topo.compare_action_frames(a, changed, v, v, v), tolerance=3e-6)
        self.assertTrue(result['within_tolerance'])
        self.assertAlmostEqual(result['max_phase_chord_error'], 2e-6, places=12)
        self.assertEqual(len(result['vacuum_comparisons']), q)
        json.dumps(result, allow_nan=False)

    def test_twist_comparison_does_not_choose_an_anchor_or_resolve_tied_rays(self):
        a = np.eye(2)
        unavailable = topo.modular_generator_candidates(topo.mapping_class_matrix(a, a), word='U*S^-1')
        alignment = topo.compare_action_frames(a, a, a, a, a)
        result = topo.compare_relative_twists(unavailable, unavailable, alignment, tolerance=1e-6)
        self.assertEqual(result['status'], 'incomplete_relative_twist_comparison')
        self.assertIsNone(result['within_tolerance'])
        self.assertEqual(len(result['vacuum_comparisons']), 2)
        cross = np.array([[1., 1.], [1., -1.]])/np.sqrt(2)
        result = topo.compare_relative_twists(unavailable, unavailable,
            topo.compare_action_frames(a, a, a, a, cross), tolerance=1e-6)
        self.assertEqual(result['status'], 'unresolved_ray_correspondence')
        self.assertIsNone(result['within_tolerance'])
        with self.assertRaisesRegex(ValueError, 'same retained generator'):
            topo.compare_relative_twists(unavailable, {'word': 'T*S'}, alignment)
        with self.assertRaisesRegex(ValueError, 'every original vacuum'):
            topo.compare_relative_twists(unavailable, {**unavailable, 'candidates': []}, alignment)
        result = topo.compare_generator_s(unavailable, unavailable,
            topo.compare_action_frames(a, a, a, a, cross), tolerance=1e-6)
        self.assertEqual(result['status'], 'unresolved_ray_correspondence')
        self.assertIsNone(result['max_entry_error'])
        self.assertIsNone(result['within_tolerance'])
        with self.assertRaisesRegex(ValueError, 'not both'):
            topo.compare_generator_s(unavailable, unavailable, alignment, column_order=[0, 1])

    def test_final_modular_precision_separates_span_and_mes_direction_errors(self):
        from scipy import linalg
        rng = np.random.default_rng(531299)
        for q in (2, 3, 4):
            s = np.exp(2j*np.pi*np.outer(np.arange(q), np.arange(q))/q)/np.sqrt(q)
            twists = np.exp(1j*np.arange(q)**2*.7)
            v = np.eye(2*q, dtype=np.complex128)[:, :q]
            excited = np.eye(2*q, dtype=np.complex128)[:, q:]
            action = linalg.block_diag(np.diag(twists) @ s.conj().T,
                linalg.qr(rng.normal(size=(q, q))+1j*rng.normal(size=(q, q)))[0])
            energies = np.r_[np.zeros(q), np.arange(1., q+1)]
            original = topo.modular_generator_candidates(topo.mapping_class_matrix(v, action @ v), word='U*S^-1')
            generator = rng.normal(size=(q, q))+1j*rng.normal(size=(q, q))
            generator = (generator+generator.conj().T)/2
            for mode in ('span', 'MES_direction'):
                other = (np.sqrt(1-.01**2)*v+.01*excited if mode == 'span' else
                         v @ linalg.expm(.01j*generator))
                measured = topo.modular_generator_candidates(topo.mapping_class_matrix(other, action @ other), word='U*S^-1')
                alignment = topo.compare_action_frames(v.conj().T @ action @ v, other.conj().T @ action @ other,
                    v.conj().T @ v, other.conj().T @ other, v.conj().T @ other)
                result = topo.compare_generator_s(original, measured, alignment, tolerance=1e-6)
                phase = topo.compare_relative_twists(original, measured, alignment, tolerance=1e-6)
                self.assertFalse(result['within_tolerance'])
                self.assertGreater(phase['max_phase_chord_error'], 1e-6)
                self.assertIsNone(alignment['tolerance'])
                # The declared analytic model has an exactly degenerate ground
                # span. Internal MES-direction errors cost no energy and do
                # not change that span, but do change the extracted S/T.
                energy = np.sum(energies[:, None]*np.abs(other)**2, axis=0)
                if mode == 'MES_direction':
                    np.testing.assert_allclose(energy, 0., atol=1e-15)
                    np.testing.assert_allclose(other @ other.conj().T, v @ v.conj().T, atol=1e-14)
                else:
                    np.testing.assert_allclose(energy, .01**2*np.arange(1., q+1), atol=1e-15)
                for row in result['vacuum_comparisons']:
                    a = obs.matrix_from_record(original['candidates'][row['reference_vacuum_column']]['S'])
                    order = alignment['candidate_column_order']
                    b = obs.matrix_from_record(measured['candidates'][row['candidate_vacuum_column']]['S'])[np.ix_(order, order)]
                    np.testing.assert_allclose(obs.matrix_from_record(row['difference']), b-a, atol=1e-15)
                json.dumps(result, allow_nan=False)

    def test_declared_twist_correspondence_never_invents_cross_size_overlaps(self):
        rng = np.random.default_rng(9273)
        for q in (2, 3, 4):
            with self.subTest(q=q):
                s = np.exp(2j*np.pi*np.outer(np.arange(q), np.arange(q))/q)/np.sqrt(q)
                twists = np.exp(1j*np.arange(q)*.72)
                action = np.diag(twists) @ s.conj().T
                order = np.roll(np.arange(q), 1)
                phases = np.exp(1j*rng.normal(size=q))
                other = phases.conj()[:, None]*action[np.ix_(order, order)]*phases[None, :]
                # Actual frames in different Hilbert-space dimensions.
                records = []
                for size, matrix in ((q+2, action), (2*q+3, other)):
                    basis = np.linalg.qr(rng.normal(size=(size, q))+1j*rng.normal(size=(size, q)))[0]
                    records.append(topo.modular_generator_candidates(
                        topo.mapping_class_matrix(basis, basis @ matrix), word='U*S^-1'))
                mapping = np.argsort(order).tolist()
                result = topo.compare_relative_twists(*records, column_order=mapping, tolerance=1e-12)
                self.assertIsNone(result['frame_comparison'])
                self.assertEqual(result['physical_correspondence'], 'caller_declared_not_verified')
                self.assertTrue(result['within_tolerance'])
                self.assertEqual(len(result['vacuum_comparisons']), q)
                self.assertEqual([v['candidate_vacuum_column'] for v in result['vacuum_comparisons']], mapping)
                # A wrong assignment is retained, not searched away by fitting.
                wrong = topo.compare_relative_twists(*records, column_order=list(range(q)), tolerance=1e-12)
                self.assertFalse(wrong['within_tolerance'])
                with self.assertRaisesRegex(ValueError, 'not both'):
                    topo.compare_relative_twists(*records, {'status': 'aligned', 'candidate_column_order': mapping},
                                                 column_order=mapping)
                for invalid in ([0]*q, [True]+list(range(1, q)), list(range(q+1))):
                    with self.assertRaises(ValueError):
                        topo.compare_relative_twists(*records, column_order=invalid)
                json.dumps(result, allow_nan=False)

    def test_declared_twist_comparison_retains_unavailable_vacua_and_source_failures(self):
        identity = np.eye(2, dtype=np.complex128)
        unavailable = topo.modular_generator_candidates(topo.mapping_class_matrix(identity, identity), word='U*S^-1')
        result = topo.compare_relative_twists(unavailable, unavailable, column_order=[1, 0], tolerance=1e-6)
        self.assertEqual(result['status'], 'incomplete_relative_twist_comparison')
        self.assertIsNone(result['within_tolerance'])
        self.assertEqual(len(result['vacuum_comparisons']), 2)
        action = np.diag([1., 1j]) @ (np.array([[1., 1.], [1., -1.]])/np.sqrt(2))
        projection = topo.mapping_class_matrix(identity, action)
        projection['status'] = 'failed_subspace_checks'
        record = topo.modular_generator_candidates(projection, word='U*S^-1')
        result = topo.compare_relative_twists(record, record, column_order=[0, 1], tolerance=1e-12)
        self.assertTrue(result['within_tolerance'])
        self.assertTrue(all(row['source_statuses'] == ['finite_decomposition_only']*2
                            for row in result['vacuum_comparisons']))

    def test_cross_size_complex_s_preserves_phases_and_all_vacuum_branches(self):
        rng = np.random.default_rng(6941)
        for q in (2, 3, 4, 5):
            with self.subTest(q=q):
                s = np.exp(2j*np.pi*np.outer(np.arange(q), np.arange(q))/q)/np.sqrt(q)
                action = np.diag(np.exp(.72j*np.arange(q))) @ s.conj().T
                order = np.roll(np.arange(q), 1)
                phases = np.exp(1j*rng.normal(size=q))
                changed = np.exp(.61j)*phases.conj()[:, None]*action[np.ix_(order, order)]*phases[None, :]
                records = []
                for size, matrix in ((q+2, action), (2*q+3, changed)):
                    basis = np.linalg.qr(rng.normal(size=(size, q))+1j*rng.normal(size=(size, q)))[0]
                    records.append(topo.modular_generator_candidates(
                        topo.mapping_class_matrix(basis, basis @ matrix), word='U*S^-1'))
                result = topo.compare_generator_s(*records, column_order=np.argsort(order).tolist(), tolerance=1e-12)
                self.assertTrue(result['within_tolerance'])
                self.assertEqual(result['physical_correspondence'], 'caller_declared_not_verified')
                self.assertEqual(len(result['vacuum_comparisons']), q)
                row = result['vacuum_comparisons'][0]
                np.testing.assert_allclose(obs.matrix_from_record(row['reference_S']), s, atol=2e-14)
                np.testing.assert_allclose(obs.matrix_from_record(row['candidate_S']), s, atol=2e-14)
                json.dumps(result, allow_nan=False)

    def test_complex_s_comparison_detects_chirality_and_retains_finite_defects(self):
        q = 3
        s = np.exp(2j*np.pi*np.outer(np.arange(q), np.arange(q))/q)/np.sqrt(q)
        def record(matrix):
            return topo.modular_generator_candidates(topo.mapping_class_matrix(np.eye(q), matrix), word='U*S^-1')
        a = np.diag(np.exp(.72j*np.arange(q))) @ s.conj().T
        b = np.diag(np.exp(.72j*np.arange(q))) @ s.T
        np.testing.assert_allclose(np.abs(a), np.abs(b), atol=1e-14)
        result = topo.compare_generator_s(record(a), record(b), column_order=[0, 1, 2], tolerance=1e-6)
        self.assertFalse(result['within_tolerance'])
        row = result['vacuum_comparisons'][0]
        np.testing.assert_allclose(obs.matrix_from_record(row['difference']), s.conj()-s, atol=2e-14)
        self.assertAlmostEqual(row['max_entry_error'], float(np.max(np.abs(s.conj()-s))))
        b = a.copy(); b[0, 1] *= 1.01
        result = topo.compare_generator_s(record(a), record(b), column_order=[0, 1, 2], tolerance=1e-6)
        self.assertFalse(result['within_tolerance'])
        self.assertGreater(result['max_entry_error'], .005)
        same = topo.compare_generator_s(record(b), record(b), column_order=[0, 1, 2], tolerance=1e-12)
        self.assertTrue(same['within_tolerance'])
        self.assertTrue(all(row['source_statuses'] == ['finite_decomposition_only']*2
                            for row in same['vacuum_comparisons']))

    def test_complex_s_comparison_never_drops_unavailable_branches(self):
        a = np.eye(2, dtype=np.complex128)
        record = topo.modular_generator_candidates(topo.mapping_class_matrix(a, a), word='U*S^-1')
        result = topo.compare_generator_s(record, record, column_order=[1, 0], tolerance=1e-6)
        self.assertEqual(result['status'], 'incomplete_modular_s_comparison')
        self.assertIsNone(result['within_tolerance'])
        self.assertEqual(len(result['vacuum_comparisons']), 2)
        with self.assertRaisesRegex(ValueError, 'every original vacuum'):
            topo.compare_generator_s(record, {**record, 'candidates': []}, column_order=[0, 1])
        for invalid in ([0, 0], [True, 0], [0, 1, 2]):
            with self.assertRaises(ValueError):
                topo.compare_generator_s(record, record, column_order=invalid)

    def test_coordinate_roundoff_preserves_gram_checks_and_raw_differences(self):
        coefficients = np.array([[1., -1/.003], [0., np.sqrt(1+.003**2)/.003]])
        error = float(np.linalg.norm(coordinate_overlap_roundoff(coefficients, coefficients), 'fro'))
        identity = np.eye(2, dtype=np.complex128)
        gram = identity.copy()
        gram[0, 1] = 3e-9j
        cross = identity*(1+3e-9)
        action = np.diag([1., -1.])
        with self.assertRaisesRegex(ValueError, 'Hermitian'):
            topo.compare_action_frames(action, action, gram, identity, cross)
        answer = topo.compare_action_frames(action, action, gram, identity, cross,
            overlap_errors=(error, error, error), tolerance=1e-8)
        self.assertTrue(answer['within_tolerance'])
        np.testing.assert_array_equal(obs.matrix_from_record(answer['reference_gram_matrix']), gram)
        self.assertGreater(answer['joint_gram_roundoff_allowance'], 3e-9)
        self.assertLess(min(answer['ray_distance_squared']), 0.)
        with self.assertRaisesRegex(ValueError, 'inconsistent'):
            topo.compare_action_frames(action, action, identity, identity, 1.01*identity,
                overlap_errors=(error, error, error))
        with self.assertRaisesRegex(ValueError, 'Hermitian'):
            topo.compare_action_frames(action, action, identity, gram, cross,
                overlap_errors=(error, 0., error))
        wrong = topo.compare_action_frames(action, -action, identity, identity, cross,
            overlap_errors=(error, error, error), tolerance=1e-8)
        self.assertFalse(wrong['within_tolerance'])
        self.assertEqual(wrong['max_entry_error'], 2.)

    def test_independent_contraction_precision_does_not_relax_observable_agreement(self):
        identity = np.eye(2, dtype=np.complex128)
        # A directly contracted self Gram and a source-coordinate cross
        # overlap can differ in the last few digits even for the same rays.
        cross = identity*(1+9e-13)
        action = np.diag([1., -1.]).astype(np.complex128)
        candidate = action.copy()
        candidate[0, 1] = 2e-9j
        result = topo.compare_action_frames(action, candidate, identity, identity, cross,
                                          tolerance=1e-10)
        self.assertEqual(result['status'], 'aligned')
        self.assertFalse(result['within_tolerance'])
        self.assertAlmostEqual(result['max_entry_error'], 2e-9, delta=1e-18)
        np.testing.assert_array_equal(obs.matrix_from_record(result['overlap_matrix']), cross)
        np.testing.assert_array_equal(obs.matrix_from_record(result['candidate_matrix']), candidate)
        with self.assertRaisesRegex(ValueError, 'inconsistent'):
            topo.compare_action_frames(action, candidate, identity, identity, identity*(1+1e-7))
        # Near-tied correspondence is unresolved at the input precision,
        # even when coefficient-only roundoff would pick a definite order.
        angle = np.pi/4+1e-12
        rotated = np.array([[np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]])
        tied = topo.match_physical_rays(identity, identity, rotated)
        self.assertEqual(tied['status'], 'ambiguous_ray_matching')
        tied_actions = topo.compare_action_frames(identity, identity, identity, identity, rotated, tolerance=1e-8)
        self.assertEqual(tied_actions['status'], 'ambiguous_ray_matching')
        self.assertIsNone(tied_actions['within_tolerance'])
        duplicate = np.ones((2, 2), dtype=np.float64)
        self.assertEqual(topo.match_physical_rays(duplicate, duplicate, duplicate)['status'],
                         'ambiguous_ray_matching')

    def test_physical_contraction_and_coordinate_reconstruction_share_comparison_precision(self):
        rng = np.random.default_rng(88417)
        q = 3
        coefficients = np.linalg.qr(rng.normal(size=(q, q))+1j*rng.normal(size=(q, q)))[0]
        coefficients[:, 1] += .02*coefficients[:, 0]
        coefficients /= np.linalg.norm(coefficients, axis=0)
        order = np.array([2, 0, 1])
        changed = coefficients[:, order]*np.exp(1j*np.array([.2, -.7, 1.1]))
        for dimension in (31, 2**18+3):
            with self.subTest(dimension=dimension):
                # Physical contractions depend on dimension; the comparator
                # only sees their small retained matrices and coefficients.
                source = np.linalg.qr(rng.normal(size=(dimension, q))+
                                      1j*rng.normal(size=(dimension, q)))[0]
                metric = source.conj().T @ source
                left, right = source @ coefficients, source @ changed
                ga, gb = left.conj().T @ left, right.conj().T @ right
                cross = coefficients.conj().T @ metric @ changed
                # A diagonal physical unitary, not an action fitted to the
                # compared matrices or to any target modular data.
                phases = np.exp(.7j*np.arange(dimension))[:, None]
                a, b = left.conj().T @ (phases*left), right.conj().T @ (phases*right)
                errors = [float(np.linalg.norm(coordinate_overlap_roundoff(c, d), 'fro'))
                          for c, d in ((coefficients, coefficients), (changed, changed), (coefficients, changed))]
                result = topo.compare_action_frames(a, b, ga, gb, cross,
                    overlap_errors=errors, tolerance=1e-10)
                self.assertEqual(result['status'], 'aligned')
                self.assertTrue(result['within_tolerance'])
                self.assertEqual(result['candidate_column_order'], np.argsort(order).tolist())
                np.testing.assert_array_equal(obs.matrix_from_record(result['reference_gram_matrix']), ga)
                np.testing.assert_array_equal(obs.matrix_from_record(result['reference_matrix']), a)

    def test_projection_input_error_reaches_leakage_and_precision_judgment(self):
        identity = np.eye(2)
        cross = identity*(1+3e-13)
        with self.assertRaisesRegex(ValueError, 'negative squared leakage'):
            topo.mapping_class_overlaps(identity, identity, cross)
        errors = np.full((2, 2), 1e-12)
        answer = topo.mapping_class_overlaps(identity, identity, cross, coordinate_roundoff=errors)
        self.assertEqual(answer['status'], 'unresolved_projection_precision')
        self.assertEqual(answer['leakage_lower_estimate'], 0.)
        self.assertGreater(answer['leakage_frobenius'], 1e-6)
        resolved = topo.mapping_class_overlaps(identity, identity, cross,
            coordinate_roundoff=errors, tolerance=1e-5)
        self.assertEqual(resolved['status'], 'computed_conditional')
        np.testing.assert_array_equal(obs.matrix_from_record(resolved['matrix']), cross)
        with self.assertRaisesRegex(ValueError, 'negative squared leakage'):
            topo.mapping_class_overlaps(identity, identity, 1.01*identity, coordinate_roundoff=errors)
        # Ordinary well-conditioned frames retain useful default precision.
        identity = np.eye(4)
        self.assertEqual(topo.mapping_class_overlaps(identity, identity, identity,
            coordinate_roundoff=coordinate_overlap_roundoff(identity, identity))['status'], 'computed_conditional')

    def test_unresolved_projection_keeps_raw_modular_data_without_qualifying_it(self):
        identity = np.eye(2)
        action = np.array([[1., 1.], [1., -1.]])/math.sqrt(2)
        strict = topo.mapping_class_overlaps(identity, identity, action, tolerance=1e-8)
        default = topo.mapping_class_overlaps(identity, identity, action)
        self.assertEqual(strict['status'], 'unresolved_projection_precision')
        self.assertLessEqual(strict['leakage_lower_estimate'], strict['tolerance'])
        self.assertGreater(strict['leakage_frobenius'], strict['tolerance'])
        self.assertEqual(default['status'], 'computed_conditional')
        np.testing.assert_array_equal(obs.matrix_from_record(strict['matrix']), action)
        result = topo.modular_generator_candidates(strict, word='S', tolerance=1e-8)
        self.assertEqual(result['conditional_candidate_count'], 0)
        self.assertTrue(all('S' in row and row['status'] == 'finite_decomposition_only'
                            for row in result['candidates']))
        np.testing.assert_allclose(obs.matrix_from_record(result['candidates'][0]['S']), action, atol=1e-15)
        leaking = topo.mapping_class_overlaps(identity, identity, math.cos(.01)*action, tolerance=1e-8)
        self.assertEqual(leaking['status'], 'failed_subspace_checks')
        self.assertGreater(leaking['leakage_lower_estimate'], .01)


class ChernGridTest(unittest.TestCase):
    @staticmethod
    def band(mass, size, *, winding=1):
        from scipy import linalg
        grid = []
        for x in 2*np.pi*np.arange(size, dtype=np.float64)/size:
            row = []
            for y in 2*np.pi*np.arange(size, dtype=np.float64)/size:
                dx, dy = np.sin(winding*x), np.sin(winding*y)
                dz = mass+np.cos(winding*x)+np.cos(winding*y)
                h = np.array([[dz, dx-1j*dy], [dx+1j*dy, -dz]], np.complex128)
                if not np.any(h.imag):
                    h = h.real.copy()
                row.append(linalg.eigh(h)[1][:, :1])
            grid.append(row)
        return grid

    def test_chern_orientation_matches_the_dirac_mass_degree(self):
        for mass in [-3., -1., 1., 3.]:
            # Independent degree from the four Dirac points. The stated
            # det(V†W) convention gives minus this degree for the lower band.
            degree = (np.sign(mass+2)-2*np.sign(mass)+np.sign(mass-2))/2
            for size in [8, 13]:
                result = topo.chern_grid(self.band(mass, size))
                self.assertEqual(result['status'], 'computed_discrete')
                self.assertEqual(result['chern_integer'], -degree)
                self.assertIsNone(result['continuum_chern_number'])
                self.assertIsNone(result['chiral_central_charge'])

    def test_nonabelian_gauge_changes_and_opposite_chiralities(self):
        rng = np.random.default_rng(82371)
        left, right = self.band(-1., 9), self.band(1., 9)
        for opposite in [False, True]:
            grid, changed = [], []
            for i in range(9):
                row, rotated = [], []
                for j in range(9):
                    v = np.zeros((4, 2), np.complex128)
                    v[:2, 0] = left[i][j][:, 0]
                    v[2:, 1] = right[i][j][:, 0] if opposite else [1., 0.]
                    gauge = np.linalg.qr(rng.normal(size=(2, 2))+1j*rng.normal(size=(2, 2)))[0]
                    row.append(v)
                    rotated.append(v@gauge)
                grid.append(row)
                changed.append(rotated)
            a, b = topo.chern_grid(grid), topo.chern_grid(changed)
            self.assertEqual(a['chern_integer'], 0 if opposite else -1)
            self.assertEqual(a['chern_integer'], b['chern_integer'])
            np.testing.assert_allclose(a['plaquette_phases'], b['plaquette_phases'], atol=2e-14)

    def test_discrete_integrality_does_not_claim_mesh_convergence(self):
        coarse = topo.chern_grid(self.band(-1., 3, winding=3))
        refined = topo.chern_grid(self.band(-1., 33, winding=3))
        self.assertEqual(coarse['status'], 'computed_discrete')
        self.assertEqual(coarse['chern_integer'], 0)
        self.assertEqual(refined['chern_integer'], -9)
        self.assertEqual(coarse['grid_convergence'], 'unassessed')
        self.assertIsNone(coarse['continuum_chern_number'])

    def test_singular_links_nonorthogonal_frames_and_precision_are_not_repaired(self):
        from autotqft.realization.numerical_precision import PrecisionError
        a = np.array([[1.], [0.]], np.float64)
        b = np.array([[0.], [1.]], np.float64)
        result = topo.chern_grid([[a, a], [b, b]])
        self.assertEqual(result['status'], 'unresolved_singular_link')
        self.assertIsNone(result['chern_integer'])
        with self.assertRaises(ValueError):
            topo.chern_grid([[a, a], [a, 2*a]])
        with self.assertRaises(PrecisionError):
            topo.chern_grid([[a, a], [a, a.astype(np.float32)]])


def decoded(record):
    return np.asarray(record['real'], np.float64)+1j*np.asarray(record['imaginary'], np.float64)


class MeasuredDimensionsTest(unittest.TestCase):
    def test_abelian_nonabelian_and_reordered_vacuum_without_target(self):
        phi = (1+np.sqrt(5.))/2
        controls = [
            (np.array([[1., 1.], [1., -1.]])/np.sqrt(2.), [1., 1.]),
            (np.array([[1., phi], [phi, -1.]])/np.sqrt(1+phi**2), [1., phi]),
            (np.array([[1., np.sqrt(2.), 1.], [np.sqrt(2.), 0., -np.sqrt(2.)],
                       [1., -np.sqrt(2.), 1.]])/2, [1., np.sqrt(2.), 1.]),
            (np.exp(2j*np.pi*np.outer(np.arange(5), np.arange(5))/5)/np.sqrt(5.), [1.]*5)]
        for s, dimensions in controls:
            order = np.roll(np.arange(len(s)), 1)
            v = int(np.flatnonzero(order == 0)[0])
            before = s.copy()
            result = topo.dimensions_from_s(s[np.ix_(order, order)], vacuum_column=v)
            np.testing.assert_allclose(decoded(result['quantum_dimensions'])[:, 0], np.asarray(dimensions)[order], atol=2e-15)
            np.testing.assert_allclose(decoded(result['total_quantum_dimension']), [[np.linalg.norm(dimensions)]], atol=2e-15)
            self.assertEqual(result['error_status'], 'not_estimated')
            self.assertIsNone(result['absolute_error_bounds'])
            self.assertFalse(result['floating_point_certified'])
            np.testing.assert_array_equal(s, before)
            json.dumps(result, allow_nan=False)

    def test_complex_disk_bounds_cover_perturbations_without_erasing_defects(self):
        rng = np.random.default_rng(438511)
        for q, v, scale in ((2, 1, 1.), (3, 0, .2), (5, 3, 1e-7)):
            s = rng.normal(size=(q, q))+1j*rng.normal(size=(q, q))
            s[v, v] = scale*np.exp(.73j)
            for relative in (.0, .001, .2, .99):
                epsilon = relative*abs(s[v, v])
                result = topo.dimensions_from_s(s, vacuum_column=v, entry_error_bound=epsilon)
                self.assertEqual(result['error_status'], 'conditional_entry_error_propagation')
                a = decoded(result['quantum_dimensions'])[:, 0]
                total = decoded(result['total_quantum_dimension'])[0, 0]
                self.assertGreater(np.max(np.abs(a.imag)), .1)
                bounds = result['absolute_error_bounds']
                self.assertEqual(bounds['quantum_dimensions'][v], 0.)
                for _ in range(40):
                    perturbed = s+epsilon*np.exp(1j*rng.uniform(-np.pi, np.pi, (q, q)))
                    # Independent scalar complex division; the nominal ratios
                    # and their perturbed vacuum share the same entry.
                    actual = np.array([complex(x)/complex(perturbed[v, v]) for x in perturbed[v]])
                    actual_total = 1/complex(perturbed[v, v])
                    self.assertTrue(np.all(np.abs(actual-a) <= np.asarray(bounds['quantum_dimensions'])+1e-14*np.maximum(1., np.abs(a))))
                    self.assertLessEqual(abs(actual_total-total), bounds['total_quantum_dimension']+1e-14*max(1., abs(total)))
                json.dumps(result, allow_nan=False)

    def test_small_or_unresolved_denominator_never_inherits_an_accuracy_claim(self):
        s = np.array([[1e-9+.0j, .7+.04j], [.7, -.2]])
        result = topo.dimensions_from_s(s, vacuum_column=0, entry_error_bound=1e-10)
        self.assertGreater(result['absolute_error_bounds']['total_quantum_dimension'], 1e8)
        self.assertGreater(result['absolute_error_bounds']['quantum_dimensions'][1], 1e7)
        for epsilon in (1e-9, 2e-9):
            result = topo.dimensions_from_s(s, vacuum_column=0, entry_error_bound=epsilon)
            self.assertEqual(result['error_status'], 'denominator_not_resolved')
            self.assertIsNone(result['absolute_error_bounds'])
            self.assertEqual(result['status'], 'conditional_S_ratios')
            self.assertGreater(decoded(result['quantum_dimensions'])[1, 0].imag, 1e7)
        for value, status in ((0., 'vacuum_or_nonzero_denominator_unavailable'),
                              (np.nextafter(0., 1.), 'finite_ratio_unavailable')):
            s[0, 0] = value
            result = topo.dimensions_from_s(s, vacuum_column=0)
            self.assertEqual(result['status'], status)
            self.assertNotIn('quantum_dimensions', result)
            json.dumps(result, allow_nan=False)

    def test_invalid_inputs_and_lower_precision_are_rejected(self):
        from autotqft.realization.numerical_precision import PrecisionError
        for s in (np.zeros((0, 0)), np.ones((2, 3)), np.array([[np.nan]])):
            with self.assertRaises(ValueError):
                topo.dimensions_from_s(s, vacuum_column=0)
        for v in (True, -1, 2, 0.):
            with self.assertRaises(ValueError):
                topo.dimensions_from_s(np.eye(2), vacuum_column=v)
        for epsilon in (True, -1., np.nan, np.inf, np.float32(.01)):
            with self.assertRaises(ValueError):
                topo.dimensions_from_s(np.eye(2), vacuum_column=0, entry_error_bound=epsilon)
        with self.assertRaises(PrecisionError):
            topo.dimensions_from_s(np.eye(2, dtype=np.float32), vacuum_column=0)


class TopologicalObservablesTest(unittest.TestCase):
    def test_direct_s_preserves_chirality_labels_and_finite_defects_without_twists(self):
        rng = np.random.default_rng(91307)
        d = (1+np.sqrt(5.))/2
        controls = [np.array([[1., d], [d, -1.]])/np.sqrt(1+d*d)]
        controls += [np.exp(2j*np.pi*np.outer(np.arange(q), np.arange(q))/q)/np.sqrt(q)
                     for q in (3, 4)]
        for s in controls:
            q = len(s)
            physical = np.linalg.qr(rng.normal(size=(16, q))+1j*rng.normal(size=(16, q)))[0]
            for inverse in (False, True):
                expected = s.conj().T if inverse else s
                common = np.exp(.39j)
                action = common*physical @ expected @ physical.conj().T+np.eye(16)-physical @ physical.conj().T
                reference = topo.modular_generator_candidates(
                    topo.mapping_class_matrix(physical, action@physical), word='S')
                for _ in range(3):
                    order = rng.permutation(q)
                    v = physical[:, order]*np.exp(1j*rng.normal(size=q))
                    projected = topo.mapping_class_matrix(v, action@v)
                    original = json.dumps(projected)
                    result = topo.modular_generator_candidates(projected, word='S')
                    vacuum = int(np.flatnonzero(order == 0)[0])
                    candidate = result['candidates'][vacuum]
                    self.assertEqual(candidate['status'], 'computed_conditional')
                    np.testing.assert_allclose(decoded(candidate['S']), expected[np.ix_(order, order)], atol=2e-14)
                    np.testing.assert_allclose(decoded(candidate['common_action_phase']), [[common]], atol=2e-14)
                    np.testing.assert_allclose(decoded(candidate['dimensions']['quantum_dimensions'])[:, 0],
                                               s[0, order]/s[0, 0], atol=2e-14)
                    self.assertEqual(json.dumps(projected), original)
                    self.assertIsNone(result['T'])
                    self.assertTrue(all('relative_twist' not in c and 'U' not in c for c in result['candidates']))
                    compared = topo.compare_generator_s(reference, result,
                        column_order=np.argsort(order).tolist(), tolerance=1e-12)
                    self.assertTrue(compared['within_tolerance'])
                    twists = topo.compare_relative_twists(result, result,
                        column_order=list(range(q)), tolerance=1e-12)
                    self.assertEqual(twists['status'], 'incomplete_relative_twist_comparison')
                nonorthogonal = physical.copy()
                nonorthogonal[:, 1] += .02*physical[:, 0]
                nonorthogonal[:, 1] /= np.linalg.norm(nonorthogonal[:, 1])
                finite = topo.modular_generator_candidates(
                    topo.mapping_class_matrix(nonorthogonal, action@nonorthogonal), word='S')
                self.assertEqual(finite['status'], 'finite_overlap_estimates')
                self.assertGreater(finite['candidates'][0]['errors']['S_unitarity_frobenius'], .01)
                self.assertEqual(finite['conditional_candidate_count'], 0)
                leaked = action@physical
                outside = np.linalg.qr(np.column_stack([physical, np.eye(16)]))[0][:, q]
                leaked[:, 0] = np.cos(.1)*leaked[:, 0]+np.sin(.1)*outside
                failed = topo.modular_generator_candidates(topo.mapping_class_matrix(physical, leaked), word='S')
                self.assertEqual(failed['finite_estimate_count'], 0)
                self.assertEqual(failed['conditional_candidate_count'], 0)

    def test_generator_candidates_recover_twists_with_unknown_phases_and_labels(self):
        rng = np.random.default_rng(91406)
        d = (1+np.sqrt(5.))/2
        controls = [
            (np.array([[1., 1.], [1., -1.]])/np.sqrt(2.), np.array([1., 1j])),
            (np.array([[1., d], [d, -1.]])/np.sqrt(1+d*d), np.exp(2j*np.pi*np.array([0., .4]))),
            (np.exp(2j*np.pi*np.outer(np.arange(3), np.arange(3))/3)/np.sqrt(3.),
             np.exp(2j*np.pi*np.arange(3)**2/3)),
            (np.array([[1., 1., 1., 1.], [1., 1., -1., -1.],
                       [1., -1., 1., -1.], [1., -1., -1., 1.]])/2,
             np.array([1., 1., 1., -1.]))]
        for s, twists in controls:
            q = len(s)
            physical = np.linalg.qr(rng.normal(size=(32, q))+1j*rng.normal(size=(32, q)))[0]
            for _ in range(5):
                common_phase = np.exp(1j*rng.normal())
                r = np.diag(common_phase*twists) @ s.conj().T
                action = physical @ r @ physical.conj().T+np.eye(32)-physical @ physical.conj().T
                order = rng.permutation(q)
                v = physical[:, order]*np.exp(1j*rng.normal(size=q))
                projected = topo.mapping_class_matrix(v, action @ v)
                result = topo.modular_generator_candidates(projected, word='U*S^-1')
                self.assertIsNone(result['T'])
                self.assertEqual(len(result['candidates']), q)
                candidate = result['candidates'][int(np.flatnonzero(order == 0)[0])]
                self.assertEqual(candidate['status'], 'computed_conditional')
                np.testing.assert_allclose(decoded(candidate['S']), s[np.ix_(order, order)], atol=8e-14)
                np.testing.assert_allclose(decoded(candidate['dimensions']['quantum_dimensions'])[:, 0],
                                           s[0, order]/s[0, 0], atol=8e-14)
                self.assertEqual(candidate['dimensions']['error_status'], 'not_estimated')
                np.testing.assert_allclose(decoded(candidate['relative_twist']), np.diag(twists[order]), atol=8e-14)
                np.testing.assert_allclose(decoded(candidate['U']), np.diag(common_phase*twists[order]), atol=8e-14)
                np.testing.assert_allclose(decoded(result['projection']['matrix']), v.conj().T @ action @ v, atol=8e-14)

    def test_generator_candidates_preserve_bad_physical_frames_and_anchor_failures(self):
        s = np.array([[1., 1.], [1., -1.]])/np.sqrt(2.)
        v = np.eye(4, dtype=np.complex128)[:, :2]
        r = np.diag([1., 1j]) @ s
        changed = v @ r
        changed[:, 0] = np.cos(.1)*changed[:, 0]+np.sin(.1)*np.eye(4)[:, 2]
        before = changed.copy()
        result = topo.modular_generator_candidates(topo.mapping_class_matrix(v, changed), word='U*S^-1')
        self.assertEqual(result['conditional_candidate_count'], 0)
        self.assertGreater(result['projection']['leakage_frobenius'], .09)
        self.assertEqual(len(result['candidates']), 2)
        np.testing.assert_array_equal(changed, before)
        nonorthogonal = v.copy()
        nonorthogonal[:, 1] += .01*v[:, 0]
        nonorthogonal[:, 1] /= np.linalg.norm(nonorthogonal[:, 1])
        action = np.eye(4, dtype=np.complex128)
        action[:2, :2] = r
        result = topo.modular_generator_candidates(
            topo.mapping_class_matrix(nonorthogonal, action @ nonorthogonal), word='U*S^-1')
        self.assertEqual(result['conditional_candidate_count'], 0)
        self.assertGreater(result['projection']['source_orthogonality_error'], .01)
        self.assertLess(result['projection']['leakage_frobenius'], 1e-14)
        self.assertEqual(result['projection']['status'], 'finite_overlap_projection')
        self.assertEqual(result['status'], 'finite_overlap_estimates')
        self.assertEqual(result['finite_estimate_count'], 2)
        self.assertLess(result['projection']['gram_preservation_error'], 1e-14)
        self.assertGreater(result['projection']['gram_condition_number'], 1.)
        self.assertTrue(all(c['status'] == 'finite_overlap_estimate' for c in result['candidates']))
        np.testing.assert_allclose(decoded(result['projection']['matrix']),
                                   nonorthogonal.conj().T @ action @ nonorthogonal, atol=1e-14)
        anchors = topo.modular_generator_candidates(topo.mapping_class_matrix(v, v), word='U*S^-1')
        self.assertTrue(all(c['status'] == 'unresolved_vacuum_anchor' for c in anchors['candidates']))
        with self.assertRaisesRegex(ValueError, 'qualified generator word'):
            topo.modular_generator_candidates(topo.mapping_class_matrix(v, v), word='S*U')

    def test_finite_overlap_is_not_permission_for_norm_or_gram_changes(self):
        # Same full-rank span and normalized columns do not imply a unitary
        # action. An independent inner-product check catches this distortion.
        v = np.eye(4, dtype=np.complex128)[:, :2]
        changed = v.copy()
        changed[:, 1] = .1*v[:, 0]+np.sqrt(.99)*v[:, 1]
        measured = topo.mapping_class_matrix(v, changed)
        self.assertLess(measured['leakage_frobenius'], 1e-14)
        self.assertLess(measured['normalization_error'], 1e-14)
        self.assertGreater(measured['gram_preservation_error'], .1)
        self.assertEqual(measured['status'], 'failed_subspace_checks')
        result = topo.modular_generator_candidates(measured, word='U*S^-1')
        self.assertEqual(result['finite_estimate_count'], 0)
        scaled = topo.mapping_class_matrix(1.001*v, 1.001*v)
        self.assertEqual(scaled['status'], 'failed_subspace_checks')

    def test_mapping_action_distinguishes_rank_loss_and_true_leakage(self):
        v = np.eye(4, dtype=np.float64)[:, [0, 0]]
        changed = np.eye(4, dtype=np.float64)[:, [0, 1]]
        measured = topo.mapping_class_matrix(v, changed)
        self.assertEqual(measured['span_rank'], 1)
        self.assertEqual(measured['status'], 'failed_subspace_checks')
        self.assertAlmostEqual(measured['leakage_frobenius'], 1., places=13)
        self.assertAlmostEqual(measured['source_orthogonality_error'], np.sqrt(2.), places=13)
        with self.assertRaises(ValueError):
            topo.mapping_class_matrix(np.empty((4, 0)), np.empty((4, 0)))

    def test_projection_tolerance_does_not_select_span_rank_or_change_raw_data(self):
        # Two normalized, almost parallel columns still span the whole plane.
        v = np.array([[1., np.sqrt(1-.01**2)], [0., .01]], np.float64)
        gram = v.T @ v
        for project in (lambda t: topo.mapping_class_matrix(v, v, tolerance=t),
                        lambda t: topo.mapping_class_overlaps(gram, gram, gram, tolerance=t)):
            strict, loose = [project(t) for t in (1e-7, .02)]
            self.assertEqual(strict['span_rank'], 2)
            self.assertEqual(loose['span_rank'], 2)
            self.assertEqual(strict['span_rank_tolerance'], loose['span_rank_tolerance'])
            self.assertEqual(strict['leakage_frobenius'], loose['leakage_frobenius'])
            np.testing.assert_allclose(decoded(loose['matrix']), gram, atol=1e-14)
            self.assertEqual(strict['matrix'], loose['matrix'])
            self.assertEqual(loose['status'], 'finite_overlap_projection')

        # A Gram representation cannot recover directions below its input
        # precision, even when the original vectors can resolve them.
        v[0, 1], v[1, 1] = np.sqrt(1-1e-16), 1e-8
        gram = v.T @ v
        for tolerance in (1e-7, .02):
            self.assertEqual(topo.mapping_class_matrix(v, v, tolerance=tolerance)['span_rank'], 2)
            self.assertEqual(topo.mapping_class_overlaps(gram, gram, gram,
                tolerance=tolerance)['span_rank'], 1)

    def test_projection_check_keeps_known_leakage_and_gram_validity(self):
        v = np.eye(3)[:, :2]
        changed = v.copy()
        changed[:, 0] = [np.cos(1e-4), 0., np.sin(1e-4)]
        strict = topo.mapping_class_matrix(v, changed, tolerance=1e-7)
        loose = topo.mapping_class_matrix(v, changed, tolerance=1e-3)
        self.assertEqual(strict['status'], 'failed_subspace_checks')
        self.assertEqual(loose['status'], 'computed_conditional')
        self.assertEqual(strict['matrix'], loose['matrix'])
        self.assertAlmostEqual(loose['leakage_frobenius'], np.sin(1e-4), places=14)
        malformed = np.eye(2)
        malformed[0, 1] = 1e-5
        with self.assertRaisesRegex(ValueError, 'Hermitian'):
            topo.mapping_class_overlaps(malformed, np.eye(2), np.eye(2), tolerance=.02)
        for invalid in (0., -1., 1., float('nan'), float('inf')):
            with self.assertRaises(ValueError):
                topo.mapping_class_matrix(v, v, tolerance=invalid)

    def test_two_cut_comparison_preserves_complex_phases_and_independent_labels(self):
        q = 3
        s = np.exp(2j*np.pi*np.outer(np.arange(q), np.arange(q))/q)/np.sqrt(q)
        bases = [np.eye(q, dtype=np.complex128), s.conj().T]
        cycles = [[1, 0], [0, 1]]
        original = topo.modular_s_two_bases(bases, cycles)
        orders = [[2, 0, 1], [1, 2, 0]]
        changed = [b[:, order]*np.exp(1j*np.array([.3, -1.2, 2.1])*(i+1))
                   for i, (b, order) in enumerate(zip(bases, orders))]
        candidate = topo.modular_s_two_bases(changed, cycles)
        mapping = [np.argsort(order).tolist() for order in orders]
        result = topo.compare_mes_overlaps(original, candidate, basis_column_orders=mapping, tolerance=1e-12)
        self.assertTrue(result['within_tolerance'])
        self.assertEqual(result['compared_quantity'], 'phase_fixed_two_cut_overlap')
        self.assertEqual(result['physical_correspondence'], 'caller_declared_not_verified')
        self.assertIsNone(original['S'])
        np.testing.assert_allclose(decoded(result['reference_matrix']), s, atol=1e-14)
        # Equal magnitudes do not erase the opposite complex phase.
        conjugate = topo.modular_s_two_bases([b.conj() for b in bases], cycles)
        result = topo.compare_mes_overlaps(original, conjugate, basis_column_orders=[list(range(q))]*2,
                                           tolerance=1e-12)
        self.assertFalse(result['within_tolerance'])
        self.assertGreater(result['max_entry_error'], .9)
        np.testing.assert_allclose(np.abs(decoded(original['raw_overlap'])),
                                   np.abs(decoded(conjugate['raw_overlap'])), atol=1e-14)

    def test_three_cut_comparison_aligns_intermediate_anchors_before_extraction(self):
        rng = np.random.default_rng(34112)
        for q in (2, 3, 4):
            s = np.exp(2j*np.pi*np.outer(np.arange(q), np.arange(q))/q)/np.sqrt(q)
            t = np.diag(np.exp(1j*np.arange(q)**2*.43))
            bases = [np.eye(q, dtype=np.complex128), s.conj().T, t @ s.conj().T @ t]
            cycles = [[1, 0], [0, 1], [1, 1]]
            for finite_defect in (False, True):
                with self.subTest(q=q, finite_defect=finite_defect):
                    physical = [b.copy() for b in bases]
                    if finite_defect:
                        physical[1][:, 0] += .02*physical[1][:, 1]
                        physical[1] /= np.linalg.norm(physical[1], axis=0)
                    reference = topo.modular_s_three_bases(physical, cycles)
                    orders = [rng.permutation(q).tolist() for _ in physical]
                    # A different ambient coordinate dimension supplies no
                    # cross-size ket overlap to the comparison.
                    changed = [np.vstack((b[:, order]*np.exp(1j*rng.normal(size=q)), np.zeros((2, q))))
                               for b, order in zip(physical, orders)]
                    candidate = topo.modular_s_three_bases(changed, cycles)
                    result = topo.compare_mes_overlaps(reference, candidate,
                        basis_column_orders=[np.argsort(order).tolist() for order in orders], tolerance=1e-12)
                    self.assertTrue(result['within_tolerance'], result)
                    np.testing.assert_allclose(decoded(result['reference_matrix']), decoded(reference['S']), atol=1e-13)
                    if finite_defect:
                        self.assertEqual(result['source_statuses'], ['finite_overlap_estimate']*2)
                        self.assertGreater(reference['basis_orthogonality_errors'][1], .01)
                    json.dumps(result, allow_nan=False)

    def test_cut_comparison_retains_unresolved_anchors_conditioning_and_orders(self):
        identity = np.eye(2)
        cycles = [[1, 0], [0, 1]]
        two = topo.modular_s_two_bases([identity]*2, cycles)
        result = topo.compare_mes_overlaps(two, two, basis_column_orders=[[0, 1]]*2, tolerance=1e-8)
        self.assertEqual(result['status'], 'unresolved_overlap_anchor')
        self.assertIsNone(result['within_tolerance'])
        almost = np.array([[1., 1.], [0., 1e-4]])
        almost /= np.linalg.norm(almost, axis=0)
        three = topo.modular_s_three_bases([almost]*3, cycles+[[1, 1]])
        result = topo.compare_mes_overlaps(three, three, basis_column_orders=[[0, 1]]*3, tolerance=1e-8)
        self.assertEqual(result['status'], 'unresolved_overlap_conditioning')
        self.assertIsNone(result['within_tolerance'])
        for orders in ([[0, 0], [0, 1]], [[False, 1], [0, 1]], [[0, 1]]):
            with self.assertRaises(ValueError):
                topo.compare_mes_overlaps(two, two, basis_column_orders=orders)
        with self.assertRaises(ValueError):
            topo.compare_mes_overlaps(two, three, basis_column_orders=[[0, 1]]*2)
        with self.assertRaises(ValueError):
            topo.compare_mes_overlaps(two, {**two, 'cycles': list(reversed(cycles))}, basis_column_orders=[[0, 1]]*2)

    def test_two_cut_overlaps_preserve_independent_labels_and_finite_defects(self):
        rng = np.random.default_rng(106903)
        for q in (2, 3, 4, 5):
            s = np.exp(2j*np.pi*np.outer(np.arange(q), np.arange(q))/q)/np.sqrt(q)
            for _ in range(4):
                common = np.linalg.qr(rng.normal(size=(q+2, q))+1j*rng.normal(size=(q+2, q)))[0]
                orders = [np.r_[0, rng.permutation(np.arange(1, q))] for _ in range(2)]
                bases = [common[:, orders[0]]*np.exp(1j*rng.normal(size=q)),
                         (common @ s.conj().T)[:, orders[1]]*np.exp(1j*rng.normal(size=q))]
                value = topo.modular_s_two_bases(bases, [[1, 0], [0, 1]])
                self.assertIsNone(value['S'])
                np.testing.assert_allclose(decoded(value['raw_overlap']), bases[1].conj().T@bases[0], atol=1e-14)
                np.testing.assert_allclose(decoded(value['phase_fixed_overlap']), s[np.ix_(orders[1], orders[0])], atol=1e-14)
                self.assertIn('independent MES label permutations', value['ambiguities'])
        bases[0][:, 1] += .02*bases[0][:, 0]
        bases[0][:, 1] /= np.linalg.norm(bases[0][:, 1])
        original = bases[0].copy()
        value = topo.modular_s_two_bases(bases, [[1, 0], [0, 1]])
        self.assertEqual(value['orthogonality_status'], 'finite_overlap')
        self.assertGreater(value['raw_overlap_unitarity_error'], .01)
        np.testing.assert_array_equal(bases[0], original)
        zeros = topo.modular_s_two_bases([np.eye(3)]*2, [[1, 0], [0, 1]])
        self.assertIsNone(zeros['phase_fixed_overlap'])
        np.testing.assert_array_equal(decoded(zeros['raw_overlap']), np.eye(3))
        with self.assertRaisesRegex(ValueError, 'intersection'):
            topo.modular_s_two_bases(bases, [[0, 1], [1, 0]])

    def test_mes_observation_failure_does_not_change_search_and_native_failures_are_visible(self):
        physical = frame(np.eye(4)[:, [0, 3]], 2)
        options = dict(region=[0], starts=12, seed=401, memory_bytes=2**29)
        ordinary = topo.mes(physical, 2, **options)
        def failing(event):
            raise OSError('unavailable progress sink')
        self.assertEqual(ordinary, topo.mes(physical, 2, observer=failing, **options))
        events = []
        with patch.object(topo.optimize, 'minimize', side_effect=RuntimeError('native failure')):
            with self.assertRaisesRegex(RuntimeError, 'native failure'):
                topo.mes(physical, 2, observer=events.append, **options)
        phases = [e['phase'] for e in events]
        self.assertIn('mes_contraction_start', phases)
        self.assertIn('mes_contraction_return', phases)
        self.assertEqual(phases[-2:], ['mes_search_start', 'mes_search_failure'])
        self.assertEqual([e['completed'] for e in events if e['phase'] == 'mes_contraction_progress'], [1, 2, 3, 4])

    def test_cached_purity_and_gradient_match_direct_schmidt_calculation(self):
        rng = np.random.default_rng(91203)
        states = np.linalg.qr(rng.normal(size=(16, 3))+1j*rng.normal(size=(16, 3)))[0]
        result = frame(states, 4)
        functional = topo.PurityFunctional(result, 3, [0, 2], memory_bytes=2**29)
        for _ in range(8):
            x = rng.normal(size=6)
            value, gradient = functional.value_gradient(x)
            c = x[:3]+1j*x[3:]
            c /= np.linalg.norm(c)
            selected, _ = obs.selected_states(result, 3, c[:, None])
            schmidt = obs.ordinary_entanglement(selected, [1], regions=[[0, 2]])['regions'][0]['states'][0]
            self.assertAlmostEqual(value, schmidt['renyi2_nats'], places=12)
            self.assertAlmostEqual(math.exp(-value), functional.direct(c), places=12)
            step = 2e-6
            independent = np.array([(functional.value_gradient(x+step*e)[0]-
                                     functional.value_gradient(x-step*e)[0])/(2*step) for e in np.eye(6)])
            np.testing.assert_allclose(gradient, independent, atol=2e-9)
        underestimated = topo.PurityFunctional(result, 3, [0, 2], memory_bytes=1)
        a, da = functional.value_gradient(x)
        b, db = underestimated.value_gradient(x)
        self.assertAlmostEqual(a, b, places=13)
        np.testing.assert_allclose(da, db, atol=1e-13)

    def test_mes_search_recovers_physical_minima_after_complex_basis_rotation(self):
        rng = np.random.default_rng(91303)
        u = np.linalg.qr(rng.normal(size=(2, 2))+1j*rng.normal(size=(2, 2)))[0]
        physical = np.eye(4)[:, [0, 3]]
        result = frame(physical @ u, 2)
        output = topo.mes(result, 2, region=[0], starts=24, seed=9312, memory_bytes=2**29)
        self.assertEqual(output['status'], 'candidate_bases_found', output)
        self.assertEqual(len(output['minima']), 2)
        basis = decoded(output['bases'][0]['coefficients'])
        recovered = result.states @ basis
        np.testing.assert_allclose(np.sort(np.max(np.abs(physical.T @ recovered), axis=0)), [1., 1.], atol=1e-8)
        for minimum in output['minima']:
            self.assertAlmostEqual(minimum['renyi2_nats'], 0., places=10)
            self.assertGreaterEqual(minimum['repetitions'], 2)

    def test_flat_entanglement_manifold_is_not_a_qualified_mes_basis(self):
        result = frame(np.eye(4)[:, :2], 2)
        with patch.object(topo.PurityFunctional, 'direct', side_effect=AssertionError('No isolated minimum to reconstruct.')):
            output = topo.mes(result, 2, region=[0], starts=8, seed=9313, memory_bytes=2**29)
        self.assertEqual(output['status'], 'unresolved')
        self.assertFalse(output['bases'])
        self.assertTrue(all(abs(row['renyi2_nats']) < 1e-10 for row in output['attempts']))
        self.assertTrue(all(row['direct_purity_difference'] is None for row in output['attempts']))

    def test_unfinished_mes_search_retains_attempts_without_reconstructing_states(self):
        rng = np.random.default_rng(15937)
        states = np.linalg.qr(rng.normal(size=(16, 3))+1j*rng.normal(size=(16, 3)))[0]
        with patch.object(topo.PurityFunctional, 'direct', side_effect=AssertionError('Unfinished optimization.')):
            output = topo.mes(frame(states, 4), 3, region=[0], starts=4, seed=39117,
                              max_iterations=1, tolerance=1e-10, memory_bytes=2**29)
        self.assertFalse(output['bases'])
        self.assertFalse(output['minima'])
        self.assertEqual(len(output['attempts']), 4)
        for row in output['attempts']:
            self.assertEqual(row['status'], 'unresolved_or_nonisolated')
            self.assertGreater(row['gradient_norm'], 1e-10)
            self.assertIsNone(row['direct_purity_difference'])
            self.assertIn('coefficients', row)
        json.dumps(output, allow_nan=False)

    def test_mes_minima_still_require_independent_direct_purity_agreement(self):
        result = frame(np.eye(4)[:, [0, 3]], 2)
        # Standard BFGS finds the two pure-product minima. A disagreement with
        # direct state contraction must reject them despite the small gradient.
        with patch.object(topo.PurityFunctional, 'direct', return_value=.75) as direct:
            output = topo.mes(result, 2, region=[0], starts=4, seed=39117,
                              tolerance=1e-10, memory_bytes=2**29)
        self.assertEqual(direct.call_count, 4)
        self.assertFalse(output['minima'])
        self.assertFalse(output['bases'])
        for row in output['attempts']:
            self.assertLessEqual(row['gradient_norm'], 1e-10)
            self.assertGreater(row['minimum_tangent_curvature'], 1e-7)
            self.assertGreater(row['direct_purity_difference'], .2)
            self.assertEqual(row['status'], 'unresolved_or_nonisolated')

    def test_nonorthogonal_product_minima_are_retained_without_basis_repair(self):
        # This span contains exactly two product rays, |00> and |++>.
        # Both are exact isolated entropy minima, with overlap 1/2. They
        # cannot be orthogonalized while preserving the measured minima.
        product = np.column_stack((np.eye(4)[:, 0], np.ones(4)/2))
        result = frame(np.linalg.qr(product)[0], 2)
        output = topo.mes(result, 2, region=[0], starts=24, seed=9314, memory_bytes=2**29)
        self.assertEqual(output['status'], 'finite_overlap_bases_found', output)
        self.assertEqual(len(output['minima']), 2)
        basis = output['bases'][0]
        recovered = result.states @ decoded(basis['coefficients'])
        np.testing.assert_allclose(np.max(np.abs(product.T @ recovered), axis=0), 1., atol=1e-8)
        gram = decoded(basis['gram_matrix'])
        self.assertAlmostEqual(abs(gram[0, 1]), .5, places=7)
        self.assertEqual(basis['orthogonality_status'], 'finite_overlap')
        for column in recovered.T:
            self.assertAlmostEqual(obs.schmidt_data(column.reshape(2, 2), tolerance=1e-8)['renyi2_nats'], 0., places=10)
        self.assertTrue(all('coefficients' in row for row in output['attempts']))

    def test_mes_purity_consistency_is_relative_and_independent_of_optimizer_stop(self):
        # Maximally entangled states have known purity 1/d. Corrupting the
        # cached tensor must not hide behind small absolute purity or a loose
        # optimizer setting. Conversely, tightening optimization does not
        # demand more accuracy from a previously adequate contraction.
        for dimension in (2, 64):
            column = (np.eye(dimension)/math.sqrt(dimension)).reshape(-1, 1)
            source = frame(column, 2*int(math.log2(dimension)))
            region = list(range(int(math.log2(dimension))))
            for relative_change in (0., 5e-10, 1e-5):
                for tolerance in (1e-4, 1e-8, 1e-12):
                    with self.subTest(dimension=dimension, change=relative_change, tolerance=tolerance):
                        objective = topo.PurityFunctional(source, 1, region, memory_bytes=2**29)
                        objective.tensor *= 1+relative_change
                        result = topo.mes_search(objective, region=region, starts=2,
                            seed=39117, tolerance=tolerance, memory_bytes=2**29)
                        self.assertEqual(bool(result['bases']), relative_change < 1e-8)
                        for row in result['attempts']:
                            self.assertAlmostEqual(row['direct_purity_relative_difference'],
                                relative_change/(1+relative_change), delta=2e-14)
                        self.assertEqual(result['direct_purity_relative_tolerance'], 1e-8)

    def test_nonpositive_or_nonfinite_direct_mes_purity_is_not_accepted(self):
        source = frame(np.eye(4)[:, :1], 2)
        for purity in (0., -1., float('nan'), float('inf')):
            with self.subTest(purity=purity), patch.object(topo.PurityFunctional, 'direct', return_value=purity):
                with self.assertRaisesRegex(FloatingPointError, 'finite and positive'):
                    topo.mes(source, 1, region=[0], starts=2, seed=7,
                             tolerance=1e-3, memory_bytes=2**29)

    def test_shallow_mes_directions_recover_from_retained_standard_solver_endpoints(self):
        theta = .0005
        local = np.array([np.cos(theta), np.sin(theta)], np.float64)
        products = np.column_stack((np.eye(4)[:, 0], np.kron(local, local)))
        rng = np.random.default_rng(914829)
        rotation = np.linalg.qr(rng.normal(size=(2, 2))+1j*rng.normal(size=(2, 2)))[0]
        physical = frame(np.linalg.qr(products)[0] @ rotation, 2)
        with patch.object(topo.optimize, 'minimize', wraps=topo.optimize.minimize) as native:
            output = topo.mes(physical, 2, region=[0], starts=12, seed=9315,
                              max_iterations=600, memory_bytes=2**29)
        self.assertEqual(native.call_count, 12)  # Recovery must not repeat the BFGS search.
        self.assertEqual(output['status'], 'finite_overlap_bases_found', output)
        self.assertEqual(len(output['minima']), 2)
        recovered = physical.states @ decoded(output['bases'][0]['coefficients'])
        for column in recovered.T:
            self.assertLess(min(np.linalg.norm(column-p*np.vdot(p, column)) for p in products.T), 2e-8)
        self.assertTrue(any(a.get('refinement', {}).get('selected') == 'refined' for a in output['attempts']))
        json.dumps(output, allow_nan=False)

    def test_resolved_mes_basis_does_not_run_stationarity_refinement(self):
        physical = frame(np.eye(4)[:, [0, 3]], 2)
        with patch.object(topo.optimize, 'root', side_effect=AssertionError('Already resolved.')):
            result = topo.mes(physical, 2, region=[0], starts=12, seed=9315, memory_bytes=2**29)
        self.assertTrue(result['bases'])
        self.assertFalse(any('refinement' in a for a in result['attempts']))

    def test_mes_curvature_matches_exact_shallow_product_minima(self):
        rng = np.random.default_rng(9318)
        for theta in (.0025, .0005, .0001, .00005):
            local = np.array([np.cos(theta), np.sin(theta)])
            products = np.column_stack((np.eye(4)[:, 0], np.kron(local, local)))
            expected = 4*np.sin(theta)**2/(1+np.cos(theta)**2)
            for rotated in (False, True):
                with self.subTest(theta=theta, rotated=rotated):
                    rotation = np.linalg.qr(rng.normal(size=(2, 2))+1j*rng.normal(size=(2, 2)))[0] if rotated else np.eye(2)
                    columns = np.linalg.qr(products)[0] @ rotation
                    objective = topo.PurityFunctional(frame(columns, 2), 2, [0], memory_bytes=2**29)
                    exact = columns.conj().T @ products
                    attempts = []
                    for c in exact.T:
                        hessian, resolution = objective.projective_hessian(c)
                        np.testing.assert_allclose(np.linalg.eigvalsh(hessian), expected, rtol=0., atol=1e-14)
                        self.assertLess(resolution, expected/100)
                        candidate = topo._mes_candidate(objective, np.r_[c.real, c.imag], 1e-8)
                        self.assertEqual(candidate['status'], 'isolated_stationary_minimum')
                        attempts.append(candidate)
                    result = topo._mes_bases(objective, attempts, [0], 2, 0)
                    self.assertEqual(result['status'], 'finite_overlap_bases_found')
                    self.assertEqual(len(result['minima']), 2)
                    self.assertEqual(len(result['bases']), 1)
                    # The midpoint is a saddle, even when its negative
                    # curvature lies below the former fixed isolation scale.
                    middle = exact.sum(axis=1)
                    middle /= np.linalg.norm(middle)
                    saddle = topo._mes_candidate(objective, np.r_[middle.real, middle.imag], 1e-8)
                    self.assertLess(saddle['minimum_tangent_curvature'], 0.)
                    self.assertIsNone(saddle['direct_purity_difference'])
                    json.dumps(result, allow_nan=False)

    def test_mes_analytic_hessian_matches_independent_gradient_differences(self):
        from scipy.linalg import null_space
        rng = np.random.default_rng(9351)
        for sites, q in ((4, 2), (6, 3), (8, 4), (8, 8)):
            with self.subTest(sites=sites, q=q):
                columns = np.linalg.qr(rng.normal(size=(2**sites, q))+1j*rng.normal(size=(2**sites, q)))[0]
                objective = topo.PurityFunctional(frame(columns, sites), q, list(range(sites//2)), memory_bytes=2**29)
                c = rng.normal(size=q)+1j*rng.normal(size=q)
                c /= np.linalg.norm(c)
                actual, _ = objective.projective_hessian(c)
                complement = null_space(c.conj()[None, :])
                directions = np.column_stack((complement, 1j*complement))
                tangent = np.r_[directions.real, directions.imag]
                x, step = np.r_[c.real, c.imag], 1e-5
                finite = np.column_stack([tangent.T @ (objective.value_gradient(x+step*d)[1]
                    - objective.value_gradient(x-step*d)[1])/(2*step) for d in tangent.T])
                np.testing.assert_allclose(actual, finite, rtol=0., atol=2e-9)

    def test_flat_and_unresolved_curvature_do_not_qualify_an_mes_basis(self):
        # A flat product manifold, a quartic minimum with zero Hessian, and
        # nearby true minima below the local direction resolution are distinct
        # reasons not to claim a resolved independent basis.
        rng = np.random.default_rng(9437)
        flat = [np.eye(4)[:, :2], np.column_stack((np.eye(4)[:, 0], np.array([0., 1., 1., 0.])/math.sqrt(2)))]
        for physical in flat:
            rotation = np.linalg.qr(rng.normal(size=(2, 2))+1j*rng.normal(size=(2, 2)))[0]
            columns = physical @ rotation
            objective = topo.PurityFunctional(frame(columns, 2), 2, [0], memory_bytes=2**29)
            c = columns.conj().T @ np.eye(4)[:, 0]
            result = topo._mes_candidate(objective, np.r_[c.real, c.imag], 1e-8)
            self.assertLessEqual(result['minimum_tangent_curvature'], result['tangent_curvature_resolution_estimate'])
            self.assertEqual(result['status'], 'unresolved_or_nonisolated')
            self.assertIsNone(result['direct_purity_difference'])
        theta = 1e-5
        local = np.array([np.cos(theta), np.sin(theta)])
        products = np.column_stack((np.eye(4)[:, 0], np.kron(local, local)))
        columns = np.linalg.qr(products)[0]
        objective = topo.PurityFunctional(frame(columns, 2), 2, [0], memory_bytes=2**29)
        attempts = [topo._mes_candidate(objective, np.r_[c, np.zeros(2)], 1e-8) for c in (columns.T @ products).T]
        result = topo._mes_bases(objective, attempts, [0], 2, 0)
        self.assertTrue(all(a['status'] == 'isolated_stationary_minimum' for a in attempts))
        self.assertEqual(result['status'], 'unresolved_basis_direction_precision')
        self.assertFalse(result['bases'])

    def test_mes_basis_rank_and_overlap_do_not_depend_on_optimizer_stop(self):
        for overlap in (.01, np.cos(.0025)**2):
            local = np.array([math.sqrt(overlap), math.sqrt(1-overlap)])
            products = np.column_stack((np.eye(4)[:, 0], np.kron(local, local)))
            columns = np.linalg.qr(products)[0]
            objective = topo.PurityFunctional(frame(columns, 2), 2, [0], memory_bytes=2**29)
            c = columns.T @ products
            for tolerance in (1e-2, 1e-3, 1e-8, 1e-12):
                with self.subTest(overlap=overlap, tolerance=tolerance):
                    # Exact optimizer endpoints isolate the classification
                    # from how many iterations a requested stop would take.
                    native = [SimpleNamespace(x=np.r_[x, np.zeros(2)], nit=1, success=True) for x in c.T]
                    with patch.object(topo.optimize, 'minimize', side_effect=native):
                        result = topo.mes_search(objective, region=[0], starts=2, seed=4,
                            tolerance=tolerance, memory_bytes=2**29)
                    self.assertEqual(result['status'], 'finite_overlap_bases_found')
                    self.assertEqual(len(result['bases']), 1)
                    basis = result['bases'][0]
                    self.assertEqual(basis['orthogonality_tolerance'], 1e-8)
                    self.assertAlmostEqual(basis['orthogonality_error'], math.sqrt(2)*overlap, places=13)
                    self.assertGreater(basis['minimum_singular_value'], result['basis_rank_tolerance'])

    def test_actual_shallow_search_preserves_direction_uncertainty_and_distinct_rays(self):
        theta = .0001
        local = np.array([np.cos(theta), np.sin(theta)])
        products = np.column_stack((np.eye(4)[:, 0], np.kron(local, local)))
        rng = np.random.default_rng(9411)
        rotation = np.linalg.qr(rng.normal(size=(2, 2))+1j*rng.normal(size=(2, 2)))[0]
        columns = np.linalg.qr(products)[0] @ rotation
        result = topo.mes(frame(columns, 2), 2, region=[0], starts=12, seed=9411,
                          max_iterations=600, memory_bytes=2**29)
        self.assertEqual(result['status'], 'finite_overlap_bases_found')
        # Several approximate endpoints can describe the same true minimum.
        # Their grouping at the recorded resolution is not a physical count.
        # No accepted basis may turn that scatter into two distinct directions.
        for basis in result['bases']:
            states = columns @ decoded(basis['coefficients'])
            distances = np.array([[np.linalg.norm(s-p*np.vdot(p, s)) for p in products.T] for s in states.T])
            self.assertEqual(len(set(np.argmin(distances, axis=1))), 2)
            actual_error = np.linalg.norm(distances.min(axis=1))
            self.assertLessEqual(actual_error, basis['coefficient_error_estimate_frobenius'])
            self.assertGreater(basis['orthogonality_error'], 1.)
        self.assertTrue(any(a.get('refinement', {}).get('selected') == 'refined' for a in result['attempts']))

    def test_mes_ray_clustering_is_invariant_under_phase_and_input_order(self):
        columns = np.eye(4)[:, [0, 3]]
        objective = topo.PurityFunctional(frame(columns, 2), 2, [0], memory_bytes=2**29)
        c = np.eye(2, dtype=np.complex128)
        for order in ([0, 0, 1, 1], [1, 0, 1, 0]):
            attempts = []
            for n, index in enumerate(order):
                ray = c[:, index]*np.exp(1j*(n+.2))
                attempts.append(topo._mes_candidate(objective, np.r_[ray.real, ray.imag], 1e-8))
            result = topo._mes_bases(objective, attempts, [0], 4, 0)
            self.assertEqual(len(result['minima']), 2)
            self.assertEqual(len(result['bases']), 1)
            self.assertTrue(all(m['repetitions'] == 2 for m in result['minima']))
            self.assertEqual(result['bases'][0]['repeat_discovery'], 'all_minima_repeated')

    def test_mes_refinement_keeps_resolved_rays_and_rechecks_native_returns(self):
        theta = .0025
        local = np.array([np.cos(theta), np.sin(theta)], np.float64)
        products = np.column_stack((np.eye(4)[:, 0], np.kron(local, local)))
        physical = frame(np.linalg.qr(products)[0], 2)
        exact = physical.states.T @ products
        uncertain = np.array([np.cos(5e-5), np.sin(5e-5)])
        saddle = exact[:, 0]+exact[:, 1]
        saddle /= np.linalg.norm(saddle)
        for outcome in ('accurate', 'saddle', 'zero', 'direct_disagreement'):
            with self.subTest(outcome=outcome):
                native = [SimpleNamespace(x=np.r_[c, np.zeros(2)], nit=1, success=True)
                          for c in (exact[:, 0], uncertain)]
                proposed = saddle if outcome == 'saddle' else np.zeros(2) if outcome == 'zero' else exact[:, 1]
                events = []
                def root(function, initial, **options):
                    function(initial)
                    # Independent physical checks, not native status, decide.
                    return SimpleNamespace(x=np.r_[proposed, np.zeros(2)], success=outcome != 'accurate')
                direct_values = [1., 1., .75 if outcome == 'direct_disagreement' else 1.]
                with patch.object(topo.optimize, 'minimize', side_effect=native), \
                        patch.object(topo.optimize, 'root', side_effect=root) as refined, \
                        patch.object(topo.PurityFunctional, 'direct', side_effect=direct_values):
                    result = topo.mes(physical, 2, region=[0], starts=2, seed=9315,
                                      observer=events.append, memory_bytes=2**29)
                self.assertEqual(refined.call_count, 1)
                self.assertNotIn('refinement', result['attempts'][0])
                np.testing.assert_allclose(decoded(result['attempts'][0]['coefficients']), exact[:, 0], atol=1e-15)
                self.assertEqual(bool(result['bases']), outcome == 'accurate')
                detail = result['attempts'][1]['refinement']
                self.assertEqual(detail['selected'], 'refined' if outcome == 'accurate' else 'original')
                self.assertEqual(detail['function_evaluations'], 1)
                if outcome == 'saddle':
                    self.assertLess(detail['candidate_tangent_curvature'], 0.)
                if outcome == 'direct_disagreement':
                    self.assertGreater(detail['candidate_direct_purity_difference'], .2)
                phases = [e['phase'] for e in events]
                self.assertIn('mes_refinement_start', phases)
                self.assertIn('mes_refinement_progress', phases)
                self.assertEqual(phases[-1], 'mes_refinement_return')
                self.assertEqual('mes_refinement_failure' in phases, outcome == 'zero')
                json.dumps(result, allow_nan=False)

    def test_finite_tee_estimate_is_not_a_phase_classifier(self):
        product = frame(np.eye(16)[:, :1], 4)
        for construction in ['kitaev_preskill', 'levin_wen']:
            value = topo.tee(product, 1, regions=[[0], [1], [2]], construction=construction)
            self.assertEqual(value['states'][0]['gamma_estimate_nats'], 0.)
            self.assertNotIn('state_error_allowance_nats', value['states'][0])
            self.assertNotIn('state_trace_distance_assumption', value)
        # A four-qutrit absolutely maximally entangled state has a positive
        # KP combination on single factors, without a thermodynamic geometry.
        state = np.zeros((81, 1), np.float64)
        for i in range(3):
            for j in range(3):
                state[np.ravel_multi_index((i, j, (i+j)%3, (i+2*j)%3), (3,)*4), 0] = 1/3
        value = topo.tee(frame(state, 4, twice_spin=2), 1, regions=[[0], [1], [2]], construction='kitaev_preskill')
        self.assertAlmostEqual(value['states'][0]['gamma_estimate_nats'], 2*math.log(3), places=12)
        self.assertIsNone(value['thermodynamic_gamma'])
        with self.assertRaisesRegex(ValueError, 'disjoint'):
            topo.tee(product, 1, regions=[[0], [0, 1], [2]], construction='kitaev_preskill')

    def test_short_range_entangled_cluster_can_have_positive_finite_kp_value(self):
        # Three local CZ gates on |++++> prepare this short-range entangled
        # four-site path. Its one-site KP regions yield +log(2); this is a
        # finite boundary/corner contribution, not intrinsic topological order.
        rows = np.arange(16, dtype=np.int64)
        bits = (rows[:, None] >> np.arange(3, -1, -1)) & 1
        phase = np.sum(bits[:, :-1]*bits[:, 1:], axis=1) % 2
        state = ((1-2*phase)/4.).astype(np.float64)[:, None]
        value = topo.tee(frame(state, 4), 1, regions=[[0], [1], [2]], construction='kitaev_preskill')
        self.assertAlmostEqual(value['states'][0]['gamma_estimate_nats'], math.log(2), places=12)
        self.assertIsNone(value['thermodynamic_gamma'])

    def test_shallow_minimum_optimizer_scatter_is_not_an_independent_mes_basis(self):
        # The span has two nearby genuine product rays. Two inaccurate native
        # returns around the SAME ray have small gradients and formal rank two,
        # but that rank is below their local direction uncertainty.
        theta = .0025
        local = np.array([np.cos(theta), np.sin(theta)], np.float64)
        products = np.column_stack((np.eye(4)[:, 0], np.kron(local, local)))
        physical = frame(np.linalg.qr(products)[0], 2)
        coefficients = [np.array([np.cos(delta), np.sin(delta)]) for delta in [-5e-5, 5e-5]]
        native = [SimpleNamespace(x=np.r_[c, np.zeros(2)], nit=1, success=True) for c in coefficients]
        with patch.object(topo.optimize, 'minimize', side_effect=native), \
                patch.object(topo.optimize, 'root', side_effect=RuntimeError('Controlled refinement failure.')):
            output = topo.mes(physical, 2, region=[0], starts=2, seed=9315, memory_bytes=2**29)
        self.assertTrue(all(a['status'] == 'isolated_stationary_minimum' for a in output['attempts']))
        self.assertEqual(len(output['minima']), 2)
        self.assertFalse(output['bases'])
        self.assertEqual(output['status'], 'unresolved_basis_direction_precision')
        self.assertEqual(output['rejected_basis_counts']['unresolved_direction_precision'], 1)
        self.assertTrue(output['global_independence_check']['all_combinations_unresolved'])
        self.assertTrue(all(a['refinement']['selected'] == 'original' for a in output['attempts']))
        self.assertTrue(all('Controlled refinement failure' in a['refinement']['failure'] for a in output['attempts']))
        self.assertGreater(np.linalg.svd(np.column_stack(coefficients), compute_uv=False)[-1], 1e-8)

        # Actual nearby nonorthogonal minima remain eligible when localized.
        exact = physical.states.T @ products
        native = [SimpleNamespace(x=np.r_[c, np.zeros(2)], nit=1, success=True) for c in exact.T]
        with patch.object(topo.optimize, 'minimize', side_effect=native):
            accurate = topo.mes(physical, 2, region=[0], starts=2, seed=9315, memory_bytes=2**29)
        self.assertEqual(accurate['status'], 'finite_overlap_bases_found')
        self.assertEqual(len(accurate['bases']), 1)
        self.assertGreater(accurate['bases'][0]['independence_margin_estimate'], 0.)
        self.assertFalse(accurate['global_independence_check']['all_combinations_unresolved'])

    def test_three_cut_interferometry_is_covariant_to_independent_phases_and_labels(self):
        root2 = np.sqrt(2.)
        controls = [(np.array([[1, 1], [1, -1]])/root2, np.diag([1., 1j])),
            (np.array([[1, root2, 1], [root2, 0, -root2], [1, -root2, 1]])/2,
             np.diag([1., np.exp(1j*np.pi/8), -1.])),
            (np.array([[1, 1, 1, 1], [1, 1, -1, -1], [1, -1, 1, -1], [1, -1, -1, 1]])/2,
             np.diag([1., 1., 1., -1.]))]
        rng = np.random.default_rng(9401)
        for s, t in controls:
            q = len(s)
            common = np.linalg.qr(rng.normal(size=(q, q))+1j*rng.normal(size=(q, q)))[0]
            for _ in range(6):
                orderings = [np.r_[0, rng.permutation(np.arange(1, q))] for _ in range(3)]
                bases = [np.eye(q, dtype=np.complex128), s.conj().T, t @ s.conj().T @ t]
                bases = [common @ b[:, p] * np.exp(1j*rng.uniform(-np.pi, np.pi, q))
                         for b, p in zip(bases, orderings)]
                result = topo.modular_s_three_bases(bases, [[1, 0], [0, 1], [1, 1]])
                np.testing.assert_allclose(decoded(result['S']), s[np.ix_(orderings[0], orderings[0])], atol=1e-13)
                self.assertLess(result['unitarity_error'], 1e-13)
                # A selected ground span can sit inside a larger retained
                # frame; its coordinate matrix need not be square.
                embedded = [np.vstack((b, np.zeros((1, q)))) for b in bases]
                np.testing.assert_allclose(decoded(topo.modular_s_three_bases(embedded,
                    [[1, 0], [0, 1], [1, 1]])['S']), decoded(result['S']), atol=1e-13)
                embedded[1][[0, q]] = embedded[1][[q, 0]]
                with self.assertRaisesRegex(ValueError, 'same retained physical subspace'):
                    topo.modular_s_three_bases(embedded, [[1, 0], [0, 1], [1, 1]])
            with self.assertRaisesRegex(ValueError, 'intersection'):
                topo.modular_s_three_bases(bases, [[0, 1], [1, 0], [1, 1]])

    def test_three_cut_estimate_retains_finite_overlaps_and_unresolved_conditioning(self):
        s = np.array([[1., 1.], [1., -1.]])/np.sqrt(2.)
        t = np.diag([1., 1j])
        bases = [np.eye(2, dtype=np.complex128), s.copy(), t @ s @ t]
        bases[0][:, 1] += .03*bases[0][:, 0]
        bases[0][:, 1] /= np.linalg.norm(bases[0][:, 1])
        unchanged = [b.copy() for b in bases]
        value = topo.modular_s_three_bases(bases, [[1, 0], [0, 1], [1, 1]])
        self.assertEqual(value['status'], 'finite_overlap_estimate')
        self.assertGreater(value['basis_orthogonality_errors'][0], .04)
        self.assertGreater(np.linalg.norm(decoded(value['S'])-s), .01)
        np.testing.assert_allclose(decoded(value['raw_overlaps'][0]), bases[1].conj().T @ bases[0], atol=1e-15)
        for before, after in zip(unchanged, bases):
            np.testing.assert_array_equal(before, after)
        # Each individual coefficient frame is full rank at this tolerance,
        # but their overlap is too ill-conditioned to invert reliably.
        almost_parallel = np.array([[1., 1.], [0., 1e-4]])
        almost_parallel /= np.linalg.norm(almost_parallel, axis=0)
        failed = topo.modular_s_three_bases([almost_parallel]*3, [[1, 0], [0, 1], [1, 1]])
        self.assertEqual(failed['status'], 'unresolved_overlap_conditioning')
        self.assertIsNone(failed['S'])
        with self.assertRaisesRegex(ValueError, 'linearly independent'):
            topo.modular_s_three_bases([np.ones((2, 2))/np.sqrt(2.)]*3, [[1, 0], [0, 1], [1, 1]])

    def test_mapping_class_projection_preserves_t_phases_and_rejects_leakage(self):
        v = np.eye(8, dtype=np.complex128)[:, :4]
        t = np.diag([1., 1j, -1., -1j])
        result = topo.mapping_class_matrix(v, v @ t)
        self.assertEqual(result['status'], 'computed_conditional')
        np.testing.assert_array_equal(decoded(result['matrix']), t)
        corrupted = v @ t
        corrupted[:, 0] = np.eye(8)[:, 7]
        result = topo.mapping_class_matrix(v, corrupted)
        self.assertEqual(result['status'], 'failed_subspace_checks')
        self.assertEqual(result['leakage_frobenius'], 1.)

    def test_forward_transport_matches_spin_berry_phase_under_path_refinement_and_gauge_changes(self):
        theta = .91
        expected = np.exp(-1j*np.pi*(1-np.cos(theta)))
        errors = []
        rng = np.random.default_rng(95201)
        for steps in (24, 48, 96):
            frames = [np.array([[np.cos(theta/2)], [np.exp(1j*phi)*np.sin(theta/2)]], np.complex128)
                      for phi in np.linspace(0., 2*np.pi, steps+1)]
            value = topo.parallel_transport(frames, gap_lower_estimates=[2.]*(steps+1))
            self.assertEqual(value['status'], 'computed_conditional')
            holonomy = decoded(value['holonomy'])[0, 0]
            errors.append(abs(holonomy-expected))
            changed = [v*np.exp(1j*rng.uniform(-np.pi, np.pi)) for v in frames]
            again = topo.parallel_transport(changed)
            self.assertAlmostEqual(abs(decoded(again['holonomy'])[0, 0]-holonomy), 0., places=12)
        self.assertLess(errors[1], errors[0]/3.9)
        self.assertLess(errors[2], errors[1]/3.9)

    def test_nonabelian_transport_keeps_endpoint_action_and_rejects_singular_links(self):
        v = np.eye(5, dtype=np.complex128)[:, :2]
        t = np.diag([1., 1j])
        rng = np.random.default_rng(95202)
        gauges = [np.linalg.qr(rng.normal(size=(2, 2))+1j*rng.normal(size=(2, 2)))[0] for _ in range(7)]
        frames = [v @ g for g in gauges]
        value = topo.parallel_transport(frames, endpoint_image=v @ t @ gauges[-1])
        np.testing.assert_allclose(decoded(value['holonomy']), gauges[0].conj().T @ t @ gauges[0], atol=1e-14)
        failed = topo.parallel_transport([v, np.eye(5, dtype=np.complex128)[:, 2:4]])
        self.assertEqual(failed['status'], 'unresolved_singular_link')
        self.assertIsNone(failed['holonomy'])

    def test_transport_progress_failure_does_not_change_scientific_bytes(self):
        from unittest.mock import patch
        frame = np.eye(4, dtype=np.float64)[:, :2]
        events = []
        expected = topo.parallel_transport([frame, frame], observer=events.append)
        self.assertEqual([e['phase'] for e in events], ['transport_link_start', 'transport_link_return']*2)
        self.assertEqual(events[-1]['completed'], events[-1]['total'])
        def unavailable(_):
            raise BrokenPipeError('No observer')
        self.assertEqual(expected, topo.parallel_transport([frame, frame], observer=unavailable))
        events.clear()
        with patch.object(topo.linalg, 'svd', side_effect=RuntimeError('Native failure')), self.assertRaises(RuntimeError):
            topo.parallel_transport([frame, frame], observer=events.append)
        self.assertEqual([e['phase'] for e in events], ['transport_link_start', 'transport_link_failure'])


if __name__ == '__main__':
    unittest.main()
