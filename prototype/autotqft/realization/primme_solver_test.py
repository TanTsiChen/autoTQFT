"""Claim-scoped raw PRIMME controls, outside the public ED solver interface."""

from importlib.util import find_spec
import unittest
from unittest.mock import patch

import numpy as np
from scipy.sparse.linalg import LinearOperator

from autotqft.realization import low_energy, primme_solver


@unittest.skipUnless(find_spec("primme"), "Optional requirements-primme.txt is not installed")
class NativePRIMMETest(unittest.TestCase):

    def test_degenerate_real_and_complex_native_work_remains_double(self):
        for complex_ in (False, True):
            with self.subTest(complex=complex_):
                rng = np.random.default_rng(1400)
                basis = rng.normal(size=(128, 128))
                initial = rng.normal(size=(128, 12))
                if complex_:
                    basis = basis + 1j*rng.normal(size=basis.shape)
                    initial = initial + 1j*rng.normal(size=initial.shape)
                basis = np.linalg.qr(basis)[0]
                initial = np.linalg.qr(initial)[0]
                values = np.r_[np.zeros(8), np.linspace(1, 4, 120)]
                matrix = (basis*values) @ basis.conj().T
                calls = []
                native = primme_solver.runtime().eigsh

                def observed(*args, **kwargs):
                    calls.append((kwargs["k"], kwargs["v0"].shape, kwargs["ncv"]))
                    return native(*args, **kwargs)

                with patch.object(primme_solver.runtime(), "eigsh", side_effect=observed):
                    energies, states, stats = primme_solver.solve(matrix, initial, 12,
                        basis_limit=72, max_matvecs=6000, absolute_tolerance=5e-10)
                self.assertEqual(calls, [(12, (128, 12), 72)])
                self.assertEqual(stats["native_driver"], "zprimme" if complex_ else "dprimme")
                self.assertEqual(stats["internal_precision_observed"], [3])
                self.assertEqual(states.dtype, np.complex128 if complex_ else np.float64)
                low_energy.validate_pairs(matrix, energies, states, tolerance=1e-8)
                np.testing.assert_allclose(energies, values[:12], atol=1e-10, rtol=0)
                span = states[:, :8]
                self.assertLess(np.linalg.norm(span-basis[:, :8] @ (basis[:, :8].conj().T @ span)), 1e-8)

    def test_actual_budget_return_is_partial_and_can_continue(self):
        matrix = np.diag(np.arange(128, dtype=np.float64))
        initial = np.random.default_rng(1400).normal(size=(128, 8))
        initial[:, 0] = np.eye(128)[:, 0]
        initial = np.linalg.qr(initial)[0]
        energies, states, stats = primme_solver.solve(matrix, initial, 8,
            basis_limit=48, max_matvecs=24, absolute_tolerance=5e-10)
        self.assertGreater(len(energies), 0)
        self.assertLess(len(energies), 8)
        self.assertEqual(stats["completion"], "partial_count")
        low_energy.validate_pairs(matrix, energies, states, tolerance=1e-8)
        energies, states, stats = primme_solver.solve(matrix, states, 8,
            basis_limit=48, max_matvecs=6000, absolute_tolerance=5e-10)
        self.assertEqual(len(energies), 8)
        low_energy.validate_pairs(matrix, energies, states, tolerance=1e-8)
        np.testing.assert_allclose(energies, np.arange(8), atol=1e-10, rtol=0)

    def test_native_callback_cannot_silently_widen_single_or_complexify_real_work(self):
        for bad_dtype in (np.float32, np.complex128):
            with self.subTest(dtype=bad_dtype):
                operator = LinearOperator((64, 64), dtype=np.float64,
                    matvec=lambda x: x.astype(bad_dtype), matmat=lambda x: x.astype(bad_dtype))
                with self.assertRaisesRegex(ValueError, "PRIMME native solve failed"):
                    primme_solver.solve(operator, np.eye(64, 4), 4,
                        basis_limit=24, max_matvecs=100, absolute_tolerance=1e-10)
        with self.assertRaisesRegex(ValueError, "Hamiltonian's real/complex"):
            primme_solver.solve(np.eye(64), np.eye(64, 4, dtype=np.complex128), 4,
                basis_limit=24, max_matvecs=100, absolute_tolerance=1e-10)

    def test_observer_failure_does_not_change_scientific_output(self):
        matrix = np.diag(np.arange(128, dtype=np.float64))
        initial = np.linalg.qr(np.random.default_rng(1400).normal(size=(128, 6)))[0]
        seen = []

        def broken(event):
            seen.append(event)
            raise OSError("synthetic observer failure")

        options = dict(basis_limit=48, max_matvecs=6000, absolute_tolerance=5e-10)
        a, av, _ = primme_solver.solve(matrix, initial, 6, **options)
        b, bv, _ = primme_solver.solve(matrix, initial, 6, **options, observer=broken)
        self.assertTrue(seen)
        self.assertTrue(all(event['candidate_residual_norm'] >= 0. and
                            np.isfinite(event['candidate_energy']) and
                            event['absolute_residual_target'] == 5e-10 for event in seen))
        np.testing.assert_array_equal(a, b)
        np.testing.assert_array_equal(av, bv)





if __name__ == "__main__":
    unittest.main()
