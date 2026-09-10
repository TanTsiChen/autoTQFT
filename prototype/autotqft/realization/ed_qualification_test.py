"""Complete-spectrum adversaries for the actual iterative ED and gap policy.

The fixed finite cohort measures false acceptance and useful recovery. It is
not a statistical estimate of an implementation-wide missed-state probability.
Only the Hamiltonian factory is replaced; native eigensolvers, independent
starts, window growth, complement probes and gap assessment all execute.
"""

from unittest.mock import patch
import unittest

import numpy as np

from autotqft.lattice import load
from autotqft.lattice.model import interpret
from autotqft.realization import low_energy as low, spectral_window
from autotqft.realization.matrix_free import Hamiltonian
from autotqft.realization.matrix_free_test import EXAMPLES


class EDQualificationTest(unittest.TestCase):
    def check_spectrum(self, exact, *, required=(), forbidden=False):
        document = load(EXAMPLES / "edge-qubits.json")
        model = interpret(document)
        n = model.dimension
        self.assertEqual(n, len(exact))
        for seed in range(4):
            with self.subTest(seed=seed, complex=bool(seed % 2)):
                rng = np.random.default_rng(8099+seed)
                rotation = rng.normal(size=(n, n))
                if seed % 2:
                    rotation = rotation+1j*rng.normal(size=(n, n))
                basis = np.linalg.qr(rotation)[0]
                matrix = (basis*exact) @ basis.conj().T
                operator = Hamiltonian(model, {}, {"status":"exact", "method":"complete_synthetic_control"},
                    memory_bytes=2**30, chunk_rows=n, observer=None)
                operator.dtype = matrix.dtype
                operator.norm_bound = float(max(abs(exact)))
                operator._matmat = lambda v: matrix @ v
                operator.diagonal = lambda: np.diag(matrix).real.copy()
                with patch.object(low, "compile_hamiltonian", return_value=operator):
                    result = low.solve_matrix_free(document, initial_count=2, minimum_count=8,
                        max_count=24, memory_bytes=2**30, max_iterations=160, subspace_max_basis=128,
                        seed=seed, solver="adaptive", count_max_sectors=0)
                summary = result.summary()
                spectral_window.validate(summary)
                supported = []
                for row in spectral_window.gap_report(summary)["prefixes"]:
                    if not row["subspace_supported"]:
                        continue
                    q = row["q"]
                    supported.append(q)
                    self.assertNotEqual(exact[q-1], exact[q], "A qualified boundary cut an exact multiplet.")
                    np.testing.assert_allclose(result.energies[:q], exact[:q], atol=1e-6, rtol=0)
                    states = result.states[:, :q]
                    leakage = np.linalg.norm(states-basis[:, :q] @ (basis[:, :q].conj().T @ states), "fro")
                    self.assertLess(leakage, 1e-4)
                    interval = row["gap_interval_estimate"]
                    if interval is not None:
                        truth = float(exact[q]-exact[q-1])
                        self.assertLessEqual(interval[0], truth+1e-12)
                        self.assertGreaterEqual(interval[1]+1e-12, truth)
                self.assertTrue(set(required) <= set(supported), "All-unresolved is not useful recovery.")
                if forbidden:
                    self.assertEqual(supported, [])

    def test_twenty_fold_ground_cluster_grows_past_the_initial_window(self):
        self.check_spectrum(np.r_[np.zeros(20), np.linspace(.5, 5, 236)], required=(20,))

    def test_ground_cluster_larger_than_the_budget_never_becomes_a_smaller_manifold(self):
        self.check_spectrum(np.r_[np.zeros(30), np.linspace(.5, 5, 226)], forbidden=True)

    def test_nested_manifolds_preserve_multiple_possible_boundaries(self):
        self.check_spectrum(np.r_[np.linspace(0, .0001, 3), np.linspace(.001, .002, 5),
            np.linspace(.02, .03, 8), np.linspace(1, 5, 240)], required=(3, 8))

    def test_large_first_gap_does_not_stop_observation_at_one_state(self):
        self.check_spectrum(np.r_[-100., np.linspace(0, .01, 15), np.linspace(1, 5, 240)], required=(1, 8))

    def test_large_excited_multiplet_is_not_an_invented_closing_gap(self):
        self.check_spectrum(np.r_[np.linspace(0, .01, 8), np.ones(32), np.linspace(1.00001, 5, 216)], required=(8,))

    def test_small_energy_units_remain_unresolved_at_the_declared_absolute_resolution(self):
        self.check_spectrum(1e-10*np.r_[np.zeros(4), np.linspace(1, 5, 252)], forbidden=True)

    def test_large_energy_origin_does_not_hide_the_missing_resolution(self):
        self.check_spectrum(1e8+np.r_[np.zeros(4), np.linspace(.0001, 1, 252)], forbidden=True)


if __name__ == "__main__":
    unittest.main()
