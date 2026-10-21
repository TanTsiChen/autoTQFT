"""Physical counterexamples distilled from incomplete low-space trajectories.

Full small ED is an independent reference. These controls exercise ordinary
retained ED/native-MPS observations; they add no phase or coverage classifier.
"""

from pathlib import Path
import tempfile
import unittest

import numpy as np
from scipy.linalg import eigh
from tenpy.networks.mpo import MPOEnvironment

from autotqft.lattice import interpret
from autotqft.lattice.physical_conditions import resolve_charges
from autotqft.numerical import hamiltonian, mps, mps_moments, vectors
from autotqft.numerical.hamiltonian_test import chain, native_matrix
from autotqft.numerical.mps_mes import combine
from autotqft.numerical.mps_moments_test import native_ray


class LowSpaceQuality(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        length = 6
        document = chain('spin_half', length)
        document['instance']['periodic'] = [True]
        document['terms'] = [
            {'id': name, 'domain': 'bonds', 'coefficient': 1,
             'operators': [['q', name, 'a'], ['q', name, 'b']]}
            for name in ('x', 'y', 'z')]
        physical = interpret(document)
        cls.hamiltonian = hamiltonian.Hamiltonian(physical)
        cls.basis = cls.hamiltonian.basis
        scope = resolve_charges(physical, {
            'charges': [{'sum': {'q': 'z'}, 'value': 0}]})
        cls.action, cls.rows = cls.hamiltonian.sector(**scope)
        cls.model, cls.terms = hamiltonian.mpo(
            physical, charges=scope['charges'], moduli=scope['moduli'],
            return_terms=True)
        cls.target = scope['target']
        # Independent spin matrices: no numerical compiler or native MPO is
        # used to build the full reference or total-spin operator.
        local = [np.array([[0, 1], [1, 0]], complex)/2,
                 np.array([[0, -1j], [1j, 0]], complex)/2,
                 np.diag([.5, -.5])]
        spins = []
        for factor in local:
            operators = []
            for site in range(length):
                operator = np.array([[1.]])
                for j in range(length):
                    operator = np.kron(operator, factor if site == j else np.eye(2))
                operators.append(operator)
            spins.append(operators)
        cls.full = sum(ops[i] @ ops[(i+1) % length]
                       for ops in spins for i in range(length))
        cls.spin_squared = sum(sum(ops) @ sum(ops) for ops in spins)
        block = cls.full[np.ix_(cls.rows, cls.rows)]
        total_spin = cls.spin_squared[np.ix_(cls.rows, cls.rows)]
        # This commutes with H and resolves different-spin exact degeneracies.
        _, columns = eigh(block + .013*total_spin)
        energies = np.einsum('ij,ij->j', columns.conj(), block @ columns).real
        order = np.argsort(energies)
        cls.energies, cls.columns = energies[order], columns[:, order]
        cls.s2 = np.einsum('ij,ij->j', cls.columns.conj(),
                          total_spin @ cls.columns).real
        np.testing.assert_allclose(cls.action @ np.eye(len(block)), block, atol=1e-13, rtol=0)
        np.testing.assert_allclose(native_matrix(cls.model), cls.full, atol=1e-13, rtol=0)
        np.testing.assert_allclose(block @ cls.columns,
                                   cls.columns*cls.energies, atol=1e-12, rtol=0)

    def retained(self, columns, root):
        """Exercise independent ED and native-MPS archives, not a job ledger."""
        columns = np.asarray(columns, np.complex128)
        vectors.save(root/'rays.npz', columns, self.basis, indices=self.rows)
        read, basis, rows = vectors.load(root/'rays.npz')
        np.testing.assert_array_equal(read, columns)
        np.testing.assert_array_equal(rows, self.rows)
        self.assertEqual(basis, self.basis)
        states = []
        for index, column in enumerate(columns.T):
            ray = np.zeros(len(self.full), np.complex128)
            ray[self.rows] = column
            native = native_ray(ray, self.model.H_MPO.sites, self.target)
            path = root/f'ray-{index}.h5'
            mps.save(path, native, self.basis)
            loaded, coordinates = mps.load(path)
            self.assertEqual(coordinates, self.basis)
            states.append(loaded)
        return states

    def matrices(self, states):
        gram = mps.overlap(states, self.basis, states, self.basis)
        energy = np.array([
            [np.conj(a.norm)*b.norm*
             MPOEnvironment(a, self.model.H_MPO, b).full_contraction(0)
             for b in states] for a in states])
        return gram, energy

    def test_exact_independent_singlets_do_not_cover_lower_triplets(self):
        selected = np.flatnonzero(abs(self.s2) < 1e-10)[:2]
        columns = self.columns[:, selected]
        with tempfile.TemporaryDirectory() as temporary:
            states = self.retained(columns, Path(temporary))
            gram, compressed = self.matrices(states)
            ritz = eigh(compressed, gram, eigvals_only=True)
            variances = [mps_moments.variance(state, self.model.H_MPO, self.terms)
                         ['variance'] for state in states]
        np.testing.assert_allclose(gram, np.eye(2), atol=1e-12, rtol=0)
        np.testing.assert_allclose(ritz, self.energies[selected], atol=1e-12, rtol=0)
        np.testing.assert_allclose(variances, 0, atol=1e-12, rtol=0)
        # Both are accurate, distinct rays in the imposed Sz=0 space. The
        # extra singlet selection is computational coverage, not input scope.
        missing = np.flatnonzero((self.energies > ritz[0]+1e-10)
                                 & (self.energies < ritz[1]-1e-10))
        self.assertGreater(len(missing), 0)
        self.assertTrue(np.any(abs(self.s2[missing]-2) < 1e-10))
        self.assertGreater(ritz[1]-ritz[0], self.energies[1]-self.energies[0]+.1)

    def test_projected_ritz_residual_does_not_hide_physical_leakage(self):
        theta = .2
        columns = np.column_stack((self.columns[:, 0],
            np.cos(theta)*self.columns[:, 1]+np.sin(theta)*self.columns[:, -1]))
        with tempfile.TemporaryDirectory() as temporary:
            states = self.retained(columns, Path(temporary))
            gram, compressed = self.matrices(states)
            ritz, coefficients = eigh(compressed, gram)
            state = combine(states, coefficients[:, 1], cutoff=0.)
            measured = mps_moments.variance(state, self.model.H_MPO, self.terms)
            native_variance = self.model.H_MPO.variance(state)
        ray = columns @ coefficients[:, 1]
        full_ray = np.zeros(len(self.full), complex); full_ray[self.rows] = ray
        full_residual = self.full @ full_ray-ritz[1]*full_ray
        projected = compressed @ coefficients[:, 1]-ritz[1]*gram @ coefficients[:, 1]
        self.assertLess(np.linalg.norm(projected), 1e-12)
        self.assertGreater(np.linalg.norm(full_residual), .1)
        expected = np.vdot(full_residual, full_residual).real
        self.assertLess(abs(measured['variance']-expected), 1e-11)
        self.assertLess(abs(native_variance-expected), 1e-11)

    def test_full_ritz_residuals_from_original_nonorthogonal_rays(self):
        # This mirrors the retained-span consumer: an internally exact Ritz
        # solve cannot measure leakage outside its supplied approximate span.
        columns = np.column_stack((self.columns[:, 0]+.09j*self.columns[:, -1],
            .2*self.columns[:, 0]+self.columns[:, 1]+.12*self.columns[:, -2]))
        columns *= np.array([1.3, .7j])
        block = self.full[np.ix_(self.rows, self.rows)]
        with tempfile.TemporaryDirectory() as temporary:
            states = self.retained(columns, Path(temporary))
            gram, compressed = self.matrices(states)
            ritz, coefficients = eigh(compressed, gram)
            shift = float(ritz[0])
            moments = np.array([[mps_moments.second_moment(
                a, self.model.H_MPO, b, self.terms, shift=shift)['second_moment']
                for b in states] for a in states])
        centered = compressed-shift*gram
        for energy, c in zip(ritz, coefficients.T):
            delta = energy-shift
            residual2 = np.vdot(c, (moments-2*delta*centered+delta**2*gram) @ c)
            ray = columns @ c
            residual = block @ ray-energy*ray
            self.assertLess(np.linalg.norm(compressed @ c-energy*gram @ c), 1e-12)
            self.assertGreater(residual2.real, .01)
            self.assertLess(abs(residual2-np.vdot(residual, residual)), 2e-11)

    def test_cross_moments_resolve_small_and_conditioned_residuals(self):
        # Exact eigenstates, small physical leakage, and an overlapping frame
        # check cancellation against full ED. This is not a qualification of
        # arbitrarily ill-conditioned coefficient combinations.
        block = self.full[np.ix_(self.rows, self.rows)]
        for contamination, separation in ((0., 1.), (1e-4, 1.), (.1, .05)):
            with self.subTest(contamination=contamination, separation=separation):
                a = self.columns[:, 0]+contamination*self.columns[:, -1]
                b = self.columns[:, 1]+contamination*self.columns[:, -2]
                columns = np.column_stack((a, a+separation*b))
                with tempfile.TemporaryDirectory() as temporary:
                    states = self.retained(columns, Path(temporary))
                    gram, compressed = self.matrices(states)
                    ritz, coefficients = eigh(compressed, gram)
                    shift = float(ritz[0])
                    moments = np.array([[mps_moments.second_moment(
                        a, self.model.H_MPO, b, self.terms, shift=shift)['second_moment']
                        for b in states] for a in states])
                for energy, c in zip(ritz, coefficients.T):
                    delta = energy-shift
                    measured = np.vdot(c, (moments-2*delta*(compressed-shift*gram)
                                          +delta**2*gram) @ c)
                    ray = columns @ c
                    residual = block @ ray-energy*ray
                    expected = np.vdot(residual, residual)
                    self.assertLess(abs(measured-expected), 2e-11)
                    if contamination:
                        self.assertGreater(expected.real, 1e-8)

    def test_nearly_repeated_low_energy_ray_can_add_only_a_high_direction(self):
        theta = .02
        columns = np.column_stack((self.columns[:, 0], self.columns[:, 1],
            np.cos(theta)*self.columns[:, 0]+np.sin(theta)*self.columns[:, -1]))
        with tempfile.TemporaryDirectory() as temporary:
            states = self.retained(columns, Path(temporary))
            gram, compressed = self.matrices(states)
            ritz = eigh(compressed, gram, eigvals_only=True)
        exact_gram = columns.conj().T @ columns
        exact_h = columns.conj().T @ self.full[np.ix_(self.rows, self.rows)] @ columns
        np.testing.assert_allclose(gram, exact_gram, atol=1e-12, rtol=0)
        np.testing.assert_allclose(compressed, exact_h, atol=1e-12, rtol=0)
        np.testing.assert_allclose(ritz, self.energies[[0, 1, -1]], atol=2e-10, rtol=0)
        self.assertGreater(np.linalg.eigvalsh(gram)[0], 1e-4)
        # Small per-ray energy change and full rank do not make the new
        # normalized direction another low eigenstate.
        self.assertLess(abs(compressed[2, 2]-compressed[0, 0]), .002)
        self.assertGreater(ritz[2]-ritz[1], 2)


if __name__ == '__main__':
    unittest.main()
