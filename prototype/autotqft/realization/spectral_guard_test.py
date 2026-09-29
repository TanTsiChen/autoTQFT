"""Full-spectrum adversaries for the independent complementary threshold check."""

import json
import unittest

import numpy as np
from scipy.sparse.linalg import aslinearoperator

from autotqft.realization import spectral_guard, spectral_window


class SpectralGuardTest(unittest.TestCase):
    def probe(self, energies, indices, *, seed=0, rotation=None, boundary=None, **options):
        e = np.asarray(energies, dtype=float)
        u = np.eye(len(e), dtype=complex) if rotation is None else rotation
        h = (u*e) @ u.conj().T
        operator = aslinearoperator(h)
        operator.norm_bound = float(np.max(np.abs(e)))
        result = spectral_guard.probe(operator, u[:, indices],
            boundary_energy=float(max(e[indices]) if boundary is None else boundary),
            boundary_residual=0., conversion=0., seed=[seed, spectral_window.PROBE_DOMAIN, 0],
            max_degree=options.pop("max_degree", 400), tolerance=1e-8,
            failure_probability=1e-12/32, **options)
        true_complement = min(e[i] for i in range(len(e)) if i not in indices)
        for row in result["history"]:
            self.assertLessEqual(row["lower_estimate"], true_complement + 1e-10*max(1, max(abs(e))))
        return result

    def test_rotated_known_spectra_with_and_without_hidden_ground_states(self):
        rng = np.random.default_rng(818)
        for seed in range(12):
            u = np.linalg.qr(rng.normal(size=(96, 96))+1j*rng.normal(size=(96, 96)))[0]
            e = np.r_[np.zeros(12), np.linspace(1, 4, 84)]
            for missing in (False, True):
                with self.subTest(seed=seed, missing=missing):
                    indices = list(range(1, 17)) if missing else list(range(16))
                    result = self.probe(e, indices, rotation=u, seed=seed)
                    self.assertEqual(result["status"], "additional_low_direction_observed" if missing
                                     else "checked_no_missing_state_observed")
                    self.assertFalse(result["floating_point_certified"])

    def test_hidden_member_of_boundary_multiplet_cannot_pass(self):
        # Retain seven of eight exact ground states. Every retained residual is
        # zero. The eighth direction must prevent positive window evidence.
        e = np.r_[np.zeros(8), np.linspace(1, 4, 88)]
        for seed in (1, 31, 409):
            result = self.probe(e, list(range(7)), seed=seed)
            self.assertEqual(result["status"], "complement_search_unresolved")

    def test_near_degeneracy_scale_and_energy_shift(self):
        for scale, shift in ((1e-9, 0.), (1., 0.), (1e9, 0.), (1., 1e12)):
            e = scale*np.r_[np.linspace(0, 1e-10, 8), np.linspace(1, 4, 88)] + shift
            with self.subTest(scale=scale, shift=shift):
                missing = self.probe(e, list(range(1, 17)), seed=701)
                self.assertNotEqual(missing["status"], "checked_no_missing_state_observed")
                valid = self.probe(e, list(range(16)), seed=702)
                if shift == 0:
                    self.assertEqual(valid["status"], "checked_no_missing_state_observed")

    def test_threshold_check_does_not_need_converged_exterior_eigenvectors(self):
        e = np.r_[np.linspace(0, .01, 16), np.ones(72), np.linspace(1.00001, 2, 8)]
        result = self.probe(e, list(range(16)), boundary=.005)
        self.assertEqual(result["status"], "checked_no_missing_state_observed")
        self.assertLessEqual(result["history"][-1]["degree"], 400)

    def test_retained_physical_probe_reuses_all_degrees_at_a_smaller_boundary(self):
        e = np.r_[np.linspace(0, .01, 8), np.ones(72), np.linspace(1.00001, 4, 16)]
        original = self.probe(e, list(range(8)), boundary=.02)
        self.assertEqual(original['status'], 'complement_search_unresolved')
        before = json.dumps(original, sort_keys=True)
        result = spectral_window.reassess_polynomial(original, boundary_energy=0., boundary_residual=0.)
        self.assertEqual(result['status'], 'checked_no_missing_state_observed')
        self.assertEqual(result['observations'], original['observations'])
        bounds = [r['lower_estimate']-r['uncertainty_margin'] for r in result['history']]
        first_positive = next(x for x in bounds if x > 0)
        self.assertGreater(max(bounds), first_positive)
        self.assertLessEqual(max(bounds), e[8])
        self.assertEqual(json.dumps(original, sort_keys=True), before)

    def test_resource_and_degree_refusals_remain_unresolved(self):
        e = np.r_[np.linspace(0, .01, 16), np.linspace(1, 4, 80)]
        for options in ({"workspace_available": False}, {"max_degree": 1}):
            result = self.probe(e, list(range(16)), **options)
            self.assertEqual(result["status"], "complement_search_unresolved")

    def test_failed_observation_does_not_change_numerical_result(self):
        e = np.r_[np.zeros(12), np.linspace(1, 4, 84)]
        def broken(event):
            raise RuntimeError("Unavailable observer")
        self.assertEqual(self.probe(e, list(range(16))),
                         self.probe(e, list(range(16)), observer=broken))

    def test_corrupted_or_rank_deficient_retained_frame_is_not_deflated(self):
        operator = aslinearoperator(np.diag(np.linspace(0, 4, 96)))
        operator.norm_bound = 4.
        vectors = np.eye(96, dtype=complex)[:, :8]
        vectors[:, 7] = vectors[:, 0]
        result = spectral_guard.probe(operator, vectors, boundary_energy=1., boundary_residual=0.,
            conversion=0., seed=[0, spectral_window.PROBE_DOMAIN, 0], max_degree=100,
            failure_probability=1e-12, tolerance=1e-8)
        self.assertEqual(result["status"], "complement_search_unresolved")
        self.assertEqual(result["observations"], [])

    def test_refused_workspace_and_failed_operator_never_supply_positive_evidence(self):
        class BrokenOperator:
            shape = (96, 96)
            dtype = np.dtype(np.float64)
            norm_bound = 4.
            def __matmul__(self, vectors):
                raise ValueError("Unavailable operator action")
        arguments = dict(boundary_energy=1., boundary_residual=0., conversion=0.,
            seed=[0, spectral_window.PROBE_DOMAIN, 0], max_degree=100,
            failure_probability=1e-12, tolerance=1e-8)
        for available, reason in ((False, "workspace_unavailable"), (True, "numerical_failure")):
            result = spectral_guard.probe(BrokenOperator(), np.eye(96)[:, :8],
                workspace_available=available, **arguments)
            self.assertEqual(result["status"], "complement_search_unresolved")
            self.assertEqual(result["termination"], reason)

    def test_overflowing_filter_arithmetic_retains_a_serializable_nonresult(self):
        class VeryLargeIdentity:
            shape = (16, 16)
            dtype = np.dtype(np.float64)
            norm_bound = 1.5e308
            def __matmul__(self, vectors):
                return 1.5e308*vectors
        with np.errstate(over="ignore", invalid="ignore"):
            result = spectral_guard.probe(VeryLargeIdentity(), np.eye(16)[:, :4],
                boundary_energy=1.5e308, boundary_residual=0., conversion=0.,
                seed=[0, spectral_window.PROBE_DOMAIN, 0], max_degree=100,
                failure_probability=1e-12, tolerance=1e-8)
        self.assertEqual(result["status"], "complement_search_unresolved")
        json.dumps(result, allow_nan=False)


if __name__ == "__main__":
    unittest.main()
