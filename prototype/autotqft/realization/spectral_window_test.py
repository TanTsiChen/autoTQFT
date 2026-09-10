"""Gap and finite-size counterexamples with independently known spectra."""

import json
import unittest

import numpy as np

from autotqft.realization import spectral_window as window


class GapEvidenceTest(unittest.TestCase):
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


if __name__ == "__main__":
    unittest.main()
