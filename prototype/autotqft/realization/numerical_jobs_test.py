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

    def test_resource_preview_prepares_a_fresh_policy_and_preserves_requests(self):
        task = self.root / "requested-task"
        numerical.prepare_task(self.source, task, POLICY)
        original = numerical.task_inputs(task)
        host = {"threads": 1, "available_memory_bytes": 256 * MIB, "observed_at": 1.0}
        with patch.object(execution, "host_headroom", return_value=host):
            report = jobs.preview(task, self.pool.root, threads=2, memory_bytes=512 * MIB, wall_seconds=20)
        self.assertEqual(report["allocation"], {"threads": 1, "memory_bytes": 256 * MIB, "wall_seconds": 20})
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
        self.assertEqual(worker.numerical_session.policy["memory_bytes"], 256 * MIB)
        self.assertNotIn("RESTRICTED_TARGET_CANARY", json.dumps(report))
        with self.assertRaisesRegex(ValueError, "exceeds the granted"):
            jobs.prepare(planned, self.pool.root, self.root / "too-small.json", threads=1,
                         memory_bytes=128 * MIB, wall_seconds=20)

    def test_unavailable_resource_observation_cannot_invent_capacity(self):
        task = self.root / "requested-task"
        numerical.prepare_task(self.source, task, POLICY)
        with patch.object(execution, "host_headroom", return_value={
                "threads": 2, "available_memory_bytes": 0, "observed_at": 1.0}):
            report = jobs.preview(task, self.pool.root, threads=1, memory_bytes=512 * MIB, wall_seconds=20)
        self.assertEqual(report["status"], "resources_unavailable")
        self.assertIsNone(report["policy"])
        self.assertEqual(report["requested_sizes"], POLICY["first_round"]["size_plan"])
        with patch.object(execution, "host_headroom", side_effect=OSError("no observation")), self.assertRaises(OSError):
            jobs.preview(task, self.pool.root, threads=1, memory_bytes=512 * MIB, wall_seconds=20)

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

    def test_runtime_memory_failure_is_not_a_fabricated_numerical_run(self):
        task, receipt, job = self.prepare(memory=1)
        worker = self.worker("run", task, receipt)
        worker.dispatch("numerical-study.submit", {})
        self.assertEqual(self.done(job)["last_observation"]["state"], "MEMORY_LIMIT")
        result = worker.dispatch("numerical-study.collect", {})
        self.assertFalse(result["computation_collected"])
        self.assertEqual(worker.numerical_session.runs, {})
        self.assertIsNone(worker.dispatch("numerical-study.guide", {})["next"])
        with self.assertRaises(WorkerRefused):
            worker.dispatch("numerical-study.analyze", {"observations": "none", "limitations": "no computation", "next_questions": "new allocation"})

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


if __name__ == "__main__":
    unittest.main()
