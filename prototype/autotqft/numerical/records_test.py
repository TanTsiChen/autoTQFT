"""Native solve -> retained state -> diagnostic output, without solve replay."""

import json
import math
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from autotqft.numerical import mps, records, vectors
from autotqft.numerical.solving_test import fermion_problem, dense_mps
from autotqft.numerical.states_test import basis_for, independent_schmidt


class DiagnosticRecords(unittest.TestCase):
    def test_strict_values_preserve_components_scalars_and_nonfinite_diagnostics(self):
        matrix = np.array([[1., 2j], [-3.5j, -0.0]], dtype=np.complex128)
        original = matrix.copy()
        data = {
            'matrix': matrix, 'count': np.int64(7), 'stable': np.bool_(False),
            'undefined': np.float64(np.nan), 'bounds': (math.inf, -math.inf),
            'energy': np.float64(-1.2345678901234567), 'note': 'NaN', 'optional': None,
            'sweeps': {np.int64(0): 2, 1: 4},
        }
        decoded = json.loads(json.dumps(records.json_values(data), allow_nan=False))
        reconstructed = np.array([[complex(x['real'], x['imag']) for x in row]
                                  for row in decoded['matrix']])
        np.testing.assert_array_equal(reconstructed, matrix)
        self.assertEqual(decoded['energy'], data['energy'])
        self.assertEqual(decoded['count'], 7)
        self.assertIs(decoded['stable'], False)
        self.assertEqual(decoded['undefined'], 'NaN')
        self.assertEqual(decoded['bounds'], ['Infinity', '-Infinity'])
        self.assertEqual(decoded['sweeps'], {'0': 2, '1': 4})
        self.assertTrue(math.isnan(data['undefined']))
        np.testing.assert_array_equal(matrix, original)

    def test_unsupported_objects_and_colliding_keys_are_not_stringified(self):
        for data in ({1: 'first', '1': 'second'}, {'native': object()}, {1, 2},
                     {(0, 1): 'unsupported key'}, {math.inf: 'unsupported key'}):
            with self.subTest(data=type(data).__name__), self.assertRaises(TypeError):
                records.json_values(data)
        if np.finfo(np.longdouble).nmant > np.finfo(np.float64).nmant:
            with self.assertRaises(TypeError):
                records.json_values(np.longdouble('1.0000000000000000001'))

    def test_ed_observation_record_does_not_serialize_or_change_state_storage(self):
        basis = basis_for([2, 2])
        ray = np.array([0, 1, 1j, 0], dtype=np.complex128)/np.sqrt(2)
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary)/'state.npz'
            vectors.save(path, ray[:, None], basis)
            original = path.read_bytes()
            observation = vectors.entropy(ray[:, None], basis, region=[0])
            record = json.loads(json.dumps(records.json_values(observation), allow_nan=False))
            self.assertAlmostEqual(record['states'][0]['entropy_nats'], math.log(2), places=13)
            self.assertEqual(path.read_bytes(), original)

    def test_native_solve_output_failure_recovers_without_another_solve(self):
        from tenpy.algorithms.dmrg import TwoSiteDMRGEngine
        model, initial, basis, *_ = fermion_problem(complex_hopping=True)
        energy, state, diagnostic = mps.solve(model, initial, options={
            'max_sweeps': 2, 'mixer': True, 'trunc_params': {'chi_max': 4},
            'chi_list': {0: 2, 1: 4},
        })
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary)/'state.h5'
            mps.save(path, state, basis)
            original = path.read_bytes()
            # Actual native output, not a synthetic replacement for the solve.
            self.assertTrue(math.isinf(diagnostic['options']['max_hours']))
            with self.assertRaises((TypeError, ValueError)):
                json.dumps(diagnostic, allow_nan=False)
            with patch.object(TwoSiteDMRGEngine, 'run', side_effect=AssertionError('Solve replay')):
                loaded, coordinates = mps.load(path)
                result = json.loads(json.dumps(records.json_values({
                    'energy': energy, 'diagnostic': diagnostic,
                    'entropy': mps.entropy(loaded, coordinates, region=[0, 1]),
                }), allow_nan=False))
                self.assertAlmostEqual(result['entropy']['entropy_nats'],
                    independent_schmidt(dense_mps(state), basis, [0, 1]), places=11)
            self.assertEqual(result['energy'], energy)
            self.assertEqual(result['diagnostic']['options']['max_hours'], 'Infinity')
            self.assertEqual(result['diagnostic']['options']['chi_list'], {'0': 2, '1': 4})
            self.assertEqual(result['diagnostic']['sweep_stats']['Delta_E'][0], 'NaN')
            self.assertTrue(math.isinf(diagnostic['options']['max_hours']))
            self.assertEqual(path.read_bytes(), original)


if __name__ == '__main__':
    unittest.main()
