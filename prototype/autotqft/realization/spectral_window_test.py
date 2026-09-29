"""Gap and finite-size counterexamples with independently known spectra."""

import json
import unittest

import numpy as np

from autotqft.realization import spectral_window as window


class PolynomialReassessmentTest(unittest.TestCase):
    def evidence(self):
        parameters = dict(dimension=1_000_000, deflated_count=8, probe_count=8,
            max_degree=6000, operator_scale=4., boundary_energy=3., boundary_residual=0.,
            conversion=0., retained_lower=0., retained_upper=1., coupling_frobenius=0.,
            orthogonality_frobenius=0., tolerance=1e-8, failure_probability=1e-12,
            seed=[0, window.PROBE_DOMAIN, 0])
        observations = [dict(degree=d, log_max_polynomial_norm=8., rayleigh_upper=4.,
                             constraint_overlap=0.) for d in (16, 256, 6000)]
        return window.polynomial_evidence(parameters, observations, 'degree_allocation')

    def report(self, evidence):
        return window.gap_report({'energies': [0., 1.],
            'window': {'search_assessment': {'complement_search': evidence}},
            'quality': {'status': 'passed_returned_pair_checks', 'residuals': [0., 0.],
                        'orthonormality_frobenius_error': 0.},
            'costs': {'operator': {'conversion_operator_norm_error_estimate': 0.}}})

    def test_reassessment_keeps_stronger_middle_degree_and_its_roundoff(self):
        original = self.evidence()
        before = json.dumps(original, sort_keys=True)
        result = window.reassess_polynomial(original, boundary_energy=0., boundary_residual=0.)
        self.assertEqual(result['status'], 'checked_no_missing_state_observed')
        self.assertEqual(result['observations'], original['observations'])
        bounds = [r['lower_estimate']-r['uncertainty_margin'] for r in result['history']]
        self.assertGreater(bounds[1], max(bounds[0], bounds[2]))
        self.assertEqual(self.report(result)['complement_lower_estimate'], bounds[1])
        self.assertFalse(result['floating_point_certified'])
        self.assertEqual(result['lowest_index_coverage'], 'unresolved')
        self.assertEqual(json.dumps(original, sort_keys=True), before)
        # The native probe still stops at a decision; only scalar reassessment
        # may consume observations collected at a different threshold.
        with self.assertRaisesRegex(ValueError, 'terminal decision'):
            window.polynomial_evidence(result['parameters'], result['observations'], 'decision')

    def test_any_observed_low_direction_prevents_positive_reassessment(self):
        for contrary in (0, 2):
            original = self.evidence()
            original['observations'][contrary]['rayleigh_upper'] = -2.
            result = window.reassess_polynomial(original, boundary_energy=0., boundary_residual=0.)
            self.assertEqual(result['status'], 'additional_low_direction_observed')
            self.assertEqual(result['observations'], original['observations'])
            self.assertIsNone(self.report(result)['complement_lower_estimate'])

    def test_constraint_failure_cannot_tighten_the_exterior_gap(self):
        original = self.evidence()
        original['observations'][1]['constraint_overlap'] = 1e-4
        result = window.reassess_polynomial(original, boundary_energy=0., boundary_residual=0.)
        self.assertEqual(result['status'], 'checked_no_missing_state_observed')
        bounds = [r['lower_estimate']-r['uncertainty_margin'] for r in result['history']]
        self.assertGreater(bounds[1], max(bounds[0], bounds[2]))
        self.assertEqual(self.report(result)['complement_lower_estimate'], max(bounds[0], bounds[2]))

    def test_failed_probe_does_not_acquire_positive_evidence_from_its_history(self):
        for termination in ('numerical_failure', 'workspace_unavailable'):
            original = self.evidence()
            original['termination'] = termination
            self.assertIsNone(window.reassess_polynomial(original,
                boundary_energy=0., boundary_residual=0.))


class GapEvidenceTest(unittest.TestCase):
    def test_selected_gap_rows_keep_the_entire_frame_uncertainty(self):
        options = dict(conversion=1e-9, orthogonality=1e-8, indexed_count=6)
        energies, residuals = [0., 0., 1., 2., 3., 10.], [1e-12]*5+[.1]
        complete = window.gap_intervals(energies, residuals, **options)
        selected = window.gap_intervals(energies, residuals, qs=[3, 2], **options)
        self.assertEqual(selected, [complete[2], complete[1]])
        self.assertGreater(selected[0]['collective_residual_radius_estimate'], .19)
        for qs in ([], [1, 1], [0], [7], [True], '2'):
            with self.subTest(qs=qs), self.assertRaises(ValueError):
                window.gap_intervals(energies, residuals, qs=qs, **options)

    def test_shared_leakage_estimate_matches_a_rotated_two_level_state(self):
        for angle in (.001, .05, .3):
            # H=diag(0,2), v=(cos(a),sin(a)): residual=sin(2a),
            # distance from its Rayleigh value to the exterior=2*cos(a)^2.
            estimate = window.subspace_leakage_estimate([float(np.sin(2*angle))],
                conversion=0., orthogonality=0., gap=float(2*np.cos(angle)**2))
            self.assertAlmostEqual(estimate, np.tan(angle), places=14)
            self.assertGreaterEqual(estimate, np.sin(angle))
        for gap in (None, 0., -1., float('inf'), float('nan')):
            self.assertIsNone(window.subspace_leakage_estimate([1e-8], conversion=0., orthogonality=0., gap=gap))
        self.assertIsNone(window.subspace_leakage_estimate([1.], conversion=0., orthogonality=0., gap=5e-324))

    def test_reassessed_threshold_binds_the_end_of_an_exact_multiplet(self):
        energies = [0., 1., 1., 2., 3., 4.]
        records = [{"q": q, "passed": True, "exterior_energy_count": 2,
                    "exterior_spectrum_agrees": True} for q in [1, 3]]
        quality = {"status": "passed_returned_pair_checks", "residuals": [0.]*6,
                   "stability": {"observed_prefixes": [{"q": q, "evidence": {
                       "prefix_residual_separation_passed": True, "empirical_candidate": True}} for q in [1, 3]]}}
        options = dict(conversion=0., minimum_count=1, independent_starts=2, exterior_levels=2,
            expanded={"reference_count": 1, "prefixes": records[:1], "enlarged_prefixes": records[1:]},
            comparisons=[{"prefixes": records}], align_clusters=True, reassess_boundaries=True,
            complement={"method": window.POLYNOMIAL_METHOD, "status": "checked_no_missing_state_observed",
                        "boundary_energy": 1., "boundary_residual": 0.})
        result = window.assess(energies, quality, **options)
        self.assertEqual(result["checked_prefix_count"], 3)
        self.assertEqual(result["status"], "empirically_checked")
        # The shared energy and zero residual at q=2 cannot cut the multiplet.
        for changed in [dict(comparisons=[{"prefixes": records[:1]}]),
                        dict(expanded={"reference_count": 1, "prefixes": records[:1]})]:
            result = window.assess(energies, quality, **{**options, **changed})
            self.assertEqual(result["status"], "unresolved")

    def intervals(self, energies, *, residuals=None, **kwargs):
        return window.gap_intervals(list(energies), [0.]*len(energies) if residuals is None else residuals,
            conversion=kwargs.pop("conversion", 0.), orthogonality=kwargs.pop("orthogonality", 0.), **kwargs)

    def test_hidden_first_excitation_limits_the_gap_even_when_prefix_is_complete(self):
        # Exact spectrum: [0,0,0,.001,1,2,3,4]. The returned frame omits only
        # the first excitation. Its ground subspace and residuals are perfect.
        rows = self.intervals([0., 0., 0., 1., 2., 3.], complement_lower_estimate=.0009)
        self.assertGreater(rows[2]["returned_gap_interval_estimate"][0], .99)
        self.assertLessEqual(rows[2]["gap_interval_estimate"][0], .001)
        self.assertEqual(rows[2]["gap_lower_evidence"], "complement_limits_gap")
        self.assertIsNone(rows[-1]["gap_interval_estimate"])
        self.assertEqual([r["q"] for r in rows], list(range(1, 7)))

    def test_legacy_whole_window_stability_does_not_acquire_per_prefix_gap_support(self):
        summary = {'energies':[0., 0., 1.], 'window':{'status':'empirically_stable'},
            'quality':{'status':'passed_returned_pair_checks', 'residuals':[0., 0., 0.],
                'orthonormality_frobenius_error':0., 'stability':{'status':'passed',
                    'observed_prefixes':[{'q':1,'diagnostic_candidate':False},
                                         {'q':2,'diagnostic_candidate':True}]}},
            'costs':{'operator':{'conversion_operator_norm_error_estimate':0.}}}
        before = json.dumps(summary, sort_keys=True)
        report = window.gap_report(summary)
        self.assertEqual(json.dumps(summary, sort_keys=True), before)
        self.assertTrue(all(row['gap_status']=='subspace_unresolved' for row in report['prefixes']))
        self.assertTrue(all(row['gap_interval_estimate'] is None for row in report['prefixes']))
        self.assertIsNone(report['bulk_gap'])

    def test_counted_band_energies_do_not_qualify_all_interior_state_subspaces(self):
        summary = {'energies':[0., 0., 1e-7, 1e-7, 1.], 'window':{},
            'quality':{'status':'passed_returned_pair_checks', 'residuals':[1e-9]*4+[0.],
                'orthonormality_frobenius_error':0., 'interval_count_evidence':{
                    'frame_checks':[{'count':4,'status':'counted_subspace_numerically_checked'}],
                    'intervals':[{'count':4,'outside_lower_bound':{'rational':[3,4]}}]}},
            'costs':{'operator':{'conversion_operator_norm_error_estimate':0.}}}
        rows = window.gap_report(summary)['prefixes']
        self.assertTrue(rows[1]['spectral_prefix_supported'])
        self.assertGreater(rows[1]['gap_interval_estimate'][0], 0.)
        self.assertFalse(rows[1]['subspace_supported'])
        self.assertEqual(rows[1]['subspace_evidence'], 'unresolved')
        self.assertTrue(rows[3]['subspace_supported'])
        self.assertFalse(rows[4]['spectral_prefix_supported'])

    def test_absent_complement_cannot_manufacture_a_positive_gap(self):
        rows = self.intervals([0., .001, .002, 1., 2.])
        self.assertEqual(rows[2]["gap_interval_estimate"][0], 0.)
        self.assertEqual(rows[2]["gap_lower_evidence"], "no_exterior_coverage")
        covered = self.intervals([0., .001, .002, 1., 2.], complement_lower_estimate=3.)
        self.assertEqual(covered[2]["gap_lower_evidence"], "complement_covers_returned_exterior")
        self.assertEqual(covered[2]["gap_interval_estimate"], covered[2]["returned_gap_interval_estimate"])

    def test_counted_interval_retains_its_distinct_interior_and_exterior_scope(self):
        rows = self.intervals([0., .01, .02, 1., 2.], indexed_count=3, counted_exteriors={3: .8})
        self.assertEqual(rows[0]["gap_lower_evidence"], "inside_counted_subspace")
        self.assertEqual(rows[2]["gap_lower_evidence"], "counted_interval_exterior")
        self.assertAlmostEqual(rows[2]["gap_interval_estimate"][0], .78)
        self.assertEqual(rows[3]["gap_interval_estimate"][0], 0.)

    def test_collective_uncertainty_includes_inaccurate_internal_states(self):
        rows = self.intervals([0., .001, .002, .01, 1.], residuals=[.02, 0., 0., 0., 0.],
                              complement_lower_estimate=2.)
        self.assertEqual(rows[2]["gap_interval_estimate"][0], 0.)
        self.assertGreaterEqual(rows[2]["collective_residual_radius_estimate"], .04)

    def test_perturbed_frames_enclose_known_ordered_gaps_and_splittings(self):
        rng = np.random.default_rng(449)
        for complex_frame in (False, True):
            for seed in range(12):
                n, k = 24, 12
                exact = np.r_[np.zeros(4), np.linspace(.01, .02, 4), np.linspace(1, 4, n-8)]
                rotation = rng.normal(size=(n, n))
                if complex_frame:
                    rotation = rotation+1j*rng.normal(size=(n, n))
                u = np.linalg.qr(rotation)[0]
                h = (u*exact) @ u.conj().T
                v = u[:, :k]+1e-8*rng.normal(size=(n, k))
                energies = np.real(np.sum(v.conj()*(h @ v), axis=0)/np.sum(abs(v)**2, axis=0))
                order = np.argsort(energies)
                energies, v = energies[order], v[:, order]
                residuals = np.linalg.norm(h @ v-v*energies, axis=0)
                defect = float(np.linalg.norm(v.conj().T @ v-np.eye(k), "fro"))
                rows = self.intervals(energies.tolist(), residuals=residuals.tolist(), orthogonality=defect,
                                      complement_lower_estimate=float(exact[k]-.001))
                for q, row in enumerate(rows[:-1], 1):
                    lo, hi = row["gap_interval_estimate"]
                    self.assertLessEqual(lo, exact[q]-exact[q-1])
                    self.assertGreaterEqual(hi, exact[q]-exact[q-1])
                    lo, hi = row["splitting_interval_estimate"]
                    self.assertLessEqual(lo, exact[q-1]-exact[0])
                    self.assertGreaterEqual(hi, exact[q-1]-exact[0])

    def test_energy_units_and_large_scalar_origin_do_not_create_resolution(self):
        base = [0., .0001, .0002, 1., 2.]
        for scale in (1e-12, 1., 1e12):
            rows = self.intervals([scale*x for x in base], complement_lower_estimate=3*scale)
            self.assertAlmostEqual(rows[2]["gap_interval_estimate"][0]/scale, .9998)
        shifted = self.intervals([x+1e14 for x in base], complement_lower_estimate=1e14+3)
        self.assertEqual(shifted[0]["gap_interval_estimate"][0], 0.)

    def test_missing_excitations_cannot_create_a_finite_size_plateau(self):
        intervals = []
        for length in (2, 4, 8, 16):
            # Actual first excitation 1/L is absent; the returned gap looks
            # exactly constant. The complement evidence keeps this uncertain.
            row = self.intervals([0., 0., 0., 1., 2.], complement_lower_estimate=.5/length)[2]
            intervals.append(row["gap_interval_estimate"])
        for before, after in zip(intervals, intervals[1:]):
            self.assertEqual(window.interval_change(before, after)["status"], "unresolved_change")

    def test_size_changes_separate_splitting_gap_and_missing_evidence(self):
        rows = [self.intervals([0., 1/length**2, 2/length**2, 1+2/length**2, 2.],
                               complement_lower_estimate=3.)[2] for length in (4, 8)]
        self.assertEqual(window.interval_change(*[r["splitting_interval_estimate"] for r in rows])["status"],
                         "resolved_decrease")
        self.assertEqual(window.interval_change(*[r["gap_interval_estimate"] for r in rows])["status"],
                         "unresolved_change")
        self.assertEqual(window.interval_change(None, [0., 1.])["status"], "unavailable")

    def test_invalid_or_conflicting_evidence_cannot_be_a_positive_result(self):
        for options in ({"residuals": [-1., 0.]}, {"orthogonality": 1.},
                        {"conversion": float("nan")}, {"complement_lower_estimate": float("inf")},
                        {"indexed_count": 3}, {"indexed_count": 1, "counted_exteriors": {1: 10.}}):
            with self.subTest(options=options), self.assertRaises(ValueError):
                self.intervals([0., 1.], **options)
        json.dumps(self.intervals([0., 0., 1.]), allow_nan=False)


"""Independent spectral-prefix and conditional-size evidence controls."""

from copy import deepcopy
import math
import unittest
import numpy as np
from autotqft.realization import spectral_window, finite_size
from autotqft.realization.observables_test import two_spins

SCREEN_POLICY = {"multiplet_ratio_max": 0.1}


def spectral_summary(energies, error=0):
    return {"energies": energies, "dimension": len(energies),
            "quality": {"status": "passed_finite_matrix_checks", "ordered_energy_error_estimate": error,
                        "coverage": "complete_unreduced_finite_product_space"}}


def counted_summary(energies, q, exterior):
    """Retained scalar evidence for a complete band, with no empirical credit."""
    return {"method": "adaptive_matrix_free_block", "energies": energies,
            "window": {"status": "unresolved"},
            "quality": {"status": "passed_returned_pair_checks", "coverage": "unresolved",
                "ordered_energy_error_estimate": None, "residuals": [1e-9]*len(energies),
                "orthonormality_frobenius_error": 0., "interval_count_evidence": {
                    "frame_checks": [{"count": q, "status": "counted_subspace_numerically_checked"}],
                    "intervals": [{"count": q, "outside_lower_bound": {"rational": exterior}}]}},
            "costs": {"operator": {"conversion_operator_norm_error_estimate": 0.}}}



class PrefixAndSizeEvidenceTest(unittest.TestCase):
    def test_all_prefixes_error_margins_and_competing_multiplicities(self):
        result = spectral_window.screen(spectral_summary([0, 0, 0, .002, .02, 1]), SCREEN_POLICY)
        self.assertEqual([x["q"] for x in result["prefixes"]], list(range(1, 7)))
        self.assertIn(3, result["candidate_q"])
        self.assertNotIn(4, result["candidate_q"])
        self.assertIn(5, result["candidate_q"])
        self.assertEqual(result["prefixes"][-1]["reason"], "missing_exterior_level")
        result = spectral_window.screen(spectral_summary([0, 1e-9, 1, 2], 1e-12), SCREEN_POLICY)
        self.assertIn(1, result["candidate_q"])
        self.assertIn(2, result["candidate_q"])
        self.assertEqual(result["ground_cluster_at_diagnostic_resolution"], 1)
        self.assertIsNone(result["ground_state_degeneracy"])
        result = spectral_window.screen(spectral_summary([0, 1e-9, 1, 2], 1e-8), SCREEN_POLICY)
        self.assertNotIn(1, result["candidate_q"])


    def test_spectral_rejection_and_flat_spectrum(self):
        for energies, radius in (([0, -1], 0), ([0, float("nan")], 0), ([0, 1], -1)):
            with self.assertRaises(ValueError):
                spectral_window.screen(spectral_summary(energies, radius), SCREEN_POLICY)
        incomplete = spectral_summary([0, 1])
        incomplete["quality"]["coverage"] = "selected_states_only"
        with self.assertRaises(ValueError):
            spectral_window.screen(incomplete, SCREEN_POLICY)
        for limit in (True, 0, 1, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                spectral_window.screen(spectral_summary([0, 1]), {**SCREEN_POLICY, "multiplet_ratio_max": limit})
        self.assertEqual(spectral_window.screen(spectral_summary([0, 0, 0]), SCREEN_POLICY)["candidate_q"], [])


    def test_complete_gap_intervals_preserve_error_scope_without_state_precision_credit(self):
        summary = spectral_summary([0., .001, 1., 2.], error=1e-4)
        before = deepcopy(summary)
        screened = spectral_window.screen(summary, SCREEN_POLICY)
        gaps = [row["gap_assessment"] for row in screened["prefixes"]]
        self.assertEqual(summary, before)
        self.assertEqual([g["q"] for g in gaps], [1, 2, 3, 4])
        self.assertTrue(all(g["spectral_prefix_supported"] for g in gaps))
        self.assertTrue(all(not g["subspace_supported"] and not g["floating_point_certified"] for g in gaps))
        self.assertAlmostEqual(gaps[1]["gap_interval_estimate"][0], .9988)
        self.assertAlmostEqual(gaps[1]["gap_interval_estimate"][1], .9992)
        self.assertIsNone(gaps[-1]["gap_interval_estimate"])
        unresolved = spectral_window.screen(spectral_summary([0., 1e-9, 1.], error=1e-8), SCREEN_POLICY)
        self.assertEqual(unresolved["prefixes"][0]["gap_assessment"]["gap_lower_estimate"], 0.)
        shifted = spectral_window.screen(spectral_summary([2.**40, 2.**40+1.]), SCREEN_POLICY)
        self.assertGreater(shifted["prefixes"][0]["gap_assessment"]["subtraction_roundoff_allowance"], 0.)


    def test_complete_prefix_precision_preserves_unresolved_fine_directions(self):
        from autotqft.realization import dense_reference
        # A backward-accurate complete frame can have inaccurate individual
        # directions across a small gap. Its two-dimensional span is reliable.
        angle = 1e-4
        vectors = np.array([[np.cos(angle), -np.sin(angle), 0.],
                            [np.sin(angle), np.cos(angle), 0.], [0., 0., 1.]])
        energies = np.array([0., 1e-9, 1.])
        summary = spectral_summary(energies.tolist())
        summary['quality'] = dense_reference.validate_eigensystem(
            np.diag(energies), energies, vectors, tolerance=1e-9)
        summary['quality']['coefficient_conversion_frobenius_error_estimate'] = 0.
        before = deepcopy(summary)
        policy = {**SCREEN_POLICY, 'subspace_tolerance': 1e-7}
        result = spectral_window.screen(summary, policy)
        q1, q2, whole = [row['gap_assessment'] for row in result['prefixes']]
        self.assertFalse(q1['subspace_supported'])
        self.assertGreaterEqual(q1['subspace_leakage_estimate'], abs(vectors[1, 0]))
        self.assertTrue(q2['subspace_supported'])
        self.assertLess(q2['subspace_leakage_estimate'], 1e-7)
        self.assertTrue(whole['subspace_supported'])
        self.assertEqual(whole['subspace_leakage_estimate'], 0.)
        self.assertIsNone(whole['gap_interval_estimate'])
        self.assertNotIn(3, result['candidate_q'])
        self.assertEqual(summary, before)
        self.assertIsNone(result['ground_state_degeneracy'])
        # Allocation ratio never changes numerical precision evidence.
        other = spectral_window.screen(summary, {**policy, 'multiplet_ratio_max': .9})
        self.assertEqual([r['gap_assessment'] for r in result['prefixes']],
                         [r['gap_assessment'] for r in other['prefixes']])

    def test_complete_prefix_precision_requires_full_error_accounting(self):
        summary = spectral_summary([0., 0., 1.], error=1e-10)
        quality = summary['quality']
        quality.update(residuals=[0., 0., 0.], orthonormality_frobenius_error=1e-12,
                       coefficient_conversion_frobenius_error_estimate=1e-10)
        policy = {**SCREEN_POLICY, 'subspace_tolerance': 1e-7}
        result = spectral_window.screen(summary, policy)
        q1, q2, _ = [row['gap_assessment'] for row in result['prefixes']]
        self.assertFalse(q1['subspace_supported'])
        self.assertIsNone(q1['subspace_leakage_estimate'])
        self.assertTrue(q2['subspace_supported'])
        self.assertGreater(q2['subspace_leakage_estimate'], np.sqrt(2)*1e-10)
        for tolerance in (None, True, 0, -1., float('inf'), float('nan')):
            with self.subTest(tolerance=tolerance), self.assertRaises(ValueError):
                spectral_window.screen(summary, {**policy, 'subspace_tolerance': tolerance})
        for field, bad in [('residuals', [0.]), ('residuals', [0., -1., 0.]),
                           ('residuals', [0., True, 0.]), ('residuals', [0., float('nan'), 0.]),
                           ('orthonormality_frobenius_error', 1.),
                           ('coefficient_conversion_frobenius_error_estimate', None)]:
            changed = deepcopy(summary)
            changed['quality'][field] = bad
            with self.subTest(field=field, bad=bad), self.assertRaises(ValueError):
                spectral_window.screen(changed, policy)

    def test_dense_and_partial_gaps_share_a_declared_conditional_series(self):
        attempts, schedule = [], []
        for length in range(4, 10):
            energies = [0., 1.+1/length, 3.]
            summary = (spectral_summary(energies, error=1e-9) if length % 2 == 0 else
                       counted_summary(energies, 2, [2, 1]))
            attempts.append({"plan": str(length), "shape": [length], "status": "computed",
                "size_role": "spectrum", "screen": spectral_window.screen(summary, SCREEN_POLICY)})
            schedule.append({"instance": {"shape": [length]}, "size_role": "spectrum", "availability": "ready"})
        before = deepcopy(attempts)
        assumptions = {"coordinates": [{"shape": [l], "length": l} for l in range(4, 10)],
            "models": [{"id": "declared", "powers": [1], "remainder_amplitude": 0, "remainder_power": 2}]}
        result = finite_size.size_comparison(attempts, schedule, finite_size=assumptions)
        self.assertEqual(attempts, before)
        q1 = next(s for s in result["finite_size_assessment"]["series"] if s["q"] == 1)
        self.assertEqual(q1["status"], "positive_within_declared_checks")
        self.assertTrue(all(p["status"] == "usable_finite_estimate" for p in q1["points"]))
        self.assertIsNone(result["bulk_gap"])
        self.assertIsNone(result["finite_size_assessment"]["selected_q"])
        cut = finite_size.size_comparison(attempts, schedule, finite_size={**assumptions, "max_vertices": 0})
        self.assertTrue(all(s["status"] == "unresolved_model_range_or_coverage"
                            for s in cut["finite_size_assessment"]["series"]))
        self.assertTrue(any(f["status"] == "resource_limit" for s in cut["finite_size_assessment"]["series"] for f in s["fits"]))


    def test_counted_terminal_band_keeps_one_sided_gap_without_allocating_probes(self):
        summary = counted_summary([0., .001, .002], 3, [1, 2])
        original = deepcopy(summary)
        screen = spectral_window.screen(summary, SCREEN_POLICY, allow_empirical=True)
        terminal = screen["prefixes"][-1]
        gap = terminal["gap_assessment"]
        self.assertEqual(summary, original)
        self.assertNotIn(3, screen["candidate_q"])
        self.assertFalse(terminal["probe_allocation"])
        self.assertTrue(gap["subspace_supported"])
        self.assertEqual(gap["gap_status"], "lower_estimate_only")
        self.assertAlmostEqual(gap["gap_lower_estimate"], .498, places=7)
        self.assertIsNone(gap["gap_interval_estimate"])
        self.assertIsNone(terminal["exterior_gap"])
        self.assertIsNone(screen["ground_state_degeneracy"])
        attempts = [{"plan": "p0001", "shape": [2, 2], "status": "computed",
                     "size_role": "spectrum", "screen": screen}]
        schedule = [{"instance": {"shape": [2, 2]}, "size_role": "spectrum", "availability": "ready"}]
        series = finite_size.size_comparison(attempts, schedule)
        point = next(row for row in series["series"] if row["q"] == 3)["points"][0]
        self.assertFalse(point["candidate_at_this_size"])
        self.assertEqual(point["gap_assessment"], gap)
        self.assertIsNone(series["bulk_gap"])


    def test_counted_band_does_not_qualify_interior_vectors_or_returned_gap(self):
        summary = counted_summary([0., 0., 1e-7, 1e-7, 1.], 4, [3, 4])
        screen = spectral_window.screen(summary, SCREEN_POLICY, allow_empirical=True)
        interior = screen["prefixes"][1]
        self.assertTrue(interior["gap_assessment"]["spectral_prefix_supported"])
        self.assertGreater(interior["gap_assessment"]["gap_lower_estimate"], 0)
        self.assertFalse(interior["gap_assessment"]["subspace_supported"])
        self.assertFalse(interior["probe_allocation"])
        band = screen["prefixes"][3]
        self.assertGreater(band["exterior_gap"], .99)
        self.assertLess(band["gap_assessment"]["gap_lower_estimate"], .75)
        self.assertEqual(band["gap_assessment"]["gap_lower_evidence"], "counted_interval_exterior")
        summary["quality"]["interval_count_evidence"]["frame_conflict"] = True
        rejected = spectral_window.screen(summary, SCREEN_POLICY, allow_empirical=True)
        self.assertTrue(all(r["gap_assessment"]["gap_interval_estimate"] is None
                            for r in rejected["prefixes"]))
        self.assertFalse(any(r["probe_allocation"] for r in rejected["prefixes"]))


    def test_geometry_preserves_orientation_parity_and_unfulfilled_sizes(self):
        document = two_spins()
        document["lattice"]["vectors"] = [[3, 0], [1, 2]]
        shapes = [(2, 2), (2, 3), (4, 6), (3, 2), (2, 4), (3, 3), (4, 4)]
        computed = {(2, 3), (3, 2), (2, 4), (3, 3)}
        schedule = [{"instance": {"shape": list(s)},
                     "size_role": "smoke" if i == 0 else "spectrum",
                     "availability": "ready" if s in computed else "dimension_budget_exceeded"}
                    for i, s in enumerate(shapes)]
        geometry = finite_size.geometry_comparison(document, schedule, computed | {(2, 2)})
        families = {tuple(f["cell_shape_ratio"]): f for f in geometry["uniform_growth_families"]}
        self.assertEqual(families[(2, 3)]["requested_shapes"], [[2, 3], [4, 6]])
        self.assertEqual(families[(2, 3)]["computed_shapes"], [[2, 3]])
        self.assertEqual(families[(3, 2)]["computed_shapes"], [[3, 2]])
        self.assertEqual(families[(1, 1)]["computed_scales"], [3])
        self.assertEqual(families[(1, 1)]["computed_parities"], [[1, 1]])
        spans = geometry["points"][0]["cell_domain_axis_spans"]
        np.testing.assert_allclose(spans, [6, 3 * math.sqrt(5)])
        self.assertTrue(any(s["computed_shapes"] == [[2, 3], [2, 4]] and s["varying_axis"] == 1
                            for s in geometry["fixed_transverse_extent_families"]))
        self.assertEqual(geometry["hamiltonian_symmetry_assessment"], "not_performed")
        self.assertEqual(geometry["commensurability_assessment"], "not_performed")


    def test_series_retains_broad_prefixes_missing_windows_and_error_scope(self):
        a = spectral_window.screen(spectral_summary([0, .001, 1, 2], error=1e-6), SCREEN_POLICY)
        b = spectral_window.screen(spectral_summary([0, .8, 1, 2], error=1e-6), SCREEN_POLICY)
        partial = {"candidate_q": [1], "coverage": "unresolved", "prefix_basis": "returned_eigenpairs_only",
                   "prefixes": [{"q": 1, "splitting": 0, "exterior_gap": None,
                                 "residual_conversion_margin": 1e-8, "probe_allocation": False}]}
        attempts = [{"plan": "p000%d" % i, "shape": [i, i], "status": "computed",
                     "size_role": "spectrum", "screen": screen}
                    for i, screen in enumerate((a, b, partial), 1)]
        schedule = [{"instance": {"shape": [i, i]}, "size_role": "spectrum",
                     "availability": "ready" if i < 4 else "memory_unavailable"} for i in range(1, 5)]
        result = finite_size.size_comparison(attempts, schedule, two_spins())
        q2 = next(row for row in result["series"] if row["q"] == 2)
        self.assertEqual([p["candidate_at_this_size"] for p in q2["points"]], [True, False])
        self.assertAlmostEqual(q2["points"][0]["splitting_plus_error"], .001002)
        self.assertAlmostEqual(q2["points"][0]["exterior_gap_minus_error"], .998998)
        self.assertEqual([p["reason"] for p in q2["missing_points"]],
                         ["returned_window_does_not_reach_prefix", "spectrum_not_computed"])
        q1_last = next(row for row in result["series"] if row["q"] == 1)["points"][-1]
        self.assertEqual(q1_last["coverage"], "unresolved")
        self.assertNotIn("exterior_gap_minus_error", q1_last)
        self.assertEqual(result["geometry"]["uniform_growth_families"][0]["computed_parities"], [[1, 1], [0, 0]])
        self.assertIsNone(result["bulk_gap"])
        self.assertEqual(result["scaling_assessment"], "not_performed")



if __name__ == "__main__":
    unittest.main()
