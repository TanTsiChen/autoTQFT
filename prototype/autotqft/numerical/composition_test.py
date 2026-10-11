"""Real reduced/full-coordinate and native contractions, independent of a host."""

from dataclasses import replace
import math
from pathlib import Path
import tempfile
import unittest

import numpy as np
from scipy.linalg import eigh

from autotqft.numerical import vectors, mps
from autotqft.numerical.states_test import basis_for, native, independent_schmidt


def fermion_ring(n=6):
    """Small full JW reference; the production measurement never receives H."""
    z = np.diag([1., -1.])
    a = np.array([[0., 1.], [0., 0.]])
    annihilators = []
    for i in range(n):
        value = np.ones((1, 1))
        for j in range(n):
            value = np.kron(value, z if j < i else a if j == i else np.eye(2))
        annihilators.append(value)
    number = [a.T@a for a in annihilators]
    h = np.zeros((2**n, 2**n), np.complex128)
    for i in range(n):
        hop = -np.exp(.31j)*annihilators[i].T@annihilators[(i+1) % n]
        h += hop+hop.conj().T+.37*number[i]@number[(i+1) % n]
    return h


class CoordinateComposition(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def test_momentum_ed_archives_selected_and_combined_then_measured(self):
        n = 6
        basis = basis_for([2]*n, [(1, -1)]*n)
        indices = np.array([i for i in range(2**n) if i.bit_count() == 2])
        h = fermion_ring(n)
        reduced = h[np.ix_(indices, indices)]
        # Independent Fock translation, including the sign of moving the last
        # creation operator to the front. Projectors give the momentum bases.
        translation = np.zeros_like(reduced)
        for j, ket in enumerate(indices):
            moved = (int(ket) >> 1) | ((int(ket) & 1) << (n-1))
            translation[np.searchsorted(indices, moved), j] = -1 if ket & 1 else 1
        np.testing.assert_allclose(translation@reduced, reduced@translation, atol=1e-13)
        sources, levels = [], []
        for k in range(n):
            projector = sum(np.exp(-2j*np.pi*k*r/n)*np.linalg.matrix_power(translation, r)
                            for r in range(n))/n
            weights, coordinates = eigh(projector)
            embedding = coordinates[:, weights > .5]
            energies, columns = eigh(embedding.conj().T@reduced@embedding)
            physical = embedding@columns
            directory = self.root/str(k); directory.mkdir()
            path = directory/'states.npz'  # Same basename is not a state identity.
            vectors.save(path, physical, basis, indices=indices)
            states, loaded_basis, support = vectors.load(path)
            order = np.arange(len(energies))[::-1]  # Explicit, non-prefix selection.
            sources.append((states[:, order], loaded_basis, support))
            levels.extend(energies[order])
            path.unlink(); directory.rmdir()
        columns, coordinates, support = vectors.concatenate(sources)
        np.testing.assert_allclose(np.sort(levels), eigh(reduced, eigvals_only=True), atol=1e-12)
        np.testing.assert_allclose(reduced@columns, columns*np.asarray(levels), atol=2e-12)
        np.testing.assert_allclose(vectors.overlap(columns, coordinates, columns, coordinates,
                                  left_indices=support, right_indices=support), np.eye(len(levels)), atol=2e-13)
        # A coherent rotation of selected rays needs the cross metric, even
        # though the two self-Grams are both identity.
        selected = columns[:, [0, 3]]
        rotation = np.array([[1., 1j], [1j, 1.]])/math.sqrt(2)
        changed = selected@rotation
        np.testing.assert_allclose(vectors.overlap(selected, basis, changed, basis,
                                  left_indices=support, right_indices=support), rotation, atol=2e-13)
        full = np.zeros((basis.dimension, 2), np.complex128); full[support] = changed
        path = self.root/'combined.npz'; vectors.save(path, changed, basis, indices=support)
        states, loaded_basis, support = vectors.load(path)
        for region in ([0, 2, 4], [1, 2]):
            measured = vectors.entropy(states, loaded_basis, indices=support, region=region)
            for j, result in enumerate(measured['states']):
                self.assertAlmostEqual(result['entropy_nats'], independent_schmidt(full[:, j], basis, region), places=12)

    def test_disjoint_charge_support_and_full_reduced_overlap(self):
        basis = basis_for([2]*4)
        a = np.array([[1.], [2j]])/math.sqrt(5)
        b = np.array([[1j], [1.]])/math.sqrt(2)
        ai, bi = np.array([1, 2]), np.array([3, 4])
        all_states, _, support = vectors.concatenate([(a, basis, ai), (b, basis, bi)])
        np.testing.assert_array_equal(support, [1, 2, 3, 4])
        np.testing.assert_array_equal(vectors.overlap(a, basis, b, basis, left_indices=ai, right_indices=bi), [[0.]])
        full = np.zeros((16, 2), np.complex128); full[support] = all_states
        for left, li, right, ri in ((a, ai, full, None), (full, None, b, bi)):
            expected = [[1., 0.]] if li is not None else [[0.], [1.]]
            np.testing.assert_allclose(vectors.overlap(left, basis, right, basis, left_indices=li, right_indices=ri), expected, atol=1e-14)
        joined, _, where = vectors.concatenate([(full, basis, None), (a, basis, ai)])
        self.assertIsNone(where)
        np.testing.assert_array_equal(joined[:, 2], full[:, 0])

    def test_large_exact_indices_without_an_ambient_array(self):
        basis = basis_for([2]*80, [(1, -1)]*80)
        a = np.array([[1.], [1j]])/math.sqrt(2)
        support = [3, 3*2**78]  # Both even; physical dimension exceeds int64.
        path = self.root/'sparse.npz'; vectors.save(path, a, basis, indices=support)
        saved, b, rows = vectors.load(path)
        self.assertEqual(rows.dtype, object)
        np.testing.assert_array_equal(rows, support)
        self.assertLess(path.stat().st_size, 20_000)
        result = vectors.entropy(saved, b, indices=rows, region=list(range(40)))
        self.assertAlmostEqual(result['states'][0]['entropy_nats'], math.log(2), places=13)
        np.testing.assert_allclose(vectors.overlap(saved, b, 1j*saved, b, left_indices=rows, right_indices=rows), [[1j]])

    def test_heterogeneous_graded_sparse_rays_match_full_coordinates(self):
        basis = basis_for([2, 3, 4, 2], [(1, -1), (1, -1, 1), (1, -1, -1, 1), (1, -1)])
        rng = np.random.default_rng(71)
        for _ in range(4):
            support = np.sort(rng.choice(basis.dimension, 21, replace=False))
            selected = rng.normal(size=(len(support), 2))+1j*rng.normal(size=(len(support), 2))
            selected /= np.linalg.norm(selected, axis=0)
            full = np.zeros((basis.dimension, 2), np.complex128); full[support] = selected
            for region in ([0, 2], [1, 3], [0], [0, 1, 2]):
                measured = vectors.entropy(selected, basis, indices=support, region=region)
                for j, row in enumerate(measured['states']):
                    self.assertAlmostEqual(row['entropy_nats'], independent_schmidt(full[:, j], basis, region), places=12)

    def test_native_cross_overlap_is_not_the_self_gram(self):
        basis = basis_for([2]*4, [(1, -1)]*4)
        left = np.zeros((16, 2), np.complex128)
        left[[3, 12], 0] = 1/math.sqrt(2)
        left[[5, 10], 1] = [1, 1j]/np.sqrt(2)
        rotation = np.array([[1., 1j], [1j, 1.]])/math.sqrt(2)
        right = left@rotation
        native_left = [native(c, basis) for c in left.T]
        native_right = [native(c, basis) for c in right.T]
        paths = []
        for j, state in enumerate(native_right):
            path = self.root/f'{j}.h5'; mps.save(path, state, basis); paths.append(path)
        loaded = [mps.load(p)[0] for p in paths]
        for p in paths: p.unlink()
        np.testing.assert_allclose(mps.overlap(native_left, basis, loaded, basis), rotation, atol=2e-14)
        loaded[0].norm *= 2
        np.testing.assert_allclose(mps.overlap(native_left, basis, loaded, basis), rotation*np.array([2., 1.]), atol=4e-14)

    def test_native_charged_overlaps_preserve_sector_orthogonality(self):
        from tenpy.networks.mps import MPS
        from tenpy.networks.site import FermionSite
        basis = basis_for([2]*8, [(1, -1)]*8)
        sites = [FermionSite(conserve='N')] * 8
        a = MPS.from_product_state(sites, ['full', 'empty']*4, bc='finite', unit_cell_width=1)
        b = MPS.from_product_state(sites, ['empty', 'full']*4, bc='finite', unit_cell_width=1)
        c = MPS.from_product_state(sites, ['empty']*8, bc='finite', unit_cell_width=1)
        np.testing.assert_array_equal(mps.overlap([a, b], basis, [b, a, c], basis), [[0., 1., 0.], [1., 0., 0.]])

    def test_invalid_coordinates_and_basis_mismatch_are_not_silently_aligned(self):
        basis = basis_for([2]*4)
        a = np.ones((2, 1))/math.sqrt(2)
        changed = replace(basis, states=((1, 0),)+basis.states[1:])
        for rows in ([1, 1], [2, 1], [-1, 2], [1, 16], [1., 2.], [True, False]):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                vectors.save(self.root/'invalid.npz', a, basis, indices=rows)
        for call in (lambda: vectors.concatenate([(a, basis, [1, 2]), (a, changed, [1, 2])]),
                     lambda: vectors.overlap(a, basis, a, changed, left_indices=[1, 2], right_indices=[1, 2])):
            with self.assertRaisesRegex(ValueError, 'physical basis'): call()
        self.assertFalse((self.root/'invalid.npz').exists())


if __name__ == '__main__':
    unittest.main()
