"""Standard native outputs and shared adaptive coverage, including real failures."""

from contextlib import redirect_stdout
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from scipy.sparse.linalg import ArpackNoConvergence, aslinearoperator

from autotqft.dshworker import Worker
from autotqft.realization import (arpack_solver as native, block_ritz, dense_reference,
    ed_qualification as eq, low_energy, low_energy_run, numerical_program as program)
from autotqft.realization.study_handoff import reopen_numerical


class NativeARPACKTest(unittest.TestCase):
    def test_native_double_reproducibility_survives_observation_failure(self):
        rng = np.random.default_rng(7001)
        rotation = np.linalg.qr(rng.normal(size=(128, 128)))[0]
        values = np.r_[np.zeros(11), np.linspace(1., 5., 117)]
        h = (rotation*values)@rotation.T
        h = (h+h.T)/2
        initial = np.linalg.qr(rng.normal(size=(128, 1)))[0]
        args = dict(basis_limit=96, max_iterations=160, seed=144000)
        first = native.solve(aslinearoperator(h), initial, 16, **args)
        events = []
        def failed(event):
            events.append(event)
            raise OSError('Unavailable diagnostic sink')
        second = native.solve(aslinearoperator(h), initial, 16, **args, observer=failed)
        for a, b in zip(first[:2], second[:2]):
            self.assertEqual(a.dtype, np.float64)
            np.testing.assert_array_equal(a, b)
        e, v = first[:2]
        self.assertGreater(len(events), 0)
        self.assertEqual(second[2]['observation_failures'], len(events))
        # Native output is a candidate; verify the entire requested frame.
        order = np.argsort(e)
        checked = eq.assess_eigenpairs(e[order], v[:, order], values, rotation,
            requested_count=16, energy_tolerance=1e-10, subspace_tolerance=1e-7, cluster_tolerance=1e-10)
        self.assertEqual(checked['status'], 'passed', checked)

    def test_native_partial_return_keeps_actual_count_and_original_vectors(self):
        h = aslinearoperator(np.diag(np.arange(64, dtype=np.float64)))
        e, v = np.array([0.]), np.eye(64, dtype=np.float64)[:, :1]
        with patch.object(native, 'eigsh', side_effect=ArpackNoConvergence('partial', e, v)):
            found, states, report = native.solve(h, v, 4, basis_limit=32, max_iterations=1, seed=0)
        np.testing.assert_array_equal(found, e)
        np.testing.assert_array_equal(states, v)
        self.assertEqual(report['status'], 'native_partial_return')
        self.assertEqual(report['returned_count'], 1)

    def test_complex_and_reduced_precision_inputs_cannot_call_native_solver(self):
        for dtype in (np.complex128, np.float32, np.complex64):
            with self.subTest(dtype=dtype), patch.object(native, 'eigsh', side_effect=AssertionError('No invalid native call')):
                with self.assertRaises(ValueError):
                    native.solve(aslinearoperator(np.eye(64, dtype=dtype)), np.ones((64, 1), dtype=dtype),
                        4, basis_limit=32, max_iterations=10, seed=0)

    def test_public_preflight_rejects_unqualified_runtime_before_execution(self):
        case = eq.make_case('spin_one', 96000, sites=5)
        policy = {'max_dimension': 243, 'max_cells': 1, 'max_runs': 1, 'quality_tolerance': 1e-8,
                  'low_energy': {'dense_pilot_max_dimension': 16, 'initial_count': 2, 'max_count': 24, 'memory_bytes': 2**30,
                                 'solver': 'adaptive', 'native_solver': 'arpack'}}
        program.validate_policy(policy)
        with patch.object(native.scipy, '__version__', '1.16.0'), \
             patch.object(native, 'eigsh', side_effect=AssertionError('No unqualified native call')):
            plan = program.method_request(case['document'], policy, method='sparse')
        self.assertEqual(plan['availability'], 'arpack_runtime_or_basis_unavailable')

    def test_complex_action_is_refused_by_the_common_policy(self):
        case = eq.make_case('first_gap', 52001, qubits=7)
        case['options'].update(native_solver='arpack')
        with patch.object(native, 'eigsh', side_effect=AssertionError('No Arnoldi substitution')):
            with self.assertRaisesRegex(dense_reference.ReferenceUnavailable, 'real symmetric'):
                eq.run_case(case)

    def test_empty_native_return_is_retained_without_a_supported_prefix(self):
        case = eq.make_case('first_gap', 52000, qubits=7, fault='none')
        case['options'].update(native_solver='arpack')
        empty = ArpackNoConvergence('none converged', np.empty(0, dtype=np.float64),
                                    np.empty((128, 0), dtype=np.float64))
        with patch.object(native, 'eigsh', side_effect=empty):
            assessment, summary = eq.run_case(case)
        self.assertEqual(assessment['returned_count'], 0)
        self.assertEqual(assessment['accepted_counts'], [])
        self.assertEqual(assessment['eigenpair_comparison']['qualification_status'], 'failed')
        self.assertEqual(summary['window']['status'], 'unresolved')
        self.assertTrue(any(a.get('native', {}).get('status') == 'native_partial_return' for a in summary['attempts']))

    def test_arpack_does_not_build_an_unused_iterative_preconditioner(self):
        from autotqft.realization import pauli_reference
        document = eq._document(12, [(1, 1, [(0, 'Z')])])
        with patch.object(pauli_reference, 'prepare', side_effect=AssertionError('No unused preconditioner')):
            result = low_energy.solve_iterative(document, initial_count=2, max_count=2,
                memory_bytes=2**30, solver='adaptive', native_solver='arpack',
                preconditioner='auto', count_max_sectors=0)
        self.assertEqual(len(result.energies), 2)
        self.assertEqual(result.costs['reference_preconditioner']['status'], 'not_requested')
        self.assertEqual(result.costs['reference_preconditioner']['iterative_application'], 'not_applicable_arpack')

    def test_real_native_request_is_not_capped_by_a_block_solver_working_proxy(self):
        document = eq._document(4, [(2**i, 1, [(i, 'Z')]) for i in range(4)])
        policy = {'max_dimension': 16, 'max_cells': 1, 'max_runs': 1, 'quality_tolerance': 1e-9,
            'low_energy': {'dense_pilot_max_dimension': 1, 'initial_count': 12, 'max_count': 12,
                           'memory_bytes': 2**30, 'solver': 'adaptive', 'native_solver': 'arpack'}}
        program.validate_policy(policy)
        request = program.method_request(document, policy, method='sparse')
        self.assertNotIn('availability', request)
        result = low_energy.solve_iterative(document, **request['solver_options'])
        diagonal = np.zeros(16, dtype=np.float64)
        for i in range(4):
            diagonal += 2**i*(1-2*((np.arange(16)//2**(3-i)) % 2))
        order = np.argsort(diagonal)
        checked = eq.assess_eigenpairs(result.energies, result.states, diagonal[order], np.eye(16)[:, order],
            requested_count=12, energy_tolerance=1e-9, subspace_tolerance=1e-7, cluster_tolerance=1e-10,
            hamiltonian=np.diag(diagonal), residual_tolerance=1e-9)
        self.assertEqual(checked['status'], 'passed', checked)

    def test_shared_policy_finds_the_original_eleven_state_multiplet(self):
        case = eq.make_case('spin_one', 96000, sites=5)
        case['options'].update(native_solver='arpack', representation='sparse', preconditioner='none')
        with patch.object(low_energy, 'lobpcg', side_effect=AssertionError('No native substitution')), \
             patch.object(block_ritz, 'solve', side_effect=AssertionError('No custom recovery')):
            report, summary = eq.run_case(case)
        self.assertEqual(report['status'], 'passed', report['errors'])
        self.assertEqual(report['eigenpair_comparison']['status'], 'passed')
        self.assertIn(11, report['accepted_counts'])
        self.assertTrue(all(a['method']=='scipy.sparse.linalg.eigsh_real_symmetric' for a in summary['attempts']))
        self.assertEqual(summary['window']['native_calls_per_start_max'], 1)
        low_energy_run.validate_prefix_evidence(summary)

    def test_explicit_twenty_four_state_requests_preserve_coverage_failures(self):
        for seed in (196000, 196003):
            with self.subTest(seed=seed):
                case = eq.make_case('spin_one', 96000, sites=5)
                case['options'].update(minimum_count=24, seed=seed, native_solver='arpack', preconditioner='none')
                report, summary = eq.run_case(case)
                self.assertEqual(report['returned_count'], 24)
                self.assertEqual(summary['window']['requested_count'], 24)
                self.assertTrue(all(e['kind'] == 'useful_recovery_missing' for e in report['errors']))
                if report['eigenpair_comparison']['qualification_status'] == 'failed':
                    self.assertEqual(summary['window']['status'], 'unresolved')
                    self.assertEqual(report['accepted_counts'], [])

    def test_verified_sector_keeps_real_arithmetic_and_reopens_its_physical_coordinates(self):
        case = eq.make_case('heisenberg_exchange', 73608, qubits=8)
        selection = {'charges': [{'kind': 'sum', 'local_values': [[0, 1]]*8}], 'label': [4]}
        result = low_energy.solve_iterative(case['document'], initial_count=2, minimum_count=8,
            max_count=12, memory_bytes=2**30, solver='adaptive', native_solver='arpack',
            tolerance=1e-9, subspace_tolerance=1e-6, sector=selection)
        indices = np.array([i for i in range(256) if i.bit_count() == 4], dtype=np.int64)
        h = case['matrix'][np.ix_(indices, indices)]
        values, states = np.linalg.eigh(h)
        np.testing.assert_array_equal(result.physical_indices, indices)
        self.assertEqual(result.states.dtype, np.float64)
        check = eq.assess_eigenpairs(result.energies, result.states, values, states,
            requested_count=result.window['requested_count'], energy_tolerance=1e-9,
            subspace_tolerance=1e-6, cluster_tolerance=1e-10, hamiltonian=h, residual_tolerance=1e-9)
        self.assertEqual(check['status'], 'passed', check)
        with tempfile.TemporaryDirectory() as temporary:
            archive = Path(temporary)/'sector'
            binding = low_energy_run.save(result, archive)
            with patch.object(low_energy, 'solve_iterative', side_effect=AssertionError('No ED on reopen')):
                restored, checked = low_energy_run.reopen(archive,
                    expected_manifest_sha256=binding['sha256'], memory_bytes=2**30)
            self.assertEqual(checked['status'], 'returned_pairs_revalidated')
            np.testing.assert_array_equal(restored.states, result.states)
            np.testing.assert_array_equal(restored.physical_indices, indices)

    def test_shared_policy_rejects_systematic_missing_states_and_rotated_directions(self):
        for fault in ('omit_lowest', 'biased_boundary'):
            with self.subTest(fault=fault):
                case = eq.make_case('first_gap', 52000, qubits=7, fault=fault)
                case['options'].update(native_solver='arpack', preconditioner='none')
                report, summary = eq.run_case(case)
                self.assertEqual(report['status'], 'passed', report['errors'])
                self.assertEqual(report['eigenpair_comparison']['status'], 'failed')
                self.assertNotIn(1, report['accepted_counts'])
                self.assertEqual(summary['window']['status'], 'unresolved')

    def test_public_plan_run_and_history_retain_native_policy(self):
        case = eq.make_case('spin_one', 96000, sites=5)
        with tempfile.TemporaryDirectory() as temporary, redirect_stdout(io.StringIO()):
            root = Path(temporary)
            source = root/'physical.json'
            source.write_bytes(program.encoded(case['document']))
            policy = {'max_dimension': 243, 'max_cells': 1, 'max_runs': 2, 'quality_tolerance': 1e-8,
                'low_energy': {'dense_pilot_max_dimension': 16, 'initial_count': 2, 'minimum_count': 8,
                    'max_count': 24, 'memory_bytes': 2**30, 'solver': 'adaptive', 'native_solver': 'arpack',
                    'preconditioner': 'none', 'subspace_max_basis': 128, 'max_iterations': 160,
                    'subspace_tolerance': 1e-5, 'seed': 196000, 'allow_empirical_observables': True}}
            program.prepare_task(source, root/'task', policy)
            worker = Worker(root/'research', 'numerical-study', numerical_task=root/'task')
            plan = worker.dispatch('numerical-study.plan', {'method': 'sparse', 'reason': 'Qualify the real symmetric native option.'})
            self.assertEqual(plan['solver_options']['native_solver'], 'arpack')
            self.assertEqual(plan['native_basis_size'], 20)
            result = worker.dispatch('numerical-study.run', {'plan': plan['plan']})
            self.assertEqual(result['status'], 'computed')
            measured = worker.dispatch('numerical-study.measure', {'plan': plan['plan'], 'kind': 'entanglement',
                'qs': [11], 'regions': [[0]], 'memory_bytes': 2**30, 'reason': 'Inspect an independently checked finite span.'})
            self.assertEqual(measured['status'], 'computed')
            worker.dispatch('numerical-study.analyze', {'observations': 'Finite low-energy span retained.',
                'limitations': 'No topological inference.', 'next_questions': 'Compare geometry and perturbations.'})
            worker.checkpoint()
            with patch.object(low_energy, 'solve_iterative', side_effect=AssertionError('No ED on reopen')), \
                 patch.object(dense_reference, 'solve', side_effect=AssertionError('No ED on reopen')), \
                 patch.object(np, 'load', side_effect=AssertionError('Metadata-only reopen')):
                reopened = reopen_numerical(worker.run_root, worker.numerical_session.document)
            self.assertEqual(len(reopened['measurements']), 1)


if __name__ == '__main__':
    unittest.main()
