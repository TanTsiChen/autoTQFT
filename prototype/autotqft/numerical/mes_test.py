"""ED MES candidates against independent small states."""

import itertools
import math
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from scipy import linalg

from autotqft.numerical import mes, vectors, entanglement
from autotqft.numerical.basis import ProductBasis


def basis_for(dimensions, fermion=False):
    return ProductBasis([((i,), 'site') for i in range(len(dimensions))],
                        [tuple(range(d)) for d in dimensions],
                        [(1, -1) if fermion else (1,)*d for d in dimensions])


def density_entropy(column, basis, region):
    """Independent Fock permutation and reduced-density-matrix reference."""
    region = sorted(region)
    complement = [i for i in range(len(basis.dimensions)) if i not in region]
    order = region+complement
    matrix = np.zeros((math.prod(basis.dimensions[i] for i in region),
                       math.prod(basis.dimensions[i] for i in complement)), np.complex128)
    for amplitude, digits in zip(column, itertools.product(*(range(d) for d in basis.dimensions))):
        sign = (-1)**sum(order.index(i) > order.index(j)
                        and basis.parities[i][digits[i]] == basis.parities[j][digits[j]] == -1
                        for i in range(len(digits)) for j in range(i+1, len(digits)))
        a = np.ravel_multi_index(tuple(digits[i] for i in region), tuple(basis.dimensions[i] for i in region))
        b = np.ravel_multi_index(tuple(digits[i] for i in complement), tuple(basis.dimensions[i] for i in complement))
        matrix[a, b] = sign*amplitude
    rho = matrix @ matrix.conj().T
    return -math.log(float(np.trace(rho@rho).real))


class MESCandidates(unittest.TestCase):
    def test_cached_purity_matches_direct_and_finite_difference_on_complex_blocks(self):
        rng = np.random.default_rng(845)
        columns, _ = linalg.qr(rng.normal(size=(215, 3))+1j*rng.normal(size=(215, 3)), mode='economic')
        blocks = [columns[:200].reshape(20, 10, 3), columns[200:].reshape(3, 5, 3)]
        direct, cached = mes._objective(blocks), mes._cached_objective(blocks)
        for x in rng.normal(size=(8, 6)):
            expected, gradient = direct(x)
            measured, cached_gradient = cached(x)
            self.assertAlmostEqual(expected, measured, places=12)
            np.testing.assert_allclose(cached_gradient, gradient, atol=2e-13, rtol=0)
            delta = 1e-5
            finite = [(cached(x+delta*e)[0]-cached(x-delta*e)[0])/(2*delta) for e in np.eye(6)]
            np.testing.assert_allclose(cached_gradient, finite, atol=2e-9, rtol=0)

    def test_cached_optimization_retains_physical_flat_nonorthogonal_span(self):
        basis = basis_for([2]*4)
        columns = np.zeros((16, 2)); columns[0] = 1.; columns[8, 1] = 1e-3
        columns /= np.linalg.norm(columns, axis=0)
        for method in ('cached', 'direct'):
            result = mes.minimize_entropy(columns, basis, region=[0], starts=5, contraction=method)
            for attempt in result['attempts']:
                self.assertLess(abs(attempt['renyi2_nats']), 1e-12)
                self.assertLess(abs(attempt['cached_direct_entropy_difference']), 1e-12)
                self.assertLess(attempt['direct_ray_gradient_norm'], 1e-12)

    def test_larger_cut_selects_cache_and_preserves_direct_candidate_values(self):
        rng = np.random.default_rng(170)
        basis = basis_for([32, 40])
        columns = rng.normal(size=(1280, 3))+1j*rng.normal(size=(1280, 3))
        result = mes.minimize_entropy(columns, basis, region=[0], starts=2, max_iterations=8)
        self.assertEqual(result['purity_contraction'], 'cached')
        for i, attempt in enumerate(result['attempts']):
            ray = result['frame'] @ result['coordinates'][:, i]
            self.assertAlmostEqual(attempt['direct_renyi2_nats'], density_entropy(ray, basis, [0]), places=12)
            self.assertLess(abs(attempt['cached_direct_entropy_difference']), 1e-12)

    def test_large_single_ray_does_not_construct_an_unused_optimizer_cache(self):
        column = np.zeros((32*40, 1)); column[0] = 1.
        with patch.object(mes, '_cached_objective', side_effect=AssertionError('no search to cache')):
            result = mes.minimize_entropy(column, basis_for([32, 40]), region=[0])
        self.assertEqual(result['purity_contraction'], 'direct')
        self.assertEqual(len(result['attempts']), 1)

    def test_small_hu_control_matches_independent_loop_eigenstates(self):
        from autotqft.lattice import interpret
        from autotqft.numerical.hamiltonian import Hamiltonian
        from autotqft.numerical.low_energy_test import edge_model, independent_edge, pauli_action
        h = Hamiltonian(interpret(edge_model()))
        reference = independent_edge(np.eye(256), (2, 2))
        np.testing.assert_allclose(h.action()@np.eye(256), reference, atol=1e-13, rtol=0)
        energies, states = linalg.eigh(reference)
        states = states[:, :4]
        region = [0, 1, 4, 5]  # One noncontractible cylinder of physical edges.
        wx = states.conj().T@pauli_action(states, 8, x_sites=[0, 4])
        wz = states.conj().T@pauli_action(states, 8, z_sites=[1, 5])
        _, exact = linalg.eigh(wx+2*wz)
        expected = [density_entropy(v, h.basis, region) for v in (states@exact).T]
        result = mes.minimize_entropy(states, h.basis, region=region, starts=32)
        c = states.conj().T @ result['frame'] @ result['coordinates']
        labels = np.array([[np.vdot(v, w@v).real for w in (wx, wz)] for v in c.T])
        np.testing.assert_allclose(abs(labels), 1., atol=1e-9, rtol=0)
        self.assertEqual(len(set(map(tuple, np.sign(labels).astype(int)))), 4)
        np.testing.assert_allclose([a['renyi2_nats'] for a in result['attempts']], expected[0], atol=1e-12)
        self.assertAlmostEqual(energies[4]-energies[3], 4., places=12)

    def test_complex_rays_recover_analytical_product_minima(self):
        basis = basis_for([2, 2])
        physical = np.eye(4)[:, [0, 3]]
        rotation = np.array([[1, 1j], [1j, 1]], np.complex128)/math.sqrt(2)
        states = physical@rotation
        result = mes.minimize_entropy(states, basis, region=[0], starts=16)
        candidates = result['frame']@result['coordinates']
        np.testing.assert_allclose(result['overlap'], candidates.conj().T@candidates, atol=2e-14)
        self.assertEqual(result['coordinates'].dtype, np.complex128)
        self.assertEqual(set(np.argmax(abs(candidates), axis=0)), {0, 3})
        for column, attempt in zip(candidates.T, result['attempts']):
            self.assertLess(abs(attempt['renyi2_nats']), 1e-12)
            self.assertAlmostEqual(attempt['renyi2_nats'], density_entropy(column, basis, [0]), places=12)

    def test_nonorthogonal_original_coordinates_and_rephasing(self):
        basis = basis_for([2, 2])
        for transformation in (np.array([[2., .9j], [0., .2]]),
                               np.array([[0., 1j], [1., 0.]])):
            states = np.eye(4)[:, [0, 3]]@transformation
            result = mes.minimize_entropy(states, basis, region=[0], starts=12)
            candidates = result['frame']@result['coordinates']
            np.testing.assert_allclose(np.linalg.norm(candidates, axis=0), 1., atol=1e-13)
            np.testing.assert_allclose(candidates.conj().T@candidates, result['overlap'], atol=1e-13)
            self.assertEqual(set(np.argmax(abs(candidates), axis=0)), {0, 3})

    def test_ill_conditioned_inputs_return_stable_detached_physical_candidates(self):
        basis = basis_for([2]*4)
        u = np.array([1., 1.])/math.sqrt(2)
        v = np.array([1., -1.])/math.sqrt(2)
        indices = np.array([0, 12])
        for epsilon in (1., .05, 1e-6, 1e-9, 1e-12):
            states = np.column_stack([u, (u+epsilon*v)/math.sqrt(1+epsilon**2)])
            original = states.copy()
            result = mes.minimize_entropy(states, basis, indices=indices, region=[0], starts=6, seed=41)
            self.assertNotIn('coefficients', result)  # No silently changed coordinate meaning.
            self.assertGreaterEqual(result['input_frame_condition_number'], 1/epsilon)
            with tempfile.TemporaryDirectory() as directory:
                file = Path(directory)/'frame.npz'
                coordinates_file = Path(directory)/'coordinates.npy'
                vectors.save(file, result['frame'], basis, indices=indices)
                np.save(coordinates_file, result['coordinates'], allow_pickle=False)
                frame, physical, rows = vectors.load(file)
                coordinates = np.load(coordinates_file, allow_pickle=False)
                file.unlink(); coordinates_file.unlink()
                rays = frame @ coordinates
                measured = vectors.entropy(rays, physical, indices=rows, region=[0])
                np.testing.assert_allclose(rays.conj().T @ rays, result['overlap'], atol=2e-14, rtol=0)
                np.testing.assert_allclose(np.linalg.norm(rays, axis=0), 1., atol=2e-14, rtol=0)
                for observation, attempt in zip(measured['states'], result['attempts']):
                    self.assertAlmostEqual(observation['renyi2_nats'], attempt['renyi2_nats'], places=13)
                    self.assertLess(abs(observation['renyi2_nats']), 1e-12)
                gamma = entanglement.entropy_subtraction(lambda r: np.array([
                    s['entropy_nats'] for s in vectors.entropy(rays, physical, indices=rows, region=r)['states']]),
                    regions=[[0], [1], [2]])
                np.testing.assert_allclose(gamma['gamma_finite_nats'], 0., atol=2e-14, rtol=0)
                projection = vectors.project(frame, frame, physical, indices=rows, image_indices=rows)
                self.assertLess(projection['leakage_frobenius'], 1e-14)
            np.testing.assert_array_equal(states, original)

    def test_flat_nonorthogonal_product_span_retains_nonisolated_candidates(self):
        basis = basis_for([2]*4)
        states = np.zeros((16, 2), np.float64)
        states[0] = [1., 1/math.sqrt(1+.05**2)]
        states[8, 1] = .05/math.sqrt(1+.05**2)
        result = mes.minimize_entropy(states, basis, region=[0], starts=24)
        candidates = result['frame']@result['coordinates']
        for column, attempt in zip(candidates.T, result['attempts']):
            self.assertLess(abs(attempt['renyi2_nats']), 2e-13)
            self.assertLess(attempt['gradient_norm'], 2e-13)
            self.assertAlmostEqual(density_entropy(column, basis, [0]), 0., places=12)
        self.assertGreater(np.std(abs(result['overlap'])), .1)

    def test_stationary_maximum_is_an_inspectable_optimizer_return(self):
        states = np.eye(4)[:, [0, 3]]
        result = mes.minimize_entropy(states, basis_for([2, 2]), region=[0],
                                      initial=np.ones((2, 1), np.float64))
        self.assertTrue(result['attempts'][0]['optimizer_success'])
        self.assertAlmostEqual(result['attempts'][0]['renyi2_nats'], math.log(2), places=13)
        # Native convergence alone does not select or certify the candidate.
        self.assertNotIn('mes_basis', result)

    def test_gradient_against_density_matrix_finite_differences(self):
        rng = np.random.default_rng(4)
        states, _ = linalg.qr(rng.normal(size=(24, 3))+1j*rng.normal(size=(24, 3)), mode='economic')
        basis = basis_for([2, 3, 4])
        for region in ([0], [0, 2]):
            evaluate = mes._objective(vectors.schmidt_blocks(states, basis, region=region))
            x = rng.normal(size=6)
            def reference(y):
                c = y[:3]+1j*y[3:]; c /= np.linalg.norm(c)
                return density_entropy(states@c, basis, region)
            value, gradient = evaluate(x)
            self.assertAlmostEqual(value, reference(x), places=13)
            step = 2e-5
            differences = np.array([(reference(x+step*e)-reference(x-step*e))/(2*step) for e in np.eye(6)])
            np.testing.assert_allclose(gradient, differences, atol=1e-9, rtol=0)

    def test_supported_fermionic_cut_matches_full_fock_reference(self):
        rng = np.random.default_rng(32)
        basis = basis_for([2]*6, fermion=True)
        indices = np.array([i for i in range(64) if i.bit_count() == 2])
        states, _ = linalg.qr(rng.normal(size=(len(indices), 3))+1j*rng.normal(size=(len(indices), 3)), mode='economic')
        initial = rng.normal(size=(3, 5))+1j*rng.normal(size=(3, 5))
        full = np.zeros((64, 3), np.complex128); full[indices] = states
        result = mes.minimize_entropy(states, basis, region=[1, 3, 4], indices=indices, initial=initial)
        dense = mes.minimize_entropy(full, basis, region=[1, 3, 4], initial=initial)
        rays = np.zeros((64, result['coordinates'].shape[1]), np.complex128)
        rays[indices] = result['frame']@result['coordinates']
        for column, attempt, other in zip(rays.T, result['attempts'], dense['attempts']):
            self.assertAlmostEqual(attempt['renyi2_nats'], density_entropy(column, basis, [1, 3, 4]), places=11)
            self.assertAlmostEqual(attempt['renyi2_nats'], other['renyi2_nats'], places=10)

    def test_native_termination_retained_and_observed(self):
        rng = np.random.default_rng(7)
        states, _ = linalg.qr(rng.normal(size=(16, 3)), mode='economic')
        events = []
        result = mes.minimize_entropy(states, basis_for([2]*4), region=[0, 1],
                                      starts=2, max_iterations=1, observer=events.append)
        self.assertTrue(all(not a['optimizer_success'] for a in result['attempts']))
        self.assertEqual(sum(e['event'] == 'completed' for e in events), 2)
        for column, attempt in zip((result['frame']@result['coordinates']).T, result['attempts']):
            self.assertAlmostEqual(density_entropy(column, basis_for([2]*4), [0, 1]), attempt['renyi2_nats'], places=12)

    def test_failed_progress_does_not_change_or_discard_candidates(self):
        rng = np.random.default_rng(7)
        states, _ = linalg.qr(rng.normal(size=(16, 3)), mode='economic')
        basis = basis_for([2]*4)
        options = dict(region=[0, 1], starts=2, seed=11)
        reference = mes.minimize_entropy(states, basis, **options)
        for failed_event in ('start', 'iteration', 'completed'):
            with self.subTest(event=failed_event):
                failures = []
                def observer(event):
                    if event['event'] == failed_event:
                        failures.append(event)
                        raise OSError('Progress destination unavailable')
                result = mes.minimize_entropy(states, basis, observer=observer, **options)
                self.assertGreater(len(failures), 0)
                self.assertEqual(result['observation_failures'], len(failures))
                self.assertEqual(result['attempts'], reference['attempts'])
                np.testing.assert_array_equal(result['coordinates'], reference['coordinates'])
                np.testing.assert_array_equal(result['overlap'], reference['overlap'])
                for column, attempt in zip((result['frame']@result['coordinates']).T, result['attempts']):
                    self.assertAlmostEqual(density_entropy(column, basis, [0, 1]),
                                           attempt['renyi2_nats'], places=12)

    def test_numerical_failure_is_not_suppressed_as_observation(self):
        with patch.object(mes.optimize, 'minimize', side_effect=FloatingPointError('numerical failure')):
            with self.assertRaisesRegex(FloatingPointError, 'numerical failure'):
                mes.minimize_entropy(np.eye(4)[:, [0, 3]], basis_for([2, 2]),
                                     region=[0], observer=lambda event: None)

    def test_normalization_cannot_mask_a_large_ray_gradient(self):
        rng = np.random.default_rng(7)
        states, _ = linalg.qr(rng.normal(size=(16, 4))+1j*rng.normal(size=(16, 4)), mode='economic')
        result = mes.minimize_entropy(states, basis_for([2]*4), region=[0, 1], starts=64, seed=73)
        for attempt in result['attempts']:
            self.assertLess(abs(attempt['normalization_constraint_error']), 1e-8)
            self.assertLess(attempt['ray_gradient_norm'], 1e-6)

    def test_one_ray_needs_no_optimizer(self):
        state = np.array([[1.], [0.], [0.], [1.]])/math.sqrt(2)
        with patch.object(mes.optimize, 'minimize', side_effect=AssertionError('no search is needed')):
            result = mes.minimize_entropy(state, basis_for([2, 2]), region=[0])
        self.assertEqual(len(result['attempts']), 1)
        self.assertAlmostEqual(result['attempts'][0]['renyi2_nats'], math.log(2), places=13)

    def test_invalid_mathematical_inputs(self):
        basis = basis_for([2, 2])
        states = np.eye(4)[:, :2]
        for invalid in (states.astype(np.float32), np.ones((4, 2)),
                        np.zeros((4, 1)), np.full((4, 2), np.nan)):
            with self.assertRaises((ValueError, TypeError)):
                mes.minimize_entropy(invalid, basis, region=[0])
        for options in ({'initial': np.zeros((2, 1))}, {'region': [0, 0]},
                        {'gradient_tolerance': 0}, {'starts': 0}, {'max_iterations': 0}):
            with self.assertRaises(ValueError):
                mes.minimize_entropy(states, basis, **({'region': [0]} | options))


if __name__ == '__main__':
    unittest.main()
