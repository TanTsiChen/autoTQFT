"""Small ED qualification of the optional finite MPS method and contractions."""

from copy import deepcopy
import importlib.util
import itertools
import json
import math
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from scipy.linalg import eigh

from autotqft.lattice.model import interpret
from autotqft.lattice.operators import standard_local_space
from autotqft.realization import matrix_free, mps, observables
from autotqft.realization.numerical_precision import PrecisionError


MEMORY = 512*2**20
FAMILIES = ('spinless_fermion', 'spinful_fermion', 'hardcore_boson', 'boson',
            'spin_half', 'spin_one', 'spin_three_half')
OPTIONS = {'trunc_params': {'chi_max': 32, 'svd_min': 1e-14}, 'max_sweeps': 16,
           'max_E_err': 1e-12, 'max_S_err': 1e-11, 'mixer': False,
           'lanczos_params': {'N_max': 100, 'P_tol': 1e-14, 'E_tol': 1e-14},
           'P_tol_to_trunc': None}


def document(family, *, complex_action=False, n=4, shape=None, axes=None):
    shape = shape or [n]
    rank = len(shape)
    local = standard_local_space(family, **({'cutoff': 2} if family == 'boson' else {}))
    doc = {'format': 'lattice-model@v2', 'id': 'mps_control',
           'units': {'energy': 'E0', 'length': 'a'},
           'lattice': {'vectors': np.eye(rank, dtype=int).tolist(),
                       'basis': [{'id': 's', 'position': [0]*rank}]},
           'local_spaces': {'Q': local}, 'assignment': {'s': 'Q'},
           'domains': {}, 'terms': [],
           'reference_order': {'axes': axes or list(range(rank)), 'basis': ['s']},
           'instance': {'shape': shape, 'periodic': [True]*rank, 'parameters': {}}}
    for i in range(n):
        if family.startswith('spin_'):
            add(doc, {'rational': [i+1, 13]}, [('z', i)])
            add(doc, {'rational': [1, 5]}, [('x', i)])
            if complex_action:
                add(doc, {'rational': [i+1, 17]}, [('y', i)])
        elif family == 'spinful_fermion':
            for op in ('nu', 'nd'):
                add(doc, {'rational': [i-3, 11]}, [(op, i)])
            add(doc, 2, [('nu', i), ('nd', i)])
            add(doc, {'rational': [1, 7]}, [('ud', i), ('d', i)], hc=True)
        else:
            add(doc, {'rational': [i-3, 11]}, [('n', i)])
    for i in range(n):
        j = (i+1) % n
        coefficient = {'complex': [-1, {'rational': [1, 4]}]} if complex_action else -1
        if family.startswith('spin_'):
            add(doc, {'rational': [1, 2]}, [('plus', i), ('minus', j)], hc=True)
            add(doc, 1, [('z', i), ('z', j)])
        else:
            for a, ad in ([('u', 'ud'), ('d', 'dd')] if family == 'spinful_fermion'
                          else [('a', 'ad')]):
                add(doc, coefficient, [(ad, i), (a, j)], hc=True)
    return doc


def add(doc, coefficient, word, *, hc=False):
    k = len(doc['terms'])
    names = [f'm{i}' for i in range(len(word))]
    doc['domains'][f'd{k}'] = {'members': names, 'records': [{'id': 'r', 'members': {
        name: {'basis': 's', 'cell': list(map(int, np.unravel_index(site, doc['instance']['shape'])))}
        for name, (_, site) in zip(names, word)}}]}
    doc['terms'].append({'id': f't{k}', 'domain': f'd{k}', 'coefficient': coefficient,
                         'operators': [['Q', op, name] for name, (op, _) in zip(names, word)],
                         **({'hc': True} if hc else {})})


def dense(document):
    model = interpret(document)
    matrix = model.matrix(model.full_basis())
    return np.asarray(matrix, dtype=np.float64 if all(v.is_real is True for v in matrix)
                      else np.complex128)


def ket(state):
    # Deliberately small reference helper, never used by production MPS calls.
    if math.prod(site.dim for site in state.sites) > 4096:
        raise ValueError('Small reference only.')
    tensor = state.get_theta(0, state.L)
    labels = ['vL']+[f'p{i}' for i in range(state.L)]+['vR']
    return tensor.transpose(labels).to_ndarray().reshape(-1)


@unittest.skipUnless(importlib.util.find_spec('tenpy'), 'optional requirements-mps.txt')
class MPSControls(unittest.TestCase):
    def check_physical(self, doc, options=OPTIONS):
        from tenpy.algorithms.exact_diag import ExactDiag
        products, native = mps.compile_mpo(doc, memory_bytes=MEMORY)
        reference = dense(doc)
        full = ExactDiag(native)
        full.build_full_H_from_mpo()
        np.testing.assert_allclose(full.full_H.to_ndarray(), reference, atol=2e-14, rtol=2e-14)
        self.assertEqual(np.dtype(native.H_MPO.dtype), reference.dtype)
        result = mps.solve(doc, options=options, memory_bytes=MEMORY)
        self.assertEqual(np.dtype(result.state.dtype), reference.dtype)
        energies, frame = eigh(reference)
        vector = ket(result.state)
        self.assertLess(abs(result.energy-energies[0]), 2e-9)
        ground = frame[:, energies-energies[0] < 1e-9]
        self.assertLess(np.linalg.norm(vector - ground @ (ground.conj().T @ vector)), 3e-6)
        self.assertLess(np.linalg.norm(reference @ vector - result.energy*vector), 3e-6)
        ent = result.bond_entanglement()
        for i, actual in enumerate(ent['probabilities'], 1):
            left = math.prod(products.dimensions[:i])
            p = np.linalg.svd(vector.reshape(left, -1), compute_uv=False)**2
            padded = np.pad(actual, (0, len(p)-len(actual)))
            np.testing.assert_allclose(padded, p, atol=3e-12)
            entropy = -np.sum(p[p > 0]*np.log(p[p > 0]))
            self.assertLess(abs(ent['entropy'][i-1]-entropy), 3e-11)
        return result, reference

    def test_seven_spaces_real_complex_actions_states_and_words(self):
        for family, complex_action in itertools.product(FAMILIES, (False, True)):
            with self.subTest(family=family, complex=complex_action):
                doc = document(family, complex_action=complex_action, shape=[2, 2], axes=[1, 0])
                result, _ = self.check_physical(doc)
                vector = ket(result.state)
                if family.startswith('spin_'):
                    words = [[('z', 0)], [('plus', 0), ('minus', 3)],
                             [('x', 0), ('rz', 1), ('rz', 2), ('x', 3)]]
                elif family == 'spinful_fermion':
                    words = [[('ud', 3), ('u', 0)], [('u', 0), ('d', 2), ('dd', 2), ('ud', 0)],
                             [('ud', 0), ('p', 1), ('p', 2), ('u', 3)]]
                else:
                    words = [[('ad', 3), ('a', 0)], [('a', 0), ('ad', 0)],
                             [('ad', 0), ('p', 1), ('p', 2), ('a', 3)]]
                for word in words:
                    operands = [{'factor_index': i, 'operator': op} for op, i in word]
                    exact = dense(observables.product_document(result.model, operands))
                    self.assertLess(abs(result.expectation(operands, memory_bytes=MEMORY)
                                        -np.vdot(vector, exact @ vector)), 2e-12)

    def test_native_lanczos_and_passive_observation(self):
        for complex_action in (False, True):
            doc = document('spin_half', complex_action=complex_action)
            options = deepcopy(OPTIONS)
            options['diag_method'] = 'lanczos'
            messages = []
            first = mps.solve(doc, options=options, memory_bytes=MEMORY,
                              observer=lambda event: messages.append(json.loads(json.dumps(event, allow_nan=False))))
            def broken(_):
                raise OSError('observer unavailable')
            second, _ = self.check_physical(doc, options)
            failed_observer = mps.solve(doc, options=options, memory_bytes=MEMORY, observer=broken)
            np.testing.assert_allclose(ket(first.state), ket(second.state), atol=2e-12)
            np.testing.assert_allclose(ket(first.state), ket(failed_observer.state), atol=2e-12)
            self.assertIn('dmrg_sweep', [x['phase'] for x in messages])
            sweep = next(x for x in messages if x['phase'] == 'dmrg_sweep')
            for name in ('E', 'Delta_E', 'Delta_S', 'max_trunc_err', 'max_chi', 'norm_err'):
                self.assertIn(name, sweep)

    def test_insufficient_bond_warm_start_and_persistence(self):
        doc = document('spin_half')
        options = deepcopy(OPTIONS)
        options['trunc_params']['chi_max'] = 1
        poor = mps.solve(doc, options=options, memory_bytes=MEMORY)
        before = ket(poor.state).copy()
        improved = mps.solve(doc, options=OPTIONS, memory_bytes=MEMORY, initial=poor)
        reference = dense(doc)
        energies, frame = eigh(reference)
        self.assertGreater(poor.energy-energies[0], 0.1)
        self.assertLess(abs(improved.energy-energies[0]), 1e-10)
        self.assertGreater(max(poor.diagnostics['sweep_stats']['max_trunc_err']), 0.01)
        np.testing.assert_array_equal(before, ket(poor.state))
        self.assertGreater(abs(np.vdot(frame[:, 0], ket(improved.state)))**2, 1-1e-10)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'state.h5'
            improved.save(path)
            with self.assertRaises(FileExistsError):
                improved.save(path)
            with patch('tenpy.algorithms.dmrg.TwoSiteDMRGEngine', side_effect=AssertionError('no solve')):
                reopened = mps.load_result(path)
            np.testing.assert_array_equal(ket(improved.state), ket(reopened.state))
            self.assertEqual(reopened.energy, improved.energy)
            op = [{'factor_index': 1, 'operator': 'z'}]
            self.assertEqual(reopened.expectation(op, memory_bytes=MEMORY),
                             improved.expectation(op, memory_bytes=MEMORY))

    def test_stable_exact_eigenstate_can_be_an_excited_state(self):
        doc = document('spin_half')
        doc['terms'] = []
        for i in range(4):
            add(doc, -4, [('z', i), ('z', (i+1) % 4)])
            add(doc, {'rational': [1, 5]}, [('z', i)])
        metastable = mps.solve(doc, options=OPTIONS, memory_bytes=MEMORY, initial=[0]*4)
        ground = mps.solve(doc, options=OPTIONS, memory_bytes=MEMORY, initial=[1]*4)
        reference = dense(doc)
        minimum = eigh(reference, eigvals_only=True)[0]
        self.assertTrue(metastable.diagnostics['native_sweep_stable'])
        self.assertGreater(metastable.energy-minimum, 0.7)
        vector = ket(metastable.state)
        self.assertLess(np.linalg.norm(reference @ vector - metastable.energy*vector), 1e-13)
        self.assertLess(abs(ground.energy-minimum), 1e-13)

    def test_real_action_from_complex_products_and_scalar_zero(self):
        doc = document('spin_half', n=3)
        doc['terms'] = []
        doc['local_spaces']['Q']['operators']['a'] = {'matrix': [[1, {'complex': [0, 1]}],
                                                               [{'complex': [0, 1]}, 1]]}
        add(doc, 1, [('a', 0), ('a', 1)], hc=True)
        self.check_physical(doc)
        doc['terms'] = []
        doc['local_spaces']['Q']['operators']['identity'] = {'matrix': [[1, 0], [0, 1]]}
        for value in (0, 3):
            doc['terms'] = []
            add(doc, value, [('identity', 0)], hc=False)
            products, native = mps.compile_mpo(doc, memory_bytes=MEMORY)
            from tenpy.algorithms.exact_diag import ExactDiag
            full = ExactDiag(native)
            full.build_full_H_from_mpo()
            np.testing.assert_array_equal(full.full_H.to_ndarray(), value*np.eye(8))

    def test_general_spin_and_mixed_local_dimensions(self):
        doc = document('spin_half', n=3)
        doc['local_spaces']['Q'] = standard_local_space('spin', twice_spin=5)
        self.check_physical(doc)
        doc = document('spin_half', n=3)
        doc['lattice']['basis'] = [{'id': f's{i}', 'position': [{'rational': [i, 3]}]}
                                   for i in range(3)]
        doc['reference_order']['basis'] = ['s0', 's1', 's2']
        doc['local_spaces'] = {f'Q{i}': standard_local_space('spin', twice_spin=i+1)
                               for i in range(3)}
        doc['assignment'] = {f's{i}': f'Q{i}' for i in range(3)}
        doc['instance']['shape'] = [1]
        for term in doc['terms']:
            members = doc['domains'][term['domain']]['records'][0]['members']
            for operand in term['operators']:
                operand[0] = 'Q'+str(members[operand[2]]['cell'][0])
        for domain in doc['domains'].values():
            for member in domain['records'][0]['members'].values():
                member['basis'] = 's'+str(member['cell'][0])
                member['cell'] = [0]
        self.check_physical(doc)

    def test_multisite_hamiltonian_and_degenerate_ground_span(self):
        doc = document('spin_half', shape=[2, 2])
        doc['terms'] = []
        for operator in ('x', 'z'):
            add(doc, -16, [(operator, i) for i in range(4)])
        result, reference = self.check_physical(doc)
        self.assertEqual(np.count_nonzero(abs(eigh(reference, eigvals_only=True)+2) < 1e-12), 4)
        # One MPS belongs to the full ED ground span; it does not count the span.
        self.assertNotIn('ground_state_count', result.diagnostics)

    def test_two_dimensional_winding_and_open_boundaries(self):
        path = Path(__file__).resolve().parents[3]/'harness/contracts/examples/lattice-v2/square-fermion.json'
        doc = json.loads(path.read_text())
        self.check_physical(doc)
        # The existing general domain compiler omits boundary-crossing pattern
        # occurrences for OBC. Keep explicit same-geometry occurrences intact.
        doc['instance']['periodic'] = [False, False]
        for field in ('tau',):
            doc['instance']['fields'][field] = [x for x in doc['instance']['fields'][field]
                if not (x['key'][0] == 'x' and x['key'][1][0] == 2)
                and not (x['key'][0] == 'y' and x['key'][1][1] == 1)]
        self.check_physical(doc)

    def test_nonhermitian_reduced_precision_and_native_failure(self):
        doc = document('spin_half', n=3)
        with self.assertRaises(PrecisionError):
            mps.solve(doc, options=OPTIONS, memory_bytes=MEMORY,
                      initial=[np.ones(2, np.float32)]*3)
        doc['terms'] = []
        add(doc, 1, [('plus', 0)])
        with self.assertRaises(matrix_free.PhysicalCheckFailed):
            mps.compile_mpo(doc, memory_bytes=MEMORY)
        messages = []
        with patch('tenpy.algorithms.dmrg.TwoSiteDMRGEngine.run', side_effect=RuntimeError('native failure')):
            with self.assertRaisesRegex(RuntimeError, 'native failure'):
                mps.solve(document('spin_half', n=3), options=OPTIONS, memory_bytes=MEMORY,
                          observer=messages.append)
        self.assertEqual(messages[-1]['phase'], 'dmrg_failure')

    def test_mpo_does_not_require_an_addressable_full_ket(self):
        doc = document('spin_half', n=64)
        # Local fields alone suffice to test the representation boundary.
        doc['terms'] = doc['terms'][:2]
        with patch.object(type(interpret(doc)), 'full_basis', side_effect=AssertionError('no ket')):
            products, native = mps.compile_mpo(doc, memory_bytes=MEMORY)
        self.assertEqual(products.model.dimension, 2**64)
        self.assertEqual(len(native.H_MPO.sites), 64)
        with self.assertRaisesRegex(matrix_free.ReferenceUnavailable, 'addressable'):
            matrix_free.compile_hamiltonian(doc, memory_bytes=MEMORY)


if __name__ == '__main__':
    unittest.main()
