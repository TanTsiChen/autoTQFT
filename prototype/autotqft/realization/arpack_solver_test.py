"""Claim-scoped raw ARPACK controls; public default/robust tests live separately."""

import unittest
from unittest.mock import patch

import numpy as np
from scipy.sparse.linalg import ArpackNoConvergence, aslinearoperator

from autotqft.realization import arpack_solver as native, ed_qualification as eq

class NativeARPACKTest(unittest.TestCase):
    def test_native_double_reproducibility_survives_observation_failure(self):
        rng = np.random.default_rng(7001)
        rotation = np.linalg.qr(rng.normal(size=(128, 128)))[0]
        values = np.r_[np.zeros(11), np.linspace(1., 5., 117)]
        h = (rotation*values)@rotation.T
        h = (h+h.T)/2
        initial = np.linalg.qr(rng.normal(size=(128, 1)))[0]
        args = dict(basis_limit=96, max_iterations=160, seed=144000)
        first = native.solve(aslinearoperator(h), initial, 16, **args)
        events = []
        def failed(event):
            events.append(event)
            raise OSError('Unavailable diagnostic sink')
        second = native.solve(aslinearoperator(h), initial, 16, **args, observer=failed)
        for a, b in zip(first[:2], second[:2]):
            self.assertEqual(a.dtype, np.float64)
            np.testing.assert_array_equal(a, b)
        e, v = first[:2]
        self.assertGreater(len(events), 0)
        self.assertEqual(second[2]['observation_failures'], len(events))
        # Native output is a candidate; verify the entire requested frame.
        order = np.argsort(e)
        checked = eq.assess_eigenpairs(e[order], v[:, order], values, rotation,
            requested_count=16, energy_tolerance=1e-10, subspace_tolerance=1e-7, cluster_tolerance=1e-10)
        self.assertEqual(checked['status'], 'passed', checked)

    def test_native_partial_return_keeps_actual_count_and_original_vectors(self):
        h = aslinearoperator(np.diag(np.arange(64, dtype=np.float64)))
        e, v = np.array([0.]), np.eye(64, dtype=np.float64)[:, :1]
        with patch.object(native, 'eigsh', side_effect=ArpackNoConvergence('partial', e, v)):
            found, states, report = native.solve(h, v, 4, basis_limit=32, max_iterations=1, seed=0)
        np.testing.assert_array_equal(found, e)
        np.testing.assert_array_equal(states, v)
        self.assertEqual(report['status'], 'native_partial_return')
        self.assertEqual(report['returned_count'], 1)

    def test_complex_and_reduced_precision_inputs_cannot_call_native_solver(self):
        for dtype in (np.complex128, np.float32, np.complex64):
            with self.subTest(dtype=dtype), patch.object(native, 'eigsh', side_effect=AssertionError('No invalid native call')):
                with self.assertRaises(ValueError):
                    native.solve(aslinearoperator(np.eye(64, dtype=dtype)), np.ones((64, 1), dtype=dtype),
                        4, basis_limit=32, max_iterations=10, seed=0)


if __name__ == '__main__':
    unittest.main()
