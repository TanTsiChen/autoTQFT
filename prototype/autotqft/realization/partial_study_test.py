"""Complete pilots, partial frames, blind history and persistent role controls."""

from autotqft.realization import legacy_study_test_support

from copy import deepcopy
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from autotqft.dshworker import WorkerRefused
from autotqft.realization.legacy_study_test_support import Worker
from autotqft.lattice.expressions import load
from autotqft.lattice.model import interpret
from autotqft.realization import numerical_program
from autotqft.realization import dense_reference as dense, spectral_window
from autotqft.realization import low_energy as low, numerical_program as numerical
from autotqft.realization import numerical_jobs as jobs
from autotqft.realization import numerical_jobs_test as execution_controls
from autotqft.realization.study_handoff import reopen_numerical
from autotqft.realization.matrix_free_test import checked_boundary_result


EXAMPLES = Path(__file__).resolve().parents[3] / "harness/contracts/examples/lattice-v2"
blind_history = execution_controls.blind_history
POLICY = {"max_dimension": 256, "max_cells": 4, "max_runs": 2, "quality_tolerance": 1e-8,
          "low_energy": {"dense_pilot_max_dimension": 16, "initial_count": 2,
                         "max_count": 24, "memory_bytes": 512 * 2**20},
          }
SIZES = [{"shape": [2, 1], "role": "smoke"}, {"shape": [4, 1], "role": "spectrum"}]


def noncommuting_model():
    document = load(EXAMPLES / "binary-cell.json")
    document["local_spaces"]["Q"]["operators"]["X"] = {"matrix": [[0, 1], [1, 0]]}
    document["terms"].append({"id": "transverse", "domain": "cells", "coefficient": {"rational": [1, 5]},
                               "operators": [["Q", "X", "a"]]})
    document["id"] = "RESTRICTED_TARGET_CANARY"
    return document


def finish(worker, *, method='auto'):
    """Execute these test's explicit finite controls through ordinary public tools."""
    session = worker.numerical_session
    call = lambda name, **args: worker.dispatch("numerical-study." + name, args)
    selected = []
    for row in worker.control_sizes:
        existing = next((key for key, (doc, _) in session.experiments.items() if doc["instance"]["shape"] == row["shape"]), None)
        key = existing or call("create_experiment", shape=row["shape"], method=method, reason="Declared solver integration control.")["experiment_id"]
        if key not in session.runs and len(session.runs) < session.policy["max_runs"]:
            call("run", experiment_id=key)
        if row["role"] == "spectrum":
            selected.append(key)
    comparison = None
    if selected:
        ref = call("compare_sizes", experiment_ids=selected, reason="Retain every explicitly selected size and prefix.")
        comparison = json.loads(session.resources[ref["resource"]])["result"]
    call("analyze", observations="Original finite spectra and nonresults are retained.",
         limitations="Partial coverage and finite sizes do not establish a phase.",
         next_questions="Choose subsequent experiments from the retained evidence.")
    worker.checkpoint()
    return {"size_comparison": comparison, "attempts": [{"experiment_id": key, "status": record["status"]} for key, record in session.runs.items()]}


class PartialStudyTest(unittest.TestCase):
    def test_unseen_sizes_plan_without_pilots_or_trial_diagonalization(self):
        policy = deepcopy(POLICY)
        policy['low_energy'].update(initial_count=2, max_count=4, memory_bytes=8_000_000_000,
                                    count_max_sectors=0, preconditioner='none')
        with patch.object(low.slepc_solver, 'solve', side_effect=AssertionError('No trial eigensolve')), \
             patch.object(dense, 'solve', side_effect=AssertionError('No mandatory dense pilot')):
            for shape in ([5, 1], [4, 2], [3, 3]):
                with self.subTest(shape=shape):
                    document = noncommuting_model()
                    document['instance']['shape'] = shape
                    request = numerical.method_request(document, policy, method='matrix_free')
                    self.assertNotIn('availability', request)
                    self.assertEqual(request['pilot_inputs'], [])
                    self.assertEqual(request['pilot_allocation']['status'], 'explicit_initial_allocation')
                    self.assertEqual(request['resource_estimate']['workspace_window_counts'], [2, 4])

    def test_memory_envelope_covers_all_admissible_growth_paths(self):
        from types import SimpleNamespace
        from autotqft.realization import spectral_guard
        model = SimpleNamespace(dimension=4096)
        descriptor = SimpleNamespace(shape=(4096, 4096), chunk_rows=17, local_matrix_bytes=0)
        def paths(width, ceiling, exterior, history=()):
            current = (*history, width)
            yield current
            if width < ceiling:
                for following in sorted({min(ceiling, 2*width)} |
                                        {min(ceiling, max(2*width, q+exterior)) for q in range(1, width+1)}):
                    yield from paths(following, ceiling, exterior, current)
        for first, ceiling, exterior in ((4, 6, 2), (4, 8, 2), (4, 17, 2), (1, 13, 5), (3, 19, 7)):
            for counted in (False, True):
                for dtype in (np.float64, np.complex128):
                    with self.subTest(first=first, ceiling=ceiling, exterior=exterior, counted=counted, dtype=dtype):
                        experiment_id = low.adaptive_storage_estimate(model, initial_count=first, max_count=ceiling,
                            exterior_levels=exterior, counted_initial=counted, chunk_rows=17, dtype=dtype)
                        starts = range(first, ceiling+1) if counted else (first,)
                        for start in starts:
                            for history in paths(start, ceiling, exterior):
                                previous = 0
                                for width in history:
                                    stage = low.iterative_storage_estimate(model, width, previous_count=previous,
                                        max_iterations=800, chunk_rows=17, dtype=dtype)
                                    self.assertLessEqual(stage['estimated_peak_bytes'], experiment_id['estimated_peak_bytes'])
                                    probe = spectral_guard.storage_estimate(descriptor, width,
                                        retained_workspace_bytes=stage['native_allocator_reserve_bytes'])
                                    self.assertLessEqual(probe['estimated_peak_bytes'], experiment_id['estimated_peak_bytes'])
                                    previous = width
                        if not counted and exterior <= first:
                            self.assertEqual(experiment_id['workspace_window_counts'][0], first)
                            self.assertEqual(experiment_id['previous_count'], experiment_id['workspace_window_counts'][-2])
                            if ceiling in (6, 8):
                                self.assertEqual(experiment_id['workspace_window_counts'], [4, ceiling])

    def test_initial_window_fit_does_not_understate_the_planned_adaptive_path(self):
        document = noncommuting_model()
        document['instance']['shape'] = [4, 1]
        policy = deepcopy(POLICY)
        policy['memory_bytes'] = 132*2**20
        policy['low_energy'].update(memory_bytes=policy['memory_bytes'], count_max_sectors=0)
        with patch.object(low.slepc_solver, 'solve', side_effect=AssertionError('No solve during cost planning')):
            for method in ('matrix_free', 'sparse', 'auto'):
                request = numerical.method_request(document, policy, method=method)
                self.assertEqual(request['resource_estimate']['planned_max_count'], 24)
                self.assertNotIn('availability', request)
                self.assertEqual(request['solver_options']['initial_count'], 2)
                self.assertEqual(request['solver_options']['max_count'], 24)
                self.assertGreater(request['resource_estimate']['estimated_peak_bytes'], policy['memory_bytes'])
                self.assertEqual(request['resource_estimate']['prior_native_workspace_upper_estimate'], 0)
        from autotqft.realization import matrix_free
        operator = matrix_free.compile_hamiltonian(document, memory_bytes=policy['memory_bytes'])
        initial = low.iterative_storage_estimate(operator.model, 2, dtype=operator.dtype,
                                                local_matrix_bytes=operator.local_matrix_bytes)
        self.assertLess(initial['estimated_peak_bytes'], policy['memory_bytes'])

    def test_sector_preflight_does_not_repeat_assembly_or_momentum_counts(self):
        from autotqft.realization import conserved_sectors, translation_sectors
        from autotqft.realization.translation_sectors_test import periodic_model
        doc, charges = periodic_model('spinless_fermion', (8,), complex_hopping=True)
        sector = {'charges': charges, 'label': [4]}
        policy = deepcopy(POLICY)
        policy['low_energy'].update(initial_count=2, max_count=4, preconditioner='none', count_max_sectors=0)
        with patch.object(conserved_sectors, 'transition_count', wraps=conserved_sectors.transition_count) as counted:
            selected = numerical.method_request(doc, policy, method='sparse', sector=sector)
            self.assertNotIn('availability', selected)
            self.assertEqual(counted.call_count, 1)
        sector['translation'] = {'axes': [0], 'momenta': [0]}
        for method in ('sparse', 'dense'):
            with patch.object(translation_sectors, 'count', wraps=translation_sectors.count) as counted, \
                 patch.object(translation_sectors, 'storage_estimate', wraps=translation_sectors.storage_estimate) as stored:
                selected = numerical.method_request(doc, policy, method=method, sector=sector)
                self.assertNotIn('availability', selected)
                self.assertEqual(counted.call_count, 1)
                self.assertEqual(stored.call_count, 1)

    def test_complete_path_estimate_contains_actual_adaptive_and_auxiliary_stages(self):
        from autotqft.realization.matrix_free_test import solve_isolated
        document = noncommuting_model()
        document['instance']['shape'] = [2, 1]
        policy = deepcopy(POLICY)
        policy['low_energy'].update(initial_count=2, minimum_count=8, max_count=8,
                                    count_max_sectors=0, preconditioner='none', solver='robust')
        for method in ('matrix_free', 'sparse'):
            with self.subTest(method=method):
                request = numerical.method_request(document, policy, method=method)
                result = solve_isolated(document, **request['solver_options'])
                self.assertEqual(len(result.energies), 8)
                reference = dense.solve(document, max_dimension=16, tolerance=1e-8)
                np.testing.assert_allclose(result.energies, reference.energies[:8], atol=1e-8)
                stages = [a['estimate'] for a in result.attempts if 'estimate' in a]
                stages += [a['estimate'] for a in result.costs.get('complement_searches', [])]
                self.assertGreaterEqual(len(stages), 2)
                self.assertTrue(all(x['estimated_peak_bytes'] <= request['resource_estimate']['estimated_peak_bytes'] for x in stages))

    def test_sector_cost_uses_the_solved_dimension_and_retains_sparse_setup(self):
        from autotqft.realization.conserved_sectors_test import model_for
        from autotqft.realization.matrix_free_test import solve_isolated
        document, charges = model_for('hardcore_boson')
        policy = deepcopy(POLICY)
        policy['low_energy'].update(initial_count=1, max_count=2, count_max_sectors=0, preconditioner='none')
        request = numerical.method_request(document, policy, method='matrix_free',
            sector={'charges': charges, 'label': [1]})
        self.assertEqual((request['dimension'], request['full_dimension']), (3, 8))
        self.assertEqual(request['resource_estimate']['vector_bytes'], 3*8)
        self.assertGreater(request['representation_choice']['sparse_assembly']['estimated_peak_bytes'], 0)
        self.assertEqual(request['representation_choice']['assembly_allocator_reserve_bytes'], 0)
        result = solve_isolated(document, **request['solver_options'])
        reference = dense.solve(document, max_dimension=8, tolerance=1e-8)
        block = reference.matrix[np.ix_(result.physical_indices, result.physical_indices)]
        np.testing.assert_allclose(result.energies, np.linalg.eigvalsh(block)[:len(result.energies)], atol=1e-8)
        if len(result.energies) < 2:
            self.assertEqual(result.window['status'], 'unresolved')
            self.assertEqual(result.window['native_request_completion'], 'partial_count')
        self.assertTrue(all(a['estimate']['estimated_peak_bytes'] <= request['resource_estimate']['estimated_peak_bytes']
                            for a in result.attempts if 'estimate' in a))

    def test_complete_sector_forecast_covers_execution_in_native_arithmetic(self):
        from autotqft.realization.mps_test import document
        for complex_action in (False, True):
            with self.subTest(complex_action=complex_action):
                doc = document('spinless_fermion', n=6, complex_action=complex_action)
                sector = {'charges': [{'kind': 'sum', 'local_values': [[0, 1]]*6}], 'label': [2]}
                request = numerical.method_request(doc, POLICY, method='dense', sector=sector)
                result = low.solve_sector_dense(doc, **request['solver_options'])
                planned, actual = request['resource_estimate'], result.costs['estimate']
                self.assertEqual(planned['scalar_dtype'], 'complex128' if complex_action else 'float64')
                self.assertEqual(planned['dimension'], 15)
                self.assertGreaterEqual(planned['estimated_peak_bytes'], actual['estimated_peak_bytes'])
                self.assertEqual(planned['estimated_peak_bytes'],
                                 max(planned['assembly_peak_bytes'], planned['dense_stage_peak_bytes']))
                reference = dense.solve(doc, max_dimension=64, tolerance=1e-10)
                block = reference.matrix[np.ix_(result.physical_indices, result.physical_indices)]
                np.testing.assert_allclose(result.energies, np.linalg.eigvalsh(block), atol=1e-11)

    def test_requested_count_native_option_survives_public_study_and_blind_history(self):
        from autotqft.realization import slepc_solver
        policy = deepcopy(POLICY)
        policy["low_energy"].update(solver="robust", preconditioner="none")
        worker = self.worker("robust", policy)
        with contextlib.redirect_stdout(io.StringIO()):
            finish(worker)
        session = worker.numerical_session
        experiment_id = session.experiments["p0002"][1]
        self.assertEqual(experiment_id["solver_options"]["solver"], "robust")
        self.assertEqual(experiment_id["solver_options"]["preconditioner"], "none")
        record = session.runs["p0002"]
        self.assertEqual(record["status"], "computed")
        summary = json.loads(session.resources[record["summary"]["resource"]])
        self.assertEqual(summary["window"]["native_request_completion"], "full_count")
        self.assertTrue(all(a["native"]["algorithm"] == "block_generalized_Davidson" for a in summary["attempts"]))
        self.assertTrue(all(a["native"]["requested_count"] == a["requested_count"] for a in summary["attempts"]))
        with patch.object(slepc_solver, "solve", side_effect=AssertionError("History cannot solve")):
            reopened = reopen_numerical(worker.run_root, session.document)
            numerical.validate_history(blind_history(reopened, session.document), session.document)

    def test_native_preflight_reserves_robust_basis_without_a_hidden_count_cap(self):
        document = noncommuting_model()
        document["instance"]["shape"] = [1, 3]
        dimension = interpret(document).dimension
        for solver in ('default', 'robust'):
            policy = deepcopy(POLICY)
            policy["memory_bytes"] = 512*2**20
            policy["low_energy"].update(initial_count=8, max_count=8, solver=solver)
            with patch.object(low.slepc_solver, 'solve', side_effect=AssertionError('Preflight must not solve')):
                request = numerical_program.method_request(document, policy, method='matrix_free')
                self.assertNotIn('availability', request)
                self.assertEqual(request['resource_estimate']['basis_limit'], min(dimension, 128))
                policy['low_energy'].update(initial_count=33, max_count=33)
                request = numerical_program.method_request(document, policy, method='matrix_free')
                self.assertNotIn('availability', request)
                policy['low_energy'].update(initial_count=dimension, max_count=dimension)
                request = numerical_program.method_request(document, policy, method='matrix_free')
                self.assertEqual(request['availability'], 'complete_spectrum_requires_dense_reference')
                with self.assertRaisesRegex(dense.ReferenceUnavailable, 'complete finite spectrum'):
                    low.solve_iterative(document, **request['solver_options'])

    def test_sparse_preflight_reports_the_proved_action_arithmetic(self):
        from autotqft.realization import matrix_free, ed_local_controls
        real = noncommuting_model()
        real['instance']['shape'] = [1, 4]
        complex_ = deepcopy(real)
        complex_['local_spaces']['Q']['operators']['X'] = {
            'matrix': [[0, {'complex': [0, -1]}], [{'complex': [0, 1]}, 0]]}
        clock = ed_local_controls.make_model('qutrit_clock', 52002, 4)[0]
        for document, dtype in ((real, 'float64'), (complex_, 'complex128'), (clock, 'float64')):
            with self.subTest(dtype=dtype, local_spaces=list(document['local_spaces'])):
                policy = deepcopy(POLICY)
                policy['memory_bytes'] = policy['low_energy']['memory_bytes']
                with patch.object(low, 'solve_iterative', side_effect=AssertionError('Planning cannot solve')):
                    request = numerical.method_request(document, policy, method='sparse')
                operator = matrix_free.compile_hamiltonian(document, memory_bytes=policy['memory_bytes'])
                estimate = request['resource_estimate']
                self.assertNotIn('availability', request)
                self.assertEqual(operator.dtype.name, dtype)
                self.assertEqual(estimate['vector_dtype'], operator.dtype.name)
                self.assertEqual(estimate['vector_bytes'], operator.shape[0] * operator.dtype.itemsize)
                self.assertEqual(estimate['local_matrix_bytes'], operator.local_matrix_bytes)
                self.assertGreaterEqual(estimate['estimated_peak_bytes'],
                    request['representation_choice']['sparse_peak_upper_estimate'])

    def test_arithmetic_specific_estimates_do_not_refuse_real_or_complex_solves(self):
        from autotqft.realization import matrix_free
        from autotqft.realization.matrix_free_test import solve_isolated
        document = noncommuting_model()
        document['instance']['shape'] = [1, 4]
        operator = matrix_free.compile_hamiltonian(document, memory_bytes=512*2**20)
        args = dict(working_count=4, max_iterations=200, local_matrix_bytes=operator.local_matrix_bytes)
        real = low.iterative_storage_estimate(operator.model, 4, dtype=np.float64, **args)['estimated_peak_bytes']
        complex_ = low.iterative_storage_estimate(operator.model, 4, dtype=np.complex128, **args)['estimated_peak_bytes']
        memory_hint = (real + complex_) // 2
        self.assertLess(real, memory_hint)
        self.assertGreater(complex_, memory_hint)
        policy = deepcopy(POLICY)
        policy['memory_bytes'] = memory_hint
        policy['low_energy'].update(memory_bytes=memory_hint, initial_count=4, max_count=4,
            solver='default', max_iterations=200, count_max_sectors=0)
        for dtype in (np.float64, np.complex128):
            with self.subTest(dtype=dtype):
                if dtype == np.complex128:
                    document['local_spaces']['Q']['operators']['X'] = {
                        'matrix': [[0, {'complex': [0, -1]}], [{'complex': [0, 1]}, 0]]}
                request = numerical.method_request(document, policy, method='matrix_free')
                self.assertNotIn('availability', request)
                self.assertEqual(request['solver_options']['max_count'], 4)
                self.assertEqual(request['solver_options']['memory_bytes'], memory_hint)
                # Each scalar type uses its own native runtime, as in C jobs.
                result = solve_isolated(document, **request['solver_options'])
                reference = dense.solve(document, max_dimension=256, tolerance=1e-8)
                self.assertEqual(result.states.dtype, dtype)
                self.assertEqual(len(result.energies), 4)
                np.testing.assert_allclose(result.energies, reference.energies[:4], atol=1e-8, rtol=0)
                np.testing.assert_allclose(reference.matrix @ result.states,
                    result.states * result.energies, atol=1e-8, rtol=0)
                np.testing.assert_allclose(result.states.conj().T @ result.states,
                    np.eye(4), atol=1e-8, rtol=0)

    def test_dense_prefix_precision_uses_frozen_experiment_tolerance(self):
        policy = deepcopy(POLICY)
        policy['low_energy']['subspace_tolerance'] = 1e-6
        for method in ('auto', 'dense'):
            with self.subTest(method=method):
                worker = self.worker('dense-precision-' + method, policy)
                session = worker.numerical_session
                options = {**policy['low_energy'], 'subspace_tolerance': 1e-9}
                planned = worker.dispatch('numerical-study.create_experiment', {'shape': [1, 1], 'method': method,
                    'low_energy': options, 'reason': 'Resolve finite-prefix precision independently of allocation.'})
                self.assertEqual(planned['method'], 'complete_dense_reference')
                self.assertEqual(planned['subspace_tolerance'], 1e-9)
                document, request = session.experiments[planned['experiment_id']]
                restored = self.worker('dense-precision-restored-' + method, policy)
                numerical.install_experiment(restored.numerical_session, document, request)
                with contextlib.redirect_stdout(io.StringIO()):
                    result = restored.dispatch('numerical-study.run', {'experiment_id': planned['experiment_id']})
                self.assertEqual(result['status'], 'computed')
                receiving = restored.numerical_session
                catalogue = json.loads(receiving.resources[result['prefixes']['resource']])
                self.assertEqual(catalogue['policy']['subspace_tolerance'], 1e-9)
                self.assertTrue(any(row['gap_assessment']['subspace_supported'] for row in catalogue['prefixes']))
                restored.dispatch('numerical-study.analyze', {'observations': 'Complete finite precision retained.',
                    'limitations': 'No bulk inference.', 'next_questions': 'Compare shapes and boundaries.'})
                restored.checkpoint()
                with patch.object(dense, 'solve', side_effect=AssertionError('No ED on reopen')), \
                     patch.object(low, 'solve_iterative', side_effect=AssertionError('No ED on reopen')), \
                     patch.object(np, 'load', side_effect=AssertionError('Metadata-only reopen')):
                    reopen_numerical(restored.run_root, receiving.document)
                self.assertEqual(session.policy['low_energy']['subspace_tolerance'], 1e-6)

    def test_experiment_can_tighten_quality_without_weakening_the_study_requirement(self):
        for method in ('dense', 'sparse'):
            with self.subTest(method=method):
                worker = self.worker('tighter-' + method)
                session = worker.numerical_session
                original = deepcopy(session.policy)
                with self.assertRaises(WorkerRefused):
                    worker.dispatch('numerical-study.create_experiment', {'shape':[1,4], 'method':method,
                        'quality_tolerance':1e-7, 'reason':'A weaker result must not satisfy this study.'})
                self.assertFalse(session.experiments)
                experiment_id = worker.dispatch('numerical-study.create_experiment', {'shape':[1,4], 'method':method,
                    'quality_tolerance':1e-10, 'reason':'Resolve sensitivity to stricter convergence.'})
                self.assertEqual(experiment_id['quality_tolerance'], 1e-10)
                if method == 'sparse':
                    self.assertEqual(experiment_id['solver_options']['tolerance'], 1e-10)
                with contextlib.redirect_stdout(io.StringIO()):
                    result = worker.dispatch('numerical-study.run', {'experiment_id':experiment_id['experiment_id']})
                self.assertEqual(result['status'], 'computed')
                run = session.runs[experiment_id['experiment_id']]
                summary = json.loads(session.resources[run['summary']['resource']])
                self.assertEqual(summary['quality']['tolerance'], 1e-10)
                self.assertEqual(session.policy, original)
                changed = deepcopy(session.experiments[experiment_id['experiment_id']][1])
                changed['quality_tolerance'] = 1e-7
                with self.assertRaisesRegex(ValueError, 'quality'):
                    numerical.install_experiment(session, session.experiments[experiment_id['experiment_id']][0], changed)
                if method == 'sparse':
                    changed = deepcopy(session.experiments[experiment_id['experiment_id']][1])
                    changed['solver_options']['tolerance'] = original['quality_tolerance']
                    with self.assertRaisesRegex(ValueError, 'quality'):
                        numerical.install_experiment(session, session.experiments[experiment_id['experiment_id']][0], changed)

    def test_exact_block_count_survives_shared_study_freeze_and_blind_history(self):
        from autotqft.realization import pauli_reference, pauli_block_counts, pauli_count
        from autotqft.realization.matrix_free_test import physical, OPTIONS
        document = physical('edge-qubits')
        reference = pauli_reference.prepare(document, dtype=np.dtype('complex128'), memory_bytes=2**29)
        counts = pauli_block_counts.interval_counts(reference, requested_count=8, max_sectors=256)
        self.assertTrue(counts['intervals'])
        with patch.object(pauli_count, 'interval_counts', return_value=counts):
            result = low.solve_iterative(document, **OPTIONS,
                minimum_count=8, solver='default', count_max_sectors=256)
        self.source.write_bytes(numerical.encoded(result.model.document))
        policy = deepcopy(POLICY)
        sizes = [{'shape':[2, 2], 'role':'spectrum'}]
        worker = self.worker('exact-block-count', policy, sizes=sizes)
        with patch.object(low, 'solve_iterative', return_value=result), contextlib.redirect_stdout(io.StringIO()):
            finish(worker, method='matrix_free')
        session = worker.numerical_session
        with patch.object(pauli_block_counts, 'interval_counts', side_effect=AssertionError('history cannot count')):
            reopened = reopen_numerical(worker.run_root, session.document)
            numerical.validate_history(blind_history(reopened, session.document), session.document)
        first = next(iter(session.runs.values()))
        observed = numerical.read_result(first, lambda ref: None if ref['resource'].endswith('.npz') else json.loads(session.resources[ref['resource']]), session.experiments[first['plan']][0])["prefixes"]
        self.assertEqual(observed['interval_count_evidence']['method'], pauli_block_counts.METHOD)
        assessment = observed['gap_assessment']
        self.assertEqual(assessment['status'], 'assessed')
        self.assertIsNone(assessment['selected_manifold_count'])
        report = {"size_comparison": json.loads(session.resources[session.ledger["size_analyses"][0]["resource"]])["result"]}
        self.assertTrue(all('gap_assessment' in point for series in report['size_comparison']['series']
                            for point in series['points']))
        self.assertIsNone(report['size_comparison']['topological_GSD'])

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / "source.json"
        self.source.write_bytes(numerical.encoded(noncommuting_model()))

    def worker(self, name, policy=None, history=None, *, sizes=None):
        task = self.root / (name + "-task")
        legacy_study_test_support.prepare_task(self.source, task, policy or POLICY, history=history)
        worker = Worker(self.root / name, "numerical-study", numerical_task=task)
        worker.control_sizes = deepcopy(SIZES if sizes is None else sizes)
        return worker

    def test_boundary_subspace_evidence_survives_blind_freeze_and_history(self):
        result, _ = checked_boundary_result()
        self.source.write_bytes(numerical.encoded(result.model.document))
        policy = deepcopy(POLICY)
        policy["low_energy"].update(initial_count=4, max_count=12, minimum_count=4,
                                     allow_empirical_observables=True)
        sizes = [{"shape": [2, 2], "role": "spectrum"}]
        worker = self.worker("boundary", policy, sizes=sizes)
        with patch.object(low, "solve_iterative", return_value=result), contextlib.redirect_stdout(io.StringIO()):
            report = finish(worker, method='matrix_free')
        session = worker.numerical_session
        point = next(series for series in report["size_comparison"]["series"] if series["q"] == 4)["points"][0]
        self.assertFalse(point["candidate_at_this_size"])
        self.assertEqual(point["evidence"]["subspace_status"], "empirically_stable")
        self.assertEqual(point["evidence"]["exterior_status"], "missing_exterior_level")
        self.assertFalse(point["probe_allocation"])
        observations = numerical.read_result(session.runs["p0001"], lambda ref: None if ref["resource"].endswith(".npz") else json.loads(session.resources[ref["resource"]]), session.experiments["p0001"][0])["prefixes"]
        self.assertFalse(observations["lowest_indices_checked"])
        with patch.object(low.slepc_solver, "solve", side_effect=AssertionError("history must not solve")):
            reopened = reopen_numerical(worker.run_root, session.document)
            numerical.validate_history(blind_history(reopened, session.document), session.document)


    def test_complete_pilot_drives_partial_plan_and_preserves_the_archive(self):
        worker = self.worker("mixed")
        with patch.object(dense, "solve", wraps=dense.solve) as solve, contextlib.redirect_stdout(io.StringIO()):
            report = finish(worker)
        self.assertEqual(solve.call_count, 1)
        session = worker.numerical_session
        self.assertEqual([p[1]["method"] for p in session.experiments.values()],
                         ["complete_dense_reference", "iterative_low_energy"])
        experiment_id = session.experiments["p0002"][1]
        self.assertEqual(experiment_id["pilot_allocation"]["status"], "planned")
        self.assertGreater(experiment_id["solver_options"]["initial_count"], POLICY["low_energy"]["initial_count"])
        self.assertEqual(experiment_id["pilot_inputs"][0]["summary"], session.runs["p0001"]["summary"])
        result = session.runs["p0002"]
        self.assertEqual(result["status"], "computed")
        summary = json.loads(session.resources[result['summary']['resource']])
        self.assertEqual(summary['costs']['representation_choice']['selected'], 'sparse')
        self.assertTrue(summary['costs']['operator']['global_matrix_materialized'])
        changed = deepcopy(experiment_id)
        changed['solver_options']['representation'] = 'matrix_free'
        with self.assertRaisesRegex(ValueError, 'planned Hamiltonian representation'):
            numerical.read_result(result, lambda ref: None if ref['resource'].endswith('.npz') else
                json.loads(session.resources[ref['resource']]), session.experiments['p0002'][0], changed)
        with np.load(session.root / result["arrays"]["resource"]) as arrays:
            self.assertEqual(set(arrays.files), {"energies", "states"})
            self.assertLess(arrays["states"].shape[1], arrays["states"].shape[0])
        reopened = reopen_numerical(worker.run_root, session.document)
        self.assertIn(result["low_energy_archive"]["resource"], reopened["files"])
        numerical.validate_history(blind_history(reopened, session.document), session.document)
        partial = json.loads(session.resources[result["prefixes"]["resource"]])
        self.assertEqual(partial["coverage"], "unresolved")
        self.assertFalse(partial["lowest_indices_checked"])
        self.assertTrue(partial["candidate_q"])
        self.assertFalse(any(row["probe_allocation"] for row in partial["prefixes"]))
        self.assertEqual(report["size_comparison"]["computed_spectrum_sizes"], 1)
        for series in report["size_comparison"]["series"]:
            self.assertEqual(series["points"][0]["coverage"], "unresolved")
            self.assertNotIn("splitting_gap_ratio_with_error", series["points"][0])
        self.assertNotIn(b"RESTRICTED_TARGET_CANARY", b"\n".join(session.resources.values()))

    def test_history_pilot_reuse_does_not_reload_arrays_or_solve_again(self):
        policy = deepcopy(POLICY)
        sizes = SIZES[:1]
        first = self.worker("pilot", policy, sizes=sizes)
        with contextlib.redirect_stdout(io.StringIO()):
            finish(first)
        history = blind_history(reopen_numerical(first.run_root, first.numerical_session.document), first.numerical_session.document)
        sizes = [{"shape": [4, 1], "role": "spectrum"}]
        second = self.worker("followup", policy, history, sizes=sizes)
        action = {"arguments": {"shape": [4, 1], "reason": "Reuse a compatible complete pilot."}}
        with patch.object(np, "load", side_effect=AssertionError("metadata-only pilot planning")), \
             patch.object(dense, "solve", side_effect=AssertionError("must reuse the completed pilot")):
            experiment_id = second.dispatch("numerical-study.create_experiment", action["arguments"])
        self.assertEqual(experiment_id["pilot_allocation"]["status"], "planned")
        self.assertTrue(experiment_id["pilot_inputs"][0]["summary"]["resource"].startswith("history/s0001/"))

    def test_requested_block_preserves_observed_counts_and_blind_history(self):
        policy = deepcopy(POLICY)
        policy["low_energy"].update(solver="default")
        worker = self.worker("requested-block", policy)
        with contextlib.redirect_stdout(io.StringIO()):
            finish(worker)
        session = worker.numerical_session
        request = session.experiments["p0002"][1]
        self.assertNotIn("block_padding", request["solver_options"])
        result = session.runs["p0002"]
        self.assertEqual(result["status"], "computed")
        summary = json.loads(session.resources[result["summary"]["resource"]])
        self.assertEqual(summary["returned_count"], len(summary["energies"]))
        self.assertEqual(summary["quality"]["coverage"], "unresolved")
        for attempt in summary["attempts"]:
            self.assertEqual(attempt["working_count"], attempt["requested_count"])
            self.assertEqual(attempt["returned_count"], attempt["requested_count"])
        with patch.object(np, "load", side_effect=AssertionError("metadata-only history")), \
             patch.object(low.slepc_solver, "solve", side_effect=AssertionError("must not solve")):
            reopened = reopen_numerical(worker.run_root, session.document)
            numerical.validate_history(blind_history(reopened, session.document), session.document)
        self.assertNotIn(b"RESTRICTED_TARGET_CANARY", b"\n".join(session.resources.values()))

    def test_retired_solver_and_auxiliary_options_are_not_silently_accepted(self):
        for key, value in [('block_padding', 0), ('subspace_max_basis', 128),
                           ('native_solver', 'arpack'), ('native_max_matvecs', 100), ('solver', 'adaptive')]:
            policy = deepcopy(POLICY)
            policy['low_energy'][key] = value
            with self.subTest(option=key), self.assertRaises((ValueError, numerical.jsonschema.ValidationError)):
                self.worker('retired-option', policy)

    def test_memory_preflight_retains_above_hint_shapes_without_solving(self):
        policy = deepcopy(POLICY)
        policy.update(memory_bytes=129 * 2**20, max_dimension=65536, max_cells=8)
        policy["low_energy"]["memory_bytes"] = policy["memory_bytes"]
        sizes = [
            {"shape": [2, 1], "role": "smoke"},
            {"shape": [6, 1], "role": "spectrum"},
            {"shape": [8, 1], "role": "spectrum"}]
        with patch.object(dense, "solve", side_effect=AssertionError("preflight cannot solve")), \
             patch.object(low, "compile_hamiltonian", side_effect=AssertionError("preflight cannot compile")):
            worker = self.worker("memory-preview", policy, sizes=sizes)
            rows = [worker.dispatch("numerical-study.create_experiment", {"shape": row["shape"], "reason": "Explicit memory preflight."}) for row in sizes]
            self.assertIsNone(worker.dispatch("numerical-study.guide", {})["next"])
        self.assertEqual([row["instance"]["shape"] for row in rows], [[2, 1], [6, 1], [8, 1]])
        self.assertTrue(all(row["availability"] == "ready" for row in rows))
        self.assertTrue(all(row["resource_estimate"]["estimated_peak_bytes"] > policy["memory_bytes"] for row in rows[1:]))
        self.assertEqual(worker.numerical_session.runs, {})
        ref = worker.dispatch("numerical-study.compare_sizes", {"experiment_ids": [row["experiment_id"] for row in rows[1:]], "reason": "Keep uncomputed requested sizes."})
        comparison = json.loads(worker.numerical_session.resources[ref["resource"]])["result"]
        self.assertEqual(comparison["requested_spectrum_sizes"], 2)
        self.assertEqual(comparison["computed_spectrum_sizes"], 0)

    def test_memory_hint_does_not_switch_the_selected_dense_method(self):
        policy = deepcopy(POLICY)
        policy["memory_bytes"] = 136 * 2**20
        policy["low_energy"].update(memory_bytes=policy["memory_bytes"],
                                      dense_pilot_max_dimension=256, max_count=4)
        sizes = [{"shape": [4, 1], "role": "spectrum"}]
        worker = self.worker("dense-estimate", policy, sizes=sizes)
        action = {"arguments": {"shape": worker.control_sizes[0]["shape"], "reason": "Inspect the explicitly requested method."}}
        request = worker.dispatch("numerical-study.create_experiment", action["arguments"])
        self.assertEqual(request["method"], "complete_dense_reference")
        self.assertEqual(request["availability"], "ready")
        self.assertGreater(request["resource_estimate"]["estimated_peak_bytes"], policy["memory_bytes"])
        with patch.object(low, "solve_iterative", side_effect=AssertionError("The estimate cannot switch solvers")), \
             contextlib.redirect_stdout(io.StringIO()):
            finish(worker)
        self.assertEqual(worker.numerical_session.runs["p0001"]["status"], "computed")
        document = worker.numerical_session.experiments["p0001"][0]
        explicit = numerical.method_request(document, policy, method="matrix_free")
        self.assertEqual(explicit["method"], "iterative_low_energy")
        self.assertEqual(explicit["solver_options"]["max_count"], 4)
        policy.pop("low_energy")
        request = numerical.method_request(document, policy)
        self.assertNotIn("availability", request)
        self.assertEqual(request["method"], "complete_dense_reference")
        self.assertGreater(request["resource_estimate"]["estimated_peak_bytes"], policy["memory_bytes"])

    def test_study_and_solver_memory_hints_may_differ(self):
        policy = deepcopy(POLICY)
        policy["memory_bytes"] = 256 * 2**20
        worker = self.worker("solver-estimate", policy)
        selected = worker.dispatch("numerical-study.create_experiment", {"shape": [4, 1], "method": "matrix_free"})
        self.assertEqual(selected["availability"], "ready")
        self.assertEqual(selected["solver_options"]["memory_bytes"], 512 * 2**20)
        self.assertEqual(selected["solver_options"]["max_count"], 24)
        self.assertEqual(worker.numerical_session.policy, policy)

    def test_experiment_memory_hint_preserves_explicit_native_options_and_defaults(self):
        policy = deepcopy(POLICY)
        policy['memory_bytes'] = 512*2**20
        worker = self.worker('experiment-memory', policy)
        requested = {'shape': [4, 1], 'method': 'matrix_free', 'memory_bytes': 256*2**20}
        selected = worker.dispatch('numerical-study.create_experiment', requested)
        self.assertEqual(selected['solver_options']['memory_bytes'], 256*2**20)
        self.assertEqual(selected['memory_bytes'], 256*2**20)
        self.assertEqual(worker.numerical_session.policy, policy)
        explicit = worker.dispatch('numerical-study.create_experiment', {**requested, 'low_energy': policy['low_energy']})
        self.assertEqual(explicit['solver_options']['memory_bytes'], 512*2**20)
        self.assertEqual(explicit['memory_bytes'], 256*2**20)
        self.assertEqual(explicit['solver_options']['max_count'], policy['low_energy']['max_count'])
        self.assertEqual(len(worker.numerical_session.experiments), 2)
        ordinary = worker.dispatch('numerical-study.create_experiment', {'shape': [4, 1], 'method': 'matrix_free'})
        self.assertEqual(ordinary['solver_options']['memory_bytes'], 512*2**20)
        self.assertEqual(worker.numerical_session.policy, policy)

    def test_partial_metadata_cannot_drop_its_archive_or_upgrade_coverage(self):
        worker = self.worker("boundaries")
        with contextlib.redirect_stdout(io.StringIO()):
            finish(worker)
        session = worker.numerical_session
        original = session.runs["p0002"]
        for kind in ("missing_archive", "foreign_physical", "arrays", "coverage", "observations"):
            record = deepcopy(original)
            files = {name: json.loads(raw) for name, raw in session.resources.items() if name.endswith(".json")}
            if kind == "missing_archive":
                record.pop("low_energy_archive")
            elif kind == "foreign_physical":
                files["runs/p0002/low-energy/physical.json"]["instance"]["shape"] = [2, 1]
            elif kind == "arrays":
                record["arrays"]["sha256"] = "0" * 64
            elif kind == "coverage":
                files[record["summary"]["resource"]]["quality"]["coverage"] = "numerically_checked_lowest_prefix"
            else:
                files[record["prefixes"]["resource"]]["lowest_indices_checked"] = True
            with self.subTest(kind=kind), self.assertRaises(ValueError):
                numerical.read_result(record, lambda ref: None if ref["resource"].endswith(".npz") else files[ref["resource"]],
                                      session.experiments["p0002"][0])

    def test_incompatible_pilots_and_unaffordable_windows_are_explicit(self):
        worker = self.worker("pilot-only")
        with contextlib.redirect_stdout(io.StringIO()):
            request = worker.dispatch("numerical-study.create_experiment", {"shape": [2, 1], "reason": "Complete pilot control."})
            worker.dispatch("numerical-study.run", {"experiment_id": request["experiment_id"]})
        session = worker.numerical_session
        pilot = {"physical": session.experiments["p0001"][0],
                 "summary": json.loads(session.resources[session.runs["p0001"]["summary"]["resource"]]),
                 "references": {}}
        target = deepcopy(session.document)
        target["instance"]["shape"] = [3, 1]
        allocation = numerical_program.method_request(target, POLICY, [pilot])
        self.assertEqual(allocation["incompatible_pilots"], 1)
        self.assertEqual(allocation["pilot_allocation"]["reason"], "no_compatible_complete_pilot")
        target["instance"]["shape"] = [4, 1]
        horizon_policy = deepcopy(POLICY)
        horizon_policy["low_energy"]["minimum_count"] = 2
        horizon = numerical_program.method_request(target, horizon_policy, [pilot])
        self.assertEqual(horizon["configured_minimum_count"], 2)
        self.assertEqual(horizon["solver_options"]["minimum_count"], horizon["solver_options"]["initial_count"])
        self.assertGreater(horizon["solver_options"]["minimum_count"], 2)
        policy = deepcopy(POLICY)
        policy["low_energy"].update(initial_count=1, max_count=1)
        allocation = numerical_program.method_request(target, policy, [pilot])
        self.assertEqual(allocation["availability"], "pilot_window_exceeds_allocation")
        self.assertGreater(allocation["pilot_allocation"]["desired_count"], 1)
        pilot["summary"]["energies"] = [0.0] * pilot["summary"]["dimension"]
        allocation = numerical_program.method_request(target, POLICY, [pilot])
        self.assertEqual(allocation["availability"], "pilot_has_no_isolated_prefix")
        self.assertIsNone(allocation["pilot_allocation"]["desired_count"])

    def test_nonconvergence_retains_failed_states_summary_and_history(self):
        policy = deepcopy(POLICY)
        sizes = [{"shape": [4, 1], "role": "spectrum"}]
        policy["low_energy"]["max_iterations"] = 1
        worker = self.worker("failed", policy, sizes=sizes)
        with contextlib.redirect_stdout(io.StringIO()):
            report = finish(worker)
        result = worker.numerical_session.runs["p0001"]
        self.assertEqual(result["status"], "quality_failed")
        summary = json.loads(worker.numerical_session.resources[result["summary"]["resource"]])
        self.assertEqual(summary["returned_count"], 0)
        self.assertTrue(summary["attempts"])
        self.assertEqual(report["size_comparison"]["computed_spectrum_sizes"], 0)
        reopened = reopen_numerical(worker.run_root, worker.numerical_session.document)
        history = blind_history(reopened, worker.numerical_session.document)
        numerical.validate_history(history, worker.numerical_session.document)
        self.assertEqual(history["studies"][0]["attempts"][0]["status"], "quality_failed")

    def test_partial_only_study_does_not_qualify_modular_subspace(self):
        policy = deepcopy(POLICY)
        sizes = [{"shape": [4, 1], "role": "spectrum"}]
        policy["low_energy"]["allow_empirical_observables"] = True
        worker = self.worker("empirical", policy, sizes=sizes)
        with contextlib.redirect_stdout(io.StringIO()):
            report = finish(worker)
        result = worker.numerical_session.runs["p0001"]
        observations = numerical.read_result(result, lambda ref: None if ref["resource"].endswith(".npz") else json.loads(worker.numerical_session.resources[ref["resource"]]), worker.numerical_session.experiments[result["plan"]][0])["prefixes"]
        self.assertEqual(observations["prefix_basis"], "empirical_block_stability_only")
        self.assertTrue(any(r["probe_allocation"] for r in observations["prefixes"]))
        self.assertFalse(observations["lowest_indices_checked"])
        self.assertIsNone(observations["ground_state_degeneracy"])

    def test_underestimated_memory_runs_but_unsupported_method_stays_a_nonresult(self):
        for kind in ("memory", "method"):
            policy = deepcopy(POLICY)
            sizes = [{"shape": [2, 1], "role": "spectrum"}]
            policy["low_energy"].update(dense_pilot_max_dimension=1,
                                         **({"memory_bytes": 1} if kind == "memory" else {"initial_count": 16, "max_count": 16}))
            worker = self.worker(kind, policy, sizes=sizes)
            with contextlib.redirect_stdout(io.StringIO()):
                report = finish(worker)
            result = worker.numerical_session.runs["p0001"]
            if kind == "memory":
                self.assertEqual(result["status"], "computed")
                self.assertEqual(report["size_comparison"]["computed_spectrum_sizes"], 1)
            else:
                self.assertEqual(result["status"], "unavailable")
                self.assertEqual(result["reason"], "complete_spectrum_requires_dense_reference")
                self.assertEqual(report["size_comparison"]["computed_spectrum_sizes"], 0)

class PartialExecutionTest(unittest.TestCase):
    # Reuse the backend fixture lifecycle without importing its test cases.
    setUp = execution_controls.JobsTest.setUp
    tearDown = execution_controls.JobsTest.tearDown
    prepare = execution_controls.JobsTest.prepare
    worker = execution_controls.JobsTest.worker
    done = execution_controls.JobsTest.done
    finish = execution_controls.JobsTest.finish

    def test_low_energy_allocation_allows_a_large_fraction_without_dense_fallback(self):
        # Use the ordinary job process for this complex Hamiltonian. Other
        # studies in this suite use the real-double native runtime.
        document = load(EXAMPLES / "square-fermion.json")
        self.assertEqual(interpret(document).dimension, 64)
        self.source.write_bytes(numerical.encoded(document))
        for solver in ('default', 'robust'):
            policy = deepcopy(POLICY)
            policy.update(max_cells=6, max_runs=1)
            policy['low_energy'].update(dense_pilot_max_dimension=1, initial_count=40, max_count=40, solver=solver)
            self.assertNotIn('memory_bytes', policy)
            task, receipt, job = self.prepare(solver, policy=policy, memory=512*2**20,
                shape=document['instance']['shape'])
            worker = self.worker(solver+'-run', task, receipt)
            worker.dispatch('numerical-study.submit', {'experiment_id': 'p0001'})
            self.done(job)
            worker.dispatch('numerical-study.collect', {'experiment_id': 'p0001'})
            session = worker.numerical_session
            request = session.experiments['p0001'][1]
            self.assertEqual(request.get('availability', 'ready'), 'ready')
            result = session.runs['p0001']
            self.assertEqual(result['status'], 'computed')
            summary = json.loads(session.resources[result['summary']['resource']])
            self.assertEqual(summary['returned_count'], 40)
            self.assertTrue(all(a['native']['algorithm'] == 'block_generalized_Davidson' for a in summary['attempts']))
            reopened = self.finish(worker)
            numerical.validate_history(blind_history(reopened, session.document), session.document)

    def test_solver_memory_hint_is_distinct_from_execution_capacity(self):
        task = self.root / "solver-estimate-task"
        legacy_study_test_support.prepare_task(self.source, task, POLICY)
        original = numerical.task_inputs(task)
        receipt = self.root / "receipt.json"
        jobs.prepare(task, self.pool.root, receipt, threads=1,
                     memory_bytes=256 * 2**20, wall_seconds=20)
        self.assertEqual(numerical.task_inputs(task), original)
        self.assertEqual(json.loads(receipt.read_bytes())["allocation"]["memory_bytes"], 256 * 2**20)
        self.assertEqual(json.loads(receipt.read_bytes())["jobs"], {})
        self.assertEqual(list((self.pool.root / "jobs").iterdir()), [])
        for name, threads, memory in (("memory", 1, 512 * 2**20 + 1), ("threads", 3, 256 * 2**20)):
            with self.subTest(capacity=name):
                pending = self.root / (name + "-receipt.json")
                connected = jobs.prepare(task, self.pool.root, pending, threads=threads,
                                         memory_bytes=memory, wall_seconds=20)
                self.assertEqual(connected["status"], "research_execution_connected")
                allocation = json.loads(pending.read_bytes())["allocation"]
                self.assertEqual((allocation["threads"], allocation["memory_bytes"]), (threads, memory))
                self.assertEqual(json.loads(pending.read_bytes())["jobs"], {})
                prepared_before = set((self.pool.root / "jobs").iterdir())
                preview = jobs.preview(task, self.pool.root, threads=threads, memory_bytes=memory)
                self.assertEqual(preview["status"], "planned")
                self.assertNotIn("admission", preview)
                self.assertEqual((preview["allocation"]["threads"], preview["allocation"]["memory_bytes"]),
                                 (threads, memory))
                self.assertEqual(preview["policy"], POLICY)
                self.assertEqual(set((self.pool.root / "jobs").iterdir()), prepared_before)

                worker = self.worker(name + "-waiting", task, pending)
                selected = worker.dispatch("numerical-study.create_experiment", {
                    "reason": "Retain a valid experiment while its requested allocation is unavailable."})
                self.assertEqual(selected["availability"], "ready")
                submitted = worker.dispatch("numerical-study.submit", {
                    "experiment_id": selected["experiment_id"], "memory_bytes": memory})
                self.job_ids.append(submitted["job"])
                self.assertEqual(submitted["last_observation"]["state"], "PREPARED")
                request = self.pool.prepared(submitted["job"])["specification"]
                self.assertEqual(request["memory_capacity_bytes"], memory)
                self.assertEqual((request["threads"], request["memory_bytes"]), (threads, memory))
                self.assertFalse(self.pool.inspect(submitted["job"])["reservation_held"])
                self.assertEqual(worker.numerical_session.runs, {})
                self.assertEqual(worker.numerical_session.policy, POLICY)
                self.assertEqual(numerical.task_inputs(task), original)

    def test_preview_reports_native_requirements_without_memory_hint_refusal(self):
        from autotqft.realization import matrix_free
        document = json.loads(self.source.read_bytes())
        document['instance']['shape'] = [1, 4]
        self.source.write_bytes(numerical.encoded(document))
        operator = matrix_free.compile_hamiltonian(document, memory_bytes=512*2**20)
        memory_hint = low.iterative_storage_estimate(interpret(document), 8, working_count=8,
            max_iterations=800, dtype=operator.dtype, local_matrix_bytes=operator.local_matrix_bytes)['estimated_peak_bytes']-1
        for solver in ('default', 'robust'):
            policy = deepcopy(POLICY)
            policy.update(memory_bytes=memory_hint, max_dimension=1024, max_cells=5)
            policy['low_energy'].update(dense_pilot_max_dimension=4, initial_count=8, max_count=8,
                memory_bytes=memory_hint, solver=solver)
            task=self.root/(solver+'-task');legacy_study_test_support.prepare_task(self.source,task,policy)
            original=numerical.task_inputs(task)
            with patch.object(low.slepc_solver,'solve',side_effect=AssertionError('Preflight cannot solve')):
                report=jobs.preview(task,self.pool.root,threads=2,memory_bytes=512*2**20)
                request=report['supplied_instance_preflight']
                self.assertEqual(request['resource_estimate']['working_count'],8)
                self.assertNotIn('availability',request)
                self.assertGreater(request['resource_estimate']['estimated_peak_bytes'],memory_hint)
                self.assertEqual(request['solver_options']['initial_count'],8)
                self.assertEqual(request['solver_options']['max_count'],8)
                self.assertEqual(request['solver_options']['solver'],solver)
            self.assertEqual(numerical.task_inputs(task),original)
        self.assertEqual(list((self.pool.root/'jobs').iterdir()),[])

    def test_preview_reserves_robust_for_a_wide_requested_block(self):
        document=json.loads(self.source.read_bytes());document['instance']['shape']=[1,3]
        self.source.write_bytes(numerical.encoded(document))
        for solver in ('default','robust'):
            policy=deepcopy(POLICY);policy.update(memory_bytes=512*2**20,max_cells=3)
            policy['low_energy'].update(dense_pilot_max_dimension=4,initial_count=16,max_count=16,solver=solver)
            task=self.root/(solver+'-task');legacy_study_test_support.prepare_task(self.source,task,policy)
            with patch.object(low.slepc_solver,'solve',side_effect=AssertionError('Preflight cannot solve')):
                report=jobs.preview(task,self.pool.root,threads=2,memory_bytes=512*2**20)
                self.assertNotIn('availability',report['supplied_instance_preflight'])
                self.assertEqual(report['supplied_instance_preflight']['resource_estimate']['working_count'],16)
        self.assertEqual(list((self.pool.root/'jobs').iterdir()),[])

    def test_complete_pilot_and_partial_job_reconnect_with_uncomputed_size_and_history(self):
        self.source.write_bytes(numerical.encoded(noncommuting_model()))
        policy = deepcopy(POLICY)
        policy.update(max_cells=10, max_dimension=2**20, memory_bytes=512 * 2**20)
        task, receipt, job = self.prepare("partial", policy=policy, memory=512 * 2**20, shape=[2, 1])
        initial = self.worker("initial", task, receipt)
        initial.dispatch("numerical-study.submit", {"experiment_id": "p0001"})
        self.done(job)
        initial.dispatch("numerical-study.collect", {"experiment_id": "p0001"})
        experiment_id = initial.dispatch("numerical-study.create_experiment", {"shape": [4, 1], "reason": "Use the retained complete pilot for a larger window."})
        self.assertEqual(experiment_id["pilot_allocation"]["status"], "planned")
        second = initial.dispatch("numerical-study.submit", {"experiment_id": "p0002"})
        self.job_ids.append(second["job"])
        self.done(second["job"])
        fresh = self.worker("fresh", task, receipt)
        with patch.object(low.slepc_solver, "solve", side_effect=AssertionError("collection must not solve")), \
             patch.object(np, "load", side_effect=AssertionError("collection must not load arrays")):
            for key in ("p0001", "p0002"):
                fresh.dispatch("numerical-study.collect", {"experiment_id": key})
        uncomputed = fresh.dispatch("numerical-study.create_experiment", {"shape": [10, 1], "reason": "Plan the next size without executing it in this control."})
        self.assertEqual(uncomputed["availability"], "ready")
        self.assertGreater(uncomputed["resource_estimate"]["estimated_peak_bytes"], policy["memory_bytes"])
        ref = fresh.dispatch("numerical-study.compare_sizes", {"experiment_ids": ["p0002", "p0003"], "reason": "Retain incomplete size coverage."})
        comparison = json.loads(fresh.numerical_session.resources[ref["resource"]])["result"]
        self.assertEqual(comparison["size_coverage"], "incomplete")
        reopened = self.finish(fresh)
        session = fresh.numerical_session
        self.assertEqual(len(session.runs), 2)
        self.assertIn("low_energy_archive", session.runs["p0002"])
        numerical.validate_history(blind_history(reopened, session.document), session.document)
        progress = fresh.dispatch("numerical-study.progress", {"experiment_id": "p0002"})["events"]
        self.assertTrue(any(e["phase"] == "eigensolve_return" for e in progress))
        self.assertNotIn("first-round.json", reopened["files"])


if __name__ == "__main__":
    unittest.main()
