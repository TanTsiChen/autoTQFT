"""Constrained kagome ED through the public physical-input boundary.

Independent geometric/bit-action controls check the original physical Hilbert
space. These are input and measurement controls, not topological phase tests.
"""

from copy import deepcopy
from itertools import product
import json
from pathlib import Path
import tempfile
import unittest

import numpy as np
from scipy.linalg import eigh
from scipy.sparse import coo_matrix

from autotqft.lattice import interpret
from autotqft.lattice.numerical_input import prepare_numerical_study
from autotqft.lattice.physical_conditions import resolve_charges
from autotqft.numerical.hamiltonian import Hamiltonian
from autotqft.numerical import ed, mes, vectors


ROOT = Path(__file__).resolve().parents[3]
INPUT = ROOT/'harness/benchmarks/numerical/set-2/case-210'


def source(shape=(2, 2)):
    model = json.loads((INPUT/'model.json').read_text())
    model['instance']['shape'] = list(shape)
    return model, json.loads((INPUT/'physical_conditions.json').read_text())


def clusters(shape, factors):
    """Recover hexagons and bow ties from distances on a padded kagome graph.

    Coordinates are doubled triangular-cell coordinates; squared distance is
    x*x+x*y+y*y. No production domain offsets or resolved charge tables enter.
    """
    offsets = {'A': (0, 0), 'B': (1, 0), 'C': (0, 1)}
    index = {factor: i for i, factor in enumerate(factors)}
    padded = [((2*x+a, 2*y+b), ((x, y), name))
              for x in range(-1, shape[0]+2) for y in range(-1, shape[1]+2)
              for name, (a, b) in offsets.items()]

    def shell(center):
        result = []
        for position, (cell, name) in padded:
            x, y = (a-b for a, b in zip(position, center))
            if x*x+x*y+y*y == 1:
                wrapped = (cell[0] % shape[0], cell[1] % shape[1])
                result.append((name, index[wrapped, name]))
        return result

    hexagons = [tuple(i for _, i in shell((2*x+1, 2*y+1)))
                for x, y in product(range(shape[0]), range(shape[1]))]
    bowties = []
    for (x, y), name in factors:
        a, b = offsets[name]
        neighbors = shell((2*x+a, 2*y+b))
        groups = [tuple(i for n, i in neighbors if n == kind)
                  for kind in sorted({n for n, _ in neighbors})]
        assert len(groups) == 2 and all(len(g) == 2 for g in groups)
        bowties.append((groups[0], groups[1]))
    assert all(len(h) == 6 for h in hexagons)
    return hexagons, bowties


def independent(shape, factors):
    hexagons, bowties = clusters(shape, factors)
    n = len(factors)
    rows = np.arange(2**n, dtype=np.int64)
    bits = np.arange(n-1, -1, -1)
    allowed = np.ones(len(rows), dtype=bool)
    for sites in hexagons:
        allowed &= sum((rows >> bits[i]) & 1 for i in sites) == 3
    rr, cc = [], []
    for left, right in bowties:
        active = np.zeros(len(rows), dtype=bool)
        for a, b in ((0, 1), (1, 0)):
            active |= (np.logical_and.reduce([((rows >> bits[i]) & 1) == a for i in left]) &
                       np.logical_and.reduce([((rows >> bits[i]) & 1) == b for i in right]))
        origin = rows[active]
        mask = sum(1 << bits[i] for i in (*left, *right))
        rr.extend(origin ^ mask); cc.extend(origin)
    full = coo_matrix((-np.ones(len(rr)), (rr, cc)), shape=(2**n, 2**n)).tocsr()
    return rows[allowed], full


def direct_entropy(column, sites, region, *, renyi2=False):
    rest = [i for i in range(sites) if i not in region]
    matrix = column.reshape((2,)*sites).transpose(region+rest).reshape(2**len(region), -1)
    p = np.linalg.svd(matrix, compute_uv=False)**2
    p /= p.sum()
    return float(-np.log(p @ p) if renyi2 else -np.sum(p[p > 0]*np.log(p[p > 0])))


class KagomeLocalConstraint(unittest.TestCase):
    def test_all_momenta_recover_constrained_spectrum_and_physical_states(self):
        for shape in ((2, 2), (3, 2)):
            with self.subTest(shape=shape):
                original, conditions = source(shape)
                packet = prepare_numerical_study(original, conditions)
                model = interpret(packet['model']); h = Hamiltonian(model)
                rows, full = independent(shape, interpret(original).geometry.factors)
                physical = full[rows][:, rows].toarray()
                space = h.translations([0, 1], **resolve_charges(model, packet['physical_conditions']))
                np.testing.assert_array_equal(space.indices, rows)
                # Independent bit permutations on the physical support. No
                # production orbit/reorder helper enters the reference.
                count = len(h.basis.factors)
                digits = (rows[:, None] >> np.arange(count-1, -1, -1)) & 1
                translations = []
                factors = list(model.geometry.factors)
                for axis in (0, 1):
                    order = [factors.index((tuple((x-int(a == axis)) % shape[a]
                                                 for a, x in enumerate(cell)), name))
                             for cell, name in factors]
                    moved = (digits[:, order]*(1 << np.arange(count-1, -1, -1))).sum(axis=1)
                    locations = np.searchsorted(rows, moved)
                    np.testing.assert_array_equal(rows[locations], moved)
                    translation = np.zeros(physical.shape)
                    translation[locations, np.arange(len(rows))] = 1
                    np.testing.assert_allclose(translation @ physical, physical @ translation, atol=0)
                    translations.append(translation)
                values, states = [], []
                for momenta in product(*(range(p) for p in shape)):
                    action, coordinates = space.sector(momenta)
                    size = action.shape[0]
                    q = coordinates.expand(np.eye(size, dtype=action.dtype))
                    block = action @ np.eye(size, dtype=action.dtype)
                    np.testing.assert_allclose(block, q.conj().T @ physical @ q, atol=5e-14)
                    np.testing.assert_allclose(q.conj().T @ q, np.eye(size), atol=3e-14)
                    for translation, k, period in zip(translations, momenta, shape):
                        np.testing.assert_allclose(translation @ q, np.exp(2j*np.pi*k/period)*q, atol=3e-14)
                    e, v = eigh(block)
                    values.extend(e); states.append(q @ v)
                reference_values, reference_states = eigh(physical)
                joined = np.column_stack(states)[:, np.argsort(values)]
                np.testing.assert_allclose(sorted(values), reference_values, atol=6e-13, rtol=0)
                np.testing.assert_allclose(joined @ joined.conj().T, np.eye(len(rows)), atol=2e-13)
                selected = np.flatnonzero(reference_values < reference_values[0]+1e-9)
                ground = joined[:, selected]
                ref = reference_states[:, selected]
                np.testing.assert_allclose(ground @ ground.conj().T, ref @ ref.conj().T, atol=2e-12)
                if shape == (2, 2):
                    action, coordinates = space.sector([0, 0])
                    e, v, diagnostic = ed.solve(action, 4, seed=11)
                    np.testing.assert_allclose(e, eigh(action @ np.eye(action.shape[0]), eigvals_only=True)[:4],
                                               atol=2e-10, rtol=0)
                    with tempfile.TemporaryDirectory() as directory:
                        path = Path(directory)/'momentum.npz'
                        vectors.save(path, coordinates.expand(v), h.basis, indices=coordinates.indices)
                        saved, basis, indices = vectors.load(path)
                    np.testing.assert_array_equal(indices, rows)
                    measured = vectors.entropy(saved, basis, region=[0, 1, 2], indices=indices)
                    for column, result in zip(saved.T, measured['states']):
                        embedded = np.zeros(2**count, dtype=column.dtype); embedded[rows] = column
                        self.assertAlmostEqual(result['entropy_nats'],
                            direct_entropy(embedded, count, [0, 1, 2]), places=12)

    def test_public_input_support_action_and_complete_small_spectrum(self):
        for shape in ((2, 2), (3, 2)):
            with self.subTest(shape=shape):
                original, conditions = source(shape)
                original_model = interpret(original)
                expected_rows, full = independent(shape, original_model.geometry.factors)
                packet = prepare_numerical_study(original, conditions)
                # Cold, sorted serialization must preserve both H and conditions.
                packet = json.loads(json.dumps(packet, sort_keys=True))
                model = interpret(packet['model'])
                h = Hamiltonian(model)
                action, rows = h.sector(**resolve_charges(model, packet['physical_conditions']))
                np.testing.assert_array_equal(rows, expected_rows)
                self.assertEqual(action.dtype, np.dtype('float64'))
                self.assertEqual(len(model.geometry.factors), 3*np.prod(shape))
                self.assertEqual(full[:, rows].nnz, full[rows][:, rows].nnz)
                expected = full[rows][:, rows]
                probe = np.random.default_rng(73).normal(size=(len(rows), 3))
                np.testing.assert_allclose(action @ probe, expected @ probe, rtol=0, atol=3e-14)
                if shape == (2, 2):
                    actual = action @ np.eye(len(rows))
                    np.testing.assert_allclose(actual, expected.toarray(), rtol=0, atol=1e-14)
                    energies, states = eigh(actual)
                    np.testing.assert_allclose(energies, eigh(expected.toarray(), eigvals_only=True), atol=1e-13)
                    self.assertLess(np.linalg.norm(action @ states-states*energies), 2e-12)
                    # Original full-space local matrix elements, without
                    # reinterpreting the sector as a new product basis.
                    embedded = np.zeros((2**12, 3)); embedded[rows] = states[:, :3]
                    z = (1-2*((np.arange(2**12) >> 11) & 1))/2
                    np.testing.assert_allclose(states[:, :3].T @ (z[rows, None]*states[:, :3]),
                                               embedded.T @ (z[:, None]*embedded), atol=1e-14)

    def test_standard_solver_matches_complete_constrained_reference(self):
        original, conditions = source()
        model = interpret(original); h = Hamiltonian(model)
        action, rows = h.sector(**resolve_charges(model, conditions))
        energies, states, diagnostics = ed.solve(action, 6, seed=11)
        expected = eigh(action @ np.eye(len(rows)), eigvals_only=True)
        self.assertEqual(len(energies), 6)
        np.testing.assert_allclose(energies, expected[:6], atol=2e-10, rtol=0)
        self.assertLess(np.linalg.norm(action @ states-states*energies), 5e-8)

    def test_save_load_and_mes_use_physical_partitions(self):
        original, conditions = source()
        model = interpret(original); h = Hamiltonian(model)
        action, rows = h.sector(**resolve_charges(model, conditions))
        _, states = eigh(action @ np.eye(len(rows)))
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'states.npz'
            vectors.save(path, states[:, :3], h.basis, indices=rows)
            saved, basis, support = vectors.load(path)
            np.testing.assert_array_equal(support, rows)
            self.assertEqual(basis, h.basis)
            region = [0, 2, 4]
            measured = vectors.entropy(saved, basis, indices=support, region=region)
            embedded = np.zeros((2**12, 3)); embedded[support] = saved
            for j, value in enumerate(measured['states']):
                self.assertAlmostEqual(value['entropy_nats'], direct_entropy(embedded[:, j], 12, region), places=12)
            result = mes.minimize_entropy(saved, basis, indices=support, region=region, starts=4, seed=18)
            rays = result['frame'] @ result['coordinates']
            for j, attempt in enumerate(result['attempts']):
                full = np.zeros(2**12, np.complex128); full[support] = rays[:, j]
                self.assertAlmostEqual(attempt['direct_renyi2_nats'],
                                       direct_entropy(full, 12, region, renyi2=True), places=12)

    def test_wrong_local_scope_and_nonconserving_exchange_are_not_substituted(self):
        original, conditions = source()
        model = interpret(original); h = Hamiltonian(model)
        _, constrained = h.sector(**resolve_charges(model, conditions))
        _, global_rows = h.sector(**resolve_charges(model, {
            'charges': [{'sum': {'spin': 'z'}, 'value': 0}]}))
        self.assertGreater(len(global_rows), len(constrained))
        altered = deepcopy(original)
        altered['terms'].append({'id': 'bad', 'domain': 'bowties', 'coefficient': 1,
            'operators': [['spin', 'plus', 's0'], ['spin', 'minus', 's1']]})
        altered['terms'].append({'id': 'bad-hc', 'domain': 'bowties', 'coefficient': 1,
            'operators': [['spin', 'minus', 's0'], ['spin', 'plus', 's1']]})
        model = interpret(altered)
        with self.assertRaisesRegex(ValueError, 'does not conserve'):
            Hamiltonian(model).sector(**resolve_charges(model, conditions))


if __name__ == '__main__':
    unittest.main()
