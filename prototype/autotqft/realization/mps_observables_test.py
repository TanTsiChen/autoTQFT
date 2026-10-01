"""Small full-ED and adversarial controls of finite MPS topological routes."""

import importlib.util
import itertools
import json
import math
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import numpy as np
from scipy import linalg

from autotqft.lattice.model import interpret
from autotqft.realization import mps, mps_observables as measured, observables as obs, topological_observables as topo
from autotqft.realization.mps_test import document, dense, ket, FAMILIES, MEMORY
from autotqft.realization.matrix_free import ReferenceUnavailable


def from_columns(doc, columns):
    """Small-reference conversion only; production never reads a full ket."""
    from tenpy.linalg import np_conserved as npc
    from tenpy.networks.site import Site
    from tenpy.networks.mps import MPS

    model = interpret(doc)
    dimensions = [model.spaces[s].dimension for s in model.assignment]
    sites = [Site(npc.LegCharge.from_trivial(d), sort_charge=False) for d in dimensions]
    results = []
    for column in columns.T:
        tensor = npc.Array.from_ndarray(column.reshape(dimensions), [s.leg for s in sites],
                                       labels=[f'p{i}' for i in range(len(sites))], cutoff=0.)
        state = MPS.from_full(sites, tensor, cutoff=0.)
        results.append(mps.MPSResult(model, state, 0., {'sector': None}))
    return results


def ed_frame(doc, columns):
    return SimpleNamespace(model=interpret(doc), states=columns, energies=np.zeros(columns.shape[1], np.float64),
                           quality={'tolerance': 1e-10})


def values(record):
    """Decode scalar/vector records; the public matrix reader requires 2D."""
    return np.asarray(record['real'], np.float64)+1j*np.asarray(record['imaginary'], np.float64)


@unittest.skipUnless(importlib.util.find_spec('tenpy'), 'optional requirements-mps.txt')
class MPSObservableControls(unittest.TestCase):
    def test_selected_nonorthogonal_complex_rays_keep_products_entropy_and_tee(self):
        # Same physical span in nonorthogonal candidate coordinates, and
        # nonorthogonal selected rays. Independent dense contractions decide
        # the answer; neither coordinate system is silently repaired.
        for kind in ('spin_half', 'spinless_fermion'):
            doc = document(kind, shape=[2, 2])
            columns = np.zeros((16, 2), np.complex128)
            columns[0, 0] = 1.
            columns[0, 1], columns[15, 1] = 1/math.sqrt(2), 1j/math.sqrt(2)
            c = np.array([[1., .2j], [0., 1.]], np.complex128)
            rays = columns @ c
            c /= np.linalg.norm(rays, axis=0)
            rays = columns @ c
            results = from_columns(doc, columns)
            space = results[0].model.spaces[results[0].model.assignment[0]]
            op = 'z' if kind == 'spin_half' else 'n'
            self.assertIn(op, space.definitions)
            products = [{'operators': [{'factor_index': 0, 'operator': op},
                                       {'factor_index': 2, 'operator': op}], 'connected_split': 1}]
            answer = measured.product_diagnostics(results, coefficients=c, products=products, memory_bytes=MEMORY)
            source = ed_frame(doc, np.eye(16, dtype=np.complex128))
            selected, _ = obs.selected_states(source, 16, rays, orthonormal=False)
            expected = obs.product_diagnostics(selected, [2], products=products, memory_bytes=MEMORY)
            row, = answer['products']
            wanted, = expected['products'][0]['prefixes']
            np.testing.assert_allclose(obs.matrix_from_record(row['candidate_matrix']),
                                       obs.matrix_from_record(wanted['projected_matrix']), atol=2e-12)
            np.testing.assert_allclose(values(row['connected_per_candidate']), values(wanted['connected_per_column']), atol=2e-12)
            np.testing.assert_allclose(values(row['mean_over_span']), values(wanted['mean_over_subspace']), atol=2e-12)
            entropy = measured.selected_entanglement(results, c, regions=[[2, 0]], memory_bytes=MEMORY)
            reference = obs.ordinary_entanglement(selected, [2], regions=[[0, 2]], memory_bytes=MEMORY)
            for actual, exact in zip(entropy['regions'][0]['states'], reference['regions'][0]['states']):
                self.assertAlmostEqual(actual['entropy_nats'], exact['entropy_nats'], places=12)
            finite = measured.selected_entanglement(results, c, regions=[[0], [1], [2]],
                construction='kitaev_preskill', memory_bytes=MEMORY)
            target = topo.tee(selected, 2, regions=[[0], [1], [2]], construction='kitaev_preskill', memory_bytes=MEMORY)
            for actual, exact in zip(finite['states'], target['states']):
                self.assertAlmostEqual(actual['gamma_estimate_nats'], exact['gamma_estimate_nats'], places=12)
            np.testing.assert_allclose(obs.matrix_from_record(entropy['state_selection']['selected_gram_matrix']),
                                       rays.conj().T @ rays, atol=2e-12)

    def test_unordered_region_sets_preserve_graded_entropy_and_tee(self):
        from autotqft.realization import mps_observables as native
        rng = np.random.default_rng(593)
        for kind in ('spin_half', 'spinless_fermion'):
            doc = document(kind, shape=[3, 2])
            column = rng.normal(size=(64, 1)) + 1j*rng.normal(size=(64, 1))
            # Resolve even total parity for the fermionic physical entropy.
            column[[i for i in range(64) if i.bit_count() % 2], :] = 0
            column /= np.linalg.norm(column)
            result, = from_columns(doc, column)
            a = native.entanglement(result, regions=[[4, 0, 2]], memory_bytes=MEMORY)
            b = native.entanglement(result, regions=[[0, 2, 4]], memory_bytes=MEMORY)
            self.assertEqual(a, b)
            first = native.tee(result, regions=[[2, 0], [1], [3]], construction='kitaev_preskill', memory_bytes=MEMORY)
            second = native.tee(result, regions=[[0, 2], [1], [3]], construction='kitaev_preskill', memory_bytes=MEMORY)
            self.assertEqual(first, second)
            expected = topo.tee(ed_frame(doc, column), 1, regions=[[2, 0], [1], [3]],
                                construction='kitaev_preskill', memory_bytes=MEMORY)
            self.assertAlmostEqual(first['states'][0]['gamma_estimate_nats'],
                                   expected['states'][0]['gamma_estimate_nats'], places=12)

    def test_native_chain_inversion_matches_complete_physical_actions(self):
        from tenpy.networks.mps import MPS
        rng = np.random.default_rng(91827)
        for family in FAMILIES:
            doc = document(family, n=4)
            model = interpret(doc)
            columns = rng.normal(size=(model.dimension, 2))+1j*rng.normal(size=(model.dimension, 2))
            columns /= np.linalg.norm(columns, axis=0)
            results = from_columns(doc, columns)
            d = model.spaces[model.assignment[0]].dimension
            gate = np.diag(np.exp(.37j*np.arange(d)))
            action = [{'factor_indices': [0], 'matrix': gate}, {'factor_permutation': [3, 2, 1, 0]}]
            exact = obs.unitary_action(model, columns, action, memory_bytes=MEMORY)
            ungraded = not any(-1 in model.spaces[s].parities for s in model.assignment)
            native, calls = MPS.spatial_inversion, []
            def invert(state):
                calls.append(list(state.chi))
                return native(state)
            for cap in (None, max(results[0].state.chi)):
                calls.clear()
                with self.subTest(family=family, cap=cap), patch.object(MPS, 'spatial_inversion', invert):
                    measured_action = measured.mapping_class(results, operations=action,
                        permutation_max_bond=cap, memory_bytes=MEMORY)
                    np.testing.assert_allclose(obs.matrix_from_record(measured_action['matrix']),
                                               columns.conj().T @ exact, atol=2e-12)
                    self.assertEqual(len(calls), 2 if ungraded else 0)
                    for result, expected in zip(results, exact.T):
                        state, diagnostic = measured._physical_action(result, action, None, cap)
                        np.testing.assert_allclose(state.norm*ket(state), expected, atol=2e-12)
                        if ungraded:
                            self.assertEqual(list(state.chi), list(result.state.chi)[::-1])
                            self.assertEqual(diagnostic['steps'][-1]['adjacent_swaps'], 0)
                            self.assertEqual(diagnostic['steps'][-1]['discarded_weight_sum'], 0.)
                    np.testing.assert_allclose(np.column_stack([ket(r.state) for r in results]), columns, atol=2e-12)

    def test_native_inversion_preserves_charge_norm_and_binding_cap_semantics(self):
        from tenpy.networks.mps import MPS
        from autotqft.realization.mps_test import OPTIONS
        from autotqft.realization.numerical_program import progress_event
        doc = document('hardcore_boson', complex_action=True, n=6)
        charges = [{'kind': 'sum', 'local_values': [[0, 1]]*6}]
        result = mps.solve(doc, options=OPTIONS, sector={'charges': charges, 'label': [2]}, memory_bytes=MEMORY)
        column = ket(result.state)
        order = list(reversed(range(6)))
        action = [{'factor_permutation': order}, {'factor_permutation': order}]
        events = []
        restored, diagnostic = measured._physical_action(result, action, events.append)
        np.testing.assert_allclose(restored.norm*ket(restored), column, atol=2e-12)
        self.assertTrue(all(step['adjacent_swaps'] == 0 for step in diagnostic['steps']))
        self.assertTrue(all(progress_event(event) is not None for event in events))
        result.state.norm = .5
        changed, _ = measured._physical_action(result, action[:1], None)
        self.assertAlmostEqual(changed.overlap(changed).real, 1., places=12)
        self.assertEqual(result.state.norm, .5)
        self.assertGreater(max(result.state.chi), 1)
        with patch.object(MPS, 'spatial_inversion', side_effect=AssertionError('A binding cap needs native swaps.')):
            coarse = measured.mapping_class([result], order=order, memory_bytes=MEMORY, permutation_max_bond=1)
        self.assertEqual(coarse['status'], 'approximate_physical_projection')
        self.assertGreater(coarse['action_approximation']['discarded_weight_sums'][0], 0.)

    def test_native_inversion_forecast_does_not_invent_exponential_intermediate_bonds(self):
        n = 72
        model = interpret(document('hardcore_boson', n=n))
        bonds = [min(256, 2**i, 2**(n-i)) for i in range(1, n)]
        action = [{'factor_permutation': list(reversed(range(n)))}]
        resident = 2*16*sum(a*2*b for a, b in zip([1]+bonds, bonds+[1]))
        exact = measured.action_estimate_layouts(model, [bonds, bonds], resident, action)
        capped = measured.action_estimate_layouts(model, [bonds, bonds], resident, action, permutation_max_bond=256)
        identity = measured.action_estimate_layouts(model, [bonds, bonds], resident,
                                                  [{'factor_permutation': list(range(n))}])
        self.assertEqual(exact['estimated_peak_bytes'], capped['estimated_peak_bytes'])
        # Native reversal edits the image in place; the generic identity route
        # makes another canonical copy. Both preserve the tensor ranks, but
        # their simultaneously resident workspaces need not be identical.
        self.assertLessEqual(exact['estimated_peak_bytes'], identity['estimated_peak_bytes'])
        self.assertEqual(exact['prepared_state_bytes_upper'], identity['prepared_state_bytes_upper'])
        self.assertLess(exact['estimated_peak_bytes'], 32_000_000_000)
        self.assertEqual(exact['prepared_state_bytes_upper'], resident)
        self.assertGreater(exact['workspace_bytes_upper'], 0)
        self.assertGreater(exact['estimated_peak_bytes'], 3*resident)
        self.assertEqual(exact['retained_state_bytes'], resident)

    def test_regional_workspace_is_local_and_regions_run_sequentially(self):
        plans = []
        for n in (24, 72):
            bonds = [min(64, 2**i, 2**(n-i)) for i in range(1, n)]
            identity = list(range(n))
            layout = measured._swap_layout([2]*n, bonds, identity)
            plans.append(layout)
            resident = layout['tensor_bytes']
            one = measured.estimate_layouts([2]*n, [bonds], resident, orders=[identity])
            repeated = measured.estimate_layouts([2]*n, [bonds], resident, orders=[identity]*7)
            self.assertEqual(one, repeated)
        self.assertEqual(plans[0]['canonical_workspace_bytes'], plans[1]['canonical_workspace_bytes'])
        self.assertGreater(plans[1]['tensor_bytes'], 3*plans[0]['tensor_bytes'])

    def test_charge_prefix_planning_work_does_not_repeat_for_each_cut(self):
        for n in (16, 128):
            total = n//2
            blocks = [{(q,): 1 for q in range(max(0, total-(n-i)), min(i, total)+1)}
                      for i in range(n+1)]
            layout = {'mod': (1,), 'bonds': blocks, 'physical': [{(0,): 1, (1,): 1}]*n}
            bonds = [[len(row) for row in blocks[1:-1]]]
            identity = list(range(n))
            with patch.object(mps, '_charge_outer_bound', wraps=mps._charge_outer_bound) as counter:
                one = measured.estimate_layouts([2]*n, bonds, 100000, orders=[identity],
                                               charge_layouts=[layout])
                one_count = counter.call_count
                counter.reset_mock()
                all_cuts = measured.estimate_layouts([2]*n, bonds, 100000, orders=[identity]*(n-1),
                                                    charge_layouts=[layout])
                self.assertLessEqual(counter.call_count, one_count)
            self.assertEqual(one, all_cuts)
        with self.assertRaises(ValueError):
            measured.estimate_layouts([2]*3, [[2, 2]], 1000, orders=[[0, True, 2]])

    def test_native_decompositions_fit_planned_local_workspace(self):
        from tenpy.linalg import np_conserved as npc
        rng = np.random.default_rng(719)
        columns = rng.normal(size=(256, 2))+1j*rng.normal(size=(256, 2))
        columns = np.linalg.qr(columns)[0]
        results = from_columns(document('spin_half', n=8), columns)
        order = [0, 3, 5, 7, 1, 2, 4, 6]
        plan = measured._swap_plan(results[0].state, order)
        workspace = max(plan['canonical_workspace_bytes'], plan['svd_workspace_bytes'])
        seen = []
        def traced(fn):
            def call(matrix, *args, **kwargs):
                output = fn(matrix, *args, **kwargs)
                # Actual native input and all returned factors, including
                # physical charge-block arrays; no dense physical-ket estimate.
                size = int(matrix.size)*matrix.dtype.itemsize
                size += sum(int(x.size)*x.dtype.itemsize for x in output if hasattr(x, 'size'))
                seen.append(size)
                self.assertLessEqual(size, workspace)
                return output
            return call
        with patch.object(npc, 'svd', traced(npc.svd)), patch.object(npc, 'qr', traced(npc.qr)):
            state, _ = measured._prepare(results[0], order)
        self.assertTrue(seen)
        expected = obs.unitary_action(results[0].model, columns[:, :1],
                                     [{'factor_permutation': order}], memory_bytes=MEMORY)
        np.testing.assert_allclose(ket(state), expected[:, 0], atol=3e-12)
        self.assertLessEqual(sum(int(b.size)*b.dtype.itemsize for b in state._B), plan['tensor_bytes'])

    def test_nonorthogonal_candidate_correlations_preserve_inherited_roundoff(self):
        from copy import deepcopy
        from autotqft.realization.mps_test import MPSControls
        rng = np.random.default_rng(0)
        rotation = np.ones((1, 1), np.complex128)
        for _ in range(4):
            rotation = np.kron(rotation, np.linalg.qr(rng.normal(size=(2, 2))+1j*rng.normal(size=(2, 2)))[0])
        columns = rotation[:, [0, 15]] @ np.array([[1., 1.], [0., .03]])
        columns /= np.linalg.norm(columns, axis=0)
        doc = document('spin_half')
        trials = [MPSControls().variance_state(doc, v) for v in columns.T]
        operators = [{'factor_index': i, 'operator': 'z'} for i in range(4)]
        products = obs.correlation_products(operators)
        data = measured.product_diagnostics(trials, products=products, memory_bytes=MEMORY)
        native = {'status': 'computed', 'method': 'finite_mps', 'request': {'kind': 'products'}, 'result': data}
        options = dict(operators=operators, state={'q': 2}, momenta=[[0.], [.25]])
        result = obs.correlation_analysis(trials[0].model, native, **options)
        self.assertEqual(result['status'], 'computed')
        self.assertGreater(result['candidate_coordinate_roundoff'], 1e-12)
        frame = ed_frame(doc, np.linalg.qr(columns)[0])
        exact = {'status': 'computed', 'request': {'kind': 'products'},
                 'result': obs.product_diagnostics(frame, [2], products=products, memory_bytes=MEMORY)}
        reference = obs.correlation_analysis(frame.model, exact, **options)
        for row, control in zip(result['structure_factors'], reference['structure_factors']):
            for key in ('raw', 'connected'):
                self.assertLess(abs(row[key]-control[key]), result['arithmetic_allowance'])
        pure = obs.correlation_analysis(trials[0].model, native, **{**options, 'state': {'state_index': 1}})
        self.assertEqual(pure['candidate_coordinate_roundoff'], 0.)
        broken = deepcopy(native)
        broken['result']['products'][0]['mean_over_span']['imaginary'] += 1e-4
        self.assertEqual(obs.correlation_analysis(trials[0].model, broken, **options)['reason'],
                         'inconsistent_even_hermitian_moments')

    def test_sparse_charge_labels_do_not_make_a_product_measurement_enumerate(self):
        from tenpy.linalg import np_conserved as npc
        from tenpy.networks.mps import MPS
        from tenpy.networks.site import Site

        doc = document('spin_half', n=32)
        doc['terms'], doc['domains'] = [], {}
        model = interpret(doc)
        local = [[0, 2**i] for i in range(32)]
        sector = {'charges': [{'kind': 'sum', 'local_values': local}], 'label': [0]}
        info = npc.ChargeInfo([1])
        sites = [Site(npc.LegCharge.from_qflat(info, [[a], [b]]), sort_charge=False) for a, b in local]
        state = MPS.from_product_state(sites, [0]*32, bc='finite', dtype=np.complex128)
        result = mps.MPSResult(model, state, 0., {'sector': sector})
        order = [1, 0]+list(range(2, 32))
        # Guard the exact counter instead of attempting an exponential failure.
        with patch.object(measured.conserved_sectors, 'schmidt_dimensions',
                          side_effect=AssertionError('Optional estimates must not enumerate this charge domain.')):
            estimate = measured.estimate([result], orders=[order])
            actual = measured.entanglement(result, regions=[[1]], memory_bytes=1)
        self.assertLess(estimate['estimated_peak_bytes'], 2**30)
        self.assertEqual(actual['regions'][0]['status'], 'computed')
        self.assertAlmostEqual(actual['regions'][0]['entropy_nats'], 0., places=13)
        self.assertEqual(list(state.chi), [1]*31)

    def test_sector_rearrangement_bounds_cover_native_tensors_and_preserve_the_state(self):
        from tenpy.linalg import np_conserved as npc
        from tenpy.networks.mps import MPS
        from tenpy.networks.site import Site

        rng = np.random.default_rng(431)
        for family in FAMILIES:
            doc = document(family, n=6)
            model = interpret(doc)
            dims = [model.spaces[name].dimension for name in model.assignment]
            local = list(range(dims[0]))
            charges = [{'kind': 'sum', 'local_values': [local]*6}]
            label = [2]
            if family == 'spinful_fermion':
                charges = [{'kind': 'sum', 'local_values': [row]*6}
                           for row in ([0, 1, 0, 1], [0, 0, 1, 1])]
                label = [1, 1]
            elif family == 'spinless_fermion':
                charges += [{'kind': 'product', 'local_values': [[1, -1]]*6}]
                label += [1]
            elif family == 'spin_one':
                # Negative, nonuniform local charge tables exercise physical
                # region identities rather than just a cut's site count.
                charges[0]['local_values'] = [[i-1 for i in local] if a % 2 else local for a in range(6)]
            sector = {'charges': charges, 'label': label}
            info = npc.ChargeInfo([1 if c['kind'] == 'sum' else 2 for c in charges])
            sites = []
            for axis, d in enumerate(dims):
                values = [[c['local_values'][axis][i] if c['kind'] == 'sum'
                           else (1-c['local_values'][axis][i])//2 for c in charges] for i in range(d)]
                sites.append(Site(npc.LegCharge.from_qflat(info, values), sort_charge=False))
            column = rng.normal(size=model.dimension)+1j*rng.normal(size=model.dimension)
            for index, digits in enumerate(itertools.product(*[range(d) for d in dims])):
                found = [sum(c['local_values'][i][v] for i, v in enumerate(digits)) if c['kind'] == 'sum'
                         else math.prod(c['local_values'][i][v] for i, v in enumerate(digits)) for c in charges]
                if found != label:
                    column[index] = 0
            column /= linalg.norm(column)
            total = [v if c['kind'] == 'sum' else (1-v)//2 for v, c in zip(label, charges)]
            tensor = npc.Array.from_ndarray(column.reshape(dims), [s.leg for s in sites],
                labels=[f'p{i}' for i in range(6)], qtotal=total, cutoff=0.)
            state = MPS.from_full(sites, tensor, cutoff=0.)
            result = mps.MPSResult(model, state, 0., {'sector': sector})
            order = [4, 2, 0, 5, 3, 1]
            planned = measured._swap_layout(dims, list(map(int, state.chi)), order,
                                           measured._sector_cuts(dims, sector))
            native_swap = MPS.swap_sites
            storage = []
            def observed(candidate, *args, **kwargs):
                value = native_swap(candidate, *args, **kwargs)
                storage.append(sum(np.prod(candidate.get_B(i).shape)*16 for i in range(6)))
                return value
            with self.subTest(family=family), patch.object(MPS, 'swap_sites', observed):
                changed, movement = measured._prepare(result, order)
                self.assertLessEqual(max(storage), planned['tensor_bytes'])
                self.assertTrue(all(a <= b for a, b in zip(changed.chi, planned['bond_bounds'][1:-1])))
                expected = obs.unitary_action(model, column[:, None], [{'factor_permutation': order}], memory_bytes=MEMORY)
                np.testing.assert_allclose(ket(changed), expected[:, 0], atol=3e-13)
                np.testing.assert_allclose(ket(state), column, atol=3e-14)
                self.assertEqual(movement['discarded_weight_sum'], 0.)

    def test_fixed_charge_rotation_estimate_uses_sector_without_changing_unrestricted_scope(self):
        model = interpret(document('hardcore_boson', n=32))
        sector = {'charges': [{'kind': 'sum', 'local_values': [[0, 1]]*32}], 'label': [4]}
        bonds = [[min(16, 2**i, 2**(32-i)) for i in range(1, 32)]]
        order = [25, 0, 1, 8, 9, 16, 17, 24, 31, 6, 7, 14, 15, 22, 23, 30,
                 29, 4, 5, 12, 13, 20, 21, 28, 27, 2, 3, 10, 11, 18, 19, 26]
        operations = [{'factor_permutation': order}]
        unrestricted = measured.action_estimate_layouts(model, bonds, 0, operations)
        selected = measured.action_estimate_layouts(model, bonds, 0, operations, sector=sector)
        self.assertGreater(unrestricted['estimated_peak_bytes'], 10**12)
        self.assertLess(selected['estimated_peak_bytes'], 2*10**9)
        self.assertGreater(selected['workspace_bytes_upper'], 128*2**20)
        region = measured.estimate_layouts([2]*32, bonds*4, 0, orders=[order],
                                           superpositions=True, sector=sector)
        self.assertLess(region['estimated_peak_bytes'], 32*10**9)
        self.assertEqual(sector['label'], [4])

    def test_charge_superpositions_remain_pure_without_a_parity_obstruction(self):
        # Distinct N/Sz labels are not statistical mixing or, by themselves,
        # the fermionic parity obstruction. The two fermion components below
        # have different particle numbers but the same physical total parity.
        expected = -.64*math.log(.64)-.36*math.log(.36)
        for family in ('spin_half', 'hardcore_boson', 'spinless_fermion', 'spinful_fermion'):
            with self.subTest(family=family):
                doc = document(family)
                doc['terms'], doc['domains'] = [], {}
                model = interpret(doc)
                dimensions = [model.spaces[s].dimension for s in model.assignment]
                frame = np.zeros((model.dimension, 2), np.complex128)
                excited = np.ravel_multi_index((1, 1, 0, 0), dimensions)
                frame[0, 0], frame[excited, 1] = 1., 1.
                coefficients = np.array([[.8], [.6j]], np.complex128)
                selected, selection = obs.selected_states(ed_frame(doc, frame), 2, coefficients)
                self.assertEqual(selection['state_kind'], 'explicit_coherent_combinations')
                self.assertAlmostEqual(np.linalg.norm(selected.states[:, 0]), 1.)
                native, = from_columns(doc, selected.states)
                native_result = measured.entanglement(native, regions=[[0], [0, 1]], memory_bytes=MEMORY)
                exact_result = obs.ordinary_entanglement(selected, [1], regions=[[0], [0, 1]])
                compressed = SimpleNamespace(**vars(selected))
                compressed.physical_indices = np.array([0, excited], np.int64)
                compressed.states = selected.states[compressed.physical_indices]
                sparse_result = obs.ordinary_entanglement(compressed, [1],
                    regions=[[0], [0, 1]], memory_bytes=MEMORY)
                self.assertNotEqual(native_result['parity']['status'], 'mixed')
                for row, exact, sparse, value in zip(native_result['regions'], exact_result['regions'],
                                                   sparse_result['regions'], (expected, 0.)):
                    self.assertEqual(row['status'], 'computed')
                    self.assertEqual(exact['states'][0]['status'], 'computed')
                    self.assertEqual(sparse['states'][0]['status'], 'computed')
                    self.assertAlmostEqual(row['entropy_nats'], value, places=12)
                    self.assertAlmostEqual(exact['states'][0]['entropy_nats'], value, places=12)
                    self.assertAlmostEqual(sparse['states'][0]['entropy_nats'], value, places=12)
                # Tracing only the empty exterior leaves a pure state. An
                # implicit dephasing/sector average would instead give S=h(.64).
                self.assertGreater(expected, .65)

    def test_parity_amplitudes_and_physical_entropy_match_ed_near_pure_sectors(self):
        from tenpy.networks.mps import MPS
        rng = np.random.default_rng(21913)
        tolerance = 1e-8
        native_theta = MPS.get_theta
        def bounded(state, i, n=2, **kwargs):
            self.assertLessEqual(n, 2, 'No full physical ket')
            return native_theta(state, i, n=n, **kwargs)
        for family in ('spinless_fermion', 'spinful_fermion'):
            doc = document(family)
            model = interpret(doc)
            signs = np.ones(1)
            for name in model.assignment:
                signs = np.kron(signs, model.spaces[name].parities)
            sector_columns = []
            for sign in (1, -1):
                column = rng.normal(size=model.dimension)+1j*rng.normal(size=model.dimension)
                column[signs != sign] = 0
                sector_columns.append(column/linalg.norm(column))
            for majority in (0, 1):
                for amplitude in (0., 2e-12, 5e-9, 2e-8, 5e-5, 1/math.sqrt(2)):
                    with self.subTest(family=family, majority=majority, amplitude=amplitude):
                        column = (math.sqrt(1-amplitude**2)*sector_columns[majority] +
                                  amplitude*sector_columns[1-majority])
                        result, = from_columns(doc, column[:, None])
                        original = [result.state.get_B(i).to_ndarray().copy() for i in range(result.state.L)]
                        frame = ed_frame(doc, column[:, None])
                        frame.quality['tolerance'] = tolerance
                        regions = [[0], [0, 2], [1, 3], [1, 2, 3]]
                        expected = obs.ordinary_entanglement(frame, [1], regions=regions)
                        with patch.object(MPS, 'get_theta', bounded):
                            actual = measured.entanglement(result, regions=regions,
                                memory_bytes=MEMORY, tolerance=tolerance)
                        parity = actual['parity']
                        self.assertEqual(parity['status'], 'resolved' if amplitude <= tolerance else 'mixed')
                        self.assertAlmostEqual(parity['minority_amplitude'], amplitude, delta=3e-15)
                        for found, reference in zip(actual['regions'], expected['regions']):
                            reference = reference['states'][0]
                            self.assertEqual(found['status'], reference['status'])
                            if amplitude > tolerance:
                                self.assertIsNone(found['entropy_nats'])
                                self.assertIsNone(found['schmidt_probabilities'])
                                found, reference = found['schmidt_diagnostic'], reference['schmidt_diagnostic']
                            self.assertAlmostEqual(found['entropy_nats'], reference['entropy_nats'], places=12)
                        for i, tensor in enumerate(original):
                            np.testing.assert_array_equal(result.state.get_B(i).to_ndarray(), tensor)

    def test_small_minority_parity_blocks_tee_and_mes_without_changing_the_state(self):
        columns = np.zeros((16, 2), np.complex128)
        columns[[0, 3], [0, 1]] = math.sqrt(1-(5e-5)**2)
        columns[[7, 14], [0, 1]] = 5e-5j
        results = from_columns(document('spinless_fermion'), columns)
        answer = measured.tee(results[0], regions=[[0], [1], [2]],
            construction='kitaev_preskill', memory_bytes=MEMORY, tolerance=1e-8)
        self.assertEqual(answer['states'][0]['status'], 'parity_unresolved')
        self.assertIsNone(answer['states'][0]['gamma_estimate_nats'])
        with self.assertRaisesRegex(ReferenceUnavailable, 'resolved common physical total parity'):
            measured.PurityFunctional(results, [0, 1], memory_bytes=MEMORY, state_tolerance=1e-8)

    def test_mes_checks_parity_after_normalizing_nearly_parallel_candidates(self):
        doc = document('spinless_fermion')
        minority, separation = 5e-9, .01
        columns = np.zeros((16, 2), np.complex128)
        columns[0, 0] = 1
        columns[0, 1] = math.sqrt(1-separation**2-minority**2)
        columns[3, 1], columns[1, 1] = separation, minority
        results = from_columns(doc, columns)
        self.assertTrue(all(measured.parity(r)['status'] == 'resolved' for r in results))
        frame = np.linalg.qr(columns)[0]
        self.assertGreater(np.linalg.norm(frame[1]), 40*1e-8)
        with self.assertRaisesRegex(ReferenceUnavailable, 'after candidate orthonormalization'):
            measured.PurityFunctional(results, [0, 1], memory_bytes=MEMORY)

        # Here the same conservative triangle bound is inconclusive, but the
        # common small admixture cancels in the difference. Check actual states.
        columns[:, 0] = 0
        columns[0, 0], columns[1, 0] = math.sqrt(1-minority**2), minority
        columns[:, 1] = math.sqrt(1-separation**2)*columns[:, 0]
        columns[3, 1] += separation
        results = from_columns(doc, columns)
        with patch.object(measured, '_combination', wraps=measured._combination) as combine:
            objective = measured.PurityFunctional(results, [0, 1], memory_bytes=MEMORY)
        self.assertGreater(combine.call_count, 0)
        original_frame = columns @ objective.coefficients
        self.assertLess(np.linalg.norm(original_frame[1]), 1e-8)
        vector = np.array([1., 1j], np.complex128)/math.sqrt(2)
        state = original_frame @ vector
        weights = np.linalg.svd(state.reshape(4, 4), compute_uv=False)**2
        self.assertAlmostEqual(objective.direct(vector), float(weights @ weights), places=9)

    def test_mes_parity_check_follows_permuted_heterogeneous_factors(self):
        from autotqft.lattice.operators import standard_local_space
        doc = document('spinless_fermion', n=2)
        doc['local_spaces']['B'] = standard_local_space('hardcore_boson')
        doc['lattice']['basis'].append({'id': 'b', 'position': [0]})
        doc['assignment']['b'] = 'B'
        doc['reference_order']['basis'].append('b')
        columns = np.zeros((16, 2), np.complex128)
        columns[0, 0], columns[2, 0] = math.sqrt(1-(5e-9)**2), 5e-9
        columns[:, 1] = math.sqrt(1-.01**2)*columns[:, 0]
        columns[1, 1] += .01  # A boson changes, so total parity stays even.
        results = from_columns(doc, columns)
        objective = measured.PurityFunctional(results, [1, 3], memory_bytes=MEMORY)
        vector = np.array([1., 1j], np.complex128)/math.sqrt(2)
        state = columns @ objective.coefficients @ vector
        matrix = state.reshape(2, 2, 2, 2).transpose(1, 3, 0, 2).reshape(4, 4)
        weights = np.linalg.svd(matrix, compute_uv=False)**2
        self.assertAlmostEqual(objective.direct(vector), float(weights @ weights), places=9)

        columns[:, 0] = 0
        columns[0, 0] = 1
        results = from_columns(doc, columns)
        with self.assertRaisesRegex(ReferenceUnavailable, 'after candidate orthonormalization'):
            measured.PurityFunctional(results, [1, 3], memory_bytes=MEMORY)

    def test_connected_words_reuse_fixed_candidate_norms_and_ordered_actions(self):
        from tenpy.networks.mps import MPS
        doc = document('spinless_fermion', n=8)
        rng = np.random.default_rng(5281)
        columns = np.linalg.qr(rng.normal(size=(256, 2))+1j*rng.normal(size=(256, 2)))[0]
        results = from_columns(doc, columns)
        results[1].state.norm = 2.5
        operators = [{'factor_index': i, 'operator': 'n'} for i in range(8)]
        products = [{'operators': [a, b], 'connected_split': 1}
                    for i, a in enumerate(operators) for b in operators[i:]]
        products += [{'operators': [{'factor_index': 0, 'operator': a},
                                   {'factor_index': 0, 'operator': b}], 'connected_split': 1}
                     for a, b in (('a', 'ad'), ('ad', 'a'))]
        with patch.object(mps, 'operator_matrix', wraps=mps.operator_matrix) as action, \
             patch.object(MPS, 'overlap', autospec=True, side_effect=MPS.overlap) as overlap:
            answer = measured.product_diagnostics(results, products=products, memory_bytes=MEMORY)
        self.assertEqual(action.call_count, 48)  # 44 density words plus two ordered words and two factors.
        self.assertEqual(overlap.call_count, 4)  # One Gram matrix for the unchanged two-candidate frame.
        with patch.object(obs, 'product_cache_capacity', return_value=0):
            uncached = measured.product_diagnostics(results, products=products,
                memory_bytes=answer['resource_estimate']['estimated_peak_bytes'])
        self.assertEqual(answer, uncached)
        reference = obs.product_diagnostics(ed_frame(doc, columns), [2], products=products, memory_bytes=MEMORY)
        for row, exact in zip(answer['products'], reference['products']):
            np.testing.assert_allclose(obs.matrix_from_record(row['candidate_matrix']),
                obs.matrix_from_record(exact['prefixes'][0]['projected_matrix']), atol=4e-13)
            np.testing.assert_allclose(values(row['connected_per_candidate']),
                values(exact['prefixes'][0]['connected_per_column']), atol=4e-13)
        self.assertEqual(results[1].state.norm, 2.5)
        with self.assertRaises((ValueError, FloatingPointError)):
            mps.operator_matrix(results, [operators[0]], memory_bytes=MEMORY, norms=np.ones(1, np.float64))

    def test_retained_complex_nonorthogonal_mes_metric_matches_full_vectors(self):
        from tenpy.networks.mps import MPS
        columns = np.zeros((16, 2), np.complex128)
        columns[[0, 15], 0] = [1/math.sqrt(2), 1j/math.sqrt(2)]
        columns[:, 1] = .3*columns[:, 0]
        columns[[0, 15], 1] += math.sqrt(.91)*np.array([1, -1j])/math.sqrt(2)
        results = from_columns(document('spin_half'), columns)
        records = [measured.mes(results, region=region, starts=8, seed=8237+i, memory_bytes=MEMORY)
                   for i, region in enumerate([[0, 2], [0, 1]])]
        bases = [obs.matrix_from_record(r['bases'][0]['coefficients']) for r in records]
        gram = obs.matrix_from_record(records[0]['candidate_gram_matrix'])
        np.testing.assert_allclose(gram, columns.conj().T @ columns, atol=2e-14)
        cycles = [[1, 0], [0, 1]]
        reference = topo.modular_s_two_bases([columns @ c for c in bases], cycles)
        native = measured.modular_s(results, bases, cycles, memory_bytes=MEMORY)
        with patch.object(MPS, 'overlap', side_effect=AssertionError('No repeated native contractions')):
            retained = measured.modular_s_from_gram(gram, bases, cycles)
        for result in (native, retained):
            np.testing.assert_allclose(obs.matrix_from_record(result['raw_overlap']),
                                       obs.matrix_from_record(reference['raw_overlap']), atol=2e-13)
            self.assertEqual(result['status'], reference['status'])
        for broken in (np.array([[1., 1.], [1., 1.]]), np.array([[1., .3j], [.3j, 1.]]), 2*gram):
            with self.assertRaises((ValueError, ReferenceUnavailable)):
                measured.modular_s_from_gram(broken, bases, cycles)

    def test_modular_overlap_goal_does_not_change_source_validity(self):
        delta = .01
        coordinates = np.array([[1., 1./np.sqrt(1+delta**2)],
                                [0., delta/np.sqrt(1+delta**2)]], np.float64)
        gram = coordinates.T @ coordinates
        physical = np.array([[1., .03j], [0., np.sqrt(1-.03**2)]], np.complex128)
        basis = linalg.solve(coordinates, physical)
        cycles = [[1, 0], [0, 1]]
        for goal in (1e-7, 1e-3, 1e-2, .1):
            with self.subTest(goal=goal):
                result = measured.modular_s_from_gram(gram, [basis, basis], cycles, overlap_tolerance=goal)
                np.testing.assert_allclose(obs.matrix_from_record(result['raw_overlap']),
                    physical.conj().T @ physical, atol=2e-11, rtol=0.)
                self.assertAlmostEqual(result['basis_orthogonality_errors'][0], .03*np.sqrt(2), delta=2e-11)
                broken = gram.copy(); broken[0, 0] += .01
                with self.assertRaises(ValueError):
                    measured.modular_s_from_gram(broken, [basis, basis], cycles, overlap_tolerance=goal)
                with self.assertRaises(ValueError):
                    measured.modular_s_from_gram(gram, [basis[:, [0, 0]]]*2, cycles, overlap_tolerance=goal)

    def test_candidate_operator_matrices_match_ed_for_all_local_spaces(self):
        for family in FAMILIES:
            with self.subTest(family=family):
                doc = document(family, complex_action=True)
                _, columns = linalg.eigh(dense(doc))
                columns = columns[:, :3].astype(np.complex128)
                columns[:, 1] = .2*columns[:, 0]+math.sqrt(.96)*columns[:, 1]
                columns[:, 2] *= np.exp(.31j)
                results = from_columns(doc, columns)
                results[1].state.norm = 2.5
                if family.startswith('spin_'):
                    one, lower, upper = 'z', 'minus', 'plus'
                else:
                    one, lower, upper = ('nu', 'u', 'ud') if family == 'spinful_fermion' else ('n', 'a', 'ad')
                words = [[(one, 0)], [(lower, 0)], [(lower, 0), (upper, 0)],
                         [(upper, 3), (lower, 0)], [(one, 0), (one, 3)]]
                products = [{'operators': [{'operator': name, 'factor_index': i} for name, i in word]}
                            for word in words]
                products[-1]['connected_split'] = 1
                answer = measured.product_diagnostics(results, products=products, memory_bytes=MEMORY)
                reference = obs.product_diagnostics(ed_frame(doc, columns), [3], products=products, memory_bytes=MEMORY)
                gram = columns.conj().T @ columns
                np.testing.assert_allclose(obs.matrix_from_record(answer['candidate_gram_matrix']), gram, atol=3e-12)
                c = obs.matrix_from_record(answer['orthonormal_frame_coefficients'])
                normalized = ed_frame(doc, columns @ c)
                orthogonal = obs.product_diagnostics(normalized, [3], products=products, memory_bytes=MEMORY)
                for row, exact, ortho in zip(answer['products'], reference['products'], orthogonal['products']):
                    np.testing.assert_allclose(obs.matrix_from_record(row['candidate_matrix']),
                        obs.matrix_from_record(exact['prefixes'][0]['projected_matrix']), atol=3e-12)
                    np.testing.assert_allclose(obs.matrix_from_record(row['orthonormal_span_matrix']),
                        obs.matrix_from_record(ortho['prefixes'][0]['projected_matrix']), atol=3e-12)
                self.assertAlmostEqual(values(answer['products'][-1]['connected_over_span']).item(),
                    values(orthogonal['products'][-1]['prefixes'][0]['connected_over_subspace']).item(), places=11)
                self.assertEqual(results[1].state.norm, 2.5)

    def test_off_diagonal_local_contrast_and_dependent_candidates(self):
        doc = document('spin_half')
        product = np.eye(16, dtype=np.float64)[:, [0, 15]]
        cats = product @ (np.array([[1., 1.], [1., -1.]])/math.sqrt(2))
        words = [{'operators': [{'factor_index': 0, 'operator': 'z'}]}]
        a = measured.product_diagnostics(from_columns(doc, product), products=words, memory_bytes=MEMORY)
        b = measured.product_diagnostics(from_columns(doc, cats), products=words, memory_bytes=MEMORY)
        row = b['products'][0]
        np.testing.assert_allclose(values(row['candidate_expectations']), 0, atol=1e-14)
        self.assertAlmostEqual(row['scalar_deviation_frobenius'], math.sqrt(.5), places=12)
        self.assertAlmostEqual(row['scalar_deviation_frobenius'], a['products'][0]['scalar_deviation_frobenius'], places=12)
        trial = from_columns(doc, product[:, :1])[0]
        unresolved = measured.product_diagnostics([trial, trial], products=words, memory_bytes=MEMORY)
        self.assertEqual(unresolved['status'], 'candidate_span_unresolved')
        self.assertIsNone(unresolved['products'][0]['mean_over_span'])
        np.testing.assert_allclose(obs.matrix_from_record(unresolved['products'][0]['candidate_matrix']), .5, atol=1e-14)
        fermion = from_columns(document('spinless_fermion'), np.eye(16, dtype=np.float64)[:, :1])
        word = [{'operators': [{'factor_index': 0, 'operator': 'a'}, {'factor_index': 0, 'operator': 'ad'}],
                 'connected_split': 1}]
        contrast = measured.product_diagnostics(fermion, products=word, memory_bytes=MEMORY)['products'][0]
        self.assertAlmostEqual(values(contrast['connected_over_span']).item(), 1., places=12)

    def test_candidate_operator_progress_cost_and_no_dense_ket(self):
        from tenpy.networks.mps import MPS, MPSEnvironment
        results = from_columns(document('spin_half'), np.eye(16, dtype=np.float64)[:, [0, 15]])
        word = [{'factor_index': i, 'operator': 'x'} for i in range(4)]
        events = []
        with patch.object(MPS, 'overlap', side_effect=RuntimeError('controlled Gram failure')):
            with self.assertRaises(RuntimeError):
                measured.product_diagnostics(results, products=[{'operators': word}],
                    memory_bytes=MEMORY, observer=events.append)
        self.assertEqual([e['phase'] for e in events], ['mps_gram_start', 'mps_gram_failure'])
        events = []
        with patch.object(MPSEnvironment, 'expectation_value_term', side_effect=RuntimeError('controlled failure')):
            with self.assertRaises(RuntimeError):
                mps.operator_matrix(results, word, memory_bytes=MEMORY, observer=events.append)
        self.assertEqual([e['phase'] for e in events], ['mps_operator_start', 'mps_operator_failure'])
        tiny, _ = mps.operator_matrix(results, word, memory_bytes=1)
        ordinary, _ = mps.operator_matrix(results, word, memory_bytes=MEMORY)
        np.testing.assert_allclose(tiny, ordinary, atol=1e-13)
        native = MPS.get_theta
        def bounded(state, i, n=2, **kwargs):
            if n > 2:
                raise AssertionError('No full ket in native string transitions.')
            return native(state, i, n=n, **kwargs)
        def broken_observer(event):
            raise RuntimeError('passive observer')
        ordinary, _ = mps.operator_matrix(results, word, memory_bytes=MEMORY)
        with patch.object(MPS, 'get_theta', bounded):
            observed, _ = mps.operator_matrix(results, word, memory_bytes=MEMORY, observer=broken_observer)
        np.testing.assert_array_equal(ordinary, observed)
        np.testing.assert_allclose(ordinary, [[0., 1/16], [1/16, 0.]], atol=1e-14)
        products = [{'operators': word}]
        ordinary = measured.product_diagnostics(results, products=products, memory_bytes=MEMORY)
        observed = measured.product_diagnostics(results, products=products, memory_bytes=MEMORY,
                                                observer=broken_observer)
        self.assertEqual(ordinary, observed)
        events = []
        measured.product_diagnostics(results, products=products, memory_bytes=MEMORY, observer=events.append)
        self.assertEqual([e['completed'] for e in events if e['phase'] == 'mps_gram_progress'], [1, 2, 3, 4])
        from autotqft.realization.numerical_program import progress_event
        self.assertTrue(all(progress_event(e) == e for e in events))

    def test_physical_regions_match_full_ed_for_all_seven_local_spaces(self):
        for family in FAMILIES:
            with self.subTest(family=family):
                doc = document(family, complex_action=True)
                _, vectors = linalg.eigh(dense(doc))
                result = from_columns(doc, vectors[:, :1])[0]
                original = ket(result.state).copy()
                regions = [[0], [0, 1], [0, 2], [1, 3], [0, 1, 3], [1, 2, 3], [2, 3]]
                answer = measured.entanglement(result, regions=regions, memory_bytes=MEMORY)
                for region, row in zip(regions, answer['regions']):
                    matrix = obs.subsystem_columns(result.model, vectors[:, :1], region)[:, :, 0]
                    expected = obs.schmidt_data(matrix, tolerance=1e-10)
                    for key in ('entropy_nats', 'renyi2_nats', 'purity'):
                        self.assertAlmostEqual(row[key], expected[key], places=11)
                    actual = row['schmidt_probabilities']
                    reference = expected['schmidt_probabilities']
                    extent = max(len(actual), len(reference))
                    np.testing.assert_allclose(np.pad(actual, (0, extent-len(actual))),
                                               np.pad(reference, (0, extent-len(reference))), atol=2e-12)
                    self.assertEqual(row['rearrangement']['discarded_weight_sum'], 0.)
                    if region in ([1, 2, 3], [2, 3]):
                        self.assertEqual(row['rearrangement']['adjacent_swaps'], 0)
                        self.assertEqual(row['rearrangement']['schmidt_factor_indices'],
                                         [i for i in range(4) if i not in region])
                    self.assertEqual(row['factor_indices'], region)
                np.testing.assert_array_equal(ket(result.state), original)

    def test_multi_region_entropies_restore_one_noncanonical_source_without_mutation(self):
        rng = np.random.default_rng(61284)
        regions = [[0], [0, 1], [1, 3], [0, 1, 2]]
        for family in ('spin_half', 'spinful_fermion'):
            with self.subTest(family=family):
                doc = document(family)
                model = interpret(doc)
                vector = rng.normal(size=model.dimension)+1j*rng.normal(size=model.dimension)
                dimensions = [model.spaces[s].dimension for s in model.assignment]
                digits = np.array(np.unravel_index(np.arange(model.dimension), dimensions)).T
                parity = np.ones(model.dimension, np.int64)
                for i, space in enumerate(model.assignment):
                    parity *= np.asarray(model.spaces[space].parities)[digits[:, i]]
                vector[parity < 0] = 0
                vector /= linalg.norm(vector)
                result = from_columns(doc, vector[:, None])[0]
                # Change only the internal gauge, leaving the physical ket
                # fixed. Saved Schmidt values cannot be used before repair.
                result.state.set_B(0, result.state.get_B(0, form='B')*2., form='B')
                result.state.set_B(1, result.state.get_B(1, form='B')*.5, form='B')
                before = [result.state.get_B(i, form=None).to_ndarray().copy() for i in range(result.state.L)]
                defect = result.state.norm_test().copy()
                self.assertGreater(linalg.norm(defect), .1)
                np.testing.assert_allclose(ket(result.state), vector, atol=1e-12)
                answer = measured.entanglement(result, regions=regions, memory_bytes=MEMORY)
                for region, row in zip(regions, answer['regions']):
                    reference = obs.schmidt_data(obs.subsystem_columns(model, vector[:, None], region)[:, :, 0],
                                                 tolerance=1e-10)
                    for key in ('entropy_nats', 'renyi2_nats', 'purity'):
                        self.assertAlmostEqual(row[key], reference[key], places=11)
                    side = row['rearrangement']['schmidt_factor_indices']
                    self.assertIn(side, [region, [i for i in range(result.state.L) if i not in region]])
                    self.assertEqual(row['rearrangement']['discarded_weight_sum'], 0.)
                for i, tensor in enumerate(before):
                    np.testing.assert_array_equal(result.state.get_B(i, form=None).to_ndarray(), tensor)
                np.testing.assert_array_equal(result.state.norm_test(), defect)

    def test_kp_lw_combinations_and_parity_scope_match_ed(self):
        rng = np.random.default_rng(281)
        for family in ['spin_half', 'spinless_fermion']:
            doc = document(family)
            vector = rng.normal(size=16)+1j*rng.normal(size=16)
            if family == 'spinless_fermion':
                vector[[i for i in range(16) if i.bit_count() % 2]] = 0
            vector /= linalg.norm(vector)
            result = from_columns(doc, vector[:, None])[0]
            for construction in ['kitaev_preskill', 'levin_wen']:
                answer = measured.tee(result, regions=[[0], [2], [3]], construction=construction,
                    memory_bytes=MEMORY)
                expected = topo.tee(ed_frame(doc, vector[:, None]), 1, regions=[[0], [2], [3]],
                    construction=construction, memory_bytes=MEMORY)
                self.assertAlmostEqual(answer['states'][0]['gamma_estimate_nats'], expected['states'][0]['gamma_estimate_nats'], places=12)
                self.assertNotIn('state_error_allowance_nats', answer['states'][0])
                self.assertNotIn('state_trace_distance_assumption', answer)
                self.assertIsNone(answer['thermodynamic_gamma'])
        vector = np.ones(16, np.float64)/4
        result = from_columns(document('spinless_fermion'), vector[:, None])[0]
        answer = measured.tee(result, regions=[[0], [1], [2]], construction='kitaev_preskill', memory_bytes=MEMORY)
        self.assertEqual(answer['states'][0]['status'], 'parity_unresolved')
        self.assertIsNone(answer['states'][0]['gamma_estimate_nats'])

    def test_purity_tensor_matches_explicit_graded_full_states_and_native_sums(self):
        rng = np.random.default_rng(247)
        for family in ['spin_half', 'spin_one', 'boson', 'spinless_fermion', 'spinful_fermion']:
            doc = document(family)
            model = interpret(doc)
            d = model.dimension
            columns = rng.normal(size=(d, 2))+1j*rng.normal(size=(d, 2))
            parity = np.array([1])
            for name in model.assignment:
                parity = np.kron(parity, model.spaces[name].parities)
            columns[parity == -1] = 0
            columns = linalg.qr(columns, mode='economic')[0]
            columns[:, 1] = .3*columns[:, 0]+math.sqrt(1-.3**2)*columns[:, 1]
            results = from_columns(doc, columns)
            for region in [[0, 1], [0, 2], [1, 3], [1, 2, 3]]:
                objective = measured.PurityFunctional(results, region, memory_bytes=MEMORY)
                for _ in range(3):
                    coordinates = rng.normal(size=4)
                    c = coordinates[:2]+1j*coordinates[2:]
                    c /= linalg.norm(c)
                    actual = obs.subsystem_columns(model, columns @ (objective.coefficients @ c)[:, None], region)[:, :, 0]
                    expected = obs.schmidt_data(actual, tolerance=1e-9)['purity']
                    self.assertAlmostEqual(math.exp(-objective.value_gradient(coordinates)[0]), expected, places=11)
                    self.assertAlmostEqual(objective.direct(c), expected, places=11)
                step = 1e-6
                x = rng.normal(size=4)
                gradient = objective.value_gradient(x)[1]
                finite = [(objective.value_gradient(x+step*v)[0]-objective.value_gradient(x-step*v)[0])/(2*step)
                          for v in np.eye(4)]
                np.testing.assert_allclose(gradient, finite, atol=5e-9)

    def test_mes_keeps_candidate_metric_and_finds_product_minima(self):
        doc = document('spin_half')
        columns = np.zeros((16, 2), np.complex128)
        columns[[0, 15], 0] = [1/math.sqrt(2), 1j/math.sqrt(2)]
        columns[:, 1] = .3*columns[:, 0]
        columns[[0, 15], 1] += math.sqrt(.91)*np.array([1, -1j])/math.sqrt(2)
        results = from_columns(doc, columns)
        answer = measured.mes(results, region=[0, 2], starts=8, seed=8237, memory_bytes=MEMORY)
        self.assertIn(answer['status'], ['candidate_bases_found', 'finite_overlap_bases_found'])
        for row in answer['minima']:
            c = np.asarray(row['coefficients']['real'])+1j*np.asarray(row['coefficients']['imaginary'])
            actual = columns @ c
            self.assertAlmostEqual(linalg.norm(actual), 1., places=12)
            self.assertLess(obs.schmidt_data(obs.subsystem_columns(results[0].model, actual[:, None], [0, 2])[:, :, 0], tolerance=1e-9)['entropy_nats'], 1e-10)
        self.assertGreater(abs(obs.matrix_from_record(answer['candidate_gram_matrix'])[0, 1]), .29)

    def test_purity_cache_is_invariant_under_nearly_parallel_candidate_coordinates(self):
        rng = np.random.default_rng(81493)
        physical = linalg.qr(rng.normal(size=(16, 2))+1j*rng.normal(size=(16, 2)), mode='economic')[0]
        for delta in (1., .01, .001):
            with self.subTest(delta=delta):
                transform = np.array([[1., 1./np.sqrt(1+delta**2)],
                                      [0., delta/np.sqrt(1+delta**2)]], np.float64)
                columns = physical @ transform
                results = from_columns(document('spin_half'), columns)
                objective = measured.PurityFunctional(results, [0, 2], memory_bytes=MEMORY)
                for _ in range(4):
                    x = rng.normal(size=4)
                    c = x[:2]+1j*x[2:]
                    c /= linalg.norm(c)
                    actual = obs.subsystem_columns(results[0].model,
                        columns @ (objective.coefficients @ c)[:, None], [0, 2])[:, :, 0]
                    expected = obs.schmidt_data(actual, tolerance=1e-8)['purity']
                    self.assertAlmostEqual(math.exp(-objective.value_gradient(x)[0]), expected, delta=2e-9)
                    self.assertAlmostEqual(objective.direct(c), expected, delta=2e-9)
                self.assertGreater(objective.gram_eigenvalues[-1]/objective.gram_eigenvalues[0], 5.)

    def test_shallow_mes_refinement_preserves_native_physical_coordinates(self):
        theta = .0005
        local = np.array([np.cos(theta), np.sin(theta)], np.float64)
        products = np.column_stack((np.eye(16)[:, 0], np.kron(np.kron(local, local), np.eye(4)[:, 0])))
        rng = np.random.default_rng(914829)
        rotation = linalg.qr(rng.normal(size=(2, 2))+1j*rng.normal(size=(2, 2)))[0]
        columns = linalg.qr(products, mode='economic')[0] @ rotation
        result = measured.mes(from_columns(document('spin_half'), columns), region=[0],
                              starts=12, seed=9315, max_iterations=600, memory_bytes=MEMORY)
        self.assertEqual(result['status'], 'finite_overlap_bases_found', result)
        self.assertEqual(len(result['minima']), 2)
        recovered = columns @ obs.matrix_from_record(result['bases'][0]['coefficients'])
        for ray in recovered.T:
            self.assertLess(min(linalg.norm(ray-p*np.vdot(p, ray)) for p in products.T), 2e-8)
        self.assertTrue(any(a.get('refinement', {}).get('selected') == 'refined' for a in result['attempts']))
        self.assertGreater(result['bases'][0]['orthogonality_error'], 1.)

    def test_flat_mes_span_stays_nonisolated_in_nonorthogonal_coordinates(self):
        # Every ray is a product across this cut. Changing the two input
        # coordinates must not turn cache-construction noise into a minimum.
        physical = np.eye(16)[:, [0, 8]]
        for delta, phase in itertools.product((1., .05, .005, .001), (0., .37)):
            with self.subTest(delta=delta, phase=phase):
                transform = np.array([[1., 1.], [0., delta]], np.complex128)
                transform[:, 1] /= linalg.norm(transform[:, 1])
                transform[:, 1] *= np.exp(phase*1j)
                columns = physical @ transform
                results = from_columns(document('spin_half'), columns)
                objective = measured.PurityFunctional(results, [0], memory_bytes=MEMORY)
                self.assertTrue(objective.cache_rebased)
                for c in (np.array([1., 0.]), np.array([1., 1j])/np.sqrt(2)):
                    hessian, resolution = objective.projective_hessian(c)
                    self.assertLess(linalg.norm(hessian, 2), resolution)
                    self.assertAlmostEqual(objective.direct(c), 1., places=12)
                result = measured.mes(results, region=[0], starts=24, seed=0, memory_bytes=MEMORY)
                self.assertFalse(result['bases'])
                self.assertFalse(result['minima'])
                self.assertTrue(all(a['status'] == 'unresolved_or_nonisolated' for a in result['attempts']))

    def test_native_mes_curvature_and_shallow_minima_match_explicit_states(self):
        rng = np.random.default_rng(9640)
        for theta, delta in ((.0005, None), (.0001, None), (.0005, .05), (.0001, .005)):
            with self.subTest(theta=theta, delta=delta):
                local = np.array([np.cos(theta), np.sin(theta)])
                products = np.column_stack((np.eye(16)[:, 0], np.kron(np.kron(local, local), np.eye(4)[:, 0])))
                rotation = linalg.qr(rng.normal(size=(2, 2))+1j*rng.normal(size=(2, 2)))[0]
                columns = linalg.qr(products, mode='economic')[0] @ rotation
                if delta is not None:
                    columns = columns @ np.array([[1., 1.], [0., delta]])
                    columns /= linalg.norm(columns, axis=0)
                objective = measured.PurityFunctional(from_columns(document('spin_half'), columns), [0], memory_bytes=MEMORY)
                physical = columns @ objective.coefficients
                attempts = []
                for product in products.T:
                    c = physical.conj().T @ product
                    c /= linalg.norm(c)
                    hessian, resolution = objective.projective_hessian(c)
                    expected = 4*np.sin(theta)**2/(1+np.cos(theta)**2)
                    np.testing.assert_allclose(linalg.eigvalsh(hessian), expected, rtol=0., atol=resolution)
                    self.assertLess(resolution, expected/100)
                    candidate = topo._mes_candidate(objective, np.r_[c.real, c.imag], 1e-8)
                    self.assertEqual(candidate['status'], 'isolated_stationary_minimum')
                    self.assertLess(candidate['direct_purity_relative_difference'], 1e-12)
                    attempts.append(candidate)
                result = topo._mes_bases(objective, attempts, [0], 2, 0)
                self.assertEqual(result['status'], 'finite_overlap_bases_found')
                self.assertEqual(len(result['bases']), 1)

    def test_mes_optimizer_tolerance_does_not_relax_physical_parity(self):
        columns = np.zeros((16, 1), np.complex128)
        columns[0, 0], columns[1, 0] = math.sqrt(1-1e-8), 1e-4j
        results = from_columns(document('spinless_fermion'), columns)
        for tolerance in (1e-3, 1e-8, 1e-12):
            with self.subTest(tolerance=tolerance), self.assertRaisesRegex(
                    ReferenceUnavailable, 'resolved common physical total parity'):
                measured.mes(results, region=[0, 1], starts=2, seed=7,
                             tolerance=tolerance, memory_bytes=MEMORY)

    def test_mes_optimizer_tolerance_does_not_relax_native_direct_checks(self):
        results = from_columns(document('spin_half'), np.eye(16)[:, [0, 15]])
        direct, combine = measured.PurityFunctional.direct, measured._combination
        def inconsistent_purity(objective, coefficients):
            return direct(objective, coefficients)*(1+1e-5)
        def inconsistent_norm(states, coefficients):
            state = combine(states, coefficients)
            state.norm *= 1+1e-5
            return state
        for tolerance in (1e-3, 1e-8, 1e-12):
            with self.subTest(tolerance=tolerance, failure='purity'), \
                    patch.object(measured.PurityFunctional, 'direct', inconsistent_purity):
                result = measured.mes(results, region=[0, 1], starts=4, seed=7,
                                      tolerance=tolerance, memory_bytes=MEMORY)
                self.assertFalse(result['bases'])
                checked = [a for a in result['attempts'] if a['direct_purity_relative_difference'] is not None]
                self.assertTrue(checked)
                self.assertTrue(all(a['direct_purity_relative_difference'] > 1e-6 for a in checked))
                self.assertTrue(all('refinement' not in a for a in checked))
            with self.subTest(tolerance=tolerance, failure='norm'), \
                    patch.object(measured, '_combination', inconsistent_norm):
                with self.assertRaisesRegex(ReferenceUnavailable, 'normalization is unresolved'):
                    measured.mes(results, region=[0, 1], starts=4, seed=7,
                                 tolerance=tolerance, memory_bytes=MEMORY)

    def test_physical_permutations_match_ed_and_retain_leakage_and_finite_overlap(self):
        rng = np.random.default_rng(390)
        for family in ['spin_half', 'spinless_fermion']:
            doc = document(family)
            columns = linalg.qr(rng.normal(size=(16, 2))+1j*rng.normal(size=(16, 2)), mode='economic')[0]
            results = from_columns(doc, columns)
            for order in [[1, 2, 3, 0], [2, 0, 3, 1], [0, 1, 2, 3]]:
                answer = measured.mapping_class(results, order=order, memory_bytes=MEMORY)
                changed = obs.unitary_action(results[0].model, columns, [{'factor_permutation': order}], memory_bytes=MEMORY)
                expected = topo.mapping_class_matrix(columns, changed)
                np.testing.assert_allclose(obs.matrix_from_record(answer['matrix']), columns.conj().T @ changed, atol=1e-12)
                self.assertLessEqual(expected['leakage_frobenius'], answer['leakage_frobenius']+1e-13)
                self.assertLess(abs(answer['leakage_central_estimate']-expected['leakage_frobenius']), 5e-8)
                self.assertEqual(answer['status'], expected['status'])
        columns = np.eye(16, dtype=np.float64)[:, :2]
        columns[:, 1] = .2*columns[:, 0]+math.sqrt(.96)*columns[:, 1]
        answer = measured.mapping_class(from_columns(doc, columns), order=list(range(4)), memory_bytes=MEMORY)
        self.assertEqual(answer['status'], 'finite_overlap_projection')
        self.assertGreater(answer['source_orthogonality_error'], .2)
        precise = measured.mapping_class(from_columns(doc, columns), order=list(range(4)), memory_bytes=MEMORY, tolerance=1e-10)
        self.assertEqual(precise['status'], 'unresolved_projection_precision')
        self.assertLessEqual(precise['leakage_lower_estimate'], 1e-10)
        np.testing.assert_array_equal(obs.matrix_from_record(precise['matrix']), obs.matrix_from_record(answer['matrix']))

    def test_native_and_dense_physical_action_refinement_use_the_same_ray_correspondence(self):
        rng = np.random.default_rng(80491)
        columns = linalg.qr(rng.normal(size=(64, 3))+1j*rng.normal(size=(64, 3)), mode='economic')[0]
        results = from_columns(document('spin_half', n=6), columns)
        coefficients = linalg.qr(rng.normal(size=(3, 3))+1j*rng.normal(size=(3, 3)))[0]
        coefficients[:, 1] += .01*coefficients[:, 0]
        coefficients /= np.linalg.norm(coefficients, axis=0)
        order = [1, 2, 0]
        other = coefficients[:, order]*np.exp(1j*np.array([.37, -.91, 1.23]))
        operation = [{'factor_permutation': list(reversed(range(6)))}]
        native = [measured.mapping_class(results, operations=operation, coefficients=c, memory_bytes=MEMORY)
                  for c in (coefficients, other)]
        gram = np.asarray([[a.state.overlap(b.state) for b in results] for a in results])
        cross = coefficients.conj().T @ gram @ other
        answer = topo.compare_action_frames(
            *(obs.matrix_from_record(v[k]) for k in ('matrix', 'source_gram_matrix') for v in native),
            cross, tolerance=1e-10)
        self.assertEqual(answer['status'], 'aligned')
        self.assertTrue(answer['within_tolerance'])
        self.assertEqual(answer['candidate_column_order'], np.argsort(order).tolist())
        physical = columns @ coefficients
        transformed = obs.unitary_action(results[0].model, physical, operation, memory_bytes=MEMORY)
        np.testing.assert_allclose(obs.matrix_from_record(answer['reference_matrix']),
                                   physical.conj().T @ transformed, atol=1e-12, rtol=0)
        # Different operations remain different after the same correspondence.
        wrong = topo.compare_action_frames(
            obs.matrix_from_record(native[0]['matrix']), -obs.matrix_from_record(native[1]['matrix']),
            *(obs.matrix_from_record(v['source_gram_matrix']) for v in native), cross, tolerance=1e-10)
        self.assertFalse(wrong['within_tolerance'])

    def test_loose_projection_preserves_native_span_and_physical_gate_checks(self):
        columns = np.eye(16)[:, :2]
        columns[:, 1] = np.sqrt(1-.01**2)*columns[:, 0]+.01*columns[:, 1]
        results = from_columns(document('spin_half'), columns)
        values = [measured.mapping_class(results, order=list(range(4)),
            memory_bytes=MEMORY, tolerance=t) for t in (1e-6, .02)]
        for value in values:
            self.assertEqual(value['span_rank'], 2)
            np.testing.assert_allclose(obs.matrix_from_record(value['matrix']), columns.T @ columns, atol=1e-12)
        self.assertEqual(values[0]['span_rank_tolerance'], values[1]['span_rank_tolerance'])
        bad_gate = np.diag([1.0001, 1.])
        with self.assertRaisesRegex(ValueError, 'unitary'):
            measured.mapping_class(results, operations=[{'factor_indices': [0], 'matrix': bad_gate}],
                memory_bytes=MEMORY, tolerance=.02)

    def test_cost_and_dependent_candidates_fail_before_unbounded_work(self):
        doc = document('spin_half')
        columns = np.eye(16, dtype=np.float64)[:, :2]
        results = from_columns(doc, columns)
        tiny = measured.entanglement(results[0], regions=[[0, 2]], memory_bytes=1)
        ordinary = measured.entanglement(results[0], regions=[[0, 2]], memory_bytes=MEMORY)
        self.assertEqual(tiny['regions'], ordinary['regions'])
        with self.assertRaises(ReferenceUnavailable):
            measured.PurityFunctional([results[0], results[0]], [0, 1], memory_bytes=MEMORY)
        with self.assertRaises(ValueError):
            measured.tee(results[0], regions=[[0, 1], [1, 2], [3]], construction='kitaev_preskill', memory_bytes=MEMORY)

    def test_low_bond_large_hilbert_space_needs_no_full_ket_or_exponential_forecast(self):
        from tenpy.linalg import np_conserved as npc
        from tenpy.networks.site import Site
        from tenpy.networks.mps import MPS
        model = interpret(document('spin_half', n=24, shape=[6, 4]))
        sites = [Site(npc.LegCharge.from_trivial(2), sort_charge=False) for _ in range(24)]
        results = [mps.MPSResult(model, MPS.from_product_state(sites, [value]*24, bc='finite',
            dtype=np.float64, unit_cell_width=24), 0., {'sector': None}) for value in (0, 1)]
        region = list(range(12))
        cost = measured.estimate(results, orders=[list(range(24))], superpositions=True)
        self.assertLess(cost['estimated_peak_bytes'], MEMORY)
        native = MPS.get_theta
        def bounded(state, i, n=2, **kwargs):
            if n > 2:
                raise AssertionError('Physical dimension is 2^24; contract only native local tensors.')
            return native(state, i, n=n, **kwargs)
        with patch.object(MPS, 'get_theta', bounded):
            objective = measured.PurityFunctional(results, region, memory_bytes=MEMORY)
            self.assertAlmostEqual(objective.direct(np.array([1., 1.])/math.sqrt(2)), .5, places=13)
            data = measured.entanglement(results[0], regions=[region], memory_bytes=MEMORY)
        self.assertEqual(data['regions'][0]['entropy_nats'], 0.)
        self.assertEqual(data['regions'][0]['rearrangement']['maximum_bond'], 1)
        # A graded swap can entangle parity-mixed products.
        model = interpret(document('spinless_fermion'))
        state = MPS.from_product_state(sites[:4], [np.ones(2)/math.sqrt(2)]*4,
            bc='finite', dtype=np.float64, unit_cell_width=4)
        trial = mps.MPSResult(model, state, 0., {'sector': None})
        planned = measured.estimate([trial], orders=[[0, 2, 1, 3]])
        actual = measured.entanglement(trial, regions=[[0, 2]], memory_bytes=MEMORY)
        self.assertEqual(actual['regions'][0]['rearrangement']['maximum_bond'], 2)
        self.assertIsNone(actual['regions'][0]['entropy_nats'])
        self.assertAlmostEqual(actual['regions'][0]['schmidt_diagnostic']['entropy_nats'], math.log(2), places=12)
        self.assertGreater(planned['prepared_state_bytes_upper'], 16*4*2)
        # Even an ungraded product can acquire extra stored bonds from SVD
        # roundoff when no nonzero singular value may be discarded. Do not
        # replace the native-storage bound by its mathematical rank one.
        rng = np.random.default_rng(381)
        local = rng.normal(size=(4, 2))+1j*rng.normal(size=(4, 2))
        local /= np.linalg.norm(local, axis=1)[:, None]
        state = MPS.from_product_state(sites[:4], local, bc='finite', dtype=np.complex128, unit_cell_width=4)
        trial = mps.MPSResult(interpret(document('spin_half')), state, 0., {'sector': None})
        experiment_id = measured._swap_plan(state, [0, 2, 1, 3])
        rearranged, _ = measured._prepare(trial, [0, 2, 1, 3])
        self.assertEqual(experiment_id['bond_bounds'][2], 2)
        self.assertTrue(all(actual <= bound for actual, bound in zip(rearranged.chi, experiment_id['bond_bounds'][1:-1])))
        answer = measured.entanglement(trial, regions=[[0, 2]], memory_bytes=MEMORY)
        self.assertLess(abs(answer['regions'][0]['entropy_nats']), 1e-12)

    def test_toric_physical_s_and_t_match_full_ed_without_dense_mps_expansion(self):
        path = Path(__file__).resolve().parents[3]/'harness/contracts/examples/lattice-v2/edge-qubits.json'
        doc = json.loads(path.read_text())
        doc.pop('source_map', None)
        doc['reference_order'] = {'axes': [1, 0], 'basis': ['h', 'v']}
        energies, vectors = linalg.eigh(dense(doc))
        self.assertEqual(np.count_nonzero(abs(energies-energies[0]) < 1e-9), 4)
        columns = vectors[:, :4]
        results = from_columns(doc, columns)
        model = results[0].model
        n = len(model.assignment)
        for kind in ['S', 'T']:
            order = []
            for (x, y), basis in model.geometry.factors:
                if kind == 'S':
                    cell, name = ((-y, x), 'v') if basis == 'h' else ((-y-1, x), 'h')
                else:
                    cell, name = ((x+y, y), 'h') if basis == 'h' else ((x+y+1, y), 'v')
                order.append(model.geometry.index[(tuple(a % 2 for a in cell), name)])
            operations = [{'factor_permutation': order}]
            if kind == 'T':
                cnot = np.array([[1., 0, 0, 0], [0, 1., 0, 0], [0, 0, 0, 1.], [0, 0, 1., 0]])
                operations += [{'factor_indices': [i, i+1], 'matrix': cnot} for i in range(0, n, 2)]
            expected = obs.unitary_action(model, columns, operations, memory_bytes=MEMORY)
            from tenpy.networks.mps import MPS
            original = MPS.get_theta
            def bounded(state, i, n=2, **kwargs):
                if n > 2:
                    raise AssertionError('No full ket or extended theta in these two-site actions.')
                return original(state, i, n=n, **kwargs)
            with patch.object(MPS, 'get_theta', bounded):
                answer = measured.mapping_class(results, operations=operations, memory_bytes=MEMORY)
            np.testing.assert_allclose(obs.matrix_from_record(answer['matrix']), columns.conj().T @ expected, atol=2e-12)
            self.assertEqual(answer['status'], 'computed_conditional')
            self.assertLess(answer['leakage_frobenius'], 1e-6)
            if kind == 'T':
                np.testing.assert_allclose(np.sort(linalg.eigvals(obs.matrix_from_record(answer['matrix'])).real), [-1, 1, 1, 1], atol=1e-12)

    def test_gate_grading_norm_and_charge_failures_are_not_repaired(self):
        doc = document('spinless_fermion')
        rng = np.random.default_rng(174)
        columns = linalg.qr(rng.normal(size=(16, 2))+1j*rng.normal(size=(16, 2)), mode='economic')[0]
        results = from_columns(doc, columns)
        gate = np.diag(np.exp(1j*np.array([.1, .2, .3, .4])))
        operations = [{'factor_permutation': [1, 2, 3, 0]}, {'factor_indices': [1, 2], 'matrix': gate}]
        answer = measured.mapping_class(results, operations=operations, memory_bytes=MEMORY)
        expected = obs.unitary_action(results[0].model, columns, operations, memory_bytes=MEMORY)
        np.testing.assert_allclose(obs.matrix_from_record(answer['matrix']), columns.conj().T @ expected, atol=1e-12)
        for bad in [2*np.eye(2), np.array([[0., 1.], [1., 0.]])]:
            with self.assertRaises(ValueError):
                measured.mapping_class(results, operations=[{'factor_indices': [0], 'matrix': bad}], memory_bytes=MEMORY)
        # Each gate passes its local numerical tolerance, but accumulated norm
        # drift must survive intermediate permutations and fail the whole map.
        tolerance, gate_error = 1e-9, 1e-10
        gate = (1+gate_error)*np.eye(2)
        operations = [step for _ in range(12) for step in [
            {'factor_indices': [0], 'matrix': gate}, {'factor_permutation': list(range(4))}]]
        trial = from_columns(document('spin_half'), np.eye(16, dtype=np.float64)[:, :1])
        answer = measured.mapping_class(trial, operations=operations, memory_bytes=MEMORY, tolerance=tolerance)
        self.assertEqual(answer['status'], 'failed_subspace_checks')
        self.assertGreater(answer['normalization_error'], tolerance)
        self.assertAlmostEqual(answer['normalization_error'], (1+gate_error)**24-1, places=13)

    def test_optional_permutation_compression_keeps_physical_error_explicit(self):
        rng = np.random.default_rng(925211)
        order = [4, 2, 0, 5, 3, 1]
        c = np.array([[1, .2j], [.3, 1]], dtype=np.complex128)
        for family in FAMILIES:
            with self.subTest(family=family):
                doc = document(family, n=6)
                model = interpret(doc)
                columns = rng.normal(size=(model.dimension, 2))+1j*rng.normal(size=(model.dimension, 2))
                columns /= np.linalg.norm(columns, axis=0)
                results = from_columns(doc, columns)
                action = [{'factor_permutation': order}]
                expected = obs.unitary_action(model, columns, action, memory_bytes=None)
                exact = measured.mapping_class(results, operations=action, coefficients=c, memory_bytes=None,
                                               permutation_max_bond=model.dimension)
                np.testing.assert_allclose(obs.matrix_from_record(exact['matrix']),
                                           c.conj().T @ columns.conj().T @ expected @ c, atol=2e-12)
                self.assertEqual(exact['action_approximation']['discarded_weight_sums'], [0., 0.])
                coarse = measured.mapping_class(results, operations=action, coefficients=c, memory_bytes=None,
                                                permutation_max_bond=2)
                images = [measured._physical_action(r, action, None, 2)[0] for r in results]
                # get_theta returns normalized tensors; physical overlap also
                # includes the norm kept by native canonicalization.
                changed = np.column_stack([s.norm*ket(s) for s in images])
                self.assertGreater(np.linalg.norm(changed-expected), .5)
                np.testing.assert_allclose(obs.matrix_from_record(coarse['matrix']),
                                           c.conj().T @ columns.conj().T @ changed @ c, atol=2e-12)
                np.testing.assert_allclose(obs.matrix_from_record(coarse['transformed_gram_matrix']),
                                           c.conj().T @ changed.conj().T @ changed @ c, atol=2e-12)
                self.assertEqual(coarse['status'], 'approximate_physical_projection')
                self.assertTrue(all(x > 0 for x in coarse['action_approximation']['discarded_weight_sums']))
                generators = topo.modular_generator_candidates(coarse, word='U*S^-1')
                self.assertEqual(generators['conditional_candidate_count'], 0)
                self.assertIsNone(generators['S'])
                self.assertIsNone(generators['T'])
                np.testing.assert_allclose(np.column_stack([ket(r.state) for r in results]), columns, atol=2e-12)
                self.assertEqual(changed.dtype, np.complex128)

    def test_permutation_cap_estimate_keeps_original_states_and_full_svd_workspace(self):
        model = interpret(document('spin_half', n=12))
        bonds, order, resident = [[2, 4, 8, 8, 8, 8, 8, 8, 8, 4, 2]], [6, 0, 7, 1, 8, 2, 9, 3, 10, 4, 11, 5], 100000
        action = [{'factor_permutation': order}]
        exact = measured.action_estimate_layouts(model, bonds, resident, action)
        capped = measured.action_estimate_layouts(model, bonds, resident, action, permutation_max_bond=2)
        self.assertLess(capped['estimated_peak_bytes'], exact['estimated_peak_bytes'])
        self.assertEqual(capped['retained_state_bytes'], resident)
        # The first native SVD sees the original adjacent tensors, before any cap.
        rows, cols = 8*2, 2*8
        self.assertGreaterEqual(capped['workspace_bytes_upper'], 16*(12*rows*cols+8*min(rows, cols)**2))
        for invalid in (0, -1, True, 2.5):
            with self.assertRaises(ValueError):
                measured.action_estimate_layouts(model, bonds, resident, action, permutation_max_bond=invalid)

    def test_native_common_charge_regions_and_charge_changing_gate(self):
        from autotqft.realization.mps_test import OPTIONS
        from autotqft.realization.conserved_sectors_test import model_for
        doc, charges = model_for('spinless_fermion', complex_hopping=True)
        result = mps.solve(doc, options=OPTIONS, sector={'charges': charges, 'label': [1]}, memory_bytes=MEMORY)
        vector = ket(result.state)
        # Charge-changing factors have zero expectation, but their neutral
        # ordered product need not. Keep this true for native cross states.
        other = mps.solve(doc, options=OPTIONS, sector={'charges': charges, 'label': [1]},
                          memory_bytes=MEMORY, seed=3)
        columns = np.column_stack([vector, ket(other.state)])
        products = [{'operators': [{'factor_index': 0, 'operator': 'a'},
                                  {'factor_index': 0, 'operator': 'ad'}], 'connected_split': 1},
                    {'operators': [{'factor_index': 2, 'operator': 'ad'},
                                   {'factor_index': 0, 'operator': 'a'}]},
                    {'operators': [{'factor_index': 0, 'operator': 'a'}]}]
        matrix = measured.product_diagnostics([result, other], products=products, memory_bytes=MEMORY)
        reference = obs.product_diagnostics(ed_frame(doc, columns), [2], products=products, memory_bytes=MEMORY)
        for actual, exact in zip(matrix['products'], reference['products']):
            np.testing.assert_allclose(obs.matrix_from_record(actual['candidate_matrix']),
                obs.matrix_from_record(exact['prefixes'][0]['projected_matrix']), atol=2e-12)
        np.testing.assert_allclose(values(matrix['products'][0]['connected_per_candidate']),
            np.diag(obs.matrix_from_record(matrix['products'][0]['candidate_matrix'])), atol=2e-12)
        np.testing.assert_array_equal(obs.matrix_from_record(matrix['products'][2]['candidate_matrix']), 0.)
        answer = measured.entanglement(result, regions=[[0, 2]], memory_bytes=MEMORY)
        expected = obs.schmidt_data(obs.subsystem_columns(result.model, vector[:, None], [0, 2])[:, :, 0], tolerance=1e-9)
        self.assertAlmostEqual(answer['regions'][0]['entropy_nats'], expected['entropy_nats'], places=12)
        objective = measured.PurityFunctional([result], [0, 2], memory_bytes=MEMORY)
        self.assertAlmostEqual(objective.direct(np.array([1.+0j])), expected['purity'], places=12)
        # Pair creation swaps |00> and |11>: parity even but number changing.
        gate = np.array([[0., 0, 0, 1], [0, 1., 0, 0], [0, 0, 1., 0], [1., 0, 0, 0]])
        with self.assertRaises(ReferenceUnavailable):
            measured.mapping_class([result], operations=[{'factor_indices': [0, 1], 'matrix': gate}], memory_bytes=MEMORY)

    def test_progress_failure_and_passive_observer_do_not_change_science(self):
        from tenpy.networks.mps import MPS, MPSEnvironment
        result = from_columns(document('spin_half'), np.eye(16, dtype=np.float64)[:, :1])[0]
        events = []
        with patch.object(MPS, 'canonical_form_finite', side_effect=RuntimeError('controlled failure')):
            with self.assertRaises(RuntimeError):
                measured.entanglement(result, regions=[[0, 2]], memory_bytes=MEMORY, observer=events.append)
        self.assertEqual([e['phase'] for e in events], ['mps_region_start', 'mps_region_failure'])
        events = []
        with patch.object(MPSEnvironment, 'get_LP', side_effect=RuntimeError('controlled contraction failure')):
            with self.assertRaises(RuntimeError):
                measured.PurityFunctional([result], [0, 2], memory_bytes=MEMORY, observer=events.append)
        self.assertEqual(events[-1]['phase'], 'mes_contraction_failure')
        def failing_observer(event):
            raise RuntimeError('observer is passive')
        normal = measured.entanglement(result, regions=[[0, 2]], memory_bytes=MEMORY)
        observed = measured.entanglement(result, regions=[[0, 2]], memory_bytes=MEMORY, observer=failing_observer)
        self.assertEqual(normal, observed)


@unittest.skipUnless(importlib.util.find_spec('tenpy'), 'optional requirements-mps.txt')
class MPSMeasurementPublicControls(unittest.TestCase):
    def test_public_mes_preserves_state_checks_under_optimizer_refinement(self):
        from autotqft.dshworker import Worker, WorkerRefused
        from autotqft.realization import numerical_program as numerical
        from autotqft.realization.mps_test import OPTIONS
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root/'model.json'
            source.write_bytes(numerical.encoded(document('spin_half', shape=[2, 2])))
            policy = {'max_dimension': 32, 'max_cells': 8, 'max_runs': 1,
                      'memory_bytes': MEMORY, 'quality_tolerance': 1e-9}
            numerical.prepare_task(source, root/'input', policy)
            worker = Worker(root/'run', 'numerical-study', numerical_task=root/'input')
            call = lambda verb, **params: worker.dispatch('numerical-study.'+verb, params)
            experiment = call('create_experiment', method='dmrg', mps_options=OPTIONS, seed=0)
            self.assertEqual(call('run', experiment_id=experiment['experiment_id'])['status'], 'computed')
            entropies = []
            for tolerance in (1e-3, 1e-12):
                ref = call('measure', kind='mes', candidate_experiment_ids=[experiment['experiment_id']],
                    regions=[[0, 1]], mes_options={'starts': 2, 'seed': 7, 'tolerance': tolerance},
                    memory_bytes=MEMORY, reason='Check the same native state under optimizer refinement.')
                self.assertEqual(ref['status'], 'computed')
                result = json.loads(worker.numerical_session.resources[ref['resource']])['result']
                self.assertTrue(result['bases'])
                self.assertEqual(result['candidate_state_tolerance'], 1e-8)
                self.assertEqual(result['direct_purity_relative_tolerance'], 1e-8)
                entropies.append(result['minima'][0]['renyi2_nats'])
            self.assertAlmostEqual(*entropies, delta=1e-12)

    def test_public_mps_entropy_keeps_mixed_parity_diagnostic_through_history(self):
        from autotqft.dshworker import Worker, WorkerRefused
        from autotqft.realization import numerical_program as numerical
        from autotqft.realization.study_handoff import reopen_numerical, blind_history
        from autotqft.realization.mps_test import OPTIONS
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root/'model.json'
            source.write_bytes(numerical.encoded(document('spinless_fermion')))
            policy = {'max_dimension': 32, 'max_cells': 8, 'max_runs': 1,
                      'memory_bytes': MEMORY, 'quality_tolerance': 1e-8}
            numerical.prepare_task(source, root/'input', policy)
            worker = Worker(root/'run', 'numerical-study', numerical_task=root/'input')
            call = lambda verb, **params: worker.dispatch('numerical-study.'+verb, params)
            experiment_id = call('create_experiment', method='dmrg', mps_options=OPTIONS, seed=0)['experiment_id']
            self.assertEqual(call('run', experiment_id=experiment_id)['status'], 'computed')
            # Inject an inaccurate native state at the load boundary. The
            # numerical contractions, public persistence and readers are real;
            # this is not a claim that DMRG produced the injected state.
            column = np.zeros((16, 1), np.complex128)
            column[0, 0], column[14, 0] = .8, .6j
            trial, = from_columns(worker.numerical_session.document, column)
            expected = -.64*math.log(.64)-.36*math.log(.36)
            diagnostic = trial.bond_entanglement()
            self.assertAlmostEqual(diagnostic['entropy'][0], expected)
            self.assertIn('no physical fermion-parity check', diagnostic['scope'])
            summary = worker.numerical_session.runs[experiment_id]['summary']
            visible = call('read', resource=summary['resource'], json_path=['bond_entanglement', 'scope'])
            self.assertEqual(json.loads(visible['text']), diagnostic['scope'])
            with patch.object(mps, 'load_result', return_value=trial):
                ref = call('measure', experiment_id=experiment_id, kind='entanglement', regions=[[0], [0, 2]],
                    memory_bytes=MEMORY, reason='Physical versus diagnostic parity scope.')
            session = worker.numerical_session
            strict_data = json.loads(session.resources[ref['resource']])
            self.assertEqual(strict_data['result']['parity']['status'], 'mixed')
            self.assertIsNone(strict_data['result']['regions'][0]['entropy_nats'])
            samples = [{'measurement': ref['resource'], 'state_index': 1, 'region_index': i} for i in (0, 1)]
            options = dict(quantity='entropy_nats', comparison='region',
                correspondence='Two regions of the same parity-unresolved pure state.',
                reason='Preserve mathematical Schmidt diagnostics without physical entropy claims.')
            with patch.object(mps, 'load_result', side_effect=AssertionError('Comparison reads scalars only')):
                comparison = call('compare_measurements', samples=samples, **options)
            data = json.loads(session.resources[comparison['resource']])
            visible = call('read', resource=comparison['resource'],
                json_path=['result', 'families', 0, 'points', 0, 'diagnostic_value_nats'])
            self.assertAlmostEqual(json.loads(visible['text']), expected)
            points = [p for family in data['result']['families'] for p in family['points']]
            for point in points:
                self.assertEqual(point['status'], 'diagnostic_only_parity_mixed')
                self.assertIsNone(point['value_nats'])
                self.assertAlmostEqual(point['diagnostic_value_nats'], expected)
                self.assertEqual(point['diagnostic_source'], 'schmidt_diagnostic')
            # Preserve the exact older comparison layout, including its lost
            # diagnostic. A fresh analysis of the same measurement recovers it.
            import copy
            old = copy.deepcopy(data)
            for family in old['result']['families']:
                for point in family['points']:
                    point.pop('diagnostic_source')
                    point['diagnostic_value_nats'] = None
            old_ref = session.store('size-analyses/f0002.json', numerical.encoded(old))
            session.ledger['size_analyses'].append(old_ref)
            renyi = call('compare_measurements', samples=samples, **{**options, 'quantity': 'renyi2_nats'})
            for family in json.loads(session.resources[renyi['resource']])['result']['families']:
                self.assertFalse(family['complete_selected_values'])
                for point in family['points']:
                    self.assertEqual(point['status'], 'diagnostic_only_parity_mixed')
                    self.assertIsNone(point['value_nats'])
                    self.assertAlmostEqual(point['diagnostic_value_nats'], -math.log(.64**2+.36**2))
                    self.assertNotIn('state_error_allowance_nats', point)
            call('analyze', observations='Injected mixed-parity measurement is diagnostic only.',
                limitations='No solver accuracy claim from this consumer control.', next_questions='None for this control.')
            worker.checkpoint()
            reopened = reopen_numerical(worker.run_root, session.document)
            self.assertEqual(reopened['files'][ref['resource']], session.resources[ref['resource']])
            history = blind_history(reopened, session.document)
            numerical.prepare_task(source, root/'later-input', {**policy, 'max_runs': 0}, history=history)
            later = Worker(root/'later', 'numerical-study', numerical_task=root/'later-input')
            selected = json.loads(later.numerical_session.resources['history/s0001/'+ref['resource']])
            self.assertEqual(selected['result'], strict_data['result'])
            with patch.object(mps, 'load_result', side_effect=AssertionError('No native load from text history')):
                replay = later.dispatch('numerical-study.compare_measurements',
                    {**options, 'samples': [{**s, 'measurement': 'history/s0001/'+s['measurement']} for s in samples]})
                updated = json.loads(later.numerical_session.resources[replay['resource']])
                for family in updated['result']['families']:
                    for point in family['points']:
                        self.assertIsNone(point['value_nats'])
                        self.assertAlmostEqual(point['diagnostic_value_nats'], expected)
                later.dispatch('numerical-study.analyze', {'observations': 'Retained pure-state diagnostics.',
                    'limitations': 'No physical entropy claim.', 'next_questions': 'None in this regression.'})
                later.checkpoint()
                reopen_numerical(later.run_root, session.document)
            self.assertEqual(reopened['files'][old_ref['resource']], numerical.encoded(old))

    def test_public_regions_tee_mes_action_and_retained_history(self):
        from autotqft.dshworker import Worker, WorkerRefused
        from autotqft.realization import numerical_program as numerical
        from autotqft.realization.study_handoff import reopen_numerical, blind_history
        from autotqft.realization.mps_test import OPTIONS, add
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            doc = document('spin_half', shape=[2, 2])
            # A symmetry-breaking doublet is a negative control for inferring
            # intrinsic order from the mere existence of MES and a gap.
            doc['terms'], doc['domains'] = [], {}
            for i in range(4):
                add(doc, -1, [('z', i), ('z', (i+1) % 4)])
            source = root/'model.json'
            source.write_bytes(numerical.encoded(doc))
            policy = {'max_dimension': 32, 'max_cells': 8, 'max_runs': 2, 'memory_bytes': MEMORY, 'quality_tolerance': 1e-9}
            numerical.prepare_task(source, root/'input', policy)
            worker = Worker(root/'run', 'numerical-study', numerical_task=root/'input')
            call = lambda verb, **params: worker.dispatch('numerical-study.'+verb, params)
            space = next(iter(interpret(worker.numerical_session.document).spaces.values()))
            z = next(name for name in space.definitions if np.array_equal(
                np.asarray(space.matrix(name), np.float64), np.diag([.5, -.5])))
            selected = call('create_experiment', method='dmrg', mps_options=OPTIONS, seed=0)
            run = call('run', experiment_id=selected['experiment_id'])
            self.assertEqual(run['status'], 'computed')
            other = call('create_experiment', method='dmrg', mps_options=OPTIONS, seed=2)
            self.assertEqual(call('run', experiment_id=other['experiment_id'])['status'], 'computed')
            candidates = [selected['experiment_id'], other['experiment_id']]
            base = {'memory_bytes': MEMORY, 'reason': 'Qualify a finite physical MPS measurement.'}
            transitions = call('measure', **base, kind='products', candidate_experiment_ids=candidates,
                products=[{'operators': [{'factor_index': 0, 'operator': z}, {'factor_index': 2, 'operator': z}],
                           'connected_split': 1}])
            self.assertEqual(transitions['status'], 'computed')
            operators = [{'factor_index': i, 'operator': z} for i in (0, 2)]
            moments = call('measure', **base, kind='products', candidate_experiment_ids=candidates,
                           correlation_operators=operators)
            with patch.object(mps, 'load_result', side_effect=AssertionError('Saved candidate moments need no load')):
                for state in ({'q': 2}, {'state_index': 2}):
                    ref = call('analyze_correlations', **base, measurement=moments['resource'],
                               operators=operators, state=state, momenta=[[0., 0.]])
                    value = json.loads(worker.numerical_session.resources[ref['resource']])
                    self.assertAlmostEqual(value['result']['structure_factors'][0]['raw'], .5, places=12)
                    self.assertEqual([r['plan'] for r in value['source_context']['source_frames']], candidates)
                    self.assertEqual(value['source_context']['selected_state'], state)
                    self.assertNotIn('source_run', value['source_context'])
            for kind, args in [('entanglement', {'regions': [[0, 2]]}),
                               ('tee', {'regions': [[0], [1], [2]], 'construction': 'kitaev_preskill'})]:
                self.assertEqual(call('measure', experiment_id=selected['experiment_id'], **base, kind=kind, **args)['status'], 'computed')
            mes = call('measure', **base, kind='mes', candidate_experiment_ids=candidates, regions=[[0, 2]],
                       boundary_cycle=[1, 0], mes_options={'starts': 8, 'seed': 3})
            self.assertEqual(mes['status'], 'computed')
            second = call('measure', **base, kind='mes', candidate_experiment_ids=candidates, regions=[[0, 1]],
                          boundary_cycle=[0, 1], mes_options={'starts': 8, 'seed': 4})
            selections = [{'measurement': row['resource'], 'basis_index': 0, 'column_order': [0, 1]} for row in (mes, second)]
            with patch.object(mps, 'load_result', side_effect=AssertionError('Retained metric needs no MPS load')), \
                 patch('tenpy.networks.mps.MPS.overlap', side_effect=AssertionError('No repeated Gram contractions')):
                overlap = call('measure', **base, kind='modular_s', mes_bases=selections)
                relaxed = call('measure', **base, kind='modular_s', mes_bases=selections, overlap_tolerance=.1)
                first = json.loads(worker.numerical_session.resources[overlap['resource']])['result']
                second_overlap = json.loads(worker.numerical_session.resources[relaxed['resource']])['result']
                self.assertEqual(first['raw_overlap'], second_overlap['raw_overlap'])
                with self.assertRaisesRegex(WorkerRefused, 'overlap_tolerance'):
                    call('measure', **base, kind='modular_s', mes_bases=selections, tolerance=.1)
            self.assertEqual(overlap['status'], 'computed')
            self.assertEqual(overlap['resource_estimate']['retained_state_load_bytes'], 0)
            with patch.object(mps, 'load_result', side_effect=AssertionError('Cut comparisons use retained matrices')):
                permuted = call('measure', **base, kind='modular_s',
                    mes_bases=[{**selection, 'column_order': [1, 0]} for selection in selections])
                compared = call('compare_measurements', quantity='modular_s', comparison='size', tolerance=1e-8,
                    samples=[{'measurement': overlap['resource']}, {'measurement': permuted['resource'],
                        'basis_column_orders': [[1, 0], [1, 0]]}],
                    correspondence='Same measured rays with explicitly reversed order in both cuts.',
                    reason='A zero anchor remains unresolved after native-MPS retained-data comparison.')
            comparison = json.loads(worker.numerical_session.resources[compared['resource']])['result']
            self.assertIsNone(comparison['within_tolerance'])
            self.assertEqual(comparison['comparisons_to_first'][0]['status'], 'unresolved_overlap_anchor')
            self.assertEqual(len(comparison['geometry']['points']), 1)
            with patch.object(mps, 'load_result', side_effect=AssertionError('Refinement reuses physical candidate metrics')):
                refined = call('compare_measurements', quantity='modular_s', comparison='refinement', tolerance=1e-8,
                    samples=[{'measurement': overlap['resource']}, {'measurement': permuted['resource']}],
                    correspondence='Match both cuts using their retained physical MPS overlaps.',
                    reason='A matched source does not resolve a vanishing overlap anchor.')
            refinement = json.loads(worker.numerical_session.resources[refined['resource']])['result']
            self.assertIsNone(refinement['within_tolerance'])
            self.assertEqual(refinement['status'], 'unresolved_overlap_anchor')
            self.assertTrue(all(row['status'] == 'aligned' for row in refinement['frame_comparisons']))
            self.assertEqual([row['candidate_column_order'] for row in refinement['frame_comparisons']], [[1, 0]]*2)
            action = call('measure', **base, kind='mapping_class',
                mes_bases=selections[:1],
                action=[{'factor_permutation': [0, 1, 2, 3]}], mapping_class='identity', cycle_action=[[1, 0], [0, 1]],
                framing='identity with no phase')
            self.assertEqual(action['status'], 'computed')
            call('analyze', observations='Finite MPS contractions received.', limitations='No phase or candidate completeness claim.', next_questions='Refine the physical evidence as needed.')
            worker.checkpoint()
            reopened = reopen_numerical(worker.run_root, worker.numerical_session.document)
            history = blind_history(reopened, worker.numerical_session.document)
            numerical.prepare_task(source, root/'text-input', {**policy, 'max_runs': 0}, history=history)
            text_only = Worker(root/'text-run', 'numerical-study', numerical_task=root/'text-input')
            with patch.object(mps, 'load_result', side_effect=AssertionError('No tensors in text-only history')), \
                 patch('tenpy.networks.mps.MPS.overlap', side_effect=AssertionError('No new Gram contractions')):
                reused = text_only.dispatch('numerical-study.measure', dict(base, kind='modular_s',
                    mes_bases=[{**s, 'measurement': 'history/s0001/'+s['measurement']} for s in selections]))
                original = json.loads(worker.numerical_session.resources[overlap['resource']])['result']
                actual = json.loads(text_only.numerical_session.resources[reused['resource']])['result']
                self.assertEqual(actual, original)
                text_only.dispatch('numerical-study.analyze', {'observations': 'Original MES matrices reused.',
                    'limitations': 'No state tensors supplied.', 'next_questions': 'None for this control.'})
                text_only.checkpoint()
                reopen_numerical(text_only.run_root, text_only.numerical_session.document)
            numerical.prepare_task(source, root/'next-input', {**policy, 'max_runs': 0}, history=history, history_run=worker.run_root)
            restored = Worker(root/'next', 'numerical-study', numerical_task=root/'next-input')
            args = dict(base, kind='mapping_class',
                mes_bases=[{'measurement': 'history/s0001/'+mes['resource'], 'basis_index': 0, 'column_order': [0, 1]}],
                action=[{'factor_permutation': [0, 1, 2, 3]}], mapping_class='identity', cycle_action=[[1, 0], [0, 1]], framing='same identity')
            with patch.object(mps, 'solve', side_effect=AssertionError('Completed measurements do not rerun DMRG')):
                self.assertEqual(restored.dispatch('numerical-study.measure', args)['status'], 'computed')
                historical = restored.dispatch('numerical-study.measure', dict(
                    base, kind='products', candidate_experiment_ids=['history/s0001/'+p for p in candidates],
                    products=[{'operators': [{'factor_index': 0, 'operator': z}]}]))
                self.assertEqual(historical['status'], 'computed')
            restored.dispatch('numerical-study.analyze', {'observations': 'Original candidates and MES reused.', 'limitations': 'No new states.', 'next_questions': 'None for this control.'})
            restored.checkpoint()
            reopen_numerical(restored.run_root, restored.numerical_session.document)


if __name__ == '__main__':
    unittest.main()
