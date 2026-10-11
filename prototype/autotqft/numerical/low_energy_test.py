"""Finite low-energy research controls, not a deterministic phase policy.

Independent bit actions/full ED qualify selected requests and retained-state
reuse. Model identities and expected answers belong to these developer tests,
not the numerical agent's Hamiltonian or instruction.
"""

from pathlib import Path
import tempfile
import unittest

import numpy as np
from scipy.linalg import eigh
from scipy.sparse.linalg import LinearOperator, eigsh

from autotqft.lattice import interpret, load
from autotqft.numerical import ed, vectors
from autotqft.numerical.hamiltonian import Hamiltonian


def edge_model(shape=(2, 2), *, hx=0, hz=0):
    root = Path(__file__).resolve().parents[3]
    document = load(root/'harness/contracts/examples/lattice-v2/edge-qubits.json')
    document.pop('id', None)
    document.pop('source_map', None)
    document['instance']['shape'] = list(shape)
    document['instance']['parameters'].update(hx=hx, hz=hz)
    return document


def ising_model(shape=(2, 2), *, field=.3):
    return {'format': 'lattice-model@v2', 'units': {'energy': 'E0', 'length': 'a'},
        'lattice': {'vectors': [[1, 0], [0, 1]],
                    'basis': [{'id': 's', 'position': [0, 0]}]},
        'local_spaces': {'Q': {'basis': {'states': [0, 1]}, 'operators': {
            'X': {'matrix': [[0, 1], [1, 0]]},
            'Z': {'matrix': [[1, 0], [0, -1]]}}}},
        'assignment': {'s': 'Q'},
        'domains': {
            'sites': {'members': ['a'], 'patterns': [{'id': 'r', 'members': {
                'a': {'basis': 's', 'offset': [0, 0]}}}]},
            'bonds': {'members': ['a', 'b'], 'patterns': [
                {'id': name, 'members': {'a': {'basis': 's', 'offset': [0, 0]},
                 'b': {'basis': 's', 'offset': offset}}}
                for name, offset in [('x', [1, 0]), ('y', [0, 1])]]}},
        'terms': [
            {'id': 'coupling', 'domain': 'bonds', 'coefficient': -1,
             'operators': [['Q', 'Z', 'a'], ['Q', 'Z', 'b']]},
            {'id': 'field', 'domain': 'sites', 'coefficient': -field,
             'operators': [['Q', 'X', 'a']]}],
        'instance': {'shape': list(shape), 'periodic': [True, True]}}


def pauli_action(columns, count, x_sites=(), z_sites=()):
    """Independent physical bit coordinates; no compiled local products."""
    rows = np.arange(2**count)
    mask = 0
    for site in x_sites:
        mask ^= 1 << (count-1-site)
    parity = np.zeros(len(rows), np.int8)
    for site in z_sites:
        parity ^= (rows >> (count-1-site)) & 1
    result = np.empty_like(columns)
    result[rows ^ mask] = (1-2*parity)[:, None]*columns
    return result


def independent_edge(columns, shape, *, hx=0., hz=0.):
    nx, ny = shape
    count = 2*nx*ny
    def site(x, y, a):
        return 2*((x % nx)+nx*(y % ny))+a
    result = np.zeros_like(columns)
    for x in range(nx):
        for y in range(ny):
            star = [site(x, y, 0), site(x-1, y, 0), site(x, y, 1), site(x, y-1, 1)]
            face = [site(x, y, 0), site(x+1, y, 1), site(x, y+1, 0), site(x, y, 1)]
            result -= pauli_action(columns, count, x_sites=star)
            result -= pauli_action(columns, count, z_sites=face)
    for i in range(count):
        if hx:
            result -= hx*pauli_action(columns, count, x_sites=[i])
        if hz:
            result -= hz*pauli_action(columns, count, z_sites=[i])
    return result


def independent_ising(columns, shape, field):
    nx, ny = shape
    count = nx*ny
    result = np.zeros_like(columns)
    for x in range(nx):
        for y in range(ny):
            i = x+nx*y
            for j in [((x+1) % nx)+nx*y, x+nx*((y+1) % ny)]:
                result -= pauli_action(columns, count, z_sites=[i, j])
            result -= field*pauli_action(columns, count, x_sites=[i])
    return result


class LowEnergyComposition(unittest.TestCase):
    def test_short_periodic_axis_retains_repeated_operator_algebra(self):
        model = Hamiltonian(interpret(edge_model((2, 1), hx=.08, hz=.04)))
        full = independent_edge(np.eye(16), (2, 1), hx=.08, hz=.04)
        np.testing.assert_allclose(model.action() @ np.eye(16), full, atol=1e-13, rtol=0)

    def test_explicit_window_reuse_and_independent_ground_projector(self):
        model = Hamiltonian(interpret(edge_model()))
        action = model.action()
        full = independent_edge(np.eye(256), (2, 2))
        np.testing.assert_allclose(action @ np.eye(256), full, atol=1e-13, rtol=0)
        exact, reference = eigh(full)
        states = None
        with tempfile.TemporaryDirectory() as temp:
            for count in (2, 4, 5):
                before = None if states is None else states.copy()
                energies, new, record = ed.solve(action, count, initial=states,
                                                 residual_tolerance=1e-10)
                self.assertEqual(len(energies), count)
                np.testing.assert_allclose(energies, exact[:count], atol=1e-8, rtol=0)
                if before is not None:
                    np.testing.assert_array_equal(states, before)
                self.assertEqual(record['retained_initial_columns'], 0 if before is None else before.shape[1])
                residual = np.linalg.norm(full @ new-new*energies, axis=0)
                np.testing.assert_allclose(record['absolute_residual_norms'], residual, atol=1e-13, rtol=0)
                if not all(record['residual_tolerance_met']):
                    # Native initialization can change the trajectory. The
                    # final residual, not the cached native estimate, informs
                    # this explicit same-k recovery in the research script.
                    retained = new.copy()
                    energies, new, record = ed.solve(action, count, initial=new,
                        method='gd', residual_tolerance=1e-10)
                    self.assertEqual(record['native']['algorithm'], 'block_generalized_Davidson')
                    self.assertEqual(record['retained_initial_columns'], retained.shape[1])
                    np.testing.assert_allclose(energies, exact[:count], atol=1e-8, rtol=0)
                    residual = np.linalg.norm(full @ new-new*energies, axis=0)
                    np.testing.assert_allclose(record['absolute_residual_norms'], residual, atol=1e-13, rtol=0)
                self.assertLess(max(residual), 1e-8)
                self.assertTrue(all(record['residual_tolerance_met']))
                path = Path(temp)/f'{count}.npz'
                vectors.save(path, new, model.basis)
                states, basis, rows = vectors.load(path)
                self.assertIsNone(rows)
                if count >= 4:
                    self.assertLess(np.linalg.norm(states[:, :4] @ states[:, :4].T-
                        reference[:, :4] @ reference[:, :4].T), 1e-7)
            # The first two/four returned levels alone do not show an exterior
            # gap. A deliberately requested fifth level does; no tool grows k.
            self.assertAlmostEqual(energies[4]-energies[3], 4., places=8)
            projected = states[:, :4].T @ pauli_action(states[:, :4], 8, z_sites=[0])
            self.assertLess(np.linalg.norm(projected), 1e-7)

    def test_perturbed_edge_matrix_elements_and_small_lowest_levels(self):
        model = Hamiltonian(interpret(edge_model(hx=.08, hz=.04)))
        full = independent_edge(np.eye(256), (2, 2), hx=.08, hz=.04)
        np.testing.assert_allclose(model.action() @ np.eye(256), full, atol=1e-13, rtol=0)
        exact, reference = eigh(full)
        energies, states, _ = ed.solve(model.action(), 6)
        np.testing.assert_allclose(energies, exact[:6], atol=1e-8, rtol=0)
        self.assertLess(np.linalg.norm(states[:, :4] @ states[:, :4].T-
                                       reference[:, :4] @ reference[:, :4].T), 1e-7)

    def test_perturbed_edge_larger_geometry_with_independent_standard_solver(self):
        shape = (3, 2)
        model = Hamiltonian(interpret(edge_model(shape, hx=.08, hz=.04)))
        def apply(columns):
            return independent_edge(columns.reshape(4096, -1), shape,
                                    hx=.08, hz=.04).reshape(columns.shape)
        independent = LinearOperator((4096, 4096), dtype=np.float64, matvec=apply, matmat=apply)
        random = np.random.default_rng(13)
        probe = random.normal(size=(4096, 2))
        np.testing.assert_allclose(model.action() @ probe, independent @ probe, atol=1e-12, rtol=0)
        exact, reference = eigsh(independent, k=6, which='SA', tol=1e-11,
                                  ncv=64, v0=random.normal(size=4096))
        order = np.argsort(exact)
        exact, reference = exact[order], reference[:, order]
        energies, states, _ = ed.solve(model.action(), 6)
        np.testing.assert_allclose(energies, exact, atol=1e-8, rtol=0)
        self.assertLess(np.linalg.norm(independent @ states-states*energies), 1e-7)
        outside = states[:, :4]-reference[:, :4] @ (reference[:, :4].T @ states[:, :4])
        self.assertLess(np.linalg.norm(outside, 2), 1e-7)

    def test_two_ising_controls_across_geometries(self):
        observations = {}
        for field in (.3, 4.):
            for shape in [(2, 2), (3, 2), (3, 3)]:
                with self.subTest(field=field, shape=shape):
                    model = Hamiltonian(interpret(ising_model(shape, field=field)))
                    n = shape[0]*shape[1]
                    full = independent_ising(np.eye(2**n), shape, field)
                    np.testing.assert_allclose(model.action() @ np.eye(2**n), full, atol=1e-13, rtol=0)
                    exact, reference = eigh(full)
                    # GD is explicitly selected for the smallest action,
                    # whose dimension is below LOBPCG's native 5*k condition.
                    method = 'gd' if len(full) < 5*4 else 'lobpcg'
                    energies, states, record = ed.solve(model.action(), 4, method=method)
                    residual = np.linalg.norm(full @ states-states*energies, axis=0)
                    np.testing.assert_allclose(record['absolute_residual_norms'], residual, atol=1e-13, rtol=0)
                    self.assertEqual(record['residual_tolerance_met'], (residual <= 1e-8).tolist())
                    if not all(record['residual_tolerance_met']):
                        # This benchmark explicitly asks for all four accurate
                        # vectors. Retain k and initial columns for a standard
                        # recovery; the operation itself never switches solver.
                        energies, states, record = ed.solve(model.action(), 4,
                            method='gd', initial=states)
                        self.assertTrue(all(record['residual_tolerance_met']))
                    np.testing.assert_allclose(energies, exact[:4], atol=1e-8, rtol=0)
                    self.assertLess(np.linalg.norm(full @ states-states*energies), 1e-7)
                    q = 2 if field < 1 else 1  # Evaluator definition, not agent input.
                    self.assertLess(np.linalg.norm(states[:, :q] @ states[:, :q].T-
                        reference[:, :q] @ reference[:, :q].T), 1e-7)
                    projected = states[:, :q].T @ pauli_action(states[:, :q], n, z_sites=[0])
                    observations[field, shape] = (energies, projected)
        # The ferromagnetic doublet is locally distinguishable even in the
        # finite symmetry-adapted eigenbasis; diagonal expectations alone fail.
        for shape in [(2, 2), (3, 2), (3, 3)]:
            contrast = np.ptp(np.linalg.eigvalsh(observations[.3, shape][1]))
            self.assertGreater(contrast, 1.9)
            self.assertGreater(np.diff(observations[4., shape][0])[0], 1.)
        first = observations[.3, (2, 2)][0]
        last = observations[.3, (3, 3)][0]
        self.assertLess(last[1]-last[0], first[1]-first[0])


if __name__ == '__main__':
    unittest.main()
