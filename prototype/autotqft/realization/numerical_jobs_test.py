"""Actual small persistent studies, immutable producer joins and blind reconnection."""

from copy import deepcopy
import json
import os
from pathlib import Path
import shutil
import tempfile
import time
import unittest
from unittest.mock import patch

from autotqft.dshworker import Worker, WorkerRefused
from autotqft.realization import first_round, numerical_program as numerical, numerical_jobs as jobs
from autotqft.realization import numerical_execution as execution
from autotqft.realization.first_round_test import two_spins
from autotqft.realization.study_handoff import reopen_numerical


MIB = 1024 ** 2
POLICY = {"max_dimension": 16, "max_cells": 2, "max_runs": 2, "quality_tolerance": 1e-9,
          "first_round": {**first_round.DEFAULT, "size_plan": [
              {"shape": [1, 1], "role": "smoke"}, {"shape": [1, 2], "role": "smoke"}]}}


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

    def prepare(self, name="one", *, policy=None, history=None, memory=256 * MIB):
        task, receipt = self.root / (name + "-task"), self.root / (name + "-execution.json")
        numerical.prepare_task(self.source, task, policy or POLICY, history=history)
        request = jobs.prepare(task, self.pool.root, receipt, threads=1, memory_bytes=memory, wall_seconds=20)
        self.job_ids.append(request["job"])
        return task, receipt, request["job"]

    def worker(self, name, task, receipt=None):
        return Worker(self.root / name, "numerical-study", numerical_task=task, numerical_execution=receipt)

    def done(self, job):
        def terminal():
            view = self.pool.reconcile(job)
            return view if view["last_observation"]["state"] in execution.TERMINAL and not view["reservation_held"] else None
        return wait_for(terminal)

    def finish(self, worker):
        action = worker.dispatch("numerical-study.guide", {})["next"]
        self.assertEqual(action["verb"], "analyze")
        worker.dispatch("numerical-study.analyze", action["arguments"])
        worker.checkpoint()
        return reopen_numerical(worker.run_root, worker.numerical_session.document)

    def test_reconnect_collect_and_analyze_preserve_the_original_computation(self):
        task, receipt, job = self.prepare()
        initial = self.worker("initial", task, receipt)
        self.assertEqual(initial.dispatch("numerical-study.guide", {})["next"]["verb"], "submit")
        initial.dispatch("numerical-study.submit", {})
        initial.checkpoint()
        self.done(job)
        progress = initial.dispatch('numerical-study.progress', {'stage':0, 'offset':0})
        dense = [e for e in progress['events'] if e.get('kernel') == 'numpy_eigh'
                 and e['phase'] == 'eigensolve_return']
        self.assertEqual(len(dense), 2)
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
        worker.dispatch("numerical-study.collect", {})
        first_collect = deepcopy(worker.numerical_session.ledger)
        worker.dispatch("numerical-study.collect", {})
        self.assertEqual(worker.numerical_session.ledger, first_collect)
        view = self.finish(worker)
        self.assertEqual(view["runs"], computation["runs"])
        self.assertEqual(len(view["attempts"]), 2)
        self.assertEqual((source_run / "worker/ledger.json").read_bytes(), raw_ledger)
        self.assertEqual(self.pool.collect(job)["result"], original["result"])
        self.assertNotIn("RESTRICTED_TARGET_CANARY", b"".join(view["files"].values()).decode())
        with self.assertRaises(WorkerRefused):
            worker.dispatch("numerical-study.read", {"resource": "inputs/category.json"})
        with self.assertRaises(WorkerRefused):
            worker.dispatch("numerical-study.read", {"resource": "computation/worker/ledger.json"})

    def test_default_preview_uses_available_parallel_budget_without_reserving(self):
        task = self.root / 'automatic-task'
        numerical.prepare_task(self.source, task, POLICY)
        original = numerical.task_inputs(task)
        with patch.object(execution, 'host_headroom', return_value={
                'threads': 8, 'available_memory_bytes': 1024*MIB, 'observed_at': 1.0}):
            report = jobs.preview(task, self.pool.root, memory_bytes=512*MIB, wall_seconds=20)
        self.assertEqual(report['allocation']['threads'], 2)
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
        self.assertEqual(report["policy"]["first_round"]["size_plan"], POLICY["first_round"]["size_plan"])
        self.assertEqual(numerical.task_inputs(task), original)
        self.assertEqual(list((self.pool.root / "jobs").iterdir()), [])
        planned = self.root / "planned-task"
        numerical.prepare_task(self.source, planned, report["policy"])
        receipt = self.root / "planned-receipt.json"
        request = jobs.prepare(planned, self.pool.root, receipt, **report["allocation"])
        self.job_ids.append(request["job"])
        worker = self.worker("planned-run", planned, receipt)
        worker.dispatch("numerical-study.submit", {})
        self.done(request["job"])
        worker.dispatch("numerical-study.collect", {})
        result = self.finish(worker)
        self.assertEqual(len(result["attempts"]), 2)
        self.assertEqual(worker.numerical_session.policy["memory_bytes"], 512 * MIB)
        self.assertNotIn("RESTRICTED_TARGET_CANARY", json.dumps(report))
        with self.assertRaisesRegex(ValueError, "exceeds the granted"):
            jobs.prepare(planned, self.pool.root, self.root / "too-small.json", threads=1,
                         memory_bytes=128 * MIB, wall_seconds=20)

    def test_full_host_memory_preserves_planning_but_does_not_admit(self):
        task = self.root / "requested-task"
        numerical.prepare_task(self.source, task, POLICY)
        with patch.object(execution, "host_headroom", return_value={
                "threads": 2, "available_memory_bytes": 0, "observed_at": 1.0}):
            report = jobs.preview(task, self.pool.root, threads=1, memory_bytes=512 * MIB, wall_seconds=20)
        self.assertEqual(report["status"], "planned")
        self.assertEqual(report["admission"], "waiting_for_resources")
        self.assertEqual(report["policy"], {**POLICY, 'memory_bytes':512*MIB})
        self.assertEqual(list((self.pool.root/'jobs').iterdir()), [])
        with patch.object(execution, "host_headroom", side_effect=OSError("no observation")), self.assertRaises(OSError):
            jobs.preview(task, self.pool.root, threads=1, memory_bytes=512 * MIB, wall_seconds=20)

    def test_preview_cannot_silently_reduce_an_explicit_allocation(self):
        task = self.root / 'requested-task'
        numerical.prepare_task(self.source, task, POLICY)
        original = numerical.task_inputs(task)
        for host in ({'threads': 1, 'available_memory_bytes': 1024*MIB, 'observed_at': 1.},
                     {'threads': 4, 'available_memory_bytes': 256*MIB, 'observed_at': 1.}):
            with self.subTest(host=host), patch.object(execution, 'host_headroom', return_value=host):
                report = jobs.preview(task, self.pool.root, threads=2, memory_bytes=512*MIB)
                self.assertEqual(report['allocation'], {'threads': 2, 'memory_bytes': 512*MIB, 'wall_seconds': None})
                if host['threads'] < 2:
                    self.assertEqual(report['status'], 'resources_unavailable')
                    self.assertIsNone(report['policy'])
                    self.assertEqual(report['requested_sizes'], POLICY['first_round']['size_plan'])
                else:
                    self.assertEqual(report['status'], 'planned')
                    self.assertEqual(report['admission'], 'waiting_for_resources')
                    self.assertIsNotNone(report['policy'])
        self.assertEqual(numerical.task_inputs(task), original)

    def test_blind_role_can_record_a_review_without_changing_the_numerical_task(self):
        task, receipt, job = self.prepare()
        original = numerical.task_inputs(task)
        worker = self.worker('review-run', task, receipt)
        worker.dispatch('numerical-study.submit', {})
        view = worker.dispatch('numerical-study.inspect', {})
        params = {'action': 'review', 'observed_at': view['last_observation']['observed_at'],
                  'review_after_seconds': 60.,
                  'review_notes': 'Inspected startup observation; no failure reported. Keep the finite control running.'}
        answer = worker.dispatch('numerical-study.control', params)
        self.assertEqual(answer['result']['outcome'], 'applied')
        self.assertEqual(worker.dispatch('numerical-study.control', params), answer)
        self.assertEqual(self.done(job)['last_observation']['state'], 'SUCCEEDED')
        worker.dispatch('numerical-study.collect', {})
        self.finish(worker)
        self.assertEqual(numerical.task_inputs(task), original)

    def test_live_numerical_logs_preserve_all_pages_and_quantitative_progress(self):
        task, receipt, job = self.prepare()
        worker = self.worker('log-review', task, receipt)
        root = self.pool.root/'jobs'/job
        log = root/'logs/0000.log'
        events = [{'plan': 'p0001', 'phase': 'native_solver_progress', 'kernel': 'primme',
                   'matvecs': i, 'candidate_energy': -2., 'candidate_residual_norm': 1./(i+1),
                   'absolute_residual_target': 1e-9} for i in range(1000)]
        raw = b''.join(('numerical-progress '+json.dumps(event)+'\n').encode() for event in events)
        raw += b'numerical p0001: implementation_failure\nRESTRICTED_NATIVE_PATH_CANARY\n'
        partial = b'numerical-progress {"plan":"p0001","phase":"eigensolve_return","returned_count":8,"status":"passed_returned_pair_checks"}'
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

    def test_deferred_job_reconnects_without_automatic_submission_or_changed_input(self):
        task = self.root / "requested-task"
        numerical.prepare_task(self.source, task, POLICY)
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
            initial.dispatch("numerical-study.submit", {})
        original_request = (job_root / "request.json").read_bytes()
        self.assertEqual(self.pool.inspect(job)['last_observation']['state'], 'PREPARED')
        self.assertFalse((job_root / 'result.json').exists())
        self.assertIsNone(initial.dispatch('numerical-study.guide', {})['next'])
        with self.assertRaises(WorkerRefused):
            initial.dispatch('numerical-study.collect', {})
        fresh = self.worker("fresh", planned, receipt)
        self.assertIsNone(fresh.dispatch('numerical-study.guide', {})['next'])
        self.assertFalse((job_root / 'dispatch.json').exists())
        self.assertFalse((job_root / 'reservation.json').exists())
        # Restored headroom permits an explicit submission of the same request.
        with patch.object(execution, "host_headroom", return_value={
                "threads": 2, "available_memory_bytes": 512 * MIB, "observed_at": 3.0}):
            fresh.dispatch("numerical-study.submit", {})
        self.assertEqual(self.done(job)['last_observation']['state'], 'SUCCEEDED')
        view = fresh.dispatch('numerical-study.inspect', {})
        review = fresh.dispatch('numerical-study.control', {'action':'review',
            'observed_at':view['last_observation']['observed_at'],
            'review_notes':'Inspected completed producer stages and resource use; collect original results for scientific analysis.'})
        self.assertEqual(review['result']['outcome'], 'applied')
        collected = fresh.dispatch("numerical-study.collect", {})
        self.assertTrue(collected["computation_collected"])
        self.finish(fresh)
        self.assertEqual((job_root / "request.json").read_bytes(), original_request)
        self.assertFalse(self.pool.inspect(job)["reservation_held"])
        self.assertEqual(list((self.pool.root / "jobs").iterdir()), [job_root])
        self.assertEqual(numerical.task_inputs(task), original)

    def test_history_survives_computation_and_a_subsequent_history_transfer(self):
        task, receipt, job = self.prepare()
        worker = self.worker("first", task, receipt)
        worker.dispatch("numerical-study.submit", {})
        self.done(job)
        worker.dispatch("numerical-study.collect", {})
        first = self.finish(worker)
        physical = worker.numerical_session.document
        history = blind_history(first, physical)
        numerical.validate_history(history, physical)
        task2, receipt2, job2 = self.prepare("next", history=history)
        next_worker = self.worker("next-run", task2, receipt2)
        next_worker.dispatch("numerical-study.submit", {})
        self.done(job2)
        next_worker.dispatch("numerical-study.collect", {})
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
        data["request"]["sha256"] = "0" * 64
        bad = self.root / "bad-receipt.json"
        bad.write_bytes(numerical.encoded(data))
        with self.assertRaises(ValueError):
            self.worker("wrong-receipt", task, bad)
        self.assertEqual(self.pool.inspect(job)["last_observation"]["state"], "PREPARED")
        with patch.object(jobs, "STAGES", [{"id": "different"}]):
            with self.assertRaises(ValueError):
                self.worker("wrong-stage", task, receipt)

    def test_runtime_memory_estimate_overrun_preserves_real_numerical_results(self):
        task, receipt, job = self.prepare(memory=1)
        worker = self.worker("run", task, receipt)
        worker.dispatch("numerical-study.submit", {})
        self.assertEqual(self.done(job)["last_observation"]["state"], "SUCCEEDED")
        observed = worker.dispatch("numerical-study.inspect", {})
        self.assertTrue(observed['last_observation']['budget_exceeded']['memory_bytes'])
        self.assertEqual(observed['budget_policy'], 'planning_only')
        result = worker.dispatch("numerical-study.collect", {})
        self.assertTrue(result["computation_collected"])
        self.assertEqual(len(worker.numerical_session.runs), 2)
        self.finish(worker)

    def test_all_preflight_refusals_remain_unavailable_with_no_analysis(self):
        task, receipt, job = self.prepare(policy={**POLICY, "max_dimension": 1})
        worker = self.worker("run", task, receipt)
        worker.dispatch("numerical-study.submit", {})
        self.done(job)
        worker.dispatch("numerical-study.collect", {})
        self.assertEqual(worker.numerical_session.runs, {})
        self.assertIsNone(worker.dispatch("numerical-study.guide", {})["next"])
        record = json.loads(worker.numerical_session.resources["computation.json"])
        self.assertEqual(len(record["first_round"]["instance_schedule"]), 2)
        with self.assertRaises(WorkerRefused):
            worker.dispatch("numerical-study.analyze", {"observations": "no runs", "limitations": "preflight", "next_questions": "resources"})

    def test_collected_producer_corruption_is_rejected(self):
        task, receipt, job = self.prepare()
        worker = self.worker("run", task, receipt)
        worker.dispatch("numerical-study.submit", {})
        self.done(job)
        worker.dispatch("numerical-study.collect", {})
        self.finish(worker)
        copied = worker.numerical_session.root / "computation"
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
        worker.dispatch("numerical-study.submit", {})
        self.done(job)
        worker.dispatch("numerical-study.collect", {})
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
                ledger["numerical_study"]["execution"][field] = value
                path.write_bytes(numerical.encoded(ledger))
                with self.assertRaises(ValueError):
                    reopen_numerical(worker.run_root, worker.numerical_session.document)
        ledger = json.loads(raw)
        del ledger["numerical_study"]["execution"]
        path.write_bytes(numerical.encoded(ledger))
        with self.assertRaises(ValueError):
            reopen_numerical(worker.run_root, worker.numerical_session.document)
        path.write_bytes(raw)
        self.assertEqual(len(reopen_numerical(worker.run_root, worker.numerical_session.document)["attempts"]), 2)

    def test_collection_retains_the_private_request_and_rejects_loss_or_changes(self):
        task, receipt, job = self.prepare()
        worker = self.worker("run", task, receipt)
        worker.dispatch("numerical-study.submit", {})
        self.done(job)
        original = self.pool.collect(job)
        worker.dispatch("numerical-study.collect", {})
        view = self.finish(worker)
        request_path = worker.numerical_session.root / "computation/execution-request.json"
        raw = request_path.read_bytes()
        self.assertEqual(raw, (original["output_root"].parent / "request.json").read_bytes())
        self.assertEqual(json.loads(raw)["job"], job)
        self.assertEqual(numerical.binding(raw), original["result"]["request"])
        for name in ("execution-request.json", "computation/execution-request.json"):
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
        provenance_path = worker.numerical_session.root / "source-computation.json"
        provenance = json.loads(provenance_path.read_bytes())
        del provenance["execution_request_binding"]
        provenance_path.write_bytes(numerical.encoded(provenance))
        ledger_path = worker.run_root / "worker/ledger.json"
        ledger = json.loads(ledger_path.read_bytes())
        ledger["numerical_study"]["source_computation"].update(numerical.binding(provenance_path.read_bytes()))
        ledger_path.write_bytes(numerical.encoded(ledger))
        with self.assertRaises(ValueError):
            reopen_numerical(worker.run_root, worker.numerical_session.document)

    def test_historical_collection_without_request_copy_remains_readable(self):
        task, receipt, job = self.prepare()
        worker = self.worker("run", task, receipt)
        worker.dispatch("numerical-study.submit", {})
        self.done(job)
        worker.dispatch("numerical-study.collect", {})
        current = self.finish(worker)
        legacy = self.root / "historical-copy"
        shutil.copytree(worker.run_root, legacy)
        provenance_path = legacy / "numerical/source-computation.json"
        provenance = json.loads(provenance_path.read_bytes())
        del provenance["execution_request_binding"]
        provenance_path.write_bytes(numerical.encoded(provenance))
        (legacy / "numerical/computation/execution-request.json").unlink()
        ledger_path = legacy / "worker/ledger.json"
        ledger = json.loads(ledger_path.read_bytes())
        ledger["numerical_study"]["source_computation"].update(numerical.binding(provenance_path.read_bytes()))
        ledger_path.write_bytes(numerical.encoded(ledger))
        physical = worker.numerical_session.document
        old = reopen_numerical(legacy, physical)
        self.assertEqual(old["attempts"], current["attempts"])
        self.assertEqual(old["runs"], current["runs"])
        numerical.validate_history(blind_history(old, physical), physical)
        for field, value in (("request", {"sha256": "0" * 64, "byte_count": 0}),
                             ("collection", None), ("state", "CANCELLED")):
            with self.subTest(field=field):
                changed = deepcopy(ledger)
                changed["numerical_study"]["execution"][field] = value
                ledger_path.write_bytes(numerical.encoded(changed))
                with self.assertRaises(ValueError):
                    reopen_numerical(legacy, physical)

    def test_configured_role_cannot_bypass_the_compute_driver(self):
        task, receipt, job = self.prepare()
        worker = self.worker("run", task, receipt)
        for method, params in [("plan", {"reason": "bypass"}), ("run", {"plan": "p0001"})]:
            with self.assertRaises(WorkerRefused):
                worker.dispatch("numerical-study." + method, params)
        legacy = self.worker("legacy", task)
        with self.assertRaises(WorkerRefused):
            legacy.dispatch("numerical-study.submit", {})

    def test_repeated_control_reuses_the_original_observation_identity(self):
        task, receipt, job = self.prepare()
        worker = self.worker("run", task, receipt)
        view = worker.dispatch("numerical-study.inspect", {})
        args = {"action": "stop", "observed_at": view["last_observation"]["observed_at"]}
        first = worker.dispatch("numerical-study.control", args)
        self.assertEqual(worker.dispatch("numerical-study.control", args), first)
        worker.dispatch("numerical-study.submit", {})
        self.assertEqual(self.done(job)["last_observation"]["state"], "STOPPED")
        self.assertFalse(worker.dispatch("numerical-study.collect", {})["computation_collected"])
        self.assertEqual(len(worker.dispatch("numerical-study.inspect", {})["controls"]), 1)

    def test_completed_collection_is_independent_of_the_installed_runtime(self):
        task, receipt, job = self.prepare()
        initial = self.worker("first", task, receipt)
        initial.dispatch("numerical-study.submit", {})
        self.done(job)
        with patch.object(execution, "_runtime", side_effect=AssertionError("No current runtime lock for completed data")):
            worker = self.worker("later", task, receipt)
            worker.dispatch("numerical-study.collect", {})
            self.finish(worker)


class DirectJobsTest(unittest.TestCase):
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

    def complete(self, plan):
        def done():
            view = self.call("inspect", plan=plan)
            return view if view["last_observation"]["state"] in execution.TERMINAL and not view["reservation_held"] else None
        wait_for(done)
        return self.call("collect", plan=plan)

    def test_two_selected_jobs_reconnect_reuse_states_and_keep_original_bindings(self):
        identities = {}
        for shape in ([1, 2], [1, 1]):
            plan = self.call("plan", shape=shape, reason="Independent physical instance.")
            view = self.call("submit", plan=plan["plan"], memory_bytes=256*MIB)
            identities[plan["plan"]] = (view["job"], view["request"])
            self.assertEqual(view["allocation"]["threads"], 2)
        self.worker = self.new_worker("reconnected")
        for plan, identity in identities.items():
            view = self.call("submit", plan=plan)
            self.assertEqual((view["job"], view["request"]), identity)
            self.assertEqual(self.complete(plan)["status"], "computed")
        from autotqft.realization import dense_reference
        with patch.object(dense_reference, "solve", side_effect=AssertionError("No replacement solve")):
            measured = self.call("measure", plan="p0001", kind="local", qs=[1, 2], factor_indices=[0], pairs=[],
                                 memory_bytes=512*MIB, reason="Reuse a collected frame on selected support.")
        self.assertEqual(measured["status"], "computed")
        self.call("compare_sizes", plans=list(identities), qs=[1, 2], reason="Declared finite family.")
        self.call("analyze", observations="Actual collected experiments.", limitations="No bulk inference.", next_questions="Further sizes.")
        session = self.worker.numerical_session
        reopened = reopen_numerical(self.worker.run_root, session.document)
        numerical.validate_history(blind_history(reopened, session.document), session.document)
        self.assertEqual(len(reopened["jobs"]), 2)
        self.assertEqual(len(reopened["measurements"]), 1)
        # Deliberately corrupt only this disposable collection; original C data stay intact.
        path = session.root / "executions/p0001/execution-request.json"
        request = json.loads(path.read_bytes()); request["threads"] = 99
        path.write_bytes(numerical.encoded(request))
        with self.assertRaisesRegex(ValueError, "Changed research artifact"):
            reopen_numerical(self.worker.run_root, session.document)
        for job, _ in identities.values():
            self.pool.collect(job)

    def test_cancelled_prepared_experiment_is_retained_and_does_not_end_research(self):
        plan = self.call("plan", reason="Exercise an explicit operational nonresult.")
        with patch.object(execution.LocalExecution, "submit", return_value={}):
            view = self.call("submit", plan=plan["plan"])
        self.call("control", plan=plan["plan"], action="cancel", observed_at=view["last_observation"]["observed_at"])
        self.assertEqual(self.complete(plan["plan"])["status"], "unavailable")
        next_plan = self.call("plan", shape=[1, 2], reason="A subsequent independent experiment.")
        self.call("submit", plan=next_plan["plan"])
        self.assertEqual(self.complete(next_plan["plan"])["status"], "computed")
        self.call("analyze", observations="An explicit cancellation and a computed follow-up.", limitations="Cancellation is not physics.", next_questions="Continue numerical research.")
        reopened = reopen_numerical(self.worker.run_root, self.worker.numerical_session.document)
        self.assertEqual([r["status"] for r in reopened["attempts"]], ["unavailable", "computed"])
        numerical.validate_history(blind_history(reopened, self.worker.numerical_session.document), self.worker.numerical_session.document)
        for raw in reopened["files"].values():
            self.assertNotIn(str(self.pool.root).encode(), raw)

    def test_lost_preparation_acknowledgement_recovers_one_original_job(self):
        reason = "One exact experiment with a lost preparation acknowledgement."
        self.call("plan", reason=reason)
        with patch.object(execution.LocalExecution, "submit", return_value={}):
            original = self.call("submit", plan="p0001")
        # Fault after C preparation but before the connection records its reply.
        config = json.loads(self.receipt.read_bytes())
        config["jobs"] = {}
        self.receipt.write_bytes(numerical.encoded(config))
        self.worker = self.new_worker("lost-ack")
        self.call("plan", reason=reason)
        recovered = self.call("submit", plan="p0001")
        self.assertEqual((recovered["job"], recovered["request"]), (original["job"], original["request"]))
        self.assertEqual(self.complete("p0001")["status"], "computed")
        self.assertEqual([p.name for p in (self.pool.root / "jobs").iterdir()], [original["job"]])

    def test_pending_jobs_and_direct_runs_share_the_experiment_budget(self):
        for _ in range(3):
            plan = self.call("plan", reason="A prepared independent control.")
            with patch.object(execution.LocalExecution, "submit", return_value={}):
                self.call("submit", plan=plan["plan"])
        self.call("plan", reason="The fourth, bounded control.")
        self.assertEqual(self.call("run", plan="p0004")["status"], "computed")
        self.call("plan", reason="A request beyond the allocated experiment count.")
        with self.assertRaises(WorkerRefused):
            self.call("run", plan="p0005")
        with self.assertRaises(WorkerRefused):
            self.call("submit", plan="p0005")


if __name__ == "__main__":
    unittest.main()
