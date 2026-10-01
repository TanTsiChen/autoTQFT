"""Actual small persistent studies, immutable producer joins and blind reconnection."""

from copy import deepcopy
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time
import unittest
from unittest.mock import patch

from autotqft.dshworker import Worker, WorkerRefused
from autotqft.realization import numerical_program as numerical, numerical_jobs as jobs
from autotqft.realization import numerical_execution as execution
from autotqft.realization.observables_test import two_spins
from autotqft.realization.study_handoff import reopen_numerical


MIB = 1024 ** 2
POLICY = {"max_dimension": 16, "max_cells": 2, "max_runs": 2, "quality_tolerance": 1e-9}


def wait_for(function, seconds=20):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        result = function()
        if result:
            return result
        time.sleep(.1)
    raise AssertionError("The small numerical job did not reach its expected state.")


def blind_history(study, physical):
    entry = {k: deepcopy(v) for k, v in study.items() if k != "files"}
    previous = json.loads(study["files"]["inputs/history.json"]) if "inputs/history.json" in study["files"] else {
        "model_binding": numerical.binding(numerical.encoded(physical)), "studies": []}
    entry["files"] = {name: raw.decode() for name, raw in study["files"].items()
                      if name != "inputs/history.json" and not name.startswith("history/")}
    previous["studies"].append(entry)
    return previous


class JobsTest(unittest.TestCase):
    def test_measurement_option_recovery_submits_collects_and_reopens(self):
        task, receipt, worker = self.solved_checkpoint()
        self.addCleanup(worker.close)
        request = {'experiment_id': 'p0001', 'kind': 'entanglement', 'qs': [1], 'regions': [[0]],
                   'reason': 'Recover a request at its owner, then consume the unchanged scientific result.'}
        session = worker.numerical_session
        original_jobs = set(session.jobs)
        with self.assertRaisesRegex(WorkerRefused, "kind='entanglement'.*does not accept: tolerance"):
            self.checkpoint_call(worker, 'submit', measurement={**request, 'tolerance': 1e-7})
        self.assertEqual(set(session.jobs), original_jobs)
        direct = self.checkpoint_call(worker, 'measure', **request)
        launched = self.launch_measurement(worker, request)
        collected = self.checkpoint_call(worker, 'collect', job=launched['job'])['measurement']
        self.assertEqual(self.measured(worker, collected)['result'], self.measured(worker, direct)['result'])
        structure = self.checkpoint_call(worker, 'read', resource=collected['resource'], keys_only=True,
            json_paths=[['request'], ['result', 'regions'], ['status']])['selections']
        self.assertEqual([row['value_type'] for row in structure], ['object', 'array', 'string'])
        self.assertEqual(json.loads(structure[1]['text']), [])
        read = self.checkpoint_call(worker, 'read', resource=collected['resource'], json_path=['result'])
        self.assertEqual(json.loads(read['text']), self.measured(worker, direct)['result'])
        self.assert_reopen(worker)
        resumed = self.branch('recovered', task, receipt, worker)
        self.addCleanup(resumed.close)
        again = self.checkpoint_call(resumed, 'collect', job=launched['job'])['measurement']
        self.assertEqual(again, collected)
        self.finish(resumed)

    def check_mes_measurement_followthrough(self, *, native):
        import numpy as np
        from autotqft.lattice.model import interpret
        from autotqft.realization import observables as obs, dense_reference, mps
        task, receipt, worker, mes_request, _ = self.mes_checkpoint(native=native)
        self.addCleanup(worker.close)
        mes_request.pop('boundary_cycle')
        mes = self.checkpoint_call(worker, 'measure', **mes_request)
        self.assertEqual(mes['status'], 'computed')
        selection = [{'measurement': mes['resource'], 'basis_index': 0,
                      'column_order': [0, 1] if native else [0]}]
        space = next(iter(interpret(worker.numerical_session.document).spaces.values()))
        operator = next(name for name in space.definitions if np.array_equal(
            np.asarray(space.matrix(name), np.complex128), np.diag([.5, -.5]) if native else np.diag([1., -1.])))
        operators = [{'factor_index': i, 'operator': operator} for i in (0, 1)]
        request = {'kind': 'products', 'mes_bases': selection, 'correlation_operators': operators,
                   'reason': 'Measure retained physical MES rays without declaring a torus cycle.'}
        with patch.object(dense_reference, 'solve', side_effect=AssertionError('No new ED solve')), \
             patch.object(mps, 'solve', side_effect=AssertionError('No new DMRG solve')):
            products = self.checkpoint_call(worker, 'measure', **request)
            self.assertEqual(products['status'], 'computed')
            result = self.measured(worker, products)
            self.assertEqual(result['source_measurements'], [{k: mes[k] for k in ('resource', 'sha256', 'byte_count')}])
            self.assertIn('selected_gram_matrix', result['state_selection'])
            correlation = self.checkpoint_call(worker, 'analyze_correlations', measurement=products['resource'],
                operators=operators, state={'q': 2 if native else 1}, momenta=[[0., 0.]],
                reason='The retained product consumer must keep the actual selected span metric.')
            self.assertEqual(correlation['status'], 'computed')
            # Entropy supports persistent execution in both representations.
            request = {'kind': 'entanglement', 'mes_bases': selection,
                       'regions': [[2, 0]] if native else [[0]], 'reason': 'Retained MES entropy after product measurement.'}
            preview = self.checkpoint_call(worker, 'estimate_measurement', **request)
            direct = self.checkpoint_call(worker, 'measure', **request)
            self.assertEqual(direct['status'], 'computed')
            self.assertEqual(direct['request'], preview['request'])
        launch = self.launch_measurement(worker, request)
        collected = self.checkpoint_call(worker, 'collect', job=launch['job'])['measurement']
        self.assertEqual(self.measured(worker, collected)['status'], 'computed')
        repeated = self.checkpoint_call(worker, 'collect', job=launch['job'])
        self.assertEqual(repeated['measurement'], collected)
        self.assertEqual(json.loads(self.checkpoint_call(worker, 'read',
                         resource=repeated['measurement']['resource'], json_path=['status'])['text']), 'computed')
        actual, expected = (self.measured(worker, ref)['result'] for ref in (collected, direct))
        self.assertEqual(actual['regions'], expected['regions'])
        index = 2 if native else 1
        unavailable_call = ('autotqft.realization.mps_observables.selected_entanglement' if native else
                            'autotqft.realization.numerical_program._measure_frame')
        with patch(unavailable_call, side_effect=dense_reference.ReferenceUnavailable('Controlled unsupported contraction')):
            missing = self.checkpoint_call(worker, 'measure', **request)
        self.assertEqual(missing['status'], 'unavailable')
        self.checkpoint_call(worker, 'compare_measurements', quantity='entropy_nats', comparison='refinement',
            samples=[{'measurement': ref['resource'], 'region_index': 0, 'state_index': index} for ref in (direct, missing)],
            correspondence='Same physical column even when a contraction is unavailable.',
            reason='Failure must retain the selected state and not become a different scientific input.')
        self.checkpoint_call(worker, 'compare_measurements', quantity='entropy_nats', comparison='refinement',
            samples=[{'measurement': ref['resource'], 'region_index': 0, 'state_index': index} for ref in (direct, collected)],
            correspondence='The same retained physical ray measured directly and through C.',
            reason='Execution placement does not change state identity.')
        if native:
            tee_request = {**request, 'kind': 'tee', 'regions': [[0], [1], [2]], 'construction': 'kitaev_preskill'}
            tee_direct = self.checkpoint_call(worker, 'measure', **tee_request)
            tee_job = self.launch_measurement(worker, tee_request)
            tee_collected = self.checkpoint_call(worker, 'collect', job=tee_job['job'])['measurement']
            self.assertEqual(self.measured(worker, tee_collected)['result']['states'],
                             self.measured(worker, tee_direct)['result']['states'])
            self.checkpoint_call(worker, 'compare_measurements', quantity='gamma_estimate_nats', comparison='refinement',
                samples=[{'measurement': ref['resource'], 'state_index': 2} for ref in (tee_direct, tee_collected)],
                correspondence='Identical finite subtraction on the second retained coherent column.',
                reason='The comparison must preserve selected-state identity beyond the anchor MPS.')
        with self.assertRaisesRegex(WorkerRefused, 'boundary cycles'):
            self.checkpoint_call(worker, 'measure', kind='modular_s', mes_bases=selection*2,
                                 reason='Ordinary measurements cannot invent missing modular cycles.')
        physical = worker.numerical_session.document
        history = blind_history(self.finish(worker), physical)
        destination = self.root/'mes-followup-task'
        numerical.prepare_task(self.source, destination, {**POLICY, 'max_cells': 4, 'max_runs': 0},
                               history=history, history_run=worker.run_root)
        later = self.worker('mes-followup', destination)
        self.addCleanup(later.close)
        request['mes_bases'] = [{**row, 'measurement': 'history/s0001/'+row['measurement']} for row in selection]
        again = self.checkpoint_call(later, 'measure', **request)
        self.assertEqual(self.measured(later, again)['result']['regions'], expected['regions'])
        self.finish(later)

    def test_ed_mes_products_and_entropy_compose_through_c_and_history(self):
        self.check_mes_measurement_followthrough(native=False)

    def test_mps_mes_products_and_entropy_compose_through_c_and_history(self):
        self.check_mes_measurement_followthrough(native=True)

    def check_historical_mes_entropy_comparisons(self, *, native):
        from autotqft.realization.mps_test import document, OPTIONS, add
        from autotqft.realization.study_handoff import export_numerical
        physical = document('spin_half', shape=[2, 2])
        physical['terms'], physical['domains'] = [], {}
        for i in range(4):
            add(physical, -1, [('z', i), ('z', (i+1) % 4)])
        self.source.write_bytes(numerical.encoded(physical))
        task = self.root/'original-task'
        numerical.prepare_task(self.source, task, {**POLICY, 'max_cells': 4})
        worker = self.worker('original', task)
        self.addCleanup(worker.close)
        physical = worker.numerical_session.document
        ids = []
        for seed in ((0, 2) if native else (0,)):
            options = {'method': 'dmrg', 'mps_options': OPTIONS, 'seed': seed} if native else {'method': 'dense'}
            key = self.checkpoint_call(worker, 'create_experiment', **options)['experiment_id']
            self.assertEqual(self.checkpoint_call(worker, 'run', experiment_id=key)['status'], 'computed')
            ids.append(key)
        source = {'candidate_experiment_ids': ids} if native else {'experiment_id': ids[0], 'qs': [2]}
        mes = self.checkpoint_call(worker, 'measure', kind='mes', **source, regions=[[0, 2]],
            mes_options={'starts': 12, 'seed': 3}, reason='Finite pure-state history control, without a phase claim.')
        selection = [{'measurement': mes['resource'], 'basis_index': 0, 'column_order': [1, 0]}]
        requests = {
            'entanglement': {'kind': 'entanglement', 'regions': [[0], [1]]},
            'tee': {'kind': 'tee', 'regions': [[0], [1], [2]], 'construction': 'kitaev_preskill'}}

        def measurements(actor, bases):
            return {kind: [self.checkpoint_call(actor, 'measure', **request, mes_bases=bases,
                reason='Reuse the selected MES rays; this is a finite subtraction, not TEE evidence.')
                for _ in range(2)] for kind, request in requests.items()}

        def comparisons(refs, prefix=''):
            return {quantity: {'quantity': quantity, 'comparison': 'region',
                'samples': [{'measurement': prefix+ref['resource'], 'state_index': 2,
                             **({'region_index': index} if kind == 'entanglement' else {})}
                            for index, ref in enumerate(refs[kind])],
                'correspondence': 'The same saved physical ray in its original coordinates.',
                'reason': 'Namespace transport must not alter the measured state or scalar.'}
                for quantity, kind in [('entropy_nats', 'entanglement'), ('renyi2_nats', 'entanglement'),
                                       ('gamma_estimate_nats', 'tee')]}

        def compare(actor, call):
            ref = self.checkpoint_call(actor, 'compare_measurements', **call)
            value = self.measured(actor, ref)
            return [point for family in value['result']['families'] for point in family['points']]

        refs = measurements(worker, selection)
        expected = {quantity: [point['value_nats'] for point in compare(worker, call)]
                    for quantity, call in comparisons(refs).items()}
        original_bytes = {ref['resource']: worker.numerical_session.resources[ref['resource']]
                          for ref in worker.numerical_session.ledger['measurements']}
        history = blind_history(self.finish(worker), physical)
        for supplied_states in (False, True):
            name = 'with-states' if supplied_states else 'text-only'
            task = self.root/(name+'-task')
            numerical.prepare_task(self.source, task, {**POLICY, 'max_cells': 4, 'max_runs': 0},
                history=history, **({'history_run': worker.run_root} if supplied_states else {}))
            receiver = self.worker(name, task)
            self.addCleanup(receiver.close)
            calls = comparisons(refs, 'history/s0001/')

            def check_history(actor):
                for quantity, call in calls.items():
                    points = compare(actor, call)
                    self.assertEqual([point['value_nats'] for point in points], expected[quantity])
                    self.assertTrue(all(source['source_run']['resource'].startswith('history/s0001/')
                                        for point in points for source in point['state_sources']))

            check_history(receiver)
            if supplied_states:
                # Current m0001 deliberately collides with the original MES ID;
                # it is an entropy observation, not a MES basis.
                selected = [{**row, 'measurement': 'history/s0001/'+row['measurement']} for row in selection]
                current = measurements(receiver, selected)
                self.assertEqual(current['entanglement'][0]['resource'], mes['resource'])
                check_history(receiver)
                for call in comparisons(current).values():
                    compare(receiver, call)
                # Completed scalars need no state payload after archival or
                # continuation. The next consumer must still resolve the MES.
                archive = self.root/'results-checkpoint'
                export_numerical(receiver.run_root, archive, physical, stage='research', retain_states=[])
                receiver.close()
                receiver = Worker(self.root/'continued', 'numerical-study',
                                  numerical_task=task, numerical_context=archive)
                self.addCleanup(receiver.close)
                check_history(receiver)
                for call in comparisons(current).values():
                    compare(receiver, call)
            completed = self.finish(receiver)
            if supplied_states:
                next_task = self.root/'second-history-task'
                numerical.prepare_task(self.source, next_task, {**POLICY, 'max_cells': 4, 'max_runs': 0},
                                       history=blind_history(completed, physical))
                later = self.worker('second-history', next_task)
                self.addCleanup(later.close)
                # s0002 records already qualified references to s0001. Joining
                # the original and remeasured observations must preserve that.
                for quantity, call in comparisons(current, 'history/s0002/').items():
                    call['samples'][0] = calls[quantity]['samples'][0]
                    points = compare(later, call)
                    self.assertEqual([point['value_nats'] for point in points], expected[quantity])
                self.finish(later)
        self.assertEqual({key: worker.numerical_session.resources[key] for key in original_bytes}, original_bytes)
        reopen_numerical(worker.run_root, physical)

    def test_historical_ed_mes_entropy_comparisons_survive_archive_and_another_history(self):
        self.check_historical_mes_entropy_comparisons(native=False)

    def test_historical_mps_mes_entropy_comparisons_survive_archive_and_another_history(self):
        self.check_historical_mes_entropy_comparisons(native=True)

    def bound_state_reads(self, operation):
        """Count actual full-payload checks, not ordinary deserialization or copies."""
        from collections import Counter
        from autotqft.realization import resource_read, numerical_storage, low_energy_run
        counts = Counter()
        original_read, original_binding = resource_read.read_file, low_energy_run._binding

        def read(root, name, *args, **kwargs):
            if name.endswith(('.npz', '.h5')) and kwargs.get('check_only'):
                counts[(Path(root)/name).resolve()] += 1
            return original_read(root, name, *args, **kwargs)

        def binding(path):
            if Path(path).suffix in {'.npz', '.h5'}:
                counts[Path(path).resolve()] += 1
            return original_binding(path)

        with patch.object(resource_read, 'read_file', side_effect=read), \
             patch.object(numerical_storage, 'read_file', side_effect=read), \
             patch.object(low_energy_run, '_binding', side_effect=binding):
            result = operation()
        return result, counts

    def test_state_measurements_reopen_and_exports_check_each_payload_once(self):
        from autotqft.realization.mps_test import document, OPTIONS
        from autotqft.realization.study_handoff import export_numerical
        for method in ('dense', 'matrix_free', 'dmrg'):
            with self.subTest(method=method):
                source = self.root/(method+'-read-model.json')
                source.write_bytes(numerical.encoded(document('spin_half', shape=[2, 2])))
                task = self.root/(method+'-read-task')
                numerical.prepare_task(source, task, {**POLICY, 'max_cells': 4})
                worker = self.worker(method+'-read-run', task)
                self.addCleanup(worker.close)
                options = {'method': method, 'reason': 'A finite state for read and reuse qualification.'}
                if method == 'dmrg':
                    options['mps_options'] = OPTIONS
                elif method == 'matrix_free':
                    options['low_energy'] = {'dense_pilot_max_dimension': 1, 'initial_count': 2,
                                            'max_count': 4, 'memory_bytes': 512*MIB}
                key = self.checkpoint_call(worker, 'create_experiment', **options)['experiment_id']
                self.assertEqual(self.checkpoint_call(worker, 'run', experiment_id=key)['status'], 'computed')
                session = worker.numerical_session
                selected = numerical.experiment(session, key)
                array = (selected.root/selected.record['arrays']['resource']).resolve()
                metadata = (lambda: numerical.mps_source(session, key)) if method == 'dmrg' else (
                    lambda: numerical._retained_frame_bytes(session, key))
                _, reads = self.bound_state_reads(metadata)
                self.assertEqual(dict(reads), {})
                request = {'experiment_id': key, 'kind': 'entanglement', 'regions': [[0]],
                           'reason': 'Measure original states through the public interface.'}
                if method != 'dmrg':
                    request['qs'] = [1]
                results = []
                for _ in range(2):
                    measured, reads = self.bound_state_reads(lambda: self.checkpoint_call(worker, 'measure', **request))
                    self.assertEqual(measured['status'], 'computed')
                    self.assertEqual(dict(reads), {array: 1})
                    results.append(self.measured(worker, measured)['result'])
                self.assertEqual(*results)
                expected = self.finish(worker)
                physical = session.document
                reopened, reads = self.bound_state_reads(lambda: reopen_numerical(worker.run_root, physical))
                self.assertEqual(reopened, expected)
                self.assertEqual(dict(reads), {array: 1})
                linked_task = self.root/(method+'-linked-history-task')
                history = blind_history(expected, physical)
                _, reads = self.bound_state_reads(lambda: numerical.prepare_task(
                    source, linked_task, {**POLICY, 'max_cells': 4}, history=history, history_run=worker.run_root))
                self.assertEqual(dict(reads), {array: 1})
                linked, reads = self.bound_state_reads(lambda: self.worker(method+'-linked-history-run', linked_task))
                self.addCleanup(linked.close)
                self.assertEqual(dict(reads), {array: 1})
                text_task = self.root/(method+'-text-history-task')
                numerical.prepare_task(source, text_task, {**POLICY, 'max_cells': 4},
                                       history=history)
                text_worker = self.worker(method+'-text-history-run', text_task)
                self.addCleanup(text_worker.close)
                for verb in ('estimate_measurement', 'measure'):
                    with self.assertRaisesRegex(WorkerRefused, 'states were not supplied'):
                        self.checkpoint_call(text_worker, verb,
                            **{**request, 'experiment_id': 'history/s0001/'+key})
                portable_task = self.root/(method+'-portable-history-task')
                numerical.prepare_task(source, portable_task, {**POLICY, 'max_cells': 4}, history=history)
                staged = portable_task/'frames/s0001'/selected.record['arrays']['resource']
                staged.parent.mkdir(parents=True)
                shutil.copyfile(array, staged)
                portable, reads = self.bound_state_reads(lambda: self.worker(method+'-portable-history-run', portable_task))
                self.addCleanup(portable.close)
                retained = numerical.retained_state_path(portable.numerical_session, 'history/s0001/'+key)
                self.assertEqual(dict(reads), {staged.resolve(): 1, retained.resolve(): 1})
                for states in (None, []):
                    output = self.root/(method+('-all-export' if states is None else '-results-export'))
                    _, reads = self.bound_state_reads(lambda: export_numerical(worker.run_root, output, physical, retain_states=states))
                    self.assertEqual(reads.pop(array), 1)
                    self.assertEqual(len(reads), 1 if states is None else 0)
                    self.assertTrue(all(n == 1 for n in reads.values()))
                    self.assertEqual(reopen_numerical(output, physical), expected)
                # A new public operation cannot reuse an earlier successful check.
                original = array.read_bytes()
                array.write_bytes(original[:-1]+bytes([original[-1] ^ 1]))
                try:
                    with self.assertRaises(ValueError):
                        reopen_numerical(worker.run_root, physical)
                    loader = numerical.retained_mps if method == 'dmrg' else numerical.retained_frame
                    with self.assertRaises(ValueError):
                        loader(session, key, 512*MIB)
                finally:
                    array.write_bytes(original)

    def test_collected_and_historical_reopen_reuse_checks_within_one_operation(self):
        from autotqft.realization.study_handoff import export_numerical, study_history
        task, receipt, worker = self.solved_checkpoint()
        self.addCleanup(worker.close)
        selected = numerical.experiment(worker.numerical_session, 'p0001')
        array = (selected.root/selected.record['arrays']['resource']).resolve()
        physical = worker.numerical_session.document
        expected = self.finish(worker)
        value, reads = self.bound_state_reads(lambda: reopen_numerical(worker.run_root, physical))
        self.assertEqual(value, expected)
        self.assertEqual(dict(reads), {array: 1})
        output = self.root/'collected-independent'
        _, reads = self.bound_state_reads(lambda: export_numerical(worker.run_root, output, physical))
        self.assertEqual(reads.pop(array), 1)
        self.assertEqual(list(reads.values()), [1])
        history_task = self.root/'history-read-task'
        numerical.prepare_task(self.source, history_task, POLICY,
                               history=study_history(expected, physical), history_run=worker.run_root)
        historical = self.worker('history-read-worker', history_task)
        self.addCleanup(historical.close)
        for _ in range(2):
            self.assertEqual(self.checkpoint_call(historical, 'measure', experiment_id='history/s0001/p0001',
                kind='entanglement', qs=[1], regions=[[0]], reason='Reuse an original C frame.')['status'], 'computed')
        expected_history = self.finish(historical)
        value, reads = self.bound_state_reads(lambda: reopen_numerical(historical.run_root, physical))
        self.assertEqual(value, expected_history)
        self.assertEqual(dict(reads), {array: 1})
        output = self.root/'history-independent'
        _, reads = self.bound_state_reads(lambda: export_numerical(historical.run_root, output, physical))
        self.assertEqual(reads.pop(array), 1)
        self.assertEqual(list(reads.values()), [1])
        self.assertEqual(reopen_numerical(output, physical), expected_history)

    def assert_results_archive(self, worker, expected):
        """Completed observables survive without native state files or the original study."""
        from autotqft.realization.study_handoff import export_numerical
        output = self.root/'scientific-results-export'
        physical = worker.numerical_session.document
        export_numerical(worker.run_root, output, physical, retain_states=[])
        self.assertFalse(list(output.rglob('*.npz')) + list(output.rglob('*.h5')))
        worker.close()
        hidden = worker.run_root.with_name(worker.run_root.name+'-temporarily-unavailable')
        worker.run_root.rename(hidden)
        try:
            self.assertEqual(reopen_numerical(output, physical), expected)
        finally:
            hidden.rename(worker.run_root)

    def test_ed_mes_action_results_are_readable_without_state_payloads(self):
        task, receipt, worker, request, _ = self.mes_checkpoint()
        self.addCleanup(worker.close)
        mes = self.checkpoint_call(worker, 'measure', **request)
        self.assertEqual(mes['status'], 'computed')
        action = {'kind': 'mapping_class',
                  'mes_bases': [{'measurement': mes['resource'], 'basis_index': 0, 'column_order': [0]}],
                  'action': [{'factor_permutation': [0, 1]}], 'mapping_class': 'identity',
                  'cycle_action': [[1, 0], [0, 1]], 'framing': 'Identity without phase',
                  'reason': 'Qualify storage of the actual projected action, without an order claim.'}
        self.assertEqual(self.checkpoint_call(worker, 'measure', **action)['status'], 'computed')
        self.assert_results_archive(worker, self.finish(worker))

    def test_unmeasured_historical_states_can_be_explicitly_omitted(self):
        from autotqft.realization.study_handoff import export_numerical
        for method in ('dense', 'matrix_free', 'dmrg'):
            with self.subTest(method=method):
                _, _, _, worker, _ = self.historical_control(method)
                expected = self.finish(worker)
                output = self.root/(method+'-unmeasured-results')
                info = export_numerical(worker.run_root, output, worker.numerical_session.document, retain_states=[])
                self.assertEqual(info['omitted_states'], ['history/s0001/p0001'])
                self.assertEqual(reopen_numerical(output, worker.numerical_session.document), expected)
                again = self.root/(method+'-unmeasured-again')
                export_numerical(output, again, worker.numerical_session.document)
                self.assertEqual(reopen_numerical(again, worker.numerical_session.document), expected)
                self.assertFalse(list(again.rglob('*.npz')) + list(again.rglob('*.h5')))

    def test_results_only_export_keeps_c_measurements_and_cross_size_analysis(self):
        from autotqft.realization.study_handoff import export_numerical, study_history
        from autotqft.realization.research_report import numerical_report
        from autotqft.realization.resource_read import copy_file
        task, receipt, worker = self.solved_checkpoint()
        self.addCleanup(worker.close)
        request = {'experiment_id': 'p0001', 'kind': 'entanglement', 'qs': [1],
                   'regions': [[0]], 'reason': 'Retain an actual C measurement before state retirement.'}
        job = self.launch_measurement(worker, request)
        self.assertEqual(self.checkpoint_call(worker, 'collect', job=job['job'])['status'], 'computed')
        second = self.checkpoint_call(worker, 'create_experiment', shape=[2, 1],
                                     reason='A second finite size for retained-spectrum analysis.')
        self.assertEqual(self.checkpoint_call(worker, 'run', experiment_id=second['experiment_id'])['status'], 'computed')
        expected = self.finish(worker)
        physical = worker.numerical_session.document
        worker.close()
        output = self.root/'results-only'

        def no_state_copy(source, destination):
            self.assertNotIn(Path(source).suffix, ('.npz', '.h5'))
            return copy_file(source, destination)

        with patch('autotqft.realization.resource_read.copy_file', side_effect=no_state_copy):
            exported = export_numerical(worker.run_root, output, physical, retain_states=[])
        self.assertEqual(exported['retained_states'], [])
        self.assertEqual(exported['omitted_states'], ['p0001', 'p0002'])
        self.assertGreater(exported['omitted_state_bytes'], 0)
        self.assertFalse(list(output.rglob('*.npz')))
        sources = output/'numerical/sources/p0001'
        self.assertTrue(list(sources.rglob('*.py')))
        # These disposable original owners have no remaining consumers.
        self.job_ids.clear()
        shutil.rmtree(self.pool.root)
        shutil.rmtree(worker.run_root)
        self.assertEqual(reopen_numerical(output, physical), expected)
        self.assertIn('Original frozen numerical analysis', numerical_report(output, base=self.root))
        again = self.root/'results-again'
        export_numerical(output, again, physical)
        self.assertEqual(reopen_numerical(again, physical), expected)
        with self.assertRaisesRegex(ValueError, 'unavailable'):
            export_numerical(output, self.root/'cannot-recover', physical, retain_states=['p0001'])
        next_task = self.root/'results-followup-task'
        numerical.prepare_task(self.source, next_task, POLICY,
                               history=study_history(expected, physical), history_run=output)
        next_worker = self.worker('results-followup', next_task)
        self.addCleanup(next_worker.close)
        self.assertFalse(any(f['states_available'] for h in self.checkpoint_call(next_worker, 'describe')['history'] for f in h['frames']))
        comparison = self.checkpoint_call(next_worker, 'compare_sizes',
            experiment_ids=['history/s0001/p0001', 'history/s0001/p0002'], qs=[1],
            reason='Compare the original spectra without loading or recomputing states.')
        self.assertIn('resource', comparison)
        with patch.object(numerical.dense_reference, 'solve', side_effect=AssertionError('No implicit re-solve')):
            with self.assertRaises(WorkerRefused):
                self.checkpoint_call(next_worker, 'measure', **{**request, 'experiment_id': 'history/s0001/p0001'})
        self.finish(next_worker)
        # Small actual source snapshots are retained and checked, including on
        # re-export. Losing them must not silently become a metadata-only archive.
        saved = sorted(sources.rglob('*.py'))[0]
        raw = saved.read_bytes()
        saved.chmod(0o644)
        saved.write_bytes(raw+b'\n# changed after export\n')
        with self.assertRaises(ValueError):
            reopen_numerical(output, physical)
        saved.write_bytes(raw)
        shutil.rmtree(sources)
        with self.assertRaises(ValueError):
            reopen_numerical(output, physical)
        self.assertEqual(reopen_numerical(again, physical), expected)

    def test_selective_ed_and_mps_exports_preserve_selected_measurements(self):
        from autotqft.realization.study_handoff import export_numerical, study_history
        from autotqft.realization.mps_test import document, OPTIONS
        for method in ('dense', 'matrix_free', 'dmrg'):
            with self.subTest(method=method):
                source = self.root/(method+'-selection-model.json')
                source.write_bytes(numerical.encoded(document('spin_half', shape=[2, 2])))
                task = self.root/(method+'-selection-task')
                policy = {**POLICY, 'max_cells': 4, 'max_runs': 3}
                numerical.prepare_task(source, task, policy)
                worker = self.worker(method+'-selection', task)
                self.addCleanup(worker.close)
                measured = None
                for index in range(2):
                    options = {'method': method, 'reason': 'Qualify selected state retention with actual finite states.'}
                    if method == 'dmrg':
                        options['mps_options'] = OPTIONS
                        if index:
                            options['initial_experiment_id'] = 'p0001'
                    if method == 'matrix_free':
                        options['low_energy'] = {'dense_pilot_max_dimension': 1, 'initial_count': 2,
                                                'max_count': 4, 'memory_bytes': 512*MIB}
                    key = self.checkpoint_call(worker, 'create_experiment', **options)['experiment_id']
                    self.assertEqual(self.checkpoint_call(worker, 'run', experiment_id=key)['status'], 'computed')
                    request = {'experiment_id': key, 'kind': 'entanglement', 'regions': [[0]],
                               'reason': 'Retain the measured entropy and its original quality evidence.'}
                    if method != 'dmrg':
                        request['qs'] = [1]
                    measured = self.measured(worker, self.checkpoint_call(worker, 'measure', **request))
                expected = self.finish(worker)
                physical = worker.numerical_session.document
                output = self.root/(method+'-selected-export')
                exported = export_numerical(worker.run_root, output, physical, retain_states=['p0002'])
                self.assertEqual(exported['retained_states'], ['p0002'])
                self.assertEqual(reopen_numerical(output, physical), expected)
                worker.close()
                shutil.rmtree(worker.run_root)
                followup = self.root/(method+'-selected-followup-task')
                numerical.prepare_task(source, followup, policy, history=study_history(expected, physical), history_run=output)
                receiver = self.worker(method+'-selected-followup', followup)
                self.addCleanup(receiver.close)
                rows = self.checkpoint_call(receiver, 'describe')['history'][0]['frames']
                self.assertEqual([row['states_available'] for row in rows], [False, True])
                request['experiment_id'] = 'history/s0001/p0002'
                result = self.measured(receiver, self.checkpoint_call(receiver, 'measure', **request))
                self.assertEqual(result['result'], measured['result'])
                with self.assertRaises(WorkerRefused):
                    self.checkpoint_call(receiver, 'measure', **{**request, 'experiment_id': 'history/s0001/p0001'})
                if method == 'dmrg':
                    refined = self.checkpoint_call(receiver, 'create_experiment', method='dmrg',
                        initial_experiment_id='history/s0001/p0002', mps_options=OPTIONS,
                        reason='Use the selected MPS as the refinement initial state.')
                    self.assertEqual(self.checkpoint_call(receiver, 'run', experiment_id=refined['experiment_id'])['status'], 'computed')
                # Missing a selected payload is still an error, never an omission.
                state = next((output/'numerical/runs/p0002').rglob('*.h5' if method == 'dmrg' else '*.npz'))
                state.unlink()
                with self.assertRaises(ValueError):
                    reopen_numerical(output, physical)

    def test_omitting_states_does_not_hide_source_loss_or_corruption(self):
        from autotqft.realization.study_handoff import export_numerical
        task, receipt, worker = self.solved_checkpoint()
        self.finish(worker)
        selected = numerical.experiment(worker.numerical_session, 'p0001')
        state = selected.root/selected.record['arrays']['resource']
        state.write_bytes(b'corrupted state')
        with self.assertRaises(ValueError):
            export_numerical(worker.run_root, self.root/'invalid-export', worker.numerical_session.document, retain_states=[])
        self.assertFalse((self.root/'invalid-export').exists())

    def test_explicit_authorization_survives_continuation_without_rewriting_science(self):
        task, receipt, job = self.prepare(memory=64*MIB)
        worker = self.worker('authorization-before', task, receipt)
        original_inputs = {p.name: p.read_bytes() for p in task.iterdir() if p.is_file()}
        initial_request = (self.pool.root/'jobs'/job/'request.json').read_bytes()
        waiting = self.checkpoint_call(worker, 'submit', experiment_id='p0001')
        self.assertEqual(waiting['last_observation']['reason'], 'memory_requirements_need_review')
        # More host/pool capacity is observation, not a change of authority.
        self.assertEqual(self.checkpoint_call(worker, 'describe')['execution_authorization']['limits']['memory_bytes'], 64*MIB)
        worker.close()
        jobs.authorize(task, self.pool.root, receipt, memory_bytes=256*MIB, threads=2,
                       reason='Authorize the estimated calculation before retrying the same request.')
        raised = self.branch('authorization-raised', task, receipt, worker)
        self.addCleanup(raised.close)
        view = self.checkpoint_call(raised, 'inspect', experiment_id='p0001')
        self.assertEqual(view['memory_capacity_bytes'], 256*MIB)
        self.assertEqual(view['initial_memory_capacity_bytes'], 64*MIB)
        self.assertEqual(view['execution_authorization']['limits']['memory_bytes'], 256*MIB)
        self.assertEqual(view['execution_authorization']['scope'], 'pending_execution')
        # Observation is read-only: current connection authority becomes durable
        # C authority at submission, not by silently changing the frozen request.
        self.assertNotIn('authorization', json.loads((self.pool.root/'jobs'/job/'state.json').read_bytes()))
        jobs.authorize(task, self.pool.root, receipt, memory_bytes=None, threads=2,
                       reason='Explicitly remove the earlier per-study restriction; use the authorized shared pool.')
        resumed = self.branch('authorization-after', task, receipt, raised)
        self.addCleanup(resumed.close)
        authority = self.checkpoint_call(resumed, 'describe')['execution_authorization']
        self.assertTrue(authority['explicit_update'])
        self.assertIsNone(authority['limits']['memory_bytes'])
        self.assertEqual(self.checkpoint_call(resumed, 'inspect')['execution_authorization'], authority)
        view = self.checkpoint_call(resumed, 'inspect', experiment_id='p0001')
        self.assertIsNone(view['execution_authorization']['limits']['memory_bytes'])
        self.assertIsNone(view['memory_capacity_bytes'])
        jobs.authorize(task, self.pool.root, receipt, threads=1,
                       reason='Temporarily restrict per-job threads; accepted science is unchanged.')
        restricted = self.branch('authorization-restricted', task, receipt, resumed)
        blocked = self.checkpoint_call(restricted, 'submit', experiment_id='p0001')
        self.assertEqual(blocked['last_observation']['reason'], 'thread_requirements_need_review')
        jobs.authorize(task, self.pool.root, receipt, threads=2,
                       reason='Authorize the originally selected thread count.')
        resumed = self.branch('authorization-final', task, receipt, restricted)
        self.addCleanup(resumed.close)
        self.checkpoint_call(resumed, 'submit', experiment_id='p0001')
        self.assertEqual(self.done(job)['last_observation']['state'], 'SUCCEEDED')
        view = self.checkpoint_call(resumed, 'inspect', experiment_id='p0001')
        self.assertEqual(view['execution_authorization']['scope'], 'completed_execution')
        self.assertIsNone(view['execution_authorization']['limits']['memory_bytes'])
        self.assertEqual(view['initial_memory_capacity_bytes'], 64*MIB)
        self.checkpoint_call(resumed, 'collect', experiment_id='p0001')
        self.finish(resumed)
        self.assertEqual(initial_request, (self.pool.root/'jobs'/job/'request.json').read_bytes())
        self.assertEqual(original_inputs, {p.name: p.read_bytes() for p in task.iterdir() if p.is_file()})
        dispatch = json.loads((self.pool.root/'jobs'/job/'dispatch.json').read_bytes())
        self.assertIsNone(dispatch['authorization']['memory_bytes'])
        self.assertEqual(len(resumed.numerical_session.jobs), 1)

    def test_time_estimate_and_review_are_not_authorization_on_reconnect(self):
        task, receipt, job = self.prepare()
        # Keep the original receipt format, also used by historical connections.
        settings = json.loads(receipt.read_bytes())
        settings['allocation'].update(wall_seconds=.001, review_after_seconds=.01)
        receipt.write_bytes(numerical.encoded(settings))
        original = receipt.read_bytes()
        preview = jobs.preview(task, self.pool.root, threads=2, wall_seconds=.001,
                               review_after_seconds=.01)
        self.assertEqual(set(preview['requested_limits']), {'threads', 'memory_bytes'})
        worker = self.worker('time-context', task, receipt)
        before = self.checkpoint_call(worker, 'describe')
        for verb in ('describe', 'inspect'):
            view = self.checkpoint_call(worker, verb)
            self.assertEqual(set(view['execution_authorization']['limits']), {'threads', 'memory_bytes'})
            self.assertEqual(view['execution_defaults'], preview['execution_defaults'])
        resumed = self.branch('time-context-reopened', task, receipt, worker)
        self.addCleanup(resumed.close)
        after = self.checkpoint_call(resumed, 'describe')
        self.assertEqual(after['execution_authorization'], before['execution_authorization'])
        self.assertEqual(after['execution_defaults'], before['execution_defaults'])
        self.checkpoint_call(resumed, 'submit', experiment_id='p0001')
        self.assertEqual(self.done(job)['last_observation']['state'], 'SUCCEEDED')
        self.assertGreater(self.pool.inspect(job)['last_observation']['elapsed_seconds'], .001)
        self.assertEqual(self.checkpoint_call(resumed, 'collect', experiment_id='p0001')['status'], 'computed')
        self.finish(resumed)
        # Connection registration legitimately adds its job binding only.
        self.assertEqual(json.loads(original)['allocation'], json.loads(receipt.read_bytes())['allocation'])

    def test_research_pause_preserves_a_durable_job_until_context_continuation(self):
        task, receipt, job = self.prepare()
        worker = self.worker("paused", task, receipt)
        receipt_before = receipt.read_bytes()
        result = self.checkpoint_call(worker, "pause", reason="Keep this prepared calculation; resume its existing executor later.")
        self.assertEqual(result["status"], "research_paused")
        self.assertEqual(receipt.read_bytes(), receipt_before)
        original_jobs = deepcopy(worker.numerical_session.ledger["jobs"])
        self.assertTrue(all(row["collection"] is None for row in original_jobs.values()))
        resumed = self.branch("resumed-pause", task, receipt, worker)
        self.addCleanup(resumed.close)
        self.assertEqual(resumed.numerical_session.ledger["jobs"], original_jobs)
        self.checkpoint_call(resumed, "submit", experiment_id="p0001")
        self.assertEqual(self.done(job)["last_observation"]["state"], "SUCCEEDED")
        self.checkpoint_call(resumed, "collect", experiment_id="p0001")
        result = self.finish(resumed)
        self.assertEqual(result["attempts"], [{"plan": "p0001", "status": "computed"}])
        self.assertEqual(len(resumed.numerical_session.ledger["jobs"]), 1)

    def test_continuation_cannot_overwrite_another_invocation(self):
        task, receipt, worker = self.solved_checkpoint()
        worker.close()
        occupied = self.worker('occupied', task)
        self.addCleanup(occupied.close)
        key = self.checkpoint_call(occupied, 'create_experiment', reason='Independent completed scientific result.')['experiment_id']
        self.checkpoint_call(occupied, 'run', experiment_id=key)
        expected = self.finish(occupied)
        original = (occupied.run_root/'worker/ledger.json').read_bytes()
        for root in (occupied.run_root, worker.run_root):
            with self.subTest(root=root.name), self.assertRaises(FileExistsError):
                Worker(root, 'numerical-study', numerical_task=task,
                       numerical_execution=receipt, numerical_context=worker.run_root)
        self.assertEqual((occupied.run_root/'worker/ledger.json').read_bytes(), original)
        self.assertEqual(reopen_numerical(occupied.run_root, occupied.numerical_session.document), expected)

    def test_export_cannot_nest_inside_referenced_original_owners(self):
        from autotqft.realization.study_handoff import export_numerical
        task, receipt, worker = self.solved_checkpoint()
        expected = self.finish(worker)
        physical = worker.numerical_session.document
        original = numerical.experiment(worker.numerical_session, 'p0001').root.parent
        job = numerical.storage.locate(worker.numerical_session.root, 'jobs', 'p0001', '')
        alias = self.root/'original-output-alias'
        alias.symlink_to(original, target_is_directory=True)
        for owner in (worker.run_root, original, job/'source', alias):
            with self.subTest(owner=owner.name), \
                 patch('autotqft.realization.study_handoff.shutil.copytree', side_effect=AssertionError('Must reject before copying')), \
                 self.assertRaisesRegex(ValueError, 'outside all original numerical owners'):
                export_numerical(worker.run_root, owner/'nested-export', physical)
            self.assertFalse((owner/'nested-export').exists())
        self.assertEqual(reopen_numerical(worker.run_root, physical), expected)
        _, _, _, history_worker, history = self.historical_control('dense')
        expected = self.finish(history_worker)
        physical = history_worker.numerical_session.document
        original = numerical.storage.frame_sources(history_worker.numerical_session.root, history)['history/s0001/p0001']
        with self.assertRaisesRegex(ValueError, 'outside all original numerical owners'):
            export_numerical(history_worker.run_root, original/'nested-export', physical, retain_states=[])
        self.assertFalse((original/'nested-export').exists())
        self.assertEqual(reopen_numerical(history_worker.run_root, physical), expected)

    def test_preparation_and_invocations_preserve_the_shared_study_owner(self):
        from autotqft.realization.study_handoff import study_history
        task = self.root/'direct-input'
        numerical.prepare_task(self.source, task, POLICY)
        original = self.worker('direct-original', task)
        self.addCleanup(original.close)
        key = self.checkpoint_call(original, 'create_experiment', method='dense',
                                   reason='An actual complete frame for output isolation.')['experiment_id']
        self.assertEqual(self.checkpoint_call(original, 'run', experiment_id=key)['status'], 'computed')
        continued = self.branch('direct-continuation', task, None, original)
        self.addCleanup(continued.close)
        owner = continued.numerical_session.root
        self.assertEqual(owner, original.numerical_session.root)
        expected = reopen_numerical(continued.run_root, continued.numerical_session.document, stage='research')
        for parent in (original.run_root, owner):
            bad = parent/'runs/nested-invocation'
            with patch.object(numerical.storage, 'writer', side_effect=AssertionError('Reject before writer acquisition')), \
                 self.assertRaisesRegex(ValueError, 'outside all original numerical owners'):
                Worker(bad, 'numerical-study', numerical_task=task, numerical_context=continued.run_root)
            self.assertFalse(bad.exists())
        self.assertEqual(reopen_numerical(continued.run_root, continued.numerical_session.document,
                                         stage='research'), expected)
        expected = self.finish(continued)
        history = study_history(expected, continued.numerical_session.document)
        alias = self.root/'shared-data-alias'
        alias.symlink_to(owner, target_is_directory=True)
        for parent in (original.run_root, continued.run_root, owner, alias):
            with self.subTest(parent=parent.name):
                bad = parent/'runs/nested-input'
                with self.assertRaisesRegex(ValueError, 'outside all original numerical owners'):
                    numerical.prepare_task(self.source, bad, POLICY, history=history,
                                           history_run=continued.run_root)
                self.assertFalse(bad.exists())
                self.assertEqual(reopen_numerical(continued.run_root, continued.numerical_session.document), expected)
        # Reusing only the physical definition must preserve its producer too;
        # a history parameter is not needed to know the enclosing owner.
        for parent in (original.run_root, owner/'runs'):
            bad = parent/'model-only-task'
            with self.assertRaisesRegex(ValueError, 'outside all original numerical owners'):
                numerical.prepare_task(owner/'inputs/model.json', bad, POLICY)
            self.assertFalse(bad.exists())
        # A separate task consumes the same original eigenbasis without copying it.
        next_task = self.root/'next-direct-input'
        numerical.prepare_task(self.source, next_task, POLICY, history=history, history_run=continued.run_root)
        next_worker = self.worker('next-direct-run', next_task)
        self.addCleanup(next_worker.close)
        result = self.checkpoint_call(next_worker, 'measure', experiment_id='history/s0001/'+key,
            kind='entanglement', regions=[[0]], qs=[1], reason='Use the unchanged original frame.')
        self.assertEqual(result['status'], 'computed')
        self.finish(next_worker)
        self.assertEqual(reopen_numerical(continued.run_root, continued.numerical_session.document), expected)

    def test_shared_study_exports_survive_retirement_of_original_invocations(self):
        from autotqft.realization.mps_test import document, OPTIONS
        from autotqft.realization.study_handoff import export_numerical, study_history
        policy = {**POLICY, 'max_cells': 4}
        for method in ('dense', 'matrix_free', 'dmrg'):
            with self.subTest(method=method):
                source = self.root/(method+'-shared-model.json')
                source.write_bytes(numerical.encoded(document('spin_half', shape=[2, 2])))
                task = self.root/(method+'-shared-input')
                numerical.prepare_task(source, task, policy)
                original = self.worker(method+'-original', task)
                self.addCleanup(original.close)
                options = {'method': method, 'reason': 'Original state for independent continuation exports.'}
                if method == 'dmrg':
                    options['mps_options'] = OPTIONS
                elif method == 'matrix_free':
                    options['low_energy'] = {'dense_pilot_max_dimension': 1, 'initial_count': 2,
                                            'max_count': 4, 'memory_bytes': 512*MIB}
                key = self.checkpoint_call(original, 'create_experiment', **options)['experiment_id']
                self.assertEqual(self.checkpoint_call(original, 'run', experiment_id=key)['status'], 'computed')
                intermediate = self.branch(method+'-middle', task, None, original)
                self.addCleanup(intermediate.close)
                intermediate.checkpoint()
                continued = self.branch(method+'-continued', task, None, intermediate)
                self.addCleanup(continued.close)
                physical = continued.numerical_session.document
                expected = self.finish(continued)
                archives = []
                for retain, label in ((None, 'all'), ([], 'results')):
                    bad = original.run_root/('nested-'+label)
                    with self.assertRaisesRegex(ValueError, 'outside all original numerical owners'):
                        export_numerical(continued.run_root, bad, physical, retain_states=retain)
                    self.assertFalse(bad.exists())
                    archive = self.root/(method+'-independent-'+label)
                    export_numerical(continued.run_root, archive, physical, retain_states=retain)
                    archives.append(archive)
                continued.close()
                retired = self.root/(method+'-retired-original')
                original.run_root.rename(retired)
                try:
                    for archive in archives:
                        self.assertEqual(reopen_numerical(archive, physical), expected)
                        copied = self.root/(archive.name+'-reexported')
                        export_numerical(archive, copied, physical)
                        self.assertEqual(reopen_numerical(copied, physical), expected)
                    # The retained eigenbasis/MPS is usable without the producer.
                    next_task = self.root/(method+'-independent-remeasurement')
                    numerical.prepare_task(source, next_task, policy,
                        history=study_history(expected, physical), history_run=archives[0])
                    receiver = self.worker(method+'-independent-receiver', next_task)
                    self.addCleanup(receiver.close)
                    params = {'experiment_id': 'history/s0001/'+key, 'kind': 'entanglement',
                              'regions': [[0]], 'reason': 'Measure the independent retained state.'}
                    if method != 'dmrg':
                        params['qs'] = [1]
                    self.assertEqual(self.checkpoint_call(receiver, 'measure', **params)['status'], 'computed')
                    self.assertEqual(self.finish(receiver)['attempts'], [])
                finally:
                    retired.rename(original.run_root)

    def test_history_preparation_startup_and_connection_protect_c_outputs(self):
        from autotqft.realization.study_handoff import study_history
        task, receipt, worker = self.solved_checkpoint()
        self.addCleanup(worker.close)
        expected = self.finish(worker)
        physical = worker.numerical_session.document
        history = study_history(expected, physical)
        owner = numerical.experiment(worker.numerical_session, 'p0001').root
        job = numerical.storage.locate(worker.numerical_session.root, 'jobs', 'p0001', '')
        for parent in (owner, job/'source'):
            with self.subTest(parent=parent.name):
                bad = parent/'runs/nested-input'
                with self.assertRaisesRegex(ValueError, 'outside all original numerical owners'):
                    numerical.prepare_task(self.source, bad, POLICY, history=history, history_run=worker.run_root)
                self.assertFalse(bad.exists())
        next_task = self.root/'next-c-input'
        numerical.prepare_task(self.source, next_task, POLICY, history=history, history_run=worker.run_root)
        for parent in (owner, next_task):
            with self.subTest(parent=parent.name):
                bad = parent/'runs/nested-invocation'
                with self.assertRaisesRegex(ValueError, 'outside all original numerical owners'):
                    Worker(bad, 'numerical-study', numerical_task=next_task)
                self.assertFalse(bad.exists())
                bad = parent/'runs/nested-connection.json'
                with self.assertRaisesRegex(ValueError, 'outside all original numerical owners'):
                    jobs.prepare(next_task, self.pool.root, bad, threads=2, memory_bytes=512*MIB)
                self.assertFalse(bad.exists())
        # Normal receipt, execution and history reuse remain available.
        next_receipt = self.root/'next-c-connection.json'
        jobs.prepare(next_task, self.pool.root, next_receipt, threads=2, memory_bytes=512*MIB)
        next_worker = self.worker('next-c-run', next_task, next_receipt)
        self.addCleanup(next_worker.close)
        request = {'experiment_id': 'history/s0001/p0001', 'kind': 'entanglement',
                   'regions': [[0]], 'qs': [1], 'reason': 'Measure an original frame through C.'}
        launched = self.launch_measurement(next_worker, request)
        self.assertEqual(self.checkpoint_call(next_worker, 'collect', job=launched['job'])['status'], 'computed')
        self.finish(next_worker)
        self.assertEqual(reopen_numerical(worker.run_root, physical), expected)

    def test_history_only_references_protect_enclosing_c_and_exported_owners(self):
        from autotqft.realization.study_handoff import study_history, export_numerical
        from autotqft.realization.mps_test import document, OPTIONS
        other_pool = execution.LocalExecution.create(self.root/'other-pool', threads=2, memory_bytes=512*MIB)
        policy = {**POLICY, 'max_cells': 4}
        for method in ('dense', 'matrix_free', 'dmrg'):
            with self.subTest(method=method):
                source = self.root/(method+'-enclosure-model.json')
                source.write_bytes(numerical.encoded(document('spin_half', shape=[2, 2])))
                task, receipt = self.root/(method+'-input'), self.root/(method+'-connection.json')
                numerical.prepare_task(source, task, policy)
                jobs.prepare(task, self.pool.root, receipt, threads=2, memory_bytes=512*MIB)
                original = self.worker(method+'-producer', task, receipt)
                self.addCleanup(original.close)
                options = {'method': method, 'reason': 'Original state for historical-container isolation.'}
                if method == 'dmrg':
                    options['mps_options'] = OPTIONS
                elif method == 'matrix_free':
                    options['low_energy'] = {'dense_pilot_max_dimension': 1, 'initial_count': 2,
                                            'max_count': 4, 'memory_bytes': 512*MIB}
                key = self.checkpoint_call(original, 'create_experiment', **options)['experiment_id']
                launched = self.checkpoint_call(original, 'submit', experiment_id=key)
                self.job_ids.append(launched['job'])
                self.assertEqual(self.done(launched['job'])['last_observation']['state'], 'SUCCEEDED')
                self.assertEqual(self.checkpoint_call(original, 'collect', experiment_id=key)['status'], 'computed')
                expected = self.finish(original)
                physical = original.numerical_session.document
                job = numerical.storage.locate(original.numerical_session.root, 'jobs', key, '')
                independent = self.root/(method+'-independent-producer')
                export_numerical(original.run_root, independent, physical)
                for packaging, producer, parents in (
                    ('original', original.run_root, [job/'work/study', job/'work', job/'source', job/'input']),
                    ('exported', independent, [independent/'numerical/executions'/key,
                                              independent/'numerical/sources'/key]),
                ):
                    with self.subTest(packaging=packaging):
                        tag = method+'-'+packaging
                        history = study_history(reopen_numerical(producer, physical), physical)
                        task = self.root/(tag+'-history-input')
                        numerical.prepare_task(source, task, policy, history=history, history_run=producer)
                        worker = self.worker(tag+'-history-only', task)
                        self.addCleanup(worker.close)
                        accepted = self.finish(worker)
                        self.assertFalse(accepted.get('jobs'))
                        self.assertEqual(accepted['attempts'], [])
                        for parent in parents:
                            with self.subTest(parent=parent.resolve().relative_to(self.root.resolve())):
                                destinations = [parent/name for name in
                                                ('nested-export', 'nested-task', 'nested-run', 'nested-receipt.json')]
                                operations = (
                                    lambda: export_numerical(worker.run_root, destinations[0], physical),
                                    lambda: numerical.prepare_task(source, destinations[1], policy,
                                        history=study_history(accepted, physical), history_run=worker.run_root),
                                    lambda: Worker(destinations[2], 'numerical-study', numerical_task=task),
                                    lambda: jobs.prepare(task, other_pool.root, destinations[3],
                                        threads=2, memory_bytes=512*MIB),
                                )
                                for output, operation in zip(destinations, operations):
                                    with self.subTest(operation=output.name), \
                                         self.assertRaisesRegex(ValueError, 'outside all original numerical owners'):
                                        operation()
                                    self.assertFalse(output.exists())
                        self.assertEqual(reopen_numerical(producer, physical), expected)
                        self.assertEqual(reopen_numerical(worker.run_root, physical), accepted)
                        self.pool.collect(job.name)  # Also checks the enclosing C input/output inventories.
                        # External exports remain independent; later measurement needs no new solve.
                        archive = self.root/(tag+'-history-archive')
                        export_numerical(worker.run_root, archive, physical)
                        replay_task = self.root/(tag+'-remeasure-input')
                        numerical.prepare_task(source, replay_task, policy,
                            history=study_history(reopen_numerical(archive, physical), physical), history_run=archive)
                        replay = self.worker(tag+'-remeasure', replay_task)
                        self.addCleanup(replay.close)
                        params = {'experiment_id': 'history/s0001/'+key, 'kind': 'entanglement',
                                  'regions': [[0]], 'reason': 'Measure independent historical data.'}
                        if method != 'dmrg':
                            params['qs'] = [1]
                        measured = self.checkpoint_call(replay, 'measure', **params)
                        self.assertEqual(measured['status'], 'computed')
                        self.assertEqual(self.finish(replay)['attempts'], [])

    def test_output_isolation_uses_filesystem_identity_for_path_aliases(self):
        from autotqft.realization.study_handoff import study_history
        task, receipt, worker = self.solved_checkpoint()
        self.addCleanup(worker.close)
        expected = self.finish(worker)
        physical = worker.numerical_session.document
        root = worker.numerical_session.root
        aliases = [self.root/'numerical-source-alias']
        aliases[0].symlink_to(root, target_is_directory=True)
        case_alias = root.with_name(root.name.upper())
        if case_alias.exists() and case_alias.samefile(root):
            # APFS and other case-insensitive filesystems can preserve different
            # spelling through resolve(); it still names the same original tree.
            aliases.append(case_alias)
        else:
            # Do not invent a case-folding rule on a case-sensitive filesystem.
            numerical.storage.require_external_output(case_alias/'allowed', {root})
        for alias in aliases:
            with self.subTest(alias=alias):
                output = alias/'runs/nested-input'
                with self.assertRaisesRegex(ValueError, 'outside all original numerical owners'):
                    numerical.prepare_task(self.source, output, POLICY,
                        history=study_history(expected, physical), history_run=worker.run_root)
                self.assertFalse(output.exists())
        self.assertEqual(reopen_numerical(worker.run_root, physical), expected)

    def test_compute_entrypoints_cannot_write_into_frozen_inputs(self):
        task, receipt, worker = self.solved_checkpoint()
        self.addCleanup(worker.close)
        job = numerical.storage.locate(worker.numerical_session.root, 'jobs', 'p0001', '')
        source = job/'input'
        for parent in (source/'task', source, job/'source'):
            bad = parent/'nested-solve'
            with patch('sys.argv', ['numerical', 'execute', '--task', str(source/'task'),
                                   '--plan', str(source/'experiment.json'), '--output', str(bad)]), \
                 self.assertRaisesRegex(ValueError, 'outside all original numerical owners'):
                numerical.execute()
            self.assertFalse(bad.exists())
        self.pool.prepared(job.name, load_inputs=False)  # Complete original input/source inventory.
        request = {'experiment_id': 'p0001', 'kind': 'entanglement', 'regions': [[0]],
                   'qs': [1], 'reason': 'Reuse an unchanged original frame after refused staging.'}
        with patch.object(execution.LocalExecution, 'submit', return_value=None):
            launched = self.checkpoint_call(worker, 'submit', measurement=request)
        self.job_ids.append(launched['job'])
        source = self.pool.root/'jobs'/launched['job']/'input'
        payload = json.loads((source/'measurement.json').read_bytes())
        selected = next(iter(payload['sources'].values()))
        for parent in (source/selected['directory'], source, source.parent/'source'):
            bad = parent/'nested-measurement'
            with patch('sys.argv', ['numerical', 'execute-measurement', '--measurement',
                                   str(source/'measurement.json'), '--output', str(bad)]), \
                 self.assertRaisesRegex(ValueError, 'outside all original numerical owners'):
                numerical.execute_measurement()
            self.assertFalse(bad.exists())
        self.pool.prepared(launched['job'], load_inputs=False)
        self.checkpoint_call(worker, 'submit', measurement=request)
        self.assertEqual(self.done(launched['job'])['last_observation']['state'], 'SUCCEEDED')
        self.assertEqual(self.checkpoint_call(worker, 'collect', job=launched['job'])['status'], 'computed')
        self.finish(worker)

    def test_pending_jobs_and_reconnections_keep_independent_output_roots(self):
        from autotqft.realization.study_handoff import export_numerical
        task, receipt, job = self.prepare()
        worker = self.worker('pending-study', task, receipt)
        self.addCleanup(worker.close)
        worker.checkpoint()
        physical = worker.numerical_session.document
        expected = reopen_numerical(worker.run_root, physical, stage='research')
        original = self.pool.prepared(job, load_inputs=False)
        bad = self.pool.root/'jobs'/job/'input/nested-export'
        with self.assertRaisesRegex(ValueError, 'outside all original numerical owners'):
            export_numerical(worker.run_root, bad, physical, stage='research')
        self.assertFalse(bad.exists())
        self.assertEqual(self.pool.prepared(job, load_inputs=False), original)
        safe = self.root/'pending-records'
        export_numerical(worker.run_root, safe, physical, stage='research')
        self.assertEqual(reopen_numerical(safe, physical, stage='research'), expected)
        # Recording an unavailable pending execution is still legitimate. Owner
        # discovery must not invent a successful result or require its payload.
        original_job = self.pool.root/'jobs'/job
        unavailable_job = self.root/'temporarily-unavailable-job'
        original_job.rename(unavailable_job)
        try:
            archived = self.root/'pending-records-with-unavailable-job'
            export_numerical(worker.run_root, archived, physical, stage='research')
            self.assertEqual(reopen_numerical(archived, physical, stage='research'), expected)
        finally:
            unavailable_job.rename(original_job)
        self.checkpoint_call(worker, 'submit', experiment_id='p0001')
        self.assertEqual(self.done(job)['last_observation']['state'], 'SUCCEEDED')
        self.assertEqual(self.checkpoint_call(worker, 'collect', experiment_id='p0001')['status'], 'computed')
        owner = numerical.experiment(worker.numerical_session, 'p0001').root
        bad = owner/'runs/reconnected-invocation'
        with self.assertRaisesRegex(ValueError, 'outside all original numerical owners'):
            Worker(bad, 'numerical-study', numerical_task=task, numerical_execution=receipt)
        self.assertFalse(bad.exists())
        # This is an intentionally mutable control file, outside scientific data.
        # Reusing it from an older invocation is a valid continuation.
        local_receipt = worker.run_root/'connection.json'
        local_receipt.write_bytes(receipt.read_bytes())
        continued = self.branch('pending-continued', task, local_receipt, worker)
        self.addCleanup(continued.close)
        self.assertEqual(continued.numerical_session.jobs['p0001'].job, job)
        self.finish(continued)

    def test_c_work_remains_writable_inside_a_host_invocation(self):
        task = self.root/'hosted-input'
        numerical.prepare_task(self.source, task, POLICY)
        host = self.worker('host-owner', task)
        self.addCleanup(host.close)
        host.checkpoint()
        expected = reopen_numerical(host.run_root, host.numerical_session.document, stage='research')
        self.pool = execution.LocalExecution.create(host.run_root/'execution-pool', threads=2, memory_bytes=512*MIB)
        receipt = host.run_root/'connection.json'
        jobs.prepare(task, self.pool.root, receipt, threads=2, memory_bytes=512*MIB)
        worker = self.worker('hosted-research', task, receipt)
        self.addCleanup(worker.close)
        key = self.checkpoint_call(worker, 'create_experiment', method='dense',
                                   reason='C owns its private work directory inside a host allocation.')['experiment_id']
        submitted = self.checkpoint_call(worker, 'submit', experiment_id=key)
        self.job_ids.append(submitted['job'])
        self.assertEqual(self.done(submitted['job'])['last_observation']['state'], 'SUCCEEDED')
        self.assertEqual(self.checkpoint_call(worker, 'collect', experiment_id=key)['status'], 'computed')
        self.finish(worker)
        self.assertEqual(reopen_numerical(host.run_root, host.numerical_session.document, stage='research'), expected)
        job = self.pool.root/'jobs'/submitted['job']
        inputs = job/'INPUT'
        if inputs.exists() and inputs.samefile(job/'input'):
            numerical.storage.require_external_output(job/'work/another-calculation',
                numerical.storage.input_owners(inputs/'task', calculation=True))
        self.pool.collect(submitted['job'])

    def test_pending_solve_exports_continue_collect_and_become_independent(self):
        from autotqft.realization.mps_test import document, OPTIONS
        from autotqft.realization.study_handoff import export_numerical, study_history
        for method in ('dense', 'matrix_free', 'dmrg'):
            with self.subTest(method=method):
                source = self.root/(method+'-transition-model.json')
                source.write_bytes(numerical.encoded(document('spin_half', shape=[2, 2])))
                task, receipt = self.root/(method+'-task'), self.root/(method+'-connection.json')
                numerical.prepare_task(source, task, {**POLICY, 'max_cells': 4})
                jobs.prepare(task, self.pool.root, receipt, threads=2, memory_bytes=512*MIB)
                original = self.worker(method+'-original', task, receipt)
                self.addCleanup(original.close)
                options = {'method': method, 'reason': 'Preserve a pending calculation across exported checkpoints.'}
                if method == 'dmrg':
                    options['mps_options'] = OPTIONS
                elif method == 'matrix_free':
                    options['low_energy'] = {'dense_pilot_max_dimension': 1, 'initial_count': 2,
                                            'max_count': 4, 'memory_bytes': 512*MIB}
                key = self.checkpoint_call(original, 'create_experiment', **options)['experiment_id']
                with patch.object(execution.LocalExecution, 'submit', return_value=None):
                    submitted = self.checkpoint_call(original, 'submit', experiment_id=key)
                job = submitted['job']
                self.job_ids.append(job)
                physical = original.numerical_session.document
                first, second = self.root/(method+'-first'), self.root/(method+'-second')
                export_numerical(original.run_root, first, physical, stage='research')
                export_numerical(first, second, physical, stage='research')
                producer = self.pool.root/'jobs'/job
                prepared = self.pool.prepared(job, load_inputs=False)
                for directory in ('input', 'source', 'work'):
                    bad = producer/directory/'nested-export'
                    with self.assertRaisesRegex(ValueError, 'outside all original numerical owners'):
                        export_numerical(second, bad, physical, stage='research')
                    self.assertFalse(bad.exists())
                self.assertEqual(self.pool.prepared(job, load_inputs=False), prepared)
                # Absence of the live execution must not erase its known location.
                unavailable = self.root/(method+'-temporarily-unavailable')
                producer.rename(unavailable)
                third = self.root/(method+'-third')
                try:
                    export_numerical(second, third, physical, stage='research')
                    bad = producer/'input/new-parent/nested-export'
                    with self.assertRaisesRegex(ValueError, 'outside all original numerical owners'):
                        export_numerical(third, bad, physical, stage='research')
                    self.assertFalse(producer.exists())
                finally:
                    unavailable.rename(producer)
                original.close()
                continued = Worker(self.root/(method+'-continued'), 'numerical-study',
                    numerical_task=task, numerical_context=third, numerical_execution=receipt)
                self.addCleanup(continued.close)
                launched = self.checkpoint_call(continued, 'submit', experiment_id=key)
                self.assertEqual(launched['job'], job)
                self.assertEqual(self.done(job)['last_observation']['state'], 'SUCCEEDED')
                self.assertEqual(self.checkpoint_call(continued, 'collect', experiment_id=key)['status'], 'computed')
                params = {'experiment_id': key, 'kind': 'entanglement', 'regions': [[0]],
                          'reason': 'Measure the original state after checkpoint transport.'}
                if method != 'dmrg':
                    params['qs'] = [1]
                measured = self.checkpoint_call(continued, 'measure', **params)
                self.assertEqual(measured['status'], 'computed')
                expected_measurement = self.measured(continued, measured)['result']
                expected = self.finish(continued)
                retained, omitted = self.root/(method+'-retained'), self.root/(method+'-omitted')
                export_numerical(continued.run_root, retained, physical)
                export_numerical(continued.run_root, omitted, physical, retain_states=[])
                continued.close()
                producer.rename(unavailable)
                try:
                    for archive in (retained, omitted):
                        self.assertEqual(reopen_numerical(archive, physical), expected)
                        copied = self.root/(archive.name+'-again')
                        export_numerical(archive, copied, physical)
                        self.assertEqual(reopen_numerical(copied, physical), expected)
                    next_task = self.root/(method+'-history-task')
                    numerical.prepare_task(source, next_task, {**POLICY, 'max_cells': 4},
                        history=study_history(expected, physical), history_run=retained)
                    receiver = self.worker(method+'-receiver', next_task)
                    self.addCleanup(receiver.close)
                    measured = self.checkpoint_call(receiver, 'measure', **{
                        **params, 'experiment_id': 'history/s0001/'+key})
                    self.assertEqual(measured['status'], 'computed')
                    self.assertEqual(self.measured(receiver, measured)['result'], expected_measurement)
                    self.assertEqual(self.finish(receiver)['attempts'], [])
                finally:
                    unavailable.rename(producer)

    def test_pending_measurement_exports_preserve_mixed_studies_and_nonresults(self):
        from autotqft.realization.study_handoff import export_numerical
        for cancel in (False, True):
            with self.subTest(cancel=cancel):
                label = 'cancelled' if cancel else 'measured'
                task, receipt, job = self.prepare(label, memory=512*MIB)
                worker = self.worker(label+'-original', task, receipt)
                self.addCleanup(worker.close)
                self.checkpoint_call(worker, 'submit', experiment_id='p0001')
                self.assertEqual(self.done(job)['last_observation']['state'], 'SUCCEEDED')
                self.checkpoint_call(worker, 'collect', experiment_id='p0001')
                request = {'experiment_id': 'p0001', 'kind': 'entanglement', 'regions': [[0]],
                           'qs': [1], 'reason': 'Continue a measurement beside an already collected solve.'}
                with patch.object(execution.LocalExecution, 'submit', return_value=None):
                    pending = self.checkpoint_call(worker, 'submit', measurement=request)
                job = pending['job']
                self.job_ids.append(job)
                if cancel:
                    self.checkpoint_call(worker, 'control', job=job, action='cancel',
                        observed_at=pending['last_observation']['observed_at'])
                else:
                    self.checkpoint_call(worker, 'submit', job=job)
                self.done(job)
                worker.checkpoint()
                physical = worker.numerical_session.document
                first, second = self.root/(label+'-first'), self.root/(label+'-second')
                export_numerical(worker.run_root, first, physical, stage='research')
                export_numerical(first, second, physical, stage='research')
                bad = self.pool.root/'jobs'/job/'input/nested-export'
                with self.assertRaisesRegex(ValueError, 'outside all original numerical owners'):
                    export_numerical(second, bad, physical, stage='research')
                self.assertFalse(bad.exists())
                self.pool.prepared(job, load_inputs=False)
                worker.close()
                continued = Worker(self.root/(label+'-continued'), 'numerical-study',
                    numerical_task=task, numerical_context=second, numerical_execution=receipt)
                self.addCleanup(continued.close)
                result = self.checkpoint_call(continued, 'collect', job=job)
                self.assertEqual(result['status'], 'unavailable' if cancel else 'computed')
                if not cancel:
                    direct = self.checkpoint_call(continued, 'measure', **request)
                    self.assertEqual(self.measured(continued, result['measurement'])['result'],
                                     self.measured(continued, direct)['result'])
                expected = self.finish(continued)
                archive = self.root/(label+'-complete')
                export_numerical(continued.run_root, archive, physical)
                continued.close()
                retired = self.root/(label+'-retired-pool')
                self.pool.root.rename(retired)
                try:
                    self.assertEqual(reopen_numerical(archive, physical), expected)
                    copied = self.root/(label+'-complete-again')
                    export_numerical(archive, copied, physical)
                    self.assertEqual(reopen_numerical(copied, physical), expected)
                finally:
                    retired.rename(self.pool.root)

    def test_archived_collections_do_not_reconnect_or_block_remaining_jobs(self):
        from autotqft.realization.mps_test import document, OPTIONS
        from autotqft.realization.study_handoff import export_numerical
        cases = [('dense', 'measurement'), ('matrix_free', 'measurement'), ('dmrg', 'measurement'),
                 ('dense', 'solve'), ('dmrg', 'warm_start')]
        for method, remaining in cases:
            with self.subTest(method=method, remaining=remaining):
                name = method+'-'+remaining
                source = self.root/(name+'-model.json')
                source.write_bytes(numerical.encoded(document('spin_half', shape=[2, 2])))
                task, receipt = self.root/(name+'-task'), self.root/(name+'-connection.json')
                numerical.prepare_task(source, task, {**POLICY, 'max_cells': 4, 'max_runs': 3})
                jobs.prepare(task, self.pool.root, receipt, threads=2, memory_bytes=512*MIB)
                worker = self.worker(name+'-original', task, receipt)
                self.addCleanup(worker.close)
                options = {'method': method, 'reason': 'Qualify independent accepted evidence.'}
                if method == 'dmrg':
                    options['mps_options'] = OPTIONS
                elif method == 'matrix_free':
                    options['low_energy'] = {'dense_pilot_max_dimension': 1, 'initial_count': 2,
                                            'max_count': 4, 'memory_bytes': 512*MIB}
                key = self.checkpoint_call(worker, 'create_experiment', **options)['experiment_id']
                solved = self.checkpoint_call(worker, 'submit', experiment_id=key)['job']
                self.job_ids.append(solved)
                self.assertEqual(self.done(solved)['last_observation']['state'], 'SUCCEEDED')
                self.checkpoint_call(worker, 'collect', experiment_id=key)
                request = {'experiment_id': key, 'kind': 'entanglement', 'regions': [[0]],
                           'reason': 'Reuse the original state after its producer retires.'}
                if method != 'dmrg':
                    request['qs'] = [1]
                measured = self.checkpoint_call(worker, 'measure', **request)
                expected_entropy = self.measured(worker, measured)['result']
                retired_id = solved
                if remaining == 'solve':
                    retired_id = self.launch_measurement(worker, request)['job']
                    self.checkpoint_call(worker, 'collect', job=retired_id)
                original_cost = json.loads((self.pool.root/'jobs'/retired_id/'result.json').read_bytes())
                with patch.object(execution.LocalExecution, 'submit', return_value=None):
                    if remaining == 'measurement':
                        pending = self.checkpoint_call(worker, 'submit', measurement=request)['job']
                    else:
                        refined = {**options, 'reason': 'Continue one original pending calculation.'}
                        if remaining == 'warm_start':
                            refined['initial_experiment_id'] = key
                        next_key = self.checkpoint_call(worker, 'create_experiment', **refined)['experiment_id']
                        pending = self.checkpoint_call(worker, 'submit', experiment_id=next_key)['job']
                self.job_ids.append(pending)
                physical = worker.numerical_session.document
                first, archive = self.root/(name+'-first'), self.root/(name+'-archive')
                export_numerical(worker.run_root, first, physical, stage='research')
                export_numerical(first, archive, physical, stage='research')
                expected = reopen_numerical(archive, physical, stage='research')
                worker.close()
                producer, retired = self.pool.root/'jobs'/retired_id, self.root/(name+'-retired')
                producer.rename(retired)
                try:
                    self.assertEqual(reopen_numerical(archive, physical, stage='research'), expected)
                    original_request = self.pool.prepared(pending, load_inputs=False)['request']
                    continued = Worker(self.root/(name+'-continued'), 'numerical-study',
                        numerical_task=task, numerical_execution=receipt, numerical_context=archive)
                    self.addCleanup(continued.close)
                    views = self.checkpoint_call(continued, 'inspect')['jobs']
                    retained = next(v for v in views.values() if v['job'] == retired_id)
                    self.assertEqual(retained['observation'], 'retained_collection')
                    self.assertTrue(retained['computation_collected'])
                    self.assertEqual(retained['allocation'], original_cost['allocation'])
                    for field in ('elapsed_seconds', 'sampled_peak_rss_bytes', 'sampled_cpu_seconds', 'stages'):
                        self.assertEqual(retained['last_observation'][field], original_cost[field])
                    self.assertGreater(retained['last_observation']['sampled_peak_rss_bytes'], 0)
                    self.assertNotIn('groups', retained['last_observation'])
                    _, reads = self.bound_state_reads(lambda: self.checkpoint_call(continued, 'inspect', job=retired_id))
                    self.assertEqual(dict(reads), {})
                    self.assertEqual(self.checkpoint_call(continued, 'inspect', job=pending)['last_observation']['state'], 'PREPARED')
                    before = set((self.pool.root/'jobs').iterdir())
                    for operation in ('submit', 'collect'):
                        self.assertTrue(self.checkpoint_call(continued, operation, job=retired_id)['computation_collected'])
                    self.assertTrue(self.checkpoint_call(continued, 'submit', experiment_id=key)['computation_collected'])
                    if remaining == 'solve':
                        self.assertTrue(self.checkpoint_call(continued, 'submit', measurement=request)['computation_collected'])
                    self.assertFalse(self.checkpoint_call(continued, 'progress', job=retired_id)['available'])
                    with self.assertRaisesRegex(WorkerRefused, 'already been collected'):
                        self.checkpoint_call(continued, 'control', job=retired_id, action='cancel', observed_at=0)
                    self.assertEqual(set((self.pool.root/'jobs').iterdir()), before)
                    measured = self.checkpoint_call(continued, 'measure', **request)
                    self.assertEqual(self.measured(continued, measured)['result'], expected_entropy)
                    self.checkpoint_call(continued, 'submit', job=pending)
                    self.assertEqual(self.done(pending)['last_observation']['state'], 'SUCCEEDED')
                    collected = self.checkpoint_call(continued, 'collect', job=pending)
                    self.assertEqual(collected['status'], 'computed')
                    self.assertEqual(self.pool.prepared(pending, load_inputs=False)['request'], original_request)
                    if remaining == 'measurement':
                        self.assertEqual(self.measured(continued, collected['measurement'])['result'], expected_entropy)
                    else:
                        self.assertEqual(len(continued.numerical_session.runs), 2)
                    completed = self.root/(name+'-results-only')
                    export_numerical(continued.run_root, completed, physical, stage='research', retain_states=[])
                    continued.close()
                finally:
                    retired.rename(producer)
                hidden_pool = self.root/(name+'-retired-pool')
                self.pool.root.rename(hidden_pool)
                try:
                    final = Worker(self.root/(name+'-final'), 'numerical-study', numerical_task=task,
                                   numerical_execution=receipt, numerical_context=completed)
                    self.addCleanup(final.close)
                    self.assertEqual(self.checkpoint_call(final, 'inspect')['resources']['status'], 'unavailable')
                    self.assertTrue(self.checkpoint_call(final, 'submit', job=pending)['computation_collected'])
                    self.assertTrue(self.checkpoint_call(final, 'collect', job=pending)['computation_collected'])
                    with self.assertRaisesRegex(WorkerRefused, 'not retained'):
                        self.checkpoint_call(final, 'measure', **request)
                    self.finish(final)
                finally:
                    hidden_pool.rename(self.pool.root)

    def test_restored_collections_still_check_identity_and_evidence(self):
        from autotqft.realization.study_handoff import export_numerical
        task, receipt, worker = self.solved_checkpoint()
        self.addCleanup(worker.close)
        physical = worker.numerical_session.document
        archive = self.root/'identity-archive'
        export_numerical(worker.run_root, archive, physical, stage='research')
        worker.close()
        original = receipt.read_bytes()
        for index, changed in enumerate(('identity', 'extra', 'null')):
            connection = json.loads(original)
            if changed == 'identity':
                connection['jobs']['p0001']['request']['sha256'] = '0'*64
            elif changed == 'extra':
                connection['jobs']['p0001']['unexpected'] = True
            else:
                connection['jobs']['p0001'] = None
            receipt.write_bytes(numerical.encoded(connection))
            try:
                with self.assertRaises(ValueError):
                    Worker(self.root/('bad-connection-%d' % index), 'numerical-study',
                           numerical_task=task, numerical_execution=receipt, numerical_context=archive)
            finally:
                receipt.write_bytes(original)
        owner, _, result, _ = numerical.storage.collection(numerical.storage.study_root(archive), 'p0001')
        arrays = owner/'numerical'/worker.numerical_session.runs['p0001']['arrays']['resource']
        for index, path in enumerate((result, arrays)):
            raw = path.read_bytes()
            path.write_bytes(raw+b' ')
            try:
                with self.assertRaises(ValueError):
                    Worker(self.root/('corrupt-archive-%d' % index), 'numerical-study', numerical_task=task,
                           numerical_execution=receipt, numerical_context=archive)
            finally:
                path.write_bytes(raw)
        # The mutable index may retire a completed entry; the checked scientific
        # ledger still supplies its identity and accepted result.
        connection = json.loads(original)
        connection['jobs'] = {}
        receipt.write_bytes(numerical.encoded(connection))
        try:
            continued = Worker(self.root/'without-retired-index-entry', 'numerical-study',
                numerical_task=task, numerical_execution=receipt, numerical_context=archive)
            self.addCleanup(continued.close)
            self.assertTrue(self.checkpoint_call(continued, 'collect', experiment_id='p0001')['computation_collected'])
            self.assertEqual(len(continued.numerical_session.runs), 1)
            raw = result.read_bytes()
            result.write_bytes(raw+b' ')
            try:
                with self.assertRaises(WorkerRefused):
                    self.checkpoint_call(continued, 'inspect', experiment_id='p0001')
            finally:
                result.write_bytes(raw)
            costs = self.checkpoint_call(continued, 'inspect', experiment_id='p0001')['last_observation']
            self.assertGreater(costs['sampled_peak_rss_bytes'], 0)
        finally:
            receipt.write_bytes(original)

    def test_missing_pending_location_can_reconnect_but_cannot_publish_an_unsafe_export(self):
        from autotqft.realization.study_handoff import export_numerical
        task, receipt, job = self.prepare(memory=512*MIB)
        worker = self.worker('pending-original', task, receipt)
        self.addCleanup(worker.close)
        worker.checkpoint()
        physical = worker.numerical_session.document
        archive = self.root/'pending-archive'
        export_numerical(worker.run_root, archive, physical, stage='research')
        # Simulate the incomplete packaging produced by the previous exporter.
        root = numerical.storage.study_root(archive)
        locations = numerical.storage.locations(root)
        locations.pop('jobs')
        numerical.storage.write_json(root/'storage.json', locations)
        bad = self.pool.root/'jobs'/job/'input/new-parent/export'
        with self.assertRaisesRegex(ValueError, 'reconnect its original C execution'):
            export_numerical(archive, bad, physical, stage='research')
        self.assertFalse(bad.parent.exists())
        self.pool.prepared(job, load_inputs=False)
        worker.close()
        continued = Worker(self.root/'reconnected', 'numerical-study', numerical_task=task,
                           numerical_context=archive, numerical_execution=receipt)
        self.addCleanup(continued.close)
        continued.checkpoint()
        recovered = self.root/'recovered'
        export_numerical(continued.run_root, recovered, physical, stage='research')
        with self.assertRaisesRegex(ValueError, 'outside all original numerical owners'):
            export_numerical(recovered, bad, physical, stage='research')
        self.assertFalse(bad.parent.exists())
        self.checkpoint_call(continued, 'submit', experiment_id='p0001')
        self.assertEqual(self.done(job)['last_observation']['state'], 'SUCCEEDED')
        self.assertEqual(self.checkpoint_call(continued, 'collect', experiment_id='p0001')['status'], 'computed')
        self.finish(continued)

    def historical_control(self, method, *, portable=False, text_only=False):
        """Unmeasured history: reading derived measurements must not mask storage defects."""
        from autotqft.realization.study_handoff import study_history
        from autotqft.realization.mps_test import document, OPTIONS
        name = method + ('-portable' if portable else '-text' if text_only else '-reference')
        policy = {**POLICY, 'max_cells': 4}
        source = self.root/(name+'-model.json')
        source.write_bytes(numerical.encoded(document('spin_half', shape=[2, 2])))
        task = self.root/(name+'-original-task')
        numerical.prepare_task(source, task, policy)
        original = self.worker(name+'-original', task)
        self.addCleanup(original.close)
        options = {'method': method, 'reason': 'Small retained-state storage control; no phase inference.'}
        if method == 'dmrg':
            options['mps_options'] = OPTIONS
        elif method == 'matrix_free':
            options['low_energy'] = {'dense_pilot_max_dimension': 1, 'initial_count': 2,
                                    'max_count': 4, 'memory_bytes': 512*MIB}
        key = self.checkpoint_call(original, 'create_experiment', **options)['experiment_id']
        self.assertEqual(self.checkpoint_call(original, 'run', experiment_id=key)['status'], 'computed')
        study = self.finish(original)
        physical = original.numerical_session.document
        history = study_history(study, physical)
        task = self.root/(name+'-history-task')
        numerical.prepare_task(source, task, policy, history=history,
                               history_run=None if portable or text_only else original.run_root)
        if portable:
            for ref in history['studies'][0]['raw_arrays']:
                destination = task/'frames/s0001'/ref['resource']
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(original.numerical_session.root/ref['resource'], destination)
        receipt = self.root/(name+'-execution.json')
        jobs.prepare(task, self.pool.root, receipt, threads=2, memory_bytes=512*MIB)
        worker = self.worker(name+'-history', task, receipt)
        self.addCleanup(worker.close)
        return source, task, receipt, worker, history

    def test_portable_history_reuses_dense_sparse_and_native_states(self):
        from autotqft.realization.mps_test import OPTIONS
        for method in ('dense', 'matrix_free', 'dmrg'):
            with self.subTest(method=method):
                _, task, receipt, worker, _ = self.historical_control(method, portable=True)
                # Input staging has no lifetime authority after acceptance.
                shutil.rmtree(task/'frames')
                request = {'experiment_id': 'history/s0001/p0001', 'kind': 'entanglement',
                           'regions': [[0]], 'reason': 'Measure the supplied independent state.'}
                if method != 'dmrg':
                    request['qs'] = [1]
                direct = self.checkpoint_call(worker, 'measure', **request)
                self.assertEqual(direct['status'], 'computed')
                launched = self.launch_measurement(worker, request)
                collected = self.checkpoint_call(worker, 'collect', job=launched['job'])
                self.assertEqual(self.measured(worker, direct)['result'],
                                 self.measured(worker, collected['measurement'])['result'])
                if method == 'dmrg':
                    refined = self.checkpoint_call(worker, 'create_experiment', method='dmrg',
                        initial_experiment_id='history/s0001/p0001', mps_options=OPTIONS,
                        reason='Reuse the retained MPS rather than restarting from a product state.')
                    submitted = self.checkpoint_call(worker, 'submit', experiment_id=refined['experiment_id'])
                    self.job_ids.append(submitted['job'])
                    self.assertEqual(self.done(submitted['job'])['last_observation']['state'], 'SUCCEEDED')
                    self.assertEqual(self.checkpoint_call(worker, 'collect', job=submitted['job'])['status'], 'computed')
                self.assert_reopen(worker)

    def test_unmeasured_history_loss_is_not_a_text_only_export_or_handoff(self):
        from autotqft.realization.study_handoff import export_numerical, study_history
        for method in ('dense', 'matrix_free', 'dmrg'):
            for portable in (False, True):
                with self.subTest(method=method, portable=portable):
                    source, _, _, worker, history = self.historical_control(method, portable=portable)
                    study = self.finish(worker)
                    physical = worker.numerical_session.document
                    ref = history['studies'][0]['raw_arrays'][0]
                    path = numerical.retained_path(worker.numerical_session, 'history/s0001/p0001')/ref['resource']
                    raw = path.read_bytes()
                    for failure in ('missing', 'corrupt'):
                        with self.subTest(failure=failure):
                            if failure == 'missing':
                                path.unlink()
                            else:
                                path.write_bytes(raw[:-1]+bytes([raw[-1]^1]))
                            destination = self.root/(method+str(portable)+failure+'-export')
                            next_task = destination.with_name(destination.name+'-task')
                            try:
                                if failure == 'missing':
                                    frame = worker.dispatch('numerical-study.describe', {})['history'][0]['frames'][0]
                                    self.assertFalse(frame['states_available'])
                                    self.assertEqual(frame['unavailable_reason'], 'supplied_state_files_missing')
                                with self.assertRaises(ValueError):
                                    export_numerical(worker.run_root, destination, physical)
                                self.assertFalse(destination.exists())
                                self.assertFalse(list(self.root.glob('.numerical-export-*')))
                                with self.assertRaises(ValueError):
                                    numerical.prepare_task(source, next_task, {**POLICY, 'max_cells': 4},
                                        history=study_history(study, physical), history_run=worker.run_root)
                                self.assertFalse(next_task.exists())
                            finally:
                                path.write_bytes(raw)

    def test_unmeasured_history_export_is_independent_and_keeps_availability(self):
        from autotqft.realization.study_handoff import export_numerical, study_history
        for method in ('dense', 'matrix_free', 'dmrg'):
            for text_only in (False, True):
                with self.subTest(method=method, text_only=text_only):
                    source, _, _, worker, history = self.historical_control(method, text_only=text_only)
                    study = self.finish(worker)
                    physical = worker.numerical_session.document
                    exported = self.root/(method+str(text_only)+'-exported')
                    export_numerical(worker.run_root, exported, physical)
                    self.assertEqual(reopen_numerical(exported, physical), study)
                    # The archive must survive relocation and loss of every original state owner.
                    moved = exported.with_name(exported.name+'-moved')
                    exported.rename(moved)
                    for ref in history['studies'][0]['raw_arrays']:
                        path = numerical.retained_path(worker.numerical_session, 'history/s0001/p0001')/ref['resource']
                        if path.exists():
                            path.unlink()
                    task = self.root/(method+str(text_only)+'-exported-task')
                    numerical.prepare_task(source, task, {**POLICY, 'max_cells': 4},
                        history=study_history(study, physical), history_run=moved)
                    consumer = self.worker(method+str(text_only)+'-consumer', task)
                    self.addCleanup(consumer.close)
                    frame = self.checkpoint_call(consumer, 'describe')['history'][0]['frames'][0]
                    self.assertEqual(frame['states_available'], not text_only)
                    if text_only:
                        self.assertEqual(frame['unavailable_reason'], 'states_not_supplied')
                    if not text_only:
                        params = {} if method == 'dmrg' else {'qs': [1]}
                        result = self.checkpoint_call(consumer, 'measure', experiment_id='history/s0001/p0001',
                            kind='entanglement', regions=[[0]], reason='Reuse the relocated export.', **params)
                        self.assertEqual(result['status'], 'computed')

    def test_export_validates_copied_historical_bytes_before_publication(self):
        from autotqft.realization import resource_read
        from autotqft.realization.study_handoff import export_numerical
        _, _, _, worker, _ = self.historical_control('dense')
        self.finish(worker)
        copy = resource_read.copy_file
        def damaged_copy(source, target):
            copy(source, target)
            if Path(target).suffix == '.npz':
                raw = Path(target).read_bytes()
                Path(target).write_bytes(raw[:-1]+bytes([raw[-1]^1]))
        output = self.root/'damaged-export'
        with patch.object(resource_read, 'copy_file', side_effect=damaged_copy), self.assertRaises(ValueError):
            export_numerical(worker.run_root, output, worker.numerical_session.document)
        self.assertFalse(output.exists())

    def test_portable_history_can_select_one_native_state_without_its_sibling(self):
        from autotqft.realization.study_handoff import export_numerical, study_history
        from autotqft.realization import resource_read
        _, _, original, _, _ = self.mes_checkpoint(native=True)
        history = study_history(self.finish(original), original.numerical_session.document)
        task = self.root/'selected-native-task'
        numerical.prepare_task(self.source, task, {**POLICY, 'max_cells': 4}, history=history)
        reference = history['studies'][0]['raw_arrays'][0]
        path = task/'frames/s0001'/reference['resource']
        path.parent.mkdir(parents=True)
        shutil.copyfile(original.numerical_session.root/reference['resource'], path)
        # An ordinary-copy filesystem must preserve the same scientific behavior.
        with patch.object(resource_read, '_clone_file', return_value=False):
            worker = self.worker('selected-native', task)
            self.addCleanup(worker.close)
            frames = worker.dispatch('numerical-study.describe', {})['history'][0]['frames']
            self.assertEqual([row['states_available'] for row in frames], [True, False])
            result = self.checkpoint_call(worker, 'measure', experiment_id=frames[0]['experiment_id'],
                kind='entanglement', regions=[[0]], reason='Only the selected native state is supplied.')
            self.assertEqual(result['status'], 'computed')
            expected = self.finish(worker)
            output = self.root/'selected-native-export'
            export_numerical(worker.run_root, output, worker.numerical_session.document)
            self.assertEqual(reopen_numerical(output, worker.numerical_session.document), expected)
            self.assertEqual(len(list(output.rglob('state.h5'))), 1)

    def test_exported_continuation_does_not_reopen_superseded_task_frames(self):
        from autotqft.realization.study_handoff import export_numerical
        for method in ('dense', 'dmrg'):
            with self.subTest(method=method):
                _, task, _, worker, history = self.historical_control(method)
                worker.checkpoint()
                physical = worker.numerical_session.document
                exported = self.root/(method+'-continuation-export')
                export_numerical(worker.run_root, exported, physical, stage='research')
                worker.close()
                ref = history['studies'][0]['raw_arrays'][0]
                (numerical.retained_path(worker.numerical_session, 'history/s0001/p0001')/ref['resource']).unlink()
                # A new intake still requires its supplied frames. A continuation
                # and its C connection use the accepted owner's frames instead.
                with self.assertRaises(ValueError):
                    numerical.task_inputs(task)
                self.assertEqual(jobs.preview(task, self.pool.root, memory_bytes=512*MIB)['status'], 'planned')
                receipt = self.root/(method+'-new-connection.json')
                jobs.prepare(task, self.pool.root, receipt, memory_bytes=512*MIB)
                continued = Worker(self.root/(method+'-export-continuation'), 'numerical-study',
                    numerical_task=task, numerical_context=exported, numerical_execution=receipt)
                self.addCleanup(continued.close)
                params = {} if method == 'dmrg' else {'qs': [1]}
                result = self.checkpoint_call(continued, 'measure', experiment_id='history/s0001/p0001',
                    kind='entanglement', regions=[[0]], reason='Use the independently retained state.', **params)
                self.assertEqual(result['status'], 'computed')

    def test_task_preparation_failure_leaves_no_partial_input(self):
        task = self.root/'atomic-task'
        write = Path.write_bytes
        def interrupted(path, raw):
            if path.name == 'policy.json':
                raise OSError('injected disk write failure')
            return write(path, raw)
        with patch.object(Path, 'write_bytes', interrupted), self.assertRaises(OSError):
            numerical.prepare_task(self.source, task, POLICY)
        self.assertFalse(task.exists())
        self.assertFalse(list(self.root.glob('.numerical-prepare-*')))
        numerical.prepare_task(self.source, task, POLICY)
        self.assertEqual(json.loads(numerical.task_inputs(task)['policy.json']), POLICY)

    def test_selected_payload_does_not_grow_with_unrelated_research(self):
        task, receipt, worker = self.solved_checkpoint()
        session = worker.numerical_session
        request = {'plan': 'p0001', 'kind': 'entanglement', 'qs': [1], 'regions': [[0]],
                   'reason': 'The same original state and physical cut.'}
        before = numerical.prepare_measurement(session, request)[1]['measurement.json']
        for index in range(8):
            self.checkpoint_call(worker, 'measure', experiment_id='p0001', kind='local', qs=[1],
                factor_indices=[index % 2], pairs=[], reason='An independent local observation.')
        after = numerical.prepare_measurement(session, request)[1]['measurement.json']
        self.assertEqual(before, after)
        self.assertEqual(len(session.ledger['measurements']), 8)
        public_request = {('experiment_id' if k == 'plan' else k): v for k, v in request.items()}
        launched = self.launch_measurement(worker, public_request)
        prepared = self.pool.prepared(launched['job'], load_inputs=False)
        self.assertFalse(any(name.startswith('task/') for name in prepared['inputs']))
        self.assertEqual(prepared['inputs']['measurement.json'].read_bytes(), before)
        self.assertEqual(self.checkpoint_call(worker, 'collect', job=launched['job'])['status'], 'computed')

    def test_continuation_history_and_export_keep_original_states(self):
        from autotqft.realization.study_handoff import export_numerical
        from autotqft.realization.research_report import numerical_report
        task, receipt, worker = self.solved_checkpoint()
        root = worker.numerical_session.root
        arrays = numerical.experiment(worker.numerical_session, 'p0001')
        source = arrays.root/arrays.record['arrays']['resource']
        original = numerical.file_binding(source)
        for index in range(3):
            worker = self.branch('continued-%d' % index, task, receipt, worker)
            self.assertEqual(worker.numerical_session.root, root)
            self.assertFalse((worker.run_root/'numerical').exists())
        self.assertFalse(list(root.rglob('*.npz')))
        self.assertFalse((root/'executions').exists())
        study = self.finish(worker)
        self.assertIn('Original frozen numerical analysis', numerical_report(worker.run_root, base=self.root))
        physical = worker.numerical_session.document
        next_task = self.root/'history-task'
        numerical.prepare_task(self.source, next_task, POLICY, history=blind_history(study, physical), history_run=worker.run_root)
        self.assertFalse(list(next_task.rglob('*.npz')))
        next_worker = self.worker('history-reuse', next_task)
        shutil.rmtree(next_task)  # Accepted state references outlive input staging.
        measured = self.checkpoint_call(next_worker, 'measure', experiment_id='history/s0001/p0001',
            kind='entanglement', qs=[1], regions=[[0]], reason='Measure the original retained frame.')
        self.assertEqual(measured['status'], 'computed')
        self.assertEqual(numerical.file_binding(source), original)
        self.assertFalse(list(next_worker.numerical_session.root.rglob('*.npz')))
        expected = self.finish(next_worker)
        exported = self.root/'portable'
        export_numerical(next_worker.run_root, exported, physical)
        hidden = source.with_suffix('.unavailable')
        source.rename(hidden)
        try:
            self.assertEqual(reopen_numerical(exported, physical), expected)
            with self.assertRaises(ValueError):
                reopen_numerical(next_worker.run_root, physical)
        finally:
            hidden.rename(source)

    def test_failed_checkpoint_recovers_the_original_completed_job(self):
        task, receipt, worker = self.solved_checkpoint()
        request = {'experiment_id': 'p0001', 'kind': 'entanglement', 'qs': [1], 'regions': [[0]],
                   'reason': 'A complete output before an interrupted checkpoint.'}
        launched = self.launch_measurement(worker, request)
        original = numerical.file_binding(self.pool.root/'jobs'/launched['job']/'result.json')
        before = (worker.run_root/'worker/ledger.json').read_bytes()
        worker.dispatch('numerical-study.collect', {'job': launched['job']})
        replace = numerical.storage.os.replace
        def fail_checkpoint(source, target):
            if Path(target) == worker.run_root/'worker/ledger.json':
                raise OSError('injected interrupted ledger publication')
            return replace(source, target)
        with patch.object(numerical.storage.os, 'replace', side_effect=fail_checkpoint), self.assertRaises(OSError):
            worker.checkpoint()
        self.assertEqual((worker.run_root/'worker/ledger.json').read_bytes(), before)
        continued = self.branch('checkpoint-recovery', task, receipt, worker)
        with patch.object(numerical.dense_reference, 'solve', side_effect=AssertionError('No repeated solve')):
            result = self.checkpoint_call(continued, 'collect', job=launched['job'])
        self.assertEqual(result['status'], 'computed')
        self.assertEqual(len(self.finish(continued)['measurements']), 1)
        self.assertEqual(numerical.file_binding(self.pool.root/'jobs'/launched['job']/'result.json'), original)
        self.assertEqual(len(list((self.pool.root/'jobs').iterdir())), 2)
        self.assertTrue(list(continued.numerical_session.root.glob('uncommitted-*')))

    def test_writer_process_loss_and_stale_checkpoint_do_not_fork_science(self):
        import subprocess
        import sys
        task, receipt, worker = self.solved_checkpoint()
        worker.close()
        child_run, ready = self.root/'child', self.root/'ready'
        script = """import sys,time
from pathlib import Path
from autotqft.dshworker import Worker
w=Worker(sys.argv[1], 'numerical-study', numerical_task=sys.argv[2], numerical_execution=sys.argv[3], numerical_context=sys.argv[4])
Path(sys.argv[5]).touch()
time.sleep(60)
"""
        with (self.root/'child.log').open('w') as log:
            process = subprocess.Popen([sys.executable, '-B', '-c', script, str(child_run), str(task), str(receipt),
                                        str(worker.run_root), str(ready)], stdout=log, stderr=log)
            try:
                wait_for(ready.exists)
                with patch('autotqft.realization.study_handoff.reopen_numerical',
                           side_effect=AssertionError('Acquire ownership before reading a live checkpoint')), \
                     self.assertRaisesRegex(ValueError, 'active writer'):
                    Worker(self.root/'concurrent', 'numerical-study', numerical_task=task,
                           numerical_execution=receipt, numerical_context=child_run)
            finally:
                process.terminate()
                process.wait(timeout=10)
        continued = Worker(self.root/'after-loss', 'numerical-study', numerical_task=task,
                           numerical_execution=receipt, numerical_context=child_run)
        self.checkpoint_call(continued, 'measure', experiment_id='p0001', kind='entanglement', qs=[1], regions=[[0]],
                             reason='A new observation after process loss.')
        continued.close()
        with self.assertRaisesRegex(ValueError, 'precedes accepted research'):
            Worker(self.root/'stale', 'numerical-study', numerical_task=task,
                   numerical_execution=receipt, numerical_context=worker.run_root)
        self.assertEqual(reopen_numerical(worker.run_root, worker.numerical_session.document, stage='research').get('measurements', []), [])

    def test_native_stop_retains_candidate_for_reconnection_and_warm_start(self):
        from autotqft.realization.mps_test import document, OPTIONS
        doc = document('hardcore_boson', complex_action=True, n=6)
        self.source.write_bytes(numerical.encoded(doc))
        task, receipt = self.root/'native-stop-task', self.root/'native-stop-execution.json'
        numerical.prepare_task(self.source, task, {**POLICY, 'max_dimension': 64, 'max_cells': 6,
                                                   'memory_bytes': 512*MIB})
        jobs.prepare(task, self.pool.root, receipt, threads=2, memory_bytes=512*MIB, wall_seconds=20)
        worker = self.worker('native-stop', task, receipt)
        sector = {'charges': [{'kind': 'sum', 'local_values': [[0, 1]]*6}], 'label': [3]}
        options = deepcopy(OPTIONS)
        options.update(max_sweeps=2000, min_sweeps=2000)
        options['trunc_params']['chi_max'] = 2
        chosen = self.checkpoint_call(worker, 'create_experiment', method='dmrg', mps_options=options,
                                      sector=sector, seed=4)['experiment_id']
        started = self.checkpoint_call(worker, 'submit', experiment_id=chosen)
        self.job_ids.append(started['job'])
        def initialized():
            view = worker.dispatch('numerical-study.inspect', {'experiment_id': chosen})
            return view if any(e['phase'] in {'dmrg_solve_start', 'dmrg_sweep'}
                              for e in view['solver_progress']) else None
        view = wait_for(initialized)
        self.checkpoint_call(worker, 'control', experiment_id=chosen, action='stop',
                             observed_at=view['last_observation']['observed_at'])
        terminal = self.done(started['job'])
        self.assertEqual(terminal['last_observation']['state'], 'SUCCEEDED', terminal['log_tail'])
        self.assertEqual(terminal['controls'][0]['result']['outcome'], 'applied')
        reopened = self.branch('native-stop-reconnected', task, receipt, worker)
        events, offset = [], 0
        while True:
            page = self.checkpoint_call(reopened, 'progress', experiment_id=chosen, offset=offset)
            events.extend(page['events'])
            if page['at_eof']:
                break
            offset = page['next_offset']
        self.assertTrue(any(e['phase'] == 'dmrg_stop_requested' for e in events))
        collected = self.checkpoint_call(reopened, 'collect', experiment_id=chosen)
        self.assertEqual(collected['status'], 'computed')
        state = numerical.retained_mps(reopened.numerical_session, chosen, 512*MIB)
        self.assertEqual(state.diagnostics['termination_reason'], 'explicit_stop_at_native_checkpoint')
        self.assertLess(state.diagnostics['sweep_stats']['sweep'][-1], 2000)
        self.assertEqual(state.diagnostics['options']['max_sweeps'], 2000)
        self.assertEqual(state.summary()['quality']['status'], 'variational_state_returned')
        selected = numerical.experiment(reopened.numerical_session, chosen)
        archive = selected.root/selected.record['arrays']['resource']
        original = archive.read_bytes()
        measured = self.checkpoint_call(reopened, 'measure', experiment_id=chosen, kind='entanglement',
            regions=[[0, 2]], memory_bytes=512*MIB, reason='Measure the explicitly stopped variational candidate.')
        self.assertEqual(measured['status'], 'computed')
        warm_options = deepcopy(OPTIONS)
        warm_options['trunc_params']['chi_max'] = 8
        warm = self.checkpoint_call(reopened, 'create_experiment', method='dmrg', mps_options=warm_options,
            sector=sector, initial_experiment_id=chosen)['experiment_id']
        launch = self.checkpoint_call(reopened, 'submit', experiment_id=warm)
        self.job_ids.append(launch['job'])
        self.assertEqual(self.done(launch['job'])['last_observation']['state'], 'SUCCEEDED')
        self.assertEqual(self.checkpoint_call(reopened, 'collect', experiment_id=warm)['status'], 'computed')
        result = numerical.retained_mps(reopened.numerical_session, warm, 512*MIB)
        self.assertEqual(result.diagnostics['initial_state'], 'retained_mps_copy')
        self.assertEqual(result.diagnostics['termination_reason'], 'native_stopping_criterion')
        self.assertEqual(archive.read_bytes(), original)
        self.finish(reopened)

    def test_selected_coordinates_beyond_int64_survive_execution_measurement_and_history(self):
        from autotqft.realization.conserved_sectors_test import model_for
        from autotqft.realization.study_handoff import blind_history as retained_history
        from autotqft.realization import low_energy
        doc, _ = model_for('spinless_fermion', complex_hopping=True)
        doc['instance']['shape'] = [24]
        self.source.write_bytes(numerical.encoded(doc))
        task, receipt = self.root/'wide-task', self.root/'wide-execution.json'
        numerical.prepare_task(self.source, task, {**POLICY, 'max_dimension': 72, 'max_cells': 24,
                                                  'memory_bytes': 512*MIB})
        jobs.prepare(task, self.pool.root, receipt, threads=2, memory_bytes=512*MIB, wall_seconds=20)
        worker = self.worker('wide-selection', task, receipt)
        selection = {'charges': [{'kind': 'sum', 'local_values': [[0, 1]]*72}], 'label': [1]}
        chosen = self.checkpoint_call(worker, 'create_experiment', sector=selection)
        self.assertEqual(chosen['availability'], 'ready')
        self.assertEqual((chosen['dimension'], chosen['full_dimension']), (72, 2**72))
        started = self.checkpoint_call(worker, 'submit', experiment_id=chosen['experiment_id'])
        self.job_ids.append(started['job'])
        terminal = self.done(started['job'])
        self.assertEqual(terminal['last_observation']['state'], 'SUCCEEDED', terminal['log_tail'])
        computed = self.checkpoint_call(worker, 'collect', experiment_id=chosen['experiment_id'])
        self.assertEqual(computed['status'], 'computed')
        frame = numerical.retained_frame(worker.numerical_session, chosen['experiment_id'], 512*MIB)
        self.assertEqual(frame.physical_indices[-1], 2**71)
        self.assertEqual(frame.states.dtype.name, 'complex128')
        measurement = {'experiment_id': chosen['experiment_id'], 'kind': 'entanglement',
                       'qs': [1], 'regions': [[0, 2]], 'memory_bytes': 512*MIB,
                       'reason': 'Contract the original selected coordinates without a full ket.'}
        submitted = self.launch_measurement(worker, measurement)
        restarted = self.branch('wide-reconnected', task, receipt, worker)
        measured = self.checkpoint_call(restarted, 'collect', job=submitted['job'])
        self.assertEqual(measured['status'], 'computed')
        self.assert_reopen(restarted)
        frozen = self.finish(restarted)
        history = retained_history(frozen, restarted.numerical_session.document)
        next_task = self.root/'wide-history-task'
        numerical.prepare_task(self.source, next_task, {**POLICY, 'max_dimension': 72, 'max_cells': 24},
                               history=history, history_run=restarted.run_root)
        continued = self.worker('wide-history', next_task)
        with patch.object(low_energy, 'solve_sector_dense', side_effect=AssertionError('No repeated solve')):
            repeated = self.checkpoint_call(continued, 'measure', **dict(measurement,
                experiment_id='history/s0001/'+chosen['experiment_id']))
        self.assertEqual(repeated['status'], 'computed')
        first = self.measured(restarted, measured['measurement'])['result']['regions'][0]['states']
        self.assertEqual(first, self.measured(continued, repeated)['result']['regions'][0]['states'])
        self.finish(continued)

    def setUp(self):
        parent = os.environ.get("AUTOTQFT_C_INTEGRATION_TEST_OUTPUT")
        self.root = Path(tempfile.mkdtemp(prefix=self._testMethodName + "-", dir=parent))
        if parent is None:
            self.addCleanup(lambda: shutil.rmtree(self.root))
        self.pool = execution.LocalExecution.create(self.root / "pool", threads=2, memory_bytes=512 * MIB)
        self.source = self.root / "source.json"
        document = two_spins()
        document["id"] = "RESTRICTED_TARGET_CANARY"
        self.source.write_bytes(numerical.encoded(document))
        self.job_ids = []

    def tearDown(self):
        for job in self.job_ids:
            view = self.pool.inspect(job, log_bytes=0)
            if view["backend"] == "running":
                import uuid
                self.pool.control(job, control_id=uuid.uuid4().hex, action="cancel",
                                  expected_request=view["request"], observed_at=view["last_observation"]["observed_at"])
                self.done(job)

    def prepare(self, name="one", *, policy=None, history=None, memory=256 * MIB, shape=None, research=None):
        task, receipt = self.root / (name + "-task"), self.root / (name + "-execution.json")
        numerical.prepare_task(self.source, task, policy or POLICY, history=history, research=research)
        jobs.prepare(task, self.pool.root, receipt, threads=2, memory_bytes=memory, wall_seconds=20)
        worker = self.worker(name + "-selection", task, receipt)
        worker.dispatch("numerical-study.create_experiment", {"shape": shape or [1, 1], "reason": "Selected execution control."})
        # Exercise preparation recovery separately from an actual launch.
        with patch.object(execution.LocalExecution, "submit", return_value=None):
            response = worker.dispatch("numerical-study.submit", {"experiment_id": "p0001"})
        worker.checkpoint()
        self.job_ids.append(response["job"])
        return task, receipt, response["job"]

    def worker(self, name, task, receipt=None):
        return Worker(self.root / name, "numerical-study", numerical_task=task, numerical_execution=receipt)

    def done(self, job):
        def terminal():
            view = self.pool.reconcile(job)
            return view if view["last_observation"]["state"] in execution.TERMINAL and not view["reservation_held"] else None
        return wait_for(terminal)

    def finish(self, worker):
        worker.dispatch("numerical-study.analyze", {"observations": "Original computed results and failures are retained.",
            "limitations": "Finite controls; no phase identification.", "next_questions": "Select justified follow-up experiments."})
        worker.checkpoint()
        return reopen_numerical(worker.run_root, worker.numerical_session.document)

    def checkpoint_call(self, worker, verb, **params):
        try:
            return worker.dispatch('numerical-study.' + verb, params)
        finally:
            # The actual server retains failed requests as well as successes.
            worker.checkpoint()

    def solved_checkpoint(self):
        task, receipt, job = self.prepare(memory=512*MIB)
        worker = self.worker('base', task, receipt)
        self.checkpoint_call(worker, 'submit', experiment_id='p0001')
        self.assertEqual(self.done(job)['last_observation']['state'], 'SUCCEEDED')
        self.checkpoint_call(worker, 'collect', experiment_id='p0001')
        return task, receipt, worker

    def branch(self, name, task, receipt, base):
        base.close()
        return Worker(self.root/name, 'numerical-study', numerical_task=task,
                      numerical_execution=receipt, numerical_context=base.run_root)

    def fork(self, name, task, receipt, base):
        # Adversarial controls deliberately need independent, mutable histories.
        # Ordinary continuation is covered by branch() and shares its owner.
        from autotqft.realization.study_handoff import export_numerical
        snapshot = self.root/(name+'-independent-source')
        export_numerical(base.run_root, snapshot, base.numerical_session.document, stage='research')
        return Worker(self.root/name, 'numerical-study', numerical_task=task,
                      numerical_execution=receipt, numerical_context=snapshot)

    def launch_measurement(self, worker, request):
        submitted = self.checkpoint_call(worker, 'submit', measurement=request)
        self.job_ids.append(submitted['job'])
        terminal = self.done(submitted['job'])
        self.assertEqual(terminal['last_observation']['state'], 'SUCCEEDED', terminal['log_tail'])
        return submitted

    def measured(self, worker, ref):
        return json.loads(worker.numerical_session.resources[ref['resource']])

    def assert_reopen(self, worker):
        return reopen_numerical(worker.run_root, worker.numerical_session.document, stage='research')

    def mes_checkpoint(self, *, native=False):
        import numpy as np
        from autotqft.realization import observables as obs
        if native:
            from autotqft.realization.mps_test import document, OPTIONS, add
            doc = document('spin_half', shape=[2, 2])
            doc['terms'], doc['domains'] = [], {}
            for i in range(4):
                add(doc, -1, [('z', i), ('z', (i+1) % 4)])
            self.source.write_bytes(numerical.encoded(doc))
            task, receipt = self.root/'mps-task', self.root/'mps-execution.json'
            numerical.prepare_task(self.source, task, {**POLICY, 'max_cells': 4})
            jobs.prepare(task, self.pool.root, receipt, threads=2, memory_bytes=512*MIB)
            base = self.worker('base', task, receipt)
            ids = []
            for seed in (0, 2):
                key = self.checkpoint_call(base, 'create_experiment', method='dmrg', mps_options=OPTIONS, seed=seed)['experiment_id']
                self.assertEqual(self.checkpoint_call(base, 'run', experiment_id=key)['status'], 'computed')
                ids.append(key)
            mes_request = {'kind': 'mes', 'candidate_experiment_ids': ids, 'regions': [[0, 2]],
                'boundary_cycle': [1, 0], 'mes_options': {'starts': 8, 'seed': 3},
                'reason': 'Native basis identity control; no phase inference.'}
            changed = {**mes_request, 'mes_options': {'starts': 8, 'seed': 4}}
        else:
            task, receipt, base = self.solved_checkpoint()
            mes_request = {'experiment_id': 'p0001', 'kind': 'mes', 'qs': [2], 'regions': [[0]],
                'boundary_cycle': [1, 0], 'mes_options': {'starts': 2, 'seed': 7},
                'state_coefficients': obs.matrix_record(np.eye(2)[:, [0]]),
                'reason': 'One selected pure state in a degenerate finite frame.'}
            changed = {**mes_request, 'state_coefficients': obs.matrix_record(np.eye(2)[:, [1]])}
        return task, receipt, base, mes_request, changed

    def check_changed_mes(self, *, native):
        import numpy as np
        from autotqft.realization import observables as obs
        task, receipt, base, mes_request, changed = self.mes_checkpoint(native=native)
        a = self.fork('a', task, receipt, base)
        ra = self.checkpoint_call(a, 'measure', **mes_request)
        request = {'kind': 'mapping_class',
            'mes_bases': [{'measurement': ra['resource'], 'basis_index': 0, 'column_order': [0, 1] if native else [0]}],
            'action': [{'factor_indices': [0], 'matrix': obs.matrix_record(np.diag([1., -1.]))}],
            'mapping_class': 'internal unitary', 'cycle_action': [[1, 0], [0, 1]],
            'framing': 'Explicit local action, not a modular identification.', 'reason': 'Use the selected original basis.'}
        launched = self.launch_measurement(a, request)
        original = numerical.file_binding(self.pool.root/'jobs'/launched['job']/'result.json')
        same = self.fork('same', task, receipt, a)
        self.assertEqual(self.checkpoint_call(same, 'submit', measurement=request)['job'], launched['job'])
        kept = self.checkpoint_call(same, 'collect', job=launched['job'])
        self.assertEqual(kept['status'], 'computed')
        self.assert_reopen(same)
        b = self.fork('b', task, receipt, base)
        rb = self.checkpoint_call(b, 'measure', **changed)
        self.assertEqual(ra['resource'], rb['resource'])
        self.assertNotEqual(ra['sha256'], rb['sha256'])
        direct = self.checkpoint_call(b, 'measure', **request)
        expected = obs.matrix_from_record(self.measured(b, direct)['result']['matrix'])
        old = obs.matrix_from_record(self.measured(same, kept['measurement'])['result']['matrix'])
        self.assertGreater(float(np.linalg.norm(expected-old)), 1.)
        # An explicit old job ID also cannot deliver the wrong basis.
        with self.assertRaises(WorkerRefused):
            self.checkpoint_call(b, 'collect', job=launched['job'])
        self.assert_reopen(b)
        fresh = self.launch_measurement(b, request)
        self.assertNotEqual(fresh['job'], launched['job'])
        collected = self.checkpoint_call(b, 'collect', job=fresh['job'])
        value = self.measured(b, collected['measurement'])
        np.testing.assert_allclose(obs.matrix_from_record(value['result']['matrix']), expected, atol=1e-9)
        self.assertEqual(value['source_measurements'][0]['sha256'], rb['sha256'])
        self.assert_reopen(b)
        missing = self.fork('missing', task, receipt, base)
        with self.assertRaises(WorkerRefused):
            self.checkpoint_call(missing, 'collect', job=launched['job'])
        self.assertFalse(missing.numerical_session.ledger.get('measurements'))
        self.assert_reopen(missing)
        self.assertEqual(numerical.file_binding(self.pool.root/'jobs'/launched['job']/'result.json'), original)

    def test_changed_ed_mes_cannot_reuse_or_collect_another_basis(self):
        self.check_changed_mes(native=False)

    def test_changed_native_mps_mes_cannot_reuse_or_collect_another_basis(self):
        self.check_changed_mes(native=True)

    def check_mes_files_reopened(self, *, native):
        import numpy as np
        from collections import Counter
        from autotqft.realization import observables as obs, resource_read
        task, receipt, base, mes_request, _ = self.mes_checkpoint(native=native)
        references = []
        for region, cycle in ((mes_request['regions'], [1, 0]), ([[1, 3]] if native else [[1]], [0, 1])):
            ref = self.checkpoint_call(base, 'measure', **{**mes_request, 'regions': region, 'boundary_cycle': cycle})
            self.assertEqual(ref['status'], 'computed')
            references.append({'measurement': ref['resource'], 'basis_index': 0,
                               'column_order': [0, 1] if native else [0]})
        request = {'kind': 'modular_s', 'mes_bases': references,
                   'reason': 'Reuse original finite MES evidence; no modular identification.'}
        for mode in ('deleted', 'changed'):
            with self.subTest(native=native, mode=mode):
                worker = self.fork('direct-'+mode, task, receipt, base)
                path = worker.numerical_session.root/references[0]['measurement']
                raw = path.read_bytes()
                if mode == 'deleted':
                    path.unlink()
                else:
                    path.write_bytes(raw+b' ')
                with self.assertRaisesRegex(WorkerRefused, '(Missing|Changed) research artifact'):
                    self.checkpoint_call(worker, 'measure', **request)
                self.assertEqual(len(worker.numerical_session.ledger['measurements']), 2)
                path.write_bytes(raw)
                # One operation may reuse a checked file, but the next one must reopen it.
                with patch.object(resource_read, 'read_file', wraps=resource_read.read_file) as reads:
                    measured = self.checkpoint_call(worker, 'measure', **request)
                counts = Counter((str(c.args[0]), c.args[1]) for c in reads.call_args_list)
                self.assertTrue(counts)
                self.assertEqual(max(counts.values()), 1)
                self.assertEqual(measured['status'], 'computed')
                self.assert_reopen(worker)

        mapping = {'kind': 'mapping_class', 'mes_bases': references[:1],
            'action': [{'factor_indices': [0], 'matrix': obs.matrix_record(-np.eye(2))}],
            'mapping_class': 'internal unitary', 'cycle_action': [[1, 0], [0, 1]],
            'framing': 'Explicit local action; no modular identification.',
            'reason': 'Check the original MES dependency before collection.'}
        for mode in ('deleted', 'changed'):
            with self.subTest(native=native, mode=mode, boundary='collection'):
                worker = self.fork('collect-'+mode, task, receipt, base)
                launched = self.launch_measurement(worker, mapping)
                path = worker.numerical_session.root/references[0]['measurement']
                raw = path.read_bytes()
                if mode == 'deleted':
                    path.unlink()
                else:
                    path.write_bytes(raw+b' ')
                for verb, params in (('submit', {'measurement': mapping}), ('collect', {'job': launched['job']})):
                    with self.assertRaisesRegex(WorkerRefused, '(Missing|Changed) research artifact'):
                        self.checkpoint_call(worker, verb, **params)
                job = next(j for j in worker.numerical_session.jobs.values() if j.job == launched['job'])
                self.assertFalse(job.collected)
                self.assertIsNone(job.ledger['collection'])
                self.assertEqual(len(worker.numerical_session.ledger['measurements']), 2)
                path.write_bytes(raw)
                continued = self.fork('retry-'+mode, task, receipt, worker)
                self.assertEqual(self.checkpoint_call(continued, 'submit', measurement=mapping)['job'], launched['job'])
                collected = self.checkpoint_call(continued, 'collect', job=launched['job'])
                self.assertEqual(collected['status'], 'computed')
                self.assert_reopen(continued)
                # An idempotent collection also checks its selected evidence anew.
                current = continued.numerical_session.root/references[0]['measurement']
                current.unlink()
                with self.assertRaisesRegex(WorkerRefused, 'Missing research artifact'):
                    self.checkpoint_call(continued, 'collect', job=launched['job'])
                current.write_bytes(raw)
                self.assertTrue(self.checkpoint_call(continued, 'collect', job=launched['job'])['computation_collected'])
                self.assert_reopen(continued)

    def test_ed_mes_files_are_reopened_before_reuse_and_collection(self):
        self.check_mes_files_reopened(native=False)

    def test_native_mps_mes_files_are_reopened_before_reuse_and_collection(self):
        self.check_mes_files_reopened(native=True)

    def check_source_files_reopened(self, *, native=False, partial=False, historical=False):
        from collections import Counter
        import numpy as np
        from autotqft.realization import resource_read, mps, low_energy_run
        if native:
            task, receipt, base, request, _ = self.mes_checkpoint(native=True)
        elif partial:
            from autotqft.realization.partial_study_test import noncommuting_model
            self.source.write_bytes(numerical.encoded(noncommuting_model()))
            task, receipt = self.root/'partial-task', self.root/'partial-execution.json'
            policy = {**POLICY, 'max_dimension': 256, 'max_cells': 4, 'low_energy': {
                'dense_pilot_max_dimension': 1, 'initial_count': 2, 'max_count': 4, 'memory_bytes': 512*MIB,
                'count_max_sectors': 0, 'preconditioner': 'none', 'allow_empirical_observables': True}}
            numerical.prepare_task(self.source, task, policy)
            jobs.prepare(task, self.pool.root, receipt, threads=2, memory_bytes=512*MIB)
            base = self.worker('partial-base', task, receipt)
            self.checkpoint_call(base, 'create_experiment', shape=[2, 1], method='matrix_free',
                                 reason='Partial archive collection control.')
            self.assertEqual(self.checkpoint_call(base, 'run', experiment_id='p0001')['status'], 'computed')
            self.assertIn('low_energy_archive', base.numerical_session.runs['p0001'])
        else:
            task, receipt, base = self.solved_checkpoint()
        if not native:
            request = {'experiment_id': 'p0001', 'kind': 'entanglement', 'qs': [1], 'regions': [[0]],
                       'reason': 'Retain the original source evidence through collection.'}
        if historical:
            original = self.finish(base)
            task, receipt = self.root/'history-task', self.root/'history-execution.json'
            numerical.prepare_task(self.source, task, {**POLICY, 'max_cells': 4, 'max_runs': 0},
                history=blind_history(original, base.numerical_session.document), history_run=base.run_root)
            jobs.prepare(task, self.pool.root, receipt, threads=2, memory_bytes=512*MIB)
            base = self.worker('history-base', task, receipt)
            if native:
                request['candidate_experiment_ids'] = ['history/s0001/' + key for key in request['candidate_experiment_ids']]
            else:
                request['experiment_id'] = 'history/s0001/p0001'
        launched = self.launch_measurement(base, request)
        original_job = next(j for j in base.numerical_session.jobs.values() if j.job == launched['job'])
        # For MPS, remove the second candidate's evidence, not merely the anchor.
        key = list(original_job.measurement['sources'])[-1]
        result_path = self.pool.root/'jobs'/launched['job']/'result.json'
        result_binding = numerical.file_binding(result_path)
        fields = ['arrays', 'history'] if historical else [
            'arrays', 'summary', 'record', 'request', 'model', *([] if native else ['prefixes']),
            *(['low_energy_archive', 'physical'] if partial else [])]
        for boundary in ('first', 'repeated'):
            for field in fields:
                for mode in ('deleted', 'changed'):
                    with self.subTest(native=native, partial=partial, historical=historical,
                                      boundary=boundary, field=field, mode=mode):
                        name = '-'.join((boundary, field, mode))
                        worker = self.fork(name, task, receipt, base)
                        if boundary == 'repeated':
                            self.checkpoint_call(worker, 'collect', job=launched['job'])
                        session = worker.numerical_session
                        selected = numerical.experiment(session, key)
                        if field == 'history':
                            path = session.root/'inputs/history.json'
                        elif field in ('request', 'model'):
                            path = session.root/'plans'/key/(field+'.json')
                        elif field == 'record':
                            path = selected.root/selected.record['resource']
                        elif field == 'physical':
                            path = selected.root/selected.record['low_energy_archive']['resource']
                            path = path.with_name('physical.json')
                        else:
                            path = selected.root/selected.record[field]['resource']
                        raw = path.read_bytes()
                        before = deepcopy(session.ledger)
                        try:
                            if mode == 'deleted':
                                path.unlink()
                            else:
                                path.write_bytes(raw+b' ')
                            with self.assertRaisesRegex(WorkerRefused, '(Missing|Changed) research artifact'):
                                self.checkpoint_call(worker, 'collect', job=launched['job'])
                            self.assertEqual(session.ledger, before)
                            job = next(j for j in session.jobs.values() if j.job == launched['job'])
                            self.assertEqual(job.collected, boundary == 'repeated')
                        finally:
                            path.write_bytes(raw)
                        continued = self.fork('retry-'+name, task, receipt, worker)
                        with patch.object(resource_read, 'read_file', wraps=resource_read.read_file) as reads, \
                             patch.object(numerical.storage, 'read_file', new=reads), \
                             patch.object(np, 'load', side_effect=AssertionError('Collection must not load arrays')), \
                             patch.object(mps, 'load_result', side_effect=AssertionError('Collection must not load MPS')), \
                             patch.object(low_energy_run, 'load_frame', side_effect=AssertionError('Collection must not load a frame')):
                            kept = self.checkpoint_call(continued, 'collect', job=launched['job'])
                        self.assertTrue(kept['computation_collected'])
                        if boundary == 'first':
                            self.assertEqual(kept['status'], 'computed')
                        # Resolving a host location may reread its small map;
                        # scientific records and large arrays are checked once.
                        counts = Counter((str(c.args[0]), c.args[1]) for c in reads.call_args_list
                                         if c.args[1] != 'storage.json')
                        if boundary == 'first':
                            self.assertTrue(counts)
                            self.assertEqual(max(counts.values()), 1)
                            binary_reads = [c for c in reads.call_args_list if c.args[1].endswith(('.npz', '.h5'))]
                            self.assertTrue(binary_reads)
                            self.assertTrue(all(c.kwargs.get('check_only') for c in binary_reads))
                        else:
                            # Continuation already validated the accepted archive.
                            # A repeated acknowledgement is not a new collection
                            # and must not scan the same state payloads again.
                            self.assertEqual(kept['observation'], 'retained_collection')
                            self.assertEqual(counts, {})
                        self.assert_reopen(continued)
                        self.assertEqual(numerical.file_binding(result_path), result_binding)

    def test_ed_source_files_reopened_before_first_and_repeated_collection(self):
        self.check_source_files_reopened()

    def test_native_mps_source_files_reopened_before_first_and_repeated_collection(self):
        self.check_source_files_reopened(native=True)

    def test_partial_archive_members_reopened_before_collection(self):
        self.check_source_files_reopened(partial=True)

    def test_historical_ed_sources_reopened_before_collection(self):
        self.check_source_files_reopened(historical=True)

    def test_historical_native_mps_sources_reopened_before_collection(self):
        self.check_source_files_reopened(native=True, historical=True)

    def test_measurement_waits_for_original_experiment_collection(self):
        task, receipt, base = self.solved_checkpoint()
        request = {'experiment_id': 'p0001', 'kind': 'entanglement', 'qs': [1], 'regions': [[0]],
                   'reason': 'Collect the original source before its measurement.'}
        launched = self.launch_measurement(base, request)
        worker = self.worker('without-source-collection', task, receipt)
        before = deepcopy(worker.numerical_session.ledger)
        with self.assertRaisesRegex(WorkerRefused, 'Retain or reconnect the original source experiments'):
            self.checkpoint_call(worker, 'collect', job=launched['job'])
        self.assertEqual(worker.numerical_session.ledger, before)
        self.checkpoint_call(worker, 'collect', experiment_id='p0001')
        kept = self.checkpoint_call(worker, 'collect', job=launched['job'])
        self.assertEqual(kept['status'], 'computed')
        self.assert_reopen(worker)

    def test_text_only_mes_reuse_reopens_its_history_container(self):
        task, receipt, base, mes_request, _ = self.mes_checkpoint()
        references = []
        for cycle in ([1, 0], [0, 1]):
            ref = self.checkpoint_call(base, 'measure', **{**mes_request, 'boundary_cycle': cycle})
            references.append({'measurement': 'history/s0001/'+ref['resource'],
                               'basis_index': 0, 'column_order': [0]})
        original = self.finish(base)
        task = self.root/'history-task'
        numerical.prepare_task(self.source, task, POLICY, history=blind_history(original, base.numerical_session.document))
        worker = self.worker('text-only', task)
        self.assertFalse((worker.numerical_session.root/'history').exists())
        request = {'kind': 'modular_s', 'mes_bases': references,
                   'reason': 'Text-only history is physical evidence in its original container.'}
        path = worker.numerical_session.root/'inputs/history.json'
        raw = path.read_bytes()
        with patch.object(numerical, 'retained_frame', side_effect=AssertionError('No state load for saved MES overlap')):
            for mode in ('deleted', 'changed'):
                with self.subTest(mode=mode):
                    if mode == 'deleted':
                        path.unlink()
                    else:
                        path.write_bytes(raw+b' ')
                    with self.assertRaisesRegex(WorkerRefused, '(Missing|Changed) research artifact: inputs/history.json'):
                        self.checkpoint_call(worker, 'measure', **request)
                    path.write_bytes(raw)
                    self.assertEqual(self.checkpoint_call(worker, 'measure', **request)['status'], 'computed')
                    self.assert_reopen(worker)

    def test_sector_files_are_reopened_before_measurement_and_collection(self):
        task, receipt = self.root/'sector-task', self.root/'sector-execution.json'
        numerical.prepare_task(self.source, task, POLICY)
        jobs.prepare(task, self.pool.root, receipt, threads=2, memory_bytes=512*MIB)
        base = self.worker('sector-base', task, receipt)
        ids = []
        for momentum in (0, 1):
            key = self.checkpoint_call(base, 'create_experiment', shape=[2, 1], sector={
                'charges': [{'kind': 'sum', 'local_values': [[0, 1]]*4}], 'label': [1],
                'translation': {'axes': [0], 'momenta': [momentum]}})['experiment_id']
            self.assertEqual(self.checkpoint_call(base, 'run', experiment_id=key)['status'], 'computed')
            ids.append(key)
        union = self.checkpoint_call(base, 'compare_sectors', experiment_ids=ids, charge_label=[1], qs=[1],
                                     reason='Original momentum coverage snapshot.')
        request = {'sector_analysis': union['resource'], 'kind': 'entanglement', 'qs': [1],
                   'regions': [[0]], 'reason': 'Keep original union coverage with the selected state.'}
        for mode in ('deleted', 'changed'):
            with self.subTest(mode=mode):
                worker = self.fork('sector-'+mode, task, receipt, base)
                launched = self.launch_measurement(worker, request)
                path = worker.numerical_session.root/union['resource']
                raw = path.read_bytes()
                if mode == 'deleted':
                    path.unlink()
                else:
                    path.write_bytes(raw+b' ')
                for verb, params in (('measure', request), ('submit', {'measurement': request}),
                                     ('collect', {'job': launched['job']})):
                    with self.assertRaisesRegex(WorkerRefused, '(Missing|Changed) research artifact'):
                        self.checkpoint_call(worker, verb, **params)
                self.assertFalse(worker.numerical_session.ledger.get('measurements'))
                path.write_bytes(raw)
                continued = self.fork('sector-retry-'+mode, task, receipt, worker)
                collected = self.checkpoint_call(continued, 'collect', job=launched['job'])
                self.assertEqual(collected['status'], 'computed')
                self.assertEqual(self.measured(continued, collected['measurement'])['source_sector_analysis'],
                                 {k: union[k] for k in ('resource', 'sha256', 'byte_count')})
                self.assert_reopen(continued)

    def test_sector_progress_preserves_original_comparison_and_measurement(self):
        from autotqft.realization.conserved_sectors_test import model_for
        document, charges = model_for('spinless_fermion')
        self.source.write_bytes(numerical.encoded(document))
        task = self.root/'sector-task'
        numerical.prepare_task(self.source, task, {**POLICY, 'max_cells': 3, 'max_dimension': 8})
        worker = self.worker('sector-progress', task)
        ids = [self.checkpoint_call(worker, 'create_experiment', sector={'charges': charges, 'label': [i]})['experiment_id']
               for i in (1, 2)]
        self.checkpoint_call(worker, 'run', experiment_id=ids[0])
        old = self.checkpoint_call(worker, 'compare_sectors', experiment_ids=ids, qs=[1, 2],
            reason='One sector is still pending.')
        request = {'sector_analysis': old['resource'], 'kind': 'entanglement', 'qs': [1],
                   'regions': [[0]], 'reason': 'Keep the actual incomplete evidence.'}
        before = self.checkpoint_call(worker, 'measure', **request)
        original = worker.numerical_session.resources[old['resource']]
        self.assert_reopen(worker)
        self.checkpoint_call(worker, 'run', experiment_id=ids[1])
        self.assert_reopen(worker)
        after = self.checkpoint_call(worker, 'measure', **request)
        for field in ('request', 'result', 'source_sector_analysis', 'source_sectors', 'sector_levels', 'sector_prefix_evidence'):
            self.assertEqual(self.measured(worker, before)[field], self.measured(worker, after)[field])
        new = self.checkpoint_call(worker, 'compare_sectors', experiment_ids=ids, qs=[1, 2],
            reason='New spectra create a separate comparison.')
        self.assertNotEqual(self.measured(worker, old)['sources'], self.measured(worker, new)['sources'])
        self.assertEqual(worker.numerical_session.resources[old['resource']], original)
        completed = self.finish(worker)
        physical = worker.numerical_session.document
        numerical.validate_history(blind_history(completed, physical), physical)

    def test_changed_sector_snapshot_cannot_reuse_stronger_coverage(self):
        task, receipt = self.root/'union-task', self.root/'union-execution.json'
        numerical.prepare_task(self.source, task, POLICY)
        jobs.prepare(task, self.pool.root, receipt, threads=2, memory_bytes=512*MIB)
        base = self.worker('union-base', task, receipt)
        ids = []
        for momentum in (0, 1):
            key = self.checkpoint_call(base, 'create_experiment', shape=[2, 1], sector={
                'charges': [{'kind': 'sum', 'local_values': [[0, 1]]*4}], 'label': [1],
                'translation': {'axes': [0], 'momenta': [momentum]}})['experiment_id']
            self.checkpoint_call(base, 'run', experiment_id=key)
            ids.append(key)
        a = self.fork('union-a', task, receipt, base)
        ra = self.checkpoint_call(a, 'compare_sectors', experiment_ids=ids, charge_label=[1], qs=[1], reason='Declared momentum domain.')
        first = self.measured(a, ra)['result']['levels'][0]['source']
        request = {'sector_analysis': ra['resource'], 'kind': 'entanglement', 'qs': [1],
                   'regions': [[0]], 'reason': 'Preserve original coverage.'}
        launched = self.launch_measurement(a, request)
        b = self.fork('union-b', task, receipt, base)
        rb = self.checkpoint_call(b, 'compare_sectors', experiment_ids=[first], charge_label=[1], qs=[1], reason='Declared momentum domain.')
        self.assertEqual(ra['resource'], rb['resource'])
        self.assertNotEqual(ra['sha256'], rb['sha256'])
        with self.assertRaises(WorkerRefused):
            self.checkpoint_call(b, 'collect', job=launched['job'])
        direct = self.checkpoint_call(b, 'measure', **request)
        fresh = self.launch_measurement(b, request)
        self.assertNotEqual(fresh['job'], launched['job'])
        imported = self.checkpoint_call(b, 'collect', job=fresh['job'])
        value = self.measured(b, imported['measurement'])
        self.assertEqual(value['source_sector_analysis']['sha256'], rb['sha256'])
        self.assertEqual(value['sector_prefix_evidence'], self.measured(b, direct)['sector_prefix_evidence'])
        self.assertFalse(value['sector_prefix_evidence'][0]['lowest_indices_checked'])
        self.assert_reopen(b)

    def test_collection_read_failure_remains_pending_and_reconnects(self):
        task, receipt, job = self.prepare(memory=512*MIB)
        worker = self.worker('collect-failure', task, receipt)
        self.checkpoint_call(worker, 'submit', experiment_id='p0001')
        self.done(job)
        with patch('autotqft.realization.study_handoff.reopen_numerical', side_effect=OSError('transient read failure')):
            with self.assertRaises(WorkerRefused):
                self.checkpoint_call(worker, 'collect', experiment_id='p0001')
        self.assertIsNone(worker.numerical_session.ledger['jobs']['p0001']['collection'])
        self.assertFalse(worker.numerical_session.jobs['p0001'].collected)
        self.assert_reopen(worker)
        continued = self.branch('continued', task, receipt, worker)
        self.assertEqual(self.checkpoint_call(continued, 'collect', experiment_id='p0001')['status'], 'computed')
        self.assertEqual(len(self.finish(continued)['runs']), 1)
        self.assertEqual([p.name for p in (self.pool.root/'jobs').iterdir()], [job])

    def test_collection_write_failures_roll_back_and_retry_original_outputs(self):
        task, receipt, worker = self.solved_checkpoint()
        request = {'experiment_id': 'p0001', 'kind': 'entanglement', 'qs': [2], 'regions': [[0]],
                   'reason': 'Retry original completed measurement after an output write failure.'}
        launched = self.launch_measurement(worker, request)
        session = worker.numerical_session
        original = numerical.file_binding(self.pool.root/'jobs'/launched['job']/'result.json')
        for prefix in ('measurements/', 'jobs/'):
            with self.subTest(failed_write=prefix):
                store = session.store
                def failing(key, raw):
                    result = store(key, raw)
                    if key.startswith(prefix):
                        raise OSError('transient failure after writing the file')
                    return result
                with patch.object(session, 'store', side_effect=failing), self.assertRaises(WorkerRefused):
                    self.checkpoint_call(worker, 'collect', job=launched['job'])
                self.assertIsNone(session.ledger['jobs'][launched['job']]['collection'])
                self.assertFalse(session.ledger.get('measurements'))
                self.assert_reopen(worker)
        continued = self.branch('write-retry', task, receipt, worker)
        self.assertEqual(self.checkpoint_call(continued, 'collect', job=launched['job'])['status'], 'computed')
        self.assertEqual(len(self.finish(continued)['measurements']), 1)
        self.assertEqual(numerical.file_binding(self.pool.root/'jobs'/launched['job']/'result.json'), original)

    def test_solve_and_cancelled_collection_writes_remain_retryable(self):
        for succeeded in (True, False):
            with self.subTest(succeeded=succeeded):
                name = 'solved' if succeeded else 'cancelled'
                task, receipt, job = self.prepare(name=name, memory=512*MIB)
                worker = self.worker(name+'-collect', task, receipt)
                if succeeded:
                    self.checkpoint_call(worker, 'submit', experiment_id='p0001')
                    self.done(job)
                else:
                    view = self.pool.inspect(job)
                    self.pool.control(job, control_id='c'*32, action='cancel',
                        expected_request=view['request'], observed_at=view['last_observation']['observed_at'])
                session = worker.numerical_session
                store = session.store
                def failing(key, raw):
                    value = store(key, raw)
                    if key.startswith('jobs/'):
                        raise OSError('provenance write failed after bytes reached disk')
                    return value
                with patch.object(session, 'store', side_effect=failing), self.assertRaises(WorkerRefused):
                    self.checkpoint_call(worker, 'collect', experiment_id='p0001')
                self.assertIsNone(session.ledger['jobs']['p0001']['collection'])
                self.assertFalse(session.ledger['runs'])
                self.assert_reopen(worker)
                continued = self.branch(name+'-retry', task, receipt, worker)
                outcome = self.checkpoint_call(continued, 'collect', experiment_id='p0001')
                self.assertEqual(outcome['status'], 'computed' if succeeded else 'unavailable')
                self.assertEqual(len(self.finish(continued)['runs']), 1)

    def test_preparation_failure_does_not_occupy_request_identity(self):
        task, receipt = self.root/'task', self.root/'execution.json'
        numerical.prepare_task(self.source, task, POLICY)
        jobs.prepare(task, self.pool.root, receipt, threads=2, memory_bytes=512*MIB)
        worker = self.worker('prepare-failure', task, receipt)
        self.checkpoint_call(worker, 'create_experiment', shape=[1, 1])
        before = receipt.read_bytes()
        with patch.object(execution, '_runtime', side_effect=OSError('unavailable runtime descriptor')):
            with self.assertRaises(WorkerRefused):
                self.checkpoint_call(worker, 'submit', experiment_id='p0001')
        self.assertEqual(before, receipt.read_bytes())
        self.assertEqual(list((self.pool.root/'jobs').iterdir()), [])
        self.assertEqual(list(self.pool.root.glob('.prepare-*')), [])
        self.assert_reopen(worker)
        continued = self.branch('prepare-retry', task, receipt, worker)
        job = self.checkpoint_call(continued, 'submit', experiment_id='p0001')['job']
        self.job_ids.append(job)
        self.assertEqual(self.done(job)['last_observation']['state'], 'SUCCEEDED')
        self.assertEqual(self.checkpoint_call(continued, 'collect', experiment_id='p0001')['status'], 'computed')
        self.finish(continued)

    def test_prepared_measurement_retry_ignores_unrelated_new_observations(self):
        task, receipt, worker = self.solved_checkpoint()
        request = {'experiment_id': 'p0001', 'kind': 'entanglement', 'qs': [2], 'regions': [[0]],
                   'reason': 'One selected physical contraction.'}
        with patch.object(jobs, 'StudyJob', side_effect=OSError('lost acceptance acknowledgement')):
            with self.assertRaises(WorkerRefused):
                self.checkpoint_call(worker, 'submit', measurement=request)
        prepared = next(p for p in (self.pool.root/'jobs').iterdir()
                        if p.name != worker.numerical_session.jobs['p0001'].job)
        frozen = numerical.file_binding(prepared/'input/measurement.json')
        self.checkpoint_call(worker, 'measure', experiment_id='p0001', kind='entanglement', qs=[1],
            regions=[[1]], reason='Unrelated observation before retrying the original job.')
        launched = self.launch_measurement(worker, request)
        self.assertEqual(launched['job'], prepared.name)
        self.assertEqual(numerical.file_binding(prepared/'input/measurement.json'), frozen)
        imported = self.checkpoint_call(worker, 'collect', job=launched['job'])
        direct = self.checkpoint_call(worker, 'measure', **request)
        self.assertEqual(self.measured(worker, imported['measurement'])['result'], self.measured(worker, direct)['result'])
        self.assertEqual(len(self.finish(worker)['measurements']), 3)

    def test_restore_unfinished_research_with_pending_and_collected_jobs(self):
        import hashlib
        task, receipt, job = self.prepare()
        original = self.worker("original", task, receipt)
        second = original.dispatch("numerical-study.create_experiment", {"shape": [2, 1], "reason": "Independent finite control."})
        original.dispatch("numerical-study.run", {"experiment_id": second["experiment_id"]})
        original.dispatch("numerical-study.submit", {"experiment_id": "p0001"})
        original.checkpoint()
        before = {str(p.relative_to(original.run_root)): hashlib.sha256(p.read_bytes()).hexdigest()
                  for p in original.run_root.rglob("*") if p.is_file() and p.name != 'storage.json'}
        original.close()
        with self.assertRaisesRegex(ValueError, "connection"):
            Worker(self.root / "missing-connection", "numerical-study", numerical_task=task,
                   numerical_context=original.run_root)
        # Restore both the ordinary scientific context and the original C
        # identity. No replacement computation is created after interruption.
        continued = Worker(self.root / "continued", "numerical-study", numerical_task=task,
                           numerical_execution=receipt, numerical_context=original.run_root)
        self.assertEqual(set(continued.numerical_session.experiments), {"p0001", "p0002"})
        self.done(job)
        continued.dispatch("numerical-study.collect", {"experiment_id": "p0001"})
        continued.checkpoint()
        # Once collected, a later research turn consumes the bound producer
        # archive without requiring the execution connection or its runtime.
        continued.close()
        offline = Worker(self.root / "offline", "numerical-study", numerical_task=task,
                         numerical_context=continued.run_root)
        observation = offline.dispatch("numerical-study.measure", {"experiment_id": "p0001", "kind": "local", "qs": [1],
            "factor_indices": [0], "pairs": [], "memory_bytes": 256*MIB, "reason": "Original collected states."})
        self.assertEqual(observation["status"], "computed")
        self.assertEqual(len(self.finish(offline)["runs"]), 2)
        self.assertEqual(before, {name: hashlib.sha256((original.run_root/name).read_bytes()).hexdigest() for name in before})
        self.assertEqual([p.name for p in (self.pool.root / "jobs").iterdir()], [job])

    def test_action_rejection_and_correction_survive_job_collection(self):
        import numpy as np
        from autotqft.realization import observables as obs
        task, receipt, worker = self.solved_checkpoint()
        request = {'experiment_id': 'p0001', 'kind': 'mapping_class', 'qs': [2],
            'mapping_class': 'identity', 'cycle_action': [[1, 0], [0, 1]],
            'framing': 'Finite input-recovery control.',
            'reason': 'Retain the rejected request and then correct it without another solve.'}
        bad = {**request, 'action': [{'factor_indices': [1, 0], 'matrix': obs.matrix_record(np.eye(4))}]}
        before = set(worker.numerical_session.ledger.get('jobs', {}))
        with self.assertRaisesRegex(WorkerRefused, r'action\[0\].factor_indices'):
            self.checkpoint_call(worker, 'submit', measurement=bad)
        self.assertEqual(set(worker.numerical_session.ledger.get('jobs', {})), before)
        bad['action'] = [{'factor_indices': [0, 1], 'matrix': obs.matrix_record(2*np.eye(4))}]
        launched = self.launch_measurement(worker, bad)
        continued = self.branch('action-reconnected', task, receipt, worker)
        collected = self.checkpoint_call(continued, 'collect', job=launched['job'])
        rejected = self.measured(continued, collected['measurement'])
        self.assertEqual(collected['status'], 'unavailable')
        self.assertIn('unitary and parity even', rejected['reason'])
        self.assertNotIn('result', rejected)
        original = continued.numerical_session.resources[collected['measurement']['resource']]
        corrected = {**request, 'action': [{'factor_indices': [0, 1], 'matrix': obs.matrix_record(np.eye(4))}]}
        launched = self.launch_measurement(continued, corrected)
        measured = self.checkpoint_call(continued, 'collect', job=launched['job'])
        value = self.measured(continued, measured['measurement'])
        self.assertEqual(measured['status'], 'computed')
        np.testing.assert_allclose(obs.matrix_from_record(value['result']['matrix']), np.eye(2), atol=1e-12)
        reopened = self.finish(continued)
        self.assertEqual(len(reopened['runs']), 1)
        self.assertEqual(len(reopened['measurements']), 2)
        self.assertEqual(reopened['files'][collected['measurement']['resource']], original)

    def test_retained_ed_measurement_waits_reconnects_and_reopens(self):
        task, receipt, solve = self.prepare(memory=512*MIB)
        worker = self.worker('measurement-selection', task, receipt)
        worker.dispatch('numerical-study.submit', {'experiment_id': 'p0001'})
        self.done(solve)
        worker.dispatch('numerical-study.collect', {'experiment_id': 'p0001'})
        request = {'experiment_id': 'p0001', 'kind': 'entanglement', 'qs': [1], 'regions': [[0]],
                   'reason': 'Retained physical-region contraction.'}
        with patch.object(numerical, 'retained_frame', side_effect=AssertionError('Preflight must not load states')):
            estimate = worker.dispatch('numerical-study.estimate_measurement', request)
        with patch('psutil.Process') as process:
            process.return_value.memory_info.return_value.rss = 2**40
            repeated = worker.dispatch('numerical-study.estimate_measurement', request)
        self.assertEqual(estimate['resource_estimate'], repeated['resource_estimate'])
        self.assertGreater(estimate['resource_estimate']['estimated_peak_bytes'], 0)
        original = worker.dispatch('numerical-study.measure', request)
        # Hold the existing thread pool with another independent calculation.
        source = self.root/'blocker.py'
        source.write_text("import time\nfrom pathlib import Path\nwhile not Path('release').exists(): time.sleep(.05)\nPath('done').write_text('ok')\n")
        held = self.pool.prepare(source_root=self.root, source_paths=['blocker.py'], inputs={},
            stages=[{'id': 'hold', 'argv': ['python', '../source/blocker.py'], 'required_outputs': ['done']}],
            threads=2, memory_bytes=128*MIB)
        self.job_ids.append(held['job'])
        self.pool.submit(held['job'])
        pending = worker.dispatch('numerical-study.submit', {'measurement': request})
        self.job_ids.append(pending['job'])
        self.assertEqual(pending['last_observation']['reason'], 'waiting_for_resources')
        self.assertEqual(worker.numerical_session.experiment_budget()['committed_runs'], 1)
        worker.checkpoint()
        worker.close()
        continued = Worker(self.root/'measurement-continuation', 'numerical-study', numerical_task=task,
            numerical_execution=receipt, numerical_context=worker.run_root)
        (self.pool.root/'jobs'/held['job']/'work/release').touch()
        self.done(held['job'])
        continued.dispatch('numerical-study.submit', {'job': pending['job']})
        terminal = self.done(pending['job'])
        self.assertEqual(terminal['last_observation']['state'], 'SUCCEEDED', terminal['log_tail'])
        events = continued.dispatch('numerical-study.progress', {'job': pending['job']})['events']
        self.assertEqual([e['phase'] for e in events if e['phase'].startswith('measurement_')],
                         ['measurement_start', 'measurement_return'])
        imported = continued.dispatch('numerical-study.collect', {'job': pending['job']})
        self.assertEqual(imported['status'], 'computed')
        a = json.loads(continued.numerical_session.resources[original['resource']])
        b = json.loads(continued.numerical_session.resources[imported['measurement']['resource']])
        self.assertEqual(a['result'], b['result'])
        self.assertEqual(a['source_run'], b['source_run'])
        reopened = self.finish(continued)
        self.assertEqual(len(reopened['measurements']), 2)
        self.assertEqual(len(reopened['runs']), 1)
        again = continued.dispatch('numerical-study.collect', {'job': pending['job']})
        self.assertTrue(again['computation_collected'])
        self.assertEqual(len(continued.numerical_session.ledger['measurements']), 2)
        history = blind_history(reopened, continued.numerical_session.document)
        numerical.validate_history(history, continued.numerical_session.document)
        later_task, later_receipt = self.root/'later-task', self.root/'later-execution.json'
        numerical.prepare_task(self.source, later_task, {**POLICY, 'max_runs': 0},
            history=history, history_run=continued.run_root)
        jobs.prepare(later_task, self.pool.root, later_receipt, threads=2, memory_bytes=512*MIB)
        later = self.worker('history-measurement', later_task, later_receipt)
        launched = later.dispatch('numerical-study.submit', {'measurement': {**request, 'experiment_id': 'history/s0001/p0001'}})
        self.job_ids.append(launched['job'])
        terminal = self.done(launched['job'])
        self.assertEqual(terminal['last_observation']['state'], 'SUCCEEDED', terminal['log_tail'])
        value = later.dispatch('numerical-study.collect', {'job': launched['job']})
        self.assertEqual(json.loads(later.numerical_session.resources[value['measurement']['resource']])['result'], a['result'])
        self.assertEqual(later.numerical_session.experiment_budget()['committed_runs'], 0)
        self.assertEqual(len(self.finish(later)['measurements']), 1)

    def test_repeated_transport_source_stages_once_and_reconnects(self):
        task, receipt, solve = self.prepare()
        worker = self.worker('closed-path', task, receipt)
        worker.dispatch('numerical-study.submit', {'experiment_id': 'p0001'})
        self.done(solve)
        worker.dispatch('numerical-study.collect', {'experiment_id': 'p0001'})
        request = {'experiment_id': 'p0001', 'kind': 'transport', 'qs': [1],
                   'path_experiment_ids': ['p0001', 'p0001'], 'reason': 'Closed retained-state path.'}
        direct = worker.dispatch('numerical-study.measure', request)
        launched = worker.dispatch('numerical-study.submit', {'measurement': request})
        self.job_ids.append(launched['job'])
        prepared = self.pool.prepared(launched['job'], load_inputs=False)
        payload = json.loads(prepared['inputs']['measurement.json'].read_bytes())
        self.assertEqual(payload['request']['path_plans'], request['path_experiment_ids'])
        self.assertEqual(list(payload['sources']), ['p0001'])
        self.assertEqual({p.split('/')[1] for p in prepared['inputs'] if p.startswith('frames/')}, {'0'})
        worker.checkpoint()
        worker.close()
        continued = Worker(self.root/'closed-path-continuation', 'numerical-study', numerical_task=task,
                           numerical_execution=receipt, numerical_context=worker.run_root)
        terminal = self.done(launched['job'])
        self.assertEqual(terminal['last_observation']['state'], 'SUCCEEDED', terminal['log_tail'])
        collected = continued.dispatch('numerical-study.collect', {'job': launched['job']})
        a = json.loads(continued.numerical_session.resources[direct['resource']])
        b = json.loads(continued.numerical_session.resources[collected['measurement']['resource']])
        self.assertEqual(a['result'], b['result'])
        self.assertEqual(len(b['result']['sampled_evidence']), 2)
        self.assertEqual(len(self.finish(continued)['measurements']), 2)
        self.worker('reconnected-after-collection', task, receipt)

    def test_invalid_frozen_inputs_do_not_poison_connection(self):
        task, receipt, solve = self.prepare()
        worker = self.worker('bad-source', task, receipt)
        worker.dispatch('numerical-study.submit', {'experiment_id': 'p0001'})
        self.done(solve)
        worker.dispatch('numerical-study.collect', {'experiment_id': 'p0001'})
        original = receipt.read_bytes()
        prepare = numerical.prepare_measurement
        def unmatched(*args):
            preview, inputs = prepare(*args)
            inputs['frames/unbound.json'] = b'{}'
            return preview, inputs
        with patch.object(numerical, 'prepare_measurement', side_effect=unmatched):
            with self.assertRaisesRegex(ValueError, 'differs from this physical task'):
                jobs.submit_measurement(worker.numerical_session,
                    {'plan': 'p0001', 'kind': 'entanglement', 'qs': [1], 'regions': [[0]],
                     'reason': 'Reject an invalid frozen archive before accepting it.'}, {})
        self.assertEqual(receipt.read_bytes(), original)
        reconnected = self.worker('valid-after-rejection', task, receipt)
        self.assertEqual(set(reconnected.numerical_session.jobs), {'p0001'})

    def test_native_tee_job_uses_retained_layout_without_resolving(self):
        from autotqft.realization import mps
        from autotqft.realization.mps_test import document, OPTIONS
        self.source.write_bytes(numerical.encoded(document('spin_half')))
        task, receipt = self.root/'mps-task', self.root/'mps-execution.json'
        numerical.prepare_task(self.source, task, {**POLICY, 'max_cells': 4, 'max_runs': 1})
        jobs.prepare(task, self.pool.root, receipt, threads=2, memory_bytes=512*MIB)
        worker = self.worker('mps-selection', task, receipt)
        selected = worker.dispatch('numerical-study.create_experiment', {'method': 'dmrg', 'mps_options': OPTIONS})
        solved = worker.dispatch('numerical-study.run', {'experiment_id': selected['experiment_id']})
        self.assertEqual(solved['status'], 'computed')
        before = numerical.file_binding(worker.numerical_session.root/solved['arrays']['resource'])
        request = {'experiment_id': selected['experiment_id'], 'kind': 'tee', 'regions': [[1], [2], [3]],
                   'construction': 'kitaev_preskill', 'reason': 'Exact rearrangement of the retained variational state.'}
        with patch.object(mps, 'load_result', side_effect=AssertionError('No preflight state loading')), \
             patch.object(mps, 'storage_estimate', side_effect=AssertionError('The solve is already complete')):
            estimate = worker.dispatch('numerical-study.estimate_measurement', request)
            entropy = {k: v for k, v in request.items() if k != 'construction'}
            prefix = worker.dispatch('numerical-study.estimate_measurement',
                {**entropy, 'kind': 'entanglement', 'regions': [[0]]})
            suffix = worker.dispatch('numerical-study.estimate_measurement',
                {**entropy, 'kind': 'entanglement', 'regions': [[1, 2, 3]]})
            for field in ('prepared_state_bytes_upper', 'workspace_bytes_upper'):
                self.assertEqual(prefix['resource_estimate'][field], suffix['resource_estimate'][field])
            launched = worker.dispatch('numerical-study.submit', {'measurement': request})
        self.job_ids.append(launched['job'])
        prepared = self.pool.prepared(launched['job'], load_inputs=False)
        self.assertEqual(prepared['specification']['threads'], 2)
        self.assertGreaterEqual(prepared['specification']['memory_bytes'], estimate['resource_estimate']['estimated_peak_bytes'])
        terminal = self.done(launched['job'])
        self.assertEqual(terminal['last_observation']['state'], 'SUCCEEDED', terminal['log_tail'])
        imported = worker.dispatch('numerical-study.collect', {'job': launched['job']})
        direct = worker.dispatch('numerical-study.measure', request)
        a = json.loads(worker.numerical_session.resources[imported['measurement']['resource']])
        b = json.loads(worker.numerical_session.resources[direct['resource']])
        self.assertEqual(a['result'], b['result'])
        union = next(row for row in a['result']['region_measurements'] if row['factor_indices'] == [1, 2, 3])
        self.assertEqual(union['rearrangement']['schmidt_factor_indices'], [0])
        self.assertEqual(union['rearrangement']['adjacent_swaps'], 0)
        self.assertGreaterEqual(estimate['resource_estimate']['estimated_peak_bytes'], a['result']['resource_estimate']['estimated_peak_bytes'])
        events = worker.dispatch('numerical-study.progress', {'job': launched['job']})['events']
        self.assertIn('mps_region_return', [event['phase'] for event in events])
        self.assertEqual(numerical.file_binding(worker.numerical_session.root/solved['arrays']['resource']), before)
        expected = self.finish(worker)
        self.assertEqual(len(expected['runs']), 1)
        self.assert_results_archive(worker, expected)

    def test_native_variance_job_reconnects_and_uses_original_history(self):
        from autotqft.realization import mps
        from autotqft.realization.mps_test import document, OPTIONS
        self.source.write_bytes(numerical.encoded(document('spin_half', complex_action=True)))
        task, receipt = self.root/'variance-task', self.root/'variance-execution.json'
        numerical.prepare_task(self.source, task, {**POLICY, 'max_cells': 4, 'max_runs': 1})
        jobs.prepare(task, self.pool.root, receipt, threads=2, memory_bytes=512*MIB)
        worker = self.worker('variance-source', task, receipt)
        options = {**OPTIONS, 'trunc_params': {'chi_max': 1, 'svd_min': 1e-14}}
        key = worker.dispatch('numerical-study.create_experiment', {'method': 'dmrg', 'mps_options': options})['experiment_id']
        solved = self.checkpoint_call(worker, 'run', experiment_id=key)
        self.assertEqual(solved['status'], 'computed')
        state_path = worker.numerical_session.root/solved['arrays']['resource']
        before = numerical.file_binding(state_path)
        request = {'experiment_id': key, 'kind': 'energy_variance',
                   'reason': 'Measure the original finite variational state in a detached job.'}
        with patch.object(mps, 'load_result', side_effect=AssertionError('No planning state load')), \
             patch.object(mps, 'energy_variance', side_effect=AssertionError('No planning contraction')):
            estimate = worker.dispatch('numerical-study.estimate_measurement', request)
            launched = self.checkpoint_call(worker, 'submit', measurement=request)
        self.job_ids.append(launched['job'])
        source_root = worker.run_root
        worker.close()
        del worker
        terminal = self.done(launched['job'])
        self.assertEqual(terminal['last_observation']['state'], 'SUCCEEDED', terminal['log_tail'])
        continued = Worker(self.root/'variance-reader', 'numerical-study', numerical_task=task,
                           numerical_execution=receipt, numerical_context=source_root)
        imported = self.checkpoint_call(continued, 'collect', job=launched['job'])
        measured = self.measured(continued, imported['measurement'])
        direct = self.measured(continued, self.checkpoint_call(continued, 'measure', **request))
        self.assertEqual(measured['source_trials'], direct['source_trials'])
        self.assertEqual(measured['result']['status'], direct['result']['status'])
        self.assertAlmostEqual(measured['result']['variance'], direct['result']['variance'], places=12)
        self.assertGreater(measured['result']['variance'], 1e-8)
        self.assertGreaterEqual(estimate['resource_estimate']['estimated_peak_bytes'],
                                measured['result']['resource_estimate']['estimated_peak_bytes'])
        events = continued.dispatch('numerical-study.progress', {'job': launched['job']})['events']
        self.assertIn('mps_variance_second_moment_return', [event['phase'] for event in events])
        self.finish(continued)
        history_task, history_receipt = self.root/'variance-history-task', self.root/'variance-history-execution.json'
        from autotqft.realization.study_handoff import study_history
        old = reopen_numerical(continued.run_root, continued.numerical_session.document)
        numerical.prepare_task(self.source, history_task, {**POLICY, 'max_cells': 4, 'max_runs': 0},
            history=study_history(old, continued.numerical_session.document), history_run=continued.run_root)
        jobs.prepare(history_task, self.pool.root, history_receipt, threads=2, memory_bytes=512*MIB)
        historical = self.worker('variance-history-reader', history_task, history_receipt)
        with patch.object(mps, 'solve', side_effect=AssertionError('No solve for retained measurement')):
            launched = self.launch_measurement(historical, {**request, 'experiment_id': 'history/s0001/'+key})
            imported = self.checkpoint_call(historical, 'collect', job=launched['job'])
        value = self.measured(historical, imported['measurement'])
        self.assertAlmostEqual(value['result']['variance'], measured['result']['variance'], places=12)
        self.assertEqual(value['source_trials'][0]['plan'], 'history/s0001/'+key)
        self.assertEqual(len(self.finish(historical)['runs']), 0)
        self.assertEqual(numerical.file_binding(state_path), before)

    def test_shallow_mes_refinement_survives_actual_execution_and_reopening(self):
        import itertools
        import numpy as np
        from autotqft.realization.ed_qualification import _document
        from autotqft.realization import observables as obs

        theta = .0005
        local = np.array([np.cos(theta), np.sin(theta)], np.float64)
        products = np.column_stack((np.eye(4)[:, 0], np.kron(local, local)))
        span = np.linalg.qr(products)[0]
        hamiltonian = np.eye(4)-span @ span.T
        paulis = {'I': np.eye(2), 'X': np.array([[0, 1], [1, 0]]),
                  'Y': np.array([[0, -1j], [1j, 0]]), 'Z': np.diag([1., -1.])}
        terms = []
        for axes in itertools.product(paulis, repeat=2):
            coefficient = float(np.trace(np.kron(paulis[axes[0]], paulis[axes[1]]) @ hamiltonian).real/4)
            if coefficient != 0 and axes != ('I', 'I'):
                a, b = coefficient.as_integer_ratio()
                terms.append((a, b, [(i, axis) for i, axis in enumerate(axes) if axis != 'I']))
        self.source.write_bytes(numerical.encoded(_document(2, terms)))
        task, receipt = self.root/'shallow-task', self.root/'shallow-execution.json'
        numerical.prepare_task(self.source, task, POLICY)
        jobs.prepare(task, self.pool.root, receipt, threads=2, memory_bytes=512*MIB)
        worker = self.worker('shallow-selection', task, receipt)
        chosen = self.checkpoint_call(worker, 'create_experiment')
        key = chosen['experiment_id']
        solved = self.checkpoint_call(worker, 'run', experiment_id=key)
        self.assertEqual(solved['status'], 'computed')
        request = {'experiment_id': key, 'kind': 'mes', 'qs': [2], 'regions': [[0]],
                   'mes_options': {'starts': 12, 'seed': 9315, 'max_iterations': 600},
                   'reason': 'Finite shallow-minimum control, without a topological interpretation.'}
        direct = self.checkpoint_call(worker, 'measure', **request)
        launched = self.launch_measurement(worker, request)
        imported = self.checkpoint_call(worker, 'collect', job=launched['job'])
        actual = self.measured(worker, imported['measurement'])['result']
        expected = json.loads(worker.numerical_session.resources[direct['resource']])['result']
        for value in (actual, expected):
            value.pop('elapsed_seconds', None)
        self.assertEqual(actual, expected)
        self.assertTrue(any(a.get('refinement', {}).get('selected') == 'refined' for a in actual['attempts']))
        with np.load(worker.numerical_session.root/solved['arrays']['resource']) as data:
            rays = data['states'][:, :2] @ obs.matrix_from_record(actual['bases'][0]['coefficients'])
        for ray in rays.T:
            self.assertLess(min(np.linalg.norm(ray-p*np.vdot(p, ray)) for p in products.T), 2e-8)
        events, offset = [], 0
        while True:
            page = worker.dispatch('numerical-study.progress', {'job': launched['job'], 'offset': offset})
            events.extend(page['events'])
            if page['at_eof']:
                break
            self.assertGreater(page['next_offset'], offset)
            offset = page['next_offset']
        self.assertTrue(any(e['phase'] == 'mes_refinement_return' for e in events))
        self.assert_reopen(worker)
        self.finish(worker)

    def test_native_candidate_mes_and_saved_basis_action_jobs(self):
        from autotqft.realization.mps_test import document, OPTIONS, add
        doc = document('spin_half', shape=[2, 2])
        doc['terms'], doc['domains'] = [], {}
        for i in range(4):
            add(doc, -1, [('z', i), ('z', (i+1) % 4)])
        self.source.write_bytes(numerical.encoded(doc))
        task, receipt = self.root/'candidate-task', self.root/'candidate-execution.json'
        numerical.prepare_task(self.source, task, {**POLICY, 'max_cells': 4})
        jobs.prepare(task, self.pool.root, receipt, threads=2, memory_bytes=512*MIB)
        worker = self.worker('candidate-selection', task, receipt)
        candidates = []
        for seed in (0, 2):
            experiment_id = worker.dispatch('numerical-study.create_experiment', {'method': 'dmrg', 'mps_options': OPTIONS, 'seed': seed})['experiment_id']
            self.assertEqual(worker.dispatch('numerical-study.run', {'experiment_id': experiment_id})['status'], 'computed')
            candidates.append(experiment_id)
        request = {'kind': 'mes', 'candidate_experiment_ids': candidates, 'regions': [[1, 3]],
                   'boundary_cycle': [1, 0], 'mes_options': {'starts': 8, 'seed': 3},
                   'reason': 'Finite candidate MES and original saved metric; no intrinsic-order inference.'}
        direct = worker.dispatch('numerical-study.measure', request)

        def measured(params):
            launched = worker.dispatch('numerical-study.submit', {'measurement': params})
            self.job_ids.append(launched['job'])
            terminal = self.done(launched['job'])
            self.assertEqual(terminal['last_observation']['state'], 'SUCCEEDED', terminal['log_tail'])
            imported = worker.dispatch('numerical-study.collect', {'job': launched['job']})
            self.assertEqual(imported['status'], 'computed')
            return imported['measurement']

        mes = measured(request)
        a = json.loads(worker.numerical_session.resources[direct['resource']])['result']
        b = json.loads(worker.numerical_session.resources[mes['resource']])['result']
        # Per-search timing belongs to observed cost, not numerical equality.
        for value in (a, b):
            value.pop('elapsed_seconds', None)
        self.assertEqual(a, b)
        action = {'kind': 'mapping_class', 'mes_bases': [{'measurement': mes['resource'], 'basis_index': 0, 'column_order': [0, 1]}],
                  'action': [{'factor_permutation': [0, 1, 2, 3]}], 'mapping_class': 'identity',
                  'cycle_action': [[1, 0], [0, 1]], 'framing': 'Identity without phase', 'reason': 'Reuse saved physical candidate coordinates.'}
        moved = measured(action)
        original = worker.dispatch('numerical-study.measure', action)
        self.assertEqual(json.loads(worker.numerical_session.resources[moved['resource']])['result'],
                         json.loads(worker.numerical_session.resources[original['resource']])['result'])
        expected = self.finish(worker)
        self.assertEqual(len(expected['runs']), 2)
        self.assert_results_archive(worker, expected)

    def test_native_compressed_action_job_retains_scope_and_reconnects(self):
        import importlib.util
        if importlib.util.find_spec('tenpy') is None:
            self.skipTest('optional requirements-mps.txt')
        from autotqft.realization.mps_test import document, OPTIONS
        self.source.write_bytes(numerical.encoded(document('spin_half', complex_action=True, n=6, shape=[3, 2])))
        task, receipt = self.root/'compressed-task', self.root/'compressed-execution.json'
        numerical.prepare_task(self.source, task, {**POLICY, 'max_dimension': 64, 'max_cells': 6, 'max_runs': 1})
        jobs.prepare(task, self.pool.root, receipt, threads=2, memory_bytes=512*MIB)
        worker = self.worker('compressed', task, receipt)
        key = worker.dispatch('numerical-study.create_experiment', {'method': 'dmrg', 'mps_options': OPTIONS})['experiment_id']
        self.assertEqual(worker.dispatch('numerical-study.run', {'experiment_id': key})['status'], 'computed')
        request = {'kind': 'mapping_class', 'experiment_id': key, 'permutation_max_bond': 1,
            'action': [{'factor_permutation': [4, 2, 0, 5, 3, 1]}], 'mapping_class': 'physical control',
            'cycle_action': [[1, 0], [0, 1]], 'framing': 'No modular identification',
            'reason': 'Keep approximate image diagnostics through actual execution and collection.'}
        direct = worker.dispatch('numerical-study.measure', request)
        submitted = self.launch_measurement(worker, request)
        resumed = self.branch('compressed-resumed', task, receipt, worker)
        collected = self.checkpoint_call(resumed, 'collect', job=submitted['job'])
        actual = self.measured(resumed, collected['measurement'])
        self.assertEqual(actual['result'], self.measured(worker, direct)['result'])
        self.assertEqual(actual['result']['status'], 'approximate_physical_projection')
        self.assertGreater(actual['result']['action_approximation']['discarded_weight_sums'][0], 0)
        self.assertEqual(actual['request']['permutation_max_bond'], 1)
        self.assertEqual(len(self.finish(resumed)['runs']), 1)

    def test_sector_union_measurement_preserves_columns_and_cancelled_nonresult(self):
        task, receipt = self.root/'union-task', self.root/'union-execution.json'
        numerical.prepare_task(self.source, task, POLICY)
        jobs.prepare(task, self.pool.root, receipt, threads=2, memory_bytes=512*MIB)
        worker = self.worker('union-selection', task, receipt)
        experiment_ids = []
        for momentum in (0, 1):
            request = {'shape': [2, 1], 'sector': {'charges': [{'kind': 'sum', 'local_values': [[0, 1]]*4}],
                'label': [1], 'translation': {'axes': [0], 'momenta': [momentum]}}}
            experiment_id = worker.dispatch('numerical-study.create_experiment', request)['experiment_id']
            self.assertEqual(worker.dispatch('numerical-study.run', {'experiment_id': experiment_id})['status'], 'computed')
            experiment_ids.append(experiment_id)
        union = worker.dispatch('numerical-study.compare_sectors', {'experiment_ids': experiment_ids, 'charge_label': [1], 'qs': [4],
            'reason': 'Retain the complete joint-sector union.'})
        request = {'sector_analysis': union['resource'], 'kind': 'entanglement', 'qs': [4], 'regions': [[0]],
                   'reason': 'State identity belongs to original union columns.'}
        direct = worker.dispatch('numerical-study.measure', request)
        launched = worker.dispatch('numerical-study.submit', {'measurement': request})
        self.job_ids.append(launched['job'])
        terminal = self.done(launched['job'])
        self.assertEqual(terminal['last_observation']['state'], 'SUCCEEDED', terminal['log_tail'])
        imported = worker.dispatch('numerical-study.collect', {'job': launched['job']})
        a = json.loads(worker.numerical_session.resources[direct['resource']])
        b = json.loads(worker.numerical_session.resources[imported['measurement']['resource']])
        self.assertEqual(b['status'], 'computed', terminal['log_tail'])
        for name in ('request', 'result', 'source_sectors', 'sector_levels'):
            self.assertEqual(a[name], b[name])
        self.assertNotIn('source_run', b)
        with patch.object(execution.LocalExecution, 'submit', return_value=None):
            pending = worker.dispatch('numerical-study.submit', {'measurement': {**request, 'regions': [[1]]}})
        self.job_ids.append(pending['job'])
        worker.dispatch('numerical-study.control', {'job': pending['job'], 'action': 'stop',
            'observed_at': pending['last_observation']['observed_at']})
        worker.dispatch('numerical-study.submit', {'job': pending['job']})
        self.done(pending['job'])
        cancelled = worker.dispatch('numerical-study.collect', {'job': pending['job']})
        self.assertEqual(cancelled['status'], 'unavailable')
        self.assertNotIn('measurement', cancelled)
        study = self.finish(worker)
        self.assertEqual(len(study['measurements']), 2)
        self.assertEqual(len(study['runs']), 2)

    def test_reconnect_collect_and_analyze_preserve_the_original_computation(self):
        task, receipt, job = self.prepare()
        initial = self.worker("initial", task, receipt)
        self.assertIsNone(initial.dispatch("numerical-study.guide", {})["next"])
        initial.dispatch("numerical-study.submit", {"experiment_id": "p0001"})
        initial.checkpoint()
        self.done(job)
        progress = initial.dispatch('numerical-study.progress', {'stage':0, 'offset':0})
        dense = [e for e in progress['events'] if e.get('kernel') == 'numpy_eigh'
                 and e['phase'] == 'eigensolve_return']
        self.assertEqual(len(dense), 1)
        self.assertTrue(all(e['dtype'] in {'float64', 'complex128'} for e in dense))
        self.assertTrue(all(e['coverage'] == 'complete_unreduced_finite_product_space' for e in dense))
        original = self.pool.collect(job)
        source_run = original["output_root"] / "study"
        raw_ledger = (source_run / "worker/ledger.json").read_bytes()
        computation = reopen_numerical(source_run, initial.numerical_session.document, stage="computation")
        self.assertIsNone(computation["analysis"])
        with self.assertRaises(ValueError):
            reopen_numerical(source_run, initial.numerical_session.document)
        worker = self.worker("reconnected", task, receipt)
        worker.dispatch("numerical-study.collect", {"experiment_id": "p0001"})
        first_collect = deepcopy(worker.numerical_session.ledger)
        worker.dispatch("numerical-study.collect", {"experiment_id": "p0001"})
        self.assertEqual(worker.numerical_session.ledger, first_collect)
        view = self.finish(worker)
        self.assertEqual(view["runs"], computation["runs"])
        self.assertEqual(len(view["attempts"]), 1)
        self.assertEqual((source_run / "worker/ledger.json").read_bytes(), raw_ledger)
        self.assertEqual(self.pool.collect(job)["result"], original["result"])
        self.assertNotIn("RESTRICTED_TARGET_CANARY", b"".join(view["files"].values()).decode())
        numerical.prepare_task(self.source, self.root/'remeasure-input', POLICY,
            history=blind_history(view, worker.numerical_session.document), history_run=worker.run_root)
        followup = Worker(self.root/'remeasure', 'numerical-study', numerical_task=self.root/'remeasure-input')
        with patch.object(execution.LocalExecution, 'submit', side_effect=AssertionError('No job during remeasurement')), \
             patch.object(numerical.dense_reference, 'solve', side_effect=AssertionError('No ED during remeasurement')):
            measured = followup.dispatch('numerical-study.measure', {'experiment_id': 'history/s0001/p0001',
                'kind': 'entanglement', 'qs': [1, 2], 'regions': [[0]], 'memory_bytes': 256*MIB,
                'reason': 'New blind observation on the original collected C states.'})
            self.assertEqual(measured['status'], 'computed')
            self.assertEqual(self.finish(followup)['attempts'], [])
            self.assertEqual(self.pool.collect(job)['result'], original['result'])
        self.assertEqual((source_run/'worker/ledger.json').read_bytes(), raw_ledger)
        with self.assertRaises(WorkerRefused):
            worker.dispatch("numerical-study.read", {"resource": "inputs/category.json"})
        with self.assertRaises(WorkerRefused):
            worker.dispatch("numerical-study.read", {"resource": "computation/worker/ledger.json"})

    def test_general_research_survives_detached_computation_and_reconnection(self):
        from autotqft.realization.study_handoff import blind_history as restricted_history, study_history
        research = {'question': 'Assess the physical low-energy spectrum.',
                    'target_answers': 'not_supplied',
                    'resources': {'method.json': {'kind': 'reference', 'text': 'Compare finite spectra and their accuracy.'}}}
        task, receipt, job = self.prepare('informed', research=research)
        expected = (task/'research.json').read_bytes()
        submitted = self.worker('informed-submission', task, receipt)
        submitted.dispatch('numerical-study.submit', {'experiment_id': 'p0001'}); submitted.checkpoint()
        self.done(job)
        collected = self.pool.collect(job)
        producer = collected['output_root']/'study'
        computation = reopen_numerical(producer, submitted.numerical_session.document, stage='computation')
        self.assertNotIn('inputs/research.json', computation['files'])
        self.assertEqual(set(computation['input_bindings']), {'model.json', 'policy.json'})
        reopened = self.worker('informed-reconnected', task, receipt)
        reopened.dispatch('numerical-study.collect', {'experiment_id': 'p0001'})
        result = self.finish(reopened)
        self.assertEqual(result['files']['inputs/research.json'], expected)
        self.assertEqual(result['runs'], computation['runs'])
        context = reopened.dispatch('numerical-study.describe', {})['research']
        self.assertEqual(context['current'], {'resource': 'inputs/research.json', **numerical.binding(expected), 'target_answers': 'not_supplied'})
        history = study_history(result, reopened.numerical_session.document)
        numerical.validate_history(history, reopened.numerical_session.document)
        self.assertEqual(restricted_history(result, reopened.numerical_session.document), history)

    def test_default_preview_uses_available_parallel_budget_without_reserving(self):
        task = self.root / 'automatic-task'
        numerical.prepare_task(self.source, task, POLICY)
        original = numerical.task_inputs(task)
        with patch.object(execution, 'host_headroom', return_value={
                'threads': 8, 'available_memory_bytes': 1024*MIB, 'observed_at': 1.0}):
            report = jobs.preview(task, self.pool.root, memory_bytes=512*MIB, wall_seconds=20)
        self.assertIsNone(report['allocation']['threads'])
        self.assertEqual(report['resources']['available']['threads'], 2)
        self.assertEqual(list((self.pool.root/'jobs').iterdir()), [])
        self.assertEqual(numerical.task_inputs(task), original)

    def test_resource_preview_prepares_a_fresh_policy_and_preserves_requests(self):
        task = self.root / "requested-task"
        numerical.prepare_task(self.source, task, POLICY)
        original = numerical.task_inputs(task)
        host = {"threads": 1, "usable_logical_threads": 4, "available_memory_bytes": 1024 * MIB, "observed_at": 1.0}
        with patch.object(execution, "host_headroom", return_value=host):
            report = jobs.preview(task, self.pool.root, threads=2, memory_bytes=512 * MIB, wall_seconds=20)
        self.assertEqual(report["allocation"], {"threads": 2, "memory_bytes": 512 * MIB, "wall_seconds": 20})
        self.assertEqual(report["policy"], POLICY)
        self.assertEqual(numerical.task_inputs(task), original)
        self.assertEqual(list((self.pool.root / "jobs").iterdir()), [])
        planned = self.root / "planned-task"
        numerical.prepare_task(self.source, planned, report["policy"])
        receipt = self.root / "planned-receipt.json"
        with patch.object(numerical, 'method_request', side_effect=AssertionError('Connection must not select an experiment')):
            request = jobs.prepare(planned, self.pool.root, receipt, **report["allocation"])
        self.assertEqual(request["status"], "research_execution_connected")
        worker = self.worker("planned-run", planned, receipt)
        worker.dispatch("numerical-study.create_experiment", {"reason": "Use the granted research allocation."})
        request = worker.dispatch("numerical-study.submit", {"experiment_id": "p0001"})
        self.job_ids.append(request["job"])
        self.done(request["job"])
        worker.dispatch("numerical-study.collect", {"experiment_id": "p0001"})
        result = self.finish(worker)
        self.assertEqual(len(result["attempts"]), 1)
        self.assertNotIn("memory_bytes", worker.numerical_session.policy)
        self.assertNotIn("RESTRICTED_TARGET_CANARY", json.dumps(report))
        revised = self.root / 'different-capacity.json'
        jobs.prepare(planned, self.pool.root, revised, threads=1, memory_bytes=128*MIB, wall_seconds=20)
        self.assertEqual(json.loads(revised.read_bytes())['allocation']['memory_bytes'], 128*MIB)

    def test_full_host_memory_preserves_planning_but_does_not_admit(self):
        task = self.root / "requested-task"
        numerical.prepare_task(self.source, task, POLICY)
        with patch.object(execution, "host_headroom", return_value={
                "threads": 2, "available_memory_bytes": 0, "observed_at": 1.0}):
            report = jobs.preview(task, self.pool.root, threads=1, memory_bytes=512 * MIB, wall_seconds=20)
        self.assertEqual(report["status"], "planned")
        self.assertNotIn('admission', report)
        self.assertEqual(report['resources']['available']['memory_bytes'], 0)
        self.assertEqual(report["policy"], POLICY)
        self.assertEqual(list((self.pool.root/'jobs').iterdir()), [])
        with patch.object(execution, "host_headroom", side_effect=OSError("no observation")), self.assertRaises(OSError):
            jobs.preview(task, self.pool.root, threads=1, memory_bytes=512 * MIB, wall_seconds=20)

    def test_resource_observation_failure_preserves_jobs_and_collection(self):
        task, receipt, job = self.prepare()
        worker = self.worker('resource-observation', task, receipt)
        self.addCleanup(worker.close)
        original = self.pool.prepared(job)['request']
        failures = (OSError('Host observation unavailable'), ValueError('Invalid host sample'),
                    subprocess.TimeoutExpired('host-observation', 1))
        for failure in failures:
            with self.subTest(failure=type(failure).__name__), \
                    patch.object(execution, 'host_headroom', side_effect=failure):
                waiting = self.checkpoint_call(worker, 'submit', experiment_id='p0001')
                self.assertEqual(waiting['job'], job)
                self.assertEqual(waiting['last_observation']['reason'], 'host_observation_unavailable')
                view = self.checkpoint_call(worker, 'inspect')
                self.assertEqual(view['jobs']['p0001']['last_observation']['state'], 'PREPARED')
                self.assertEqual(view['resources']['reason'], 'execution_resources_unavailable')
                self.assertNotIn('available', view['resources'])
                self.assertFalse((self.pool.root/'jobs'/job/'reservation.json').exists())
        self.checkpoint_call(worker, 'submit', experiment_id='p0001')
        self.assertEqual(self.done(job)['last_observation']['state'], 'SUCCEEDED')
        with patch.object(execution, 'host_headroom', side_effect=failures[0]):
            view = self.checkpoint_call(worker, 'inspect')
            self.assertEqual(view['jobs']['p0001']['last_observation']['state'], 'SUCCEEDED')
            self.assertEqual(view['resources']['status'], 'unavailable')
            collected = self.checkpoint_call(worker, 'collect', experiment_id='p0001')
            self.assertEqual(collected['status'], 'computed')
            view = self.checkpoint_call(worker, 'inspect')
            self.assertTrue(view['jobs']['p0001']['computation_collected'])
            self.assertEqual(view['resources']['status'], 'unavailable')
        self.assertEqual(self.pool.prepared(job)['request'], original)
        self.assertEqual(len(self.finish(worker)['runs']), 1)

    def test_initial_submission_observation_failure_preserves_solves_and_measurements(self):
        from autotqft.realization.study_handoff import export_numerical
        for measurement in (False, True):
            for threads in (None, 1):
                with self.subTest(measurement=measurement, threads=threads):
                    name = f'initial-{measurement}-{threads}'
                    task, receipt = self.root/(name+'-task'), self.root/(name+'-connection.json')
                    numerical.prepare_task(self.source, task, POLICY)
                    original_inputs = numerical.task_inputs(task)
                    preview = jobs.preview(task, self.pool.root, threads=threads)
                    jobs.prepare(task, self.pool.root, receipt, **preview['allocation'])
                    worker = self.worker(name+'-run', task, receipt)
                    self.addCleanup(worker.close)
                    key = self.checkpoint_call(worker, 'create_experiment',
                        reason='Check initial submission independently of resource observation.')['experiment_id']
                    params = {'experiment_id': key}
                    if measurement:
                        self.assertEqual(self.checkpoint_call(worker, 'run', experiment_id=key)['status'], 'computed')
                        params = {'measurement': {'experiment_id': key, 'kind': 'entanglement',
                            'regions': [[0]], 'qs': [1], 'reason': 'Measure original retained states.'}}
                    failures = (OSError('Unavailable observer'), ValueError('Invalid host sample'),
                                subprocess.TimeoutExpired('observer', 1))
                    original = None
                    for failure in failures:
                        with patch.object(execution, 'host_headroom', side_effect=failure):
                            waiting = self.checkpoint_call(worker, 'submit', **params)
                            job = waiting['job']
                            self.assertEqual(waiting['last_observation']['reason'], 'host_observation_unavailable')
                            self.assertFalse(waiting['reservation_held'])
                            self.assertEqual(waiting['allocation']['threads'], threads)
                            self.assertEqual(len(json.loads(receipt.read_bytes())['jobs']), 1)
                            self.assertEqual(len(self.checkpoint_call(worker, 'inspect')['jobs']), 1)
                            current = self.pool.prepared(job)['request']
                            if original is None:
                                original = current
                                self.job_ids.append(job)
                            self.assertEqual(current, original)
                    worker = self.branch(name+'-continued', task, receipt, worker)
                    self.addCleanup(worker.close)
                    with patch.object(execution, 'host_headroom', return_value={
                            'threads': 2, 'available_memory_bytes': 1024*MIB, 'observed_at': time.time()}):
                        launched = self.checkpoint_call(worker, 'submit', **params)
                    self.assertEqual(launched['allocation']['threads'], threads or 2)
                    self.assertEqual(self.done(job)['last_observation']['state'], 'SUCCEEDED')
                    selector = {'job': job} if measurement else {'experiment_id': key}
                    self.assertEqual(self.checkpoint_call(worker, 'collect', **selector)['status'], 'computed')
                    study = self.finish(worker)
                    self.assertEqual(len(study['runs']), 1)
                    self.assertEqual(len(study.get('measurements', [])), int(measurement))
                    archive = self.root/(name+'-independent')
                    export_numerical(worker.run_root, archive, worker.numerical_session.document)
                    recorded = json.loads((archive/'numerical/executions'/next(iter(study['jobs']))/
                                           'execution-result.json').read_bytes())
                    self.assertEqual(recorded['allocation'], {k: launched['allocation'][k]
                                                              for k in ('threads', 'memory_bytes')})
                    self.assertEqual(reopen_numerical(archive, worker.numerical_session.document), study)
                    self.assertEqual(self.pool.prepared(job)['request'], original)
                    self.assertEqual(numerical.task_inputs(task), original_inputs)

    def test_resource_nonresult_does_not_hide_missing_or_invalid_job_evidence(self):
        task, receipt, job = self.prepare()
        worker = self.worker('invalid-job-observation', task, receipt)
        self.addCleanup(worker.close)
        state = self.pool.root/'jobs'/job/'state.json'
        original = state.read_bytes()
        for changed in (None, b'{'):
            with self.subTest(state=changed), patch.object(execution.LocalExecution, 'resources') as resources:
                if changed is None:
                    state.unlink()
                else:
                    state.write_bytes(changed)
                try:
                    with self.assertRaises(WorkerRefused):
                        self.checkpoint_call(worker, 'inspect')
                    resources.assert_not_called()
                finally:
                    state.write_bytes(original)
        self.assertEqual(self.checkpoint_call(worker, 'inspect')['jobs']['p0001']['last_observation']['state'], 'PREPARED')

    def test_preview_preserves_omitted_ceilings_across_pool_growth(self):
        # Only the capacity observation/reservation is large. The actual worker
        # diagonalizes the same four-state control; no large array is allocated.
        gb = 10**9
        host = {'threads': 4, 'usable_logical_threads': 4,
                'available_memory_bytes': 96*gb, 'observed_at': 1.0}
        for ceiling in (None, 32*gb):
            with self.subTest(ceiling=ceiling), patch.object(execution, 'host_headroom', return_value=host):
                name = 'omitted' if ceiling is None else 'explicit'
                settings = self.pool.config
                settings.update(threads=2, memory_bytes=32*gb)
                execution._write(self.pool.root/'pool.json', settings, replace=True)
                task, receipt = self.root/(name+'-task'), self.root/(name+'-receipt.json')
                policy = {**POLICY, 'memory_bytes': 256*MIB}
                numerical.prepare_task(self.source, task, policy)
                preview = jobs.preview(task, self.pool.root, memory_bytes=ceiling)
                self.assertEqual(preview['policy'], policy)
                jobs.prepare(task, self.pool.root, receipt, **preview['allocation'])
                worker = self.worker(name+'-run', task, receipt)
                self.addCleanup(worker.close)
                selected = worker.dispatch('numerical-study.create_experiment', {
                    'reason': 'Capacity changes must preserve this small scientific request.'})
                params = {'experiment_id': selected['experiment_id']}
                submitted = worker.dispatch('numerical-study.submit', {**params, 'threads': 2, 'memory_bytes': 40*gb})
                job = submitted['job']
                self.job_ids.append(job)
                self.assertEqual(submitted['last_observation']['reason'], 'memory_requirements_need_review')
                original = (self.pool.root/'jobs'/job/'request.json').read_bytes()
                settings.update(threads=4, memory_bytes=64*gb)
                execution._write(self.pool.root/'pool.json', settings, replace=True)
                resumed = worker.dispatch('numerical-study.submit', params)
                self.assertEqual(resumed['job'], job)
                if ceiling is None:
                    self.assertNotEqual(resumed['last_observation']['state'], 'PREPARED')
                    self.assertEqual(self.done(job)['last_observation']['state'], 'SUCCEEDED')
                    worker.dispatch('numerical-study.collect', params)
                    self.assertEqual(len(self.finish(worker)['runs']), 1)
                else:
                    self.assertEqual(resumed['last_observation']['reason'], 'memory_requirements_need_review')
                    self.assertFalse((self.pool.root/'jobs'/job/'dispatch.json').exists())
                self.assertEqual((self.pool.root/'jobs'/job/'request.json').read_bytes(), original)
                allocation = json.loads(receipt.read_bytes())['allocation']
                self.assertEqual(allocation['memory_bytes'], ceiling)
                self.assertIsNone(allocation['threads'])

    def test_cli_preserves_optional_connection_limits(self):
        from contextlib import redirect_stdout
        import io
        import sys
        task = self.root / 'cli-task'
        numerical.prepare_task(self.source, task, POLICY)
        original = numerical.task_inputs(task)
        base = ['numerical-jobs', '--task', str(task), '--pool', str(self.pool.root)]
        host = {'threads': 2, 'available_memory_bytes': 1024*MIB, 'observed_at': 1.0}
        for ordinal, (threads, memory) in enumerate(((None, None), (1, None), (None, 256*MIB), (1, 256*MIB))):
            with self.subTest(threads=threads, memory=memory):
                flags = ([] if threads is None else ['--threads', str(threads)])
                flags += ([] if memory is None else ['--memory-bytes', str(memory)])
                output = io.StringIO()
                with patch.object(sys, 'argv', base+flags+['--preview']), redirect_stdout(output), \
                        patch.object(execution, 'host_headroom', return_value=host):
                    jobs.main()
                preview = json.loads(output.getvalue())
                self.assertEqual(preview['policy'], POLICY)
                self.assertEqual(preview['allocation'], {'threads': threads, 'memory_bytes': memory, 'wall_seconds': None})
                receipt = self.root / ('cli-receipt-%d.json' % ordinal)
                with patch.object(sys, 'argv', base+flags+['--output', str(receipt)]), redirect_stdout(io.StringIO()):
                    jobs.main()
                connected = json.loads(receipt.read_bytes())
                self.assertEqual(connected['allocation']['threads'], threads)
                self.assertEqual(connected['allocation']['memory_bytes'], memory)
                self.assertEqual(connected['input_bindings'], preview['input_bindings'])
                self.assertEqual(connected['jobs'], {})
        self.assertEqual(numerical.task_inputs(task), original)
        self.assertEqual(list((self.pool.root / 'jobs').iterdir()), [])

    def test_preview_cannot_silently_reduce_an_explicit_allocation(self):
        task = self.root / 'requested-task'
        numerical.prepare_task(self.source, task, POLICY)
        original = numerical.task_inputs(task)
        for host in ({'threads': 1, 'available_memory_bytes': 1024*MIB, 'observed_at': 1.},
                     {'threads': 4, 'available_memory_bytes': 256*MIB, 'observed_at': 1.}):
            with self.subTest(host=host), patch.object(execution, 'host_headroom', return_value=host):
                report = jobs.preview(task, self.pool.root, threads=2, memory_bytes=512*MIB)
                self.assertEqual(report['allocation'], {'threads': 2, 'memory_bytes': 512*MIB, 'wall_seconds': None})
                self.assertEqual(report['status'], 'planned')
                self.assertNotIn('admission', report)
                self.assertEqual(report['resources']['host_observation'], host)
                self.assertIsNotNone(report['policy'])
                self.assertNotIn("policy", report["requested_limits"])
        self.assertEqual(numerical.task_inputs(task), original)

    def test_preview_keeps_ceiling_separate_from_actual_job_requirements(self):
        host = {'threads': 2, 'usable_logical_threads': 2,
                'available_memory_bytes': 384*MIB, 'observed_at': 1.}
        for ordinal, ceiling in enumerate((None, 512*MIB)):
            with self.subTest(ceiling=ceiling):
                task, receipt = self.root/('preview-task-%d' % ordinal), self.root/('preview-receipt-%d.json' % ordinal)
                numerical.prepare_task(self.source, task, POLICY)
                original = numerical.task_inputs(task)
                with patch.object(execution, 'host_headroom', return_value=host):
                    preview = jobs.preview(task, self.pool.root, threads=1, memory_bytes=ceiling)
                    self.assertNotIn('admission', preview)
                    self.assertEqual(preview['allocation']['memory_bytes'], ceiling)
                    required = preview['supplied_instance_preflight']['execution_resource_estimate']['estimated_peak_bytes']
                    self.assertLess(required, preview['resources']['available']['memory_bytes'])
                    self.assertLess(preview['resources']['available']['memory_bytes'],
                                    preview['resources']['pool_capacity']['memory_bytes'])
                    jobs.prepare(task, self.pool.root, receipt, **preview['allocation'])
                    worker = self.worker('preview-run-%d' % ordinal, task, receipt)
                    self.addCleanup(worker.close)
                    selected = worker.dispatch('numerical-study.create_experiment', {
                        'reason': 'A connection ceiling does not request that much memory.'})
                    submitted = worker.dispatch('numerical-study.submit', {'experiment_id': selected['experiment_id']})
                    self.job_ids.append(submitted['job'])
                self.assertEqual(submitted['allocation']['memory_bytes'], required)
                self.assertEqual(submitted['memory_capacity_bytes'], ceiling)
                self.assertEqual(self.done(submitted['job'])['last_observation']['state'], 'SUCCEEDED')
                result = worker.dispatch('numerical-study.collect', {'experiment_id': selected['experiment_id']})
                self.assertEqual(result['status'], 'computed')
                self.assertEqual(len(self.finish(worker)['runs']), 1)
                self.assertEqual(numerical.task_inputs(task), original)

    def test_optional_connection_does_not_make_solver_or_job_requirements_nullable(self):
        from jsonschema import ValidationError
        low = {'dense_pilot_max_dimension': 1, 'initial_count': 2, 'max_count': 4, 'memory_bytes': 512*MIB}
        numerical.validate_policy(POLICY)
        numerical.validate_policy({**POLICY, 'low_energy': low})
        for policy in ({**POLICY, 'memory_bytes': None},
                       {**POLICY, 'low_energy': {**low, 'memory_bytes': None}},
                       {**POLICY, 'low_energy': {k: v for k, v in low.items() if k != 'memory_bytes'}}):
            with self.subTest(policy=policy), self.assertRaises(ValidationError):
                numerical.validate_policy(policy)
        with self.assertRaisesRegex(ValueError, 'Positive thread/memory'):
            self.pool.prepare(source_root=self.root, source_paths=[], inputs={}, stages=[],
                              threads=1, memory_bytes=None)

    def test_blind_role_can_record_a_review_without_changing_the_numerical_task(self):
        task, receipt, job = self.prepare()
        original = numerical.task_inputs(task)
        worker = self.worker('review-run', task, receipt)
        worker.dispatch('numerical-study.submit', {"experiment_id": "p0001"})
        view = worker.dispatch('numerical-study.inspect', {"experiment_id": "p0001"})
        params = {'action': 'review', 'observed_at': view['last_observation']['observed_at'],
                  'review_after_seconds': 60.,
                  'review_notes': 'Inspected startup observation; no failure reported. Keep the finite control running.'}
        answer = worker.dispatch('numerical-study.control', params)
        self.assertEqual(answer['result']['outcome'], 'applied')
        self.assertEqual(worker.dispatch('numerical-study.control', params), answer)
        self.assertEqual(self.done(job)['last_observation']['state'], 'SUCCEEDED')
        worker.dispatch('numerical-study.collect', {"experiment_id": "p0001"})
        self.finish(worker)
        self.assertEqual(numerical.task_inputs(task), original)

    def test_routine_inspection_keeps_current_review_and_reconnects_full_history(self):
        task, receipt, job = self.prepare()
        worker = self.worker('review-history', task, receipt)
        original_request = (self.pool.root/'jobs'/job/'request.json').read_bytes()
        initial = self.checkpoint_call(worker, 'inspect', experiment_id='p0001')
        self.assertEqual(initial['controls'], [])
        self.assertEqual(initial['earlier_reviews_omitted'], 0)
        controls = []
        for interval in (60, 120, 180):
            args = {'experiment_id': 'p0001', 'action': 'review',
                    'observed_at': initial['last_observation']['observed_at'],
                    'review_after_seconds': interval,
                    'review_notes': f'Inspected the waiting request; next review in {interval} seconds.'}
            result = self.checkpoint_call(worker, 'control', **args)
            self.assertEqual(result['result']['outcome'], 'applied')
            controls.append(result['control'])
        current = self.checkpoint_call(worker, 'inspect', experiment_id='p0001')
        self.assertEqual([c['control'] for c in current['controls']], controls[-1:])
        self.assertEqual(current['earlier_reviews_omitted'], 2)
        self.assertEqual(current['review']['next_review_at'], result['result']['next_review_at'])
        self.assertEqual(current['review']['interval_seconds'], 180)
        self.assertEqual(self.checkpoint_call(worker, 'control', **args), result)
        full = self.checkpoint_call(worker, 'inspect', include_control_history=True)['jobs']['p0001']
        self.assertEqual({c['control'] for c in full['controls']}, set(controls))
        self.assertEqual(full['earlier_reviews_omitted'], 0)
        before = {p.name: p.read_bytes() for p in (self.pool.root/'jobs'/job/'controls').glob('*.json')}
        reconnected = self.branch('review-history-reconnected', task, receipt, worker)
        restored = self.checkpoint_call(reconnected, 'inspect', job=job, include_control_history=True)
        self.assertEqual(restored['controls'], full['controls'])
        self.assertEqual(restored['review'], current['review'])
        self.assertEqual(before, {p.name: p.read_bytes() for p in (self.pool.root/'jobs'/job/'controls').glob('*.json')})
        cancelled = self.checkpoint_call(reconnected, 'control', job=job, action='cancel',
                                        observed_at=restored['last_observation']['observed_at'])
        compact = self.checkpoint_call(reconnected, 'inspect')['jobs']['p0001']
        self.assertEqual({c['control'] for c in compact['controls']}, {controls[-1], cancelled['control']})
        self.assertEqual(compact['earlier_reviews_omitted'], 2)
        retried = self.checkpoint_call(reconnected, 'submit', job=job)
        self.assertEqual(retried['last_observation']['state'], 'CANCELLED')
        self.assertEqual(retried['controls'], compact['controls'])
        self.assertEqual((self.pool.root/'jobs'/job/'request.json').read_bytes(), original_request)
        self.assertFalse((self.pool.root/'jobs'/job/'dispatch.json').exists())

    def test_inspection_preserves_unresolved_controls_and_uses_applied_review_time(self):
        task, receipt, job = self.prepare()
        worker = self.worker('review-order', task, receipt)
        view = self.pool.inspect(job)
        controls = [
            {'control': 'f'*32, 'request': {'action': 'review', 'observed_at': 100., 'review_notes': 'Earlier review.'},
             'result': {'outcome': 'applied', 'observed_at': 1.}},
            {'control': 'a'*32, 'request': {'action': 'review', 'observed_at': 90., 'review_notes': 'Latest review.'},
             'result': {'outcome': 'applied', 'observed_at': 2.}},
            {'control': 'b'*32, 'request': {'action': 'review', 'observed_at': 90., 'review_notes': 'Same application time.'},
             'result': {'outcome': 'applied', 'observed_at': 2.}},
            {'control': 'c'*32, 'request': {'action': 'review', 'observed_at': 80., 'review_notes': 'Unresolved review.'},
             'result': None},
            {'control': 'd'*32, 'request': {'action': 'review', 'observed_at': 70., 'review_notes': 'Rejected review.'},
             'result': {'outcome': 'rejected', 'observed_at': .5}},
            {'control': 'e'*32, 'request': {'action': 'stop', 'observed_at': 60.}, 'result': None}]
        view['controls'] = controls
        with patch.object(execution.LocalExecution, 'reconcile', return_value=deepcopy(view)):
            current = worker.dispatch('numerical-study.inspect', {'experiment_id': 'p0001'})
            full = worker.dispatch('numerical-study.inspect', {'experiment_id': 'p0001', 'include_control_history': True})
        self.assertEqual([c['control'] for c in current['controls']], [c['control'] for c in controls[1:]])
        self.assertEqual(current['earlier_reviews_omitted'], 1)
        self.assertEqual([c['control'] for c in full['controls']], [c['control'] for c in controls])
        self.assertEqual(full['earlier_reviews_omitted'], 0)
        for invalid in ('true', 1, None):
            with self.subTest(invalid=invalid), self.assertRaises(WorkerRefused):
                worker.dispatch('numerical-study.inspect', {'include_control_history': invalid})

    def test_live_numerical_logs_preserve_all_pages_and_quantitative_progress(self):
        task, receipt, job = self.prepare()
        worker = self.worker('log-review', task, receipt)
        root = self.pool.root/'jobs'/job
        log = root/'logs/0000.log'
        events = [{'experiment_id': 'p0001', 'phase': 'native_solver_progress', 'kernel': 'primme',
                   'matvecs': i, 'candidate_energy': -2., 'candidate_residual_norm': 1./(i+1),
                   'absolute_residual_target': 1e-9} for i in range(1000)]
        events.append({'experiment_id': 'p0001', 'phase': 'dmrg_krylov_warning',
                       'warning_count': 1, 'krylov_vector_norm': .875676})
        raw = b''.join(('numerical-progress '+json.dumps(event)+'\n').encode() for event in events)
        raw += b'numerical p0001: implementation_failure\nRESTRICTED_NATIVE_PATH_CANARY\n'
        partial = b'numerical-progress {"experiment_id":"p0001","phase":"eigensolve_return","returned_count":8,"status":"passed_returned_pair_checks"}'
        log.write_bytes(raw+partial)
        actual, messages, offset, ignored = [], [], 0, 0
        while True:
            page = worker.dispatch('numerical-study.progress', {'stage': 0, 'offset': offset})
            self.assertNotIn('RESTRICTED_NATIVE_PATH_CANARY', json.dumps(page))
            actual.extend(page['events'])
            messages.extend(page['messages'])
            ignored += page['unparsed_line_count']
            offset = page['next_offset']
            if page['awaiting_line']:
                break
        self.assertEqual(actual, events)
        self.assertEqual(ignored, 1)
        self.assertEqual(messages, ['numerical p0001: implementation_failure'])
        self.assertEqual(offset, len(raw))
        with log.open('ab') as stream:
            stream.write(b'\n')
        final = worker.dispatch('numerical-study.progress', {'stage': 0, 'offset': offset})
        self.assertEqual(final['events'][0]['returned_count'], 8)
        self.assertEqual(final['events'][0]['status'], 'passed_returned_pair_checks')
        self.assertTrue(final['at_eof'])
        self.assertEqual(worker.dispatch('numerical-study.progress', {'offset': final['next_offset']})['events'], [])
        for params in ({'offset': 1}, {'stage': 1}, {'offset': final['next_offset']+1}):
            with self.assertRaises(WorkerRefused):
                worker.dispatch('numerical-study.progress', params)
        with self.assertRaises(WorkerRefused) as refused:
            worker.dispatch('numerical-study.progress', {'offset': 1})
        self.assertIn('offset=0', str(refused.exception))
        restart = worker.dispatch('numerical-study.progress', {'offset': 0})
        self.assertEqual(restart['events'][0], events[0])

    def test_collection_returns_readable_scientific_references_after_reconnection(self):
        task, receipt, job = self.prepare()
        worker = self.worker('collection-navigation', task, receipt)
        self.checkpoint_call(worker, 'submit', experiment_id='p0001')
        self.done(job)
        first = self.checkpoint_call(worker, 'collect', experiment_id='p0001')
        record = self.checkpoint_call(worker, 'read', resource=first['record']['resource'])
        self.assertEqual(record['sha256'], first['record']['sha256'])
        summary = json.loads(record['text'])['summary']
        energies = self.checkpoint_call(worker, 'read', resource=summary['resource'], json_path=['energies'])
        self.assertTrue(json.loads(energies['text']))
        again = self.checkpoint_call(worker, 'collect', experiment_id='p0001')
        self.assertEqual(again['record'], first['record'])
        worker.close()
        continued = Worker(self.root/'collection-navigation-continued', 'numerical-study',
                           numerical_task=task, numerical_execution=receipt, numerical_context=worker.run_root)
        self.addCleanup(continued.close)
        restored = self.checkpoint_call(continued, 'collect', experiment_id='p0001')
        self.assertEqual(restored['record'], first['record'])
        self.assertEqual(restored['status'], first['status'])
        observed = self.checkpoint_call(continued, 'measure', experiment_id='p0001', kind='entanglement',
                                       regions=[[0]], qs=[1], reason='Measure the collected state after recovery.')
        self.assertEqual(observed['status'], 'computed')
        self.finish(continued)

    def test_deferred_job_reconnects_without_automatic_submission_or_changed_input(self):
        task = self.root / "requested-task"
        numerical.prepare_task(self.source, task, {**POLICY, 'max_runs': 1})
        original = numerical.task_inputs(task)
        with patch.object(execution, "host_headroom", return_value={
                "threads": 2, "available_memory_bytes": 1024 * MIB, "observed_at": 1.0}):
            report = jobs.preview(task, self.pool.root, threads=1, memory_bytes=512 * MIB, wall_seconds=20)
        self.assertEqual(report["status"], "planned")
        planned, receipt, job = self.prepare("planned", policy=report["policy"],
                                             memory=report["allocation"]["memory_bytes"])
        job_root = self.pool.root / "jobs" / job
        self.assertFalse((job_root / "reservation.json").exists())
        initial = self.worker("initial", planned, receipt)
        with patch.object(execution, "host_headroom", return_value={
                "threads": 2, "available_memory_bytes": 128 * MIB, "observed_at": 2.0}):
            for _ in range(3):
                waiting = initial.dispatch("numerical-study.submit", {"experiment_id": "p0001"})
                self.assertEqual(waiting['job'], job)
                self.assertEqual(waiting['last_observation']['reason'], 'waiting_for_resources')
        original_request = (job_root / "request.json").read_bytes()
        self.assertEqual(self.pool.inspect(job)['last_observation']['state'], 'PREPARED')
        self.assertFalse((job_root / 'result.json').exists())
        budget = initial.dispatch('numerical-study.describe', {})['experiment_budget']
        self.assertEqual((budget['committed_runs'], budget['remaining_runs']), (1, 0))
        self.assertIsNone(initial.dispatch('numerical-study.guide', {})['next'])
        with self.assertRaises(WorkerRefused):
            initial.dispatch('numerical-study.collect', {"experiment_id": "p0001"})
        initial.checkpoint()
        initial.close()
        fresh = Worker(self.root / 'fresh', 'numerical-study', numerical_task=planned,
                       numerical_execution=receipt, numerical_context=initial.run_root)
        self.assertEqual(fresh.dispatch('numerical-study.describe', {})['experiment_budget'], budget)
        self.assertIsNone(fresh.dispatch('numerical-study.guide', {})['next'])
        self.assertFalse((job_root / 'dispatch.json').exists())
        self.assertFalse((job_root / 'reservation.json').exists())
        # Restored headroom permits an explicit submission of the same request.
        with patch.object(execution, "host_headroom", return_value={
                "threads": 2, "available_memory_bytes": 512 * MIB, "observed_at": 3.0}):
            fresh.dispatch("numerical-study.submit", {"experiment_id": "p0001"})
        self.assertEqual(self.done(job)['last_observation']['state'], 'SUCCEEDED')
        view = fresh.dispatch('numerical-study.inspect', {"experiment_id": "p0001"})
        review = fresh.dispatch('numerical-study.control', {'action':'review',
            'observed_at':view['last_observation']['observed_at'],
            'review_notes':'Inspected completed producer stages and resource use; collect original results for scientific analysis.'})
        self.assertEqual(review['result']['outcome'], 'applied')
        collected = fresh.dispatch("numerical-study.collect", {"experiment_id": "p0001"})
        self.assertTrue(collected["computation_collected"])
        self.finish(fresh)
        self.assertEqual((job_root / "request.json").read_bytes(), original_request)
        self.assertFalse(self.pool.inspect(job)["reservation_held"])
        self.assertEqual(list((self.pool.root / "jobs").iterdir()), [job_root])
        self.assertEqual(numerical.task_inputs(task), original)

    def test_history_survives_computation_and_a_subsequent_history_transfer(self):
        task, receipt, job = self.prepare()
        worker = self.worker("first", task, receipt)
        worker.dispatch("numerical-study.submit", {"experiment_id": "p0001"})
        self.done(job)
        worker.dispatch("numerical-study.collect", {"experiment_id": "p0001"})
        first = self.finish(worker)
        physical = worker.numerical_session.document
        history = blind_history(first, physical)
        numerical.validate_history(history, physical)
        task2, receipt2, job2 = self.prepare("next", history=history)
        next_worker = self.worker("next-run", task2, receipt2)
        next_worker.dispatch("numerical-study.submit", {"experiment_id": "p0001"})
        self.done(job2)
        next_worker.dispatch("numerical-study.collect", {"experiment_id": "p0001"})
        self.assertEqual(next_worker.numerical_session.resources["history/s0001/analysis.json"], first["files"]["analysis.json"])
        second = self.finish(next_worker)
        numerical.validate_history(blind_history(second, physical), physical)
        self.assertEqual(second["input_bindings"]["history.json"], numerical.binding((task2 / "history.json").read_bytes()))

    def test_wrong_task_receipt_or_stage_is_refused_before_execution(self):
        task, receipt, job = self.prepare()
        other = self.root / "other-task"
        numerical.prepare_task(self.source, other, {**POLICY, "max_runs": 1})
        with self.assertRaises(ValueError):
            self.worker("wrong-task", other, receipt)
        data = json.loads(receipt.read_bytes())
        data["jobs"]["p0001"]["request"]["sha256"] = "0" * 64
        bad = self.root / "bad-receipt.json"
        bad.write_bytes(numerical.encoded(data))
        with self.assertRaises(ValueError):
            self.worker("wrong-receipt", task, bad)
        self.assertEqual(self.pool.inspect(job)["last_observation"]["state"], "PREPARED")
        with patch.object(jobs, "EXPERIMENT_STAGES", [{"id": "different"}]):
            with self.assertRaises(ValueError):
                self.worker("wrong-stage", task, receipt)

    def test_connected_dense_plan_reserves_the_complete_calculation_estimate(self):
        task = self.root / "budget-task"
        numerical.prepare_task(self.source, task, POLICY)
        receipt = self.root / "budget-connection.json"
        jobs.prepare(task, self.pool.root, receipt, threads=2, memory_bytes=256*MIB)
        worker = self.worker("budget-run", task, receipt)
        experiment_id = worker.dispatch("numerical-study.create_experiment", {"reason": "Preflight with the connected job allocation."})
        estimate = experiment_id["resource_estimate"]["estimated_peak_bytes"]
        whole = experiment_id['execution_resource_estimate']['estimated_peak_bytes']
        self.assertGreater(estimate, 1)
        self.assertGreater(whole, estimate)
        self.assertLess(whole, 256*MIB)
        launched = worker.dispatch("numerical-study.submit", {"experiment_id": experiment_id["experiment_id"]})
        self.assertEqual(launched['allocation']['memory_bytes'], whole)
        self.job_ids.append(launched["job"])
        self.done(launched["job"])
        observed = worker.dispatch("numerical-study.inspect", {"experiment_id": experiment_id["experiment_id"]})
        self.assertFalse(observed["last_observation"]["estimate_exceeded"]["memory_bytes"])
        worker.dispatch("numerical-study.collect", {"experiment_id": experiment_id["experiment_id"]})
        self.assertEqual(self.finish(worker)["attempts"], [{"plan": experiment_id["experiment_id"], "status": "computed"}])

    def test_default_connection_keeps_capacity_separate_from_prior_and_resolves_threads(self):
        task, receipt = self.root/'default-task', self.root/'default-connection.json'
        numerical.prepare_task(self.source, task, {**POLICY, 'memory_bytes': 1})
        jobs.prepare(task, self.pool.root, receipt)
        self.assertIsNone(json.loads(receipt.read_bytes())['allocation']['memory_bytes'])
        worker = self.worker('default-run', task, receipt)
        experiment_id = worker.dispatch('numerical-study.create_experiment', {'reason': 'Execute the fixed small model with default resource selection.'})
        self.assertEqual(experiment_id['availability'], 'ready')
        submitted = worker.dispatch('numerical-study.submit', {'experiment_id': experiment_id['experiment_id']})
        self.job_ids.append(submitted['job'])
        self.assertGreater(submitted['allocation']['threads'], 0)
        self.assertLessEqual(submitted['allocation']['threads'], 2)
        self.assertGreater(submitted['allocation']['memory_bytes'], 1)
        self.assertEqual(worker.numerical_session.policy['memory_bytes'], 1)
        self.done(submitted['job'])
        self.assertEqual(worker.dispatch('numerical-study.collect', {'experiment_id': experiment_id['experiment_id']})['status'], 'computed')
        self.assertEqual(self.finish(worker)['attempts'], [{'plan': experiment_id['experiment_id'], 'status': 'computed'}])

    def test_connection_and_waiting_job_follow_pool_growth_with_an_optional_ceiling(self):
        for name, ceiling in (('default', None), ('explicit', 512*MIB)):
            with self.subTest(ceiling=ceiling):
                settings = self.pool.config
                settings['memory_bytes'] = 128*MIB
                execution._write(self.pool.root/'pool.json', settings, replace=True)
                task, receipt = self.root/(name+'-task'), self.root/(name+'-connection.json')
                numerical.prepare_task(self.source, task, POLICY)
                jobs.prepare(task, self.pool.root, receipt, threads=1, memory_bytes=ceiling)
                worker = self.worker(name+'-run', task, receipt)
                selected = self.checkpoint_call(worker, 'create_experiment', reason='Keep a finite calculation across temporary pool pressure.')
                first = self.checkpoint_call(worker, 'submit', experiment_id=selected['experiment_id'], memory_bytes=256*MIB)
                self.job_ids.append(first['job'])
                self.assertEqual(first['last_observation']['state'], 'PREPARED')
                original = self.pool.prepared(first['job'])['request']
                settings['memory_bytes'] = 512*MIB
                execution._write(self.pool.root/'pool.json', settings, replace=True)
                continued = self.branch(name+'-continued', task, receipt, worker)
                resumed = self.checkpoint_call(continued, 'submit', experiment_id=selected['experiment_id'])
                self.assertEqual(resumed['job'], first['job'])
                self.assertNotEqual(resumed['last_observation']['state'], 'PREPARED')
                self.assertEqual(self.done(first['job'])['last_observation']['state'], 'SUCCEEDED')
                self.assertEqual(self.checkpoint_call(continued, 'collect', experiment_id=selected['experiment_id'])['status'], 'computed')
                self.assertEqual(self.pool.prepared(first['job'])['request'], original)
                self.assertEqual(self.finish(continued)['attempts'], [{'plan': selected['experiment_id'], 'status': 'computed'}])

    def test_prepared_measurement_review_corrects_or_defers_without_losing_science(self):
        task, receipt, worker = self.solved_checkpoint()
        state = numerical.experiment(worker.numerical_session, 'p0001')
        arrays = state.root/state.record['arrays']['resource']
        original_arrays = numerical.file_binding(arrays)
        request = {'experiment_id': 'p0001', 'kind': 'entanglement', 'qs': [1],
                   'regions': [[0]], 'reason': 'A retained-state precision observation.'}
        waiting = self.checkpoint_call(worker, 'submit', measurement=request, memory_bytes=1024*MIB)
        self.job_ids.append(waiting['job'])
        self.assertEqual(waiting['last_observation']['reason'], 'memory_requirements_need_review')
        original_request = self.pool.prepared(waiting['job'])['request']
        self.assertEqual(list(self.pool.prepared(waiting['job'])['inputs']).count('measurement.json'), 1)
        # Correct operational requirements without replacing the accepted science.
        self.checkpoint_call(worker, 'submit', job=waiting['job'], memory_bytes=256*MIB)
        self.assertEqual(self.done(waiting['job'])['last_observation']['state'], 'SUCCEEDED')
        self.assertEqual(self.checkpoint_call(worker, 'collect', job=waiting['job'])['status'], 'computed')
        self.assertEqual(self.pool.prepared(waiting['job'])['request'], original_request)

        deferred_request = {**request, 'qs': [2], 'regions': [[1]]}
        waiting = self.checkpoint_call(worker, 'submit', measurement=deferred_request, memory_bytes=1024*MIB)
        self.job_ids.append(waiting['job'])
        original_request = self.pool.prepared(waiting['job'])['request']
        with self.assertRaisesRegex(WorkerRefused, 'operational nonresult'):
            self.finish(worker)
        reason = 'Explicitly defer this unstarted control. Missing entropy remains a question, not negative physics.'
        self.checkpoint_call(worker, 'control', job=waiting['job'], action='stop',
            observed_at=waiting['last_observation']['observed_at'], review_notes=reason)
        view = self.checkpoint_call(worker, 'inspect', job=waiting['job'])
        self.assertEqual(view['controls'][-1]['review_notes'], reason)
        self.assertEqual(self.checkpoint_call(worker, 'collect', job=waiting['job'])['status'], 'unavailable')
        retained = self.checkpoint_call(worker, 'submit', job=waiting['job'])
        self.assertNotIn('sampled_peak_rss_bytes', retained['last_observation'])
        self.assertFalse((self.pool.root/'jobs'/waiting['job']/'dispatch.json').exists())
        self.assertEqual(self.pool.prepared(waiting['job'])['request'], original_request)
        finished = self.finish(worker)
        numerical.validate_history(blind_history(finished, worker.numerical_session.document), worker.numerical_session.document)

        # A completed episode can hand its original states to a later ordinary
        # study; an operational nonresult must not be reused as a measurement.
        later_task, later_receipt = self.root/'deferred-task', self.root/'deferred-connection.json'
        numerical.prepare_task(self.source, later_task, {**POLICY, 'max_runs': 0},
            history=blind_history(finished, worker.numerical_session.document), history_run=worker.run_root)
        jobs.prepare(later_task, self.pool.root, later_receipt, threads=2, memory_bytes=512*MIB)
        later = self.worker('deferred-continued', later_task, later_receipt)
        with patch.object(numerical.dense_reference, 'solve', side_effect=AssertionError('Reuse retained states')):
            submitted = self.checkpoint_call(later, 'submit', measurement={**deferred_request,
                'experiment_id': 'history/s0001/p0001'})
            self.job_ids.append(submitted['job'])
            self.assertNotEqual(submitted['job'], waiting['job'])
            self.assertEqual(self.done(submitted['job'])['last_observation']['state'], 'SUCCEEDED')
            collected = self.checkpoint_call(later, 'collect', job=submitted['job'])
            self.assertEqual(collected['status'], 'computed')
        self.assertEqual(numerical.file_binding(arrays), original_arrays)
        self.assertEqual(len(self.finish(later)['runs']), 0)

    def test_research_cli_does_not_turn_a_memory_prior_into_execution_capacity(self):
        from contextlib import redirect_stdout
        import io
        from autotqft.realization import research_loop
        policy = self.root/'policy.json'
        policy.write_bytes(numerical.encoded({**POLICY, 'memory_bytes': 1}))
        original = policy.read_bytes()
        base = ['research-loop', '--initial', '--category-root', 'retained-category',
                '--proposal-run', 'retained-proposal', '--revision', 'r0001', '--check', 'retained-check',
                '--policy', str(policy), '--max-rounds', '0', '--output', str(self.root/'loop'),
                '--pool', str(self.pool.root), '--review-after-seconds', '30']
        for flags, capacity in (([], None), (['--memory-capacity-bytes', str(256*MIB)], 256*MIB)):
            with patch('sys.argv', base+flags), redirect_stdout(io.StringIO()), \
                    patch.object(research_loop, 'preflight', return_value={'status': 'ready'}), \
                    patch.object(research_loop, 'make_launcher', wraps=research_loop.make_launcher) as launcher, \
                    patch.object(research_loop, 'run_loop', return_value={'status': 'allocation_paused'}) as loop:
                self.assertEqual(research_loop.main(), 0)
                self.assertEqual(launcher.call_args.kwargs['memory_bytes'], capacity)
                self.assertEqual(loop.call_args.kwargs['policy']['memory_bytes'], 1)
        self.assertEqual(policy.read_bytes(), original)

    def test_job_cost_retains_method_scope_and_accounts_for_supplied_history(self):
        request = {'resource_estimate': {'estimated_peak_bytes': 350*MIB}}
        original = deepcopy(request)
        ordinary = jobs.execution_estimate(request, {'model.json': b'{}'})
        history = jobs.execution_estimate(request, {'model.json': b'{}', 'history.json': b' '*MIB})
        self.assertGreater(history['estimated_peak_bytes'], ordinary['estimated_peak_bytes']+MIB)
        self.assertEqual(history['method_peak_bytes'], ordinary['method_peak_bytes'])
        self.assertEqual(request, original)
        self.assertIsNone(jobs.execution_estimate({'availability': 'unsupported'}, {'model.json': b'{}'}))

    def test_preflight_refusal_can_be_frozen_as_a_nonresult(self):
        task, receipt, job = self.prepare(policy={**POLICY, "max_dimension": 1})
        worker = self.worker("run", task, receipt)
        worker.dispatch("numerical-study.submit", {"experiment_id": "p0001"})
        self.done(job)
        worker.dispatch("numerical-study.collect", {"experiment_id": "p0001"})
        result = self.finish(worker)
        self.assertEqual(result["attempts"], [{"plan": "p0001", "status": "unavailable"}])
        self.assertFalse(result["raw_arrays"])

    def test_collected_preflight_refusal_preserves_the_only_solve_slot(self):
        task, receipt = self.root / 'one-solve-task', self.root / 'one-solve-connection.json'
        numerical.prepare_task(self.source, task, {**POLICY, 'max_runs': 1})
        jobs.prepare(task, self.pool.root, receipt, threads=2, memory_bytes=256*MIB)
        worker = self.worker('refused-run', task, receipt)
        p = worker.dispatch('numerical-study.create_experiment', {'shape': [100, 100], 'reason': 'Retain an out-of-scope geometry without expansion.'})
        self.assertEqual(p['availability'], 'cell_budget_exceeded_before_expansion')
        submitted = worker.dispatch('numerical-study.submit', {'experiment_id': p['experiment_id']})
        self.job_ids.append(submitted['job'])
        self.done(submitted['job'])
        self.assertEqual(worker.dispatch('numerical-study.collect', {'experiment_id': p['experiment_id']})['status'], 'unavailable')
        worker.checkpoint()
        worker.close()
        continued = Worker(self.root / 'continued-run', 'numerical-study', numerical_task=task,
                           numerical_execution=receipt, numerical_context=worker.run_root)
        budget = continued.dispatch('numerical-study.describe', {})['experiment_budget']
        self.assertEqual((budget['committed_runs'], budget['remaining_runs'], budget['preflight_nonresults']), (0, 1, 1))
        p = continued.dispatch('numerical-study.create_experiment', {'reason': 'The same model within its authorized allocation.'})
        self.assertEqual(p['availability'], 'ready')
        submitted = continued.dispatch('numerical-study.submit', {'experiment_id': p['experiment_id']})
        self.job_ids.append(submitted['job'])
        self.done(submitted['job'])
        repeated = continued.dispatch('numerical-study.submit', {'experiment_id': p['experiment_id']})
        self.assertEqual(repeated['job'], submitted['job'])
        self.assertEqual(continued.dispatch('numerical-study.collect', {'experiment_id': p['experiment_id']})['status'], 'computed')
        budget = continued.dispatch('numerical-study.describe', {})['experiment_budget']
        self.assertEqual((budget['committed_runs'], budget['remaining_runs']), (1, 0))
        another = continued.dispatch('numerical-study.create_experiment', {'reason': 'Do not exceed the authorized solve count.'})
        with self.assertRaisesRegex(WorkerRefused, 'count'):
            continued.dispatch('numerical-study.submit', {'experiment_id': another['experiment_id']})
        retained = self.finish(continued)
        self.assertEqual([r['status'] for r in retained['attempts']], ['unavailable', 'computed'])
        self.assertEqual(len(list((self.pool.root / 'jobs').iterdir())), 2)

    def test_collected_producer_corruption_is_rejected(self):
        task, receipt, job = self.prepare()
        worker = self.worker("run", task, receipt)
        worker.dispatch("numerical-study.submit", {"experiment_id": "p0001"})
        self.done(job)
        worker.dispatch("numerical-study.collect", {"experiment_id": "p0001"})
        self.finish(worker)
        copied = numerical.storage.collection(worker.numerical_session.root, 'p0001')[0]
        extra = copied / "unaccounted.txt"
        extra.write_text("unaccounted")
        with self.assertRaises(ValueError):
            reopen_numerical(worker.run_root, worker.numerical_session.document)
        extra.unlink()
        (copied / "numerical/computation.json").write_text("{}")
        with self.assertRaises(ValueError):
            reopen_numerical(worker.run_root, worker.numerical_session.document)

    def test_execution_ledger_must_match_the_original_collection(self):
        task, receipt, job = self.prepare()
        worker = self.worker("run", task, receipt)
        worker.dispatch("numerical-study.submit", {"experiment_id": "p0001"})
        self.done(job)
        worker.dispatch("numerical-study.collect", {"experiment_id": "p0001"})
        self.finish(worker)
        path = worker.run_root / "worker/ledger.json"
        raw = path.read_bytes()
        changes = {"job": "nexec-" + "0" * 32,
                   "request": {"sha256": "0" * 64, "byte_count": 0},
                   "collection": {"sha256": "0" * 64, "byte_count": 0},
                   "state": "CANCELLED"}
        for field, value in changes.items():
            with self.subTest(field=field):
                ledger = json.loads(raw)
                ledger["numerical_study"]["jobs"]["p0001"][field] = value
                path.write_bytes(numerical.encoded(ledger))
                with self.assertRaises(ValueError):
                    reopen_numerical(worker.run_root, worker.numerical_session.document)
        ledger = json.loads(raw)
        del ledger["numerical_study"]["jobs"]
        path.write_bytes(numerical.encoded(ledger))
        with self.assertRaises(ValueError):
            reopen_numerical(worker.run_root, worker.numerical_session.document)
        path.write_bytes(raw)
        self.assertEqual(len(reopen_numerical(worker.run_root, worker.numerical_session.document)["attempts"]), 1)

    def test_collection_retains_the_private_request_and_rejects_loss_or_changes(self):
        task, receipt, job = self.prepare()
        worker = self.worker("run", task, receipt)
        worker.dispatch("numerical-study.submit", {"experiment_id": "p0001"})
        self.done(job)
        original = self.pool.collect(job)
        worker.dispatch("numerical-study.collect", {"experiment_id": "p0001"})
        view = self.finish(worker)
        request_path = numerical.storage.collection(worker.numerical_session.root, 'p0001')[1]
        raw = request_path.read_bytes()
        self.assertEqual(raw, (original["output_root"].parent / "request.json").read_bytes())
        self.assertEqual(json.loads(raw)["job"], job)
        self.assertEqual(numerical.binding(raw), original["result"]["request"])
        for name in ("execution-request.json", "executions/p0001/execution-request.json"):
            self.assertNotIn(name, view["files"])
            with self.assertRaises(WorkerRefused):
                worker.dispatch("numerical-study.read", {"resource": name})
        # Neither a missing request nor removal of its declaration may downgrade
        # a new collection to the historical reader boundary.
        request_path.unlink()
        with self.assertRaises(ValueError):
            reopen_numerical(worker.run_root, worker.numerical_session.document)
        request_path.write_bytes(raw + b" ")
        with self.assertRaises(ValueError):
            reopen_numerical(worker.run_root, worker.numerical_session.document)
        request_path.write_bytes(raw)
        provenance_path = worker.numerical_session.root / "jobs/p0001.json"
        provenance = json.loads(provenance_path.read_bytes())
        del provenance["execution_request_binding"]
        provenance_path.write_bytes(numerical.encoded(provenance))
        ledger_path = worker.run_root / "worker/ledger.json"
        ledger = json.loads(ledger_path.read_bytes())
        ledger["numerical_study"]["jobs"]["p0001"]["source"].update(numerical.binding(provenance_path.read_bytes()))
        ledger_path.write_bytes(numerical.encoded(ledger))
        with self.assertRaises(ValueError):
            reopen_numerical(worker.run_root, worker.numerical_session.document)


    def test_submitted_plan_cannot_run_locally_but_other_experiments_remain_available(self):
        task, receipt, job = self.prepare()
        worker = self.worker("run", task, receipt)
        with patch.object(execution, 'host_headroom', return_value={
                'threads': 2, 'available_memory_bytes': 0, 'observed_at': time.time()}):
            waiting = worker.dispatch('numerical-study.submit', {'experiment_id': 'p0001'})
        self.assertEqual(waiting['last_observation']['reason'], 'waiting_for_resources')
        review = worker.dispatch('numerical-study.control', {'experiment_id': 'p0001', 'action': 'review',
            'observed_at': waiting['last_observation']['observed_at'], 'review_after_seconds': 600,
            'review_notes': 'The original request is waiting. An independent finite control can proceed without its result.'})
        self.assertEqual(review['result']['outcome'], 'applied')
        with self.assertRaises(WorkerRefused):
            worker.dispatch("numerical-study.run", {"experiment_id": "p0001"})
        second = worker.dispatch("numerical-study.create_experiment", {"reason": "Independent experiment after submission."})
        self.assertEqual(second["experiment_id"], "p0002")
        independent = worker.dispatch('numerical-study.submit', {'experiment_id': 'p0002'})
        self.job_ids.append(independent['job'])
        self.assertEqual(self.done(independent['job'])['last_observation']['state'], 'SUCCEEDED')
        self.assertEqual(worker.dispatch('numerical-study.collect', {'experiment_id': 'p0002'})['status'], 'computed')
        still_waiting = worker.dispatch('numerical-study.inspect', {'experiment_id': 'p0001'})
        self.assertEqual(still_waiting['job'], job)
        self.assertEqual(still_waiting['last_observation']['state'], 'PREPARED')
        self.assertEqual(still_waiting['review']['interval_seconds'], 600)
        self.assertFalse(still_waiting['reservation_held'])
        unconnected = self.worker("unconnected", task)
        with self.assertRaises(WorkerRefused):
            unconnected.dispatch("numerical-study.submit", {"experiment_id": "p0001"})

    def test_repeated_control_reuses_the_original_observation_identity(self):
        task, receipt, job = self.prepare()
        worker = self.worker("run", task, receipt)
        view = worker.dispatch("numerical-study.inspect", {"experiment_id": "p0001"})
        args = {"action": "stop", "observed_at": view["last_observation"]["observed_at"]}
        first = worker.dispatch("numerical-study.control", args)
        self.assertEqual(worker.dispatch("numerical-study.control", args), first)
        worker.dispatch("numerical-study.submit", {"experiment_id": "p0001"})
        self.assertEqual(self.done(job)["last_observation"]["state"], "STOPPED")
        self.assertTrue(worker.dispatch("numerical-study.collect", {"experiment_id": "p0001"})["computation_collected"])
        self.assertEqual(len(worker.dispatch("numerical-study.inspect", {"experiment_id": "p0001"})["controls"]), 1)

    def test_completed_collection_is_independent_of_the_installed_runtime(self):
        task, receipt, job = self.prepare()
        initial = self.worker("first", task, receipt)
        initial.dispatch("numerical-study.submit", {"experiment_id": "p0001"})
        self.done(job)
        with patch.object(execution, "_runtime", side_effect=AssertionError("No current runtime lock for completed data")):
            worker = self.worker("later", task, receipt)
            worker.dispatch("numerical-study.collect", {"experiment_id": "p0001"})
            self.finish(worker)


class DirectJobsTest(unittest.TestCase):
    def test_joint_sector_runs_from_the_frozen_compute_dependency_closure(self):
        from autotqft.realization.translation_sectors_test import periodic_model
        document, charges = periodic_model('spinless_fermion', (6,), complex_hopping=True)
        source = self.root/'joint-source.json'
        source.write_bytes(numerical.encoded(document))
        self.task, self.receipt = self.root/'joint-task', self.root/'joint-connection.json'
        numerical.prepare_task(source, self.task, {'max_dimension': 10, 'max_cells': 6, 'max_runs': 1,
            'quality_tolerance': 1e-9, 'memory_bytes': 512*MIB})
        jobs.prepare(self.task, self.pool.root, self.receipt, threads=2, memory_bytes=512*MIB)
        self.worker = self.new_worker('joint-first')
        experiment_id = self.call('create_experiment', method='dense', sector={'charges': charges, 'label': [3],
            'translation': {'axes': [0], 'momenta': [1]}})
        submitted = self.call('submit', experiment_id=experiment_id['experiment_id'], memory_bytes=512*MIB)
        self.worker = self.new_worker('joint-reconnected')
        self.assertEqual(self.complete(experiment_id['experiment_id'])['status'], 'computed')
        frame = numerical.retained_frame(self.worker.numerical_session, experiment_id['experiment_id'], 512*MIB)
        self.assertEqual(frame.states.shape, (20, 3))
        self.assertEqual(frame.summary()['dimension'], 3)
        self.assertEqual(self.call('inspect', experiment_id=experiment_id['experiment_id'])['job'], submitted['job'])
        phases = {e['phase'] for e in self.call('progress', experiment_id=experiment_id['experiment_id'])['events']}
        self.assertIn('translation_basis_return', phases)
        self.assertIn('translation_matrix_return', phases)

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.pool = execution.LocalExecution.create(self.root / "pool", threads=4, memory_bytes=1024*MIB)
        source = self.root / "source.json"
        source.write_bytes(numerical.encoded(two_spins()))
        self.task, self.receipt = self.root / "task", self.root / "connection.json"
        policy = {"max_dimension": 256, "max_cells": 8, "max_runs": 4, "quality_tolerance": 1e-9,
                  "memory_bytes": 512*MIB}
        numerical.prepare_task(source, self.task, policy)
        connected = jobs.prepare(self.task, self.pool.root, self.receipt, threads=2, memory_bytes=512*MIB)
        self.assertEqual(connected["status"], "research_execution_connected")
        self.assertEqual(list((self.pool.root / "jobs").iterdir()), [])
        self.worker = self.new_worker("first")

    def tearDown(self):
        import uuid
        for item in json.loads(self.receipt.read_bytes())["jobs"].values():
            view = self.pool.reconcile(item["job"])
            if view["reservation_held"]:
                self.pool.control(item["job"], control_id=uuid.uuid4().hex, action="cancel",
                                  expected_request=item["request"], observed_at=view["last_observation"]["observed_at"])
                wait_for(lambda: not self.pool.reconcile(item["job"])["reservation_held"])

    def new_worker(self, name):
        return Worker(self.root / name, "numerical-study", numerical_task=self.task, numerical_execution=self.receipt)

    def call(self, name, **args):
        result = self.worker.dispatch("numerical-study."+name, args)
        self.worker.checkpoint()
        return result

    def complete(self, experiment_id):
        def done():
            view = self.call("inspect", experiment_id=experiment_id)
            return view if view["last_observation"]["state"] in execution.TERMINAL and not view["reservation_held"] else None
        wait_for(done)
        return self.call("collect", experiment_id=experiment_id)

    def test_sector_plan_can_reduce_memory_and_reconnect_the_same_c_job(self):
        sector = {'charges': [{'kind': 'product', 'local_values': [[1, -1]]*2}], 'label': [1]}
        original = self.call('create_experiment', method='dense', sector=sector)
        self.assertEqual(original['solver_options']['memory_bytes'], 512*MIB)
        self.assertEqual(self.call('create_experiment', method='dense', sector=sector, memory_bytes=513*MIB)['availability'], 'ready')
        selected = self.call('create_experiment', method='dense', sector=sector, memory_bytes=256*MIB, quality_tolerance=1e-10)
        self.assertEqual(selected['solver_options']['memory_bytes'], 256*MIB)
        self.assertEqual(selected['solver_options']['tolerance'], 1e-10)
        self.assertEqual(self.worker.numerical_session.policy['memory_bytes'], 512*MIB)
        submitted = self.call('submit', experiment_id=selected['experiment_id'], memory_bytes=256*MIB)
        self.assertEqual(submitted['allocation']['memory_bytes'], 256*MIB)
        self.worker = self.new_worker('smaller-memory-reconnected')
        self.assertEqual(self.worker.numerical_session.experiments[selected['experiment_id']][1]['solver_options']['memory_bytes'], 256*MIB)
        collected = self.complete(selected['experiment_id'])
        self.assertEqual(collected['status'], 'computed')
        session = self.worker.numerical_session
        record = session.runs[selected['experiment_id']]
        summary = json.loads((numerical.retained_path(session, selected['experiment_id']) / record['summary']['resource']).read_bytes())
        self.assertEqual(summary['quality']['tolerance'], 1e-10)
        self.assertEqual(session.policy['quality_tolerance'], POLICY['quality_tolerance'])
        self.assertEqual(self.call('inspect', experiment_id=selected['experiment_id'])['job'], submitted['job'])
        events = self.call('progress', experiment_id=selected['experiment_id'])['events']
        self.assertEqual({event.get('kernel') for event in events if event['phase'].startswith('eigensolve_')}, {'scipy_eigh'})

    def test_two_selected_jobs_reconnect_reuse_states_and_keep_original_bindings(self):
        identities = {}
        for shape in ([1, 2], [1, 1]):
            experiment_id = self.call("create_experiment", shape=shape, reason="Independent physical instance.")
            view = self.call("submit", experiment_id=experiment_id["experiment_id"], memory_bytes=256*MIB)
            identities[experiment_id["experiment_id"]] = (view["job"], view["request"])
            self.assertEqual(view["allocation"]["threads"], 2)
        self.worker = self.new_worker("reconnected")
        for experiment_id, identity in identities.items():
            view = self.call("submit", experiment_id=experiment_id)
            self.assertEqual((view["job"], view["request"]), identity)
            self.assertEqual(self.complete(experiment_id)["status"], "computed")
        from autotqft.realization import dense_reference
        with patch.object(dense_reference, "solve", side_effect=AssertionError("No replacement solve")):
            measured = self.call("measure", experiment_id="p0001", kind="local", qs=[1, 2], factor_indices=[0], pairs=[],
                                 memory_bytes=512*MIB, reason="Reuse a collected frame on selected support.")
        self.assertEqual(measured["status"], "computed")
        self.call("compare_sizes", experiment_ids=list(identities), qs=[1, 2], reason="Declared finite family.")
        self.call("analyze", observations="Actual collected experiments.", limitations="No bulk inference.", next_questions="Further sizes.")
        session = self.worker.numerical_session
        reopened = reopen_numerical(self.worker.run_root, session.document)
        numerical.validate_history(blind_history(reopened, session.document), session.document)
        self.assertEqual(len(reopened["jobs"]), 2)
        self.assertEqual(len(reopened["measurements"]), 1)
        # Deliberately corrupt and then restore this disposable test's origin.
        path = numerical.storage.collection(session.root, 'p0001')[1]
        path.chmod(0o644)  # Deliberate corruption of the original private request.
        original = path.read_bytes()
        request = json.loads(original); request["threads"] = 99
        path.write_bytes(numerical.encoded(request))
        with self.assertRaisesRegex(ValueError, "Changed research artifact"):
            reopen_numerical(self.worker.run_root, session.document)
        path.write_bytes(original)
        for job, _ in identities.values():
            self.pool.collect(job)

    def test_cancelled_prepared_experiment_is_retained_and_does_not_end_research(self):
        experiment_id = self.call("create_experiment", reason="Exercise an explicit operational nonresult.")
        with patch.object(execution.LocalExecution, "submit", return_value={}):
            view = self.call("submit", experiment_id=experiment_id["experiment_id"])
        self.call("control", experiment_id=experiment_id["experiment_id"], action="cancel", observed_at=view["last_observation"]["observed_at"])
        self.assertEqual(self.complete(experiment_id["experiment_id"])["status"], "unavailable")
        next_plan = self.call("create_experiment", shape=[1, 2], reason="A subsequent independent experiment.")
        self.call("submit", experiment_id=next_plan["experiment_id"])
        self.assertEqual(self.complete(next_plan["experiment_id"])["status"], "computed")
        self.call("analyze", observations="An explicit cancellation and a computed follow-up.", limitations="Cancellation is not physics.", next_questions="Continue numerical research.")
        reopened = reopen_numerical(self.worker.run_root, self.worker.numerical_session.document)
        self.assertEqual([r["status"] for r in reopened["attempts"]], ["unavailable", "computed"])
        numerical.validate_history(blind_history(reopened, self.worker.numerical_session.document), self.worker.numerical_session.document)
        for raw in reopened["files"].values():
            self.assertNotIn(str(self.pool.root).encode(), raw)

    def test_lost_preparation_acknowledgement_recovers_one_original_job(self):
        reason = "One exact experiment with a lost preparation acknowledgement."
        self.call("create_experiment", reason=reason)
        with patch.object(execution.LocalExecution, "submit", return_value={}):
            original = self.call("submit", experiment_id="p0001")
        # Fault after C preparation but before the connection records its reply.
        config = json.loads(self.receipt.read_bytes())
        config["jobs"] = {}
        self.receipt.write_bytes(numerical.encoded(config))
        self.worker = self.new_worker("lost-ack")
        self.call("create_experiment", reason=reason)
        recovered = self.call("submit", experiment_id="p0001")
        self.assertEqual((recovered["job"], recovered["request"]), (original["job"], original["request"]))
        self.assertEqual(self.complete("p0001")["status"], "computed")
        self.assertEqual([p.name for p in (self.pool.root / "jobs").iterdir()], [original["job"]])

    def test_pending_jobs_and_direct_runs_share_the_experiment_budget(self):
        for _ in range(3):
            experiment_id = self.call("create_experiment", reason="A prepared independent control.")
            with patch.object(execution.LocalExecution, "submit", return_value={}):
                self.call("submit", experiment_id=experiment_id["experiment_id"])
        self.call("create_experiment", reason="The fourth, bounded control.")
        self.assertEqual(self.call("run", experiment_id="p0004")["status"], "computed")
        self.call("create_experiment", reason="A request beyond the allocated experiment count.")
        with self.assertRaises(WorkerRefused):
            self.call("run", experiment_id="p0005")
        with self.assertRaises(WorkerRefused):
            self.call("submit", experiment_id="p0005")


if __name__ == "__main__":
    unittest.main()
