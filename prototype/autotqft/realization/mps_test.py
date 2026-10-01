"""Small ED qualification of the optional finite MPS method and contractions."""

from copy import deepcopy
import importlib.util
import itertools
import json
import logging
import math
from pathlib import Path
import shutil
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import numpy as np
from scipy.linalg import eigh

from autotqft.lattice.model import interpret
from autotqft.lattice.operators import standard_local_space
from autotqft.realization import matrix_free, mps, observables
from autotqft.realization.numerical_precision import PrecisionError
from autotqft.realization.conserved_sectors_test import model_for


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
    def variance_state(self, doc, vector):
        from tenpy.linalg import np_conserved as npc
        from tenpy.networks.mps import MPS
        products, native = mps.compile_mpo(doc, memory_bytes=MEMORY)
        sites = native.lat.mps_sites()
        tensor = npc.Array.from_ndarray(vector.reshape(products.dimensions),
            [s.leg for s in sites], labels=[f'p{i}' for i in range(len(sites))])
        if len(sites) == 1:
            state = MPS.from_product_state(sites, [vector], bc='finite', dtype=vector.dtype,
                                           unit_cell_width=1)
        else:
            state = MPS.from_full(sites, tensor, bc='finite', cutoff=0., normalize=True,
                                  unit_cell_width=len(sites))
        return mps.MPSResult(products.model, state, 0., {'sector': None})

    def test_trial_expectations_prepare_each_ordered_word_once(self):
        doc = document('spinless_fermion', complex_action=True)
        _, vectors = eigh(dense(doc))
        results = [self.variance_state(doc, vectors[:, i]) for i in (0, -1)]
        words = {'number': [('n', 0)], 'winding': [('ad', 3), ('a', 0)],
                 'empty': [('a', 0), ('ad', 0)], 'occupied': [('ad', 0), ('a', 0)]}
        words = {name: [{'factor_index': i, 'operator': op} for op, i in word]
                 for name, word in words.items()}
        with patch.object(mps, 'compile_local_products', wraps=mps.compile_local_products) as compiler:
            values, estimate = mps.product_expectations(results, words, memory_bytes=MEMORY)
        self.assertEqual(compiler.call_count, len(words))
        self.assertLess(estimate['estimated_peak_bytes'], MEMORY)
        for name, word in words.items():
            action = dense(observables.product_document(results[0].model, word))
            expected = [np.vdot(vectors[:, i], action @ vectors[:, i]) for i in (0, -1)]
            np.testing.assert_allclose(values[name], expected, atol=2e-13)
        small, _ = mps.product_expectations(results, words, memory_bytes=1)
        for name in words:
            np.testing.assert_allclose(small[name], values[name], atol=2e-13)

    def test_native_variance_matches_same_state_ed_without_full_ket(self):
        from tenpy.networks.mps import MPS
        original_theta = MPS.get_theta
        def local_only(state, i, n=2, **kwargs):
            if n > 2:
                raise AssertionError('Variance must not expand a physical ket.')
            return original_theta(state, i, n=n, **kwargs)
        for family, complex_action, n in itertools.product(FAMILIES, (False, True), (1, 3)):
            with self.subTest(family=family, complex=complex_action, sites=n):
                doc = document(family, n=n, complex_action=complex_action)
                H = dense(doc)
                _, vectors = eigh(H)
                vector = vectors[:, 0]+.37*vectors[:, -1]
                vector /= np.linalg.norm(vector)
                mean = np.vdot(vector, H@vector).real
                reference = np.linalg.norm(H@vector-mean*vector)**2
                result = self.variance_state(doc, vector)
                result.state.norm = 2.5
                before = [b.copy() for b in result.state._B]
                with patch.object(MPS, 'get_theta', local_only):
                    measured = mps.energy_variance(result, memory_bytes=MEMORY)
                self.assertAlmostEqual(measured['variance']/reference, 1., places=11)
                self.assertAlmostEqual(measured['energy'], mean, places=11)
                self.assertEqual(measured['status'], 'resolved_above_roundoff_indicator')
                self.assertEqual(measured['resource_estimate']['scalar_dtype'], H.dtype.name)
                from tenpy.linalg import np_conserved as npc
                self.assertTrue(all(npc.norm(a-b) == 0 for a, b in zip(before, result.state._B)))
                self.assertEqual(result.state.norm, 2.5)

    def test_variance_planning_needs_no_state_contraction(self):
        from tenpy.networks.mpo import MPO
        from tenpy.networks.mps import MPS
        for family, complex_action in [('spin_half', False), ('spinful_fermion', True)]:
            with self.subTest(family=family):
                doc = document(family, n=3, complex_action=complex_action)
                _, vectors = eigh(dense(doc))
                result = self.variance_state(doc, vectors[:, 0]+.37*vectors[:, -1])
                with patch.object(MPO, 'variance', side_effect=AssertionError('No planning contraction')), \
                     patch.object(MPO, 'expectation_value', side_effect=AssertionError('No planning contraction')), \
                     patch.object(MPS, 'overlap', side_effect=AssertionError('No planning contraction')):
                    planned = mps.energy_variance_estimate(doc, bonds=list(map(int, result.state.chi)),
                        resident=mps.state_bytes(result.state), dtype=result.state.dtype, memory_bytes=MEMORY,
                        sector=result.diagnostics.get('sector'), charge_layout=mps.state_charge_layout(result.state))
                events = []
                measured = mps.energy_variance(result, memory_bytes=MEMORY, observer=events.append)
                self.assertEqual(planned, measured['resource_estimate'])
                self.assertGreater(measured['variance'], 0.)
                self.assertEqual([event['phase'] for event in events if event['phase'].startswith('mps_variance')],
                    ['mps_variance_start', 'mps_variance_center_start', 'mps_variance_center_return',
                     'mps_variance_second_moment_start',
                     'mps_variance_second_moment_return', 'mps_variance_return'])
                self.assertGreaterEqual(measured['centering_elapsed_seconds'], 0.)
                self.assertGreaterEqual(measured['second_moment_elapsed_seconds'], 0.)
                self.assertLessEqual(measured['centering_elapsed_seconds']+measured['second_moment_elapsed_seconds'],
                                     measured['contraction_elapsed_seconds'])

    def test_variance_centering_failure_preserves_state_and_reports_progress(self):
        from tenpy.networks.mpo import MPO
        from tenpy.linalg import np_conserved as npc
        doc = document('spin_half', n=3, complex_action=True)
        _, vectors = eigh(dense(doc))
        result = self.variance_state(doc, vectors[:, 0]+.37*vectors[:, -1])
        before = [b.copy() for b in result.state._B]
        events = []
        with patch.object(MPO, '__add__', side_effect=RuntimeError('Native centering failed')):
            with self.assertRaisesRegex(RuntimeError, 'Native centering failed'):
                mps.energy_variance(result, memory_bytes=MEMORY, observer=events.append)
        self.assertEqual([event['phase'] for event in events if event['phase'].startswith('mps_variance')],
                         ['mps_variance_start', 'mps_variance_center_start', 'mps_variance_failure'])
        self.assertTrue(all(npc.norm(a-b) == 0 for a, b in zip(before, result.state._B)))

    def test_variance_energy_origins_scales_excited_states_and_signed_roundoff(self):
        from tenpy.networks.mpo import MPO
        base = document('spin_half', complex_action=True)
        H = dense(base)
        _, vectors = eigh(H)
        for scale, shift, index in itertools.product((1e-12, 1., 1e6), (0, 10**12), (0, 2, None)):
            with self.subTest(scale=scale, shift=shift, index=index):
                doc = deepcopy(base)
                for term in doc['terms']:
                    term['coefficient'] = {'multiply': [scale, term['coefficient']]}
                if shift:
                    add(doc, 4*shift, [('z', 0), ('z', 0)])
                vector = vectors[:, index] if index is not None else (vectors[:, 0]+.001*vectors[:, 1])/math.sqrt(1+1e-6)
                mean = np.vdot(vector, H@vector).real
                reference = np.linalg.norm(H@vector-mean*vector)**2
                result = self.variance_state(doc, vector)
                measured = mps.energy_variance(result, memory_bytes=MEMORY)
                self.assertLess(abs(measured['variance']/scale**2-reference), 2e-13)
                self.assertAlmostEqual(measured['reduced_energy']/scale, mean, places=12)
                self.assertEqual(measured['scalar_offset'], shift)
                if index is not None:
                    self.assertEqual(measured['status'], 'roundoff_limited')
                    self.assertIsNone(measured['residual_norm_estimate'])
                else:
                    self.assertEqual(measured['status'], 'resolved_above_roundoff_indicator')
        doc = document('spin_half'); doc['terms'] = []
        result = self.variance_state(doc, np.eye(16, dtype=np.float64)[:, 0])
        self.assertEqual(mps.energy_variance(result, memory_bytes=MEMORY)['variance'], 0.)
        result = self.variance_state(base, vectors[:, 0])
        measured = mps.energy_variance(result, memory_bytes=MEMORY)
        self.assertGreaterEqual(measured['elapsed_seconds'], measured['contraction_elapsed_seconds'])
        self.assertGreaterEqual(measured['contraction_elapsed_seconds'], 0.)
        # The double-MPO stage retains its estimate independently of the prior.
        underestimated = mps.energy_variance(result, memory_bytes=1)
        self.assertEqual(underestimated['variance'], measured['variance'])
        self.assertEqual(underestimated['resource_estimate']['double_mpo_workspace_bytes'],
                         measured['resource_estimate']['double_mpo_workspace_bytes'])
        for value, status in ((-1e-16, 'roundoff_limited'), (-1., 'numerically_inconsistent'),
                              (1j, 'numerically_inconsistent')):
            with patch.object(MPO, 'variance', return_value=value):
                measured = mps.energy_variance(result, memory_bytes=MEMORY)
            self.assertEqual(measured['status'], status)
            self.assertIsNone(measured['residual_norm_estimate'])
            if value.real < 0:
                self.assertLess(measured['variance'], 0.)

        # A tiny but nonzero ground gap permits tiny variance and order-one
        # observable bias simultaneously, even with a perfectly accurate MPS.
        doc = document('spin_half', n=3); doc['terms'] = []
        for i in range(3):
            add(doc, {'rational': [-1, 10**8]} if i == 0 else -1, [('z', i)])
        H = dense(doc); energies, vectors = eigh(H)
        mixed = (vectors[:, 0]+vectors[:, 1])/math.sqrt(2.)
        result = self.variance_state(doc, mixed)
        measured = mps.energy_variance(result, memory_bytes=MEMORY)
        mean = np.vdot(mixed, H@mixed).real
        self.assertLess(np.linalg.norm(H@mixed-mean*mixed)**2, 1e-14)
        self.assertGreater(energies[1]-energies[0], 0.)
        z = dense(observables.product_document(result.model, [{'factor_index': 0, 'operator': 'z'}]))
        self.assertGreater(abs(np.vdot(mixed, z@mixed)-np.vdot(vectors[:, 0], z@vectors[:, 0])), .49)
        self.assertEqual(measured['status'], 'roundoff_limited')

    def test_variance_in_conserved_spaces_and_inaccurate_warm_start(self):
        for family in FAMILIES:
            with self.subTest(family=family):
                doc, charges = model_for(family, complex_hopping=True)
                target = (len(charges[0]['local_values'][0])-1) % 2 if family.startswith('spin_') else 2
                options = {**OPTIONS, 'max_sweeps': 1, 'min_sweeps': 1,
                           'trunc_params': {'chi_max': 1, 'svd_min': 1e-14}}
                result = mps.solve(doc, options=options, memory_bytes=MEMORY,
                    sector={'charges': charges, 'label': [target]})
                measured = mps.energy_variance(result, memory_bytes=MEMORY)
                vector = ket(result.state); vector /= np.linalg.norm(vector)
                H = dense(doc); mean = np.vdot(vector, H@vector).real
                self.assertLess(abs(measured['variance']-np.linalg.norm(H@vector-mean*vector)**2), 2e-11)
                refined = mps.solve(doc, options=OPTIONS, memory_bytes=MEMORY,
                                   sector=result.diagnostics['sector'], initial=result)
                self.assertLessEqual(refined.energy, result.energy+1e-10)

    def test_constrained_candidates_match_complete_ed_in_all_local_spaces(self):
        from tenpy.networks.mps import MPS
        original_theta = MPS.get_theta
        def local_only(state, i, n=2, **kwargs):
            if n > 2:
                raise AssertionError('Constrained DMRG must not expand a physical ket.')
            return original_theta(state, i, n=n, **kwargs)
        for family in FAMILIES:
            with self.subTest(family=family):
                doc = document(family, n=3, complex_action=family in ('spin_half', 'spinless_fermion'))
                H = dense(doc)
                energies, vectors = eigh(H)
                results, columns = [], []
                for k in range(3):
                    with patch.object(MPS, 'get_theta', local_only):
                        result = mps.solve(doc, options=OPTIONS, memory_bytes=MEMORY,
                                           seed=k, orthogonal_to=results)
                    v = ket(result.state)
                    v /= np.linalg.norm(v)
                    self.assertLess(abs(result.energy-energies[k]), 2e-9)
                    self.assertLess(np.linalg.norm(H @ v - result.energy * v), 2e-6)
                    eigenspace = vectors[:, abs(energies-energies[k]) < 1e-8]
                    self.assertLess(np.linalg.norm(v-eigenspace@(eigenspace.conj().T@v)), 2e-6)
                    if results:
                        self.assertLess(result.diagnostics['orthogonality']['maximum_absolute_overlap'], 2e-7)
                    results.append(result)
                    columns.append(v)
                frame = np.column_stack(columns)
                np.testing.assert_allclose(frame.conj().T@frame, np.eye(3), atol=2e-7)

    def test_constrained_native_solvers_preserve_energy_zero_and_inputs(self):
        for method in ('default', 'lanczos', 'ED_block'):
            unshifted = []
            for shift in (0, 20):
                doc = document('spin_half')
                if shift:
                    add(doc, 4*shift, [('z', 0), ('z', 0)])
                options = {**OPTIONS, 'diag_method': method}
                energies, _ = eigh(dense(doc))
                ground = mps.solve(doc, options=options, memory_bytes=MEMORY)
                ground.state.norm = 2.5
                with tempfile.TemporaryDirectory() as directory:
                    path = Path(directory)/'state.h5'
                    ground.save(path)
                    original = path.read_bytes()
                    excluded = mps.load_result(path)
                    before = [b.copy() for b in excluded.state._B]
                    result = mps.solve(doc, options=options, memory_bytes=MEMORY,
                                       orthogonal_to=[excluded], seed=7)
                    self.assertEqual(path.read_bytes(), original)
                    self.assertEqual(excluded.state.norm, 2.5)
                    from tenpy.linalg import np_conserved as npc
                    self.assertTrue(all(npc.norm(a-b) == 0 for a, b in zip(before, excluded.state._B)))
                self.assertLess(abs(result.energy-energies[1]), 2e-9)
                self.assertLess(result.diagnostics['orthogonality']['maximum_absolute_overlap'], 2e-7)
                self.assertLess(result.diagnostics['projection_energy_shift'], 0.)
                self.assertEqual(result.diagnostics['sweep_energy_convention'], 'native shifted MPO')
                unshifted.append(ket(result.state))
            self.assertAlmostEqual(abs(np.vdot(*unshifted)), 1., places=8)

    def test_constrained_native_sector_costs_and_inaccurate_reference(self):
        doc = document('spinless_fermion', complex_action=True)
        sector = {'charges': [{'kind': 'sum', 'local_values': [[0, 1]]*4}], 'label': [2]}
        first = mps.solve(doc, options=OPTIONS, memory_bytes=MEMORY, sector=sector)
        second = mps.solve(doc, options=OPTIONS, memory_bytes=MEMORY, sector=sector, orthogonal_to=[first])
        indices = np.array([i for i in range(16) if i.bit_count() == 2])
        expected = eigh(dense(doc)[np.ix_(indices, indices)], eigvals_only=True)
        self.assertAlmostEqual(second.energy, expected[1], places=9)
        self.assertLess(abs(first.overlap(second)), 2e-7)
        with patch('tenpy.algorithms.dmrg.TwoSiteDMRGEngine', side_effect=AssertionError('Planning only')):
            base = mps.storage_estimate(doc, options=OPTIONS, memory_bytes=MEMORY, sector=sector)
            experiment_id = mps.storage_estimate(doc, options=OPTIONS, memory_bytes=MEMORY, sector=sector,
                                        orthogonal_to=[first, second])
        self.assertGreater(experiment_id['estimated_peak_bytes'], base['estimated_peak_bytes'])
        self.assertEqual(experiment_id['orthogonal_state_count'], 2)
        self.assertGreater(experiment_id['orthogonal_environment_bytes'], 0)
        self.assertGreater(experiment_id['orthogonal_state_bytes'], 2*mps.state_bytes(first.state))
        with self.assertRaisesRegex(ValueError, 'identical physical model and native sector'):
            mps.solve(doc, options=OPTIONS, memory_bytes=MEMORY, orthogonal_to=[first])
        # Orthogonality to an inaccurate variational reference is insufficient
        # to identify the next true eigenstate, even with a large output bond.
        doc = document('spin_half')
        poor = mps.solve(doc, options={**OPTIONS, 'trunc_params': {'chi_max': 1}}, memory_bytes=MEMORY)
        result = mps.solve(doc, options=OPTIONS, memory_bytes=MEMORY, orthogonal_to=[poor])
        vector = ket(result.state)
        self.assertLess(abs(poor.overlap(result)), 1e-7)
        self.assertGreater(np.linalg.norm(dense(doc)@vector-result.energy*vector), 1e-4)
        self.assertEqual(result.summary()['quality']['status'], 'variational_state_returned')
        self.assertNotIn('eigenvalue_index', result.summary())

    def test_projection_shift_does_not_grow_with_unitary_string_length(self):
        doc = document('spin_half', n=24)
        doc['terms'], doc['domains'] = [], {}
        add(doc, -2**24, [('z', i) for i in range(24)])
        # This dimension-2**24 string has operator norm one, not sqrt(dim).
        # No dense physical matrix or eigensolve is required to check the bound.
        products, native = mps.compile_mpo(doc, memory_bytes=MEMORY, orthogonal_projection=True)
        self.assertEqual(products.projection_norm_upper_estimate, 1.)
        self.assertEqual(products.projection_energy_shift, -2.)
        self.assertEqual(native.H_MPO.dtype, np.dtype('float64'))

    def test_constrained_energy_origin_respects_small_physical_units(self):
        doc = document('spin_half')
        for term in doc['terms']:
            term['coefficient'] = {'multiply': [{'rational': [1, 10**12]}, term['coefficient']]}
        H = dense(doc)
        energies, columns = eigh(H)
        ground = mps.solve(doc, options=OPTIONS, memory_bytes=MEMORY)
        result = mps.solve(doc, options=OPTIONS, memory_bytes=MEMORY, orthogonal_to=[ground])
        self.assertLess(abs(result.diagnostics['projection_energy_shift']), 1e-10)
        self.assertLess(abs(result.energy-energies[1])/np.linalg.norm(H), 1e-12)
        self.assertAlmostEqual(abs(np.vdot(ket(result.state), columns[:, 1])), 1., places=8)

    def test_constrained_progress_and_passive_observation_failure(self):
        doc = document('spin_half', n=3)
        first = mps.solve(doc, options=OPTIONS, memory_bytes=MEMORY)
        events = []
        result = mps.solve(doc, options=OPTIONS, memory_bytes=MEMORY, orthogonal_to=[first], observer=events.append)
        counts = [(e['completed'], e['total']) for e in events if e['phase'] == 'dmrg_orthogonality_progress']
        self.assertEqual(counts, [(1, 1)])
        self.assertAlmostEqual([e['E'] for e in events if e['phase'] == 'dmrg_sweep'][-1], result.energy, places=10)
        def broken(event):
            raise RuntimeError('passive observer')
        other = mps.solve(doc, options=OPTIONS, memory_bytes=MEMORY, orthogonal_to=[first], observer=broken)
        self.assertEqual(result.energy, other.energy)
        np.testing.assert_array_equal(ket(result.state), ket(other.state))
        events.clear()
        with patch.object(mps.MPSResult, 'overlap', side_effect=RuntimeError('reference contraction failed')):
            with self.assertRaisesRegex(RuntimeError, 'reference contraction failed'):
                mps.solve(doc, options=OPTIONS, memory_bytes=MEMORY, orthogonal_to=[first], observer=events.append)
        self.assertIn('dmrg_orthogonality_start', [e['phase'] for e in events])
        self.assertEqual(events[-1]['phase'], 'dmrg_failure')

    def test_native_krylov_warnings_survive_observation_and_retention(self):
        from tenpy.algorithms.dmrg import TwoSiteDMRGEngine
        from autotqft.realization.numerical_program import progress_event
        doc = document('spin_half', n=3)
        baseline = mps.solve(doc, options=OPTIONS, memory_bytes=MEMORY)
        native_run = TwoSiteDMRGEngine.run
        logger = logging.getLogger('tenpy.linalg.krylov_based')
        message = 'poorly conditioned H matrix in KrylovBased! |psi_0| = %f'
        def warning_then_run(engine):
            logger.warning(message, .875676)
            logger.warning('PRIVATE_NATIVE_LOG_CANARY')
            foreign = logger.makeRecord(logger.name, logging.WARNING, '', 0, message, (.5,), None)
            foreign.thread = -1
            logger.handle(foreign)
            return native_run(engine)
        events = []
        with self.assertLogs(logger, logging.WARNING):
            handlers = list(logger.handlers)
            with patch.object(TwoSiteDMRGEngine, 'run', warning_then_run):
                result = mps.solve(doc, options=OPTIONS, memory_bytes=MEMORY, observer=events.append)
                def broken(event):
                    raise RuntimeError('observer unavailable')
                other = mps.solve(doc, options=OPTIONS, memory_bytes=MEMORY, observer=broken)
            self.assertEqual(logger.handlers, handlers)
            def warning_then_fail(engine):
                logger.warning(message, 1.1)
                raise RuntimeError('native failure')
            with patch.object(TwoSiteDMRGEngine, 'run', warning_then_fail):
                with self.assertRaisesRegex(RuntimeError, 'native failure'):
                    mps.solve(doc, options=OPTIONS, memory_bytes=MEMORY)
            self.assertEqual(logger.handlers, handlers)
        warnings = [e for e in events if e['phase'] == 'dmrg_krylov_warning']
        self.assertEqual(warnings, [{'phase': 'dmrg_krylov_warning', 'warning_count': 1,
                                    'krylov_vector_norm': .875676}])
        self.assertEqual(progress_event({**warnings[0], 'detail': 'PRIVATE_NATIVE_LOG_CANARY'}), warnings[0])
        self.assertNotIn('PRIVATE_NATIVE_LOG_CANARY', json.dumps(events))
        for current in (result, other):
            self.assertEqual(current.diagnostics['krylov_reconstruction_norms'], [.875676])
            self.assertEqual(current.energy, baseline.energy)
            np.testing.assert_array_equal(ket(current.state), ket(baseline.state))
        with tempfile.TemporaryDirectory() as root:
            path = Path(root)/'state.h5'
            result.save(path)
            self.assertEqual(mps.load_result(path).diagnostics['krylov_reconstruction_norms'], [.875676])

    def test_sparse_charge_count_bounds_all_allowed_populations(self):
        for mod, keys in (((1,), [(-1,), (0,), (2,)]),
                          ((2,), [(0,), (1,)]),
                          ((1, 2), [(0, 0), (1, 0), (1, 1)])):
            left = dict(zip(keys, range(1, len(keys)+1)))
            right = {q: 2 for q in keys}
            kernel = {}
            for a, b in itertools.product(keys, repeat=2):
                q = tuple(y-x if m == 1 else (y-x) % m for x, y, m in zip(a, b, mod))
                kernel[q] = 1+sum(abs(v) for v in q)
            # Compare against independent enumeration of every small feasible
            # virtual population, including fixed populations and empty sums.
            for lt, rt in itertools.product((0, 2, sum(left.values())), (0, 2, sum(right.values()))):
                expected = 0
                for a in itertools.product(*(range(v+1) for v in left.values())):
                    if sum(a) > lt:
                        continue
                    for b in itertools.product(*(range(v+1) for v in right.values())):
                        if sum(b) > rt:
                            continue
                        value = sum(x*y*kernel.get(tuple(v-u if m == 1 else (v-u) % m
                            for u, v, m in zip(qa, qb, mod)), 0)
                            for (qa, x), (qb, y) in itertools.product(zip(left, a), zip(right, b)))
                        expected = max(expected, value)
                bound = mps._charge_outer_bound(left, right, lt, rt, kernel, mod)
                self.assertGreaterEqual(bound, expected)
                if lt == sum(left.values()) and rt == sum(right.values()):
                    self.assertEqual(bound, expected)

    def test_charge_workspace_bounds_cover_native_sweeps_and_swaps(self):
        from tenpy.algorithms.mps_common import TwoSiteH, Sweep
        from tenpy.linalg import np_conserved as npc
        from autotqft.realization import mps_observables as native
        doc = document('spinless_fermion', n=8, complex_action=True)
        number = {'kind': 'sum', 'local_values': [[0, 1]]*8}
        parity = {'kind': 'product', 'local_values': [[1, -1]]*8}
        sectors = ({'charges': [number], 'label': [1]},
                   {'charges': [number], 'label': [4]},
                   {'charges': [parity], 'label': [1]},
                   {'charges': [number, parity], 'label': [4, 1]})
        for sector, combine, mixer in itertools.product(sectors, (False, True), (False, True)):
            with self.subTest(sector=sector['label'], combine=combine, mixer=mixer):
                options = {**OPTIONS, 'trunc_params': {'chi_max': 16}, 'max_sweeps': 3,
                           'N_sweeps_check': 1, 'max_N_for_ED': 4, 'combine': combine, 'mixer': mixer}
                plan = mps.storage_estimate(doc, options=options, memory_bytes=MEMORY, sector=sector)
                self.assertEqual(plan['charge_blocks_counted'], not mixer)
                action, update, contract = TwoSiteH.matvec, Sweep.update_env, npc.tensordot
                actual = []
                def matvec(effective, theta):
                    if effective.combine:
                        stored = sum(int(t.size)*t.dtype.itemsize for t in (effective.LHeff, effective.RHeff))
                        self.assertLessEqual(stored, plan['local_workspaces'][effective.i0]['effective_action_bytes'])
                    def contraction(*args, **kwargs):
                        value = contract(*args, **kwargs)
                        self.assertLessEqual(int(value.size)*value.dtype.itemsize,
                            plan['local_workspaces'][effective.i0]['contraction_intermediate_bytes'])
                        actual.append(int(value.size))
                        return value
                    with patch.object(npc, 'tensordot', side_effect=contraction):
                        return action(effective, theta)
                def update_env(engine, **kwargs):
                    answer = update(engine, **kwargs)
                    env = engine.env
                    stored = sum(int(env.cache[k].size)*env.cache[k].dtype.itemsize
                                 for k in env._LP_keys+env._RP_keys if k in env.cache)
                    self.assertLessEqual(stored, plan['environment_bytes_upper_bound'])
                    tensors = sum(int(b.size)*b.dtype.itemsize for b in engine.psi._B)
                    self.assertLessEqual(tensors, plan['mps_bytes_upper_bound'])
                    return answer
                with patch.object(TwoSiteH, 'matvec', matvec), patch.object(Sweep, 'update_env', update_env):
                    result = mps.solve(doc, options=options, memory_bytes=MEMORY, sector=sector)
                self.assertTrue(actual)
                order = [1, 3, 5, 7, 0, 2, 4, 6]
                layout = mps.state_charge_layout(result.state)
                planned = native._swap_layout([2]*8, result.state.chi, order,
                    native._sector_cuts([2]*8, sector), charge_layout=layout)
                state, _ = native._prepare(result, order)
                self.assertLessEqual(sum(int(b.size)*b.dtype.itemsize for b in state._B), planned['tensor_bytes'])
                self.assertTrue(all(a <= b for a, b in zip(state.chi, planned['bond_bounds'][1:-1])))

    def test_retained_planning_reads_blocks_without_tensor_payloads(self):
        import h5py
        doc = document('spinless_fermion', n=6, complex_action=True)
        sector = {'charges': [{'kind': 'sum', 'local_values': [[0, 1]]*6}], 'label': [3]}
        result = mps.solve(doc, options=OPTIONS, memory_bytes=MEMORY, sector=sector)
        result.state.convert_form('A')
        with patch.object(result.state, '_scale_axis_B', side_effect=AssertionError('No gauge conversion in planning')):
            resident = mps.state_bytes(result.state)
            layout = mps.state_charge_layout(result.state)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'state.h5'
            result.save(path)
            getitem = h5py.Dataset.__getitem__
            def metadata_only(dataset, selection, **kwargs):
                if '/blocks/' in dataset.name:
                    raise AssertionError('Planning must not read tensor amplitudes')
                return getitem(dataset, selection, **kwargs)
            with patch.object(h5py.Dataset, '__getitem__', metadata_only), \
                 patch('tenpy.tools.hdf5_io.load_from_hdf5', side_effect=AssertionError('Native load')):
                planned = mps.retained_storage(path)
            self.assertGreaterEqual(planned['retained_bytes'], resident)
            self.assertEqual(planned['charge_layout'], layout)

    def test_cost_plans_native_cache_and_optional_dense_workspaces(self):
        doc = document('spin_half', n=12)
        options = dict(OPTIONS, diag_method='lanczos')
        options['trunc_params'] = {'chi_max': 32}
        options['lanczos_params'] = {'N_max': 20}
        with patch('tenpy.algorithms.dmrg.TwoSiteDMRGEngine', side_effect=AssertionError('No solve in planning')):
            base = mps.storage_estimate(doc, options=options, memory_bytes=MEMORY)
            larger = mps.storage_estimate(doc, options={**options, 'lanczos_params': {'N_max': 80}}, memory_bytes=MEMORY)
            reduced_cache = mps.storage_estimate(doc, options={**options,
                'lanczos_params': {'N_max': 80, 'N_cache': 4}}, memory_bytes=MEMORY)
            dense_plan = mps.storage_estimate(doc, options={**options, 'diag_method': 'ED_block'}, memory_bytes=MEMORY)
            more_sweeps = mps.storage_estimate(doc, options={**options, 'max_sweeps': 64}, memory_bytes=MEMORY)
        for field in ('mps_bytes_upper_bound', 'environment_bytes_upper_bound', 'local_solve_peak_bytes'):
            self.assertEqual(more_sweeps[field], base[field])
        self.assertGreater(more_sweeps['native_statistics_bytes'], base['native_statistics_bytes'])
        self.assertEqual(base['bond_dimensions_upper_bound'][0], 1)
        self.assertEqual(base['bond_dimensions_upper_bound'][-1], 1)
        self.assertEqual(base['lanczos_cached_vectors'], 20)
        self.assertEqual(larger['lanczos_cached_vectors'], 80)
        self.assertGreater(larger['estimated_peak_bytes'], base['estimated_peak_bytes'])
        self.assertLess(reduced_cache['local_solve_peak_bytes'], larger['local_solve_peak_bytes'])
        self.assertGreater(dense_plan['local_solve_peak_bytes'], larger['local_solve_peak_bytes'])
        self.assertTrue(all(row['dense_local_bytes'] == 0 for row in base['local_workspaces']))

    def test_default_dense_workspace_does_not_grow_with_inactive_lanczos_bonds(self):
        doc = document('spin_half', n=12)
        for combine in (False, True):
            options = {**OPTIONS, 'combine': combine, 'max_N_for_ED': 8}
            plans = [mps.storage_estimate(doc, options={**options, 'trunc_params': {'chi_max': chi}},
                                         memory_bytes=MEMORY) for chi in (16, 32)]
            # Both caps exceed the native dense threshold on this middle bond.
            # Earlier dense calls remain possible, but their dimensions cannot
            # be those of the later large-bond Lanczos call.
            self.assertEqual(plans[0]['local_workspaces'][5]['dense_local_bytes'],
                             plans[1]['local_workspaces'][5]['dense_local_bytes'])
            self.assertGreater(plans[1]['local_solve_peak_bytes'], plans[0]['local_solve_peak_bytes'])
        never_dense = mps.storage_estimate(doc, options={**OPTIONS, 'max_N_for_ED': 4}, memory_bytes=MEMORY)
        self.assertTrue(all(row['dense_local_bytes'] == 0 for row in never_dense['local_workspaces']))
        explicit = mps.storage_estimate(doc, options={**OPTIONS, 'diag_method': 'ED_block',
            'max_N_for_ED': 4}, memory_bytes=MEMORY)
        self.assertTrue(all(row['dense_local_bytes'] > 0 for row in explicit['local_workspaces']))

    def test_native_dense_constructions_and_lanczos_match_small_complete_ed(self):
        from tenpy.algorithms import dmrg
        from tenpy.linalg import np_conserved as npc
        diagonalize = dmrg.full_diag_effH
        for complex_action, combine in itertools.product((False, True), repeat=2):
            with self.subTest(complex=complex_action, combine=combine):
                doc = document('spin_half', n=8, complex_action=complex_action)
                expected = eigh(dense(doc), eigvals_only=True, subset_by_index=[0, 0])[0]
                options = {**OPTIONS, 'trunc_params': {'chi_max': 16, 'svd_min': 1e-14},
                    'max_sweeps': 8, 'N_sweeps_check': 1, 'max_N_for_ED': 64, 'combine': combine}
                plan = mps.storage_estimate(doc, options=options, memory_bytes=MEMORY)
                records = []

                def observe(effective, guess, *args, **kwargs):
                    contract, matrix = npc.tensordot, effective.to_matrix
                    temporaries = []

                    def to_matrix():
                        def contraction(a, b, *args, **kwargs):
                            value = contract(a, b, *args, **kwargs)
                            temporaries.append(sum(block.nbytes for block in value._data))
                            return value
                        with patch.object(npc, 'tensordot', side_effect=contraction):
                            return matrix()

                    with patch.object(effective, 'to_matrix', side_effect=to_matrix):
                        value = diagonalize(effective, guess, *args, **kwargs)
                    records.append((int(effective.N), int(effective.i0), temporaries))
                    return value

                with patch.object(dmrg, 'full_diag_effH', side_effect=observe):
                    result = mps.solve(doc, options=options, memory_bytes=MEMORY)
                self.assertAlmostEqual(result.energy, expected, places=9)
                self.assertTrue(records)
                self.assertTrue(any(n > 0 for n in result.diagnostics['update_stats']['N_lanczos']))
                for dimension, bond, temporaries in records:
                    self.assertLess(dimension, 64)
                    self.assertEqual(len(temporaries), 1 if combine else 3)
                    self.assertGreaterEqual(plan['local_workspaces'][bond]['dense_local_bytes'], max(temporaries))

    def test_finite_chain_length_is_not_a_native_transverse_width_limit(self):
        # Native TrivialLattice places all sites in one bookkeeping unit cell.
        # A long, cheap product Hamiltonian must not hit its default ring cap.
        # Independent one-site spectra give the exact full-system ground energy.
        n = 20
        for complex_action in (False, True):
            with self.subTest(complex_action=complex_action):
                doc = document('spin_half', n=n, complex_action=complex_action)
                doc['terms'] = [term for term in doc['terms'] if len(term['operators']) == 1]
                expected = -.5*sum(math.sqrt(((i+1)/13)**2+(1/5)**2+
                    (((i+1)/17)**2 if complex_action else 0.)) for i in range(n))
                result = mps.solve(doc, options={**OPTIONS, 'trunc_params': {'chi_max': 4}},
                                   memory_bytes=MEMORY)
                self.assertAlmostEqual(result.energy, expected, places=10)
                self.assertLess(max(result.bond_entanglement()['entropy']), 1e-10)
                self.assertEqual(result.diagnostics['scalar_dtype'], 'complex128' if complex_action else 'float64')

    def test_cost_handles_schedules_warm_starts_mixer_and_double_types(self):
        doc, charges = model_for('spinless_fermion', complex_hopping=True)
        sector = {'charges': charges, 'label': [1]}
        result = mps.solve(doc, options=OPTIONS, sector=sector, memory_bytes=MEMORY)
        experiment_id = mps.storage_estimate(doc, options={**OPTIONS, 'chi_list': {0: 8, 2: 64}, 'mixer': True},
                                   sector=sector, initial=result, memory_bytes=MEMORY)
        self.assertEqual(experiment_id['planned_bond_cap'], 64)
        json.dumps(experiment_id, allow_nan=False)
        self.assertEqual(experiment_id['scalar_dtype'], 'complex128')
        self.assertGreater(experiment_id['retained_initial_bytes'], 0)
        tensors = sum(t.size*np.dtype(t.dtype).itemsize for t in
                      (result.state.get_B(i) for i in range(result.state.L)))
        self.assertGreaterEqual(experiment_id['mps_bytes_upper_bound'], tensors)
        real_plan = mps.storage_estimate(document('spin_half'), options=OPTIONS, memory_bytes=MEMORY)
        self.assertEqual(real_plan['scalar_dtype'], 'float64')
        measured = mps.measurement_estimate(result, memory_bytes=MEMORY,
            operands=[{'factor_index': 0, 'operator': 'p'}])
        self.assertEqual(measured['scalar_dtype'], 'complex128')
        json.dumps(measured, allow_nan=False)
        self.assertGreaterEqual(measured['retained_state_bytes'], tensors)
        overlap = mps.measurement_estimate(result, other=result, memory_bytes=MEMORY)
        self.assertEqual(overlap['retained_state_bytes'], measured['retained_state_bytes'])
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'state.h5'
            result.save(path)
            loaded = mps.load_result(path)
            json.dumps(mps.measurement_estimate(loaded, memory_bytes=MEMORY,
                operands=[{'factor_index': 0, 'operator': 'p'}]), allow_nan=False)
            json.dumps(mps.storage_estimate(doc, options=OPTIONS, sector=sector,
                initial=loaded, memory_bytes=MEMORY), allow_nan=False)
        self.assertGreater(experiment_id['estimated_peak_bytes'], experiment_id['compiler_peak_bytes'])
        for invalid in ({'diag_method': 'arpack'}, {'mixer': 'SubspaceExpansion'},
                        {'lanczos_params': {'N_cache': 1}}, {'chi_list': {0: -1}}):
            with self.subTest(invalid=invalid), self.assertRaises((ValueError, matrix_free.ReferenceUnavailable)):
                mps.storage_estimate(doc, options={**OPTIONS, **invalid}, memory_bytes=MEMORY)

    def test_mpo_estimate_is_not_a_compilation_limit(self):
        from tenpy.algorithms.exact_diag import ExactDiag
        doc = document('spin_half')
        products, native = mps.compile_mpo(doc, memory_bytes=1)
        full = ExactDiag(native)
        full.build_full_H_from_mpo()
        actual = full.full_H.split_legs().to_ndarray().reshape((16, 16))
        np.testing.assert_allclose(actual, dense(doc), atol=1e-12)
        self.assertGreater(products.mpo_compile_peak_bytes, 1)

    def test_shared_local_operators_preserve_complete_long_range_action(self):
        from tenpy.algorithms.exact_diag import ExactDiag
        doc = document('spin_half', n=6)
        doc['terms'], doc['domains'] = [], {}
        for size in (2, 3, 4):
            for number, sites in enumerate(itertools.combinations(range(6), size), 1):
                add(doc, {'rational': [1, number+7]}, [('z', i) for i in sites])
        for i in range(6):
            add(doc, {'rational': [i+1, 13]}, [('x', i)])
            add(doc, {'rational': [i-3, 11]}, [('y', i)])
        events = []
        products, native = mps.compile_mpo(doc, memory_bytes=MEMORY, observer=events.append)
        full = ExactDiag(native)
        full.build_full_H_from_mpo()
        actual = full.full_H.split_legs().to_ndarray().reshape((64, 64))
        np.testing.assert_allclose(actual, dense(doc), atol=3e-14, rtol=3e-14)
        self.assertEqual(products.dtype, np.dtype('complex128'))
        graph = next(e for e in events if e['phase'] == 'mpo_graph_return')
        # Three distinct local actions per site suffice regardless of how many
        # long-range products contain them. No approximate compression occurs.
        self.assertLessEqual(graph['local_operators'], 18)
        self.assertLessEqual(graph['maximum_bond'], 30)
        self.assertEqual(graph['initial_estimate_bytes'], MEMORY)
        self.assertTrue(any(e['phase'] == 'mpo_build_return' for e in events))

    def check_sector(self, doc, sector, options=OPTIONS):
        from tenpy.algorithms.exact_diag import ExactDiag
        products, native = mps.compile_mpo(doc, memory_bytes=MEMORY, charges=sector['charges'])
        reference = dense(doc)
        full = ExactDiag(native)
        full.build_full_H_from_mpo()
        # Undo the native combined-leg charge sorting to compare the original
        # physical basis, not two separately sorted spectra.
        actual = full.full_H.split_legs().to_ndarray().reshape(reference.shape)
        np.testing.assert_allclose(actual, reference, atol=3e-14, rtol=3e-14)
        configurations = np.array(list(itertools.product(*(range(d) for d in products.dimensions))))
        mask = np.ones(len(reference), bool)
        for charge, target in zip(sector['charges'], sector['label']):
            local = np.array([[charge['local_values'][i][v] for i, v in enumerate(row)]
                              for row in configurations])
            mask &= (local.sum(axis=1) if charge['kind'] == 'sum' else local.prod(axis=1)) == target
        indices = np.flatnonzero(mask)
        energies, frame = eigh(reference[np.ix_(indices, indices)])
        result = mps.solve(doc, options=options, memory_bytes=MEMORY, sector=sector)
        vector = ket(result.state)
        self.assertLess(np.linalg.norm(vector[~mask]), 1e-14)
        self.assertLess(abs(result.energy-energies[0]), 2e-10)
        ground = frame[:, energies-energies[0] < 1e-9]
        self.assertLess(np.linalg.norm(vector[mask]-ground@(ground.conj().T@vector[mask])), 2e-6)
        overlap = mps.ed_overlap(result, SimpleNamespace(model=result.model, energies=energies,
            states=frame, physical_indices=indices), qs=[ground.shape[1]], memory_bytes=MEMORY)
        self.assertLess(overlap['prefixes'][0]['distance_to_span'], 2e-6)
        self.assertAlmostEqual(overlap['reference_coordinate_weight'], 1., places=12)
        self.assertLess(np.linalg.norm(reference @ vector - result.energy*vector), 2e-6)
        self.assertEqual(result.diagnostics['sector'], sector)
        self.assertTrue(all(c['status'] == 'exact' for c in result.diagnostics['sector_invariance']))
        for probabilities in result.bond_entanglement()['probabilities']:
            self.assertTrue(np.all(np.diff(probabilities) <= 0))
        return result

    def test_fixed_charges_match_full_ed_in_every_finite_space(self):
        for family, complex_action in itertools.product((*FAMILIES, 'spin'), (False, True)):
            with self.subTest(family=family, complex=complex_action):
                doc, charges = model_for(family, twice_spin=5, complex_hopping=complex_action)
                spin = family == 'spin' or family.startswith('spin_')
                target = (len(charges[0]['local_values'][0])-1) % 2 if spin else 2
                result = self.check_sector(doc, {'charges': charges, 'label': [target]})
                names = [('x', 0), ('x', 2)] if spin else [('ud', 0), ('u', 2)] if family == 'spinful_fermion' else [('ad', 0), ('p', 1), ('a', 2)]
                word = [{'factor_index': i, 'operator': name} for name, i in names]
                vector = ket(result.state)
                reference = dense(observables.product_document(result.model, word))
                self.assertLess(abs(result.expectation(word, memory_bytes=MEMORY)
                                    -np.vdot(vector, reference@vector)), 2e-12)

    def test_joint_charges_parity_and_charge_mixed_factors(self):
        doc, _ = model_for('spinful_fermion', complex_hopping=True)
        charges = [{'kind': 'sum', 'local_values': [v]*3} for v in ([0, 1, 0, 1], [0, 0, 1, 1])]
        self.check_sector(doc, {'charges': charges, 'label': [1, 1]})
        doc = document('spinless_fermion', complex_action=True)
        add(doc, {'complex': [1, {'rational': [1, 3]}]}, [('ad', 0), ('ad', 3)], hc=True)
        parity = {'charges': [{'kind': 'product', 'local_values': [[1, -1]]*4}], 'label': [-1]}
        self.check_sector(doc, parity)
        with self.assertRaisesRegex(matrix_free.ReferenceUnavailable, 'conservation'):
            mps.solve(doc, options=OPTIONS, memory_bytes=MEMORY,
                      sector={'charges': [{'kind': 'sum', 'local_values': [[0, 1]]*4}], 'label': [1]})
        doc = document('spin_half'); doc['terms'] = []
        for i in range(4):
            for name in ('x', 'y'):
                add(doc, 1, [(name, i), (name, (i+1) % 4)])
        self.check_sector(doc, {'charges': [{'kind': 'sum', 'local_values': [[1, -1]]*4}], 'label': [0]})

    def test_sector_native_lanczos_refines_a_short_local_solve(self):
        for complex_action in (False, True):
            doc, charges = model_for('spin_one', complex_hopping=complex_action)
            sector = {'charges': charges, 'label': [0]}
            options = deepcopy(OPTIONS)
            options['diag_method'] = 'lanczos'
            self.check_sector(doc, sector, options)
            coarse = deepcopy(options)
            coarse.update(max_sweeps=1, min_sweeps=1)
            coarse['lanczos_params'].update(N_min=2, N_max=2)
            poor = mps.solve(doc, options=coarse, memory_bytes=MEMORY, sector=sector)
            improved = mps.solve(doc, options=options, memory_bytes=MEMORY, sector=sector, initial=poor)
            comparison = mps.compare_results([poor, improved], observables={'z0': [{'factor_index': 0, 'operator': 'z'}]},
                energy_tolerance=1e-9, observable_tolerance=1e-9, memory_bytes=MEMORY)
            self.assertEqual(comparison['higher_trial_energy_indices'], [0])
            self.assertFalse(comparison['native_sweep_stable'][0])

    def test_sector_starts_refinement_persistence_and_refusal(self):
        doc, charges = model_for('spinless_fermion', complex_hopping=True)
        sector = {'charges': charges, 'label': [1]}
        first = self.check_sector(doc, sector)
        before = ket(first.state).copy()
        improved = mps.solve(doc, options=OPTIONS, memory_bytes=MEMORY, sector=sector, initial=first)
        np.testing.assert_array_equal(before, ket(first.state))
        self.assertLess(abs(first.energy-improved.energy), 1e-11)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'charged.h5'; improved.save(path)
            loaded = mps.load_result(path)
            np.testing.assert_array_equal(ket(improved.state), ket(loaded.state))
            self.assertEqual(loaded.diagnostics['sector'], sector)
            mps.solve(doc, options=OPTIONS, memory_bytes=MEMORY, sector=sector, initial=loaded)
        with self.assertRaisesRegex(ValueError, 'physical charge'):
            mps.solve(doc, options=OPTIONS, memory_bytes=MEMORY, sector=sector, initial=[0, 0, 0])
        with self.assertRaisesRegex(ValueError, 'empty'):
            mps.solve(doc, options=OPTIONS, memory_bytes=MEMORY,
                      sector={'charges': charges, 'label': [4]})
        with self.assertRaisesRegex(ValueError, 'model and sector'):
            mps.solve(doc, options=OPTIONS, memory_bytes=MEMORY, initial=first)
        with self.assertRaisesRegex(ValueError, 'ED_all'):
            mps.solve(doc, options=dict(OPTIONS, diag_method='ED_all'), memory_bytes=MEMORY, sector=sector)
        with self.assertRaisesRegex(ValueError, 'superpose'):
            mps.solve(doc, options=OPTIONS, memory_bytes=MEMORY, sector=sector,
                      initial=[np.array([1., 1e-20]), 0, 0])
        with self.assertRaisesRegex(ValueError, 'indices must be in range'):
            mps.solve(doc, options=OPTIONS, memory_bytes=MEMORY, sector=sector, initial=[-1, 0, 0])
        bad = deepcopy(doc)
        bad['terms'].append({'id': 'bad', 'domain': 'cell', 'coefficient': 1,
                            'operators': [['Q', 'ad', 'a']], 'hc': True})
        with self.assertRaisesRegex(matrix_free.ReferenceUnavailable, 'conservation'):
            mps.compile_mpo(bad, memory_bytes=MEMORY, charges=charges)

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
        overlap = mps.ed_overlap(result, SimpleNamespace(model=result.model, energies=energies,
            states=frame), qs=[ground.shape[1]], memory_bytes=MEMORY)
        self.assertLess(overlap['prefixes'][0]['distance_to_span'], 3e-6)
        self.assertEqual(overlap['prefixes'][0]['rank'], ground.shape[1])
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
        comparison = mps.compare_results([poor, improved], observables={'z0': [{'factor_index': 0, 'operator': 'z'}]},
            energy_tolerance=1e-9, observable_tolerance=1e-8, memory_bytes=MEMORY)
        self.assertEqual(comparison['higher_trial_energy_indices'], [0])
        self.assertFalse(comparison['pairs'][0]['energy_agrees'])
        self.assertFalse(comparison['pairs'][0]['selected_observables_agree'])
        self.assertLess(abs(comparison['pairs'][0]['fidelity']-abs(np.vdot(before, ket(improved.state)))**2), 1e-13)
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

    def test_retained_operator_storage_counts_aliases_and_compressed_charge_blocks(self):
        import h5py
        from tenpy.linalg import np_conserved as npc
        from tenpy.networks.mps import MPS
        from tenpy.networks.site import Site

        for charged, dtype in ((False, np.float64), (True, np.complex128)):
            with self.subTest(charged=charged), tempfile.TemporaryDirectory() as tmp:
                leg = (npc.LegCharge.from_qflat(npc.ChargeInfo([1]), [[0], [1]])
                       if charged else npc.LegCharge.from_trivial(2))
                site = Site(leg, sort_charge=False)
                matrix = np.diag(np.array([1, 2], dtype=dtype))
                if charged:
                    matrix *= 1j
                site.add_op('diagonal', matrix)
                site.add_op('alias', site.get_op('diagonal'))
                state = MPS.from_product_state([site]*3, [0, 1, 0], bc='finite', dtype=np.float64)
                doc = document('spin_half', n=3)
                doc['terms'], doc['domains'] = [], {}
                for i in range(3):
                    add(doc, 1, [('z', i)])
                sector = {'charges': [{'kind': 'sum', 'local_values': [[0, 1]]*3}], 'label': [1]} if charged else None
                result = mps.MPSResult(interpret(doc), state, .5, {'sector': sector})
                path = Path(tmp)/'state.h5'
                result.save(path)
                # Exercise native hard links, block charges and logical sizes;
                # the HDF5 byte count/compression ratio is not the RAM estimate.
                with h5py.File(path, 'r+') as handle:
                    for name in site.opnames:
                        blocks = handle['state/sites/0/'+name+'/blocks']
                        for key in list(blocks):
                            data, attrs = blocks[key][()], dict(blocks[key].attrs)
                            del blocks[key]
                            saved = blocks.create_dataset(key, data=data, compression='gzip')
                            saved.attrs.update(attrs)
                payload = sum(block.nbytes for native in state.sites for name in native.opnames
                              for block in native.get_op(name)._data)
                getitem = h5py.Dataset.__getitem__
                def names_only(dataset, selection, **kwargs):
                    if '/blocks/' in dataset.name:
                        raise AssertionError('Preflight read a numeric tensor payload')
                    return getitem(dataset, selection, **kwargs)
                with patch.object(h5py.Dataset, '__getitem__', names_only), \
                        patch('tenpy.tools.hdf5_io.load_from_hdf5', side_effect=AssertionError('Native load')):
                    estimate = mps.retained_storage(path)['site_operator_bytes']
                self.assertGreaterEqual(estimate, payload)
                reopened = mps.load_result(path)
                np.testing.assert_array_equal(ket(reopened.state), ket(state))
                for name in site.opnames:
                    np.testing.assert_array_equal(reopened.state.sites[0].get_op(name).to_ndarray(),
                                                  site.get_op(name).to_ndarray())

    def test_long_diagnostics_persist_completely_without_per_scalar_hdf5_objects(self):
        import h5py
        from tenpy.tools import hdf5_io
        from tenpy.linalg.truncation import TruncationError

        result = mps.solve(document('spin_half', n=3, complex_action=True),
                           options=OPTIONS, memory_bytes=MEMORY)
        original = ket(result.state).copy()
        with tempfile.TemporaryDirectory() as tmp:
            # Existing archives used the native nested dictionary representation.
            legacy = Path(tmp)/'legacy.h5'
            with h5py.File(legacy, 'x') as handle:
                hdf5_io.save_to_hdf5(handle, {'document': result.model.document,
                    'state': result.state, 'energy': result.energy, 'diagnostics': result.diagnostics})
            reopened = mps.load_result(legacy)
            self.assertGreater(mps.retained_storage(legacy)['site_operator_bytes'], 0)
            self.assertEqual(json.loads(json.dumps(reopened.summary())),
                             json.loads(json.dumps(result.summary())))
            np.testing.assert_array_equal(ket(reopened.state), original)

            # The same small physical state with a long, unabridged native history.
            # Distinct scalar objects reproduce the serializer's former memo growth.
            count = 81940
            result.diagnostics['update_stats'] = {
                'E_total': [float(i)/13 for i in range(count)],
                'err': [TruncationError(float(i)/count, 1.) for i in range(count)]}
            result.diagnostics['sweep_stats']['Delta_E'][0] = np.nan
            expected = json.loads(json.dumps(result.summary()))
            path = Path(tmp)/'long.h5'
            events = []
            result.save(path, observer=events.append)
            self.assertEqual(mps.retained_storage(path)['site_operator_bytes'],
                             mps.retained_storage(legacy)['site_operator_bytes'])
            with patch('tenpy.algorithms.dmrg.TwoSiteDMRGEngine', side_effect=AssertionError('no solve')):
                reopened = mps.load_result(path)
            self.assertEqual(json.loads(json.dumps(reopened.summary())), expected)
            np.testing.assert_array_equal(ket(reopened.state), original)
            self.assertEqual(reopened.state.dtype, np.complex128)
            self.assertEqual(len(reopened.diagnostics['update_stats']['E_total']), count)
            self.assertLess(path.stat().st_size, len(json.dumps(expected).encode()) + 2**20)
            self.assertEqual([e['phase'] for e in events], ['mps_persist_start', 'mps_persist_return'])
            self.assertEqual(events[-1]['byte_count'], path.stat().st_size)
            with self.assertRaises(FileExistsError):
                result.save(path, observer=events.append)
            self.assertEqual(events[-1]['phase'], 'mps_persist_failure')

    def test_explicit_native_stop_preserves_matched_state_and_warm_start(self):
        doc = document('hardcore_boson', complex_action=True, n=6)
        sector = {'charges': [{'kind': 'sum', 'local_values': [[0, 1]]*6}], 'label': [3]}
        options = deepcopy(OPTIONS)
        options.update(max_sweeps=1, min_sweeps=1)
        options['trunc_params']['chi_max'] = 2
        reference = mps.solve(doc, options=options, memory_bytes=MEMORY, sector=sector, seed=4)
        requested = deepcopy(options)
        requested.update(max_sweeps=20, min_sweeps=20)
        signals, events = iter([False, True]), []
        def observe(event):
            events.append(event)
            if event['phase'] == 'dmrg_stop_requested':
                raise OSError('Observation failed after the explicit stop decision')
        stopped = mps.solve(doc, options=requested, memory_bytes=MEMORY, sector=sector, seed=4,
                            stop_requested=lambda: next(signals), observer=observe)
        self.assertEqual(stopped.diagnostics['termination_reason'], 'explicit_stop_at_native_checkpoint')
        self.assertEqual(stopped.diagnostics['options']['max_sweeps'], 20)
        self.assertEqual(stopped.diagnostics['sweep_stats']['sweep'][-1], 2)
        self.assertTrue(any(e['phase'] == 'dmrg_stop_requested' for e in events))
        self.assertAlmostEqual(reference.energy, stopped.energy, places=13)
        self.assertAlmostEqual(abs(reference.overlap(stopped)), 1., places=13)
        np.testing.assert_allclose(reference.bond_entanglement()['entropy'],
                                   stopped.bond_entanglement()['entropy'], atol=1e-13)
        self.assertEqual(stopped.summary()['quality']['status'], 'variational_state_returned')
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'state.h5'
            stopped.save(path)
            original = path.read_bytes()
            loaded = mps.load_result(path)
            self.assertEqual(loaded.diagnostics['termination_reason'], 'explicit_stop_at_native_checkpoint')
            continued_options = deepcopy(OPTIONS)
            continued = mps.solve(doc, options=continued_options, memory_bytes=MEMORY,
                                  sector=sector, initial=loaded)
            self.assertEqual(continued.diagnostics['initial_state'], 'retained_mps_copy')
            self.assertEqual(continued.diagnostics['termination_reason'], 'native_stopping_criterion')
            self.assertEqual(path.read_bytes(), original)
        hamiltonian = dense(doc)
        indices = np.array([i for i in range(64) if i.bit_count() == 3])
        energies, vectors = eigh(hamiltonian[np.ix_(indices, indices)])
        self.assertAlmostEqual(continued.energy, energies[0], places=11)
        self.assertAlmostEqual(abs(np.vdot(vectors[:, 0], ket(continued.state)[indices])), 1., places=11)

    def test_active_mixer_returns_have_physical_prefix_entropy_without_mutating_the_state(self):
        doc = document('spin_half', n=6, complex_action=True)
        hamiltonian = dense(doc)
        energies, _ = eigh(hamiltonian)
        ground = mps.solve(doc, options=OPTIONS, memory_bytes=MEMORY, seed=4)
        self.assertAlmostEqual(ground.energy, energies[0], places=11)
        options = deepcopy(OPTIONS)
        options.update(max_sweeps=1, min_sweeps=1, mixer=True,
                       mixer_params={'amplitude': .1, 'decay': 1., 'disable_after': 50})
        options['trunc_params']['chi_max'] = 2
        for constraints in ((), (ground,)):
            ordinary = mps.solve(doc, options=options, memory_bytes=MEMORY,
                                 seed=4, orthogonal_to=constraints)
            requested = deepcopy(options)
            requested.update(max_sweeps=20, min_sweeps=20)
            signals = iter([False, True])
            stopped = mps.solve(doc, options=requested, memory_bytes=MEMORY, seed=4,
                                orthogonal_to=constraints, stop_requested=lambda: next(signals))
            self.assertEqual(stopped.diagnostics['termination_reason'], 'explicit_stop_at_native_checkpoint')
            self.assertAlmostEqual(abs(ordinary.overlap(stopped)), 1., places=12)
            for result in (ordinary, stopped):
                with self.subTest(constrained=bool(constraints), termination=result.diagnostics['termination_reason']):
                    vector = ket(result.state).copy()
                    original_s = [result.state.get_SR(i).copy() for i in range(result.state.L-1)]
                    original_norm = result.state.norm
                    normalized = vector/np.linalg.norm(vector)
                    self.assertAlmostEqual(result.energy, np.vdot(normalized, hamiltonian@normalized).real,
                                           places=11)
                    expected_probabilities, expected_entropy = [], []
                    for cut in range(1, result.state.L):
                        probabilities = np.linalg.svd(normalized.reshape(2**cut, -1), compute_uv=False)**2
                        expected_probabilities.append(probabilities[probabilities > 1e-14])
                        positive = probabilities[probabilities > 0]
                        expected_entropy.append(-np.sum(positive*np.log(positive)))
                    # This actually exercises a noncanonical native return.
                    self.assertGreater(np.linalg.norm(result.state.norm_test()), .01)
                    observed = result.summary()['bond_entanglement']
                    self.assertLess(observed['canonical_norm_defect'], 1e-12)
                    np.testing.assert_allclose(observed['entropy'], expected_entropy, atol=2e-12, rtol=0)
                    for actual, expected in zip(observed['probabilities'], expected_probabilities):
                        np.testing.assert_allclose(actual, expected, atol=2e-12, rtol=0)
                    np.testing.assert_array_equal(ket(result.state), vector)
                    for i, original in enumerate(original_s):
                        np.testing.assert_array_equal(result.state.get_SR(i), original)
                    self.assertEqual(result.state.norm, original_norm)
                    with tempfile.TemporaryDirectory() as directory:
                        path = Path(directory)/'state.h5'
                        result.save(path)
                        original_bytes = path.read_bytes()
                        loaded = mps.load_result(path)
                        np.testing.assert_allclose(loaded.bond_entanglement()['entropy'], expected_entropy,
                                                   atol=2e-12, rtol=0)
                        self.assertEqual(path.read_bytes(), original_bytes)
                        np.testing.assert_array_equal(ket(loaded.state), vector)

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
        comparison = mps.compare_results([metastable, ground], observables={},
            energy_tolerance=1e-10, observable_tolerance=1e-10, memory_bytes=MEMORY)
        self.assertEqual(comparison['native_sweep_stable'], [True, True])
        self.assertEqual(comparison['higher_trial_energy_indices'], [0])
        self.assertIsNone(comparison['pairs'][0]['selected_observables_agree'])

    def test_equal_energy_trials_do_not_prove_same_state_or_observables(self):
        doc = document('spin_half'); doc['terms'] = []
        for i in range(4):
            add(doc, -4, [('z', i), ('z', (i+1) % 4)])
        trials = [mps.solve(doc, options=OPTIONS, memory_bytes=MEMORY, initial=[i]*4) for i in (0, 1)]
        comparison = mps.compare_results(trials, observables={'magnetization': [{'factor_index': 0, 'operator': 'z'}]},
            energy_tolerance=1e-9, observable_tolerance=1e-8, memory_bytes=MEMORY)
        self.assertEqual(comparison['higher_trial_energy_indices'], [])
        self.assertTrue(comparison['pairs'][0]['energy_agrees'])
        self.assertFalse(comparison['pairs'][0]['selected_observables_agree'])
        self.assertLess(comparison['pairs'][0]['fidelity'], 1e-12)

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

    def test_ed_overlap_keeps_rank_coordinates_and_omitted_weight_explicit(self):
        result = mps.solve(document('spin_half', n=3, complex_action=True), options=OPTIONS, memory_bytes=MEMORY)
        vector = ket(result.state); vector /= np.linalg.norm(vector)
        # Coordinate-space projectors isolate comparison mathematics from
        # eigensolver accuracy, with nonzero omitted physical amplitudes.
        indices = np.arange(0, len(vector), 2)
        frame = SimpleNamespace(model=result.model, energies=np.zeros(len(indices)),
                                states=np.eye(len(indices), dtype=np.complex128), physical_indices=indices)
        first = mps.ed_overlap(result, frame, qs=[len(indices)], memory_bytes=MEMORY)
        expected = float(np.linalg.norm(vector[indices])**2)
        self.assertGreater(expected, 0.01)
        self.assertLess(expected, 0.99)
        self.assertAlmostEqual(first['reference_coordinate_weight'], expected, places=13)
        self.assertAlmostEqual(first['prefixes'][0]['projected_weight'], expected, places=13)
        self.assertAlmostEqual(first['prefixes'][0]['distance_to_span'], np.linalg.norm(vector[1::2]), places=13)
        # A nonsingular, nonorthogonal change keeps the span but its Gram
        # defect remains visible; a duplicated column reduces the reported rank.
        frame.states[:, 1] += 0.3j*frame.states[:, 0]
        changed = mps.ed_overlap(result, frame, qs=[len(indices)], memory_bytes=MEMORY)
        self.assertGreater(changed['prefixes'][0]['reference_gram_defect'], 0.1)
        self.assertAlmostEqual(changed['prefixes'][0]['projected_weight'], expected, places=13)
        frame.states[:, 1] = frame.states[:, 0]
        deficient = mps.ed_overlap(result, frame, qs=[len(indices)], memory_bytes=MEMORY)
        self.assertEqual(deficient['prefixes'][0]['rank'], len(indices)-1)
        ordinary = mps.ed_overlap(result, frame, qs=[1], memory_bytes=MEMORY)
        underestimated = mps.ed_overlap(result, frame, qs=[1], memory_bytes=1)
        self.assertEqual(underestimated['prefixes'], ordinary['prefixes'])
        with self.assertRaisesRegex(ValueError, 'identical physical'):
            mps.ed_overlap_estimate(result, SimpleNamespace(model=interpret(document('spin_half', n=4))), [1])
        frame.states = frame.states.astype(np.complex64)
        with self.assertRaises(PrecisionError):
            mps.ed_overlap_estimate(result, frame, [1])

    def test_ed_overlap_contracts_original_coordinate_order_and_small_omitted_amplitudes(self):
        for family in FAMILIES:
            with self.subTest(family=family):
                doc = document(family, n=3)
                d = interpret(doc).dimension
                rng = np.random.default_rng(493)
                vector = rng.normal(size=d)+1j*rng.normal(size=d)
                vector /= np.linalg.norm(vector)
                result = self.variance_state(doc, vector)
                original = ket(result.state).copy()
                indices = rng.permutation(d)[::2]
                frame = SimpleNamespace(model=result.model, energies=np.zeros(2),
                    states=np.eye(len(indices), 2, dtype=np.complex128), physical_indices=indices)
                measured = mps.ed_overlap(result, frame, qs=[1, 2], memory_bytes=1)
                np.testing.assert_array_equal(ket(result.state), original)
                actual = original/np.linalg.norm(original)
                for row in measured['prefixes']:
                    q = row['q']; residual = actual.copy(); residual[indices[:q]] = 0
                    overlap = observables.matrix_from_record(row['overlaps'])[:, 0]
                    np.testing.assert_allclose(overlap, actual[indices[:q]], rtol=1e-12, atol=1e-14)
                    self.assertAlmostEqual(row['distance_to_span'], np.linalg.norm(residual), places=12)
                self.assertAlmostEqual(measured['reference_coordinate_weight'], np.linalg.norm(actual[indices])**2, places=12)
        # A probability subtraction rounds to zero here. Keep the small
        # *amplitude* outside the selected coordinates in the residual distance.
        vector = np.zeros(8, dtype=np.complex128)
        vector[0], vector[7] = 1j, 1e-12
        result = self.variance_state(document('spin_half', n=3), vector)
        frame = SimpleNamespace(model=result.model, energies=np.zeros(1),
            states=np.ones((1, 1)), physical_indices=np.array([0], dtype=np.int64))
        measured = mps.ed_overlap(result, frame, qs=[1], memory_bytes=1)
        self.assertAlmostEqual(measured['prefixes'][0]['distance_to_span']/1e-12, 1., places=3)
        self.assertEqual(measured['reference_coordinate_weight'], 1.)

    def test_mpo_does_not_require_an_addressable_full_ket(self):
        doc = document('spin_half', n=64)
        # Local fields alone suffice to test the representation boundary.
        doc['terms'] = doc['terms'][:2]
        with patch.object(type(interpret(doc)), 'full_basis', side_effect=AssertionError('no ket')):
            products, native = mps.compile_mpo(doc, memory_bytes=MEMORY)
        self.assertEqual(products.model.dimension, 2**64)
        self.assertEqual(len(native.H_MPO.sites), 64)
        parent = matrix_free.compile_hamiltonian(doc, memory_bytes=MEMORY)
        self.assertEqual(parent.shape, (2**64, 2**64))
        with self.assertRaisesRegex(matrix_free.ReferenceUnavailable, 'native array indexing'):
            parent.materialize()
        doc['terms'] = doc['terms'][:1]  # z field, with explicit additive charge.
        charges = [{'kind': 'sum', 'local_values': [[1, -1]]*64}]
        products, native = mps.compile_mpo(doc, memory_bytes=MEMORY, charges=charges)
        self.assertEqual(products.model.dimension, 2**64)
        self.assertEqual(native.H_MPO.sites[0].leg.chinfo.qnumber, 1)
        from tenpy.networks.mps import MPS
        state = MPS.from_product_state(native.H_MPO.sites, [0]*64, bc='finite', dtype=np.float64)
        trial = mps.MPSResult(products.model, state, 0., {})
        reference = SimpleNamespace(model=products.model, energies=np.zeros(1),
            states=np.ones((1, 1)), physical_indices=np.array([0], dtype=np.int64))
        # One ED coordinate stays cheap even with an unaddressable full ket.
        self.assertLess(mps.ed_overlap_estimate(trial, reference, [1])['estimated_peak_bytes'], MEMORY)
        original = type(state).get_theta
        def no_full_ket(current, i, n=2, *args, **kwargs):
            self.assertLess(n, 64)
            return original(current, i, n, *args, **kwargs)
        with patch.object(type(state), 'get_theta', no_full_ket):
            measured = mps.ed_overlap(trial, reference, qs=[1], memory_bytes=1)
            self.assertEqual(measured['prefixes'][0]['distance_to_span'], 0.)
            reference.physical_indices = np.array([2**64-1, 0], dtype=np.uint64)
            reference.states = np.array([[0.], [1.]])
            measured = mps.ed_overlap(trial, reference, qs=[1], memory_bytes=1)
            self.assertEqual(measured['prefixes'][0]['projected_weight'], 1.)

    def test_mps_overlap_preserves_nonzero_coordinates_beyond_uint64(self):
        from tenpy.networks.mps import MPS
        doc = document('spin_half', n=72)
        doc['terms'] = doc['terms'][:1]
        products, native = mps.compile_mpo(doc, memory_bytes=MEMORY)
        state = MPS.from_product_state(native.H_MPO.sites, [1]+[0]*71, bc='finite', dtype=np.float64)
        trial = mps.MPSResult(products.model, state, 0., {})
        reference = SimpleNamespace(model=products.model, energies=np.zeros(1),
            states=np.array([[1.], [0.]]), physical_indices=np.array([2**71, 0], dtype=object))
        measured = mps.ed_overlap(trial, reference, qs=[1], memory_bytes=MEMORY)
        self.assertEqual(measured['prefixes'][0]['projected_weight'], 1.)
        self.assertEqual(measured['prefixes'][0]['distance_to_span'], 0.)


@unittest.skipUnless(importlib.util.find_spec('tenpy'), 'optional requirements-mps.txt')
class MPSPublicControls(unittest.TestCase):
    def setUp(self):
        from autotqft.dshworker import Worker
        from autotqft.realization import numerical_program as numerical
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.source = self.root/'model.json'
        self.source.write_bytes(numerical.encoded(document('spin_half')))
        self.policy = {'max_dimension': 32, 'max_cells': 8, 'max_runs': 4,
                       'memory_bytes': MEMORY, 'quality_tolerance': 1e-9}
        numerical.prepare_task(self.source, self.root/'input', self.policy)
        self.worker = Worker(self.root/'run', 'numerical-study', numerical_task=self.root/'input')

    def call(self, verb, **params):
        return self.worker.dispatch('numerical-study.'+verb, params)

    def test_ed_overlap_option_error_precedes_loading_and_corrected_call_reuses_states(self):
        from autotqft.dshworker import WorkerRefused
        from autotqft.realization import numerical_program as numerical
        ed = self.call('create_experiment', method='dense')['experiment_id']
        trial = self.call('create_experiment', method='dmrg', mps_options=OPTIONS)['experiment_id']
        for key in (ed, trial):
            self.assertEqual(self.call('run', experiment_id=key)['status'], 'computed')
        request = dict(kind='ed_overlap', experiment_id=trial, other_experiment_id=ed, qs=[1],
            reason='Compare actual ED and MPS states; interpret their distance after measurement.')
        session = self.worker.numerical_session
        for operation in ('measure', 'estimate_measurement'):
            with self.subTest(operation=operation), \
                    patch.object(numerical, 'retained_mps', side_effect=AssertionError('No MPS load')), \
                    patch.object(numerical, 'retained_frame', side_effect=AssertionError('No ED load')), \
                    self.assertRaises(WorkerRefused) as refused:
                self.call(operation, **request, tolerance=1e-7)
            message = str(refused.exception)
            self.assertIn("kind='ed_overlap'", message)
            self.assertIn('native MPS', message)
            self.assertIn('does not accept: tolerance', message)
            self.assertIn('Supported fields:', message)
            self.assertIn('other_experiment_id', message)
            self.assertNotIn('other_plan', message)
        self.assertFalse(session.ledger.get('measurements'))
        with patch.object(mps, 'solve', side_effect=AssertionError('No repeated DMRG')):
            measured = self.call('measure', **request)
        self.assertEqual(measured['status'], 'computed')
        result = json.loads(session.resources[measured['resource']])
        self.assertLess(result['result']['prefixes'][0]['distance_to_span'], 1e-9)
        self.assertEqual(len(session.runs), 2)

    def test_historical_mes_overlap_converts_at_read_without_requalifying_sources(self):
        from autotqft.dshworker import Worker, WorkerRefused
        from autotqft.realization import numerical_program as numerical
        from autotqft.realization.study_handoff import reopen_numerical, blind_history
        self.source.write_bytes(numerical.encoded(document('spin_half', shape=[2, 2])))
        numerical.prepare_task(self.source, self.root/'legacy-input', self.policy)
        self.worker = Worker(self.root/'legacy-run', 'numerical-study', numerical_task=self.root/'legacy-input')
        key = self.call('create_experiment', method='dmrg', mps_options=OPTIONS)['experiment_id']
        self.assertEqual(self.call('run', experiment_id=key)['status'], 'computed')
        session = self.worker.numerical_session
        cuts = []
        for region, cycle in (([0, 1], [1, 0]), ([0, 2], [0, 1]), ([0, 3], [1, 1])):
            ref = self.call('measure', kind='mes', candidate_experiment_ids=[key], regions=[region],
                boundary_cycle=cycle, mes_options={'starts': 2, 'seed': 3}, reason='One-ray retained-format control.')
            cuts.append({'measurement': ref['resource'], 'basis_index': 0, 'column_order': [0]})
        original_store = session.store
        def old_format(name, raw):
            # Synthetic old producer format, bound by the ordinary writer.
            # The exact one-ray result also satisfies the old looser checks.
            value = json.loads(raw)
            if value.get('request', {}).get('kind') == 'modular_s':
                value['request']['tolerance'] = value['request'].pop('overlap_tolerance')
                value['result'].pop('input_consistency_tolerance', None)
                value['result'].pop('overlap_tolerance', None)
                raw = numerical.encoded(value)
            return original_store(name, raw)
        refs = []
        with patch.object(session, 'store', side_effect=old_format):
            for count in (2, 3):
                refs.append(self.call('measure', kind='modular_s', mes_bases=cuts[:count],
                    overlap_tolerance=.1, reason='Retain a historical MES-overlap option.')['resource'])
        metric = self.call('measure', kind='mapping_class', candidate_experiment_ids=[key],
            action=[{'factor_permutation': list(range(4))}], mapping_class='identity',
            cycle_action=[[1, 0], [0, 1]], framing='Literal identity; no modular claim.',
            reason='Retain the original physical scalar product.')
        before = {name: raw for name, raw in session.resources.items()}
        for ref in refs:
            raw = json.loads(before[ref])
            view = numerical.retained_measurement_view(raw)
            self.assertEqual(view['request']['overlap_tolerance'], .1)
            self.assertEqual(view['result']['input_consistency_tolerance'], .1)
            self.assertEqual(numerical.retained_measurement_view(view), view)
            self.assertIn('tolerance', raw['request'])
        with self.assertRaises(WorkerRefused):
            self.call('measure', kind='modular_s', mes_bases=cuts[:2], tolerance=.1,
                      reason='The retired spelling is not a live request.')
        self.call('analyze', observations='Historical overlaps retained.', limitations='One ray; no topological claim.',
                  next_questions='Read and compare without rerunning states.')
        self.worker.checkpoint()
        completed = reopen_numerical(self.worker.run_root, session.document)
        numerical.prepare_task(self.source, self.root/'legacy-followup-input', self.policy,
            history=blind_history(completed, session.document))
        self.worker = Worker(self.root/'legacy-followup', 'numerical-study', numerical_task=self.root/'legacy-followup-input')
        with patch.object(mps, 'load_result', side_effect=AssertionError('No state needed for retained overlap comparison')):
            for count, original in zip((2, 3), refs):
                selections = [{**s, 'measurement': 'history/s0001/'+s['measurement']} for s in cuts[:count]]
                new = self.call('measure', kind='modular_s', mes_bases=selections, overlap_tolerance=.02,
                                reason='A new computation has its own input precision.')
                compared = self.call('compare_measurements', quantity='modular_s', comparison='refinement',
                    samples=[{'measurement': 'history/s0001/'+original}, {'measurement': new['resource']}],
                    overlaps=['history/s0001/'+metric['resource']], tolerance=1e-8, correspondence='Same retained physical ray and cuts.',
                    reason='Compare original observations without upgrading historical checks.')
                value = json.loads(self.worker.numerical_session.resources[compared['resource']])['result']
                self.assertTrue(value['within_tolerance'])
                self.assertEqual([s['input_consistency_tolerance'] for s in value['source_diagnostics']], [.1, 1e-7])
        self.call('analyze', observations='Old and current overlaps agree.', limitations='No phase inference.', next_questions='None.')
        self.worker.checkpoint()
        numerical.validate_history(blind_history(reopen_numerical(self.worker.run_root, session.document), session.document), session.document)
        self.assertTrue(all(session.resources[name] == raw for name, raw in before.items()))

    def test_nonorthogonal_candidate_action_comparison_retains_coordinate_precision(self):
        from autotqft.dshworker import Worker
        from autotqft.realization import numerical_program as numerical, topological_observables as topo
        from autotqft.realization.study_handoff import reopen_numerical, blind_history
        doc = document('spin_half', shape=[2, 2])
        doc['terms'], doc['domains'] = [], {}
        self.source.write_bytes(numerical.encoded(doc))
        numerical.prepare_task(self.source, self.root/'condition-input', self.policy)
        self.worker = Worker(self.root/'condition-run', 'numerical-study', numerical_task=self.root/'condition-input')
        doc = self.worker.numerical_session.document
        rng = np.random.default_rng(0)
        rotation = np.ones((1, 1), np.complex128)
        for _ in range(4):
            rotation = np.kron(rotation, np.linalg.qr(rng.normal(size=(2, 2))+1j*rng.normal(size=(2, 2)))[0])
        columns = rotation[:, [0, 15]] @ np.array([[1., 1.], [0., .03]])
        columns /= np.linalg.norm(columns, axis=0)
        # Supply explicit exact candidates for H=0, without claiming DMRG
        # discovered them. Serialization, native measurements and readers run.
        trials = [MPSControls().variance_state(doc, column) for column in columns.T]
        candidates = []
        for i, trial in enumerate(trials):
            trial.diagnostics.update(native_sweep_stable=False, elapsed_seconds=0.,
                canonical_norm_defect=float(np.linalg.norm(trial.state.norm_test())),
                resource_estimate=mps.storage_estimate(doc, options=OPTIONS, memory_bytes=MEMORY))
            key = self.call('create_experiment', method='dmrg', mps_options=OPTIONS, seed=i)['experiment_id']
            with patch.object(mps, 'solve', return_value=trial):
                self.assertEqual(self.call('run', experiment_id=key)['status'], 'computed')
            candidates.append(key)
        session = self.worker.numerical_session
        space = next(iter(interpret(doc).spaces.values()))
        z = next(name for name in space.definitions if np.array_equal(
            np.asarray(space.matrix(name), np.float64), np.diag([.5, -.5])))
        operators = [{'factor_index': i, 'operator': z} for i in range(4)]
        moments = self.call('measure', kind='products', candidate_experiment_ids=candidates,
            correlation_operators=operators, reason='Retain moments of the same nonorthogonal span.')
        self.assertEqual(self.call('analyze_correlations', measurement=moments['resource'], operators=operators,
            state={'q': 2}, momenta=[[0., 0.]], reason='Check inherited coordinate precision.')['status'], 'computed')
        mes = self.call('measure', kind='mes', candidate_experiment_ids=candidates,
            regions=[[0, 1]], boundary_cycle=[1, 0], mes_options={'starts': 10, 'seed': 0, 'tolerance': 1e-6},
            reason='Check native cancellation in a nonorthogonal finite candidate span.')
        retained = json.loads(session.resources[mes['resource']])['result']
        gram = observables.matrix_from_record(retained['candidate_gram_matrix'])
        self.assertGreater(np.linalg.cond(gram), 4400)
        coefficients = observables.matrix_from_record(retained['bases'][0]['coefficients'])
        action_args = dict(kind='mapping_class',
            mes_bases=[{'measurement': mes['resource'], 'basis_index': 0, 'column_order': [0, 1]}],
            action=[{'factor_permutation': list(range(4))}], mapping_class='Identity control',
            cycle_action=[[1, 0], [0, 1]], framing='Literal identity; no modular interpretation.',
            tolerance=1e-4, reason='Retain the physical projection with coordinate roundoff.')
        actions = [self.call('measure', **action_args)['resource'] for _ in range(2)]
        projection = json.loads(session.resources[actions[0]])['result']
        self.assertEqual(projection['status'], 'computed_conditional')
        physical = np.column_stack([ket(r.state) for r in trials]) @ coefficients
        direct = topo.mapping_class_matrix(physical, physical)
        np.testing.assert_allclose(observables.matrix_from_record(projection['matrix']),
            observables.matrix_from_record(direct['matrix']), atol=2e-11, rtol=0.)
        options = dict(quantity='action_matrix', comparison='refinement', tolerance=1e-7,
            correspondence='Same saved physical rays and identity action.', reason='Check coordinate-independent comparison.')
        with patch.object(mps, 'load_result', side_effect=AssertionError('No state reload for comparison')):
            compared = self.call('compare_measurements', samples=[{'measurement': a} for a in actions], **options)
        result = json.loads(session.resources[compared['resource']])['result']
        self.assertTrue(result['within_tolerance'])
        self.assertGreater(result['overlap_roundoff_frobenius'][0], 1e-12)
        # Exercise the joined coordinate-error and compressed-twist consumers:
        # a known full-vector unitary mixes the original two product rays,
        # then a real swap compresses its images. Stable phases do not erase
        # the approximation or the poorly conditioned source coordinates.
        gate = np.eye(16, dtype=np.complex128)
        gate[np.ix_([0, 15], [0, 15])] = np.array([[1., 1.], [1j, -1j]])/np.sqrt(2.)
        gate = rotation @ gate @ rotation.conj().T
        twist_args = {**action_args, 'generator_product': 'U*S^-1', 'permutation_max_bond': 1,
            'action': [{'factor_indices': list(range(4)), 'matrix': observables.matrix_record(gate)},
                       {'factor_permutation': [1, 0, 2, 3]}]}
        twist_actions = [self.call('measure', **twist_args)['resource'] for _ in range(2)]
        twist_options = {**options, 'quantity': 'relative_twists',
            'correspondence': 'Same saved physical rays and compressed unitary images.'}
        with patch.object(mps, 'load_result', side_effect=AssertionError('No state reload for comparison')):
            ref = self.call('compare_measurements',
                samples=[{'measurement': a} for a in twist_actions], **twist_options)
        twists = json.loads(session.resources[ref['resource']])['result']
        self.assertTrue(twists['within_tolerance'])
        self.assertEqual(len(twists['vacuum_comparisons']), 2)
        self.assertGreater(twists['frame_comparison']['overlap_roundoff_frobenius'][0], 1e-12)
        for diagnostic in twists['source_diagnostics']:
            self.assertEqual(diagnostic['status'], 'approximate_physical_projection')
            self.assertEqual(diagnostic['action_approximation']['permutation_max_bond'], 1)
            self.assertGreater(max(diagnostic['action_approximation']['discarded_weight_sums']), .1)
            self.assertGreater(diagnostic['coordinate_overlap_roundoff_frobenius'], 1e-12)
        with patch.object(mps, 'load_result', side_effect=AssertionError('No state reload for S refinement')):
            ref = self.call('compare_measurements', samples=[{'measurement': a} for a in twist_actions],
                            **{**twist_options, 'quantity': 'modular_s'})
        s_comparison = json.loads(session.resources[ref['resource']])['result']
        self.assertTrue(s_comparison['within_tolerance'])
        self.assertEqual(s_comparison['source_diagnostics'], twists['source_diagnostics'])
        self.assertEqual(s_comparison['frame_comparison'], twists['frame_comparison'])
        self.call('analyze', observations='Identity projections agree at the recorded finite precision.',
            limitations='No topological or ground-manifold inference.', next_questions='None for this control.')
        self.worker.checkpoint()
        with patch.object(topo, 'compare_action_frames', side_effect=AssertionError('Do not recompute retained analysis')):
            complete = reopen_numerical(self.worker.run_root, session.document)
        numerical.prepare_task(self.source, self.root/'condition-history', self.policy,
            history=blind_history(complete, session.document))
        self.worker = Worker(self.root/'condition-history-run', 'numerical-study', numerical_task=self.root/'condition-history')
        with patch.object(mps, 'load_result', side_effect=AssertionError('Text history has no tensors')):
            ref = self.call('compare_measurements', samples=[{'measurement': 'history/s0001/'+a} for a in actions], **options)
        self.assertEqual(json.loads(self.worker.numerical_session.resources[ref['resource']])['result'], result)
        with patch.object(mps, 'load_result', side_effect=AssertionError('Text history has no tensors')):
            ref = self.call('compare_measurements',
                samples=[{'measurement': 'history/s0001/'+a} for a in twist_actions], **twist_options)
        self.assertEqual(json.loads(self.worker.numerical_session.resources[ref['resource']])['result'], twists)

    def test_saved_mes_action_comparison_uses_physical_overlap_and_reopens_text_history(self):
        from autotqft.dshworker import Worker, WorkerRefused
        from autotqft.realization import numerical_program as numerical, topological_observables as topo
        from autotqft.realization.study_handoff import reopen_numerical, blind_history
        self.source.write_bytes(numerical.encoded(document('spin_half', shape=[2, 2], complex_action=True)))
        numerical.prepare_task(self.source, self.root/'action-input', self.policy)
        self.worker = Worker(self.root/'action-run', 'numerical-study', numerical_task=self.root/'action-input')
        session = self.worker.numerical_session
        exact = self.call('create_experiment', method='dense')['experiment_id']
        self.assertEqual(self.call('run', experiment_id=exact)['status'], 'computed')
        candidates = []
        for seed in (7, 11):
            p = self.call('create_experiment', method='dmrg', mps_options=OPTIONS, seed=seed)['experiment_id']
            self.assertEqual(self.call('run', experiment_id=p)['status'], 'computed')
            candidates.append(p)
        action = [{'factor_indices': [0], 'matrix': observables.matrix_record(np.diag([1., -1.]))},
                  {'factor_permutation': [2, 0, 3, 1]}]
        actions, native_mes = [], []
        for p in [exact]+candidates:
            selection = {'experiment_id': p, 'qs': [1]} if p == exact else {'candidate_experiment_ids': [p]}
            mes = self.call('measure', kind='mes', **selection, regions=[[0, 1]], boundary_cycle=[1, 0],
                mes_options={'starts': 2, 'seed': 12}, reason='A finite one-ray representation control.')
            measured = self.call('measure', kind='mapping_class',
                mes_bases=[{'measurement': mes['resource'], 'basis_index': 0, 'column_order': [0]}],
                **({'generator_product': 'U*S^-1'} if p != exact else {}),
                action=action, mapping_class='Local unitary control', cycle_action=[[1, 0], [0, 1]],
                framing='Literal ket action; no modular interpretation.', reason='Retain the finite projection and its leakage.')
            self.assertEqual(measured['status'], 'computed')
            actions.append(measured['resource'])
            direct_s = self.call('measure', kind='mapping_class',
                mes_bases=[{'measurement': mes['resource'], 'basis_index': 0, 'column_order': [0]}],
                generator_product='S', action=action, mapping_class='S interpretation control',
                cycle_action=[[0, -1], [1, 0]], framing='Literal action, no physical modular claim.',
                reason='The same leaking ED/native action remains diagnostic under a direct S interpretation.')
            direct_result = json.loads(session.resources[direct_s['resource']])['result']
            previous_result = json.loads(session.resources[measured['resource']])['result']
            previous_projection = previous_result.get('projection', previous_result)
            for field in ('matrix', 'leakage_frobenius', 'source_gram_matrix', 'unitarity_error', 'status'):
                self.assertEqual(direct_result['projection'][field], previous_projection[field])
            self.assertEqual(direct_result['conditional_candidate_count'], 0)
            self.assertTrue(all('relative_twist' not in row and 'U' not in row for row in direct_result['candidates']))
            if p != exact:
                native_mes.append(mes['resource'])
        overlaps = [self.call('measure', kind='ed_overlap', experiment_id=p, other_experiment_id=exact,
            qs=[1, 4], reason='Independent retained physical-state correspondence.')['resource'] for p in candidates]
        native_overlap = self.call('measure', kind='mps_comparison', experiment_id=candidates[0],
            other_experiment_id=candidates[1], energy_tolerance=1e-9, observable_tolerance=1e-8,
            reason='Physical overlap of independently started MPS.')['resource']
        options = dict(quantity='action_matrix', comparison='refinement', tolerance=1e-8,
            correspondence='Same physical action and cut in independently computed finite states.',
            reason='Compare full complex values without assigning a topological label.')
        compressed = []
        for cap in (1, 4):
            ref = self.call('measure', kind='mapping_class', permutation_max_bond=cap,
                mes_bases=[{'measurement': native_mes[0], 'basis_index': 0, 'column_order': [0]}],
                generator_product='U*S^-1', action=action, mapping_class='Local unitary control',
                cycle_action=[[1, 0], [0, 1]], framing='Literal ket action; no modular interpretation.',
                reason='Compare the complete observable under explicit native bond refinement.')
            compressed.append(ref['resource'])
            comparison = self.call('compare_measurements',
                samples=[{'measurement': a} for a in [actions[1], ref['resource']]], **options)
            data = json.loads(session.resources[comparison['resource']])['result']
            self.assertEqual(data['within_tolerance'], cap == 4)
            self.assertEqual(data['source_diagnostics'][1]['action_approximation']['permutation_max_bond'], cap)
            if cap == 1:
                self.assertEqual(data['source_diagnostics'][1]['status'], 'approximate_physical_projection')
                compressed_comparison = data
        samples = [{'measurement': a} for a in actions[:2]]
        with patch.object(mps, 'load_result', side_effect=AssertionError('No MPS load')), \
             patch.object(mps, 'solve', side_effect=AssertionError('No solve')):
            with self.assertRaisesRegex(WorkerRefused, 'every pair'):
                self.call('compare_measurements', samples=samples, **options)
            with self.assertRaisesRegex(WorkerRefused, 'every pair'):
                self.call('compare_measurements', samples=samples, overlaps=overlaps[1:], **options)
            compared = self.call('compare_measurements', samples=samples, overlaps=overlaps[:1], **options)
            result = json.loads(session.resources[compared['resource']])['result']
            self.assertTrue(result['within_tolerance'])
            self.assertGreater(result['source_diagnostics'][0]['leakage_frobenius'], 0.1)
            self.call('compare_measurements', samples=[{'measurement': a} for a in actions[1:]],
                overlaps=[native_overlap], **options)
            twist_options = {**options, 'quantity': 'relative_twists'}
            with self.assertRaisesRegex(WorkerRefused, 'same retained generator'):
                self.call('compare_measurements', samples=samples, overlaps=overlaps[:1], **twist_options)
            twist_samples = [{'measurement': a} for a in actions[1:]]
            twist_ref = self.call('compare_measurements', samples=twist_samples,
                overlaps=[native_overlap], **twist_options)
            twists = json.loads(session.resources[twist_ref['resource']])['result']
            self.assertTrue(twists['within_tolerance'])
            self.assertGreater(twists['source_diagnostics'][0]['leakage_frobenius'], 0.1)
            self.assertIsNone(twists['frame_comparison']['tolerance'])
            s_ref = self.call('compare_measurements', samples=twist_samples,
                overlaps=[native_overlap], **{**options, 'quantity': 'modular_s'})
            s_comparison = json.loads(session.resources[s_ref['resource']])['result']
            self.assertTrue(s_comparison['within_tolerance'])
            self.assertEqual(s_comparison['source_diagnostics'], twists['source_diagnostics'])
            self.call('analyze', observations='Finite same-action comparison agrees while source leakage remains.',
                limitations='No modular or ground-manifold inference.', next_questions='Retain physical applicability.')
            self.worker.checkpoint()
            with patch.object(topo, 'compare_action_frames', side_effect=AssertionError('No repeated comparison')):
                completed = reopen_numerical(self.worker.run_root, session.document)
        numerical.prepare_task(self.source, self.root/'action-history-input', self.policy,
            history=blind_history(completed, session.document))
        self.worker = Worker(self.root/'action-history-run', 'numerical-study', numerical_task=self.root/'action-history-input')
        later = self.worker.numerical_session
        with patch.object(mps, 'load_result', side_effect=AssertionError('Text-only history needs no states')):
            again = self.call('compare_measurements', samples=[{'measurement': 'history/s0001/'+a} for a in actions[:2]],
                overlaps=['history/s0001/'+overlaps[0]], **options)
            repeated = json.loads(later.resources[again['resource']])['result']
            self.assertEqual(repeated, result)
            again = self.call('compare_measurements',
                samples=[{'measurement': 'history/s0001/'+a} for a in [actions[1], compressed[0]]], **options)
            self.assertEqual(json.loads(later.resources[again['resource']])['result'], compressed_comparison)
            again = self.call('compare_measurements',
                samples=[{'measurement': 'history/s0001/'+a} for a in actions[1:]],
                overlaps=['history/s0001/'+native_overlap], **twist_options)
            self.assertEqual(json.loads(later.resources[again['resource']])['result'], twists)
            again = self.call('compare_measurements',
                samples=[{'measurement': 'history/s0001/'+a} for a in actions[1:]],
                overlaps=['history/s0001/'+native_overlap], **{**options, 'quantity': 'modular_s'})
            self.assertEqual(json.loads(later.resources[again['resource']])['result'], s_comparison)
            self.call('analyze', observations='Original saved action comparison remains readable.',
                limitations='Historical precision unchanged.', next_questions='No repeated numerical solve.')
            self.worker.checkpoint()
            reopen_numerical(self.worker.run_root, later.document)
            from autotqft.realization.research_report import numerical_report
            self.assertIn('relative twist', numerical_report(self.worker.run_root, base=self.root))

    def test_ed_overlap_uses_retained_sector_coordinates_and_preserves_history(self):
        from tenpy.networks.mps import MPS
        from autotqft.dshworker import Worker
        from autotqft.realization import numerical_program as numerical
        from autotqft.realization.study_handoff import reopen_numerical, blind_history
        self.source.write_bytes(numerical.encoded(document('spinless_fermion', n=4, complex_action=True)))
        numerical.prepare_task(self.source, self.root/'sector-input', {**self.policy, 'max_dimension': 4})
        self.worker = Worker(self.root/'sector-run', 'numerical-study', numerical_task=self.root/'sector-input')
        sector = {'charges': [{'kind': 'sum', 'local_values': [[0, 1]]*4}], 'label': [1]}
        exact = self.call('create_experiment', method='dense', sector=sector)
        ed = self.call('run', experiment_id=exact['experiment_id'])
        candidate = self.call('create_experiment', method='dmrg', sector=sector, mps_options=OPTIONS, seed=83)
        trial = self.call('run', experiment_id=candidate['experiment_id'])
        session = self.worker.numerical_session
        original = {session.root/r['arrays']['resource']: (session.root/r['arrays']['resource']).read_bytes()
                    for r in (ed, trial)}
        native_theta = MPS.get_theta
        def no_full_ket(state, i, n=2, *args, **kwargs):
            self.assertLess(n, state.L)
            return native_theta(state, i, n, *args, **kwargs)
        with patch.object(MPS, 'get_theta', no_full_ket):
            measured = self.call('measure', kind='ed_overlap', experiment_id=candidate['experiment_id'],
                other_experiment_id=exact['experiment_id'], qs=[1, 4], memory_bytes=1,
                reason='Compare within retained ED coordinates without constructing a complete physical ket.')
        self.assertEqual(measured['status'], 'computed')
        result = json.loads(session.resources[measured['resource']])
        self.assertEqual(result['resource_estimate']['contraction']['reference_coordinate_count'], 4)
        self.assertEqual(result['resource_estimate']['contraction']['full_dimension'], 16)
        self.assertLess(result['result']['prefixes'][0]['distance_to_span'], 1e-9)
        self.assertLess(result['result']['prefixes'][1]['distance_to_span'], 1e-13)
        for path, raw in original.items():
            self.assertEqual(path.read_bytes(), raw)
        self.call('analyze', observations='Actual native MPS compared with complete same-sector ED.',
            limitations='Selected finite span, not a physical ground-space certificate.', next_questions='Retain source precision and coverage.')
        self.worker.checkpoint()
        reopened = reopen_numerical(self.worker.run_root, session.document)
        numerical.prepare_task(self.source, self.root/'restricted-history', {**self.policy, 'max_dimension': 3},
            history=blind_history(reopened, session.document), history_run=self.worker.run_root)
        continued = Worker(self.root/'restricted-run', 'numerical-study', numerical_task=self.root/'restricted-history')
        with patch.object(numerical, 'retained_mps', side_effect=AssertionError('Reject before loading MPS states.')), \
                patch.object(numerical, 'retained_frame', side_effect=AssertionError('Reject before loading ED states.')):
            limited = continued.dispatch('numerical-study.measure', {'kind': 'ed_overlap',
                'experiment_id': 'history/s0001/'+candidate['experiment_id'],
                'other_experiment_id': 'history/s0001/'+exact['experiment_id'], 'qs': [1],
                'reason': 'An explicit ED coordinate-count restriction still applies to the comparison.'})
        self.assertEqual(limited['status'], 'unavailable')
        self.assertIn('retained ED coordinates', json.loads(continued.numerical_session.resources[limited['resource']])['reason'])

    def test_small_prior_estimates_preserve_native_mps_and_measurements(self):
        from autotqft.realization import numerical_program as numerical
        experiment_id = self.call('create_experiment', method='dmrg', memory_bytes=1, mps_options=OPTIONS)
        self.assertEqual(experiment_id['availability'], 'ready')
        result = self.call('run', experiment_id=experiment_id['experiment_id'])
        self.assertEqual(result['status'], 'computed')
        session = self.worker.numerical_session
        path = session.root/result['arrays']['resource']
        original = path.read_bytes()
        values = []
        for supplied in ({}, {'memory_bytes': 1}):
            measured = self.call('measure', experiment_id=experiment_id['experiment_id'], kind='entanglement',
                reason='Reuse the same finite variational state.', **supplied)
            self.assertEqual(measured['status'], 'computed')
            values.append(json.loads(session.resources[measured['resource']])['result'])
        self.assertEqual(values[0], values[1])
        self.assertEqual(path.read_bytes(), original)
        retained = numerical.retained_mps(session, experiment_id['experiment_id'], None)
        reference = dense(retained.model.document)
        self.assertAlmostEqual(float(np.vdot(ket(retained.state), reference @ ket(retained.state)).real),
                               retained.energy, places=9)

    def test_native_correlation_products_and_retained_analysis(self):
        from autotqft.realization import numerical_program as numerical
        from autotqft.realization.study_handoff import reopen_numerical
        p = self.call('create_experiment', method='dmrg', mps_options=OPTIONS)['experiment_id']
        self.assertEqual(self.call('run', experiment_id=p)['status'], 'computed')
        model = interpret(self.worker.numerical_session.document)
        local = np.asarray([[0, -.5j], [.5j, 0]], np.complex128)
        space = model.spaces[model.assignment[0]]
        name = next(k for k in space.definitions if np.array_equal(np.asarray(space.matrix(k), np.complex128), local))
        operators = [{'factor_index': i, 'operator': name} for i in range(4)]
        m = self.call('measure', experiment_id=p, kind='products', correlation_operators=operators,
                      memory_bytes=MEMORY, reason='Complete imaginary-Hermitian spin-channel moments.')
        self.assertEqual(m['status'], 'computed')
        state = numerical.retained_mps(self.worker.numerical_session, p, MEMORY)
        vector = ket(state.state)
        modes = []
        for fraction in (0., .25):
            fourier = np.zeros((16, 16), np.complex128)
            for i in range(4):
                term = np.ones((1, 1), np.complex128)
                for j in range(4):
                    term = np.kron(term, local if i == j else np.eye(2))
                fourier += np.exp(2j*np.pi*fraction*i)*term
            modes.append(np.linalg.norm(fourier @ vector)**2/4)
        candidate = self.call('measure', candidate_experiment_ids=[p], kind='products', correlation_operators=operators,
                              memory_bytes=MEMORY, reason='The resolved one-candidate projector uses the Gram-aware path.')
        with patch.object(mps, 'load_result', side_effect=AssertionError('No native load for scalar analysis')):
            ref = self.call('analyze_correlations', measurement=m['resource'], operators=operators,
                state={'state_index': 1}, momenta=[[0.], [.25]], memory_bytes=MEMORY,
                reason='Same-state finite Fourier comparison, independent of variational convergence.')
            result = json.loads(self.worker.numerical_session.resources[ref['resource']])['result']
            np.testing.assert_allclose([r['raw'] for r in result['structure_factors']], modes, atol=2e-13, rtol=0)
            other = self.call('analyze_correlations', measurement=candidate['resource'], operators=operators,
                state={'q': 1}, momenta=[[0.], [.25]], memory_bytes=MEMORY,
                reason='The normalized one-state projector equals the original pure-state expectation.')
            compared = json.loads(self.worker.numerical_session.resources[other['resource']])['result']
            context = json.loads(self.worker.numerical_session.resources[other['resource']])['source_context']
            self.assertEqual(context['source_frames'][0]['plan'], p)
            self.assertEqual(context['selected_state'], {'q': 1})
            self.assertNotIn('source_run', context)
            np.testing.assert_allclose([r['raw'] for r in compared['structure_factors']], modes, atol=2e-13, rtol=0)
            self.call('analyze', observations='Qualified same-state moments.', limitations='No ground-state certificate.',
                      next_questions='Inspect state and geometry dependence.')
            self.worker.checkpoint()
            self.assertEqual(len(reopen_numerical(self.worker.run_root, state.model.document)['size_analyses']), 2)

    def test_saved_mps_entropy_refinement_and_tee_region_comparison(self):
        from autotqft.dshworker import Worker, WorkerRefused
        from autotqft.realization import numerical_program as numerical
        from autotqft.realization.study_handoff import reopen_numerical
        # Merely declaring an unused fermion space does not make a spin state
        # parity-graded or invalidate its native prefix entropies.
        doc = document('spin_half')
        doc['local_spaces']['unused'] = standard_local_space('spinless_fermion')
        source = self.root/'unused-space.json'
        source.write_bytes(numerical.encoded(doc))
        numerical.prepare_task(source, self.root/'unused-space-input', self.policy)
        self.worker = Worker(self.root/'unused-space-run', 'numerical-study', numerical_task=self.root/'unused-space-input')
        session = self.worker.numerical_session
        samples = []
        for chi in (1, 4):
            p = self.call('create_experiment', method='dmrg', mps_options={**OPTIONS, 'trunc_params': {'chi_max': chi}})['experiment_id']
            self.assertEqual(self.call('run', experiment_id=p)['status'], 'computed')
            m = self.call('measure', experiment_id=p, kind='entanglement', memory_bytes=MEMORY,
                          reason='Compare actual retained prefix entropy under bond refinement.')
            samples.append({'measurement': m['resource'], 'state_index': 1, 'region_index': 0})
        physical = self.call('measure', experiment_id=p, kind='entanglement', regions=[[0]], memory_bytes=MEMORY,
                             reason='The same region through the explicit physical-cut implementation.')
        with patch.object(mps, 'load_result', side_effect=AssertionError('No native state load')), \
             patch.object(mps, 'solve', side_effect=AssertionError('No DMRG')):
            options = dict(quantity='entropy_nats', comparison='refinement', tolerance=1e-8,
                           correspondence='Same finite model, sector and physical cut; compare selected variational trials.',
                           reason='Agreement is empirical, not a ground-state certificate.')
            ref = self.call('compare_measurements', samples=samples, **options)
            family = json.loads(session.resources[ref['resource']])['result']['families'][0]
            self.assertFalse(family['within_tolerance'])
            self.assertGreater(family['observed_spread_nats'], 1e-3)
            self.assertEqual([r['state_sources'][0]['mps_options']['trunc_params']['chi_max'] for r in family['points']], [1, 4])
            self.assertTrue(all(r['state_sources'][0]['quality']['status'] == 'variational_state_returned' for r in family['points']))
            same = self.call('compare_measurements', samples=[samples[1], {**samples[1], 'measurement': physical['resource']}], **options)
            self.assertTrue(json.loads(session.resources[same['resource']])['result']['families'][0]['within_tolerance'])
            with self.assertRaisesRegex(WorkerRefused, 'actual measured state'):
                self.call('compare_measurements', samples=samples, **{**options, 'comparison': 'region'})
            with self.assertRaisesRegex(WorkerRefused, 'state_index=1'):
                self.call('compare_measurements', samples=[samples[0], {**samples[1], 'state_index': 2}], **options)
        # A second partition of one saved MPS is a region experiment, not
        # another bond/size sample or a measurement of thermodynamic gamma.
        tees = [self.call('measure', experiment_id=p, kind='tee', construction='kitaev_preskill', regions=regions,
                         memory_bytes=MEMORY, reason='Finite subtraction control on explicit small regions.')
                for regions in ([[0], [1], [2]], [[0], [2], [3]])]
        self.assertTrue(all(t['status'] == 'computed' for t in tees))
        ref = self.call('compare_measurements', samples=[{'measurement': t['resource'], 'state_index': 1} for t in tees],
                        quantity='gamma_estimate_nats', comparison='region',
                        correspondence='Different triples of regions in the identical retained MPS.',
                        reason='Expose region dependence without assigning a topological constant.')
        value = json.loads(session.resources[ref['resource']])
        self.assertIsNone(value['result']['thermodynamic_gamma'])
        self.assertTrue(all('state_error_allowance_nats' not in r for r in value['result']['families'][0]['points']))
        self.call('analyze', observations='Bond refinement changes the cut entropy; region contrasts retain raw subtractions.',
                  limitations='No global ground state or asymptotic constant is certified.', next_questions='Choose consequential further checks.')
        self.worker.checkpoint()
        with patch.object(mps, 'load_result', side_effect=AssertionError('No load to reopen comparison')):
            reopened = reopen_numerical(self.worker.run_root, session.document)
        self.assertEqual(len(reopened['size_analyses']), 3)

    def test_saved_native_entropies_supply_area_law_analysis_without_new_states(self):
        from autotqft.dshworker import Worker, WorkerRefused
        from autotqft.realization import numerical_program as numerical
        from autotqft.realization.numerical_program_test import bell_dimer_model
        from autotqft.realization.study_handoff import reopen_numerical
        doc = bell_dimer_model(z_field=.5)
        probability = (1+1/math.sqrt(2))/2
        expected = {'entropy_nats': -probability*math.log(probability)-(1-probability)*math.log(1-probability),
                    'renyi2_nats': -math.log(.75)}
        self.source.write_bytes(numerical.encoded(doc))
        numerical.prepare_task(self.source, self.root/'area-input', {**self.policy, 'max_cells': 5})
        self.worker = Worker(self.root/'area-run', 'numerical-study', numerical_task=self.root/'area-input')
        session = self.worker.numerical_session
        samples = []
        for length in range(2, 6):
            p = self.call('create_experiment', method='dmrg', shape=[length, 1],
                mps_options={**OPTIONS, 'trunc_params': {'chi_max': 4, 'svd_min': 1e-14}},
                reason='Converge independent Bell dimers through native two-site DMRG.')['experiment_id']
            self.assertEqual(self.call('run', experiment_id=p)['status'], 'computed')
            m = self.call('measure', experiment_id=p, kind='entanglement',
                regions=[list(range(0, 2*length, 2))], memory_bytes=MEMORY,
                reason='Same physical partition family as the independently qualified full-ED control.')
            samples.append({'measurement': m['resource'], 'state_index': 1, 'region_index': 0})
        with patch.object(mps, 'solve', side_effect=AssertionError('No DMRG during analysis')), \
             patch.object(mps, 'load_result', side_effect=AssertionError('No native load during analysis')):
            options = dict(samples=samples, quantity='entropy_nats', comparison='size',
                correspondence='Same unique dimer ground-state family and repeated physical cut.',
                area_law={'boundary_lengths': [2, 3, 4, 5], 'assumptions': 'Cut-bond count, disconnected regions, no TEE claim.'},
                reason='Fit the actual MPS entropies to the independent Bell-pair identity.')
            for quantity, slope in expected.items():
                ref = self.call('compare_measurements', **{**options, 'quantity': quantity})
                result = json.loads(session.resources[ref['resource']])['result']
                self.assertEqual(result['quantity'], quantity)
                for fit in result['area_law']['fits']:
                    self.assertAlmostEqual(fit['slope_nats_per_length'], slope, places=11)
                    self.assertAlmostEqual(fit['constant_term_nats'], 0., places=11)
                    self.assertNotIn('constant_state_error_allowance_nats', fit)
                self.assertIsNone(result['thermodynamic_gamma'])
                self.assertTrue(all(p['state_sources'][0]['quality']['status'] == 'variational_state_returned'
                                    for p in result['families'][0]['points']))
            with self.assertRaisesRegex(WorkerRefused, 'region or size'):
                self.call('compare_measurements', **{**options, 'quantity': 'relative_twists'})
            self.call('analyze', observations='Native physical entropies follow the analytic dimer law.',
                limitations='Missing numerical error bounds remain missing; no TEE interpretation.',
                next_questions='State quality and physical geometry need independent checks for other models.')
            self.worker.checkpoint()
            self.assertEqual(len(reopen_numerical(self.worker.run_root, session.document)['size_analyses']), 2)

    def test_entropy_comparison_preserves_missing_fermion_prefix_parity_check(self):
        from autotqft.dshworker import Worker
        from autotqft.realization import numerical_program as numerical
        source = self.root/'fermion.json'
        source.write_bytes(numerical.encoded(document('spinless_fermion')))
        numerical.prepare_task(source, self.root/'fermion-input', self.policy)
        self.worker = Worker(self.root/'fermion-run', 'numerical-study', numerical_task=self.root/'fermion-input')
        p = self.call('create_experiment', method='dmrg', mps_options=OPTIONS)['experiment_id']
        self.assertEqual(self.call('run', experiment_id=p)['status'], 'computed')
        a = self.call('measure', experiment_id=p, kind='entanglement', memory_bytes=MEMORY, reason='Native prefix diagnostic.')
        b = self.call('measure', experiment_id=p, kind='entanglement', regions=[[0]], memory_bytes=MEMORY,
                      reason='Physical region with the explicit parity check.')
        ref = self.call('compare_measurements', samples=[{'measurement': r['resource'], 'state_index': 1, 'region_index': 0} for r in (a, b)],
            quantity='entropy_nats', comparison='refinement', tolerance=1e-8,
            correspondence='Same state and cut, different retained parity evidence.', reason='Missing parity is not a zero entropy.')
        family = json.loads(self.worker.numerical_session.resources[ref['resource']])['result']['families'][0]
        self.assertTrue(family['within_tolerance'])
        self.assertTrue(all(p['status'] == 'computed' for p in family['points']))
        session = self.worker.numerical_session
        old = json.loads(session.resources[a['resource']])
        old['result'] = json.loads(session.resources[session.runs[p]['summary']['resource']])['bond_entanglement']
        legacy = session.store('measurements/m0003.json', numerical.encoded(old))
        session.ledger['measurements'].append(legacy)
        ref = self.call('compare_measurements', samples=[{'measurement': r['resource'], 'state_index': 1, 'region_index': 0}
                                                       for r in (legacy, b)],
            quantity='entropy_nats', comparison='region', tolerance=1e-8,
            correspondence='Original prefix diagnostics lack parity evidence.', reason='Do not upgrade historical diagnostics.')
        family = json.loads(session.resources[ref['resource']])['result']['families'][0]
        self.assertEqual(family['points'][0]['status'], 'physical_parity_not_recorded')
        self.assertIsNone(family['points'][0]['value_nats'])
        self.assertIsNotNone(family['points'][0]['diagnostic_value_nats'])
        self.assertIsNone(family['within_tolerance'])

        ref = self.call('compare_measurements', samples=[{'measurement': r['resource'], 'state_index': 1, 'region_index': 0}
                                                       for r in (legacy, b)],
            quantity='renyi2_nats', comparison='region', tolerance=1e-8,
            correspondence='Same state; legacy prefix contains no Renyi-2 value.', reason='Do not substitute von Neumann entropy.')
        family = json.loads(session.resources[ref['resource']])['result']['families'][0]
        self.assertEqual(family['points'][0]['status'], 'physical_parity_not_recorded')
        self.assertIsNone(family['points'][0]['value_nats'])
        self.assertIsNone(family['points'][0]['diagnostic_value_nats'])
        self.assertIsNotNone(family['points'][1]['value_nats'])
        self.assertFalse(family['complete_selected_values'])
        self.assertIsNone(family['within_tolerance'])

    def test_noncanonical_legacy_prefix_entropy_remains_diagnostic(self):
        from autotqft.dshworker import Worker
        from autotqft.realization import numerical_program as numerical
        from autotqft.realization.study_handoff import blind_history, reopen_numerical
        doc = document('spin_half', n=6, complex_action=True)
        self.source.write_bytes(numerical.encoded(doc))
        policy = {**self.policy, 'max_dimension': 64}
        numerical.prepare_task(self.source, self.root/'mixer-input', policy)
        self.worker = Worker(self.root/'mixer-run', 'numerical-study', numerical_task=self.root/'mixer-input')
        options = deepcopy(OPTIONS)
        options.update(max_sweeps=1, min_sweeps=1, mixer=True)
        options['trunc_params']['chi_max'] = 2
        p = self.call('create_experiment', method='dmrg', mps_options=options, seed=4)['experiment_id']
        self.assertEqual(self.call('run', experiment_id=p)['status'], 'computed')
        session = self.worker.numerical_session
        retained = numerical.retained_mps(session, p, MEMORY)
        self.assertGreater(retained.diagnostics['canonical_norm_defect'], .01)
        vector = ket(retained.state)
        vector /= np.linalg.norm(vector)
        exact = []
        for cut in range(1, 6):
            probabilities = np.linalg.svd(vector.reshape(2**cut, -1), compute_uv=False)**2
            positive = probabilities[probabilities > 0]
            exact.append(float(-positive @ np.log(positive)))
        old_entropy = retained.state.entanglement_entropy()
        self.assertGreater(np.max(np.abs(old_entropy-exact)), .01)
        modern = self.call('measure', experiment_id=p, kind='entanglement', memory_bytes=MEMORY,
                           reason='Compare the same physical state with independent full-ket reductions.')
        measured = json.loads(session.resources[modern['resource']])
        np.testing.assert_allclose([r['entropy_nats'] for r in measured['result']['regions']],
                                   exact, atol=2e-12, rtol=0)
        fixed = json.loads(session.resources[session.runs[p]['summary']['resource']])['bond_entanglement']
        old = {k: v for k, v in fixed.items() if k != 'canonical_norm_defect'}
        # Reconstruct the old format with the native return's actual stored S;
        # the physical candidate is unchanged, and no numerical value is faked.
        old['entropy'] = old_entropy.tolist()
        old['probabilities'] = [np.sort(retained.state.get_SR(i)**2)[::-1].tolist() for i in range(5)]
        legacy = session.store('measurements/m0002.json', numerical.encoded({**measured, 'result': old}))
        corrected = session.store('measurements/m0003.json', numerical.encoded({**measured, 'result': fixed}))
        session.ledger['measurements'].extend([legacy, corrected])
        selected = int(np.argmax(np.abs(old_entropy-exact)))
        options = dict(quantity='entropy_nats', comparison='region', tolerance=1e-8,
            correspondence='Identical saved MPS and physical cut.',
            reason='Canonical form must qualify the stored Schmidt values before an entropy comparison.')
        with patch.object(mps, 'load_result', side_effect=AssertionError('No MPS load during comparison')), \
             patch.object(mps, 'solve', side_effect=AssertionError('No DMRG during comparison')):
            for source in (legacy, corrected):
                ref = self.call('compare_measurements', samples=[
                    {'measurement': r['resource'], 'state_index': 1, 'region_index': selected}
                    for r in (source, modern)], **options)
                family = json.loads(session.resources[ref['resource']])['result']['families'][0]
                point = family['points'][0]
                if source == legacy:
                    self.assertEqual(point['status'], 'diagnostic_only_noncanonical')
                    self.assertIsNone(point['value_nats'])
                    self.assertAlmostEqual(point['diagnostic_value_nats'], old_entropy[selected], places=13)
                    self.assertGreater(point['prefix_canonicality']['norm_defect'], .01)
                    self.assertIsNone(family['within_tolerance'])
                else:
                    self.assertEqual(point['status'], 'computed')
                    self.assertLess(point['prefix_canonicality']['norm_defect'], 1e-12)
                    self.assertTrue(family['within_tolerance'])
            self.call('analyze', observations='Old noncanonical Schmidt values remain diagnostic.',
                limitations='The canonicality test is not ground-state or observable convergence.',
                next_questions='Use the retained state for physical measurements when needed.')
            self.worker.checkpoint()
            reopened = reopen_numerical(self.worker.run_root, session.document)
            numerical.prepare_task(self.source, self.root/'history-input', {**policy, 'max_runs': 0},
                                   history=blind_history(reopened, session.document))
            history = Worker(self.root/'history-run', 'numerical-study', numerical_task=self.root/'history-input')
            ref = history.dispatch('numerical-study.compare_measurements', {**options, 'samples': [
                {'measurement': 'history/s0001/'+r['resource'], 'state_index': 1, 'region_index': selected}
                for r in (legacy, modern)]})
            family = json.loads(history.numerical_session.resources[ref['resource']])['result']['families'][0]
            self.assertEqual(family['points'][0]['status'], 'diagnostic_only_noncanonical')
            self.assertIsNone(family['within_tolerance'])

    def test_missing_historical_renyi_entropy_remains_unknown(self):
        from autotqft.realization import numerical_program as numerical
        from autotqft.realization.study_handoff import reopen_numerical
        p = self.call('create_experiment', method='dmrg', mps_options=OPTIONS)['experiment_id']
        self.assertEqual(self.call('run', experiment_id=p)['status'], 'computed')
        modern = self.call('measure', experiment_id=p, kind='entanglement', regions=[[0]],
                           memory_bytes=MEMORY, reason='Retain both entropy definitions.')
        session = self.worker.numerical_session
        old = json.loads(session.resources[modern['resource']])
        old['result'] = json.loads(session.resources[session.runs[p]['summary']['resource']])['bond_entanglement']
        old['result'].pop('canonical_norm_defect')
        legacy = session.store('measurements/m0002.json', numerical.encoded(old))
        session.ledger['measurements'].append(legacy)
        samples = [{'measurement': r['resource'], 'state_index': 1, 'region_index': 0}
                   for r in (legacy, modern)]
        canonical = self.call('compare_measurements', samples=samples,
            quantity='entropy_nats', comparison='region', tolerance=1e-8,
            correspondence='Identical state and cut, with canonical-form evidence in the original solve.',
            reason='A valid canonical legacy entropy remains usable.')
        family = json.loads(session.resources[canonical['resource']])['result']['families'][0]
        self.assertTrue(family['within_tolerance'])
        self.assertLess(family['points'][0]['prefix_canonicality']['norm_defect'], 1e-12)
        # Missing source diagnostics are not zero canonical error. Exercise
        # that supported historical view without rewriting the retained solve.
        def without_canonical_evidence(ref):
            value = json.loads(session.resources[ref['resource']])
            if ref == session.runs[p]['summary']:
                value['quality'].pop('canonical_norm_defect')
            return value
        known = numerical.evidence_sources(session.ledger)
        known.update({r['resource']: r for r in session.ledger['measurements']})
        point, _, _, _ = numerical._entropy_sample(samples[0], 'entropy_nats', known, without_canonical_evidence)
        self.assertEqual(point['status'], 'canonical_form_not_recorded')
        self.assertIsNone(point['value_nats'])
        self.assertIsNotNone(point['diagnostic_value_nats'])
        ref = self.call('compare_measurements', samples=[{'measurement': r['resource'], 'state_index': 1, 'region_index': 0}
                                                       for r in (legacy, modern)],
            quantity='renyi2_nats', comparison='region', tolerance=1e-8,
            correspondence='Identical state and cut; historical prefix retains only von Neumann entropy.',
            reason='A missing entropy definition cannot supply agreement or a numerical zero.')
        family = json.loads(session.resources[ref['resource']])['result']['families'][0]
        self.assertEqual(family['points'][0]['status'], 'quantity_not_recorded')
        self.assertIsNone(family['points'][0]['value_nats'])
        self.assertIsNotNone(family['points'][1]['value_nats'])
        self.assertFalse(family['complete_selected_values'])
        self.assertIsNone(family['within_tolerance'])
        self.call('analyze', observations='Only the modern record supplies Renyi-2 entropy.',
                  limitations='A historical von Neumann value cannot fill this comparison.', next_questions='No new solve is needed.')
        self.worker.checkpoint()
        self.assertEqual(len(reopen_numerical(self.worker.run_root, session.document)['size_analyses']), 2)

    def test_product_admission_separates_loading_and_contraction_peaks(self):
        from autotqft.realization import numerical_program as numerical
        session = self.worker.numerical_session
        experiment_ids, results, metadata = [], [], []
        for chi in (1, 4):
            experiment_id = self.call('create_experiment', method='dmrg', mps_options={
                **OPTIONS, 'trunc_params': {'chi_max': chi}})['experiment_id']
            self.assertEqual(self.call('run', experiment_id=experiment_id)['status'], 'computed')
            experiment_ids.append(experiment_id)
            results.append(numerical.retained_mps(session, experiment_id, MEMORY))
            metadata.append(numerical.mps_source(session, experiment_id))
        word = [{'factor_index': 0, 'operator': 'o0'}]
        for count in (1, 2):
            with self.subTest(sources=count):
                chosen = results[:count]
                resident = [mps.state_bytes(r.state) for r in chosen]
                loads = sum(row[2] for row in metadata[:count])
                statistics = sum(row[1]['costs']['estimate']['native_statistics_bytes']
                                 for row in metadata[:count])
                costs = [mps.measurement_estimate(r, operands=word, memory_bytes=MEMORY)
                         for r in chosen]
                overhead = numerical.resident_overhead(session, mps.RUNTIME_ALLOWANCE_BYTES)['resident_overhead_bytes']
                contraction = max(row['estimated_peak_bytes']+sum(resident)-resident[i]
                                  for i, row in enumerate(costs)) + statistics
                needed = max(mps.RUNTIME_ALLOWANCE_BYTES+loads, contraction)+overhead
                duplicated = max(row['estimated_peak_bytes'] for row in costs)+loads+overhead
                self.assertLess(needed, duplicated)
                allocation = (needed+duplicated)//2
                options = (dict(kind='products') if count == 1 else
                           dict(kind='mps_comparison', other_experiment_id=experiment_ids[1],
                                energy_tolerance=1e-9, observable_tolerance=1e-8))
                measured = self.call('measure', experiment_id=experiment_ids[0], products=[{'operators': word}],
                    memory_bytes=allocation, reason='Admit each resident input once across sequential phases.', **options)
                self.assertEqual(measured['status'], 'computed', measured)
                self.assertEqual(measured['resource_estimate']['calculation']['aggregation'],
                                 'maximum_of_sequential_stage_peaks')
                view = json.loads(session.resources[measured['resource']])['result']
                observed = observables.matrix_from_record(view['expectations'] if count == 1 else
                    view['measured_observables']['0']).ravel()
                action = dense(observables.product_document(chosen[0].model, word))
                expected = [np.vdot(ket(r.state), action @ ket(r.state)) for r in chosen]
                np.testing.assert_allclose(observed, expected, atol=1e-12)

    def test_large_local_space_retained_loads_reserve_site_operators(self):
        from autotqft.dshworker import Worker, WorkerRefused
        from autotqft.realization import numerical_program as numerical

        # A tiny product MPS can carry far larger native site operators.
        doc = document('spin_half', n=3)
        doc['terms'], doc['domains'] = [], {}
        doc['local_spaces']['Q'] = {'basis': {'states': list(range(128))},
            'operators': {'n': {'matrix': [[i if i == j else 0 for j in range(128)]
                                         for i in range(128)]}}}
        for i in range(3):
            add(doc, 1, [('n', i)])
        source = self.root/'large-local.json'
        source.write_bytes(numerical.encoded(doc))
        memory = 2*MEMORY  # A planning prior; site-operator storage is reported separately.
        numerical.prepare_task(source, self.root/'large-input', {**self.policy, 'memory_bytes': memory})
        self.worker = Worker(self.root/'large-run', 'numerical-study', numerical_task=self.root/'large-input')
        options = {**OPTIONS, 'trunc_params': {'chi_max': 1}, 'max_sweeps': 1, 'diag_method': 'lanczos'}
        experiment_ids, snapshots, loads, old_loads = [], {}, [], []
        session = self.worker.numerical_session
        for seed in (1, 2):
            experiment_id = self.call('create_experiment', method='dmrg', mps_options=options, seed=seed)['experiment_id']
            record = self.call('run', experiment_id=experiment_id)
            self.assertEqual(record['status'], 'computed', record)
            experiment_ids.append(experiment_id)
            path = session.root/record['arrays']['resource']
            snapshots[path] = path.read_bytes()
            result = mps.load_result(path)
            _, summary, load = numerical.mps_source(session, experiment_id)
            estimate = summary['costs']['estimate']
            old = 3*sum(estimate[k] for k in ('mps_bytes_upper_bound',
                'schmidt_bytes_upper_bound', 'native_statistics_bytes'))
            self.assertGreater(mps.state_bytes(result.state), 10*old)
            self.assertGreater(load, mps.state_bytes(result.state))
            loads.append(load)
            old_loads.append(old)

        # Cost reports include native site operators, without a per-load quota.
        loaded = numerical.retained_mps(session, experiment_ids[0], 1)
        self.assertAlmostEqual(loaded.energy, 0., places=12)
        measured = self.call('measure', experiment_id=experiment_ids[0], kind='entanglement', memory_bytes=1,
                             reason='Load original native tensors despite an underestimated prior.')
        self.assertEqual(measured['status'], 'computed')
        self.assertGreater(measured['resource_estimate']['estimated_peak_bytes'], max(loads))

        with patch.object(mps, 'compile_mpo', side_effect=AssertionError('No recompile to load')):
            loaded = numerical.retained_mps(session, experiment_ids[0], memory)
            self.assertAlmostEqual(loaded.energy, 0., places=12)
            operator = next(iter(loaded.model.spaces[loaded.model.assignment[0]].definitions))
            self.assertAlmostEqual(loaded.expectation([{'factor_index': 0, 'operator': operator}],
                                                     memory_bytes=memory), 0.)
            measured = self.call('measure', experiment_id=experiment_ids[0], other_experiment_id=experiment_ids[1], kind='mps_comparison',
                energy_tolerance=1e-9, observable_tolerance=1e-8, memory_bytes=memory,
                reason='Reopen both states under a sufficient allocation.')
            self.assertEqual(measured['status'], 'computed', measured)
            pair = json.loads(session.resources[measured['resource']])['result']['pairs'][0]
            self.assertAlmostEqual(pair['fidelity'], 1.)
        variance = self.call('measure', experiment_id=experiment_ids[0], kind='energy_variance', memory_bytes=memory,
            reason='Check the normalized product ground state without a full physical ket.')
        self.assertEqual(variance['status'], 'computed', variance)
        diagnostic = json.loads(session.resources[variance['resource']])['result']
        self.assertAlmostEqual(diagnostic['energy'], 0., places=12)
        self.assertAlmostEqual(diagnostic['variance'], 0., places=12)
        for path, original in snapshots.items():
            self.assertEqual(path.read_bytes(), original)

    def test_ed_and_mps_keep_distinct_evidence_and_reopen_history(self):
        from autotqft.dshworker import Worker, WorkerRefused
        from autotqft.realization import numerical_program as numerical
        from autotqft.realization.study_handoff import reopen_numerical, blind_history
        exact = self.call('create_experiment', method='dense')
        ed = self.call('run', experiment_id=exact['experiment_id'])
        selected = self.call('create_experiment', method='dmrg', mps_options=OPTIONS, seed=3)
        result = self.call('run', experiment_id=selected['experiment_id'])
        session = self.worker.numerical_session
        summary = json.loads(session.resources[result['summary']['resource']])
        expected = json.loads(session.resources[ed['summary']['resource']])['energies'][0]
        self.assertEqual(result['status'], 'computed')
        self.assertAlmostEqual(summary['energy'], expected, places=10)
        self.assertEqual(result['quality'], 'variational_state_returned')
        self.assertNotIn('prefixes', result)
        self.assertNotIn('energies', summary)
        self.assertTrue(result['arrays']['resource'].endswith('.h5'))
        self.assertNotIn(result['arrays']['resource'], session.resources)
        variance = self.call('measure', experiment_id=selected['experiment_id'], kind='energy_variance', memory_bytes=MEMORY,
            reason='Optional state-quality diagnostic, not a ground-state or observable certificate.')
        self.assertEqual(variance['status'], 'computed')
        diagnostic = json.loads(session.resources[variance['resource']])
        self.assertEqual(diagnostic['result']['status'], 'roundoff_limited')
        self.assertEqual(diagnostic['source_run'], variance['source_run'])
        with self.assertRaisesRegex(WorkerRefused, 'ED'):
            self.call('measure', experiment_id=exact['experiment_id'], kind='energy_variance', qs=[1], memory_bytes=MEMORY,
                      reason='The native double-MPO diagnostic applies to retained MPS only.')
        comparison = self.call('measure', experiment_id=selected['experiment_id'], kind='ed_overlap', other_experiment_id=exact['experiment_id'],
            qs=[1, 2], memory_bytes=MEMORY, reason='Compare the MPS with selected complete-ED spans.')
        self.assertEqual(comparison['status'], 'computed')
        compared = json.loads(session.resources[comparison['resource']])
        self.assertLess(compared['result']['prefixes'][0]['distance_to_span'], 3e-6)
        self.assertNotIn('ground_state_count', compared['result'])
        limited = self.call('measure', experiment_id=selected['experiment_id'], kind='ed_overlap', other_experiment_id=exact['experiment_id'],
            qs=[1, 2], memory_bytes=1, reason='The same retained states under a different prior.')
        self.assertEqual(limited['status'], 'computed')
        self.assertEqual(json.loads(session.resources[limited['resource']])['result']['prefixes'],
                         compared['result']['prefixes'])
        with patch.object(mps, 'ed_overlap', side_effect=RuntimeError('comparison contraction failure')):
            failed = self.call('measure', experiment_id=selected['experiment_id'], kind='ed_overlap', other_experiment_id=exact['experiment_id'],
                qs=[1], memory_bytes=MEMORY, reason='Retain both original sources after a comparison failure.')
            self.assertEqual(failed['status'], 'implementation_failure')
        tampered = deepcopy(compared)
        tampered['reference_ed']['spectral_evidence_reference'] = compared['reference_ed']['summary_reference']
        def changed_read(ref):
            return tampered if ref['resource'] == comparison['resource'] else json.loads(session.resources[ref['resource']])
        with self.assertRaisesRegex(ValueError, 'coverage'):
            numerical.read_derived(None, session.ledger, changed_read, session.ledger['input_bindings'])
        tampered = deepcopy(compared)
        tampered['request']['qs'] = [0]
        with self.assertRaisesRegex(ValueError, 'declared request'):
            numerical.read_derived(None, session.ledger, changed_read, session.ledger['input_bindings'])
        for verb, args in (
                ('measure', {'experiment_id': selected['experiment_id'], 'kind': 'products', 'qs': [1],
                             'products': [{'operators': [{'factor_index': 0, 'operator': 'o0'}]}],
                             'memory_bytes': MEMORY, 'reason': 'Check method applicability.'}),
                ('compare_sizes', {'experiment_ids': [exact['experiment_id'], selected['experiment_id']], 'reason': 'Check method applicability.'} )):
            with self.subTest(verb=verb), self.assertRaisesRegex(WorkerRefused, 'does not accept: qs' if verb == 'measure' else 'ED'):
                self.call(verb, **args)
        self.call('analyze', observations='A small MPS energy agrees with a complete ED reference.',
            limitations='One variational state supplies neither ground-space coverage nor a gap.',
            next_questions='Compare selected observables and controlled refinements.')
        self.worker.checkpoint()
        with patch.object(mps, 'solve', side_effect=AssertionError('No solve on completed-result reading')):
            reopened = reopen_numerical(self.worker.run_root, session.document)
            self.assertEqual(len(reopened['raw_arrays']), 2)
            history = blind_history(reopened, session.document)
            numerical.prepare_task(self.source, self.root/'history-input', {**self.policy, 'max_runs': 0},
                history=history, history_run=self.worker.run_root)
            continued = Worker(self.root/'history-run', 'numerical-study', numerical_task=self.root/'history-input')
            self.addCleanup(continued.close)
            retained = numerical.retained_state_path(continued.numerical_session,
                                                    'history/s0001/'+selected['experiment_id'])
            self.assertEqual(retained, session.root/result['arrays']['resource'])
            self.assertTrue(retained.is_file())
            measured = continued.dispatch('numerical-study.measure', {'experiment_id': 'history/s0001/'+selected['experiment_id'],
                'kind': 'ed_overlap', 'other_experiment_id': 'history/s0001/'+exact['experiment_id'], 'qs': [1, 2],
                'memory_bytes': MEMORY, 'reason': 'Reuse both original methods without solving again.'})
            self.assertEqual(measured['status'], 'computed')
            measured = continued.dispatch('numerical-study.measure', {'experiment_id': 'history/s0001/'+selected['experiment_id'],
                'kind': 'energy_variance', 'memory_bytes': MEMORY, 'reason': 'Contract the original retained MPS.'})
            self.assertEqual(measured['status'], 'computed')
            continued.dispatch('numerical-study.analyze', {'observations': 'Retained ED and MPS evidence read.',
                'limitations': 'No new numerical experiment.', 'next_questions': 'Refine if useful.'})
            continued.checkpoint()
            reopen_numerical(continued.run_root, session.document)

    def test_mps_uses_tensor_cost_instead_of_ed_dimension_limit(self):
        from autotqft.dshworker import Worker, WorkerRefused
        from autotqft.realization import numerical_program as numerical
        numerical.prepare_task(self.source, self.root/'limited', {**self.policy, 'max_dimension': 1})
        self.worker = Worker(self.root/'limited-run', 'numerical-study', numerical_task=self.root/'limited')
        self.assertEqual(self.call('create_experiment', method='dense')['availability'], 'dimension_budget_exceeded')
        self.assertEqual(self.call('create_experiment', method='dmrg', mps_options=OPTIONS)['availability'], 'ready')
        underestimated = self.call('create_experiment', method='dmrg', mps_options=OPTIONS, memory_bytes=1)
        self.assertEqual(underestimated['availability'], 'ready')
        with self.assertRaises(WorkerRefused):
            self.call('create_experiment', method='dmrg', mps_options={**OPTIONS, 'max_hours': 0.1})
        with self.assertRaises(WorkerRefused):
            self.call('create_experiment', method='dense', mps_options=OPTIONS)

    def test_result_reader_preserves_physical_scope_and_failed_summary_keeps_state(self):
        from autotqft.realization import numerical_program as numerical
        selected = self.call('create_experiment', method='dmrg', mps_options=OPTIONS)
        record = self.call('run', experiment_id=selected['experiment_id'])
        session = self.worker.numerical_session
        doc, request = session.experiments[selected['experiment_id']]
        record = session.runs[selected['experiment_id']]
        def read(ref):
            return None if ref['resource'].endswith('.h5') else json.loads(session.resources[ref['resource']])
        numerical.read_result(record, read, doc, request)
        for changed in ({**request, 'method': 'complete_dense_reference'},
                        {**request, 'sector': {'charges': [], 'label': []}}):
            with self.assertRaisesRegex(ValueError, 'variational scope'):
                numerical.read_result(record, read, doc, changed)
        with self.assertRaisesRegex(ValueError, 'variational scope'):
            numerical.read_result(record, read, {**doc, 'instance': {**doc['instance'], 'shape': [3]}}, request)
        next_plan = self.call('create_experiment', method='dmrg', mps_options=OPTIONS)
        with patch.object(mps.MPSResult, 'summary', side_effect=RuntimeError('after persistence')):
            failed = self.call('run', experiment_id=next_plan['experiment_id'])
        self.assertEqual(failed['status'], 'implementation_failure')
        self.assertTrue((session.root/failed['arrays']['resource']).is_file())
        self.assertNotIn('summary', failed)

    def test_refinement_measurements_and_history_keep_original_trials(self):
        from autotqft.dshworker import Worker, WorkerRefused
        from autotqft.realization import numerical_program as numerical
        from autotqft.realization.study_handoff import reopen_numerical, blind_history
        session = self.worker.numerical_session
        coarse = self.call('create_experiment', method='dmrg', mps_options={**OPTIONS, 'trunc_params': {'chi_max': 1}})
        old = self.call('run', experiment_id=coarse['experiment_id'])
        old_bytes = (session.root/old['arrays']['resource']).read_bytes()
        summary_path = session.root/old['summary']['resource']
        original_summary = summary_path.read_bytes()
        before = deepcopy(session.ledger)
        for missing in (True, False):
            try:
                if missing:
                    summary_path.unlink()
                else:
                    summary_path.write_bytes(original_summary+b' ')
                with patch.object(mps, 'load_result', side_effect=AssertionError('Reject lost source metadata before loading a state')), \
                     self.assertRaisesRegex(WorkerRefused, '(Missing|Changed) research artifact'):
                    self.call('create_experiment', method='dmrg', mps_options=OPTIONS,
                              initial_experiment_id=coarse['experiment_id'])
                self.assertEqual(session.ledger, before)
            finally:
                summary_path.write_bytes(original_summary)
        refined = self.call('create_experiment', method='dmrg', mps_options=OPTIONS, initial_experiment_id=coarse['experiment_id'])
        result = self.call('run', experiment_id=refined['experiment_id'])
        self.assertEqual(result['status'], 'computed')
        summary = json.loads(session.resources[result['summary']['resource']])
        self.assertEqual(summary['diagnostics']['initial_state'], 'retained_mps_copy')
        expected, vectors = eigh(dense(session.document))
        self.assertAlmostEqual(summary['energy'], expected[0], places=10)
        self.assertGreater(json.loads(session.resources[old['summary']['resource']])['energy']-expected[0], 1e-4)
        self.assertEqual((session.root/old['arrays']['resource']).read_bytes(), old_bytes)
        word = [{'factor_index': i, 'operator': 'o0'} for i in range(4)]
        measured = self.call('measure', experiment_id=refined['experiment_id'], kind='products',
            products=[{'operators': word}], memory_bytes=MEMORY, reason='Compare a retained string with complete ED.')
        view = json.loads(session.resources[measured['resource']])
        action = dense(observables.product_document(interpret(session.document), word))
        vector = vectors[:, 0]
        value = np.vdot(vector, action @ vector)
        actual = observables.matrix_from_record(view['result']['expectations'])[0, 0]
        self.assertAlmostEqual(abs(actual-value), 0., places=9)
        events = []
        with patch.object(numerical, 'numerical_progress', side_effect=lambda key, event: events.append(event)), \
                patch('tenpy.networks.mps.MPS.expectation_value_term', side_effect=RuntimeError('contraction failure')):
            failed = self.call('measure', experiment_id=refined['experiment_id'], kind='products', products=[{'operators': word}],
                memory_bytes=MEMORY, reason='Check failed observation progress.')
            self.assertEqual(failed['status'], 'implementation_failure')
        self.assertEqual([e['phase'] for e in events], ['mps_measurement_start', 'mps_measurement_failure'])
        self.assertEqual((session.root/old['arrays']['resource']).read_bytes(), old_bytes)
        underestimated = self.call('measure', experiment_id=refined['experiment_id'], kind='entanglement', memory_bytes=1,
            reason='An underestimated prior does not refuse the saved state.')
        self.assertEqual(underestimated['status'], 'computed')
        comparison = self.call('measure', experiment_id=coarse['experiment_id'], kind='mps_comparison', other_experiment_id=refined['experiment_id'],
            products=[{'operators': word}], energy_tolerance=1e-9, observable_tolerance=1e-8,
            memory_bytes=MEMORY, reason='Check bond refinement on the same finite problem.')
        compared = json.loads(session.resources[comparison['resource']])['result']
        self.assertEqual(compared['higher_trial_energy_indices'], [0])
        self.assertFalse(compared['pairs'][0]['energy_agrees'])
        self.call('measure', experiment_id=refined['experiment_id'], kind='entanglement', memory_bytes=MEMORY,
                  reason='Retain ordinary chain-prefix entropy.')
        with self.assertRaises(WorkerRefused):
            self.call('create_experiment', method='dmrg', mps_options=OPTIONS, initial_experiment_id=coarse['experiment_id'], seed=1)
        self.call('analyze', observations='A bond refinement lowers the variational energy toward complete ED.',
                  limitations='This finite result does not supply a gap or thermodynamic claim.', next_questions='Inspect a fresh start if useful.')
        self.worker.checkpoint()
        reopened = reopen_numerical(self.worker.run_root, session.document)
        history = blind_history(reopened, session.document)
        numerical.prepare_task(self.source, self.root/'refinement-history', self.policy,
            history=history, history_run=self.worker.run_root)
        continued = Worker(self.root/'refinement-continued', 'numerical-study', numerical_task=self.root/'refinement-history')
        followup = continued.dispatch('numerical-study.create_experiment', {'method': 'dmrg', 'mps_options': OPTIONS,
            'initial_experiment_id': 'history/s0001/'+refined['experiment_id']})
        new = continued.dispatch('numerical-study.run', {'experiment_id': followup['experiment_id']})
        self.assertEqual(new['status'], 'computed')
        continued.dispatch('numerical-study.measure', {'experiment_id': new['experiment_id'], 'kind': 'mps_comparison',
            'other_experiment_id': 'history/s0001/'+refined['experiment_id'], 'energy_tolerance': 1e-9, 'observable_tolerance': 1e-8,
            'memory_bytes': MEMORY, 'reason': 'Check a continuation against its immutable original state.'})
        continued.dispatch('numerical-study.analyze', {'observations': 'Retained refinement reopened.',
            'limitations': 'Empirical agreement only.', 'next_questions': 'Select useful physical evidence.'})
        continued.checkpoint()
        reopened_again = reopen_numerical(continued.run_root, session.document)
        numerical.validate_history(blind_history(reopened_again, session.document), session.document)

    def test_compute_entrypoint_and_native_progress_preserve_variational_scope(self):
        import os
        import shutil
        import subprocess
        import sys
        from autotqft.realization import numerical_program as numerical
        from autotqft.realization.numerical_execution import numerical_sources
        from autotqft.realization.study_handoff import reopen_numerical
        ground = self.call('create_experiment', method='dmrg', mps_options=OPTIONS)
        self.call('run', experiment_id=ground['experiment_id'])
        experiment_id = self.call('create_experiment', method='dmrg', mps_options=OPTIONS, orthogonal_experiment_ids=[ground['experiment_id']])
        self.call('run', experiment_id=experiment_id['experiment_id'])
        experiment_id = self.call('create_experiment', method='dmrg', mps_options=OPTIONS, initial_experiment_id=experiment_id['experiment_id'],
                         orthogonal_experiment_ids=[ground['experiment_id']])
        doc, request = self.worker.numerical_session.experiments[experiment_id['experiment_id']]
        selected = self.root/'experiment.json'
        selected.write_bytes(numerical.encoded({'document': doc, 'request': request}))
        for name, reference in numerical.mps_input_references(request).items():
            shutil.copyfile(numerical.mps_input_path(self.worker.numerical_session, request, name, reference), self.root/name)
        source = Path(__file__).resolve().parents[3]
        self.assertIn('prototype/autotqft/realization/mps.py', numerical_sources(source))
        snapshot = self.root/'source'
        for name in numerical_sources(source):
            target = snapshot/name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source/name, target)
        env = {**os.environ, 'PYTHONPATH': str(snapshot/'prototype'), 'AUTOTQFT_REPO_ROOT': str(snapshot)}
        process = subprocess.run([sys.executable, '-B', '-m', 'autotqft.realization.numerical_program', 'execute',
            '--task', str(self.root/'input'), '--plan', str(selected), '--output', str(self.root/'compute')],
            env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(process.returncode, 0, process.stderr)
        self.assertIn('dmrg_initialize_return', process.stdout)
        self.assertIn('dmrg_sweep', process.stdout)
        self.assertIn('Delta_E', process.stdout)
        persisted = [json.loads(line.removeprefix('numerical-progress '))
                     for line in process.stdout.splitlines() if line.startswith('numerical-progress ')
                     and 'mps_persist_' in line]
        self.assertEqual([event['phase'] for event in persisted], ['mps_persist_start', 'mps_persist_return'])
        output = reopen_numerical(self.root/'compute', doc, stage='computation')
        self.assertEqual(len(output['raw_arrays']), 1)
        self.assertEqual(persisted[-1]['byte_count'],
            (self.root/'compute/numerical/runs'/experiment_id['experiment_id']/'state.h5').stat().st_size)
        frame = mps.load_result(self.root/'compute/numerical/runs'/experiment_id['experiment_id']/'state.h5')
        self.assertTrue(np.isfinite(frame.energy))
        self.assertEqual(frame.diagnostics['initial_state'], 'retained_mps_copy')
        self.assertEqual(frame.diagnostics['orthogonality']['reference_count'], 1)
        self.assertLess(frame.diagnostics['orthogonality']['maximum_absolute_overlap'], 1e-7)
        self.assertAlmostEqual(frame.energy, eigh(dense(doc), eigvals_only=True)[1], places=8)
        self.assertIn('dmrg_orthogonality_return', process.stdout)
        event = numerical.progress_event({'phase': 'dmrg_sweep', 'E': -1.5, 'sweep': 2,
            'Delta_E': -0.01, 'native_sweep_stable': False, 'reason': 'NATIVE_PRIVATE_CONTEXT'})
        self.assertEqual(event['E'], -1.5)
        self.assertNotIn('reason', event)
        first = numerical.progress_event({'phase': 'dmrg_sweep', 'sweep': 1, 'Delta_E': None})
        self.assertIsNone(first['Delta_E'])
        self.assertNotIn('invalid_numeric_fields', first)

    @unittest.skipUnless(shutil.which('tmux'), 'optional minimal-C preparation control')
    def test_prepared_refinement_and_constraints_reopen_original_job_inputs(self):
        from autotqft.realization import numerical_program as numerical, numerical_jobs as jobs
        from autotqft.realization.numerical_execution import LocalExecution, numerical_sources
        session = self.worker.numerical_session
        first = self.call('create_experiment', method='dmrg', mps_options=OPTIONS)
        self.call('run', experiment_id=first['experiment_id'])
        excited = self.call('create_experiment', method='dmrg', mps_options=OPTIONS, orthogonal_experiment_ids=[first['experiment_id']])
        self.call('run', experiment_id=excited['experiment_id'])
        second = self.call('create_experiment', method='dmrg', mps_options=OPTIONS, initial_experiment_id=excited['experiment_id'],
                           orthogonal_experiment_ids=[first['experiment_id']])
        pool = LocalExecution.create(self.root/'pool', threads=4, memory_bytes=MEMORY)
        inputs = numerical.task_inputs(self.root/'input')
        config = {'pool': str(pool.root), 'session_id': 'explicit_preparation_control',
                  'input_bindings': {k: numerical.binding(v) for k, v in inputs.items()},
                  'allocation': {'threads': 4, 'memory_bytes': MEMORY, 'wall_seconds': None,
                                 'review_after_seconds': 30}, 'jobs': {}}
        receipt = self.root/'connection.json'
        receipt.write_bytes(numerical.encoded(config))
        jobs.connect(session, receipt, inputs)
        with patch.object(jobs.StudyJob, 'submit', return_value={'prepared_only': True}):
            self.assertTrue(self.call('submit', experiment_id=second['experiment_id'])['prepared_only'])
        identity = json.loads(receipt.read_bytes())['jobs'][second['experiment_id']]
        retained = pool.prepared(identity['job'])
        self.assertIn('initial-state.h5', retained['inputs'])
        self.assertEqual(numerical.binding(retained['inputs']['initial-state.h5']),
            {k: second['initial_state']['arrays'][k] for k in ('sha256', 'byte_count')})
        self.assertEqual(numerical.binding(retained['inputs']['orthogonal-state-0000.h5']),
            {k: second['orthogonal_states'][0]['arrays'][k] for k in ('sha256', 'byte_count')})
        reopened = jobs.StudyJob({'pool': str(pool.root), **identity}, inputs)
        self.assertEqual(reopened.experiment['request'], session.experiments[second['experiment_id']][1])
        source = Path(__file__).resolve().parents[3]
        changed = pool.prepare(source_root=source, source_paths=numerical_sources(source),
            inputs={**retained['inputs'], 'initial-state.h5': b'different retained state'},
            stages=jobs.EXPERIMENT_STAGES, threads=4, memory_bytes=MEMORY)
        with self.assertRaisesRegex(ValueError, 'retained MPS input'):
            jobs.StudyJob({'pool': str(pool.root), **{k: changed[k] for k in ('job', 'request')}}, inputs)
        # The result reader must account for all native inputs as well as the
        # preparation/compute boundaries. Original completed tensors are reused.
        from autotqft.realization.numerical_jobs_test import wait_for
        from autotqft.realization.study_handoff import reopen_numerical
        from autotqft.realization.numerical_execution import TERMINAL
        self.call('submit', experiment_id=second['experiment_id'])
        def terminal():
            view = self.call('inspect', experiment_id=second['experiment_id'])
            return view if view['last_observation']['state'] in TERMINAL and not view['reservation_held'] else None
        finished = wait_for(terminal)
        self.assertEqual(finished['last_observation']['state'], 'SUCCEEDED')
        self.call('collect', experiment_id=second['experiment_id'])
        self.call('analyze', observations='Original constrained refinement is collected.',
            limitations='Variational comparison only.', next_questions='Assess measurement convergence.')
        self.worker.checkpoint()
        with patch.object(mps, 'solve', side_effect=AssertionError('No solve while reopening')):
            reopened = reopen_numerical(self.worker.run_root, session.document)
        self.assertEqual(len(reopened['runs']), 3)
        changed = pool.prepare(source_root=source, source_paths=numerical_sources(source),
            inputs={**retained['inputs'], 'orthogonal-state-0000.h5': b'different constraint'},
            stages=jobs.EXPERIMENT_STAGES, threads=4, memory_bytes=MEMORY)
        with self.assertRaisesRegex(ValueError, 'retained MPS input'):
            jobs.StudyJob({'pool': str(pool.root), **{k: changed[k] for k in ('job', 'request')}}, inputs)

    def test_constrained_history_reopens_and_rejects_changed_scientific_scope(self):
        from autotqft.dshworker import Worker, WorkerRefused
        from autotqft.realization import numerical_program as numerical
        from autotqft.realization.study_handoff import reopen_numerical, blind_history
        session = self.worker.numerical_session
        first = self.call('create_experiment', method='dmrg', mps_options=OPTIONS)
        self.call('run', experiment_id=first['experiment_id'])
        with self.assertRaises(WorkerRefused):
            self.call('create_experiment', method='dense', orthogonal_experiment_ids=[first['experiment_id']])
        with self.assertRaises(WorkerRefused):
            self.call('create_experiment', method='dmrg', mps_options=OPTIONS, initial_experiment_id=first['experiment_id'],
                      orthogonal_experiment_ids=[first['experiment_id']])
        second = self.call('create_experiment', method='dmrg', mps_options=OPTIONS, orthogonal_experiment_ids=[first['experiment_id']])
        record = self.call('run', experiment_id=second['experiment_id'])
        def read(ref):
            return None if ref['resource'].endswith('.h5') else json.loads(session.resources[ref['resource']])
        request = session.experiments[second['experiment_id']][1]
        record = session.runs[second['experiment_id']]
        numerical.read_result(record, read, session.document, request)
        changed = {k: v for k, v in request.items() if k != 'orthogonal_states'}
        with self.assertRaisesRegex(ValueError, 'variational scope'):
            numerical.read_result(record, read, session.document, changed)
        self.call('analyze', observations='Two variational states are independently retained.',
            limitations='Constraints do not certify eigenvalue indices.', next_questions='Compare selected finite spans.')
        self.worker.checkpoint()
        reopened = reopen_numerical(self.worker.run_root, session.document)
        history = blind_history(reopened, session.document)
        numerical.prepare_task(self.source, self.root/'constraint-history', self.policy,
            history=history, history_run=self.worker.run_root)
        continued = Worker(self.root/'constraint-continued', 'numerical-study', numerical_task=self.root/'constraint-history')
        refs = ['history/s0001/'+p['experiment_id'] for p in (first, second)]
        new = continued.dispatch('numerical-study.create_experiment', {'method': 'dmrg', 'mps_options': OPTIONS,
            'orthogonal_experiment_ids': refs})
        result = continued.dispatch('numerical-study.run', {'experiment_id': new['experiment_id']})
        summary = json.loads(continued.numerical_session.resources[result['summary']['resource']])
        self.assertAlmostEqual(summary['energy'], eigh(dense(session.document), eigvals_only=True)[2], places=8)
        self.assertEqual([r['experiment_id'] for r in new['orthogonal_states']], refs)
        self.assertEqual(summary['diagnostics']['orthogonality']['reference_count'], 2)
        planned = continued.dispatch('numerical-study.create_experiment', {'method': 'dmrg', 'mps_options': OPTIONS,
            'orthogonal_experiment_ids': refs, 'memory_bytes': 1})
        self.assertEqual(planned['availability'], 'ready')
        self.assertEqual([r['experiment_id'] for r in planned['orthogonal_states']], refs)


if __name__ == '__main__':
    unittest.main()
