"""Complete small physical references and ordinary retained-state consumers."""

from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest

import numpy as np
from scipy.linalg import eigh
from tenpy.linalg import np_conserved as npc
from tenpy.networks.mps import MPS
from tenpy.networks.mpo import MPOGraph
from tenpy.networks.terms import TermList

from autotqft.lattice import interpret
from autotqft.numerical import hamiltonian, mps, mps_moments
from autotqft.numerical.basis import ProductBasis
from autotqft.numerical.hamiltonian_test import chain, reference, native_matrix


def native_ray(column, sites, charge):
    array = npc.Array.from_ndarray(column.reshape([s.dim for s in sites]),
        [s.leg for s in sites], labels=[f'p{i}' for i in range(len(sites))],
        qtotal=charge, cutoff=0.)
    return MPS.from_full(sites, array, cutoff=0., normalize=False, unit_cell_width=1)


def signature(state):
    return (state.norm, tuple(state.form),
            tuple(state.get_B(i, form=None).to_ndarray().tobytes() for i in range(state.L)),
            tuple(state.get_SR(i).tobytes() for i in range(state.L)))


class LocalVariance(unittest.TestCase):
    def receive(self, document, charges=None, moduli=None, target=None):
        physical = interpret(document)
        full = reference(physical)
        model, terms = hamiltonian.mpo(physical, charges=charges, moduli=moduli,
                                       return_terms=True)
        # The native term output and native MPO must both match the independent
        # exact physical interpreter; contraction agreement alone is insufficient.
        reconstructed = np.zeros_like(full)
        dimensions = [site.dim for site in model.H_MPO.sites]
        for term, coefficient in terms:
            factors = {i: model.H_MPO.sites[i].get_op(name).to_ndarray() for name, i in term}
            product = np.array([[1.]])
            for i, d in enumerate(dimensions):
                product = np.kron(product, factors.get(i, np.eye(d)))
            reconstructed += coefficient*product
        np.testing.assert_allclose(reconstructed, full, atol=2e-12, rtol=0)
        np.testing.assert_allclose(native_matrix(model), full, atol=2e-12, rtol=0)
        if charges is None:
            rows = np.arange(len(full))
        else:
            _, rows = hamiltonian.Hamiltonian(physical).sector(charges, target, moduli=moduli)
        _, vectors = eigh(full[np.ix_(rows, rows)])
        rng = np.random.default_rng(759)
        random = rng.normal(size=len(rows))+1j*rng.normal(size=len(rows))
        random /= np.linalg.norm(random)
        for column in (vectors[:, 0], vectors[:, 0]+1e-7*vectors[:, -1], 2.3*random):
            ray = np.zeros(len(full), dtype=np.complex128)
            ray[rows] = column
            state = native_ray(ray, model.H_MPO.sites, [] if target is None else target)
            original = signature(state)
            events = []
            result = mps_moments.variance(state, model.H_MPO, terms, observer=events.append)
            normalized = ray/np.linalg.norm(ray)
            energy = np.vdot(normalized, full @ normalized)
            residual = full @ normalized - energy.real*normalized
            expected = np.vdot(residual, residual)
            self.assertLess(abs(result['energy']-energy), 2e-11)
            self.assertLess(abs(result['variance']-expected), 2e-11)
            centered = model.H_MPO + MPOGraph.from_term_list(
                TermList([[('Id', 0)]], [-energy.real]), model.H_MPO.sites, 'finite',
                unit_cell_width=model.H_MPO.unit_cell_width).build_MPO()
            self.assertLess(abs(result['variance']-centered.variance(state, exp_val=0)), 2e-11)
            self.assertEqual(signature(state), original)
            returned = [e for e in events if e['phase'] == 'variance_term_return']
            self.assertEqual([e['completed'] for e in returned], list(range(1, len(terms.terms)+2)))
            self.assertEqual(result['observer_failures'], 0)
            json.dumps(events)  # Progress remains consumable by ordinary scripts.
        return model, terms, state, result

    def test_local_spaces_real_complex_and_conserved(self):
        for family, length, options in (
            ('spinless_fermion', 5, {}), ('spinful_fermion', 3, {}),
            ('hardcore_boson', 5, {}), ('boson', 3, {'cutoff': 2}),
            ('spin_half', 5, {}), ('spin_one', 3, {}),
            ('spin_three_half', 3, {}), ('spin', 2, {'twice_spin': 5})):
            for complex_ in (False, True):
                document = chain(family, length, **options)
                document['instance']['periodic'] = [True]
                if complex_:
                    document['terms'][0]['coefficient'] = {'complex': [-1, {'rational': [1, 7]}]}
                dimensions = ProductBasis.from_model(interpret(document)).dimensions
                for conserved in (False, True):
                    with self.subTest(family=family, complex=complex_, conserved=conserved):
                        charges = [list(range(d)) for d in dimensions] if conserved else None
                        target = [sum(d-1 for d in dimensions)//2] if conserved else None
                        self.receive(document, charges=charges, target=target)

    def test_mixed_charge_spin_factors_and_constant_zero(self):
        for strength in (0, 1):
            document = chain('spin_half', 4)
            document['terms'] = [dict(id=op, domain='bonds', coefficient=strength,
                operators=[['q', op, 'a'], ['q', op, 'b']]) for op in ('x', 'y', 'z')]
            for offset in (0, 3):
                with self.subTest(strength=strength, offset=offset):
                    variant = deepcopy(document)
                    variant['terms'].append(dict(id='constant', domain='sites',
                                                coefficient=offset, operators=[]))
                    self.receive(variant, [[0, 1]]*4, target=[2])

    def test_pairing_parity_and_two_charges(self):
        document = chain('spinless_fermion', 5)
        document['instance']['periodic'] = [True]
        document['terms'].append(dict(id='pair', domain='bonds', hc=True,
            coefficient={'complex': [{'rational': [1, 3]}, {'rational': [1, 7]}]},
            operators=[['q', 'ad', 'a'], ['q', 'ad', 'b']]))
        self.receive(document, [[0, 1]]*5, moduli=[2], target=[0])
        document = chain('spinful_fermion', 3)
        document['terms'].append(dict(id='down', domain='bonds', hc=True,
            coefficient={'complex': [-1, {'rational': [1, 7]}]},
            operators=[['q', 'dd', 'a'], ['q', 'd', 'b']]))
        self.receive(document, [[[0, 0], [1, 0], [0, 1], [1, 1]]]*3, target=[1, 1])

    def test_retained_state_and_failed_observer(self):
        document = chain('spin_half', 4)
        model, terms, state, expected = self.receive(document)
        with tempfile.TemporaryDirectory() as root:
            path = Path(root)/'state.h5'
            basis = ProductBasis.from_model(interpret(document))
            mps.save(path, state, basis)
            original = path.read_bytes()
            loaded, _ = mps.load(path)
            def failed_observer(event):
                raise RuntimeError('Observation unavailable')
            actual = mps_moments.variance(loaded, model.H_MPO, terms, observer=failed_observer)
            self.assertLess(abs(actual['variance']-expected['variance']), 2e-11)
            self.assertGreater(actual['observer_failures'], 0)
            self.assertEqual(path.read_bytes(), original)

    def test_invalid_terms_and_unsupported_mpo(self):
        model, terms = hamiltonian.mpo(interpret(chain('hardcore_boson', 3)), return_terms=True)
        state = MPS.from_product_state(model.H_MPO.sites, ['0', '1', '0'], dtype=np.float64,
                                      unit_cell_width=1)
        for term in ([('Id', 3)], [('Id', 1), ('Id', 0)], [('Id', 1), ('Id', 1)]):
            with self.subTest(term=term), self.assertRaisesRegex(ValueError, 'ordered, distinct'):
                mps_moments.variance(state, model.H_MPO, TermList([term]))
        model.H_MPO.explicit_plus_hc = True
        with self.assertRaisesRegex(ValueError, 'complete physical MPO'):
            mps_moments.variance(state, model.H_MPO, terms)

    def test_real_tensors_and_non_double_input(self):
        model, terms = hamiltonian.mpo(interpret(chain('hardcore_boson', 4)), return_terms=True)
        full = native_matrix(model)
        _, columns = eigh(full)
        ray = np.asarray(columns[:, 0]+.1*columns[:, -1], dtype=np.float64)
        state = native_ray(ray, model.H_MPO.sites, [])
        self.assertEqual(state.dtype, np.dtype(np.float64))
        result = mps_moments.variance(state, model.H_MPO, terms)
        ray /= np.linalg.norm(ray)
        residual = full @ ray - result['energy'].real*ray
        self.assertLess(abs(result['variance']-np.vdot(residual, residual)), 2e-11)
        with self.assertRaisesRegex(ValueError, 'requires float64'):
            mps_moments.variance(state, model.H_MPO,
                TermList(terms.terms, np.asarray(terms.strength, dtype=np.float32)))


if __name__ == '__main__':
    unittest.main()
