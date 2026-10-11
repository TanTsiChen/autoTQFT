"""Physical ED actions and modular formulas, independently qualified."""

import itertools
import unittest

import numpy as np
from scipy import linalg

from autotqft.numerical import modular, vectors
from autotqft.numerical.basis import ProductBasis


def binary_basis(n, fermion=False):
    return ProductBasis([((i,), 's') for i in range(n)], [(0, 1)]*n,
                        [(1, -1) if fermion else (1, 1)]*n)


def bit_permutation(states, order, fermion=False):
    """Independent occupied-mode map, using inversion counting."""
    n = len(order)
    result = np.zeros_like(states)
    for row in range(2**n):
        occupied = [i for i in range(n) if row & (1 << (n-1-i))]
        moved = [order.index(i) for i in occupied]
        sign = (-1)**sum(a > b for j, a in enumerate(moved) for b in moved[j+1:]) if fermion else 1
        target = sum(1 << (n-1-i) for i in moved)
        result[target] = sign*states[row]
    return result


class PhysicalProjection(unittest.TestCase):
    def test_graded_active_permutation_matches_fock_reference(self):
        rng = np.random.default_rng(12)
        basis = binary_basis(6, True)
        rows = np.array([i for i in range(64) if i.bit_count() == 3])
        states = rng.normal(size=(len(rows), 3))+1j*rng.normal(size=(len(rows), 3))
        full = np.zeros((64, 3), np.complex128); full[rows] = states
        order = [2, 5, 0, 3, 1, 4]
        expected = bit_permutation(full, order, True)
        actual, _, support = vectors.permute(states, basis, order, indices=rows)
        np.testing.assert_array_equal(actual, expected[support])
        dense, _, support = vectors.permute(full, basis, order)
        self.assertIsNone(support)
        np.testing.assert_array_equal(dense, expected)
        self.assertGreater(np.linalg.norm(expected-bit_permutation(full, order, False)), 1.)

    def test_supported_projection_does_not_allocate_ambient_space(self):
        basis = binary_basis(70)
        rows = np.array([0, 1, 2], dtype=object)
        other = np.array([1, 2, 2**69], dtype=object)
        states = np.array([[1., .5], [0., np.sqrt(.75)], [0., 0.]])
        images = np.array([[.5, 0.], [0., 0.], [np.sqrt(.75), 1.]])
        result = vectors.project(states, images, basis, indices=rows, image_indices=other)
        expected = np.array([np.sqrt(.75), 1.])
        np.testing.assert_allclose(result['leakage_per_column'], expected, atol=1e-15)
        self.assertEqual(result['span_rank'], 2)
        np.testing.assert_allclose(result['matrix'], states[1:].T @ images[:2], atol=1e-15)

    def test_nonorthogonality_is_not_physical_leakage(self):
        v = np.array([[1., .3], [0., np.sqrt(.91)], [0., 0.], [0., 0.]])
        u = np.array([[0., 1.], [1., 0.]])
        w = np.vstack((u @ v[:2], np.zeros((2, 2))))
        result = vectors.project(v, w, binary_basis(2))
        self.assertLess(result['leakage_frobenius'], 1e-14)
        self.assertLess(result['gram_change_frobenius'], 1e-14)
        np.testing.assert_allclose(result['matrix'], v.T @ w, atol=1e-15)
        self.assertGreater(np.linalg.norm(result['matrix'].T @ result['matrix']-np.eye(2)), .3)

    def test_tiny_leakage_uses_direct_residual(self):
        v = np.eye(8)[:, :2]
        w = v.copy(); w[5, 0] = 2.5e-9
        result = vectors.project(v, w, binary_basis(3))
        self.assertAlmostEqual(result['leakage_per_column'][0], 2.5e-9, delta=1e-20)
        self.assertEqual(result['leakage_per_column'][1], 0.)

    def test_distinct_support_and_full_coordinates_agree(self):
        rng = np.random.default_rng(33)
        li = np.array([0, 1, 4, 5]); ri = np.array([1, 2, 5, 7])
        v = rng.normal(size=(4, 2))+1j*rng.normal(size=(4, 2))
        w = rng.normal(size=(4, 2))+1j*rng.normal(size=(4, 2))
        fullv = np.zeros((8, 2), np.complex128); fullv[li] = v
        fullw = np.zeros((8, 2), np.complex128); fullw[ri] = w
        for source, si, target, ti in [(v, li, w, ri), (fullv, None, w, ri), (v, li, fullw, None)]:
            result = vectors.project(source, target, binary_basis(3), indices=si, image_indices=ti)
            reference = fullw-fullv @ linalg.lstsq(fullv, fullw)[0]
            np.testing.assert_allclose(result['matrix'], fullv.conj().T @ fullw, atol=3e-14)
            np.testing.assert_allclose(result['leakage_per_column'], np.linalg.norm(reference, axis=0), atol=3e-14)

    def test_rank_loss_and_norm_change_are_reported_not_repaired(self):
        v = np.array([[1., 1.], [0., 0.], [0., 0.], [0., 0.]])
        w = 2*v
        result = vectors.project(v, w, binary_basis(2))
        self.assertEqual(result['span_rank'], 1)
        self.assertEqual(result['leakage_frobenius'], 0.)
        self.assertEqual(result['gram_change_frobenius'], 6.)
        np.testing.assert_array_equal(result['matrix'], np.full((2, 2), 2.))

    def test_hu_edge_mes_rotation_and_microscopic_twist(self):
        from autotqft.lattice import interpret
        from autotqft.numerical.hamiltonian import Hamiltonian
        from autotqft.numerical.low_energy_test import edge_model, independent_edge, pauli_action
        h = Hamiltonian(interpret(edge_model()))
        full = independent_edge(np.eye(256), (2, 2))
        np.testing.assert_allclose(h.action() @ np.eye(256), full, atol=1e-13, rtol=0)
        energy, v = linalg.eigh(full); v = v[:, :4]
        # Exact commuting winding operators independently identify this cut's
        # MES rays. The optimizer is qualified separately, not used as oracle.
        z = v.T @ pauli_action(v, 8, z_sites=[0, 2])
        x = v.T @ pauli_action(v, 8, x_sites=[1, 3])
        _, c = linalg.eigh(z+2*x)
        labels = [(int(round(a @ z @ a)), int(round(a @ x @ a))) for a in c.T]
        c = c[:, [labels.index(p) for p in [(1, 1), (1, -1), (-1, 1), (-1, -1)]]]
        mes = v @ c
        site = lambda x, y, s: 2*((y%2)*2+x%2)+s
        order = [None]*8
        for y, x, s in itertools.product(range(2), range(2), range(2)):
            target = site(-y, x, 1) if s == 0 else site(-y-1, x, 0)
            order[target] = site(x, y, s)
        changed, _, _ = vectors.permute(mes, h.basis, order)
        np.testing.assert_allclose(changed, bit_permutation(mes, order), atol=1e-15)
        rotation = vectors.project(mes, changed, h.basis)
        self.assertLess(rotation['leakage_frobenius'], 1e-13)
        measured = modular.from_action(rotation['matrix'], word='S', vacuum=0)
        expected = np.array([[1,1,1,1],[1,1,-1,-1],[1,-1,1,-1],[1,-1,-1,1]])/2
        np.testing.assert_allclose(measured['S'], expected, atol=1e-13)
        self.assertIsNone(measured['relative_T'])
        # Cochain pullback by (x,y)->(x+y,y), with the diagonal edge replaced
        # by its horizontal+vertical path: a reversible permutation/CNOT map.
        # This maps the exact flat-connection/gauge-orbit ground space to itself;
        # it need not commute with this fixed-cellulation H on excited states.
        twist = np.zeros_like(mes)
        for row in range(256):
            bits = [(row >> (7-j)) & 1 for j in range(8)]
            output = [0]*8
            for y, x in itertools.product(range(2), range(2)):
                output[site(x,y,0)] = bits[site(x+y,y,0)]
                output[site(x,y,1)] = bits[site(x+y,y,0)] ^ bits[site(x+y+1,y,1)]
            destination = sum(a << (7-j) for j, a in enumerate(output))
            twist[destination] = mes[row]
        projection = vectors.project(mes, twist, h.basis)
        self.assertLess(projection['leakage_frobenius'], 1e-13)
        measured = modular.from_action(projection['matrix'], word='T', vacuum=0)
        np.testing.assert_allclose(measured['relative_T'], np.diag([1,1,1,-1]), atol=1e-13)
        self.assertLess(measured['offdiagonal_frobenius'], 1e-13)
        self.assertIsNone(measured['S'])
        self.assertAlmostEqual(energy[4]-energy[3], 4., places=12)


class ModularFormulas(unittest.TestCase):
    def test_phase_fixing_preserves_raw_magnitudes_and_inverts_exactly(self):
        rng = np.random.default_rng(71)
        raw = rng.normal(size=(4,4))+1j*rng.normal(size=(4,4))
        result = modular.phase_fixed_overlap(raw, row=2, column=1)
        np.testing.assert_allclose(abs(result['matrix']), abs(raw), atol=1e-15)
        np.testing.assert_allclose(result['matrix'][2].imag, 0., atol=1e-15)
        np.testing.assert_allclose(result['matrix'][:,1].imag, 0., atol=1e-15)
        restored = result['left_phases'].conj()[:,None]*result['matrix']*result['right_phases'].conj()
        np.testing.assert_allclose(restored, raw, atol=1e-15)

    def test_complex_rotation_decomposition_and_vacuum_permutation(self):
        # Bosonic Z3 quadratic form, chosen to exercise S != S dagger.
        j = np.arange(3)
        s = np.exp(2j*np.pi*np.outer(j,j)/3)/np.sqrt(3)
        t = np.diag(np.exp(-2j*np.pi*j*j/3))
        gauge = np.exp(1j*np.array([.43,-.17,1.81]))
        for permutation in itertools.permutations(range(3)):
            vacuum = permutation.index(0)
            for word, action in [('S',s), ('T*S',t @ s), ('T*S^-1',t @ s.conj().T)]:
                raw = np.exp(.31j)*gauge.conj()[:,None]*action*gauge
                raw = raw[np.ix_(permutation,permutation)]
                out = modular.from_action(raw,word=word,vacuum=vacuum)
                np.testing.assert_allclose(out['S'],s[np.ix_(permutation,permutation)],atol=2e-15)
                if word == 'S': self.assertIsNone(out['relative_T'])
                else: np.testing.assert_allclose(out['relative_T'],t[np.ix_(permutation,permutation)],atol=2e-15)
                np.testing.assert_allclose(abs(out['rephased_matrix']),abs(raw),atol=1e-15)

    def test_three_cut_interferometry_with_independent_gauges_and_labels(self):
        s = np.array([[1,1,1,1],[1,1,-1,-1],[1,-1,1,-1],[1,-1,-1,1]])/2
        t = np.diag([1.,1.,1.,-1.])
        rng = np.random.default_rng(21)
        base = [np.eye(4),s,t @ s @ t]
        for _ in range(8):
            p = [np.r_[0,rng.permutation(np.arange(1,4))] for _ in range(3)]
            frames = [v[:,order]*np.exp(1j*rng.normal(size=4)) for v,order in zip(base,p)]
            a,b,c = frames
            out = modular.s_from_three_cuts(b.conj().T @ a,b.conj().T @ c,c.conj().T @ a)
            np.testing.assert_allclose(out['S'],s[np.ix_(p[0],p[0])],atol=2e-15)
            self.assertAlmostEqual(out['solve_condition_number'],1.,places=14)

    def test_three_cut_complex_and_nonabelian_modular_controls(self):
        j = np.arange(3)
        complex_s = np.exp(2j*np.pi*np.outer(j,j)/3)/np.sqrt(3)
        complex_t = np.diag(np.exp(-2j*np.pi*j*j/3))
        labels = np.arange(1,5)
        nonabelian_s = np.sqrt(2/5)*np.sin(np.pi*np.outer(labels,labels)/5)
        nonabelian_t = np.diag(np.exp(2j*np.pi*(labels**2-1)/20))
        rng = np.random.default_rng(90)
        for s,t in [(complex_s,complex_t),(nonabelian_s,nonabelian_t)]:
            n = len(s)
            for _ in range(6):
                orders = [np.r_[0,rng.permutation(np.arange(1,n))] for _ in range(3)]
                frames = [v[:,p]*np.exp(1j*rng.normal(size=n)) for v,p in
                          zip([np.eye(n),s.conj().T,t @ s.conj().T @ t],orders)]
                a,b,c = frames
                out = modular.s_from_three_cuts(b.conj().T @ a,b.conj().T @ c,c.conj().T @ a)
                np.testing.assert_allclose(out['S'],s[np.ix_(orders[0],orders[0])],atol=3e-15)

    def test_active_operation_and_transformed_bra_use_opposite_directions(self):
        # A complex Abelian representation detects the error hidden by the
        # real toric-code S. The physical A maps the first MES frame to the
        # second; the interferometry input puts that transformed frame in bra.
        j = np.arange(3)
        s = np.exp(2j*np.pi*np.outer(j,j)/3)/np.sqrt(3)
        t = np.diag(np.exp(-2j*np.pi*j*j/3))
        rng = np.random.default_rng(81)
        frame = linalg.qr(rng.normal(size=(8,3))+1j*rng.normal(size=(8,3)),
                         mode='economic')[0]
        action = frame @ s.conj().T @ frame.conj().T + np.eye(8)-frame @ frame.conj().T
        second = action @ frame
        third = frame @ t @ s.conj().T @ t
        active = frame.conj().T @ action @ frame
        passive = second.conj().T @ frame
        np.testing.assert_allclose(passive, active.conj().T, atol=2e-15)
        three = modular.s_from_three_cuts(passive, second.conj().T @ third,
                                         third.conj().T @ frame)['S']
        same_direction = modular.from_action(passive, word='S', vacuum=0)['S']
        np.testing.assert_allclose(three, same_direction, atol=3e-15)
        opposite_direction = modular.from_action(active, word='S', vacuum=0)['S']
        self.assertGreater(np.linalg.norm(three-opposite_direction), 1.)
        # The adjoint identity does not rely on orthogonalizing finite rays or
        # replacing a measured matrix by its nearest unitary representative.
        rays = frame @ np.array([[1., .1, 0.], [0., np.sqrt(.99), 0.], [0., 0., 1.]])
        transformed = action @ rays
        np.testing.assert_allclose(transformed.conj().T @ rays,
                                   (rays.conj().T @ transformed).conj().T, atol=2e-15)

    def test_finite_defects_are_not_unitarized(self):
        s = np.array([[1.,1.],[1.,-1.]])/np.sqrt(2)
        raw = np.diag([1.,1j]) @ s + np.array([[.01,0.],[.02j,-.03]])
        out = modular.from_action(raw,word='T*S^-1',vacuum=0)
        reconstructed = out['common_phase']*out['relative_T'] @ out['S'].conj().T
        np.testing.assert_allclose(reconstructed,out['rephased_matrix'],atol=3e-16)
        self.assertGreater(np.linalg.norm(out['S'].conj().T @ out['S']-np.eye(2)),.02)
        direct = modular.from_action(np.array([[.98,.02],[.03,.01+1.02j]]),word='T',vacuum=0)
        self.assertAlmostEqual(direct['offdiagonal_frobenius'],np.sqrt(.0013))
        self.assertGreater(abs(direct['relative_T'][1,1]),1.)

    def test_unresolved_anchors_and_invalid_inputs(self):
        for bad in [np.ones((2,3)),np.full((2,2),np.nan),np.ones((2,2),np.float32)]:
            with self.assertRaises((ValueError,TypeError)): modular.phase_fixed_overlap(bad)
        with self.assertRaises(ValueError): modular.phase_fixed_overlap(np.eye(2))
        with self.assertRaises(ValueError): modular.from_action(np.eye(2),word='rotation',vacuum=0)
        # A genuinely small measured entry is not a physical rejection gate.
        tiny = np.array([[1e-15,1.],[1.,1j]])
        out = modular.phase_fixed_overlap(tiny)
        self.assertEqual(out['minimum_anchor_magnitude'],1e-15)
        np.testing.assert_allclose(abs(out['matrix']),abs(tiny))
        with self.assertRaises(linalg.LinAlgError): modular.s_from_three_cuts(np.ones((2,2)),np.ones((2,2)),np.ones((2,2)))


if __name__ == '__main__':
    unittest.main()
