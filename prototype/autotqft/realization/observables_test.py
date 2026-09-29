"""Analytic local, entanglement and fermionic-partition controls."""

from dataclasses import replace
import math
from pathlib import Path
import unittest
from unittest.mock import patch
import numpy as np
from autotqft.lattice.expressions import load
from autotqft.lattice.model import interpret
from autotqft.realization import observables as obs, dense_reference as dense, spectral_window

ROOT = Path(__file__).resolve().parents[3]
EXAMPLES = ROOT / "harness/contracts/examples/lattice-v2"
SCREEN_POLICY = {"multiplet_ratio_max": 0.1}


def two_spins():
    document = load(EXAMPLES / "binary-cell.json")
    document["instance"]["shape"] = [1, 1]
    document["local_spaces"]["Q"]["operators"] = {
        "Z": {"matrix": [[1, 0], [0, -1]]}, "X": {"matrix": [[0, 1], [1, 0]]}}
    document["terms"] = [{"id": "zz", "domain": "cells", "coefficient": -1,
                          "operators": [["Q", "Z", "a"], ["Q", "Z", "b"]]}]
    return document



class ObservablesTest(unittest.TestCase):
    def test_structure_factors_are_invariant_under_large_exact_origin_shifts(self):
        from types import SimpleNamespace
        from autotqft.realization.ed_qualification import _document
        document = _document(1, [])
        document['instance']['shape'] = [3]
        state = np.zeros((8, 1), np.float64)
        state[[0, 7], 0] = 1/math.sqrt(2)
        operators = [{'factor_index': i, 'operator': 'Z'} for i in range(3)]
        products = obs.correlation_products(operators)
        answers = []
        for origin in (0, 10**16, -10**20):
            document['lattice']['origin'] = [origin]
            model = interpret(document)
            measurement = {'status': 'computed', 'request': {'kind': 'products', 'products': products},
                'result': obs.product_diagnostics(SimpleNamespace(model=model, states=state), [1],
                                                  products=products, memory_bytes=2**28)}
            answer = obs.correlation_analysis(model, measurement, operators=operators,
                state={'state_index': 1}, momenta=[[0.], [1/3], [.173]])
            self.assertEqual(answer['status'], 'computed')
            answers.append(answer['structure_factors'])
        self.assertEqual(answers[0], answers[1])
        self.assertEqual(answers[0], answers[2])
        self.assertAlmostEqual(answers[0][0]['raw'], 3., places=14)
        self.assertAlmostEqual(answers[0][1]['raw'], 0., places=14)

    def test_complex_hermitian_moments_scale_with_their_own_operator_degree(self):
        from copy import deepcopy
        from types import SimpleNamespace
        from autotqft.realization.ed_qualification import _document
        document = _document(1, [])
        document['instance']['shape'] = [3]
        rng = np.random.default_rng(2891)
        column = rng.normal(size=(8, 1))+1j*rng.normal(size=(8, 1))
        column /= np.linalg.norm(column)
        operators = [{'factor_index': i, 'operator': 'scaled_y'} for i in range(3)]
        products = obs.correlation_products(operators)
        baseline = None
        for numerator, denominator in ((1, 1), (1, 10**6), (-10**6, 1)):
            scale = numerator/denominator
            document['local_spaces']['Q']['operators']['scaled_y'] = {'matrix': [
                [0, {'complex': [0, {'rational': [-numerator, denominator]}]}],
                [{'complex': [0, {'rational': [numerator, denominator]}]}, 0]]}
            model = interpret(document)
            measurement = {'status': 'computed', 'request': {'kind': 'products', 'products': products},
                'result': obs.product_diagnostics(SimpleNamespace(model=model, states=column), [1],
                                                  products=products, memory_bytes=2**28)}
            answer = obs.correlation_analysis(model, measurement, operators=operators,
                state={'state_index': 1}, momenta=[[0.], [.173]])
            self.assertEqual(answer['status'], 'computed')
            self.assertTrue(all(row['status'] == 'computed' for row in answer['structure_factors']))
            if baseline is None:
                baseline = answer
            np.testing.assert_allclose(np.asarray(answer['means']['real'])/scale,
                                       baseline['means']['real'], atol=3e-15)
            for found, reference in zip(answer['structure_factors'], baseline['structure_factors']):
                for field in ('raw', 'connected', 'mean_field'):
                    self.assertAlmostEqual(found[field]/scale**2, reference[field], places=13)
            broken = deepcopy(measurement)
            broken['result']['products'][0]['prefixes'][0]['column_expectations']['imaginary'][0] += 1e-5*abs(scale)
            self.assertEqual(obs.correlation_analysis(model, broken, operators=operators,
                state={'state_index': 1}, momenta=[[0.]])['reason'], 'inconsistent_even_hermitian_moments')

    def test_ordered_product_reuse_preserves_budget_and_full_matrix_elements(self):
        from types import SimpleNamespace
        from autotqft.realization import matrix_free
        model = interpret(two_spins())
        states = np.linalg.qr(np.random.default_rng(4851).normal(size=(4, 4)))[0]
        frame = SimpleNamespace(model=model, states=states)
        z = {'factor_index': 0, 'operator': 'Z'}
        x = {'factor_index': 0, 'operator': 'X'}
        products = [{'operators': word, 'connected_split': 1}
                    for word in ([z, z], [z, x], [x, z], [x, x])]
        allocation = obs.storage_estimate(model, [1, 4], 'products', frame_bytes=states.nbytes,
                                          products=products)['estimated_peak_bytes']
        with patch.object(matrix_free, 'compile_operator', wraps=matrix_free.compile_operator) as compiler:
            answer = obs.product_diagnostics(frame, [1, 4], products=products, memory_bytes=allocation)
        self.assertEqual(compiler.call_count, 6)
        with patch.object(obs, 'product_cache_capacity', return_value=0):
            uncached = obs.product_diagnostics(frame, [1, 4], products=products, memory_bytes=allocation)
        self.assertEqual(answer, uncached)
        local = {'Z': np.diag([1., -1.]), 'X': np.array([[0., 1.], [1., 0.]])}
        for row, product in zip(answer['products'], products):
            a, b = (np.kron(local[o['operator']], np.eye(2)) for o in product['operators'])
            np.testing.assert_allclose(obs.matrix_from_record(row['prefixes'][1]['projected_matrix']),
                                       states.T @ a @ b @ states, atol=2e-15)

    def test_structure_factors_match_full_operators_in_all_finite_spaces(self):
        from types import SimpleNamespace
        from autotqft.realization.conserved_sectors_test import model_for
        rng = np.random.default_rng(27811)
        for family in ('spinless_fermion', 'spinful_fermion', 'hardcore_boson', 'boson',
                       'spin_half', 'spin_one', 'spin_three_half', 'spin'):
            with self.subTest(family=family):
                document, _ = model_for(family, twice_spin=4)
                model = interpret(document)
                name = 'y' if family == 'spin' or family.startswith('spin_') else 'nu' if family == 'spinful_fermion' else 'n'
                operators = [{'factor_index': i, 'operator': name} for i in range(len(model.assignment))]
                states = np.linalg.qr(rng.normal(size=(model.dimension, 2))+1j*rng.normal(size=(model.dimension, 2)))[0]
                frame = SimpleNamespace(model=model, states=states)
                products = obs.correlation_products(operators)
                measured = {'status': 'computed', 'request': {'kind': 'products', 'products': products},
                    'result': obs.product_diagnostics(frame, [1, 2], products=products, memory_bytes=2**29)}
                full = []
                for chosen in range(len(operators)):
                    matrix = np.ones((1, 1), np.complex128)
                    for i, s in enumerate(model.assignment):
                        local = np.asarray(model.spaces[s].matrix(name), np.complex128) if i == chosen else np.eye(model.spaces[s].dimension)
                        matrix = np.kron(matrix, local)
                    full.append(matrix)
                fractions = [0.173]*model.geometry.dimension
                k = 2*np.pi*np.linalg.solve(np.asarray(model.geometry.vectors, np.float64), fractions)
                positions = [np.asarray(model.geometry.position(*f), np.float64) for f in model.geometry.factors]
                fourier = sum(np.exp(1j*np.dot(k, r))*m for r, m in zip(positions, full))
                for state, selected in (({'state_index': 2}, states[:, 1:2]), ({'q': 2}, states)):
                    answer = obs.correlation_analysis(model, measured, operators=operators, state=state, momenta=[fractions])
                    row, = answer['structure_factors']
                    norm = len(operators)*selected.shape[1]
                    raw = np.linalg.norm(fourier @ selected, 'fro')**2/norm
                    mean = np.trace(selected.conj().T @ fourier @ selected)/selected.shape[1]
                    self.assertAlmostEqual(row['raw'], raw, places=12)
                    self.assertAlmostEqual(row['connected'], raw-abs(mean)**2/len(operators), places=12)
                    self.assertEqual(row['status'], 'computed')

    def test_second_moment_is_conditional_and_not_an_exponential_length(self):
        from itertools import product
        from autotqft.realization.ed_qualification import _document
        doc = _document(1, [])
        doc['instance']['shape'] = [8]
        doc['lattice']['vectors'] = [[2]]
        model = interpret(doc)
        operators = [{'factor_index': i, 'operator': 'Z'} for i in range(8)]
        words = obs.correlation_products(operators)
        # Exact classical Ising-ring trace, independent of the quantum product
        # implementation. Its zero-field covariance supplies an analytic
        # second-moment reference, not a quantum ground-state benchmark.
        configurations = np.asarray(list(product((-1., 1.), repeat=8)), np.float64)
        coupling = .4
        weights = np.exp(coupling*np.sum(configurations*np.roll(configurations, -1, axis=1), axis=1))
        weights /= np.sum(weights)
        values = [np.sum(weights*np.prod(configurations[:, [o['factor_index'] for o in p['operators']]], axis=1)) for p in words]
        measured = {'status': 'computed', 'method': 'finite_mps', 'request': {'kind': 'products', 'products': words},
                    'result': {'expectations': obs.matrix_record(np.asarray(values, np.float64)[:, None])}}
        options = dict(operators=operators, state={'state_index': 1}, momenta=[[0.], [.125]],
                       second_moment={'peak': [0.], 'axes': [0], 'channel': 'connected',
                           'assumptions': 'A complete uniform periodic Ising-ring covariance and a smooth zero-momentum peak.'})
        answer = obs.correlation_analysis(model, measured, **options)
        length, = answer['second_moments']
        t = math.tanh(coupling)
        self.assertAlmostEqual(length['xi'], 2*math.sqrt(t)/(1-t), places=12)
        self.assertGreater(abs(length['xi']+2/math.log(t)), .05)
        self.assertEqual(length['status'], 'conditional_finite_estimate')
        self.assertIsNone(answer['thermodynamic_correlation_length'])
        # OBC still permits a finite Fourier sum, but not this periodic ratio.
        doc['instance']['periodic'] = [False]
        open_result = obs.correlation_analysis(interpret(doc), measured, **options)
        self.assertEqual(open_result['structure_factors'][0]['status'], 'computed')
        self.assertIsNone(open_result['second_moments'][0]['xi'])
        options['operators'] = operators[:-1]
        masked = obs.correlation_analysis(model, measured, **options)
        self.assertIsNone(masked['second_moments'][0]['xi'])
        options['operators'] = operators
        options['second_moment']['peak'] = [.1]
        self.assertEqual(obs.correlation_analysis(model, measured, **options)['second_moments'][0]['reason'],
                         'peak_not_on_finite_periodic_momentum_grid')

    def test_correlation_projector_charge_constraints_and_incomplete_moments(self):
        from copy import deepcopy
        from types import SimpleNamespace
        from autotqft.realization.ed_qualification import _document
        doc = _document(1, [])
        doc['instance']['shape'] = [4]
        model = interpret(doc)
        operators = [{'factor_index': i, 'operator': 'Z'} for i in range(4)]
        states = np.eye(16, dtype=np.float64)[:, [5, 10]]  # two Neel product states
        products = obs.correlation_products(operators)
        measured = {'status': 'computed', 'request': {'kind': 'products', 'products': products},
            'result': obs.product_diagnostics(SimpleNamespace(model=model, states=states), [1, 2], products=products, memory_bytes=2**29)}
        options = dict(operators=operators, momenta=[[0.], [.5]], second_moment={'peak': [0.], 'axes': [0],
            'channel': 'connected', 'assumptions': 'Test a proposed zero-momentum channel; retain the fixed-charge obstruction.'})
        pure = obs.correlation_analysis(model, measured, state={'state_index': 1}, **options)
        ensemble = obs.correlation_analysis(model, measured, state={'q': 2}, **options)
        self.assertEqual(pure['structure_factors'][1]['raw'], 4.)
        self.assertEqual(pure['structure_factors'][1]['connected'], 0.)
        self.assertEqual(ensemble['structure_factors'][1]['connected'], 4.)
        self.assertIsNone(ensemble['second_moments'][0]['xi'])
        self.assertIn('not_resolved_positive', ensemble['second_moments'][0]['reason'])
        broken = deepcopy(measured)
        broken['result']['products'] = broken['result']['products'][:-1]
        incomplete = obs.correlation_analysis(model, broken, state={'q': 2}, **options)
        self.assertEqual(incomplete['status'], 'unavailable')
        self.assertEqual(incomplete['missing_products'], [products[-1]])
        broken = deepcopy(measured)
        broken['result']['products'][4]['prefixes'][-1]['mean_over_subspace']['imaginary'] = .01
        self.assertEqual(obs.correlation_analysis(model, broken, state={'q': 2}, **options)['reason'],
                         'inconsistent_even_hermitian_moments')
        # Reversing words is allowed only because these selected onsite
        # channels are even, Hermitian and on distinct factors.
        reverse = deepcopy(measured)
        for row in reverse['result']['products']:
            row['operators'].reverse()
        self.assertEqual(obs.correlation_analysis(model, reverse, state={'q': 2}, **options)['structure_factors'],
                         ensemble['structure_factors'])
        from autotqft.lattice.operators import standard_local_space
        fermion = deepcopy(doc)
        fermion['local_spaces']['Q'] = standard_local_space('spinless_fermion')
        fermion['local_spaces']['Q']['operators']['majorana'] = {'matrix': [[0, 1], [1, 0]]}
        for name in ('majorana', 'a'):
            with self.assertRaisesRegex(ValueError, 'Hermitian and parity even'):
                obs.correlation_analysis(interpret(fermion), measured,
                    **{**options, 'operators': [{'factor_index': 0, 'operator': name}], 'state': {'q': 2}})

    def test_compressed_schmidt_reorders_unequal_graded_local_spaces(self):
        from itertools import product
        from types import SimpleNamespace
        from autotqft.lattice.operators import standard_local_space
        from autotqft.realization.ed_qualification import _document
        from autotqft.realization import topological_observables as topo
        document = _document(4, [])
        document['local_spaces'] = {name: standard_local_space(kind) for name, kind in (
            ('F', 'spinless_fermion'), ('S', 'spin_one'), ('D', 'spinful_fermion'))}
        document['assignment'] = dict(zip(document['assignment'], ['F', 'S', 'D', 'F']))
        model = interpret(document)
        spaces = [model.spaces[s] for s in model.assignment]
        rows = np.array([i for i, digits in enumerate(product(*(range(s.dimension) for s in spaces)))
            if math.prod(s.parities[d] for s, d in zip(spaces, digits)) == 1], np.int64)[::2]
        rng = np.random.default_rng(143917)
        states = np.linalg.qr(rng.normal(size=(len(rows), 3))+1j*rng.normal(size=(len(rows), 3)))[0]
        full = np.zeros((model.dimension, 3), np.complex128); full[rows] = states
        common = dict(model=model, energies=np.zeros(3), quality={'tolerance': 1e-10})
        compact = SimpleNamespace(states=states, physical_indices=rows, **common)
        complete = SimpleNamespace(states=full, **common)
        for region in ([1], [0, 2], [1, 3]):
            blocks, _ = obs.compressed_subsystem_blocks(model, states, rows, region, memory_bytes=2**29)
            expected = obs.subsystem_columns(model, full, region)
            for column in range(3):
                a = obs.schmidt_block_data([b[:, :, column] for b in blocks], tolerance=1e-10)
                b = obs.schmidt_data(expected[:, :, column], tolerance=1e-10)
                self.assertAlmostEqual(a['entropy_nats'], b['entropy_nats'], places=12)
                self.assertAlmostEqual(a['purity'], b['purity'], places=12)
            a = topo.PurityFunctional(compact, 3, region, memory_bytes=2**29)
            b = topo.PurityFunctional(complete, 3, region, memory_bytes=2**29)
            # Blocks may trace opposite Schmidt sides independently. Their
            # quartic coefficient tensors need not be componentwise equal;
            # the physical purity functional and its gradient must agree.
            for _ in range(5):
                x = rng.normal(size=6)
                av, ag = a.value_gradient(x)
                bv, bg = b.value_gradient(x)
                self.assertAlmostEqual(av, bv, places=12)
                np.testing.assert_allclose(ag, bg, atol=2e-13)
                c = x[:3]+1j*x[3:]; c /= np.linalg.norm(c)
                self.assertAlmostEqual(a.direct(c), b.direct(c), places=12)
        # A Schmidt coordinate reshape does not authorize an unequal-space
        # permutation as a physical symmetry action.
        with self.assertRaises(ValueError):
            obs.factor_permutation_indices(model, rows, [1, 0, 2, 3])

    def test_compressed_spatial_actions_match_full_graded_actions_in_all_finite_spaces(self):
        from autotqft.realization.conserved_sectors_test import model_for
        from autotqft.realization import topological_observables as topo
        from autotqft.realization.dense_reference import ReferenceUnavailable
        rng = np.random.default_rng(106901)
        for family in ['spinless_fermion', 'spinful_fermion', 'hardcore_boson', 'boson',
                       'spin_half', 'spin_one', 'spin_three_half', 'spin']:
            with self.subTest(family=family):
                document, _ = model_for(family, twice_spin=4)
                model = interpret(document)
                rows = np.sort(rng.choice(model.dimension, min(11, model.dimension), replace=False)).astype(np.int64)
                states = np.linalg.qr(rng.normal(size=(len(rows), 3))+1j*rng.normal(size=(len(rows), 3)))[0]
                full = np.zeros((model.dimension, 3), np.complex128); full[rows] = states
                operations = [{'factor_permutation': [2, 0, 1]}, {'factor_permutation': [1, 0, 2]}]
                changed, destination = obs.compressed_unitary_action(model, states, rows, operations, memory_bytes=2**29)
                expected = obs.unitary_action(model, full, operations, memory_bytes=2**29)
                restored = np.zeros_like(full); restored[destination] = changed
                np.testing.assert_array_equal(restored, expected)
                (a, b), union = obs.align_physical_frames([states, changed],
                    [rows.astype(np.uint64), destination], memory_bytes=2**29)
                self.assertEqual(union.dtype, np.dtype('int64'))
                small = topo.mapping_class_matrix(a, b)
                large = topo.mapping_class_matrix(full, expected)
                np.testing.assert_allclose(obs.matrix_from_record(small['matrix']), obs.matrix_from_record(large['matrix']), atol=1e-14)
                self.assertAlmostEqual(small['leakage_frobenius'], large['leakage_frobenius'], places=13)
                self.assertGreater(small['leakage_frobenius'], .1)
                np.testing.assert_array_equal(full[rows], states)
                changed_small, destination_small = obs.compressed_unitary_action(model, states, rows, operations, memory_bytes=1)
                np.testing.assert_array_equal(changed_small, changed)
                np.testing.assert_array_equal(destination_small, destination)

    def test_compressed_spatial_action_keeps_fermion_exchange_sign_without_ambient_allocation(self):
        from autotqft.realization.ed_size_controls import translated_chain
        document = translated_chain('fermion_massive', 4)
        document['instance']['shape'] = [40]
        model = interpret(document)
        rows = np.array([3, 5], np.int64)
        states = np.eye(2, dtype=np.float64)
        order = list(range(40)); order[-2:] = order[-2:][::-1]
        changed, destination = obs.compressed_unitary_action(model, states, rows,
            [{'factor_permutation': order}], memory_bytes=2**29)
        np.testing.assert_array_equal(destination, [3, 6])
        np.testing.assert_array_equal(changed, np.diag([-1., 1.]))
        self.assertEqual(changed.dtype, np.dtype('float64'))

    def test_sparse_charge_measurement_estimates_use_the_retained_coordinates(self):
        from types import SimpleNamespace
        from unittest.mock import patch
        from autotqft.realization import conserved_sectors as cs
        from autotqft.realization.ed_size_controls import translated_chain

        document = translated_chain('fermion_massive', 4)
        document['instance']['shape'] = [32]
        document['terms'], document['domains'] = [], {}
        model = interpret(document)
        sector = {'charges': [{'kind': 'sum', 'local_values': [[0, 2**i] for i in range(32)]}], 'label': [0]}
        frame = SimpleNamespace(model=model, states=np.ones((1, 1), np.float64),
            physical_indices=np.array([0], np.int64), energies=np.zeros(1), quality={'tolerance': 1e-12})
        with patch.object(cs, 'schmidt_dimensions',
                          side_effect=AssertionError('A one-coordinate measurement must not enumerate unselected sectors.')):
            for kind in ('entanglement', 'tee', 'mes'):
                cuts = [[0], [1], [2]] if kind == 'tee' else [[1]]
                estimate = obs.storage_estimate(model, [1], kind, frame_bytes=16,
                    coordinate_count=1, sector=sector, regions=cuts, memory_bytes=1)
                self.assertLess(estimate['estimated_peak_bytes'], 256*2**20)
            measured = obs.ordinary_entanglement(frame, [1], regions=[[1]], memory_bytes=1)
        self.assertEqual(measured['regions'][0]['states'][0]['status'], 'computed')
        self.assertAlmostEqual(measured['regions'][0]['states'][0]['entropy_nats'], 0., places=13)

    def test_schmidt_charge_cost_matches_actual_blocks_and_admits_sparse_mes(self):
        from autotqft.realization import conserved_sectors as cs, matrix_free
        from autotqft.realization.conserved_sectors_test import model_for
        for family in ['spinless_fermion', 'spinful_fermion', 'hardcore_boson', 'boson',
                       'spin_half', 'spin_one', 'spin_three_half', 'spin']:
            document, charges = model_for(family, twice_spin=4)
            model = interpret(document)
            operator = matrix_free.compile_hamiltonian(document, memory_bytes=2**29)
            for label, rows in cs.partition(operator, charges, memory_bytes=2**29)['sectors'].items():
                selection = {'charges': charges, 'label': list(label)}
                actual, _ = obs.compressed_subsystem_blocks(model, np.ones((len(rows), 1)), rows, [0, 2], memory_bytes=2**29)
                counted = cs.schmidt_dimensions(operator.dimensions, selection, [0, 2], memory_bytes=2**29)
                self.assertEqual(sorted(b.shape[:2] for b in actual),
                    sorted((b['left_dimension'], b['right_dimension']) for b in counted['blocks']))
                self.assertEqual(counted['coefficient_elements'], len(rows))
        # A physical 40-site, five-particle sector has 658,008 coordinates;
        # its Schmidt blocks do not form a dense 2^20 by 2^20 matrix.
        from autotqft.realization.ed_size_controls import translated_chain
        document = translated_chain('fermion_massive', 4)
        document['instance']['shape'] = [40]
        model = interpret(document)
        selection = {'charges': [{'kind': 'sum', 'local_values': [[0, 1]]*40}], 'label': [5]}
        n = math.comb(40, 5)
        options = dict(frame_bytes=16*n*6, coordinate_count=n, regions=[list(range(20))])
        old = obs.storage_estimate(model, [4], 'mes', **options)
        new = obs.storage_estimate(model, [4], 'mes', sector=selection, memory_bytes=4*2**30, **options)
        self.assertGreater(old['estimated_peak_bytes'], 32_000_000_000)
        self.assertLess(new['estimated_peak_bytes'], 4*2**30)

    def test_full_region_preflight_covers_the_executed_transition_workspace(self):
        from types import SimpleNamespace
        document = two_spins()
        document['instance']['shape'] = [3, 3]
        model = interpret(document)
        # Six retained columns, four observed states, as in the real 3x3
        # requests. Product representatives have an independent local witness.
        for dtype in (np.float64, np.complex128):
            states = np.zeros((model.dimension, 6), dtype=dtype)
            states[np.arange(4) << 16, np.arange(4)] = 1
            states[[1, 2], [4, 5]] = 1
            frame = SimpleNamespace(model=model, states=states, quality={'tolerance': 1e-10})
            estimate = obs.storage_estimate(model, [4], 'local_regions',
                frame_bytes=states.nbytes, regions=[[0], [1]])
            self.assertLess(estimate['estimated_peak_bytes'], 512_000_000)
            result = obs.region_distinguishability(frame, [4], regions=[[0], [1]],
                memory_bytes=estimate['estimated_peak_bytes'])
            for row in result['regions']:
                self.assertAlmostEqual(row['witness_scalar_deviation'], 1., places=13)
            self.assertEqual(states.dtype, np.dtype(dtype))

    def test_region_transition_algebra_detects_ghz_coherence_and_code_distance(self):
        from types import SimpleNamespace
        from autotqft.realization.ed_qualification import _document
        states = np.zeros((8, 2), np.float64)
        states[[0, 7], 0] = 1/np.sqrt(2)
        states[0, 1], states[7, 1] = 1/np.sqrt(2), -1/np.sqrt(2)
        frame = SimpleNamespace(model=interpret(_document(3, [])), states=states, quality={'tolerance': 1e-10})
        rho = obs.region_density_matrices(frame, 2, [0], memory_bytes=2**29)
        np.testing.assert_allclose(rho[0, 0], rho[1, 1], atol=1e-15)
        record = obs.region_distinguishability(frame, [1, 2], regions=[[0]], memory_bytes=2**29)
        self.assertFalse(record['regions'][0]['informative'])
        self.assertAlmostEqual(record['regions'][1]['witness_scalar_deviation'], 1., places=13)
        # The [[4,2,2]] stabilizer space hides every one-site operator but
        # admits two-site logical operators. No ED or model-specific path.
        states = np.zeros((16, 4), np.complex128)
        for i, row in enumerate((0, 3, 5, 6)):
            states[[row, 15-row], i] = 1/np.sqrt(2)
        frame = SimpleNamespace(model=interpret(_document(4, [])), states=states, quality={'tolerance': 1e-10})
        cuts = [[0], [1], [2], [3], [0, 1]]
        records = obs.region_distinguishability(frame, [4], regions=cuts, memory_bytes=2**29)['regions']
        self.assertLess(max(r['all_unit_norm_local_operators_upper_estimate'] for r in records[:4]), 1e-13)
        self.assertGreater(records[-1]['witness_scalar_deviation'], .9)
        u = np.linalg.qr(np.random.default_rng(82).normal(size=(4, 4))+1j*np.random.default_rng(83).normal(size=(4, 4)))[0]
        frame.states = states@u
        rotated = obs.region_distinguishability(frame, [4], regions=cuts, memory_bytes=2**29)['regions']
        np.testing.assert_allclose([r['all_unit_norm_local_operators_upper_estimate'] for r in rotated],
                                   [r['all_unit_norm_local_operators_upper_estimate'] for r in records], atol=1e-13)
        witness = obs.matrix_from_record(rotated[-1]['witness_operator'])
        direct = frame.states.conj().T @ np.kron(witness, np.eye(4)) @ frame.states
        direct -= np.trace(direct)*np.eye(4)/4
        np.testing.assert_allclose(direct, obs.matrix_from_record(rotated[-1]['witness_projected_deviation']), atol=1e-13)
        self.assertLessEqual(np.linalg.norm(direct, 2), rotated[-1]['all_unit_norm_local_operators_upper_estimate']+1e-13)

    def test_region_algebra_preserves_fermion_parity_and_compressed_coordinates(self):
        from types import SimpleNamespace
        from autotqft.realization.ed_size_controls import translated_chain
        states = np.zeros((8, 2), np.complex128)
        states[[0, 6], 0] = 1/np.sqrt(2)
        states[[2, 4], 1] = 1/np.sqrt(2)
        frame = SimpleNamespace(model=interpret(translated_chain('fermion_massive', 3)), states=states, quality={'tolerance': 1e-10})
        cuts = [[0], [0, 1], [0, 2]]
        expected = obs.region_distinguishability(frame, [2], regions=cuts, memory_bytes=2**29)['regions']
        self.assertLess(expected[0]['all_unit_norm_local_operators_upper_estimate'], 1e-13)
        self.assertGreater(expected[1]['witness_scalar_deviation'], .9)
        frame.physical_indices = np.array([0, 2, 4, 6], np.int64)
        frame.states = states[frame.physical_indices]
        actual = obs.region_distinguishability(frame, [2], regions=cuts, memory_bytes=2**29)['regions']
        np.testing.assert_allclose([r['all_unit_norm_local_operators_upper_estimate'] for r in actual],
                                   [r['all_unit_norm_local_operators_upper_estimate'] for r in expected], atol=1e-13)

    def test_local_witness_stays_even_after_normalizing_small_svd_components(self):
        from types import SimpleNamespace
        from autotqft.realization.ed_size_controls import translated_chain
        model = interpret(translated_chain('fermion_massive', 4))
        indices = np.array([i for i in range(16) if i.bit_count() == 2], np.int64)
        parity = np.array([1, -1, -1, 1])
        rng = np.random.default_rng(3)
        for complex_values in (False, True):
            raw = rng.normal(size=(len(indices), 3))
            if complex_values:
                raw = raw + 1j*rng.normal(size=raw.shape)
            full = np.zeros((16, 3), dtype=raw.dtype)
            full[indices] = np.linalg.qr(raw)[0]
            for compressed in (False, True):
                frame = SimpleNamespace(model=model, states=full[indices] if compressed else full,
                                        quality={'tolerance': 1e-10})
                if compressed:
                    frame.physical_indices = indices
                records = obs.region_distinguishability(frame, [3], regions=[[0, 1], [0, 2]],
                                                       memory_bytes=2**29)['regions']
                for row in records:
                    with self.subTest(complex=complex_values, compressed=compressed,
                                      region=row['factor_indices']):
                        operator = obs.matrix_from_record(row['witness_operator'])
                        np.testing.assert_allclose(operator, operator.conj().T, atol=1e-13)
                        np.testing.assert_allclose(operator*parity[:, None], operator*parity[None, :], atol=1e-13)
                        self.assertLessEqual(np.linalg.norm(operator, 2), 1+1e-13)
                        # Independent physical-coordinate contraction. Moving
                        # site 2 past site 1 contributes their fermionic sign.
                        columns = full.reshape(2, 2, 2, 2, 3).copy()
                        if row['factor_indices'] == [0, 2]:
                            columns[:, 1, 1, :, :] *= -1
                            columns = columns.transpose(0, 2, 1, 3, 4)
                        columns = columns.reshape(4, 4, 3)
                        direct = np.einsum('acn,ab,bcm->nm', columns.conj(), operator, columns)
                        direct -= np.trace(direct)*np.eye(3)/3
                        np.testing.assert_allclose(direct, obs.matrix_from_record(row['witness_projected_deviation']), atol=1e-13)
                        self.assertAlmostEqual(np.linalg.norm(direct, 2), row['witness_scalar_deviation'], places=13)

    def test_compressed_schmidt_blocks_preserve_all_seven_spaces_and_graded_cuts(self):
        from types import SimpleNamespace
        from autotqft.realization import conserved_sectors, matrix_free, topological_observables as topo
        from autotqft.realization.conserved_sectors_test import model_for
        families = ['spinless_fermion', 'spinful_fermion', 'hardcore_boson', 'boson',
                    'spin_half', 'spin_one', 'spin_three_half']
        rng = np.random.default_rng(98201)
        for family in families:
            document, charges = model_for(family, complex_hopping=True)
            h = matrix_free.compile_hamiltonian(document, memory_bytes=2**29)
            partition = conserved_sectors.partition(h, charges, memory_bytes=2**29)
            indices = max(partition['sectors'].values(), key=len)
            q = min(3, len(indices))
            states = np.linalg.qr(rng.normal(size=(len(indices), q))+1j*rng.normal(size=(len(indices), q)))[0]
            common = dict(model=h.model, energies=np.zeros(q), quality={'tolerance': 1e-10})
            compact = SimpleNamespace(states=states, physical_indices=indices, **common)
            full = SimpleNamespace(states=conserved_sectors.lift(states, indices, h.shape[0]), **common)
            for region in ([0], [0, 2]):
                actual = obs.ordinary_entanglement(compact, [q], regions=[region], memory_bytes=2**29)['regions'][0]
                expected = obs.ordinary_entanglement(full, [q], regions=[region])['regions'][0]
                for a, b in zip(actual['states'], expected['states']):
                    for key in ('entropy_nats', 'renyi2_nats', 'purity'):
                        self.assertAlmostEqual(a[key], b[key], places=12, msg=(family, region, key))
                    p = np.asarray(a['schmidt_probabilities'])
                    np.testing.assert_allclose(np.pad(p, (0, len(b['schmidt_probabilities'])-len(p))),
                                               b['schmidt_probabilities'], atol=2e-13)
                    self.assertEqual(a['parity']['status'], b['parity']['status'])
                a = topo.PurityFunctional(compact, q, region, memory_bytes=2**29)
                b = topo.PurityFunctional(full, q, region, memory_bytes=2**29)
                for _ in range(3):
                    x = rng.normal(size=2*q)
                    av, ag = a.value_gradient(x)
                    bv, bg = b.value_gradient(x)
                    self.assertAlmostEqual(av, bv, places=12)
                    np.testing.assert_allclose(ag, bg, atol=2e-12)

    def test_many_charge_entropy_estimate_bounds_actual_schmidt_blocks(self):
        from types import SimpleNamespace
        from autotqft.realization.ed_qualification import _document
        # Fourteen independent pair parities exceed the optional charge-table
        # crossover. Their complete selected basis is only 2**14 coordinates,
        # even though either half of the physical product space has that size.
        pairs = 14
        model = interpret(_document(2*pairs, []))
        selection = {'charges': [{'kind': 'product', 'local_values': [
            [1, -1] if site//2 == pair else [1, 1] for site in range(2*pairs)]}
            for pair in range(pairs)], 'label': [1]*pairs}
        labels = np.arange(1 << pairs, dtype=np.uint64)
        indices = np.zeros(len(labels), np.uint64)
        for pair in range(pairs):
            indices |= ((labels >> (pairs-1-pair)) & 1)*np.uint64(3 << (2*(pairs-1-pair)))
        states = np.full((len(indices), 1), 1/math.sqrt(len(indices)), np.float64)
        frame = SimpleNamespace(model=model, states=states, physical_indices=indices,
                                energies=np.zeros(1), quality={'tolerance': 1e-10})
        for region, expected in ((list(range(pairs)), 0.),
                                 (list(range(0, 2*pairs, 2)), pairs*math.log(2))):
            estimate = obs.storage_estimate(model, [1], 'entanglement', frame_bytes=states.nbytes,
                regions=[region], coordinate_count=len(indices), sector=selection)
            self.assertLess(estimate['estimated_peak_bytes'], 512*2**20)
            measured = obs.ordinary_entanglement(frame, [1], regions=[region])['regions'][0]
            self.assertAlmostEqual(measured['states'][0]['entropy_nats'], expected, places=11)
            actual = measured['compressed_coordinates']
            self.assertEqual(actual['allocated_coefficient_elements'], len(indices))
            self.assertGreaterEqual(estimate['estimated_peak_bytes'], actual['estimated_peak_bytes'])

    def test_large_fermion_entropy_uses_compressed_physical_coordinates(self):
        from types import SimpleNamespace
        from autotqft.lattice.operators import standard_local_space
        from autotqft.realization import conserved_sectors, matrix_free, topological_observables as topo
        from autotqft.realization.ed_qualification import _document
        document = _document(32, [])
        document['local_spaces']['Q'] = standard_local_space('spinless_fermion')
        h = matrix_free.compile_hamiltonian(document, memory_bytes=2**29)
        chosen = conserved_sectors.select(h, [{'kind': 'sum', 'local_values': [[0, 1]]*32}], [2], memory_bytes=2**29)
        indices = chosen['sectors'][(2,)]
        # A Slater determinant of two orthonormal plane-wave orbitals has an
        # independent Gaussian-state entropy from its restricted correlation matrix.
        orbitals = np.exp(2j*np.pi*np.arange(32)[:, None]*np.array([0., 3.])/32)/np.sqrt(32.)
        vector = np.empty((len(indices), 1), np.complex128)
        for row, index in enumerate(indices):
            i, j = [site for site in range(32) if (int(index) >> (31-site)) & 1]
            vector[row, 0] = orbitals[i, 0]*orbitals[j, 1]-orbitals[i, 1]*orbitals[j, 0]
        result = SimpleNamespace(model=h.model, states=vector, physical_indices=indices,
            energies=np.zeros(1), quality={'tolerance': 1e-10})
        for region in (list(range(16)), list(range(0, 32, 2))):
            # Only two nonzero correlation eigenvalues are needed; use the
            # mathematically identical 2x2 Gram, without clipping any values.
            probabilities = np.linalg.eigvalsh(orbitals[region].conj().T @ orbitals[region])
            expected = float(-np.sum(probabilities*np.log(probabilities)+(1-probabilities)*np.log1p(-probabilities)))
            measured = obs.ordinary_entanglement(result, [1], regions=[region], memory_bytes=2**29)['regions'][0]
            self.assertAlmostEqual(measured['states'][0]['entropy_nats'], expected, places=12)
            self.assertLess(measured['compressed_coordinates']['allocated_coefficient_elements'], 1000)
            mes = topo.mes(result, 1, region=region, starts=2, seed=98202, memory_bytes=2**29)
            self.assertEqual(mes['status'], 'candidate_bases_found')
            self.assertAlmostEqual(mes['minima'][0]['renyi2_nats'],
                                   measured['states'][0]['renyi2_nats'], places=12)
        selected, _ = obs.selected_states(result, 1, np.array([[1j]]))
        np.testing.assert_array_equal(selected.physical_indices, indices)
        regions = [list(range(i, i+8)) for i in (0, 8, 16)]
        for construction in ('kitaev_preskill', 'levin_wen'):
            value = topo.tee(result, 1, regions=regions, construction=construction, memory_bytes=2**29)
            independent = 0.
            for term in value['terms']:
                part = orbitals[term['factor_indices']]
                p = np.linalg.eigvalsh(part.conj().T @ part)
                entropy = float(-np.sum(p*np.log(p)+(1-p)*np.log1p(-p)))
                independent += term['coefficient']*entropy
            self.assertAlmostEqual(value['states'][0]['gamma_estimate_nats'], independent, places=12)
            self.assertIsNone(value['thermodynamic_gamma'])
        with self.assertRaises(ValueError):
            obs.compressed_subsystem_blocks(h.model, vector, indices[::-1].astype(np.uint64), [0, 2], memory_bytes=2**29)
        with self.assertRaisesRegex(ValueError, 'float64'):
            obs.compressed_subsystem_blocks(h.model, vector.astype(np.complex64), indices, [0, 2], memory_bytes=2**29)

    def test_physical_circuits_use_the_same_fermionic_order_as_hamiltonian_and_entropy(self):
        from scipy.linalg import expm
        from autotqft.lattice.model import interpret
        from autotqft.lattice.operators import standard_local_space
        from autotqft.realization.ed_qualification import _document
        document = _document(3, [])
        document['local_spaces']['Q'] = standard_local_space('spinless_fermion')
        model = interpret(document)
        eye, parity = np.eye(2), np.diag([1., -1.])
        annihilator = np.array([[0., 1.], [0., 0.]])
        a0 = np.kron(np.kron(annihilator, eye), eye)
        a2 = np.kron(np.kron(parity, parity), annihilator)
        angle = .37
        full = expm(angle*(a0.T @ a2-a2.T @ a0))
        gate = expm(angle*(np.kron(annihilator.T, annihilator)-np.kron(annihilator, annihilator.T)))
        states = np.eye(8, dtype=np.float64)
        changed = obs.unitary_action(model, states, [{'factor_indices': [0, 2], 'matrix': gate}], memory_bytes=2**29)
        np.testing.assert_allclose(changed, full, atol=2e-15)
        self.assertEqual(changed.dtype, np.dtype('float64'))
        # Reverse three modes: parity of all occupied inversions, including
        # the intermediate mode, agrees with explicit Fock creation order.
        expected = np.zeros((8, 8), np.float64)
        for index in range(8):
            bits = [(index >> k) & 1 for k in (2, 1, 0)]
            destination = sum(b << k for b, k in zip(bits[::-1], (2, 1, 0)))
            occupied = sum(bits)
            expected[destination, index] = (-1)**(occupied*(occupied-1)//2)
        steps = [{'factor_permutation': [2, 1, 0]}]
        np.testing.assert_array_equal(obs.unitary_action(model, states, steps, memory_bytes=2**29), expected)
        np.testing.assert_array_equal(obs.unitary_action(model, states, steps*2, memory_bytes=2**29), states)
        with self.assertRaisesRegex(ValueError, 'parity even'):
            obs.unitary_action(model, states, [{'factor_indices': [0], 'matrix': annihilator+annihilator.T}], memory_bytes=2**29)
        with self.assertRaisesRegex(ValueError, 'unitary'):
            obs.unitary_action(model, states, [{'factor_indices': [0], 'matrix': 2*eye}], memory_bytes=2**29)
        with self.assertRaisesRegex(ValueError, 'float64'):
            obs.matrix_from_record({'real': np.eye(2, dtype=np.float32), 'imaginary': np.zeros((2, 2))})

    def test_explicit_states_preserve_coherence_and_basis_covariance(self):
        full = dense.solve(two_spins(), max_dimension=4, tolerance=1e-10)
        original = full.states.copy()
        c = np.array([[1.], [1j]], dtype=np.complex128)/np.sqrt(2)
        selected, metadata = obs.selected_states(full, 2, c)
        measured = obs.ordinary_entanglement(selected, [1], regions=[[0]])
        self.assertAlmostEqual(measured['regions'][0]['states'][0]['entropy_nats'], math.log(2), places=12)
        self.assertEqual(measured['state_kind'], 'explicit_coherent_combinations')
        self.assertEqual(metadata['retained_energy_standard_deviations'], [0.])
        u = np.array([[1, 1j], [1j, 1]], np.complex128)/np.sqrt(2)
        rotated = replace(full, states=np.column_stack((original[:, :2] @ u, original[:, 2:])))
        again, _ = obs.selected_states(rotated, 2, u.conj().T @ c)
        np.testing.assert_allclose(again.states, selected.states, atol=1e-15)
        np.testing.assert_array_equal(full.states, original)
        with self.assertRaisesRegex(ValueError, 'orthonormal'):
            obs.selected_states(full, 2, 2*c)
        with self.assertRaisesRegex(ValueError, 'float64'):
            obs.selected_states(full, 2, np.ones((2, 1), np.float32))

    def test_ordered_string_measurements_do_not_project_between_operators(self):
        from autotqft.lattice.operators import standard_local_space
        from autotqft.realization import matrix_free as mf
        document = two_spins()
        document["local_spaces"]["Q"] = standard_local_space("spin_half")
        document["terms"][0]["operators"] = [["Q", "z", "a"], ["Q", "z", "b"]]
        full = dense.solve(document, max_dimension=4, tolerance=1e-10)
        # A single product ket leaves the retained space under x, yet x*x=I/4.
        full = replace(full, states=np.eye(4, dtype=np.float64)[:, :1], energies=np.array([0.]))
        before = full.states.copy()
        operands = [{"factor_index": 0, "operator": "x"}]*2
        measured = obs.product_diagnostics(full, [1], products=[{
            "operators": operands, "connected_split": 1}], memory_bytes=2**29)
        row = measured["products"][0]["prefixes"][0]
        self.assertEqual(row["projected_matrix"]["real"], [[.25]])
        self.assertEqual(row["connected_over_subspace"]["real"], .25)
        np.testing.assert_array_equal(full.states, before)
        # Same-site order and imaginary values are physical, not symmetrized.
        op = obs.product_document(full.model, [{"factor_index": 0, "operator": "x"},
                                               {"factor_index": 0, "operator": "y"}])
        action = mf.compile_operator(op, memory_bytes=2**29)
        np.testing.assert_allclose(action @ before, .25j*before, atol=1e-15)
        np.testing.assert_allclose(action.H @ before, -.25j*before, atol=1e-15)
        with self.assertRaises(dense.PhysicalCheckFailed):
            mf.compile_hamiltonian(op, memory_bytes=2**29)
        with self.assertRaisesRegex(ValueError, "float64"):
            action @ before.astype(np.float32)
        with self.assertRaises(ValueError):
            obs.product_document(full.model, [{"factor_index": 2, "operator": "x"}])
        with self.assertRaises(ValueError):
            obs.product_diagnostics(full, [1], products=[{"operators": operands, "connected_split": 2}], memory_bytes=2**29)

    def test_fermionic_entropy_keeps_mixed_parity_as_diagnostic_without_changing_states(self):
        document = two_spins()
        document["local_spaces"]["Q"]["parity"] = [1, -1]
        document["terms"][0]["coefficient"] = 0
        full = dense.solve(document, max_dimension=4, tolerance=1e-9)
        states = np.column_stack([
            np.array([1, 0, 0, 1j])/np.sqrt(2),  # even, not fixed particle number
            np.array([0, 1, 1j, 0])/np.sqrt(2),  # odd
            np.array([1, 1j, 0, 0])/np.sqrt(2),  # parity-mixed exact eigenvector of H=0
        ])
        before = states.copy()
        measured = obs.ordinary_entanglement(replace(full, states=states), [3], regions=[[0]])
        self.assertEqual(measured["physical_entropy_state_indices"], [1, 2])
        self.assertEqual(measured["parity_mixed_state_indices"], [3])
        even, odd, mixed = measured["regions"][0]["states"]
        for row, parity in [(even, 1), (odd, -1)]:
            self.assertEqual(row["parity"]["value"], parity)
            self.assertAlmostEqual(row["entropy_nats"], math.log(2))
        self.assertEqual(mixed["status"], "diagnostic_only_parity_mixed")
        self.assertEqual(mixed["parity"]["even_weight"], .5)
        self.assertEqual(mixed["parity"]["odd_weight"], .5)
        for key in ("entropy_nats", "schmidt_probabilities", "entanglement_energies"):
            self.assertIsNone(mixed[key])
        self.assertAlmostEqual(mixed["schmidt_diagnostic"]["entropy_nats"], 0)
        np.testing.assert_array_equal(states, before)

    def test_parity_resolution_uses_minority_amplitude_without_subtractive_cancellation(self):
        document = two_spins()
        document["local_spaces"]["Q"]["parity"] = [1, -1]
        document["terms"][0]["coefficient"] = 0
        full = dense.solve(document, max_dimension=4, tolerance=1e-9)
        states = np.zeros((4, 2), np.float64)
        for k, amplitude in enumerate((4e-9, 1e-12)):
            states[0, k] = np.sqrt(1-amplitude**2)
            states[1, k] = amplitude
        rows = obs.ordinary_entanglement(replace(full, states=states), [2], regions=[[0]])["regions"][0]["states"]
        self.assertEqual(rows[0]["parity"]["status"], "mixed")
        self.assertAlmostEqual(rows[0]["parity"]["minority_amplitude"], 4e-9, delta=1e-23)
        self.assertEqual(rows[1]["parity"]["status"], "resolved")
        self.assertEqual(rows[1]["parity"]["odd_weight"], 1e-24)
        self.assertIsNone(rows[0]["entropy_nats"])

    def test_ungraded_space_has_no_fermion_superselection_restriction(self):
        full = dense.solve(two_spins(), max_dimension=4, tolerance=1e-9)
        states = np.array([[1], [1j], [0], [0]], dtype=np.complex128)/np.sqrt(2)
        row = obs.ordinary_entanglement(replace(full, states=states), [1], regions=[[0]])["regions"][0]["states"][0]
        self.assertEqual(row["parity"], {"status": "ungraded"})
        self.assertEqual(row["status"], "computed")
        self.assertAlmostEqual(row["entropy_nats"], 0)

    def test_entropy_refuses_reduced_precision_states_or_parity_tolerance(self):
        from autotqft.realization.numerical_precision import PrecisionError
        full = dense.solve(two_spins(), max_dimension=4, tolerance=1e-9)
        for invalid in (replace(full, states=full.states.astype(np.float32)),
                        replace(full, quality={**full.quality, "tolerance": np.float32(1e-9)})):
            with self.assertRaises(PrecisionError):
                obs.ordinary_entanglement(invalid, [1], regions=[[0]])

    def test_mixed_fermion_qudit_parity_follows_local_grading(self):
        document = two_spins()
        document["local_spaces"]["Q"]["parity"] = [1, -1]
        document["local_spaces"]["B"] = {"basis": {"states": [0, 1, 2]},
            "operators": {"n": {"matrix": [[0, 0, 0], [0, 1, 0], [0, 0, 2]]}}}
        document["assignment"] = {"A": "Q", "B": "B"}
        document["terms"] = [{"id": "zero", "domain": "cells", "coefficient": 0,
                              "operators": [["Q", "Z", "a"], ["B", "n", "b"]]}]
        full = dense.solve(document, max_dimension=6, tolerance=1e-9)
        states = np.zeros((6, 2), np.complex128)
        states[[3, 5], 0] = [1/np.sqrt(2), 1j/np.sqrt(2)]
        states[[0, 5], 1] = [1/np.sqrt(2), 1j/np.sqrt(2)]
        rows = obs.ordinary_entanglement(replace(full, states=states), [2], regions=[[0]])["regions"][0]["states"]
        self.assertEqual(rows[0]["parity"]["value"], -1)
        self.assertEqual(rows[1]["parity"]["status"], "mixed")
        self.assertAlmostEqual(rows[1]["schmidt_diagnostic"]["entropy_nats"], math.log(2))

    def test_symmetry_breaking_is_visible_under_subspace_rotation(self):
        result = dense.solve(two_spins(), max_dimension=4, tolerance=1e-9)
        self.assertEqual(spectral_window.screen(result.summary(), SCREEN_POLICY)["candidate_q"], [2])
        original = obs.local_diagnostics(result, [2])["manifolds"][0]
        states = result.states.copy()
        states[:, :2] = states[:, :2] @ (np.array([[1, 1], [1, -1]])/np.sqrt(2))
        rotated = obs.local_diagnostics(replace(result, states=states), [2])["manifolds"][0]
        self.assertAlmostEqual(original["maximum_onsite_scalar_deviation"], .5)
        self.assertAlmostEqual(rotated["maximum_onsite_scalar_deviation"], .5)
        # The GHZ basis has equal diagonal expectations; the full matrices
        # still expose the local operator through its off-diagonal entries.
        projected = rotated["onsite"][0]["projected_matrix"]["real"]
        self.assertAlmostEqual(projected[0][0], projected[1][1])
        self.assertGreater(abs(projected[0][1]), .49)
        self.assertTrue(any(abs(x["connected"]-.25) < 1e-12 for x in original["connected_correlations"]))


    def test_bell_entropy_is_total_and_not_TEE_or_a_chiral_estimate(self):
        document = two_spins()
        document["terms"].append({"id": "xx", "domain": "cells", "coefficient": -1,
                                  "operators": [["Q", "X", "a"], ["Q", "X", "b"]]})
        result = dense.solve(document, max_dimension=4, tolerance=1e-9)
        measured = obs.ordinary_entanglement(result, [1])
        record = measured["regions"][0]["states"][0]
        self.assertAlmostEqual(record["entropy_nats"], math.log(2))
        np.testing.assert_allclose(record["schmidt_probabilities"], [.5, .5])
        self.assertIsNone(measured["gamma"])
        self.assertIsNone(measured["chiral_central_charge"])
        self.assertFalse(obs.local_diagnostics(result, [1])["manifolds"][0]["local_indistinguishability_test_informative"])


    def test_graded_physical_region_differs_from_ungraded_axis_permutation(self):
        document = load(EXAMPLES / "binary-cell.json")
        document["local_spaces"]["Q"]["parity"] = [1, -1]
        model = interpret(document)  # Four factors in physical order.
        state = np.zeros((16, 1), complex)
        for bits in ((0, 0, 0, 0), (0, 1, 0, 1), (1, 0, 1, 0), (1, 1, 1, 1)):
            state[int("".join(map(str, bits)), 2), 0] = .5
        actual = obs.subsystem_columns(model, state, [0, 2])[:, :, 0]
        expected = np.zeros((4, 4), complex)
        for index, amplitude in enumerate(state[:, 0]):
            b = tuple((index >> shift) & 1 for shift in (3, 2, 1, 0))
            expected[2*b[0]+b[2], 2*b[1]+b[3]] = amplitude*(-1)**(b[1]*b[2])
        np.testing.assert_array_equal(actual, expected)
        ungraded = state.reshape(2, 2, 2, 2).transpose(0, 2, 1, 3).reshape(4, 4)
        self.assertFalse(np.array_equal(actual, ungraded))
        self.assertEqual(np.linalg.matrix_rank(ungraded), 1)
        self.assertEqual(np.linalg.matrix_rank(actual), 2)
        self.assertEqual(len(obs.onsite_basis(model.spaces[model.assignment[0]])[0]), 2)


    def test_region_membership_uses_cell_coordinates_not_a_prefix_of_sites(self):
        document = load(EXAMPLES / "binary-cell.json")
        document["instance"]["shape"] = [2, 2]
        model = interpret(document)
        regions = obs.entropy_regions(model)
        self.assertEqual(len(regions), 2)
        for region in regions:
            expected = [i for i, (cell, _) in enumerate(model.geometry.factors) if cell[region["axis"]] < 1]
            self.assertEqual(region["factor_indices"], expected)
        self.assertNotEqual(regions[0]["factor_indices"], regions[1]["factor_indices"])


    def test_toric_reference_is_locally_scalar_but_not_admitted_as_a_phase(self):
        document = load(EXAMPLES / "edge-qubits.json")
        result = dense.solve(document, max_dimension=256, tolerance=1e-9)
        measured = {"spectrum": spectral_window.screen(result.summary(), SCREEN_POLICY),
                    "local": obs.local_diagnostics(result, [4]),
                    "entanglement": obs.ordinary_entanglement(result, [4])}
        self.assertEqual(measured["spectrum"]["candidate_q"], [4])
        self.assertLess(measured["local"]["manifolds"][0]["maximum_onsite_scalar_deviation"], 1e-12)
        self.assertIsNone(measured["entanglement"]["gamma"])
