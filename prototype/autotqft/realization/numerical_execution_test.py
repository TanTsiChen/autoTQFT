"""Actual local-backend lifetime, allocation, control and numerical handoff checks."""

import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch
import uuid

from autotqft.realization import numerical_execution as execution


REPO = Path(__file__).resolve().parents[3]
MIB = 1024 ** 2


def wait_for(predicate, seconds=20):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        value = predicate()
        if value:
            return value
        time.sleep(.1)
    raise AssertionError("The bounded backend control did not reach its expected state.")


class ExecutionTest(unittest.TestCase):
    def setUp(self):
        parent = os.environ.get("AUTOTQFT_C_TEST_OUTPUT")
        self.root = Path(tempfile.mkdtemp(prefix=self._testMethodName + "-", dir=parent)).resolve()
        if parent is None:
            self.addCleanup(lambda: __import__("shutil").rmtree(self.root))
        self.pool = execution.LocalExecution.create(self.root / "pool", threads=2, memory_bytes=1024 * MIB)
        self.source = self.root / "source"
        self.source.mkdir()
        self.jobs = []

    def tearDown(self):
        for job in self.jobs:
            view = self.pool.inspect(job, log_bytes=0)
            if view["backend"] == "running":
                self.intervene(job, "cancel")
                try:
                    self.done(job)
                except AssertionError:
                    # Only this test's dedicated backend is eligible for fault cleanup.
                    subprocess.run([self.pool.config["tmux"], "kill-session", "-t", "=" + job],
                                   capture_output=True, timeout=5)
            subprocess.run([self.pool.config["tmux"], "kill-session", "-t", "=" + job],
                           capture_output=True, timeout=5)

    def prepare(self, code="from pathlib import Path\nPath('answer').write_text('ok')\n", *,
                stages=None, threads=1, memory=256 * MIB, wall=15):
        name = uuid.uuid4().hex + ".py"
        (self.source / name).write_text(code)
        if stages is None:
            stages = [{"id": "calculate", "argv": ["python", "../source/" + name],
                       "required_outputs": ["answer"]}]
        request = self.pool.prepare(source_root=self.source, source_paths=[name], inputs={}, stages=stages,
                                    threads=threads, memory_bytes=memory, wall_seconds=wall)
        self.jobs.append(request["job"])
        return request["job"]

    def done(self, job):
        def ready():
            view = self.pool.reconcile(job)
            state = view["last_observation"]["state"]
            return view if state in execution.TERMINAL and not view["reservation_held"] else None
        return wait_for(ready)

    def work(self, job):
        return self.pool._job(job) / "work"

    def intervene(self, job, action, identity=None):
        view = self.pool.inspect(job, log_bytes=0)
        return self.pool.control(job, control_id=identity or uuid.uuid4().hex, action=action,
                                 expected_request=view["request"],
                                 observed_at=view["last_observation"]["observed_at"])

    def test_submitter_death_clean_environment_and_dependent_stages(self):
        first = """import os,time,json
from pathlib import Path
assert not any(k in os.environ for k in ('HOME','CODEX_HOME','OPENAI_API_KEY','HTTPS_PROXY','AUTOTQFT_NUMERICAL_TASK'))
assert all(os.environ[k]=='1' for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS'))
Path('entered').write_text('one invocation')
print('first stage entered',flush=True)
time.sleep(.8)
Path('answer').write_text('provider-independent')
"""
        first_name = "first.py"
        (self.source / first_name).write_text(first)
        stages = [{"id": "first", "argv": ["python", "../source/first.py"], "required_outputs": ["answer"]},
                  {"id": "dependent", "argv": ["python", "-c", "from pathlib import Path; assert Path('answer').read_text()=='provider-independent'; Path('dependent').write_text('checked')"],
                   "required_outputs": ["dependent"]}]
        request = self.pool.prepare(source_root=self.source, source_paths=[first_name], inputs={}, stages=stages,
                                    threads=1, memory_bytes=256 * MIB, wall_seconds=15)
        job = request["job"]
        self.jobs.append(job)
        # A real disposable client is killed after admission without returning an acknowledgement.
        client = "from autotqft.realization.numerical_execution import LocalExecution; import os,signal,sys; LocalExecution(sys.argv[1]).submit(sys.argv[2]); os.kill(os.getpid(),signal.SIGKILL)"
        result = subprocess.run([sys.executable, "-B", "-c", client, str(self.pool.root), job],
                                env={**os.environ, "PYTHONPATH": str(REPO / "prototype"),
                                     "OPENAI_API_KEY": "TEST_ONLY",
                                     "HTTPS_PROXY": "https://provider-unavailable.invalid"},
                                capture_output=True, timeout=15)
        self.assertEqual(result.returncode, -signal.SIGKILL, result.stderr.decode())
        self.pool.submit(job)
        self.assertEqual(self.done(job)["last_observation"]["state"], "SUCCEEDED")
        first_collect = self.pool.collect(job)
        second_collect = execution.LocalExecution(self.pool.root).collect(job)
        self.assertEqual(first_collect, second_collect)
        self.assertEqual([r["id"] for r in first_collect["result"]["stages"]], ["first", "dependent"])
        self.assertEqual(self.work(job).joinpath("dependent").read_text(), "checked")
        before = (self.pool._job(job) / "started.json").read_bytes()
        self.pool.submit(job)
        self.assertEqual(before, (self.pool._job(job) / "started.json").read_bytes())

    def test_actual_launch_acknowledgement_loss_does_not_redispatch(self):
        job = self.prepare()
        original = subprocess.run
        launches = []
        def lose(argv, **kwargs):
            result = original(argv, **kwargs)
            if "new-session" in argv:
                launches.append(argv)
                raise subprocess.TimeoutExpired(argv, 5)
            return result
        with patch.object(execution.subprocess, "run", side_effect=lose):
            self.pool.submit(job)
            self.pool.submit(job)
        self.assertEqual(len(launches), 1)
        self.assertEqual(self.done(job)["last_observation"]["state"], "SUCCEEDED")

    def test_unknown_dispatch_is_not_retried_or_released_from_empty_backend_query(self):
        job = self.prepare()
        original = subprocess.run
        launches = []
        def absent(argv, **kwargs):
            if "new-session" in argv:
                launches.append(argv)
                raise subprocess.TimeoutExpired(argv, 5)
            return original(argv, **kwargs)
        with patch.object(execution.subprocess, "run", side_effect=absent):
            self.pool.submit(job)
            view = self.pool.submit(job)
        self.assertEqual(len(launches), 1)
        self.assertEqual(view["last_observation"]["state"], "SUBMISSION_UNKNOWN")
        self.assertTrue(view["reservation_held"])
        with self.assertRaises(ValueError):
            self.pool.collect(job)

    def test_failed_poll_preserves_observation_and_reservation(self):
        job = self.prepare("import time\nfrom pathlib import Path\nPath('entered').touch()\ntime.sleep(2)\nPath('answer').touch()")
        self.pool.submit(job)
        wait_for(lambda: (self.work(job) / "entered").exists())
        original = execution._read
        observed = []
        def capture(path):
            value = original(path)
            if path.name == "state.json":
                observed.append(value)
            return value
        with patch.object(execution, "_read", side_effect=capture), \
                patch.object(execution, "_backend", side_effect=OSError("unavailable observation")):
            view = self.pool.inspect(job)
        self.assertEqual(view["observation"], "unavailable")
        self.assertEqual(view["last_observation"], observed[0])
        self.assertTrue(view["reservation_held"])
        self.assertEqual(self.done(job)["last_observation"]["state"], "SUCCEEDED")

    def test_intermediate_progress_is_readable_without_a_live_log_consumer(self):
        job = self.prepare("import time\nfrom pathlib import Path\nprint('stage diagnostic',flush=True)\ntime.sleep(1)\nPath('answer').touch()")
        self.pool.submit(job)
        view = wait_for(lambda: (v if 'stage diagnostic' in v['log_tail'] else None)
                        if (v := self.pool.inspect(job)) else None)
        self.assertEqual(view['last_observation']['state'], 'RUNNING')
        self.assertEqual(view['last_observation']['stage'], 'calculate')
        self.assertEqual(view['last_observation']['completed_stages'], 0)
        self.assertEqual(view['allocation']['threads'], 1)
        self.assertGreater(view['last_observation']['sampled_rss_bytes'], 0)
        (self.root / 'intermediate-observation.json').write_bytes(execution._encoded(view))
        self.assertEqual(self.done(job)['last_observation']['state'], 'SUCCEEDED')

    def test_dispatch_transition_during_backend_poll_keeps_fresh_stage_observation(self):
        job = self.prepare()
        directory = self.pool._job(job)
        def transition(*args):
            state = execution._read(directory / "state.json")
            state.update(state="RUNNING", stage="calculate", completed_stages=0,
                         sampled_rss_bytes=1024, observed_at=time.time())
            execution._write(directory / "state.json", state, replace=True)
            (directory / "logs" / "0000.log").write_text("stage diagnostic\n")
            return "running"
        with patch.object(execution, "_backend", side_effect=transition):
            view = self.pool.inspect(job)
        self.assertIn("stage diagnostic", view["log_tail"])
        self.assertEqual(view["last_observation"]["state"], "RUNNING")
        self.assertEqual(view["last_observation"]["stage"], "calculate")

    def test_lost_compute_driver_remains_unresolved_and_holds_capacity(self):
        job = self.prepare("import time\nfrom pathlib import Path\nPath('entered').touch()\ntime.sleep(30)")
        self.pool.submit(job)
        wait_for(lambda: (self.work(job) / 'entered').exists())
        state = self.pool.inspect(job)['last_observation']
        try:
            os.kill(state['driver_pid'], signal.SIGKILL)
            view = wait_for(lambda: (v if v['backend'] != 'running' else None)
                            if (v := self.pool.reconcile(job)) else None)
            self.assertEqual(view['last_observation']['state'], 'EXECUTION_UNRESOLVED')
            self.assertTrue(view['reservation_held'])
            reservation = (self.pool._job(job) / 'reservation.json').read_bytes()
            with patch.object(execution, 'host_headroom', return_value={
                    'threads': 2, 'available_memory_bytes': 1024 * MIB, 'observed_at': 1.0}):
                resources = self.pool.resources()
            self.assertEqual(resources['reserved'], {'threads': 1, 'memory_bytes': 256 * MIB})
            self.assertEqual(resources['available'], {'threads': 1, 'memory_bytes': 768 * MIB})
            self.assertEqual((self.pool._job(job) / 'reservation.json').read_bytes(), reservation)
            self.assertFalse((self.pool._job(job) / 'released.json').exists())
            with self.assertRaises(ValueError):
                self.pool.collect(job)
            self.assertTrue(self.pool.submit(job)['reservation_held'])
        finally:
            # Fault cleanup is explicit and restricted to this disposable stage.
            try:
                os.killpg(state['stage_process_group'], signal.SIGKILL)
            except ProcessLookupError:
                pass
            wait_for(lambda: not any(g == state['stage_process_group'] for _, g, _ in execution._processes()))

    def test_concurrent_admission_counts_threads_and_releases_after_exit(self):
        from concurrent.futures import ThreadPoolExecutor
        jobs = [self.prepare("import time\nfrom pathlib import Path\ntime.sleep(1.5)\nPath('answer').touch()", threads=2)
                for _ in range(2)]
        with ThreadPoolExecutor(2) as clients:
            views = list(clients.map(self.pool.submit, jobs))
        self.assertEqual(sum(v["reservation_held"] for v in views), 1)
        states = [self.done(job)["last_observation"]["state"] for job in jobs]
        self.assertCountEqual(states, ["SUCCEEDED", "RESOURCE_REFUSED"])
        subsequent = self.prepare(threads=2)
        self.pool.submit(subsequent)
        self.assertEqual(self.done(subsequent)["last_observation"]["state"], "SUCCEEDED")

    def test_memory_reservation_and_fresh_host_headroom_are_independent(self):
        job = self.prepare(memory=1025 * MIB)
        self.assertEqual(self.pool.submit(job)["last_observation"]["state"], "RESOURCE_REFUSED")
        second = self.prepare()
        with patch.object(execution, "host_headroom", return_value={"threads": 8, "available_memory_bytes": 1,
                                                                  "observed_at": time.time()}):
            self.assertEqual(self.pool.submit(second)["last_observation"]["state"], "RESOURCE_REFUSED")
        self.assertFalse((self.pool._job(second) / "dispatch.json").exists())

    def test_safe_stop_and_lost_control_acknowledgement(self):
        stages = [{"id": "first", "argv": ["python", "-c", "from pathlib import Path; import time; Path('entered').touch(); time.sleep(1); Path('answer').touch()"],
                   "required_outputs": ["answer"]},
                  {"id": "second", "argv": ["python", "-c", "from pathlib import Path; Path('forbidden').touch()"],
                   "required_outputs": ["forbidden"]}]
        job = self.prepare(stages=stages)
        self.pool.submit(job)
        wait_for(lambda: (self.work(job) / "entered").exists())
        view = self.pool.inspect(job)
        kwargs = {"control_id": uuid.uuid4().hex, "action": "stop", "expected_request": view["request"],
                  "observed_at": view["last_observation"]["observed_at"]}
        self.pool.control(job, **kwargs)  # The first acknowledgement is deliberately discarded.
        self.pool.control(job, **kwargs)
        state = self.done(job)
        self.assertEqual(state["last_observation"]["state"], "STOPPED")
        self.assertTrue((self.work(job) / "answer").exists())
        self.assertFalse((self.work(job) / "forbidden").exists())
        self.assertEqual(state["controls"][0]["result"]["outcome"], "applied")
        self.assertEqual(state["controls"][0]["acceptance"]["outcome"], "accepted")
        self.assertEqual(state["controls"][0]["result"]["safe_point"], "stage_boundary")
        self.assertEqual(len(state["controls"]), 1)
        self.assertEqual(self.pool.collect(job)["result"]["state"], "STOPPED")
        with self.assertRaises(ValueError):
            self.pool.control(job, **{**kwargs, "action": "cancel"})

    def test_existing_reservations_are_charged_against_fresh_headroom(self):
        running = self.prepare("import time\nfrom pathlib import Path\nPath('entered').touch()\ntime.sleep(1.5)\nPath('answer').touch()")
        self.pool.submit(running)
        wait_for(lambda: (self.work(running) / 'entered').exists())
        # Each request fits alone; outstanding promises exhaust the new host observation.
        for threads, memory in ((8, 384 * MIB), (1, 1024 * MIB)):
            second = self.prepare()
            with patch.object(execution, 'host_headroom', return_value={
                    'threads': threads, 'available_memory_bytes': memory, 'observed_at': time.time()}):
                self.assertEqual(self.pool.submit(second)['last_observation']['state'], 'RESOURCE_REFUSED')
            self.assertFalse((self.pool._job(second) / 'dispatch.json').exists())
        self.assertEqual(self.done(running)['last_observation']['state'], 'SUCCEEDED')

    def test_cancel_stops_descendants_and_does_not_claim_a_checkpoint(self):
        job = self.prepare("""import subprocess,sys,time
from pathlib import Path
child=subprocess.Popen([sys.executable,'-c','import time;time.sleep(30)'])
Path('child').write_text(str(child.pid))
while True: time.sleep(.1)
""")
        self.pool.submit(job)
        wait_for(lambda: (self.work(job) / "child").exists())
        child = int((self.work(job) / "child").read_text())
        self.intervene(job, "cancel")
        view = self.done(job)
        self.assertEqual(view["last_observation"]["state"], "CANCELLED")
        self.assertNotIn(child, [pid for pid, _, _ in execution._processes()])
        self.assertFalse(view["reservation_held"])
        self.assertEqual(self.pool.collect(job)["result"]["state"], "CANCELLED")

    def test_unsupported_changes_and_wrong_configuration_are_rejected(self):
        job = self.prepare()
        answer = self.intervene(job, "change_threads")
        self.assertEqual(answer["result"]["outcome"], "rejected")
        with self.assertRaises(ValueError):
            self.pool.control(job, control_id=uuid.uuid4().hex, action="cancel", expected_request={}, observed_at=0)
        self.pool.submit(job)
        self.assertEqual(self.done(job)["last_observation"]["state"], "SUCCEEDED")

    def test_operational_timeout_and_memory_stop(self):
        for code, memory, wall, outcome in [
            ("import time;time.sleep(30)", 256 * MIB, .5, "TIMEOUT"),
            ("import time; payload=bytearray(80*1024**2);time.sleep(30)", 48 * MIB, 10, "MEMORY_LIMIT")]:
            with self.subTest(outcome=outcome):
                job = self.prepare(code, memory=memory, wall=wall)
                self.pool.submit(job)
                self.assertEqual(self.done(job)["last_observation"]["state"], outcome)
                result = self.pool.collect(job)["result"]
                self.assertTrue(result["processes_stopped"])
                self.assertNotEqual(result["state"], "SUCCEEDED")

    def test_failure_and_missing_outputs_remain_failures(self):
        for code, outcome in [("raise RuntimeError('controlled failure')", "FAILED"), ("pass", "OUTPUT_INVALID")]:
            with self.subTest(outcome=outcome):
                job = self.prepare(code)
                self.pool.submit(job)
                self.assertEqual(self.done(job)["last_observation"]["state"], outcome)
                self.assertEqual(self.pool.collect(job)["result"]["state"], outcome)

    def test_orphaned_group_is_stopped_before_release(self):
        job = self.prepare("""import subprocess,sys
from pathlib import Path
subprocess.Popen([sys.executable,'-c','import time; time.sleep(30)'])
Path('answer').touch()
""")
        self.pool.submit(job)
        self.assertEqual(self.done(job)["last_observation"]["state"], "FAILED")

    def test_input_and_output_corruption_never_reopen_as_success(self):
        changed = self.prepare()
        frozen = self.pool._job(changed) / "source" / "driver.py"
        frozen.chmod(0o644)
        frozen.write_bytes(frozen.read_bytes() + b"\n# changed\n")
        with self.assertRaises(ValueError):
            self.pool.submit(changed)
        self.assertFalse((self.pool._job(changed) / "reservation.json").exists())
        job = self.prepare()
        self.pool.submit(job)
        self.done(job)
        self.work(job).joinpath("answer").write_text("corrupt")
        with self.assertRaises(ValueError):
            self.pool.collect(job)
        for relative in ('source/driver.py', 'request.json', 'result.json'):
            with self.subTest(changed=relative):
                completed = self.prepare()
                self.pool.submit(completed)
                self.done(completed)
                path = self.pool._job(completed) / relative
                path.chmod(0o644)
                path.write_bytes(path.read_bytes() + b'\n')
                with self.assertRaises(ValueError):
                    self.pool.collect(completed)

    def test_unsafe_paths_and_unbounded_requests_are_rejected(self):
        with self.assertRaises(ValueError):
            self.prepare(stages=[{"id": "bad", "argv": ["python", "-c", "pass"], "required_outputs": ["../escape"]}])
        with self.assertRaises(ValueError):
            self.prepare(threads=True)
        with self.assertRaises(ValueError):
            self.prepare(wall=float("inf"))
        with self.assertRaises(ValueError):
            self.pool.inspect("../outside")

    def test_real_first_round_uses_unchanged_numerical_writers_and_readers(self):
        from autotqft.realization import numerical_program as numerical, first_round
        from autotqft.realization.first_round_test import two_spins
        from autotqft.realization.study_handoff import reopen_numerical
        from autotqft.realization.numerical_input import prepare_numerical_input
        document = two_spins()
        source = self.root / "physical.json"
        source.write_bytes(numerical.encoded(document))
        policy = {"max_dimension": 16, "max_cells": 2, "max_runs": 2, "quality_tolerance": 1e-9,
                  "first_round": {**first_round.DEFAULT, "size_plan": [
                      {"shape": [1, 1], "role": "smoke"}, {"shape": [2, 1], "role": "spectrum"}]}}
        task = self.root / "task"
        numerical.prepare_task(source, task, policy)
        check = """import json,numpy as np
from pathlib import Path
from autotqft.realization.dense_reference import validate_eigensystem
ledger=json.loads(Path('study/worker/ledger.json').read_bytes())['numerical_study']
assert ledger['analysis'] is not None and len(ledger['runs'])==2
for record in ledger['runs']:
 assert record['status']=='computed'
 with np.load(Path('study/numerical')/record['arrays']['resource']) as data:
  validate_eigensystem(data['hamiltonian'],data['energies'],data['states'],tolerance=1e-9)
Path('checked.json').write_text(json.dumps({'checked_runs':2}))
"""
        stages = [{"id": "study", "argv": ["python", "-B", "-m", "autotqft.realization.first_round", "--task", "../input", "--output", "study"],
                   "required_outputs": ["study/worker/ledger.json", "study/numerical/analysis.json", "study/numerical/first-round.json"]},
                  {"id": "quality_readback", "argv": ["python", "-B", "-c", check], "required_outputs": ["checked.json"]}]
        request = self.pool.prepare(source_root=REPO, source_paths=execution.first_round_sources(REPO),
                                    inputs={p.name: p.read_bytes() for p in task.iterdir()}, stages=stages,
                                    threads=1, memory_bytes=512 * MIB, wall_seconds=30)
        job = request["job"]
        self.jobs.append(job)
        self.pool.submit(job)
        state = self.done(job)
        self.assertEqual(state["last_observation"]["state"], "SUCCEEDED", state)
        collection = self.pool.collect(job)
        run = collection["output_root"] / "study"
        before = execution._inventory(run)
        reopened = reopen_numerical(run, prepare_numerical_input(document))
        self.assertEqual([r["status"] for r in reopened["attempts"]], ["computed", "computed"])
        self.assertEqual(before, execution._inventory(run))
        self.assertEqual(reopened, reopen_numerical(run, prepare_numerical_input(document)))
        report = json.loads((run / "numerical/first-round.json").read_bytes())
        self.assertEqual(report["size_comparison"]["scaling_assessment"], "not_performed")
        self.assertEqual(collection, self.pool.collect(job))

    def test_numerical_preflight_refusal_is_preserved_without_successful_analysis(self):
        from autotqft.realization import numerical_program as numerical, first_round
        from autotqft.realization.first_round_test import two_spins
        from autotqft.realization.study_handoff import reopen_numerical
        from autotqft.realization.numerical_input import prepare_numerical_input
        document = two_spins()
        source = self.root / 'physical.json'
        source.write_bytes(numerical.encoded(document))
        task = self.root / 'task'
        numerical.prepare_task(source, task, {
            'max_dimension': 1, 'max_cells': 1, 'max_runs': 1, 'quality_tolerance': 1e-9,
            'first_round': {**first_round.DEFAULT, 'size_plan': [{'shape': [1, 1], 'role': 'smoke'}]}})
        stages = [{'id': 'study', 'argv': ['python', '-B', '-m', 'autotqft.realization.first_round',
                                         '--task', '../input', '--output', 'study'],
                   'required_outputs': ['study/worker/ledger.json', 'study/numerical/analysis.json']}]
        job = self.pool.prepare(source_root=REPO, source_paths=execution.first_round_sources(REPO),
                                inputs={p.name: p.read_bytes() for p in task.iterdir()}, stages=stages,
                                threads=1, memory_bytes=512 * MIB, wall_seconds=30)['job']
        self.jobs.append(job)
        self.pool.submit(job)
        self.assertEqual(self.done(job)['last_observation']['state'], 'OUTPUT_INVALID')
        collected = self.pool.collect(job)
        self.assertEqual(collected['result']['stages'][0]['returncode'], 0)
        run = collected['output_root'] / 'study'
        refusal = json.loads((run / 'numerical/first-round-unavailable.json').read_bytes())
        self.assertEqual(refusal['attempts'], [])
        self.assertEqual([row['availability'] for row in refusal['instance_schedule']], ['dimension_budget_exceeded'])
        with self.assertRaises(ValueError):
            reopen_numerical(run, prepare_numerical_input(document))
        self.assertTrue(collected['scientific_authority'].startswith('none;'))


if __name__ == "__main__":
    unittest.main()
