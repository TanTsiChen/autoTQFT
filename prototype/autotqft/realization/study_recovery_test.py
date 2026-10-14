"""Public entry retirement and actual original-job recovery, without inference."""

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from autotqft.dshworker import Worker, WorkerRefused
from autotqft.realization import numerical_execution, numerical_program, study_handoff
from autotqft.realization import numerical_jobs_test


class StudyRecoveryTest(unittest.TestCase):
    def test_fresh_worker_refuses_before_writing_and_cli_has_no_preparation(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for absent in (None, ''):
                with self.subTest(context=absent), self.assertRaisesRegex(WorkerRefused, 'Fresh Study research is retired'):
                    Worker(root/'run', 'numerical-study', numerical_task=root/'task', numerical_context=absent)
            self.assertEqual(list(root.iterdir()), [])
            result = subprocess.run([sys.executable, '-B', '-m',
                'autotqft.realization.numerical_program', '--model', 'model.json',
                '--output', str(root/'task')], capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            self.assertIn('Only retained execute/execute-measurement stages', result.stderr)
            self.assertEqual(list(root.iterdir()), [])

    def test_recover_mixed_checkpoint_without_reopening_the_retired_producer(self):
        fixture = numerical_jobs_test.JobsTest()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        self.addCleanup(fixture.tearDown)
        task, receipt, solved = fixture.prepare('original', memory=512*1024**2)
        original = fixture.worker('original', task, receipt)
        self.addCleanup(original.close)
        fixture.checkpoint_call(original, 'submit', job=solved)
        fixture.done(solved)
        fixture.checkpoint_call(original, 'collect', job=solved)
        request = {'experiment_id': 'p0001', 'kind': 'entanglement', 'regions': [[0]],
                   'qs': [1], 'reason': 'Original accepted measurement.'}
        with patch.object(numerical_execution.LocalExecution, 'submit', return_value=None):
            pending = fixture.checkpoint_call(original, 'submit', measurement=request)['job']
        fixture.job_ids.append(pending)
        original.checkpoint()
        archived = fixture.root/'archive'
        study_handoff.export_numerical(original.run_root, archived,
            original.numerical_session.document, stage='research')
        original.close()
        retained_input = {p.name: p.read_bytes() for p in task.iterdir()}
        retired = fixture.pool.root/'jobs'/solved
        shutil.move(retired, fixture.root/'retired-producer')
        fixture.job_ids.remove(solved)

        resumed = Worker(fixture.root/'recovered', 'numerical-study', numerical_task=task,
                         numerical_execution=receipt, numerical_context=archived)
        self.addCleanup(resumed.close)
        exposed = {v['name'] for v in resumed.hello({})['programs'][0]['verbs']}
        self.assertTrue({'inspect', 'progress', 'submit', 'collect', 'analyze'} <= exposed)
        self.assertTrue({'create_experiment', 'run', 'measure', 'estimate_measurement'}.isdisjoint(exposed))
        for verb, params in [('create_experiment', {'reason': 'New work'}),
                             ('run', {'experiment_id': 'p0001'}),
                             ('submit', {'experiment_id': 'p0001'}),
                             ('measure', request)]:
            with self.subTest(verb=verb), self.assertRaises(WorkerRefused):
                resumed.dispatch('numerical-study.'+verb, params)
        self.assertEqual(resumed.dispatch('numerical-study.describe', {})['role'], 'numerical_recovery')
        fixture.checkpoint_call(resumed, 'submit', job=pending)
        fixture.done(pending)
        measurement = fixture.checkpoint_call(resumed, 'collect', job=pending)
        self.assertEqual(measurement['status'], 'computed')
        first = resumed.numerical_session.resources[measurement['measurement']['resource']]
        fixture.checkpoint_call(resumed, 'collect', job=pending)
        self.assertEqual(resumed.numerical_session.resources[measurement['measurement']['resource']], first)
        fixture.finish(resumed)
        resumed.close()
        reopened = study_handoff.reopen_numerical(resumed.run_root,
            json.loads(retained_input['model.json']))
        self.assertEqual(len(reopened['runs']), 1)
        self.assertEqual(len(reopened['measurements']), 1)
        self.assertEqual(len(reopened['jobs']), 2)
        self.assertFalse(retired.exists())
        self.assertEqual({p.name: p.read_bytes() for p in task.iterdir()}, retained_input)


if __name__ == '__main__':
    unittest.main()
