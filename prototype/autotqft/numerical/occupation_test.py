"""Canonical actions versus explicit finite ED/MPO occupation representations."""

from copy import deepcopy
from itertools import product
import json
from pathlib import Path
import tempfile
import unittest

import numpy as np

from autotqft.lattice import interpret, load
from autotqft.lattice.operators import standard_local_space
from autotqft.numerical import ed, mps, vectors
from autotqft.numerical.basis import ProductBasis
from autotqft.numerical.hamiltonian import Hamiltonian, mpo
from autotqft.numerical.hamiltonian_test import native_matrix


EXAMPLE = Path(__file__).resolve().parents[3]/'harness/contracts/examples/lattice-v2/ordinary-boson.json'


def small_source(length=2):
    """Open strip with canonical onsite b b† and complex hopping."""
    source = load(EXAMPLE)
    source.pop('conditions')
    source.pop('source_map')
    source['instance']['shape'] = [length, 1]
    source['instance']['periodic'] = [False, False]
    source['terms'][0]['coefficient'] = {'complex': [-1, {'rational': [1, 3]}]}
    source['terms'].append({'id': 'anti', 'domain': 'sites', 'coefficient': 1,
                           'operators': [['B', 'b0', 'site'], ['B', 'd0', 'site']]})
    return source


def physical_states(model, basis, rows):
    return [tuple(int(q) if model.spaces[name].dimension is not None else basis.states[i][q]
                  for i, (name, q) in enumerate(zip(model.assignment,
                      np.unravel_index(int(row), basis.dimensions)))) for row in rows]


class OccupationProjection(unittest.TestCase):
    def compare(self, source, occupations, charges=None):
        original = deepcopy(source)
        model = interpret(source)
        h = Hamiltonian(model, occupations=occupations)
        states = physical_states(model, h.basis, range(h.basis.dimension))
        expected = np.asarray(model.matrix(states), dtype=np.complex128)
        np.testing.assert_allclose(h.action() @ np.eye(len(states), dtype=h.dtype),
                                   expected, atol=2e-12, rtol=0)
        native = mpo(model, occupations=occupations, charges=charges)
        np.testing.assert_allclose(native_matrix(native), expected, atol=2e-12, rtol=0)
        self.assertEqual(model.document, original)
        self.assertIs(h.model, model)
        return h, native, expected

    def test_complete_same_site_words_and_complex_hopping(self):
        source = small_source()
        local = source['local_spaces']['B']['operators']
        for form in ('separate', 'expression', 'adjoint'):
            with self.subTest(form=form):
                if form == 'expression':
                    local['anti'] = {'expression': {'product': [
                        {'operator': 'b0'}, {'operator': 'd0'}]}}
                    source['terms'][-1]['operators'] = [['B', 'anti', 'site']]
                elif form == 'adjoint':
                    local['adjoint_b'] = {'expression': {'adjoint': {'operator': 'd0'}}}
                    source['terms'][-1]['operators'] = [['B', 'adjoint_b', 'site'], ['B', 'd0', 'site']]
                h, native, reference = self.compare(source, {'B': [(0,), (1,), (2,)]}, [[0, 1, 2]]*2)
                self.assertEqual(h.dtype, np.dtype(np.complex128))
                self.assertEqual(native.H_MPO.dtype, np.dtype(np.complex128))
                # n=(2,0): U*n(n-1)/2 - mu*N + sum(n+1) = 1-.5+4.
                self.assertAlmostEqual(reference[6, 6].real, 4.5)
        # The unprojected source remains usable at occupations beyond this basis.
        self.assertIn(((3,), (0,)), h.model.column(((3,), (0,))))

    def test_periodic_aliases_and_occupation_boundary_phases(self):
        source = small_source()
        source['instance']['periodic'] = [True, True]
        source['boundary'] = {'B': [{'occupation_phases_pi': [{'rational': [1, 3]}]},
                                    {'occupation_phases_pi': [{'rational': [1, 2]}]}]}
        # On the unit-width direction, hopping is a repeated-factor word with
        # different boundary windings. Reversing it exercises intermediate n+1.
        source['terms'][0]['operators'].reverse()
        self.compare(source, {'B': [(2,), (0,), (1,)]}, [[2, 0, 1]]*2)

    def test_nonrectangular_two_component_occupation_basis(self):
        source = small_source()
        local = source['local_spaces']['B']
        local['basis']['occupations'] = ['p', 'q']
        local['operators']['b1'] = json.loads(json.dumps(local['operators']['b0']).replace('"p"', '"q"'))
        local['operators']['d1'] = {'expression': {'adjoint': {'operator': 'b1'}}}
        source['terms'].append({'id': 'anti_q', 'domain': 'sites', 'coefficient': 2,
                               'operators': [['B', 'b1', 'site'], ['B', 'd1', 'site']]})
        source['terms'].append({'id': 'conversion', 'domain': 'sites', 'coefficient': 1, 'hc': True,
                               'operators': [['B', 'b0', 'site'], ['B', 'd1', 'site']]})
        retained = [(p, q) for p in range(3) for q in range(3-p)]
        h, _, _ = self.compare(source, {'B': retained}, [[sum(q) for q in retained]]*2)
        self.assertEqual(h.basis.states[0], tuple(retained))

    def test_mixed_finite_fermions_and_interleaved_boson_word(self):
        source = small_source()
        source['lattice']['basis'].append({'id': 'F', 'position': [{'rational': [1, 2]}, 0]})
        source['local_spaces']['F'] = standard_local_space('spinless_fermion')
        source['assignment']['F'] = 'F'
        source['domains']['mixed'] = {'members': ['left', 'right', 'boson'], 'patterns': [
            {'id': 'm', 'members': {'left': {'basis': 'F', 'offset': [0, 0]},
                                   'right': {'basis': 'F', 'offset': [1, 0]},
                                   'boson': {'basis': 'A', 'offset': [1, 0]}}}]}
        source['terms'].append({'id': 'mixed', 'domain': 'mixed', 'coefficient': 1, 'hc': True,
            'operators': [['B', 'b0', 'boson'], ['F', 'ad', 'left'],
                          ['B', 'd0', 'boson'], ['F', 'a', 'right']]})
        self.compare(source, {'B': [(0,), (1,), (2,)]})

    def test_nine_site_number_sector_and_complete_momentum_decomposition(self):
        model = interpret(load(EXAMPLE))
        h = Hamiltonian(model, occupations={'B': [(0,), (1,), (2,)]})
        charges = [[0, 1, 2]]*9
        action, rows = h.sector(charges, [2])
        self.assertEqual(len(rows), 45)
        states = physical_states(model, h.basis, rows)
        support = set(states)
        for state in states:
            self.assertLessEqual(set(model.column(state)), support)
        expected = np.asarray(model.matrix(states), dtype=np.float64)
        np.testing.assert_allclose(action @ np.eye(45), expected, atol=2e-12, rtol=0)
        translations = h.translations([0, 1], charges=charges, target=[2])
        eigenvalues = []
        for momentum in product(range(3), repeat=2):
            block, coordinates = translations.sector(momentum)
            actual = block @ np.eye(block.shape[0], dtype=block.dtype)
            expanded = coordinates.expand(np.eye(block.shape[0], dtype=block.dtype))
            np.testing.assert_allclose(expanded.conj().T @ expected @ expanded,
                                       actual, atol=2e-12, rtol=0)
            eigenvalues.extend(np.linalg.eigvalsh(actual))
        np.testing.assert_allclose(sorted(eigenvalues), np.linalg.eigvalsh(expected), atol=3e-12, rtol=0)

    def test_hermiticity_and_charge_checks_still_apply_to_projected_action(self):
        source = small_source()
        source['terms'] = [{'id': 'source', 'domain': 'sites', 'coefficient': 1,
                            'operators': [['B', 'b0', 'site']]}]
        occupations = {'B': [(0,), (1,), (2,)]}
        for constructor in (Hamiltonian, mpo):
            with self.subTest(constructor=constructor.__name__):
                with self.assertRaisesRegex(ValueError, 'Hermiticity'):
                    constructor(interpret(source), occupations=occupations)
        source['terms'][0]['hc'] = True
        model = interpret(source)
        h = Hamiltonian(model, occupations=occupations)
        with self.assertRaisesRegex(ValueError, 'does not conserve'):
            h.sector([[0, 1, 2]]*2, [2])
        with self.assertRaisesRegex(ValueError, 'does not conserve'):
            mpo(model, occupations=occupations, charges=[[0, 1, 2]]*2)

    def test_explicit_projection_does_not_assert_invariance(self):
        source = small_source()
        source['terms'] = [{'id': 'source', 'domain': 'sites', 'coefficient': 1, 'hc': True,
                            'operators': [['B', 'b0', 'site']]}]
        h, _, reference = self.compare(source, {'B': [(0,), (1,)]})
        self.assertEqual(reference.shape, (4, 4))
        self.assertIn(((2,), (1,)), h.model.column(((1,), (1,))))
        self.assertIsNone(h.model.dimension)

    def test_invalid_or_absent_occupation_choices(self):
        model = interpret(small_source())
        for choice in (None, {}, {'other': [(0,)]}, {'B': []}, {'B': [(0,), (0,)]},
                       {'B': [(-1,)]}, {'B': [(True,)]}, {'B': [(0.5,)]}, {'B': [(0, 1)]},
                       {'B': [0, 1, 2]}, {'B': None}):
            for constructor in (Hamiltonian, mpo):
                with self.subTest(choice=choice, constructor=constructor.__name__):
                    with self.assertRaises(ValueError):
                        constructor(model, occupations=choice)

    def test_real_solve_native_dmrg_persistence_and_entropy(self):
        from tenpy.networks.mps import MPS
        source = small_source(4)
        # A real control can share the test process with the qualified real
        # PETSc build. Complex ED/MPO arithmetic is checked independently above.
        source['terms'][0]['coefficient'] = -1
        model = interpret(source)
        occupations = {'B': [(0,), (1,), (2,)]}
        h = Hamiltonian(model, occupations=occupations)
        charges = [[0, 1, 2]]*4
        action, rows = h.sector(charges, [2])
        reference = np.asarray(model.matrix(physical_states(model, h.basis, rows)), dtype=np.float64)
        energies, exact = np.linalg.eigh(reference)
        values, columns, diagnostics = ed.solve(action, 1, residual_tolerance=1e-10, max_iterations=300)
        self.assertLess(abs(values[0]-energies[0]), 1e-9)
        self.assertLess(np.linalg.norm(action @ columns - columns*values), 1e-10)
        native = mpo(model, occupations=occupations, charges=charges)
        initial = MPS.from_product_state(native.H_MPO.sites, [1, 0, 1, 0],
                    bc='finite', dtype=np.float64, unit_cell_width=1)
        energy, state, record = mps.solve(native, initial, options={
            'mixer': True, 'max_sweeps': 16, 'max_E_err': 1e-12,
            'max_S_err': 1e-10, 'trunc_params': {'chi_max': 12, 'svd_min': 1e-14}})
        self.assertLess(abs(energy-energies[0]), 1e-9)
        self.assertEqual(record['physical_charge'], [2])
        with tempfile.TemporaryDirectory() as temp:
            vectors.save(Path(temp)/'columns.npz', columns, h.basis, indices=rows)
            mps.save(Path(temp)/'state.h5', state, h.basis)
            columns, restored_basis, restored_rows = vectors.load(Path(temp)/'columns.npz')
            restored, mps_basis = mps.load(Path(temp)/'state.h5')
            self.assertEqual(restored_basis, h.basis)
            self.assertEqual(mps_basis, h.basis)
            self.assertEqual(mps_basis, ProductBasis.from_model(model, occupations=occupations))
            expected = vectors.entropy(exact[:, :1], h.basis, region=[0, 1], indices=rows)['states'][0]['entropy_nats']
            observed = vectors.entropy(columns, restored_basis, region=[0, 1], indices=restored_rows)['states'][0]['entropy_nats']
            measured = mps.entropy(restored, mps_basis, region=[0, 1])['entropy_nats']
            self.assertLess(abs(observed-expected), 1e-8)
            self.assertLess(abs(measured-expected), 1e-8)


if __name__ == '__main__':
    unittest.main()
