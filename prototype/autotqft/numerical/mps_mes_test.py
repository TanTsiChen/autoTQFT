"""Finite native MPS MES computations against small ED and analytical states."""

import math
import json
import itertools
from pathlib import Path
import tempfile
import unittest
import weakref
from unittest.mock import patch

import numpy as np
from scipy import linalg

from autotqft.numerical import mps, mps_mes
from autotqft.numerical.basis import reorder_factors
from autotqft.numerical.basis import ProductBasis
from autotqft.numerical.mes_test import basis_for, density_entropy
from autotqft.numerical.states_test import native


NO_DISCARD = {'chi_max': None, 'svd_min': None, 'trunc_cut': None}


def amplitudes(state):
    return state.norm*state.get_theta(0, state.L).to_ndarray().reshape(-1)


def charged(columns, length, *, fermion=True):
    from tenpy.linalg import np_conserved as npc
    from tenpy.networks.site import FermionSite, BosonSite
    from tenpy.networks.mps import MPS
    sites = [(FermionSite(conserve='N') if fermion else BosonSite(Nmax=1, conserve='N'))
             for _ in range(length)]
    return [MPS.from_full(sites, npc.Array.from_ndarray(
        v.reshape([2]*length), [s.leg for s in sites],
        labels=[f'p{i}' for i in range(length)], cutoff=0.), cutoff=0., unit_cell_width=length)
        for v in columns.T]


class NativeMPSMES(unittest.TestCase):
    def test_iteration_accuracy_observations_do_not_add_native_contractions(self):
        rng = np.random.default_rng(236)
        columns = rng.normal(size=(16, 2))+1j*rng.normal(size=(16, 2))
        columns[[i for i in range(16) if i.bit_count() != 2]] = 0
        states = charged(columns, 4)
        basis = basis_for([2]*4, fermion=True)
        for n in (1, 2):
            factory_name = '_von_neumann_objective' if n == 1 else '_objective'
            factory = getattr(mps_mes, factory_name)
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
                        patch.object(mps_mes, factory_name, counted_factory):
                    result = mps_mes.minimize_entropy(states, basis, region=[0, 2],
                        n=n, trunc_params=NO_DISCARD, starts=2, max_iterations=6,
                        observer=None if observation == 'none' else observer)
                counts.append(len(calls)); results.append(result)
                if observation == 'none':
                    continue
                json.dumps(events)
                for number, attempt in enumerate(result['attempts']):
                    history = [e for e in events if e['phase'] == 'iteration' and e['attempt'] == number]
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
                np.testing.assert_array_equal(result['overlap'], results[0]['overlap'])
            self.assertGreater(results[-1]['observation_failures'], 0)

    def test_index_protocol_mes_metadata_preserves_original_and_frame_cuts(self):
        from autotqft.numerical.states_test import IndexOnly
        basis = basis_for([2]*4, fermion=True)
        states = charged(np.eye(16)[:, [3, 12]], 4)
        result = mps_mes.minimize_entropy(states, basis,
            region=(IndexOnly(i) for i in (2, 0)), initial=np.eye(2), trunc_params=NO_DISCARD)
        self.assertEqual(json.loads(json.dumps(result['region'])), [0, 2])
        self.assertTrue(all(type(i) is int for i in result['region']))
        self.assertEqual(result['basis'].factors[:2], (basis.factors[0], basis.factors[2]))
        self.assertEqual(result['bond'], 2)
        self.check_direct(result)
        for attempt in result['attempts']:
            self.assertAlmostEqual(attempt['renyi2_nats'], 0., places=12)

    def test_three_interacting_contract_spans_match_independent_ed_entropies(self):
        from autotqft.numerical import vectors
        from autotqft.numerical.transport_test import interacting_case
        for case, shape, q, seed in [(102, [3, 2], 2, 202),
                                     (104, [2, 4], 4, 203),
                                     (103, [3, 2], 3, 204)]:
            with self.subTest(case=case):
                h, op, indices = interacting_case(case, shape)
                _, selected = linalg.eigh(op @ np.eye(len(indices), dtype=op.dtype))
                columns = np.zeros((h.basis.dimension, q), np.complex128)
                columns[indices] = selected[:, :q]
                states = charged(columns, len(h.basis.factors),
                    fermion=any(-1 in parity for parity in h.basis.parities))
                # The native tensors exactly represent ED columns. This
                # qualifies measurements, not variational state preparation.
                rng = np.random.default_rng(seed)
                initial = rng.normal(size=(q, 6))+1j*rng.normal(size=(q, 6))
                for axis in (0, 1):
                    region = [i for i, (cell, _) in enumerate(h.basis.factors)
                              if cell[axis] < shape[axis]//2]
                    result = mps_mes.minimize_entropy(states, h.basis, region=region,
                        initial=initial, trunc_params=NO_DISCARD)
                    self.check_direct(result)
                    frame = np.column_stack([amplitudes(s) for s in result['frame']])
                    for c, attempt in zip(result['coordinates'].T, result['attempts']):
                        column = frame @ c
                        expected = density_entropy(column, result['basis'], list(range(len(region))))
                        self.assertAlmostEqual(attempt['renyi2_nats'], expected, places=10)
                    prepared = [mps.prepare_cut(state, h.basis, region=region,
                        trunc_params=NO_DISCARD)[0] for state in states]
                    for c in (initial/np.linalg.norm(initial, axis=0)).T:
                        ray = mps_mes.combine(prepared, c, cutoff=0.)
                        expected = density_entropy(columns @ c, h.basis, region)
                        actual = vectors.entropy((selected[:, :q] @ c)[:, None],
                            h.basis, indices=indices, region=region)['states'][0]['renyi2_nats']
                        self.assertAlmostEqual(actual, expected, places=10)
                        self.assertAlmostEqual(ray.entanglement_entropy(n=2,
                            bonds=[len(region)])[0], expected, places=10)

    def check_direct(self, result, places=10):
        for column, attempt in zip(result['coordinates'].T, result['attempts']):
            state = mps_mes.combine(result['frame'], column, cutoff=result['addition_cutoff'])
            direct = mps.entropy(state, result['basis'], region=list(range(result['bond'])), n=2)
            self.assertAlmostEqual(attempt['renyi2_nats'], direct['entropy_nats'], places=places)
            self.assertAlmostEqual(abs(state.norm)**2, 1., places=places)

    def test_physical_cut_lookup_survives_mes_frame_save_and_reload(self):
        rng = np.random.default_rng(291)
        factors = [((x, y), 'site') for y in range(2) for x in range(3)]
        basis = ProductBasis(factors, [(0, 1)]*6, [(1, -1)]*6)
        columns = np.zeros((64, 2), np.complex128)
        support = [i for i in range(64) if i.bit_count() == 2]
        columns[support], _ = linalg.qr(rng.normal(size=(len(support), 2))
            +1j*rng.normal(size=(len(support), 2)), mode='economic')
        states = charged(columns, 6)
        physical_cut = [((0, 1), 'site'), ((2, 0), 'site')]
        result = mps_mes.minimize_entropy(states, basis, region=basis.indices(physical_cut),
            trunc_params=NO_DISCARD, starts=3, seed=11)
        # The measured factor identities survive the rearranged working frame;
        # reusing original chain indices would choose a different physical cut.
        self.assertEqual(set(result['basis'].indices(physical_cut)), {0, 1})
        self.assertNotEqual(set(basis.indices(physical_cut)), {0, 1})
        with tempfile.TemporaryDirectory() as directory:
            for i, state in enumerate(result['frame']):
                mps.save(Path(directory)/f'frame-{i}.h5', state, result['basis'])
            restored = [mps.load(Path(directory)/f'frame-{i}.h5') for i in range(2)]
            for c, attempt in zip(result['coordinates'].T, result['attempts']):
                ray = mps_mes.combine([s for s, _ in restored], c)
                measured = mps.entropy(ray, restored[0][1],
                    region=restored[0][1].indices(physical_cut), n=2)
                self.assertAlmostEqual(measured['entropy_nats'], attempt['renyi2_nats'], places=10)

    def test_complex_combinations_retain_coefficients_norms_and_originals(self):
        basis = basis_for([2]*4)
        rng = np.random.default_rng(2)
        columns = rng.normal(size=(16, 3))+1j*rng.normal(size=(16, 3))
        columns /= np.linalg.norm(columns, axis=0)
        states = [native(v, basis) for v in columns.T]
        for s, norm in zip(states, (2., .3, 1.4)):
            s.norm = norm
        columns *= [2., .3, 1.4]
        originals = [amplitudes(s).copy() for s in states]
        for c in ([0., .4j, 0.], [1., -.3j, .5-.2j], [0., 0., -.7]):
            c = np.asarray(c)
            combined = mps_mes.combine(states, c)
            np.testing.assert_allclose(amplitudes(combined), columns@c, atol=1e-12, rtol=0)
            self.assertLess(np.linalg.norm(combined.norm_test()), 1e-12)
            with tempfile.TemporaryDirectory() as directory:
                path = Path(directory)/'ray.h5'
                mps.save(path, combined, basis)
                loaded, _ = mps.load(path)
                np.testing.assert_allclose(amplitudes(loaded), columns@c, atol=1e-12, rtol=0)
        for old, state in zip(originals, states):
            np.testing.assert_array_equal(amplitudes(state), old)

    def test_combination_aligns_internal_charge_gauges_without_mutating_sources(self):
        rng = np.random.default_rng(581)
        columns = np.zeros((64, 3), np.complex128)
        rows = [i for i in range(64) if i.bit_count() == 2]
        columns[rows] = rng.normal(size=(len(rows), 3))+1j*rng.normal(size=(len(rows), 3))
        columns /= np.linalg.norm(columns, axis=0)
        states = charged(columns, 6)
        for state, norm in zip(states, (2., .3, 1.4)):
            state.norm = norm
        # Same physical charge, distinct valid tensor charge conventions. The
        # native add boundary-gauge adaptation alone does not align these.
        states[1].gauge_total_charge(np.array([[1], [0], [0], [0], [0], [1]]))
        states[2].gauge_total_charge(np.array([[0], [-1], [0], [0], [0], [3]]))
        originals = [amplitudes(state).copy() for state in states]
        charges = [[tensor.qtotal.copy() for tensor in state._B] for state in states]
        schmidt = [[s.copy() for s in state._S] for state in states]
        for cutoff in (None, 0., 1e-15):
            for c in ([.4+.2j, -.3j, .7], [0., -.7j, 0.]):
                with self.subTest(cutoff=cutoff, coefficients=c):
                    combined = mps_mes.combine(states, c, cutoff=cutoff)
                    np.testing.assert_allclose(amplitudes(combined), np.column_stack(originals)@c,
                                               atol=1e-12, rtol=0)
                    np.testing.assert_array_equal(
                        combined.get_total_charge(only_physical_legs=True), [2])
                    # The returned state must own its data, including the
                    # one-term path; later native operations may modify it.
                    tensor = combined.get_B(2, form=None)
                    tensor.iscale_axis(np.full(tensor.shape[0], 1.1), 0)
                    combined._S[2] *= 1.1
                    for source, old, old_charges, old_schmidt in zip(states, originals, charges, schmidt):
                        np.testing.assert_array_equal(amplitudes(source), old)
                        for b, q in zip(source._B, old_charges):
                            np.testing.assert_array_equal(b.qtotal, q)
                        for s, old_s in zip(source._S, old_schmidt):
                            np.testing.assert_array_equal(s, old_s)

    def test_cut_states_are_released_before_purity_cache_construction(self):
        basis = basis_for([2]*4)
        columns = np.eye(16, dtype=np.float64)[:, [0, 15]]
        states = [native(v, basis) for v in columns.T]
        prepared, released = [], []
        prepare_cut = mps.prepare_cut

        def prepare(*args, **kwargs):
            result = prepare_cut(*args, **kwargs)
            prepared.append(weakref.ref(result[0]))
            return result

        def observe(event):
            if event['phase'] == 'contraction_start':
                released.append(all(reference() is None for reference in prepared))

        with patch.object(mps, 'prepare_cut', side_effect=prepare):
            result = mps_mes.minimize_entropy(states, basis, region=[0, 1],
                                              starts=2, seed=31, observer=observe)
        self.assertEqual(len(prepared), 2)
        self.assertEqual(released, [True])
        self.check_direct(result)

    def test_native_purity_and_gradient_match_independent_charge_sector_vectors(self):
        rng = np.random.default_rng(915)
        length, q = 6, 3
        basis = basis_for([2]*length, fermion=True)
        support = [i for i in range(2**length) if i.bit_count() == 2]
        orthogonal, _ = linalg.qr(rng.normal(size=(len(support), q))+1j*rng.normal(size=(len(support), q)), mode='economic')
        columns = np.zeros((2**length, q), np.complex128); columns[support] = orthogonal
        states = charged(columns, length)
        region = [1, 4]
        cuts = [mps.prepare_cut(s, basis, region=region, trunc_params=NO_DISCARD)[0] for s in states]
        tensor, gram = mps_mes._purity_tensor(cuts, len(region), lambda **event: None)
        np.testing.assert_allclose(gram, np.eye(q), atol=2e-13, rtol=0)
        evaluate = mps_mes._objective(tensor)
        x = rng.normal(size=2*q)
        value, gradient = evaluate(x)
        c = x[:q]+1j*x[q:]; c /= np.linalg.norm(c)
        self.assertAlmostEqual(value, density_entropy(columns@c, basis, region), places=12)
        step = 1e-5
        finite = np.array([(evaluate(x+step*e)[0]-evaluate(x-step*e)[0])/(2*step)
                           for e in np.eye(2*q)])
        np.testing.assert_allclose(gradient, finite, atol=2e-9, rtol=0)

    def test_initial_coefficients_and_raw_overlaps_are_on_the_actual_returned_frame(self):
        rng = np.random.default_rng(27)
        basis = basis_for([2]*5)
        columns = rng.normal(size=(32, 3))+1j*rng.normal(size=(32, 3))
        columns[:, 1] += columns[:, 0]
        columns /= np.linalg.norm(columns, axis=0)
        states = [native(v, basis) for v in columns.T]
        for s, norm in zip(states, (2., .3, 1.4)):
            s.norm = norm
        columns *= [2., .3, 1.4]
        initial = rng.normal(size=(3, 4))+1j*rng.normal(size=(3, 4))
        region = [1, 3]
        result = mps_mes.minimize_entropy(states, basis, region=region, initial=initial,
                                          trunc_params=NO_DISCARD, max_iterations=1)
        physical_frame = np.column_stack([amplitudes(s) for s in result['frame']])
        actual = physical_frame@result['coordinates']
        expected = columns@initial; expected /= np.linalg.norm(expected, axis=0)
        order = result['candidate_rearrangements'][0]['factor_order']
        expected = reorder_factors(expected, basis.dimensions, basis.parities, order)
        np.testing.assert_allclose(actual, expected, atol=2e-12, rtol=0)
        np.testing.assert_allclose(result['overlap'], actual.conj().T@actual, atol=2e-12, rtol=0)
        for c, attempt in zip(initial.T, result['attempts']):
            column = columns@c; column /= np.linalg.norm(column)
            self.assertAlmostEqual(attempt['renyi2_nats'], density_entropy(column, basis, region), places=11)
            self.assertFalse(attempt['optimizer_success'])
        self.check_direct(result)

    def test_nearly_parallel_flat_span_has_no_spurious_entropy_structure(self):
        basis = basis_for([2]*4)
        for difference in (.05, 1e-4):
            with self.subTest(difference=difference):
                columns = np.zeros((16, 2)); columns[0] = 1.; columns[8, 1] = difference
                columns /= np.linalg.norm(columns, axis=0)
                result = mps_mes.minimize_entropy([native(v, basis) for v in columns.T], basis,
                                                  region=[0], starts=8)
                for attempt in result['attempts']:
                    self.assertLess(abs(attempt['renyi2_nats']), 2e-12)
                    self.assertLess(attempt['gradient_norm'], 1e-10)
                self.check_direct(result)
                self.assertNotIn('isolated_minima', result)
                self.assertNotIn('bases', result)

    def test_stationary_entropy_maximum_is_returned_without_minimum_claim(self):
        basis = basis_for([2]*4)
        columns = np.eye(16)[:, [0, 15]]
        result = mps_mes.minimize_entropy([native(v, basis) for v in columns.T], basis,
                                          region=[0, 1], initial=np.array([[1.], [1j]]))
        attempt = result['attempts'][0]
        self.assertAlmostEqual(attempt['renyi2_nats'], math.log(2), places=12)
        self.assertTrue(attempt['optimizer_success'])
        self.assertNotIn('isolated_minima', result)
        self.assertTrue(all(s.dtype == np.float64 for s in result['frame']))
        coherent = mps_mes.combine(result['frame'], result['coordinates'][:, 0])
        self.assertEqual(coherent.dtype, np.complex128)
        np.testing.assert_allclose(amplitudes(coherent), (columns[:, 0]+1j*columns[:, 1])/math.sqrt(2), atol=1e-12, rtol=0)

    def test_one_dimensional_span_needs_no_optimizer(self):
        basis = basis_for([2]*4)
        column = np.zeros(16); column[[0, 15]] = 1/math.sqrt(2)
        state = native(column, basis); state.norm = 3.
        with patch('scipy.optimize.minimize', side_effect=AssertionError('unnecessary optimization')):
            result = mps_mes.minimize_entropy([state], basis, region=[0, 1], starts=16)
        self.assertEqual(len(result['attempts']), 1)
        self.assertAlmostEqual(result['attempts'][0]['renyi2_nats'], math.log(2), places=12)
        self.check_direct(result)

    def test_single_candidate_uses_the_requested_cut_not_its_neighbor(self):
        rng = np.random.default_rng(71)
        for fermion in (False, True):
            basis = basis_for([2]*5, fermion=fermion)
            column = rng.normal(size=32)+1j*rng.normal(size=32)
            if fermion:
                column[[i for i in range(32) if i.bit_count() != 2]] = 0
            column /= np.linalg.norm(column)
            state = charged(column[:, None], 5)[0] if fermion else native(column, basis)
            for region in ([0], [0, 1], [0, 1, 2], [0, 1, 2, 3], [1], [1, 3], [4]):
                with self.subTest(fermion=fermion, region=region):
                    result = mps_mes.minimize_entropy([state], basis, region=region,
                                                     trunc_params=NO_DISCARD)
                    self.assertAlmostEqual(result['attempts'][0]['renyi2_nats'],
                                           density_entropy(column, basis, region), places=11)
                    self.check_direct(result)

    def test_small_hu_ground_span_recovers_analytical_cut_minima(self):
        from autotqft.lattice import interpret
        from autotqft.numerical.hamiltonian import Hamiltonian
        from autotqft.numerical.low_energy_test import edge_model, independent_edge, pauli_action
        h = Hamiltonian(interpret(edge_model()))
        matrix = independent_edge(np.eye(256), (2, 2))
        np.testing.assert_allclose(h.action()@np.eye(256), matrix, atol=1e-13, rtol=0)
        _, columns = linalg.eigh(matrix); columns = columns[:, :4]
        region = [0, 1, 4, 5]
        wx = columns.conj().T@pauli_action(columns, 8, x_sites=[0, 4])
        wz = columns.conj().T@pauli_action(columns, 8, z_sites=[1, 5])
        _, exact = linalg.eigh(wx+2*wz)
        reference = density_entropy(columns@exact[:, 0], h.basis, region)
        result = mps_mes.minimize_entropy([native(v, h.basis) for v in columns.T], h.basis,
                                          region=region, trunc_params=NO_DISCARD, starts=24)
        order = result['candidate_rearrangements'][0]['factor_order']
        ordered_input = reorder_factors(columns, h.basis.dimensions, h.basis.parities, order)
        candidates = np.column_stack([amplitudes(s) for s in result['frame']])@result['coordinates']
        coefficients = ordered_input.conj().T@candidates
        labels = np.array([[np.vdot(c, op@c).real for op in (wx, wz)] for c in coefficients.T])
        np.testing.assert_allclose(abs(labels), 1., atol=2e-8, rtol=0)
        self.assertEqual(len(set(map(tuple, np.sign(labels).astype(int)))), 4)
        for attempt in result['attempts']:
            self.assertAlmostEqual(attempt['renyi2_nats'], reference, places=11)
        self.check_direct(result)

    def test_native_dmrg_saved_span_search_and_relocated_frame_match_ed(self):
        from tenpy.networks.mps import MPS
        from autotqft.lattice import interpret
        from autotqft.numerical.hamiltonian import Hamiltonian, mpo
        from autotqft.numerical.hamiltonian_test import chain, reference
        from autotqft.numerical import mes
        document = chain(length=6)
        document['terms'][0]['coefficient'] = {'complex': [-1, {'rational': [1, 5]}]}
        h = Hamiltonian(interpret(document))
        model = mpo(h.model, charges=[[0, 1]]*6)
        rows = [i for i in range(64) if i.bit_count() == 3]
        matrix = reference(h.model)[np.ix_(rows, rows)]
        exact_energies, exact = linalg.eigh(matrix)
        states = []
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for number in range(3):
                initial = MPS.from_product_state(model.H_MPO.sites, [0, 1]*3,
                    bc='finite', dtype=model.H_MPO.dtype, unit_cell_width=6)
                energy, state, _ = mps.solve(model, initial, orthogonal_to=states,
                    options={'max_sweeps': 16, 'mixer': True, 'max_E_err': 1e-11,
                             'max_S_err': 1e-9, 'max_N_for_ED': 4,
                             'trunc_params': {'chi_max': 12, 'svd_min': 1e-13}})
                self.assertLess(abs(energy-exact_energies[number]), 1e-9)
                path = root/f'input-{number}.h5'
                mps.save(path, state, h.basis)
                states.append(mps.load(path)[0])
            actual = np.column_stack([amplitudes(s)[rows] for s in states])
            np.testing.assert_allclose(actual @ actual.conj().T, exact[:, :3] @ exact[:, :3].conj().T,
                                       atol=2e-7, rtol=0)
            region = [0, 2, 4]
            # Same physical starting rays in two different numerical frames.
            rng = np.random.default_rng(47)
            seeds = rng.normal(size=(3, 6))+1j*rng.normal(size=(3, 6))
            result = mps_mes.minimize_entropy(states, h.basis, region=iter(region),
                initial=seeds, trunc_params=NO_DISCARD)
            ed_result = mes.minimize_entropy(actual, h.basis, region=region, indices=rows, initial=seeds)
            np.testing.assert_allclose([a['renyi2_nats'] for a in result['attempts']],
                                       [a['renyi2_nats'] for a in ed_result['attempts']], atol=1e-8, rtol=0)
            self.check_direct(result)
            destination = root/'measurement'
            destination.mkdir()
            for number, state in enumerate(result['frame']):
                mps.save(destination/f'frame-{number}.h5', state, result['basis'])
            np.save(destination/'coordinates.npy', result['coordinates'])
            (destination/'attempts.json').write_text(json.dumps(result['attempts']))
            for path in root.glob('input-*.h5'):
                path.unlink()
            moved = root/'relocated'
            destination.rename(moved)
            result['frame'] = [mps.load(moved/f'frame-{i}.h5')[0] for i in range(3)]
            result['coordinates'] = np.load(moved/'coordinates.npy')
            result['attempts'] = json.loads((moved/'attempts.json').read_text())
            self.check_direct(result)

    def test_swap_refinement_changes_observations_not_the_source_states(self):
        from tenpy.networks.mps import MPS
        from tenpy.networks.site import FermionSite
        length = 10
        site = FermionSite(conserve='N')
        a = MPS.from_singlets(site, length, [(i, i+1) for i in range(0, length, 2)],
                              up='full', down='empty', unit_cell_width=length)
        b = a.copy(); b.apply_local_op(0, site.Id+(1j-1)*site.N, unitary=True)
        basis = basis_for([2]*length, fermion=True)
        original = np.column_stack([amplitudes(s) for s in (a, b)])
        region = list(range(0, length, 2))
        coarse = mps_mes.minimize_entropy([a, b], basis, region=region, starts=4)
        refined = mps_mes.minimize_entropy([a, b], basis, region=region,
                                            trunc_params=NO_DISCARD, starts=4)
        self.check_direct(coarse)
        self.check_direct(refined)
        self.assertGreater(sum(r['discarded_weight_sum'] for r in coarse['candidate_rearrangements']), .1)
        self.assertLess(sum(r['discarded_weight_sum'] for r in refined['candidate_rearrangements']), 1e-12)
        self.assertGreater(abs(coarse['attempts'][0]['renyi2_nats']-refined['attempts'][0]['renyi2_nats']), .1)
        self.assertAlmostEqual(min(a['renyi2_nats'] for a in refined['attempts']), 4*math.log(2), places=10)
        for index, state in enumerate((a, b)):
            np.testing.assert_array_equal(amplitudes(state), original[:, index])

    def test_progress_failure_is_inert_and_numerical_failure_preserves_sources(self):
        basis = basis_for([2]*4)
        states = [native(v, basis) for v in np.eye(16)[:, [0, 15]].T]
        expected = mps_mes.minimize_entropy(states, basis, region=[0, 1], starts=3)
        def failed_observer(event):
            raise RuntimeError('observer unavailable')
        actual = mps_mes.minimize_entropy(states, basis, region=[0, 1], starts=3,
                                          observer=failed_observer)
        np.testing.assert_array_equal(actual['coordinates'], expected['coordinates'])
        self.assertEqual(actual['attempts'], expected['attempts'])
        self.assertGreater(actual['observation_failures'], 0)
        events = []
        with patch.object(mps_mes, '_purity_tensor', side_effect=RuntimeError('native contraction failed')):
            with self.assertRaisesRegex(RuntimeError, 'native contraction failed'):
                mps_mes.minimize_entropy(states, basis, region=[0, 1], observer=events.append)
        self.assertEqual(events[-1]['phase'], 'contraction_failure')
        for state, column in zip(states, np.eye(16)[:, [0, 15]].T):
            np.testing.assert_array_equal(amplitudes(state), column)
        with self.assertRaisesRegex(ValueError, 'Cut-prepared candidate span is numerically dependent'):
            mps_mes.minimize_entropy([states[0], states[0]], basis, region=[0, 1])
        states[0].norm = 0.
        with self.assertRaisesRegex(ValueError, 'finite nonzero physical ray'):
            mps_mes.minimize_entropy(states, basis, region=[0, 1])


class AdversarialMPSMES(unittest.TestCase):
    def test_native_charge_blocks_multiple_charges_and_unequal_local_dimensions(self):
        from collections import defaultdict
        from tenpy.linalg import np_conserved as npc
        from tenpy.networks.mps import MPS
        from tenpy.networks.site import BosonSite, SpinSite, SpinHalfFermionSite
        from autotqft.numerical.states_test import independent_schmidt
        rng = np.random.default_rng(9140)
        cases = ([SpinSite(S=1)]*4, [SpinSite(S=1.5)]*4,
                 [BosonSite(Nmax=3)]*4, [SpinHalfFermionSite()]*4,
                 [BosonSite(Nmax=n) for n in (1, 2, 3, 1, 2)])
        for sites in cases:
            dimensions = [s.dim for s in sites]
            basis = ProductBasis([((i,), 's') for i in range(len(sites))],
                [tuple(range(d)) for d in dimensions],
                [tuple(int(v) for v in s.JW.to_ndarray().diagonal().real) for s in sites])
            sectors = defaultdict(list)
            for index, ket in enumerate(itertools.product(*(range(d) for d in dimensions))):
                charge = tuple(sum((s.leg.to_qflat()[v] for s, v in zip(sites, ket))))
                sectors[charge].append(index)
            target, rows = max(sectors.items(), key=lambda item: len(item[1]))
            columns = np.zeros((math.prod(dimensions), 3), np.complex128)
            columns[rows], _ = linalg.qr(rng.normal(size=(len(rows), 3))
                                        +1j*rng.normal(size=(len(rows), 3)), mode='economic')
            states = [MPS.from_full(sites, npc.Array.from_ndarray(
                v.reshape(dimensions), [s.leg for s in sites],
                labels=[f'p{i}' for i in range(len(sites))], cutoff=0.),
                cutoff=0., unit_cell_width=len(sites)) for v in columns.T]
            seeds = rng.normal(size=(3, 4))+1j*rng.normal(size=(3, 4))
            for region in ([0, 1], list(range(0, len(sites), 2))):
                for n, reference in ((1, independent_schmidt), (2, density_entropy)):
                    with self.subTest(dimensions=dimensions, target=target, region=region, n=n):
                        result = mps_mes.minimize_entropy(states, basis, region=region, n=n,
                            initial=seeds, max_iterations=1, trunc_params=NO_DISCARD)
                        for c, attempt in zip(seeds.T, result['attempts']):
                            ray = columns@c; ray /= np.linalg.norm(ray)
                            self.assertAlmostEqual(attempt['entropy_nats'],
                                                   reference(ray, basis, region), places=10)
                        for state in result['frame']:
                            np.testing.assert_array_equal(state.get_total_charge(only_physical_legs=True), target)

    def test_saved_cut_is_an_independent_input_for_mes_and_another_cut(self):
        rng = np.random.default_rng(777)
        basis = basis_for([2]*6, fermion=True)
        rows = [i for i in range(64) if i.bit_count() == 3]
        columns = np.zeros((64, 3), np.complex128)
        columns[rows], _ = linalg.qr(rng.normal(size=(len(rows), 3))
                                    +1j*rng.normal(size=(len(rows), 3)), mode='economic')
        states = charged(columns, 6)
        original_region, later_region = [1, 3, 5], [0, 1, 4]
        seeds = rng.normal(size=(3, 4))+1j*rng.normal(size=(3, 4))
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for i, state in enumerate(states):
                cut, ordered, movement = mps.prepare_cut(state, basis, region=original_region,
                                                          trunc_params=NO_DISCARD)
                mps.save(root/f'{i}.h5', cut, ordered)
            loaded = [mps.load(root/f'{i}.h5')[0] for i in range(3)]
            for original in (original_region, later_region):
                # Later callers address the retained physical order, not the
                # previous producer's integer site positions.
                region = [ordered.factors.index(basis.factors[i]) for i in original]
                result = mps_mes.minimize_entropy(loaded, ordered, region=region,
                    initial=seeds, max_iterations=1, trunc_params=NO_DISCARD)
                for c, attempt in zip(seeds.T, result['attempts']):
                    ray = columns@c; ray /= np.linalg.norm(ray)
                    self.assertAlmostEqual(attempt['renyi2_nats'],
                                           density_entropy(ray, basis, original), places=10)
                if original == original_region:
                    self.assertTrue(all(d['adjacent_swaps'] == 0
                                        for d in result['candidate_rearrangements']))

    def test_random_complex_rays_in_seven_local_spaces_and_two_cuts(self):
        # Distinct physical labels/gradings; the independent Fock reference
        # never uses prepare_cut or the native purity cache.
        spaces = [('spin_half', 2, (1, 1)), ('hard_core_boson', 2, (1, 1)),
                  ('boson_cutoff_2', 3, (1, 1, 1)), ('spin_1', 3, (1, 1, 1)),
                  ('spin_3_2', 4, (1, 1, 1, 1)),
                  ('spinless_fermion', 2, (1, -1)),
                  ('spinful_fermion', 4, (1, -1, -1, 1))]
        for name, dimension, signs in spaces:
            basis = ProductBasis([((i,), name) for i in range(4)],
                                 [tuple(range(dimension))]*4, [signs]*4)
            support = [i for i, digits in enumerate(itertools.product(range(dimension), repeat=4))
                       if math.prod(signs[d] for d in digits) == 1]
            for seed, complex_values in itertools.product((3, 91), (False, True)):
                with self.subTest(space=name, seed=seed, complex_values=complex_values):
                    rng = np.random.default_rng(seed)
                    raw = rng.normal(size=(len(support), 3))
                    if complex_values:
                        raw = raw+1j*rng.normal(size=raw.shape)
                    orthogonal, _ = linalg.qr(raw, mode='economic')
                    columns = np.zeros((basis.dimension, 3), dtype=raw.dtype)
                    columns[support] = orthogonal
                    states = [native(v, basis) for v in columns.T]
                    seeds = rng.normal(size=(3, 3))+1j*rng.normal(size=(3, 3))
                    for region in ([0, 1], [0, 2]):
                        result = mps_mes.minimize_entropy(states, basis, region=region,
                            initial=seeds, max_iterations=1, trunc_params=NO_DISCARD)
                        for seed_column, attempt in zip(seeds.T, result['attempts']):
                            v = columns@seed_column; v /= np.linalg.norm(v)
                            self.assertAlmostEqual(attempt['renyi2_nats'], density_entropy(v, basis, region), places=10)
                        result_columns = np.column_stack([amplitudes(s) for s in result['frame']])@result['coordinates']
                        np.testing.assert_allclose(result['overlap'], result_columns.conj().T@result_columns, atol=1e-10, rtol=0)

    def test_initial_physical_rays_are_invariant_under_frame_mixing_and_scaling(self):
        rng = np.random.default_rng(319)
        basis = basis_for([2]*6, fermion=True)
        rows = [i for i in range(64) if i.bit_count() == 2]
        orthogonal, _ = linalg.qr(rng.normal(size=(len(rows), 3))+1j*rng.normal(size=(len(rows), 3)), mode='economic')
        columns = np.zeros((64, 3), np.complex128); columns[rows] = orthogonal
        physical_seeds = rng.normal(size=(3, 4))+1j*rng.normal(size=(3, 4))
        wanted = columns@physical_seeds; wanted /= np.linalg.norm(wanted, axis=0)
        region = [1, 3, 5]
        for condition in (1., 100., 1e4):
            with self.subTest(condition=condition):
                unitary, _ = linalg.qr(rng.normal(size=(3, 3))+1j*rng.normal(size=(3, 3)))
                other, _ = linalg.qr(rng.normal(size=(3, 3))+1j*rng.normal(size=(3, 3)))
                transform = unitary @ np.diag([1., condition**-.5, 1/condition]) @ other
                mixed = columns@transform
                norms = np.linalg.norm(mixed, axis=0)
                states = charged(mixed/norms, 6)
                for state, norm in zip(states, norms):
                    state.norm = norm
                result = mps_mes.minimize_entropy(states, basis, region=region,
                    initial=linalg.solve(transform, physical_seeds), max_iterations=1, trunc_params=NO_DISCARD)
                actual = np.column_stack([amplitudes(s) for s in result['frame']])@result['coordinates']
                order = result['candidate_rearrangements'][0]['factor_order']
                expected = reorder_factors(wanted, basis.dimensions, basis.parities, order)
                np.testing.assert_allclose(actual, expected, atol=1e-8, rtol=0)
                for v, attempt in zip(wanted.T, result['attempts']):
                    self.assertAlmostEqual(attempt['renyi2_nats'], density_entropy(v, basis, region), places=8)

    def test_complement_regions_preserve_entropy_of_the_same_fermionic_ray(self):
        rng = np.random.default_rng(416)
        basis = basis_for([2]*6, fermion=True)
        rows = [i for i in range(64) if i.bit_count() == 3]
        columns = np.zeros((64, 3), np.complex128)
        columns[rows], _ = linalg.qr(rng.normal(size=(len(rows), 3))+1j*rng.normal(size=(len(rows), 3)), mode='economic')
        states = charged(columns, 6)
        seeds = rng.normal(size=(3, 7))+1j*rng.normal(size=(3, 7))
        results = [mps_mes.minimize_entropy(states, basis, region=region, initial=seeds,
                    max_iterations=1, trunc_params=NO_DISCARD) for region in ([0, 2], [1, 3, 4, 5])]
        np.testing.assert_allclose([a['renyi2_nats'] for a in results[0]['attempts']],
                                   [a['renyi2_nats'] for a in results[1]['attempts']], atol=1e-11, rtol=0)

    def test_conditioned_flat_families_do_not_acquire_false_entropy_structure(self):
        basis = basis_for([2]*4)
        for difference in (1., 1e-2, 1e-4, 1e-6, 1e-7, 1e-8, 0.):
            with self.subTest(difference=difference):
                columns = np.zeros((16, 2), np.complex128)
                columns[0] = 1.; columns[8, 1] = 1j*difference
                columns /= np.linalg.norm(columns, axis=0)
                states = [native(v, basis) for v in columns.T]
                try:
                    result = mps_mes.minimize_entropy(states, basis, region=[0], starts=5)
                except ValueError as exc:
                    self.assertLessEqual(difference, 1e-7)
                    self.assertIn('numerically dependent', str(exc))
                else:
                    self.assertGreater(difference, 0.)
                    for c, attempt in zip(result['coordinates'].T, result['attempts']):
                        self.assertLess(abs(attempt['renyi2_nats']), 1e-9)
                        self.assertLess(abs(density_entropy(amplitudes(mps_mes.combine(result['frame'], c)),
                                                           result['basis'], [0])), 1e-9)

    def test_shallow_landscapes_distinguish_gradient_setting_from_entropy_accuracy(self):
        basis = basis_for([2]*4)
        for angle in (0., 1e-4, .02, .4):
            columns = np.zeros((16, 2))
            columns[0, 0] = 1.
            columns[8, 1] = math.cos(angle); columns[12, 1] = math.sin(angle)
            states = [native(v, basis) for v in columns.T]
            for gradient in (1e-8, 1e-12):
                result = mps_mes.minimize_entropy(states, basis, region=[0], starts=5,
                                                  gradient_tolerance=gradient)
                # A small gradient on a shallow surface need not specify a
                # unique ray. Qualify actual entropy, not a fabricated label.
                for c, attempt in zip(result['coordinates'].T, result['attempts']):
                    vector = np.column_stack([amplitudes(s) for s in result['frame']])@c
                    measured = density_entropy(vector, result['basis'], [0])
                    self.assertLess(abs(measured-attempt['renyi2_nats']), 1e-10)
                    self.assertGreaterEqual(measured, -1e-10)
                if gradient == 1e-12:
                    self.assertLess(min(a['renyi2_nats'] for a in result['attempts']), 1e-10)

    def test_span_coverage_is_not_invented_by_more_starts(self):
        from autotqft.lattice import interpret
        from autotqft.numerical.hamiltonian import Hamiltonian
        from autotqft.numerical.low_energy_test import edge_model, independent_edge
        h = Hamiltonian(interpret(edge_model()))
        _, columns = linalg.eigh(independent_edge(np.eye(256), (2, 2)))
        states = [native(v, h.basis) for v in columns[:, :2].T]
        result = mps_mes.minimize_entropy(states, h.basis, region=[0, 1, 4, 5], starts=32)
        self.assertEqual(len(result['frame']), 2)
        self.assertEqual(np.linalg.matrix_rank(result['coordinates'], tol=1e-10), 2)
        self.assertNotIn('complete_basis', result)


class NativeVonNeumannMES(unittest.TestCase):
    def test_direct_native_derivative_on_real_complex_and_charge_states(self):
        from autotqft.numerical.states_test import independent_schmidt
        rng = np.random.default_rng(396)
        for real in (False, True):
            for conserve in (False, True):
                basis = basis_for([2]*4, fermion=conserve)
                columns = rng.normal(size=(16, 2))
                if not real:
                    columns = columns+1j*rng.normal(size=columns.shape)
                columns[:, 1] += .7*columns[:, 0]
                if conserve:
                    columns[[i for i in range(16) if i.bit_count() != 2]] = 0
                columns /= np.linalg.norm(columns, axis=0)
                states = charged(columns, 4) if conserve else [native(v, basis) for v in columns.T]
                if conserve:
                    for i, state in enumerate(states):
                        totals = np.zeros((4, 1), int)
                        totals[0] = i+1
                        totals[-1] = state.get_total_charge()-totals[0]
                        state.gauge_total_charge(totals)
                for state, scale in zip(states, (1.7, .6)):
                    state.norm *= scale
                columns *= [1.7, .6]
                for region in ([0], [0, 2], [1, 2]):
                    with self.subTest(real=real, conserve=conserve, region=region):
                        prepared = [mps.prepare_cut(s, basis, region=region,
                                    trunc_params=NO_DISCARD)[0] for s in states]
                        evaluate = mps_mes._von_neumann_objective(
                            prepared, len(region), np.eye(2))
                        x = rng.normal(size=4)
                        value, gradient = evaluate(x)
                        def reference(y):
                            ray = columns @ (y[:2]+1j*y[2:])
                            return independent_schmidt(ray/np.linalg.norm(ray), basis, region)
                        self.assertAlmostEqual(value, reference(x), places=12)
                        step = 2e-6
                        expected = [(reference(x+step*e)-reference(x-step*e))/(2*step)
                                    for e in np.eye(4)]
                        np.testing.assert_allclose(gradient, expected, atol=2e-8, rtol=2e-7)
                for state, column in zip(states, columns.T):
                    np.testing.assert_allclose(amplitudes(state), column, atol=1e-13, rtol=1e-13)

    def test_s1_search_uses_native_objective_and_retains_incomplete_coordinates(self):
        from autotqft.numerical.states_test import independent_schmidt
        rng = np.random.default_rng(398)
        basis = basis_for([2]*4, fermion=True)
        columns = rng.normal(size=(16, 2))+1j*rng.normal(size=(16, 2))
        columns[[i for i in range(16) if i.bit_count() != 2]] = 0
        states = charged(columns, 4)
        events = []
        with patch.object(mps_mes, '_purity_tensor', side_effect=AssertionError('S2-only cache')), \
                patch.object(mps_mes, 'combine', wraps=mps_mes.combine) as combined:
            result = mps_mes.minimize_entropy(states, basis, region=[0, 2], n=1,
                trunc_params=NO_DISCARD, starts=2, max_iterations=1, observer=events.append)
        self.assertEqual(combined.call_count, len(states))  # Only the stable frame.
        self.assertEqual(result['n'], 1)
        self.assertTrue(all(not a['optimizer_success'] for a in result['attempts']))
        self.assertTrue(all('renyi2_nats' not in e for e in events))
        # Save/load ordinary frame MPS and coefficients; there is no optimizer session.
        with tempfile.TemporaryDirectory() as root, \
                patch.object(mps_mes, 'combine', wraps=mps_mes.combine) as combined:
            loaded = []
            for i, state in enumerate(result['frame']):
                path = Path(root)/f'frame-{i}.h5'
                mps.save(path, state, result['basis'])
                loaded.append(mps.load(path)[0])
            again = mps_mes.minimize_entropy(loaded, result['basis'],
                region=list(range(result['bond'])), n=1, initial=result['coordinates'])
        self.assertEqual(combined.call_count, len(states))
        self.assertTrue(all(a['optimizer_success'] for a in again['attempts']))
        self.assertGreater(sum(a['evaluations'] for a in again['attempts']), len(states))
        for c, a in zip(again['coordinates'].T, again['attempts']):
            self.assertNotIn('renyi2_nats', a)
            ray = mps_mes.combine(again['frame'], c)
            expected = independent_schmidt(amplitudes(ray)/abs(ray.norm),
                again['basis'], list(range(again['bond'])))
            self.assertAlmostEqual(a['von_neumann_nats'], expected, places=11)
            self.assertEqual(a['entropy_nats'], a['von_neumann_nats'])

    def test_nearly_dependent_flat_span_and_single_ray(self):
        basis = basis_for([2]*4)
        for delta in (.05, 1e-3, 1e-5, 1e-7):
            with self.subTest(delta=delta):
                columns = np.zeros((16, 2)); columns[0] = 1.; columns[8, 1] = delta
                states = [native(v, basis) for v in columns.T]
                cancelled = mps_mes.combine(states, [1., -1.], cutoff=0.)
                self.assertAlmostEqual(mps.entropy(cancelled, basis, region=[0], n=1)['entropy_nats'], 0., places=12)
                result = mps_mes.minimize_entropy(states, basis, region=[0], n=1, starts=3)
                # Cache only the actual stable frame; do not inverse-whiten
                # cached data from the nearly dependent original candidates.
                evaluate = mps_mes._von_neumann_objective(result['frame'], 1, np.eye(2))
                value, gradient = evaluate(np.array([1., -1., 0., 0.]))
                self.assertAlmostEqual(value, 0., places=12)
                np.testing.assert_allclose(gradient, 0., atol=1e-10)
                for a in result['attempts']:
                    self.assertAlmostEqual(a['von_neumann_nats'], 0., places=11)
                    self.assertNotIn('isolated_stationary_minimum', str(a))
        with patch.object(mps_mes, '_schmidt_coefficients', side_effect=AssertionError('No cache needed')):
            single = mps_mes.minimize_entropy(states[:1], basis, region=[0], n=1)
        self.assertEqual(len(single['attempts']), 1)
        self.assertEqual(single['attempts'][0]['iterations'], 0)

    def test_orthogonal_rays_with_nearly_coincident_schmidt_bases(self):
        # The physical frame is well conditioned even though its left Schmidt
        # union is nearly dependent. No inverse Gram or eigenvalue cutoff is safe.
        from autotqft.numerical.states_test import independent_schmidt
        basis = basis_for([2]*4)
        rng = np.random.default_rng(429)
        for delta in (.05, 1e-3, 1e-5, 1e-7):
            columns = np.zeros((16, 2), np.complex128)
            columns[0, 0] = 1.; columns[1, 1] = 1.; columns[9, 1] = 1j*delta
            columns /= np.linalg.norm(columns, axis=0)
            states = [native(v, basis) for v in columns.T]
            evaluate = mps_mes._von_neumann_objective(states, 2, np.eye(2))
            for _ in range(3):
                x = rng.normal(size=4)
                value, gradient = evaluate(x)
                def reference(y):
                    ray = columns @ (y[:2]+1j*y[2:])
                    return independent_schmidt(ray/np.linalg.norm(ray), basis, [0, 1])
                self.assertAlmostEqual(value, reference(x), places=12)
                expected = [(reference(x+2e-6*e)-reference(x-2e-6*e))/4e-6 for e in np.eye(4)]
                np.testing.assert_allclose(gradient, expected, atol=2e-9, rtol=2e-7)

    def test_default_s2_does_not_evaluate_s1(self):
        basis = basis_for([2]*4)
        states = [native(v, basis) for v in np.eye(16)[:, [0, 15]].T]
        with patch.object(mps_mes, '_von_neumann_objective', side_effect=AssertionError('S1-only')):
            default = mps_mes.minimize_entropy(states, basis, region=[0, 1], starts=2)
            explicit = mps_mes.minimize_entropy(states, basis, region=[0, 1], starts=2, n=2)
        self.assertEqual(default['attempts'], explicit['attempts'])
        np.testing.assert_array_equal(default['coordinates'], explicit['coordinates'])
        for n in (0, 3, float('nan'), True):
            with self.assertRaisesRegex(ValueError, 'Select n'):
                mps_mes.minimize_entropy(states, basis, region=[0, 1], n=n)


if __name__ == '__main__':
    unittest.main()
