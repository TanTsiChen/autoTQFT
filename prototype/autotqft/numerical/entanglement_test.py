"""Finite entropy subtraction on actual states, without research-result records."""

import math
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock

import numpy as np

from autotqft.numerical import ed, mps, vectors
from autotqft.numerical.entanglement import entropy_subtraction
from autotqft.numerical.states_test import basis_for, independent_schmidt, native


class EntropySubtraction(unittest.TestCase):
    def test_contractible_toric_window_through_ed_and_native_mps(self):
        from autotqft.lattice.geometry import Geometry
        from autotqft.numerical.basis import ProductBasis, reorder_factors
        geometry = Geometry({'vectors': [[1, 0], [0, 1]], 'basis': [
            {'id': 'h', 'position': [.5, 0]}, {'id': 'v', 'position': [0, .5]}]},
            {'shape': [3, 3], 'periodic': [True, True]})
        basis = ProductBasis(geometry.factors, [(0, 1)]*18, [(1, 1)]*18)
        # Independent exact star-group orbit, with fixed noncontractible Z loops.
        support = {0}
        for x in range(3):
            for y in range(3):
                edges = [((x,y),'h'), (((x-1)%3,y),'h'),
                         ((x,y),'v'), ((x,(y-1)%3),'v')]
                star = sum(1 << (17-geometry.index[f]) for f in edges)
                support |= {i ^ star for i in support}
        ray = np.zeros(2**18, np.float64)
        ray[list(support)] = 1/math.sqrt(len(support))
        windows = [[[.25,1.25],[.25,1.25]], [[1.25,2.25],[.25,1.25]],
                   [[.25,2.25],[1.25,2.25]]]
        regions = [geometry.window(b)['factor_indices'] for b in windows]
        observed = entropy_subtraction(lambda r:
            vectors.entropy(ray[:,None], basis, region=r)['states'][0]['entropy_nats'], regions=regions)
        expected_bits = [2, 2, 4, 4, 6, 5, 6]
        np.testing.assert_allclose([t['entropy_nats'] for t in observed['terms']],
                                   np.array(expected_bits)*math.log(2), atol=2e-12, rtol=0)
        self.assertAlmostEqual(observed['gamma_finite_nats'], math.log(2), places=11)
        state = native(ray, basis)
        tensor = entropy_subtraction(lambda r:
            mps.entropy(state, basis, region=r)['entropy_nats'], regions=regions)
        np.testing.assert_allclose([t['entropy_nats'] for t in tensor['terms']],
                                   np.array(expected_bits)*math.log(2), atol=2e-11, rtol=0)
        # Same physical partition, different periodic image and tensor order.
        order = list(reversed(range(18)))
        moved = reorder_factors(ray[:,None], basis.dimensions, basis.parities, order)
        changed = ProductBasis([basis.factors[i] for i in order],
                               [basis.states[i] for i in order], [basis.parities[i] for i in order])
        shifted = [geometry.window([[lo+3,hi+3] for lo,hi in b]) for b in windows]
        physical = [[geometry.factors[i] for i in b['factor_indices']] for b in shifted]
        self.assertEqual([list(basis.indices(f)) for f in physical], regions)
        result = entropy_subtraction(lambda r:
            vectors.entropy(moved, changed, region=r)['states'][0]['entropy_nats'],
            regions=[list(changed.indices(f)) for f in physical])
        self.assertAlmostEqual(result['gamma_finite_nats'], math.log(2), places=11)
        # A wrapping construction can accidentally give the SAME scalar.
        # Correct entropy cannot certify the disk premise from that agreement.
        wrapped = [[[.25,1.75],[.25,1.25]], [[1.75,3.25],[.25,1.25]],
                   [[.25,3.25],[1.25,2.25]]]
        parent = geometry.window([[.25,3.25],[.25,2.25]])
        self.assertEqual(parent['periodic_full_axes'], [0])
        result = entropy_subtraction(lambda r:
            vectors.entropy(ray[:,None], basis, region=r)['states'][0]['entropy_nats'],
            regions=[geometry.window(b)['factor_indices'] for b in wrapped])
        self.assertAlmostEqual(result['gamma_finite_nats'], math.log(2), places=11)

    def test_lifted_lw_annulus_against_exact_toric_rank_entropies(self):
        from itertools import product
        from autotqft.lattice.geometry import Geometry
        geometry = Geometry({'vectors': [[1,0],[0,1]], 'basis': [
            {'id':'h','position':[.5,0]}, {'id':'v','position':[0,.5]}]},
            {'shape':[4,4],'periodic':[True,True]})
        # Independent uniform binary-linear-code formula:
        # S(A)/log(2) = rank(G_A) + rank(G_notA) - rank(G).
        # This larger geometry needs no exponential many-body vector.
        def rank(rows):
            pivots = {}
            for row in rows:
                while row:
                    bit = row.bit_length()-1
                    if bit in pivots:
                        row ^= pivots[bit]
                    else:
                        pivots[bit] = row
                        break
            return len(pivots)
        stars = []
        for x,y in product(range(4),repeat=2):
            edges = [((x,y),'h'), (((x-1)%4,y),'h'), ((x,y),'v'), ((x,(y-1)%4),'v')]
            stars.append(sum(1 << geometry.index[f] for f in edges))
        def entropy(region):
            selected = sum(1 << i for i in region)
            complement = ((1 << 32)-1)^selected
            return float(rank([s & selected for s in stars])+
                         rank([s & complement for s in stars])-rank(stars))*math.log(2)
        window = lambda b: geometry.window(b)['factor_indices']
        regions = [window([[.25,1.25],[.25,3.25]]),
                   window([[1.25,2.25],[.25,1.25]])+window([[1.25,2.25],[2.25,3.25]]),
                   window([[2.25,3.25],[.25,3.25]])]
        self.assertEqual([len(r) for r in regions], [6,4,6])
        self.assertEqual(geometry.window([[.25,3.25],[.25,3.25]])['periodic_full_axes'], [])
        result = entropy_subtraction(entropy,regions=regions,construction='levin_wen')
        self.assertAlmostEqual(result['gamma_finite_nats'],math.log(2),places=12)

    def test_torus_entropy_contrast_does_not_certify_intrinsic_order(self):
        # Locally distinguishable conventional ferromagnetic rays also give
        # log(2) contrast on a noncontractible band. The scalar is not a TEE
        # classifier even though both ED and native contractions are exact.
        from autotqft.lattice.geometry import Geometry
        geometry = Geometry({'vectors': [[1, 0], [0, 1]],
                             'basis': [{'id': 's', 'position': [0, 0]}]},
                            {'shape': [3, 3], 'periodic': [True, True]})
        region = geometry.torus_band([1,0])['factor_indices']
        basis = basis_for([2]*9)
        down, up = np.eye(512)[:,0], np.eye(512)[:,-1]
        cat = (up+down)/math.sqrt(2)
        values = vectors.entropy(np.column_stack([down,up,cat]), basis, region=region)
        np.testing.assert_allclose([v['renyi2_nats'] for v in values['states']],
                                   [0.,0.,math.log(2)], atol=1e-12, rtol=0)
        for ray, expected in [(down,0.),(cat,math.log(2))]:
            measured = mps.entropy(native(ray,basis),basis,region=region,n=2)
            self.assertAlmostEqual(measured['entropy_nats'],expected,places=11)

    def test_signed_analytical_controls_including_positive_short_range_value(self):
        basis = basis_for([2]*4)
        product = np.eye(16, dtype=np.float64)[:, 0]
        ghz = np.zeros(16); ghz[[0, 15]] = 1/math.sqrt(2)
        bits = (np.arange(16)[:, None] >> np.arange(3, -1, -1)) & 1
        phase = np.sum(bits[:, :-1]*bits[:, 1:], axis=1) % 2
        cluster = (1-2*phase)/4.
        # Distinct pure rays need not be orthogonal. A positive microscopic
        # subtraction from this short-range cluster is not a phase conclusion.
        columns = np.column_stack((product, ghz, cluster))
        values = entropy_subtraction(lambda r: [v['entropy_nats'] for v in
            vectors.entropy(columns, basis, region=r)['states']], regions=[[0], [1], [2]])
        np.testing.assert_allclose(values['gamma_finite_nats'],
                                   [0., -math.log(2), math.log(2)], atol=1e-13, rtol=0)
        for i, ray in enumerate(columns.T):
            state = native(ray.astype(np.complex128), basis)
            actual = entropy_subtraction(lambda r: mps.entropy(state, basis, region=r)['entropy_nats'],
                                         regions=[[0], [1], [2]])
            self.assertAlmostEqual(actual['gamma_finite_nats'], values['gamma_finite_nats'][i], places=12)

    def test_lw_factor_and_regions_against_an_independent_entropy_expression(self):
        basis = basis_for([3]*4)
        # Absolutely maximally entangled four-qutrit ray: one-site entropy
        # log(3), two-site entropy 2log(3). This is a finite arithmetic control.
        column = np.zeros(81, np.float64)
        for i in range(3):
            for j in range(3):
                column[np.ravel_multi_index((i, j, (i+j)%3, (i+2*j)%3), (3,)*4)] = 1/3
        calls = []
        def entropy(region):
            calls.append(region)
            return independent_schmidt(column, basis, region)
        result = entropy_subtraction(entropy, regions=[[0], [1], [2]], construction='levin_wen')
        self.assertAlmostEqual(result['gamma_finite_nats'], math.log(3), places=12)
        self.assertEqual(calls, [[0, 1], [1, 2], [1], [0, 1, 2]])

    def test_detached_complex_fermion_data_compose_with_both_subtractions(self):
        basis = basis_for([2]*6, [(1, -1)]*6)
        rng = np.random.default_rng(229)
        column = rng.normal(size=64)+1j*rng.normal(size=64)
        column[[i for i in range(64) if i.bit_count() != 3]] = 0.
        column /= np.linalg.norm(column)
        indices = np.flatnonzero(column)
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            producer = root/'producer'; producer.mkdir()
            vectors.save(producer/'ray.npz', column[indices, None], basis, indices=indices)
            mps.save(producer/'ray.h5', native(column, basis), basis)
            for path in list(producer.iterdir()):
                path.rename(root/path.name)
            producer.rmdir()
            retained, coordinates, support = vectors.load(root/'ray.npz')
            state, mb = mps.load(root/'ray.h5')
            for construction in ('kitaev_preskill', 'levin_wen'):
                options = dict(regions=[np.array([2, 0], dtype=np.int64),
                                        np.array([1], dtype=np.uint64), [np.int32(4)]],
                               construction=construction)
                reference = entropy_subtraction(lambda r: independent_schmidt(column, basis, r), **options)
                dense = entropy_subtraction(lambda r: vectors.entropy(retained, coordinates,
                    indices=support, region=r)['states'][0]['entropy_nats'], **options)
                tensor = entropy_subtraction(lambda r: mps.entropy(state, mb, region=r)['entropy_nats'], **options)
                for value in (dense, tensor):
                    self.assertAlmostEqual(value['gamma_finite_nats'], reference['gamma_finite_nats'], places=11)
                    np.testing.assert_allclose([t['entropy_nats'] for t in value['terms']],
                        [t['entropy_nats'] for t in reference['terms']], atol=1e-11, rtol=0)

    def test_native_cut_refinement_retains_every_term_and_the_original_state(self):
        from tenpy.networks.mps import MPS
        from tenpy.networks.site import SpinHalfSite
        state = MPS.from_singlets(SpinHalfSite(conserve=None), 12,
                                 [(i, i+1) for i in range(0, 12, 2)], unit_cell_width=12)
        basis = basis_for([2]*12)
        before = [b.to_ndarray().copy() for b in state._B]
        values = []
        for cap in (2, 64):
            records = []
            def entropy(region):
                result = mps.entropy(state, basis, region=region, method='swap', trunc_params={'chi_max': cap})
                records.append(result)
                return result['entropy_nats']
            value = entropy_subtraction(entropy, regions=[[0, 2], [4, 6], [8, 10]])
            self.assertEqual(len(records), 7)
            values.append(value)
        # Constituent errors can cancel in the subtraction. The raw terms
        # remain necessary even when the final finite value happens to agree.
        self.assertGreater(max(abs(a['entropy_nats']-b['entropy_nats'])
            for a, b in zip(values[0]['terms'], values[-1]['terms'])), .1)
        self.assertAlmostEqual(values[-1]['gamma_finite_nats'], 0., places=11)
        for term in values[-1]['terms']:
            self.assertAlmostEqual(term['entropy_nats'], len(term['region'])*math.log(2), places=11)
        for previous, current in zip(before, state._B):
            np.testing.assert_array_equal(previous, current.to_ndarray())

    def test_chain_bond_starting_cap_can_be_refined_for_retained_finite_tee(self):
        from tenpy.networks.mps import MPS
        from tenpy.networks.site import SpinHalfSite
        state = MPS.from_singlets(SpinHalfSite(conserve=None), 14,
                                 [(i,i+1) for i in range(0,14,2)], unit_cell_width=14)
        basis = basis_for([2]*14)
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)/'pairs.h5'
            mps.save(path, state, basis)
            retained, coordinates = mps.load(path)
            before = [b.to_ndarray().copy() for b in retained._B]
            for construction in ('kitaev_preskill', 'levin_wen'):
                values = []
                for options in (None, {'chi_max': None}):
                    records = []
                    def entropy(region):
                        result = mps.entropy(retained, coordinates, region=region, method='swap',
                                             trunc_params=options)
                        records.append(result)
                        return result['entropy_nats']
                    result = entropy_subtraction(entropy, regions=[[0,2,4], [6,8], [10,12]],
                                                 construction=construction)
                    values.append(result)
                    if options is None:
                        self.assertTrue(all(r['rearrangement']['trunc_params']['chi_max'] == 2
                                            for r in records))
                        self.assertGreater(max(r['rearrangement']['discarded_weight_sum'] for r in records), .1)
                    else:
                        self.assertAlmostEqual(result['gamma_finite_nats'], 0., places=11)
                        for term in result['terms']:
                            self.assertAlmostEqual(term['entropy_nats'], len(term['region'])*math.log(2), places=11)
                # Inspect constituents even if their errors cancel in gamma.
                self.assertGreater(max(abs(a['entropy_nats']-b['entropy_nats'])
                                       for a,b in zip(values[0]['terms'], values[1]['terms'])), .1)
            for original, current in zip(before, retained._B):
                np.testing.assert_array_equal(original, current.to_ndarray())

    def test_small_hamiltonian_solve_to_finite_vector_and_mps_composition(self):
        from autotqft.lattice import interpret
        from autotqft.numerical.hamiltonian import Hamiltonian
        from autotqft.numerical.low_energy_test import edge_model, independent_edge
        model = Hamiltonian(interpret(edge_model()))
        energies, states, diagnostics = ed.solve(model.action(), 4, method='gd', residual_tolerance=1e-10)
        np.testing.assert_allclose(energies, [-8.]*4, atol=1e-9, rtol=0)
        self.assertLess(np.linalg.norm(independent_edge(states, (2, 2))-states*energies), 1e-9)
        ray = states[:, 0]
        state = native(ray, model.basis)
        regions = [[0, 1], [2], [5]]
        reference = entropy_subtraction(lambda r: independent_schmidt(ray, model.basis, r), regions=regions)
        value = entropy_subtraction(lambda r: mps.entropy(state, model.basis, region=r)['entropy_nats'],
                                    regions=regions)
        self.assertAlmostEqual(value['gamma_finite_nats'], reference['gamma_finite_nats'], places=10)

    def test_bad_sets_are_rejected_before_measurement_and_errors_propagate(self):
        for regions in ([[0], [0, 1], [2]], [[0, 0], [1], [2]], [[-1], [0], [1]],
                        [[], [0], [1]], [[False], [1], [2]], [[np.bool_(False)], [1], [2]],
                        [[0.], [1], [2]], [['0'], [1], [2]]):
            entropy = Mock(return_value=0.)
            with self.subTest(regions=regions), self.assertRaises(ValueError):
                entropy_subtraction(entropy, regions=regions)
            entropy.assert_not_called()
        with self.assertRaisesRegex(RuntimeError, 'native failure'):
            entropy_subtraction(Mock(side_effect=RuntimeError('native failure')), regions=[[0], [1], [2]])
        for values in ([0., [0.]], [np.float32(0.)], [float('nan')], [0.+0.j]):
            with self.subTest(values=values), self.assertRaises(ValueError):
                entropy_subtraction(Mock(side_effect=values), regions=[[0], [1], [2]])


if __name__ == '__main__':
    unittest.main()
