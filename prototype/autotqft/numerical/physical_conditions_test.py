"""Physical scope through transport, exact blocks and native ED/DMRG consumers."""

from copy import deepcopy
from pathlib import Path
import json
import math
import subprocess
import sys
import tempfile
import unittest

import numpy as np
from scipy.linalg import eigh

from autotqft.lattice import interpret, load
from autotqft.lattice.expressions import DefinitionError
from autotqft.lattice.numerical_input import prepare_numerical_study
from autotqft.lattice.physical_conditions import describe_conditions, resolve_charges
from autotqft.lattice.physical_conditions_test import square, pair_conditions
from autotqft.numerical.hamiltonian import Hamiltonian, mpo
from autotqft.numerical.hamiltonian_test import chain, native_matrix, reference
from autotqft.numerical import vectors


ROOT = Path(__file__).resolve().parents[3]


def number(value, *, modulus=1):
    return {'charges': [{'sum': {'q': 'n'}, 'value': value, 'modulus': modulus}]}


def square_spin(shape):
    source = chain('spin_half')
    source['lattice'] = {'vectors': [[1, 0], [0, 1]],
                         'basis': [{'id': 's', 'position': [0, 0]}]}
    source['domains']['sites']['patterns'][0]['members']['a']['offset'] = [0, 0]
    source['domains']['bonds']['patterns'] = [
        {'id': name, 'members': {'a': {'basis': 's', 'offset': [0, 0]},
                                'b': {'basis': 's', 'offset': offset}}}
        for name, offset in (('x', [1, 0]), ('y', [0, 1]))]
    source['instance'] = {'shape': shape, 'periodic': [True, True]}
    source['local_spaces']['q']['operators']['nup'] = {'matrix': [[1, 0], [0, 0]]}
    return source


class LocalPhysicalConditions(unittest.TestCase):
    def test_two_dimensional_blocks_match_independent_spin_and_jw_matrices(self):
        for height in (2, 3):
            for fermion in (False, True):
                with self.subTest(height=height, fermion=fermion):
                    source = square((2, height), fermion=fermion)
                    source['domains']['vertical'] = {
                        'members': ['a', 'b'],
                        'patterns': [deepcopy(source['domains']['bonds']['patterns'][1])],
                        'anchors': [[0, y] for y in range(height)]}
                    source['domains']['bonds']['patterns'] = source['domains']['bonds']['patterns'][:1]
                    source['terms'].append({'id': 'vertical-density', 'domain': 'vertical',
                        'coefficient': {'rational': [1, 3]},
                        'operators': [['q', 'n', 'a'], ['q', 'n', 'b']]})
                    packet = prepare_numerical_study(source, pair_conditions())
                    model = interpret(packet['model'])
                    hamiltonian = Hamiltonian(model)
                    action, rows = hamiltonian.sector(**resolve_charges(model, packet['physical_conditions']))
                    count = 2*height
                    # Independent tensor/Jordan-Wigner reference, including
                    # the two directed x bonds per periodic two-site row.
                    lowering = []
                    for site in range(count):
                        op = np.ones((1, 1), dtype=np.float64)
                        for i in range(count):
                            factor = ([[0, 1], [0, 0]] if i == site else
                                      np.diag([1, -1]) if fermion and i < site else np.eye(2))
                            op = np.kron(op, factor)
                        lowering.append(op)
                    density = [a.T @ a for a in lowering]
                    full = -4*sum(density)
                    for y in range(height):
                        a, b = lowering[2*y:2*y+2]
                        full -= 2*(a.T @ b+b.T @ a)
                        full += density[2*y] @ density[2*((y+1) % height)]/3
                    expected_rows = [index for index in range(2**count)
                        if all(((index >> (count-2*y-1)) & 1)+
                               ((index >> (count-2*y-2)) & 1) == 1 for y in range(height))]
                    np.testing.assert_array_equal(rows, expected_rows)
                    block = full[np.ix_(expected_rows, expected_rows)]
                    np.testing.assert_allclose(action @ np.eye(len(rows)), block, rtol=0, atol=2e-14)
                    energies, states = np.linalg.eigh(action @ np.eye(len(rows)))
                    np.testing.assert_allclose(energies, np.linalg.eigvalsh(block), rtol=0, atol=2e-14)
                    embedding = np.zeros((2**count, 1)); embedding[expected_rows] = states[:, :1]
                    self.assertLess(np.linalg.norm(full @ embedding-energies[0]*embedding), 3e-14)
                    with tempfile.TemporaryDirectory() as directory:
                        path = Path(directory)/'states.npz'
                        vectors.save(path, states[:, :1], hamiltonian.basis, indices=rows)
                        restored, basis, indices = vectors.load(path)
                        self.assertEqual(basis, hamiltonian.basis)
                        np.testing.assert_array_equal(indices, expected_rows)
                        measured = vectors.entropy(restored, basis, indices=indices, region=[0])
                    # A cut through a physical row has nonzero entanglement.
                    # Treating the constrained space as new sites changes it.
                    probabilities = np.linalg.svd(embedding.reshape(2, -1), compute_uv=False)**2
                    expected_entropy = -sum(p*np.log(p) for p in probabilities if p > 0)
                    self.assertGreater(expected_entropy, 0.5)
                    self.assertAlmostEqual(measured['states'][0]['entropy_nats'], expected_entropy, places=13)

    def test_nonconservation_and_empty_intersection_remain_numerical_questions(self):
        source = square()
        packet = prepare_numerical_study(source, pair_conditions())
        model = interpret(packet['model'])
        hamiltonian = Hamiltonian(model)
        with self.assertRaisesRegex(ValueError, 'does not conserve'):
            hamiltonian.sector(**resolve_charges(model, packet['physical_conditions']))
        # Global half filling is conserved, but it is a different question.
        global_packet = prepare_numerical_study(source, number(2))
        global_model = interpret(global_packet['model'])
        self.assertEqual(len(Hamiltonian(global_model).sector(**resolve_charges(
            global_model, global_packet['physical_conditions']))[1]), 6)
        source['terms'] = source['terms'][:1]
        impossible = pair_conditions(); impossible['charges'] += number(0)['charges']
        packet = prepare_numerical_study(source, impossible)
        model = interpret(packet['model'])
        with self.assertRaisesRegex(ValueError, 'empty'):
            Hamiltonian(model).sector(**resolve_charges(model, packet['physical_conditions']))


class PhysicalConditions(unittest.TestCase):
    def test_two_dimensional_spin_scope_preserves_explicit_identity_cycles(self):
        conditions = {'charges': [{'sum': {'q': 'z'}, 'value': {'multiply': [
            {'rational': [-1, 6]}, {'extent': 0}, {'extent': 1}]}}]}
        occupation = {'charges': [{'sum': {'q': 'nup'}, 'value': {'multiply': [
            {'rational': [1, 3]}, {'extent': 0}, {'extent': 1}]}}]}
        identity = {'unitary': [[1, 0], [0, 1]]}
        for shape, target, dimension in (([3, 3], -3, 84), ([3, 4], -4, 495), ([4, 3], -4, 495)):
            with self.subTest(shape=shape):
                source = square_spin(shape)
                plain = interpret(source)
                expected, expected_rows = Hamiltonian(plain).sector(**resolve_charges(plain, conditions))
                source['boundary'] = {'q': [identity, identity]}
                packet = prepare_numerical_study(source, conditions)
                model = interpret(packet['model'])
                charges = resolve_charges(model, packet['physical_conditions'])
                self.assertEqual(charges['target'], [target])
                self.assertEqual(charges['charges'][0], [[1], [-1]])
                action, rows = Hamiltonian(model).sector(**charges)
                self.assertEqual(len(rows), dimension)
                np.testing.assert_array_equal(rows, expected_rows)
                probes = np.random.default_rng(24).normal(size=(dimension, 3))
                np.testing.assert_array_equal(action @ probes, expected @ probes)
                # Equivalent occupation wording changes native charge units,
                # not the physical support or the Hamiltonian.
                other = prepare_numerical_study(source, occupation)
                other_model = interpret(other['model'])
                _, other_rows = Hamiltonian(other_model).sector(**resolve_charges(other_model, other['physical_conditions']))
                np.testing.assert_array_equal(rows, other_rows)
                self.assertEqual(prepare_numerical_study(packet['model'], packet['physical_conditions']), packet)
                self.assertIn('physical restrictions', describe_conditions(model, packet['physical_conditions']))
        source['instance']['shape'] = [4, 4]
        with self.assertRaisesRegex(DefinitionError, 'do not round'):
            prepare_numerical_study(source, conditions)

    def test_boundary_transport_does_not_replace_local_charge_or_its_conservation_check(self):
        conditions = {'charges': [{'sum': {'q': 'z'}, 'value': {'rational': [-3, 2]}}]}
        for cycle, conserved in (([[1, 0], [0, -1]], True), ([[0, 1], [1, 0]], False)):
            with self.subTest(cycle=cycle):
                source = square_spin([3, 3])
                source['boundary'] = {'q': [{'unitary': cycle}, {'unitary': [[1, 0], [0, 1]]}]}
                packet = prepare_numerical_study(source, conditions)
                model = interpret(packet['model'])
                charges = resolve_charges(model, packet['physical_conditions'])
                self.assertEqual(charges['charges'][0], [[1], [-1]])
                self.assertEqual(charges['target'], [-3])
                if conserved:
                    _, rows = Hamiltonian(model).sector(**charges)
                    self.assertEqual(len(rows), 84)
                else:
                    with self.assertRaises(ValueError):
                        Hamiltonian(model).sector(**charges)
                    with self.assertRaises(ValueError):
                        mpo(model, charges=charges['charges'], moduli=charges['moduli'])

    def test_joint_transport_references_params_operators_and_retains_scope(self):
        source = chain(length=6)
        source['id'] = 'withheld-model-name'
        source['instance']['parameters'] = {'chemical_potential': 3, 'density': {'rational': [1, 3]}}
        source['terms'][1]['coefficient'] = {'parameter': 'chemical_potential'}
        source['conditions'] = [{'equal': [{'parameter': 'chemical_potential'}, 3]}]
        conditions = number({'multiply': [{'parameter': 'density'}, {'extent': 0}]})
        saved = deepcopy((source, conditions))
        packet = prepare_numerical_study(source, conditions)
        self.assertEqual((source, conditions), saved)
        text = json.dumps(packet)
        for hidden in ('withheld-model-name', 'chemical_potential', 'density'):
            self.assertNotIn(hidden, text)
        after = interpret(packet['model'])
        self.assertEqual(resolve_charges(after, packet['physical_conditions']),
                         resolve_charges(interpret(source), conditions))
        self.assertIn('= 2.', describe_conditions(after, packet['physical_conditions']))
        np.testing.assert_array_equal(reference(after), reference(interpret(source)))
        self.assertEqual(prepare_numerical_study(packet['model'], packet['physical_conditions']), packet)
        changed = deepcopy(packet['model']); changed['instance']['parameters']['p0'] = 4
        with self.assertRaises(DefinitionError):
            interpret(changed)

    def test_cell_filling_is_not_site_filling_and_is_not_rounded(self):
        source = load(ROOT/'harness/contracts/examples/lattice-v2/binary-cell.json')
        conditions = {'charges': [{'sum': {'Q': 'n'},
            'value': {'multiply': [{'rational': [1, 3]}, {'extent': 0}]}}]}
        for cells, particles in ((3, 1), (6, 2)):
            source['instance']['shape'] = [cells, 1]
            packet = prepare_numerical_study(source, conditions)
            model = interpret(packet['model'])
            self.assertEqual(len(model.assignment), 2*cells)
            self.assertEqual(resolve_charges(model, packet['physical_conditions'])['target'], [particles])
        source['instance']['shape'] = [4, 1]
        with self.assertRaisesRegex(DefinitionError, 'do not round'):
            prepare_numerical_study(source, conditions)

    def test_simultaneous_component_numbers_and_rational_spin(self):
        source = chain('spinful_fermion', length=2)
        conditions = {'charges': [{'sum': {'q': op}, 'value': target}
                                  for op, target in (('nu', 1), ('nd', 0))]}
        model = interpret(source)
        resolved = resolve_charges(model, conditions)
        _, rows = Hamiltonian(model).sector(**resolved)
        self.assertEqual(len(rows), 2)
        self.assertEqual(resolved['target'], [1, 0])
        spin = interpret(chain('spin_half', length=3))
        resolved = resolve_charges(spin, {'charges': [{'sum': {'q': 'z'}, 'value': {'rational': [1, 2]}}]})
        self.assertEqual(resolved['charges'][0], [[1], [-1]])
        self.assertEqual(resolved['target'], [1])
        _, rows = Hamiltonian(spin).sector(**resolved)
        self.assertEqual(len(rows), 3)

    def test_no_restriction_is_distinct_from_fixed_zero(self):
        source = chain(length=4)
        source['instance']['parameters'] = {'N': 2}
        model = interpret(source)
        self.assertIsNone(resolve_charges(model, {'charges': []}))
        self.assertIn('unrestricted', describe_conditions(model, {'charges': []}))
        _, rows = Hamiltonian(model).sector(**resolve_charges(model, number(0)))
        self.assertEqual(rows.tolist(), [0])
        with self.assertRaisesRegex(ValueError, 'empty'):
            Hamiltonian(model).sector(**resolve_charges(model, number(5)))

    def test_charge_claim_does_not_silently_project_pairing_hamiltonian(self):
        source = chain(length=4)
        source['terms'].append({'id': 'pair', 'domain': 'bonds', 'coefficient': {'rational': [1, 5]},
            'operators': [['q', 'ad', 'a'], ['q', 'ad', 'b']], 'hc': True})
        model = interpret(source)
        additive = resolve_charges(model, number(2))
        with self.assertRaises(ValueError):
            Hamiltonian(model).sector(**additive)
        with self.assertRaises(ValueError):
            mpo(model, charges=additive['charges'], moduli=additive['moduli'])
        modular = resolve_charges(model, number(1, modulus=2))
        block, rows = Hamiltonian(model).sector(**modular)
        self.assertEqual(len(rows), 8)
        self.assertTrue(all(int(i).bit_count() % 2 == 1 for i in rows))
        expected = reference(model)[np.ix_(rows, rows)]
        np.testing.assert_allclose(block @ np.eye(len(rows)), expected, atol=1e-12, rtol=0)

    def test_bad_references_and_unsupported_definitions_are_not_guessed(self):
        model = interpret(chain(length=4))
        bad = [
            {'charges': [{'sum': {'missing': 'n'}, 'value': 1}]},
            {'charges': [{'sum': {'q': 'missing'}, 'value': 1}]},
            {'charges': [{'sum': {'q': None}, 'value': 1}]},
            {'charges': [{'sum': {'q': 'a'}, 'value': 1}]},
            {'charges': [{'sum': {'q': 'n'}, 'value': 1, 'modulus': True}]},
            {'charges': [{'sum': {'q': 'n'}, 'value': {'parameter': 'missing'}}]},
            {'charges': [], 'expected_degeneracy': 3},
        ]
        for conditions in bad:
            with self.subTest(conditions=conditions), self.assertRaises(DefinitionError):
                resolve_charges(model, conditions)

    def test_saved_joint_input_reopens_through_cli_without_producer(self):
        source = chain(length=4)
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary)
            original, conditions, delivered = folder/'model.json', folder/'conditions.json', folder/'input.json'
            original.write_text(json.dumps(source)); conditions.write_text(json.dumps(number(2)))
            command = [sys.executable, '-B', '-m', 'autotqft.lattice.numerical_input', str(original),
                       '--conditions', str(conditions), '--output', str(delivered)]
            completed = subprocess.run(command, text=True, capture_output=True)
            self.assertEqual(completed.returncode, 0, completed.stderr)
            original.unlink(); conditions.unlink()
            packet = load(delivered)
            model = interpret(packet['model'])
            block, rows = Hamiltonian(model).sector(**resolve_charges(model, packet['physical_conditions']))
            self.assertEqual(block.shape, (6, 6))
            self.assertEqual(len(rows), 6)

    def test_independent_consumer_needs_no_old_research_or_execution_imports(self):
        packet = prepare_numerical_study(chain(length=4), number(2))
        code = '''import importlib.abc, json, sys
class RejectOld(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if fullname.startswith(('autotqft.realization', 'autotqft.dshworker', 'autotqft.execution')):
            raise AssertionError(fullname)
sys.meta_path.insert(0, RejectOld())
from autotqft.lattice import interpret
from autotqft.lattice.physical_conditions import resolve_charges, describe_conditions
from autotqft.numerical.hamiltonian import Hamiltonian
packet=json.load(sys.stdin); model=interpret(packet['model'])
charges=resolve_charges(model, packet['physical_conditions'])
action, rows=Hamiltonian(model).sector(**charges)
assert action.shape == (6,6)
print(describe_conditions(model, packet['physical_conditions']))
'''
        result = subprocess.run([sys.executable, '-B', '-c', code], input=json.dumps(packet),
                                text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('= 2.', result.stdout)


class NativeConsumers(unittest.TestCase):
    def test_fixed_filling_native_ed_differs_from_unrestricted_ground(self):
        # Real/complex native scalar builds are initialized in separate processes.
        code = """import json, sys
import numpy as np
from autotqft.lattice import interpret
from autotqft.lattice.numerical_input import prepare_numerical_study
from autotqft.lattice.physical_conditions import resolve_charges
from autotqft.numerical import ed
from autotqft.numerical.hamiltonian import Hamiltonian
from autotqft.numerical.hamiltonian_test import reference
packet=prepare_numerical_study(**json.load(sys.stdin))
model=interpret(packet['model']); h=Hamiltonian(model)
block, rows=h.sector(**resolve_charges(model, packet['physical_conditions']))
expected=reference(model)
energies, states, diagnostics=ed.solve(block, 2, method='gd', residual_tolerance=1e-10)
assert len(rows)==15
np.testing.assert_allclose(energies, np.linalg.eigvalsh(expected[np.ix_(rows,rows)])[:2], atol=1e-9, rtol=0)
assert abs(np.linalg.eigvalsh(expected)[0])<1e-12 and energies[0]>3
assert np.linalg.norm(block@states-states*energies)<1e-9
"""
        for complex_hopping in (False, True):
            source = chain(length=6)
            source['terms'][1]['coefficient'] = 3
            if complex_hopping:
                source['terms'][0]['coefficient'] = {'complex': [{'rational': [-3, 5]}, {'rational': [1, 7]}]}
            result = subprocess.run([sys.executable, '-B', '-c', code],
                input=json.dumps({'document': source, 'conditions': number(2)}),
                capture_output=True, text=True)
            with self.subTest(complex_hopping=complex_hopping):
                self.assertEqual(result.returncode, 0, result.stderr)


    def test_periodic_physical_conditions_reach_native_mpo_and_dmrg(self):
        from tenpy.networks.mps import MPS
        from autotqft.numerical import mps
        conditions = {'charges': [{'sum': {'q': 'z'}, 'value': -1}]}
        identity = {'unitary': [[1, 0], [0, 1]]}
        for phase in (1, {'complex': [0, 1]}):
            with self.subTest(phase=phase):
                source = square_spin([2, 3])
                source['boundary'] = {'q': [identity, {'unitary': [[1, 0], [0, phase]]}]}
                packet = prepare_numerical_study(source, conditions)
                model = interpret(packet['model'])
                selected = resolve_charges(model, packet['physical_conditions'])
                h = Hamiltonian(model)
                action, rows = h.sector(**selected)
                full = reference(model)
                np.testing.assert_allclose(action @ np.eye(len(rows), dtype=h.dtype),
                                           full[np.ix_(rows, rows)], atol=2e-12, rtol=0)
                native = mpo(model, charges=selected['charges'], moduli=selected['moduli'])
                np.testing.assert_allclose(native_matrix(native), full, atol=2e-12, rtol=0)
                # Up/down physical basis: two up spins give total Sz=-1.
                initial = MPS.from_product_state(native.H_MPO.sites, [0, 1, 1, 0, 1, 1],
                    bc='finite', dtype=native.H_MPO.dtype, unit_cell_width=6)
                np.testing.assert_array_equal(initial.get_total_charge(only_physical_legs=True), selected['target'])
                options = {'max_sweeps': 12, 'mixer': True, 'max_E_err': 1e-11,
                    'max_S_err': 1e-9, 'max_N_for_ED': 4,
                    'trunc_params': {'chi_max': 8, 'svd_min': 1e-13}}
                energy, state, _ = mps.solve(native, initial, options=options)
                expected = eigh(full[np.ix_(rows, rows)], eigvals_only=True)[0]
                self.assertAlmostEqual(energy, expected, places=9)
                np.testing.assert_array_equal(state.get_total_charge(only_physical_legs=True), selected['target'])
                vector = state.norm*state.get_theta(0, state.L).to_ndarray().reshape(-1)
                self.assertLess(np.linalg.norm(full @ vector-energy*vector), 1e-8)

    def test_restricted_ed_and_dmrg_agree_but_differ_from_unrestricted_ground(self):
        from tenpy.networks.mps import MPS
        from autotqft.numerical import ed, mps
        for complex_hopping in (False, True):
            with self.subTest(complex_hopping=complex_hopping):
                source = chain(length=6)
                source['terms'][1]['coefficient'] = 3
                if complex_hopping:
                    source['terms'][0]['coefficient'] = {'complex': [{'rational': [-3, 5]}, {'rational': [1, 7]}]}
                packet = prepare_numerical_study(source, number(2))
                model = interpret(packet['model'])
                scoped = resolve_charges(model, packet['physical_conditions'])
                h = Hamiltonian(model)
                block, rows = h.sector(**scoped)
                self.assertEqual(len(rows), math.comb(6, 2))
                full = reference(model)
                expected, _ = eigh(full[np.ix_(rows, rows)])
                # Native sparse solver is exercised in its matching scalar build;
                # native DMRG covers both types in either process.
                from petsc4py import PETSc
                if np.dtype(PETSc.ScalarType).kind == h.dtype.kind:
                    energies, columns, _ = ed.solve(block, 2, method='gd', residual_tolerance=1e-10)
                    np.testing.assert_allclose(energies, expected[:2], atol=1e-8, rtol=0)
                    self.assertLess(np.linalg.norm(block @ columns-columns*energies), 1e-8)
                self.assertAlmostEqual(eigh(full, eigvals_only=True)[0], 0., places=12)
                self.assertGreater(expected[0], 3.)
                native = mpo(model, charges=scoped['charges'], moduli=scoped['moduli'])
                initial = MPS.from_product_state(native.H_MPO.sites, [1, 0, 0, 1, 0, 0],
                    bc='finite', dtype=native.H_MPO.dtype, unit_cell_width=6)
                np.testing.assert_array_equal(initial.get_total_charge(only_physical_legs=True), scoped['target'])
                options = {'max_sweeps': 12, 'mixer': True, 'max_E_err': 1e-11,
                    'max_S_err': 1e-9, 'max_N_for_ED': 4,
                    'trunc_params': {'chi_max': 8, 'svd_min': 1e-13}}
                energy, state, _ = mps.solve(native, initial, options=options)
                self.assertAlmostEqual(energy, expected[0], places=9)
                np.testing.assert_array_equal(state.get_total_charge(only_physical_legs=True), scoped['target'])
                vector = state.norm*state.get_theta(0, state.L).to_ndarray().reshape(-1)
                self.assertLess(np.linalg.norm(full @ vector-energy*vector), 1e-8)


if __name__ == '__main__':
    unittest.main()
