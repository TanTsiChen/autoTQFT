"""Finite partial actions against independent physical vectors and native swaps."""

import json
from pathlib import Path
import unittest
from unittest.mock import patch

import numpy as np

from autotqft.numerical import mps, mps_symmetry
from autotqft.numerical.mps_s_test import explicit_permutation
from autotqft.numerical import mps_spectrum_test
from autotqft.numerical.states_test import basis_for, native


def left_vectors(state, bond):
    """Small independent dense product-coordinate expansion for this native gauge."""
    tensor = state.get_B(0, form='A').to_ndarray()
    for i in range(1, bond):
        tensor = np.tensordot(tensor, state.get_B(i, form='A').to_ndarray(), axes=(-1, 0))
    return tensor.reshape(-1, tensor.shape[-1])


class FinitePartialActions(unittest.TestCase):
    def check_physical(self, state, basis, blocks):
        before = [b.to_ndarray().copy() for b in state._B]
        singular = [s.copy() for s in state._S]
        original_norm, original_form = state.norm, list(state.form)
        full = state.get_theta(0, state.L).to_ndarray().reshape(-1)
        order = []
        results = list(mps_symmetry.permuted_prefixes(state, basis, blocks))
        for block, result in zip(blocks, results):
            order.extend(block)
            bond = len(order)
            partial_basis = basis_for(basis.dimensions[:bond], basis.parities[:bond])
            left = left_vectors(state, bond)
            permuted = np.column_stack([explicit_permutation(c, partial_basis, order)
                                       for c in left.T])
            s = state.get_SR(bond-1)
            expected = s[:, None]*(left.conj().T @ permuted)*s[None, :]
            actual = result['weighted_action'].to_ndarray()
            self.assertEqual(result['bond'], bond)
            np.testing.assert_allclose(actual, expected, atol=3e-13, rtol=0)
            np.testing.assert_array_equal(result['probabilities'], s*s)
            whole_order = order+list(range(bond, state.L))
            expectation = np.vdot(full, explicit_permutation(full, basis, whole_order))
            np.testing.assert_allclose(np.trace(actual), expectation, atol=3e-13, rtol=0)
        for b, expected in zip(state._B, before):
            np.testing.assert_array_equal(b.to_ndarray(), expected)
        for s, expected in zip(state._S, singular):
            np.testing.assert_array_equal(s, expected)
        self.assertEqual(state.norm, original_norm)
        self.assertEqual(state.form, original_form)
        return results

    def test_general_blocks_real_complex_and_graded(self):
        rng = np.random.default_rng(281)
        cases = [([2]*6, [(1,1)]*6, [(2,0,1), (4,3), (5,)]),
                 ([2]*6, [(1,-1)]*6, [(2,0,1), (5,3,4)]),
                 ([3]*4, [(1,-1,1)]*4, [(1,0), (3,2)]),
                 ([2,3,2,3], [(1,1),(1,1,1)]*2, [(2,3,0,1)])]
        for dims, grading, blocks in cases:
            basis = basis_for(dims, grading)
            for complex_values in (False, True):
                v = rng.normal(size=basis.dimension)
                if complex_values:
                    v = v+1j*rng.normal(size=basis.dimension)
                v /= np.linalg.norm(v)
                state = native(v, basis)
                state.canonical_form(cutoff=0.)
                state.norm = 7.3
                with self.subTest(dims=dims, grading=grading, complex_values=complex_values):
                    self.check_physical(state, basis, blocks)

    def test_charge_blocks_gauges_and_native_fermion_signs(self):
        from tenpy.linalg.charges import LegCharge
        from tenpy.networks.site import BosonSite, FermionSite, SpinHalfSite, SpinHalfFermionSite
        for site, length, target in [(BosonSite(Nmax=2,conserve='N'),4,[4]),
                (FermionSite(conserve='N'),6,[3]), (FermionSite(conserve='parity'),6,[0]),
                (SpinHalfSite(conserve='Sz'),6,[0]),
                (SpinHalfFermionSite(cons_N='N',cons_Sz='Sz'),4,[4,0])]:
            source, _ = mps_spectrum_test.FiniteSchmidtSpectrum.make_state(site, length, target)
            grading = np.rint(site.JW.to_ndarray().diagonal()).astype(int).tolist()
            basis = basis_for([site.dim]*length, [grading]*length)
            blocks = [(i+1,i) for i in range(0,length,2)]
            for gauge in ('original','internal','outer'):
                state = source.copy()
                if gauge == 'internal':
                    charges = np.random.default_rng(3).integers(-3,4,(length,state.chinfo.qnumber))
                    charges[-1] = state.get_total_charge()-charges[:-1].sum(axis=0)
                    state.gauge_total_charge(charges)
                elif gauge == 'outer':
                    vl, vr = state.outer_virtual_legs()
                    shifted = LegCharge.from_qflat(state.chinfo,
                        state.chinfo.make_valid(vl.to_qflat()+7),qconj=vl.qconj)
                    state.gauge_total_charge(None, shifted, vr)
                with self.subTest(site=type(site).__name__, target=target, gauge=gauge):
                    result = self.check_physical(state, basis, blocks)
                    swapped = state.copy()
                    order = sum((list(b) for b in blocks), [])
                    swapped.permute_sites(np.argsort(order),
                        trunc_par={'chi_max':None,'svd_min':0.,'trunc_cut':0.})
                    np.testing.assert_allclose(result[-1]['weighted_action'].to_ndarray()[0,0],
                                               state.overlap(swapped), atol=3e-13, rtol=0)

    def test_degenerate_cat_and_product_are_not_topological_labels(self):
        basis = basis_for([2]*6)
        for rows in ([0], [0,63], [int('010101',2),int('101010',2)]):
            v = np.zeros(64); v[rows] = len(rows)**-.5
            state = native(v,basis); state.canonical_form(cutoff=0.)
            results = self.check_physical(state,basis,[(1,0),(3,2),(5,4)])
            for result in results:
                self.assertEqual(set(result), {'bond','weighted_action','probabilities'})

    def test_weak_schmidt_values_and_nonsymmetric_support(self):
        from tenpy.linalg import np_conserved as npc
        from tenpy.networks.mps import MPS
        from tenpy.networks.site import SpinHalfSite
        site = SpinHalfSite(conserve='Sz')
        basis = basis_for([2]*8)
        for weak in (1e-3,1e-6,1e-10,1e-12):
            amplitudes = (1+.03*np.arange(16))*np.exp(.2j*np.arange(16))
            amplitudes[3] = weak
            wave = np.zeros((16,16),complex)
            wave[np.arange(16),15-np.arange(16)] = amplitudes
            wave /= np.linalg.norm(wave)
            state = MPS.from_full([site]*8,npc.Array.from_ndarray(wave.reshape((2,)*8),
                [site.leg]*8,qtotal=[0],labels=[f'p{i}' for i in range(8)]),cutoff=0.,unit_cell_width=8)
            state.canonical_form(cutoff=0.)
            with self.subTest(weak=weak):
                result = self.check_physical(state,basis,[(3,0,1,2)])[0]
                a = result['weighted_action'].to_ndarray()
                self.assertGreater(np.linalg.norm(a @ a.conj().T-a.conj().T @ a),1e-5)
                # A valid nonsymmetric physical action is returned raw, without
                # assigning unstable eigenvalue phases to momentum labels.
                self.assertNotIn('momenta', result)

    def test_interacting_contract_cylinders(self):
        from scipy import linalg
        from tenpy.linalg import np_conserved as npc
        from tenpy.networks.mps import MPS
        from autotqft.lattice import interpret
        from autotqft.lattice.numerical_input import prepare_numerical_study
        from autotqft.lattice.physical_conditions import resolve_charges
        from autotqft.numerical.hamiltonian import Hamiltonian, mpo
        root = Path(__file__).resolve().parents[3]/'harness/benchmarks/numerical'
        for group, case, shape in [('set-1','102',[2,2]),('set-1','103',[3,2]),
                                   ('set-2','208-A',[4,2]),('set-2','209',[4,2])]:
            entry = root/group/f'case-{case}'
            doc = json.loads((entry/'model.json').read_text())
            doc['instance']['shape'], doc['instance']['periodic'] = shape, [False,True]
            # Choose chain coordinates with contiguous transverse rings; the
            # action must not infer physical rings from arbitrary chain chunks.
            doc['reference_order']['axes'] = [0,1]
            physical = prepare_numerical_study(doc,json.loads((entry/'physical_conditions.json').read_text()))
            model = interpret(physical['model']); h = Hamiltonian(model)
            condition = resolve_charges(model,physical['physical_conditions'])
            if condition is None:
                condition = {'charges':[[1,-1]]*len(h.basis.factors),'target':[0]}
            operator, indices = h.sector(**condition)
            _, columns = linalg.eigh(operator @ np.eye(len(indices),dtype=operator.dtype),subset_by_index=(0,0))
            v = np.zeros(h.basis.dimension,complex); v[indices] = columns[:,0]
            sites = mpo(model,charges=condition['charges'],moduli=condition.get('moduli')).H_MPO.sites
            state = MPS.from_full(sites,npc.Array.from_ndarray(v.reshape(h.basis.dimensions),
                [s.leg for s in sites],labels=[f'p{i}' for i in range(len(sites))]),cutoff=0.,unit_cell_width=len(sites))
            state.canonical_form(cutoff=0.)
            # Physical transverse translation, in the contract's actual order.
            by_cell = {}
            for i,(cell,name) in enumerate(h.basis.factors):
                by_cell.setdefault(cell[0],[]).append(i)
            blocks = []
            for ring in by_cell.values():
                lookup = {h.basis.factors[i]:i for i in ring}
                blocks.append(tuple(lookup[((cell[0],(cell[1]-1)%shape[1]),name)]
                                    for cell,name in (h.basis.factors[i] for i in ring)))
            with self.subTest(case=case):
                self.check_physical(state,h.basis,blocks)

    def test_symmetry_compatible_weighted_eigenvalues_include_weak_levels(self):
        from scipy.optimize import linear_sum_assignment
        basis = basis_for([2]*8)
        half = basis_for([2]*4)
        order = [3,0,1,2]
        action = np.column_stack([explicit_permutation(c,half,order) for c in np.eye(16).T])
        # Equal weights on each permutation orbit make rho commute with the
        # physical action. No inferred sector or selected low-energy template.
        for weak in (1e-3,1e-6,1e-10,1e-12):
            weights = np.ones(16)
            weights[[3,6,12,9]] = weak
            wave = np.zeros((16,16),complex)
            wave[np.arange(16),15-np.arange(16)] = weights
            wave /= np.linalg.norm(wave)
            state = native(wave.reshape(-1),basis); state.canonical_form(cutoff=0.)
            with self.subTest(weak=weak):
                measured = self.check_physical(state,basis,[order])[0]['weighted_action'].to_ndarray()
                physical = action @ wave @ wave.conj().T
                expected, actual = np.linalg.eigvals(physical), np.linalg.eigvals(measured)
                i,j = linear_sum_assignment(abs(expected[:,None]-actual[None,:]))
                np.testing.assert_allclose(actual[j],expected[i],atol=1e-13,rtol=0)
                np.testing.assert_allclose(measured @ measured.conj().T,
                                           measured.conj().T @ measured,atol=1e-14,rtol=0)
                # Absolute whole-matrix checks cannot detect loss of a tiny
                # block. Compare that block relatively in the same Schmidt
                # gauge, without asserting accuracy of nonnormal eigenphases.
                s = state.get_SR(3)
                selected = np.flatnonzero(s < weak/2)
                self.assertEqual(len(selected),4)
                left = left_vectors(state,4)[:,selected]
                reference = s[selected,None]*(left.conj().T @ action @ left)*s[None,selected]
                error = np.linalg.norm(measured[np.ix_(selected,selected)]-reference)
                self.assertLess(error/np.linalg.norm(reference),1e-12)

    def test_measurement_has_no_swap_svd_or_hidden_cut_choice(self):
        basis = basis_for([2]*6)
        v = np.random.default_rng(9).normal(size=64);v/=np.linalg.norm(v)
        state = native(v,basis); state.canonical_form(cutoff=0.)
        from tenpy.linalg import np_conserved as npc
        with patch.object(state,'permute_sites',side_effect=AssertionError('swap')),\
             patch.object(state,'canonical_form',side_effect=AssertionError('canonical')),\
             patch.object(npc.Array,'to_ndarray',side_effect=AssertionError('dense')),\
             patch.object(npc,'svd',side_effect=AssertionError('svd')):
            self.assertEqual([r['bond'] for r in mps_symmetry.permuted_prefixes(state,basis,[(1,0)])],[2])
        for blocks in ([],[(0,2)],[(0,1),(0,1)],[(0,False)],[(0,1),(2,3,4,5,6)]):
            with self.subTest(blocks=blocks),self.assertRaises(ValueError):
                list(mps_symmetry.permuted_prefixes(state,basis,blocks))


if __name__ == '__main__':
    unittest.main()
