"""Finite Schmidt spectra against physical reduced states, not virtual labels."""

import itertools
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from autotqft.numerical import mps, records
from autotqft.numerical.basis import ProductBasis


class FiniteSchmidtSpectrum(unittest.TestCase):
    @staticmethod
    def make_state(site, length, target, seed=463):
        from tenpy.linalg import np_conserved as npc
        from tenpy.networks.mps import MPS
        digits = np.array(list(itertools.product(range(site.dim), repeat=length)))
        totals = site.leg.chinfo.make_valid(site.leg.to_qflat()[digits].sum(axis=1))
        rng = np.random.default_rng(seed)
        v = rng.normal(size=len(digits))+1j*rng.normal(size=len(digits))
        v[np.any(totals != target, axis=1)] = 0
        v /= np.linalg.norm(v)
        state = MPS.from_full([site]*length, npc.Array.from_ndarray(
            v.reshape((site.dim,)*length), [site.leg]*length,
            labels=[f'p{i}' for i in range(length)], cutoff=0.),
            cutoff=0., unit_cell_width=length)
        state.canonical_form()
        return state, v

    def check_dense(self, state, column, bond):
        result = mps.schmidt_spectrum(state, bond=bond)
        dims = [s.dim for s in state.sites]
        width = int(np.prod(dims[:bond]))
        matrix = column.reshape(width, -1)
        rho = matrix @ matrix.conj().T
        digits = list(itertools.product(*(range(d) for d in dims[:bond])))
        physical = np.array([sum((state.sites[i].leg.to_qflat()[digit]
                                 for i, digit in enumerate(row)),
                                np.zeros(state.chinfo.qnumber, dtype=int)) for row in digits])
        physical = state.chinfo.make_valid(physical)
        p, labels = result['probabilities'], result['physical_charges']
        self.assertEqual(labels.shape, (len(p), state.chinfo.qnumber))
        self.assertAlmostEqual(result['probability_sum'], 1., places=13)
        for charge in np.unique(physical, axis=0):
            rows = np.flatnonzero(np.all(physical == charge, axis=1))
            expected = np.linalg.eigvalsh(rho[np.ix_(rows, rows)])
            measured = p[np.all(labels == charge, axis=1)]
            size = max(len(expected), len(measured))
            np.testing.assert_allclose(np.sort(np.pad(expected,(0,size-len(expected)))),
                np.sort(np.pad(measured,(0,size-len(measured)))), atol=3e-14, rtol=0)
        np.testing.assert_allclose(np.exp(-result['entanglement_energies']), p, atol=3e-16, rtol=0)
        native = np.exp(-state.entanglement_spectrum()[bond-1])
        np.testing.assert_allclose(np.sort(p), np.sort(native), atol=3e-16, rtol=0)
        json.dumps(records.json_values(result), allow_nan=False)
        return result

    def test_physical_charge_labels_survive_internal_and_outer_gauges(self):
        from tenpy.networks.site import BosonSite, FermionSite, SpinHalfSite, SpinHalfFermionSite
        from tenpy.linalg.charges import LegCharge
        cases = [(BosonSite(Nmax=2, conserve='N'), 4, [4]),
                 (FermionSite(conserve='N'), 6, [3]),
                 (FermionSite(conserve='parity'), 6, [0]),
                 (SpinHalfSite(conserve='Sz'), 6, [0]),
                 (SpinHalfFermionSite(cons_N='N', cons_Sz='Sz'), 4, [4,0])]
        for site, length, target in cases:
            source, v = self.make_state(site, length, target)
            for gauge in ('original', 'internal', 'outer'):
                state = source.copy()
                if gauge == 'internal':
                    q = np.random.default_rng(31).integers(-3, 4, (length, state.chinfo.qnumber))
                    q[-1] = state.get_total_charge()-q[:-1].sum(axis=0)
                    state.gauge_total_charge(q)
                if gauge == 'outer':
                    vl, vr = state.outer_virtual_legs()
                    shifted = LegCharge.from_qflat(state.chinfo,
                        state.chinfo.make_valid(vl.to_qflat()+7), qconj=vl.qconj)
                    state.gauge_total_charge(None, shifted, vr)
                actual = state.get_theta(0, length).to_ndarray().reshape(-1)
                np.testing.assert_allclose(actual, v, atol=4e-14, rtol=0)
                for bond in range(1, length):
                    with self.subTest(site=type(site).__name__, modulus=site.leg.chinfo.mod,
                                      gauge=gauge, bond=bond):
                        result = self.check_dense(state, v, bond)
                        self.assertEqual(result['charge_moduli'], state.chinfo.mod.tolist())
                        self.assertEqual(result['charge_names'], list(state.chinfo.names))

    def test_no_charge_and_nonunit_norm_do_not_invent_sectors(self):
        from tenpy.networks.site import SpinHalfSite
        state, column = self.make_state(SpinHalfSite(conserve=None), 6, [])
        for norm in (1., 2.7, 1e100):
            state.norm = norm
            result = self.check_dense(state, column, 3)
            self.assertEqual(result['physical_charges'].shape, (8, 0))
            self.assertEqual(result['charge_names'], [])
            self.assertEqual(state.norm, norm)

    def test_interacting_contract_cylinders_against_ed_reduced_states(self):
        from scipy import linalg
        from tenpy.linalg import np_conserved as npc
        from tenpy.networks.mps import MPS
        from autotqft.lattice import interpret
        from autotqft.lattice.numerical_input import prepare_numerical_study
        from autotqft.lattice.physical_conditions import resolve_charges
        from autotqft.numerical.hamiltonian import Hamiltonian, mpo
        root = Path(__file__).resolve().parents[3]/'harness/benchmarks/numerical'
        for group, case, shape in [('set-1','102',[2,2]), ('set-1','103',[3,2]),
                                   ('set-2','208-A',[4,2]), ('set-5','501',[4,2])]:
            with self.subTest(case=case):
                entry = root/group/f'case-{case}'
                doc = json.loads((entry/'model.json').read_text())
                doc['instance']['shape'] = shape
                doc['instance']['periodic'] = [False, True]
                physical = prepare_numerical_study(doc,
                    json.loads((entry/'physical_conditions.json').read_text()))
                model = interpret(physical['model'])
                h = Hamiltonian(model)
                conditions = resolve_charges(model, physical['physical_conditions'])
                if conditions is None:
                    # Explicit computational Sz=0 block of the unrestricted
                    # spin problem; not an imposed model condition or a claim
                    # about the location of its unrestricted ground state.
                    conditions = {'charges':[[1,-1]]*len(h.basis.factors), 'target':[0]}
                operator, indices = h.sector(**conditions)
                _, selected = linalg.eigh(operator @ np.eye(len(indices),dtype=operator.dtype),
                                          subset_by_index=(0,0))
                column = np.zeros(h.basis.dimension, np.complex128)
                column[indices] = selected[:,0]
                native = mpo(model, charges=conditions['charges'], moduli=conditions.get('moduli'))
                sites = native.H_MPO.sites
                state = MPS.from_full(sites, npc.Array.from_ndarray(
                    column.reshape(h.basis.dimensions), [site.leg for site in sites],
                    labels=[f'p{i}' for i in range(len(sites))], cutoff=0.),
                    cutoff=0., unit_cell_width=len(sites))
                state.canonical_form()
                # The solved vector, not an expected category spectrum, is the
                # reference. This qualifies a finite measurement, not DMRG or a phase.
                self.check_dense(state, column, len(sites)//2)

    def test_product_and_conventional_cat_have_their_actual_spectra(self):
        from tenpy.networks.mps import MPS
        from tenpy.networks.site import SpinHalfSite
        sites = [SpinHalfSite(conserve='Sz')]*6
        a = MPS.from_product_state(sites, ['up','down']*3, bc='finite', unit_cell_width=6)
        b = MPS.from_product_state(sites, ['down','up']*3, bc='finite', unit_cell_width=6)
        cat = a.add(b, 2**-.5, 2**-.5, cutoff=0.)
        cat.canonical_form()
        np.testing.assert_allclose(mps.schmidt_spectrum(a,bond=3)['probabilities'], [1.])
        result = mps.schmidt_spectrum(cat,bond=3)
        np.testing.assert_allclose(result['entanglement_energies'], [np.log(2)]*2, atol=1e-14)
        self.assertEqual(sorted(result['physical_charges'][:,0].tolist()), [-1,1])
        self.assertNotIn('topological_sector', result)

    def test_passive_graded_cut_and_storage_preserve_physical_labels(self):
        from tenpy.networks.site import FermionSite
        from autotqft.numerical.mps_s_test import explicit_permutation
        state, v = self.make_state(FermionSite(conserve='N'), 6, [3])
        basis = ProductBasis([((i,), 's') for i in range(6)], [(0,1)]*6, [(1,-1)]*6)
        changed, ordered, diagnostics = mps.prepare_cut(state, basis, region=[1,3,4],
            trunc_params={'chi_max':None,'svd_min':None,'trunc_cut':None})
        expected = explicit_permutation(v, basis, diagnostics['factor_order'])
        first = self.check_dense(changed, expected, diagnostics['bond'])
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'state.h5'
            mps.save(path, changed, ordered)
            restored, restored_basis = mps.load(path)
            self.assertEqual(restored_basis, ordered)
            second = self.check_dense(restored, expected, diagnostics['bond'])
            for label in np.unique(first['physical_charges'], axis=0):
                p1 = first['probabilities'][np.all(first['physical_charges'] == label, axis=1)]
                p2 = second['probabilities'][np.all(second['physical_charges'] == label, axis=1)]
                np.testing.assert_allclose(np.sort(p1), np.sort(p2), atol=3e-14)

    def test_read_does_not_copy_contract_or_recanonicalize(self):
        from tenpy.networks.mps import MPS
        from tenpy.networks.site import FermionSite
        state, _ = self.make_state(FermionSite(conserve='N'), 6, [3])
        original = state.get_SL(3).copy()
        with patch.object(MPS, 'canonical_form', side_effect=AssertionError('unexpected preparation')), \
             patch.object(MPS, 'copy', side_effect=AssertionError('unexpected copy')), \
             patch.object(MPS, 'get_theta', side_effect=AssertionError('unexpected contraction')):
            result = mps.schmidt_spectrum(state, bond=3)
        result['probabilities'][0] = 0
        result['physical_charges'][0] = -100
        np.testing.assert_array_equal(state.get_SL(3), original)
        self.assertTrue(np.all(mps.schmidt_spectrum(state, bond=3)['physical_charges'] >= 0))

    def test_tiny_schmidt_values_keep_finite_native_entanglement_energies(self):
        from autotqft.numerical.states_test import native, basis_for
        state = native(np.array([1.,0.,0.,1e-200]), basis_for([2,2]))
        result = mps.schmidt_spectrum(state,bond=1)
        self.assertEqual(len(result['probabilities']), 2)
        np.testing.assert_allclose(np.sort(result['entanglement_energies']),
                                   [0.,-2*np.log(1e-200)], atol=1e-12, rtol=0)
        # The probability cannot represent 1e-400 in double precision; its
        # finite logarithm remains available, as in native entanglement_spectrum.
        self.assertEqual(float(np.min(result['probabilities'])), 0.)
        np.testing.assert_allclose(np.sort(result['entanglement_energies']),
                                   state.entanglement_spectrum()[0], atol=1e-12)

    def test_invalid_and_unprepared_inputs_fail_without_physical_verdict(self):
        from tenpy.networks.site import FermionSite
        state, _ = self.make_state(FermionSite(conserve='N'), 6, [3])
        for bond in (0, 6, -1, 1.5, True):
            with self.subTest(bond=bond), self.assertRaises(ValueError):
                mps.schmidt_spectrum(state, bond=bond)
        state.form[0] = None
        with self.assertRaisesRegex(ValueError, 'canonical_form'):
            mps.schmidt_spectrum(state, bond=3)
        state.form[0] = (0.,1.)
        state.norm = 0
        with self.assertRaisesRegex(ValueError, 'nonzero'):
            mps.schmidt_spectrum(state, bond=3)


if __name__ == '__main__':
    unittest.main()
