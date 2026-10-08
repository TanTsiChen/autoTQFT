"""Finite entropy subtraction on actual states, without research-result records."""

import math
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock

import numpy as np

from autotqft.numerical import ed, vectors
from autotqft.numerical.entanglement import entropy_subtraction
from autotqft.numerical.states_test import basis_for, independent_schmidt


class EntropySubtraction(unittest.TestCase):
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
            for path in list(producer.iterdir()):
                path.rename(root/path.name)
            producer.rmdir()
            retained, coordinates, support = vectors.load(root/'ray.npz')
            for construction in ('kitaev_preskill', 'levin_wen'):
                options = dict(regions=[[2, 0], [1], [4]], construction=construction)
                reference = entropy_subtraction(lambda r: independent_schmidt(column, basis, r), **options)
                dense = entropy_subtraction(lambda r: vectors.entropy(retained, coordinates,
                    indices=support, region=r)['states'][0]['entropy_nats'], **options)
                for value in (dense,):
                    self.assertAlmostEqual(value['gamma_finite_nats'], reference['gamma_finite_nats'], places=11)
                    np.testing.assert_allclose([t['entropy_nats'] for t in value['terms']],
                        [t['entropy_nats'] for t in reference['terms']], atol=1e-11, rtol=0)


    def test_small_hamiltonian_solve_to_finite_entropy_composition(self):
        from autotqft.lattice import interpret
        from autotqft.numerical.hamiltonian import Hamiltonian
        from autotqft.numerical.low_energy_test import edge_model, independent_edge
        model = Hamiltonian(interpret(edge_model()))
        energies, states, diagnostics = ed.solve(model.action(), 4, method='gd', residual_tolerance=1e-10)
        np.testing.assert_allclose(energies, [-8.]*4, atol=1e-9, rtol=0)
        self.assertLess(np.linalg.norm(independent_edge(states, (2, 2))-states*energies), 1e-9)
        ray = states[:, 0]
        regions = [[0, 1], [2], [5]]
        reference = entropy_subtraction(lambda r: independent_schmidt(ray, model.basis, r), regions=regions)
        value = entropy_subtraction(lambda r: vectors.entropy(ray[:, None], model.basis, region=r)['states'][0]['entropy_nats'],
                                    regions=regions)
        self.assertAlmostEqual(value['gamma_finite_nats'], reference['gamma_finite_nats'], places=10)

    def test_bad_sets_are_rejected_before_measurement_and_errors_propagate(self):
        for regions in ([[0], [0, 1], [2]], [[0, 0], [1], [2]], [[-1], [0], [1]], [[], [0], [1]]):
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
