"""Independent ED state coordinates, retention, entropy and native SVD recovery."""
from dataclasses import replace
import itertools
import math
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import numpy as np
from autotqft.numerical.basis import ProductBasis, reorder_factors
from autotqft.numerical import vectors



def basis_for(dimensions, parities=None):
    return ProductBasis([((i,), 'site') for i in range(len(dimensions))],
                        [tuple(range(d)) for d in dimensions],
                        parities or [(1,)*d for d in dimensions])


def independent_schmidt(column, basis, region):
    """Enumerate graded product coordinates independently of the production permutation."""
    region = sorted(region)
    rest = [i for i in range(len(basis.factors)) if i not in region]
    order = region+rest
    coefficients = np.zeros((math.prod(basis.dimensions[i] for i in region),
                             math.prod(basis.dimensions[i] for i in rest)), dtype=column.dtype)
    for amplitude, ket in zip(column, itertools.product(*(range(d) for d in basis.dimensions))):
        negative = sum(order.index(i) > order.index(j)
                       and basis.parities[i][ket[i]] == basis.parities[j][ket[j]] == -1
                       for i in range(len(ket)) for j in range(i+1, len(ket)))
        a = np.ravel_multi_index(tuple(ket[i] for i in region), tuple(basis.dimensions[i] for i in region))
        b = np.ravel_multi_index(tuple(ket[i] for i in rest), tuple(basis.dimensions[i] for i in rest))
        coefficients[a, b] = (-1)**negative*amplitude
    probabilities = np.linalg.svd(coefficients, compute_uv=False)**2
    positive = probabilities > 0
    return float(-np.dot(probabilities[positive], np.log(probabilities[positive])))


def spin_model(*, complex_action=False):
    """A small Hamiltonian fixture using only the public physical contract."""
    from autotqft.lattice.operators import standard_local_space
    doc = {'format': 'lattice-model@v2', 'id': 'state-coordinate-control',
           'units': {'energy': 'E0', 'length': 'a'},
           'lattice': {'vectors': [[1]], 'basis': [{'id': 's', 'position': [0]}]},
           'local_spaces': {'Q': standard_local_space('spin_half')}, 'assignment': {'s': 'Q'},
           'domains': {}, 'terms': [], 'reference_order': {'axes': [0], 'basis': ['s']},
           'instance': {'shape': [4], 'periodic': [True], 'parameters': {}}}
    def term(coefficient, operators):
        key = str(len(doc['terms']))
        members = {str(k): {'basis': 's', 'cell': [site]} for k, (site, _) in enumerate(operators)}
        doc['domains'][key] = {'members': list(members), 'records': [{'id': 'r', 'members': members}]}
        doc['terms'].append({'id': key, 'domain': key, 'coefficient': coefficient,
                             'operators': [['Q', op, str(k)] for k, (_, op) in enumerate(operators)]})
    for i in range(4):
        for op, denominator in [('x', 5), ('z', 13)]+([('y', 17)] if complex_action else []):
            term({'rational': [i+1, denominator]}, [(i, op)])
        term({'rational': [3, 7]}, [(i, 'z'), ((i+1) % 4, 'z')])
    return doc


class StateOperations(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def test_analytical_vectors_survive_relocation_and_measure_without_a_solve(self):
        basis = basis_for([2]*4)
        for dtype in (np.float64, np.complex128):
            with self.subTest(dtype=dtype):
                columns = np.zeros((16, 2), dtype=dtype)
                columns[[0, 15], 0] = 1/math.sqrt(2)
                columns[0, 1] = 1  # Nonorthogonal to the first column, still a valid pure state.
                producer = self.root/np.dtype(dtype).name
                producer.mkdir()
                path = producer/'state.npz'
                vectors.save(path, columns, basis)
                target = self.root/(np.dtype(dtype).name+'.npz')
                path.rename(target)
                producer.rmdir()
                saved, coordinates, indices = vectors.load(target)
                self.assertEqual(saved.dtype, dtype)
                self.assertEqual(coordinates, basis)
                np.testing.assert_array_equal(saved, columns)
                measured = vectors.entropy(saved, coordinates, region=[2, 0])
                np.testing.assert_allclose([r['entropy_nats'] for r in measured['states']],
                                           [math.log(2), 0], atol=1e-13, rtol=0)

    def test_graded_identity_and_bosonic_prefix_need_no_amplitude_copy_or_parity_scan(self):
        column = np.zeros((2**16, 1), np.float64)
        column[[0, -1], 0] = 1/math.sqrt(2)
        for graded in (False, True):
            basis = basis_for([2]*16, [(1, -1) if graded else (1, 1)]*16)
            same = reorder_factors(column, basis.dimensions, basis.parities, tuple(range(16)))
            self.assertTrue(np.shares_memory(same, column))
            np.testing.assert_array_equal(same, column)
            with patch.object(vectors.product_indices, 'digits', side_effect=AssertionError('no parity diagnostic')):
                measured = vectors.entropy(column, basis, region=[0])
            self.assertAlmostEqual(measured['states'][0]['entropy_nats'], math.log(2), places=12)

    def test_basis_extraction_does_not_depend_on_coupling_or_model_name(self):
        from copy import deepcopy
        from autotqft.lattice.model import interpret
        doc = spin_model()
        original = ProductBasis.from_model(interpret(doc))
        changed = deepcopy(doc)
        changed['id'] = 'different-display-name'
        changed['terms'] = []
        self.assertEqual(ProductBasis.from_model(interpret(changed)), original)
        changed['local_spaces']['Q']['basis']['states'].reverse()
        self.assertNotEqual(ProductBasis.from_model(interpret(changed)), original)


    def test_seven_local_spaces_and_graded_cuts_against_independent_coordinates(self):
        families = [('spinless', 2, (1, -1)), ('spinful', 4, (1, -1, -1, 1)),
                    ('hardcore_boson', 2, (1, 1)), ('finite_boson', 4, (1,)*4),
                    ('spin_half', 2, (1, 1)), ('spin_one', 3, (1,)*3),
                    ('spin_three_half', 4, (1,)*4)]
        rng = np.random.default_rng(128)
        for family, d, signs in families:
            basis = basis_for([d]*4, [signs]*4)
            column = rng.normal(size=basis.dimension)+1j*rng.normal(size=basis.dimension)
            for i, ket in enumerate(itertools.product(range(d), repeat=4)):
                if math.prod(signs[k] for k in ket) == -1:
                    column[i] = 0
            column /= np.linalg.norm(column)
            for region in ([0], [0, 2], [1, 3]):
                with self.subTest(family=family, region=region):
                    expected = independent_schmidt(column, basis, region)
                    self.assertAlmostEqual(vectors.entropy(column[:, None], basis, region=region)
                                           ['states'][0]['entropy_nats'], expected, places=12)



class EDSchmidtRecovery(unittest.TestCase):
    def test_native_backup_preserves_full_and_supported_entropy_subtraction(self):
        from scipy import linalg
        from autotqft.numerical.entanglement import entropy_subtraction

        basis = basis_for([2]*6, [(1, -1)]*6)
        support = np.array([i for i in range(64) if i.bit_count() == 3])
        rng = np.random.default_rng(672)
        native_svd = linalg.svd
        for dtype in (np.float64, np.complex128):
            states = np.zeros((64, 2), dtype)
            states[support] = rng.normal(size=(len(support), 2))
            if dtype is np.complex128:
                states[support] += 1j*rng.normal(size=(len(support), 2))
            states /= np.linalg.norm(states, axis=0)
            for columns, indices in ((states, None), (states[support], support)):
                columns.setflags(write=False)
                original = columns.copy()
                for construction in ('kitaev_preskill', 'levin_wen'):
                    with self.subTest(dtype=dtype, supported=indices is not None, construction=construction):
                        def measure():
                            return entropy_subtraction(lambda r: [s['entropy_nats'] for s in
                                vectors.entropy(columns, basis, region=r, indices=indices)['states']],
                                regions=[[0, 2], [1], [4]], construction=construction)

                        expected = measure()
                        drivers = []
                        def retry(matrix, **options):
                            drivers.append(options['lapack_driver'])
                            if options['lapack_driver'] == 'gesdd':
                                raise linalg.LinAlgError('Injected native nonconvergence')
                            return native_svd(matrix, **options)

                        with patch.object(linalg, 'svd', side_effect=retry):
                            actual = measure()
                        self.assertTrue(drivers)
                        self.assertEqual(drivers, ['gesdd', 'gesvd']*(len(drivers)//2))
                        for a, b in zip(actual['terms'], expected['terms']):
                            np.testing.assert_allclose(a['entropy_nats'], b['entropy_nats'], atol=1e-12, rtol=0)
                        np.testing.assert_allclose(actual['gamma_finite_nats'], expected['gamma_finite_nats'],
                                                   atol=1e-12, rtol=0)
                        np.testing.assert_array_equal(columns, original)

    def test_default_uses_one_native_call_and_backup_failure_is_not_hidden(self):
        from scipy import linalg
        from autotqft.numerical.schmidt import schmidt_data

        matrix = np.eye(2)/math.sqrt(2)
        with patch.object(linalg, 'svd', wraps=linalg.svd) as calls:
            self.assertAlmostEqual(schmidt_data(matrix, tolerance=1e-8)['entropy_nats'], math.log(2))
        self.assertEqual(calls.call_count, 1)
        self.assertEqual(calls.call_args.kwargs['lapack_driver'], 'gesdd')
        with patch.object(linalg, 'svd', side_effect=linalg.LinAlgError('Both native drivers failed')) as calls:
            with self.assertRaisesRegex(linalg.LinAlgError, 'Both native drivers failed'):
                schmidt_data(matrix, tolerance=1e-8)
        self.assertEqual([c.kwargs['lapack_driver'] for c in calls.call_args_list], ['gesdd', 'gesvd'])
        with patch.object(linalg, 'svd', side_effect=ValueError('Not a convergence failure')) as calls:
            with self.assertRaisesRegex(ValueError, 'Not a convergence failure'):
                schmidt_data(matrix, tolerance=1e-8)
        self.assertEqual(calls.call_count, 1)

    def test_invalid_coefficients_fail_before_native_svd(self):
        from scipy import linalg
        from autotqft.numerical.schmidt import schmidt_data, schmidt_block_data

        for matrix in (np.array([[np.nan]]), np.array([[np.inf]]), np.ones((2, 2), np.float32)):
            with self.subTest(dtype=matrix.dtype), patch.object(linalg, 'svd') as calls:
                for operation, value in ((schmidt_data, matrix), (schmidt_block_data, [matrix])):
                    with self.assertRaises(ValueError):
                        operation(value, tolerance=1e-8)
                calls.assert_not_called()


if __name__ == '__main__':
    unittest.main()
