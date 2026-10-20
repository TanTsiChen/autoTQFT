"""ED MES candidates and native MPS ingredients against independent small states."""

import itertools
import math
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from scipy import linalg

from autotqft.numerical import mes, vectors, entanglement, mps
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


class MPSMESPrimitives(unittest.TestCase):
    """No MPS optimizer is qualified by these state/measurement compositions."""

    def test_cut_failure_is_observable_and_does_not_change_the_source(self):
        from tenpy.networks.mps import MPS
        from autotqft.numerical.states_test import native
        basis = basis_for([2]*4)
        column = np.zeros(16); column[[0, 15]] = 1/math.sqrt(2)
        state = native(column, basis)
        before = [b.to_ndarray().copy() for b in state._B]
        sites = list(state.sites)
        events = []
        with patch.object(MPS, 'swap_sites', side_effect=RuntimeError('native failure')):
            with self.assertRaisesRegex(RuntimeError, 'native failure'):
                mps.prepare_cut(state, basis, region=[1, 3], observer=events.append)
        self.assertEqual(events[-1]['phase'], 'mps_reorder_failure')
        self.assertEqual(events[-1]['completed'], 0)
        self.assertEqual(state.sites, sites)
        for old, tensor in zip(before, state._B):
            np.testing.assert_array_equal(old, tensor.to_ndarray())

    def test_identity_cut_is_an_independent_native_state_in_explicit_coordinates(self):
        from autotqft.numerical.states_test import native
        basis = basis_for([2]*4)
        column = np.zeros(16); column[[0, 15]] = 1/math.sqrt(2)
        state = native(column, basis)
        state.sites[0].add_op('Zcontrol', np.diag([1., -1.]))
        prepared, ordered, diagnostics = mps.prepare_cut(state, basis, region=[1, 0])
        self.assertEqual(ordered, basis)
        self.assertEqual(diagnostics['factor_order'], list(range(4)))
        self.assertEqual(diagnostics['bond'], 2)
        self.assertEqual(diagnostics['adjacent_swaps'], 0)
        prepared.apply_local_op(0, 'Zcontrol', unitary=True)
        self.assertAlmostEqual(abs(state.overlap(prepared)), 0., places=12)
        self.assertAlmostEqual(state.overlap(state).real, 1., places=12)

    def test_nonorthogonal_flat_span_retains_zero_entropy_in_native_sums(self):
        from autotqft.numerical.states_test import native
        basis = basis_for([2]*4)
        columns = np.zeros((16, 2)); columns[0] = 1.; columns[8, 1] = .05
        columns /= np.linalg.norm(columns, axis=0)
        prepared = [mps.prepare_cut(native(v, basis), basis, region=[0])[0] for v in columns.T]
        rng = np.random.default_rng(152)
        trials = np.column_stack([np.array([1., -1.]),
                                  rng.normal(size=(2, 12))+1j*rng.normal(size=(2, 12))])
        for c in trials.T:
            combined = prepared[0].add(prepared[1], c[0], c[1], cutoff=0.)
            expected = columns@c
            self.assertAlmostEqual(combined.overlap(combined).real, float(np.vdot(expected, expected).real), places=12)
            measured = mps.entropy(combined, basis, region=[0], n=2)
            self.assertAlmostEqual(measured['entropy_nats'], 0., places=12)

    def test_refinement_prepares_candidates_again_from_original_sources(self):
        from tenpy.networks.mps import MPS
        from tenpy.networks.site import FermionSite
        length = 12
        site = FermionSite(conserve='N')
        a = MPS.from_singlets(site, length, [(i, i+1) for i in range(0, length, 2)],
                              up='full', down='empty', unit_cell_width=length)
        b = a.copy()
        b.apply_local_op(0, site.Id+(1j-1)*site.N, unitary=True)
        basis = basis_for([2]*length, fermion=True)
        original = np.column_stack([s.norm*s.get_theta(0, length).to_ndarray().reshape(-1) for s in (a, b)])
        region = list(range(0, length, 2))
        c = np.array([1., .3+.7j])
        expected = original@c
        entropies, losses = [], []
        for options in (None, {'chi_max': None, 'svd_min': None, 'trunc_cut': None}):
            cuts = [mps.prepare_cut(s, basis, region=region, trunc_params=options) for s in (a, b)]
            for state, _, _ in cuts:
                before = state.norm*state.get_theta(0, length).to_ndarray().reshape(-1)
                charge = state.get_total_charge(only_physical_legs=True).copy()
                # Same physical charge can coexist with different site-tensor
                # qtotal conventions after native canonicalization/swaps.
                # Native add requires compatible tensor gauges as well.
                state.gauge_total_charge(state.get_total_charge())
                np.testing.assert_array_equal(state.get_total_charge(only_physical_legs=True), charge)
                np.testing.assert_array_equal(state.norm*state.get_theta(0, length).to_ndarray().reshape(-1), before)
            combined = cuts[0][0].add(cuts[1][0], *c, cutoff=0.)
            entropies.append(mps.entropy(combined, cuts[0][1], region=list(range(6)), n=2)['entropy_nats'])
            losses.append(sum(row[2]['discarded_weight_sum'] for row in cuts))
            # Good canonical precision alone does not certify agreement with
            # the source span after a low-cap approximation.
            self.assertLess(max(row[2]['canonical_norm_defect'] for row in cuts), 1e-10)
        self.assertGreater(losses[0], .1)
        self.assertLess(losses[1], 1e-12)
        self.assertGreater(abs(entropies[0]-entropies[1]), .1)
        self.assertAlmostEqual(entropies[1], density_entropy(expected/np.linalg.norm(expected), basis, region), places=11)
        for k, state in enumerate((a, b)):
            np.testing.assert_allclose(state.norm*state.get_theta(0, length).to_ndarray().reshape(-1),
                                       original[:, k], atol=0., rtol=0.)

    def test_cut_native_add_overlap_and_retention_preserve_physical_coefficients(self):
        from autotqft.numerical.states_test import native, basis_for as local_basis
        from autotqft.numerical.basis import reorder_factors
        rng = np.random.default_rng(714)
        spaces = [([2]*4, [(1,)*2]*4), ([3]*4, [(1,)*3]*4),
                  ([4]*4, [(1,)*4]*4), ([2, 3, 2, 4], [(1,)*d for d in (2, 3, 2, 4)]),
                  ([2]*4, [(1, -1)]*4), ([4]*4, [(1, -1, -1, 1)]*4)]
        for dimensions, parities in spaces:
            with self.subTest(dimensions=dimensions, parities=parities):
                basis = local_basis(dimensions, parities)
                columns = rng.normal(size=(basis.dimension, 2))+1j*rng.normal(size=(basis.dimension, 2))
                columns[:, 1] += .7*columns[:, 0]  # Nonorthogonal original candidates.
                columns /= np.linalg.norm(columns, axis=0)
                states = [native(v, basis) for v in columns.T]
                states[0].norm, states[1].norm = 2., .4
                columns *= [2., .4]
                for state in states:
                    for i, site in enumerate(state.sites):
                        site.add_op('Marker', np.diag(np.arange(site.dim, dtype=np.float64)+i))
                tensors = [[b.to_ndarray().copy() for b in s._B] for s in states]
                options = {'chi_max': None, 'svd_min': None, 'trunc_cut': None}
                events = []
                prepared = [mps.prepare_cut(s, basis, region=[3, 1], trunc_params=options,
                                            observer=events.append) for s in states]
                ordered = prepared[0][1]
                order = prepared[0][2]['factor_order']
                self.assertEqual(order, [1, 3, 0, 2])
                self.assertEqual(prepared[1][1], ordered)
                self.assertEqual(options, {'chi_max': None, 'svd_min': None, 'trunc_cut': None})
                moved = [row[0] for row in prepared]
                native_gram = np.array([[a.overlap(b) for b in moved] for a in moved])
                np.testing.assert_allclose(native_gram, columns.conj().T@columns, atol=2e-12, rtol=0)
                coefficients = np.array([.4+.7j, -.9+.2j])
                combined = moved[0].add(moved[1], *coefficients, cutoff=0.)
                expected = columns@coefficients
                expected_norm = np.linalg.norm(expected)
                np.testing.assert_allclose(combined.norm*combined.get_theta(0, 4).to_ndarray().reshape(-1),
                                           reorder_factors(expected[:, None], basis.dimensions,
                                                           basis.parities, order)[:, 0], atol=2e-12, rtol=0)
                self.assertAlmostEqual(combined.overlap(combined).real, expected_norm**2, places=11)
                measured = mps.entropy(combined, ordered, region=[0, 1], n=2)
                self.assertAlmostEqual(measured['entropy_nats'], density_entropy(expected/expected_norm, basis, [1, 3]), places=11)
                self.assertEqual(measured['method'], 'bond')
                with tempfile.TemporaryDirectory() as directory:
                    path = Path(directory)/'combined.h5'
                    mps.save(path, combined, ordered)
                    loaded, loaded_basis = mps.load(path)
                    self.assertEqual(loaded_basis, ordered)
                    self.assertAlmostEqual(loaded.overlap(combined).real, expected_norm**2, places=11)
                    np.testing.assert_allclose(loaded.expectation_value('Marker'),
                                               combined.expectation_value('Marker'), atol=2e-12, rtol=0)
                for original, cut, before in zip(states, moved, tensors):
                    self.assertIsNot(original, cut)
                    for position, old_position in enumerate(order):
                        self.assertIs(cut.sites[position], original.sites[old_position])
                    for old, tensor in zip(before, original._B):
                        np.testing.assert_array_equal(old, tensor.to_ndarray())
                self.assertTrue(any(e['phase'] == 'mps_reorder_progress' for e in events))

    def test_native_charge_supported_three_candidate_sum_matches_fock_reference(self):
        from tenpy.linalg import np_conserved as npc
        from tenpy.networks.site import FermionSite
        from tenpy.networks.mps import MPS
        rng = np.random.default_rng(941)
        length, particles = 8, 3
        basis = basis_for([2]*length, fermion=True)
        support = [i for i in range(2**length) if i.bit_count() == particles]
        columns = np.zeros((2**length, 3), np.complex128)
        columns[support] = rng.normal(size=(len(support), 3))+1j*rng.normal(size=(len(support), 3))
        columns[:, 1] += .5*columns[:, 0]
        columns /= np.linalg.norm(columns, axis=0)
        sites = [FermionSite(conserve='N') for _ in range(length)]
        states = [MPS.from_full(sites, npc.Array.from_ndarray(
            v.reshape([2]*length), [s.leg for s in sites],
            labels=[f'p{i}' for i in range(length)], cutoff=0.), cutoff=0., unit_cell_width=length)
            for v in columns.T]
        region = [1, 3, 6]
        prepared = [mps.prepare_cut(s, basis, region=region,
                                     trunc_params={'chi_max': None, 'svd_min': None, 'trunc_cut': None})
                    for s in states]
        for cut, _, _ in prepared:
            np.testing.assert_array_equal(cut.get_total_charge(only_physical_legs=True), [particles])
        c = np.array([.4j, -.7+.3j, .5-.9j])
        combined = prepared[0][0].add(prepared[1][0], c[0], c[1], cutoff=0.)
        combined = combined.add(prepared[2][0], 1., c[2], cutoff=0.)
        expected = columns@c
        measured = mps.entropy(combined, prepared[0][1], region=list(range(len(region))), n=2)
        self.assertAlmostEqual(measured['entropy_nats'], density_entropy(expected/np.linalg.norm(expected), basis, region), places=11)
        for a, left in enumerate(prepared):
            for b, right in enumerate(prepared):
                np.testing.assert_allclose(left[0].overlap(right[0]), np.vdot(columns[:, a], columns[:, b]), atol=2e-12, rtol=0)

    def test_hu_ground_span_native_sums_reproduce_cut_entropies(self):
        from autotqft.lattice import interpret
        from autotqft.numerical.hamiltonian import Hamiltonian
        from autotqft.numerical.low_energy_test import edge_model, independent_edge, pauli_action
        from autotqft.numerical.states_test import native
        h = Hamiltonian(interpret(edge_model()))
        reference = independent_edge(np.eye(256), (2, 2))
        np.testing.assert_allclose(h.action()@np.eye(256), reference, atol=1e-13, rtol=0)
        _, columns = linalg.eigh(reference)
        columns = columns[:, :4]
        region = [0, 1, 4, 5]
        wx = columns.conj().T@pauli_action(columns, 8, x_sites=[0, 4])
        wz = columns.conj().T@pauli_action(columns, 8, z_sites=[1, 5])
        _, analytical = linalg.eigh(wx+2*wz)
        rng = np.random.default_rng(98)
        trials = np.column_stack([analytical, rng.normal(size=(4, 3))+1j*rng.normal(size=(4, 3))])
        prepared = [mps.prepare_cut(native(v, h.basis), h.basis, region=region,
                                     trunc_params={'chi_max': None, 'svd_min': None, 'trunc_cut': None})
                    for v in columns.T]
        for c in trials.T:
            c = c/np.linalg.norm(c)
            combined = prepared[0][0].add(prepared[1][0], c[0], c[1], cutoff=0.)
            for k in (2, 3):
                combined = combined.add(prepared[k][0], 1., c[k], cutoff=0.)
            measured = mps.entropy(combined, prepared[0][1], region=list(range(4)), n=2)
            self.assertAlmostEqual(measured['entropy_nats'], density_entropy(columns@c, h.basis, region), places=11)


class MESCandidates(unittest.TestCase):
    def test_index_protocol_mes_cut_survives_optimization_and_measurement(self):
        import json
        from autotqft.numerical.states_test import IndexOnly
        basis = basis_for([2]*4, fermion=True)
        support = np.array([3, 12])
        full = np.eye(16)[:, support]
        for indices, columns in ((None, full), (support, np.eye(2))):
            result = mes.minimize_entropy(columns, basis, indices=indices,
                region=(IndexOnly(i) for i in (2, 0)), initial=np.eye(2))
            self.assertEqual(json.loads(json.dumps(result['region'])), [0, 2])
            self.assertTrue(all(type(i) is int for i in result['region']))
            candidates = result['frame'] @ result['coordinates']
            measured = vectors.entropy(candidates, basis, indices=indices, region=result['region'])
            for attempt, state in zip(result['attempts'], measured['states']):
                self.assertAlmostEqual(attempt['renyi2_nats'], 0., places=12)
                self.assertAlmostEqual(state['renyi2_nats'], attempt['renyi2_nats'], places=12)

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

    def test_iteration_accuracy_observations_do_not_add_objective_evaluations(self):
        rng = np.random.default_rng(236)
        columns = rng.normal(size=(16, 3))+1j*rng.normal(size=(16, 3))
        for n in (1, 2):
            factory_name = '_von_neumann_objective' if n == 1 else '_cached_objective'
            factory = getattr(mes, factory_name)
            counts, results = [], []
            for observation in ('none', 'working', 'failed'):
                calls, events = [], []
                def counted_factory(*args, **kwargs):
                    evaluate = factory(*args, **kwargs)
                    def counted(x):
                        calls.append(1)
                        return evaluate(x)
                    return counted
                def observer(event):
                    events.append(event)
                    if observation == 'failed':
                        raise OSError('Observation destination unavailable')
                with self.subTest(n=n, observation=observation), \
                        patch.object(mes, factory_name, counted_factory):
                    result = mes.minimize_entropy(columns, basis_for([2]*4),
                        region=[0, 2], n=n, contraction='cached' if n == 2 else 'auto',
                        starts=2, max_iterations=6,
                        observer=None if observation == 'none' else observer)
                counts.append(len(calls)); results.append(result)
                if observation == 'none':
                    continue
                for number, attempt in enumerate(result['attempts']):
                    history = [e for e in events if e['event'] == 'iteration' and e['attempt'] == number]
                    self.assertEqual([e['iterations'] for e in history], list(range(1, attempt['iterations']+1)))
                    self.assertEqual([e['evaluations'] for e in history], sorted(e['evaluations'] for e in history))
                    last = history[-1]
                    self.assertEqual(last['evaluations'], attempt['evaluations'])
                    self.assertEqual(last['gradient_norm'], attempt['gradient_norm'])
                    self.assertAlmostEqual(last['normalization_constraint_violation'],
                                           abs(attempt['normalization_constraint_error']), places=14)
                    self.assertGreaterEqual(last['optimizer_optimality'], 0)
                    self.assertLessEqual(last['optimizer_optimality'], last['gradient_norm']+1e-12)
            self.assertEqual(counts, [counts[0]]*3)
            self.assertEqual(counts[0], sum(a['evaluations'] for a in results[0]['attempts']))
            for result in results[1:]:
                self.assertEqual(result['attempts'], results[0]['attempts'])
                np.testing.assert_array_equal(result['coordinates'], results[0]['coordinates'])
            self.assertGreater(results[-1]['observation_failures'], 0)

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


class VonNeumannMES(unittest.TestCase):
    def test_value_and_gradient_against_independent_physical_states(self):
        from autotqft.numerical.states_test import independent_schmidt
        rng = np.random.default_rng(396)
        for real in (False, True):
            for fermion in (False, True):
                basis = basis_for([2]*4, fermion=fermion)
                indices = np.array([i for i in range(16) if not fermion or i.bit_count() == 2])
                columns = rng.normal(size=(len(indices), 2))
                if not real:
                    columns = columns+1j*rng.normal(size=columns.shape)
                columns[:, 1] += .7*columns[:, 0]
                for region in ([0], [0, 2], [1, 2]):
                    with self.subTest(real=real, fermion=fermion, region=region):
                        blocks = vectors.schmidt_blocks(columns, basis, region=region, indices=indices)
                        evaluate = mes._von_neumann_objective(blocks)
                        x = rng.normal(size=4)
                        value, gradient = evaluate(x)
                        def reference(y):
                            ray = np.zeros(16, np.complex128)
                            ray[indices] = columns @ (y[:2]+1j*y[2:])
                            return independent_schmidt(ray/np.linalg.norm(ray), basis, region)
                        self.assertAlmostEqual(value, reference(x), places=12)
                        step = 2e-6
                        numerical = [(reference(x+step*e)-reference(x-step*e))/(2*step)
                                     for e in np.eye(4)]
                        np.testing.assert_allclose(gradient, numerical, atol=2e-8, rtol=2e-7)

    def test_public_search_and_incomplete_continuation_use_the_selected_entropy(self):
        from autotqft.numerical.states_test import independent_schmidt
        rng = np.random.default_rng(397)
        basis = basis_for([2]*4)
        columns = rng.normal(size=(16, 2))+1j*rng.normal(size=(16, 2))
        seeds = np.array([[1., 1.j], [.3j, .4]])
        events = []
        partial = mes.minimize_entropy(columns, basis, region=[0, 2], n=1,
            initial=seeds, max_iterations=1, observer=events.append)
        self.assertTrue(all(not a['optimizer_success'] for a in partial['attempts']))
        # Ordinary returned arrays suffice for a later independent search.
        result = mes.minimize_entropy(partial['frame'], basis, region=[0, 2], n=1,
            initial=partial['coordinates'])
        self.assertEqual(result['search_constraint'], 'full_span')
        self.assertEqual(result['n'], 1)
        for ray, attempt in zip((result['frame']@result['coordinates']).T, result['attempts']):
            self.assertNotIn('renyi2_nats', attempt)
            self.assertAlmostEqual(attempt['von_neumann_nats'],
                                   independent_schmidt(ray, basis, [0, 2]), places=12)
        self.assertTrue(any('von_neumann_nats' in e for e in events))
        self.assertTrue(all('renyi2_nats' not in e for e in events))

    def test_flat_and_cancellation_rays_do_not_become_isolated_minima(self):
        columns = np.zeros((16, 2)); columns[0] = 1.; columns[8, 1] = 1e-4
        basis = basis_for([2]*4)
        result = mes.minimize_entropy(columns, basis, region=[0], n=1, initial=np.eye(2))
        for a in result['attempts']:
            self.assertAlmostEqual(a['von_neumann_nats'], 0., places=12)
            self.assertNotIn('isolated_stationary_minimum', str(a))
        evaluate = mes._von_neumann_objective(
            vectors.schmidt_blocks(columns, basis, region=[0]))
        value, gradient = evaluate(np.array([1., -1., 0., 0.]))
        self.assertAlmostEqual(value, 0., places=12)
        np.testing.assert_allclose(gradient, 0., atol=1e-12)

    def test_native_svd_nonconvergence_retries_original_coefficients(self):
        blocks = [np.arange(8, dtype=np.float64).reshape(2, 2, 2)]
        evaluate = mes._von_neumann_objective(blocks)
        x = np.array([1., .3, .2, .1])
        reference = evaluate(x)
        original = linalg.svd
        drivers = []
        def fallback(a, **kwargs):
            drivers.append(kwargs['lapack_driver'])
            if kwargs['lapack_driver'] == 'gesdd':
                raise linalg.LinAlgError('Nonconvergence control')
            return original(a, **kwargs)
        with patch.object(linalg, 'svd', fallback):
            value, gradient = evaluate(x)
        self.assertEqual(drivers, ['gesdd', 'gesvd'])
        self.assertAlmostEqual(value, reference[0], places=12)
        np.testing.assert_allclose(gradient, reference[1], atol=1e-12)

    def test_default_remains_renyi2_and_invalid_objectives_do_not_run(self):
        columns = np.eye(4)[:, [0, 3]]
        basis = basis_for([2]*2)
        a = mes.minimize_entropy(columns, basis, region=[0], starts=2)
        b = mes.minimize_entropy(columns, basis, region=[0], starts=2, n=2)
        self.assertEqual(a['attempts'], b['attempts'])
        np.testing.assert_array_equal(a['coordinates'], b['coordinates'])
        for n in (0, 3, float('nan'), True):
            with self.assertRaisesRegex(ValueError, 'Select n'):
                mes.minimize_entropy(columns, basis, region=[0], n=n)
        with self.assertRaisesRegex(ValueError, 'purity cache'):
            mes.minimize_entropy(columns, basis, region=[0], n=1, contraction='cached')


if __name__ == '__main__':
    unittest.main()
