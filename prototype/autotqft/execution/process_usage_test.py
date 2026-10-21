"""Process-denominator controls; actual Linux confinement is qualified separately."""

import json
from pathlib import Path
import tempfile
import unittest

from autotqft.execution import command_cost
from autotqft.execution.process_usage import ProcessUsage


class ProcessUsageTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.proc = Path(self.temp.name)
        self.sampler = ProcessUsage(10, proc=self.proc)

    def process(self, pid, parent, start, cpu, rss, *, children=(), thread=None):
        path = self.proc/str(pid)
        path.mkdir(exist_ok=True)
        fields = ['0']*50
        fields[0], fields[1] = 'S', str(parent)
        fields[11], fields[12] = str(cpu), '0'
        fields[13], fields[14] = '99999999', '99999999'  # Waited-child CPU must not be added.
        fields[19], fields[21] = str(start), str(rss)
        (path/'stat').write_text(str(pid)+' (name with ) spaces) '+' '.join(fields))
        task = path/'task'/str(thread or pid)
        task.mkdir(parents=True, exist_ok=True)
        (task/'children').write_text(' '.join(map(str, children)))

    def test_thread_children_reparenting_and_unrelated_work(self):
        self.process(10, 1, 100, 10, 1, children=[20], thread=11)
        self.process(20, 10, 101, 20, 2)
        self.process(30, 1, 102, 99999, 99999)
        self.sampler.sample()
        self.assertEqual(self.sampler.result()['sampled_cpu_seconds'], 30/self.sampler.ticks)
        self.assertEqual(self.sampler.result()['sampled_peak_rss_bytes'], 3*self.sampler.page)
        self.process(10, 1, 100, 30, 1)
        (self.proc/'10/task/11/children').write_text('')
        self.process(20, 1, 101, 40, 2)  # An observed child can change session/parent.
        self.sampler.sample()
        self.assertEqual(self.sampler.result()['sampled_cpu_seconds'], 70/self.sampler.ticks)
        self.assertEqual(self.sampler.result()['observed_processes'], 2)

    def test_rss_sums_each_sweep_not_individual_high_water_marks(self):
        self.process(10, 1, 100, 10, 100, children=[20])
        self.process(20, 10, 101, 20, 1)
        self.sampler.sample()
        self.process(10, 1, 100, 11, 1, children=[20])
        self.process(20, 10, 101, 21, 100)
        self.sampler.sample()
        self.assertEqual(self.sampler.result()['sampled_peak_rss_bytes'], 101*self.sampler.page)

    def test_pid_reuse_does_not_charge_other_commands(self):
        self.process(10, 1, 100, 10, 1, children=[20])
        self.process(20, 10, 101, 20, 2)
        self.sampler.sample()
        self.process(10, 1, 100, 11, 1)
        self.process(20, 1, 200, 99999, 99999)
        self.sampler.sample()
        self.assertEqual(self.sampler.result()['sampled_cpu_seconds'], 31/self.sampler.ticks)
        self.assertEqual(self.sampler.result()['observed_processes'], 2)
        (self.proc/'10/stat').unlink()
        self.sampler.sample()
        self.process(10, 1, 300, 99999, 99999)
        self.sampler.sample()
        self.assertEqual(self.sampler.result()['sampled_cpu_seconds'], 31/self.sampler.ticks)

    def test_unavailable_and_too_short_are_unknown_not_zero(self):
        self.sampler.sample()
        self.assertIsNone(self.sampler.result()['sampled_cpu_seconds'])
        self.assertIsNone(self.sampler.result()['sampled_peak_rss_bytes'])
        self.process(10, 1, 100, 10, 1)
        (self.proc/'10/stat').write_text('broken')
        self.sampler.sample()
        self.assertEqual(self.sampler.result()['read_errors'], 1)
        self.assertIsNone(self.sampler.result()['sampled_cpu_seconds'])

    def test_read_failure_retains_cpu_without_double_count(self):
        self.process(10, 1, 100, 10, 1)
        self.sampler.sample()
        (self.proc/'10/stat').write_text('broken')
        self.sampler.sample()
        self.process(10, 1, 100, 12, 1)
        self.sampler.sample()
        result = self.sampler.result(finished=True)
        self.assertEqual(result['sampled_cpu_seconds'], 12/self.sampler.ticks)
        self.assertEqual(result['observed_processes'], 1)
        for backend in ('local', 'pbs'):
            cost = command_cost(dict(status='completed', process_usage=result), backend=backend)
            self.assertIsNone(cost['measured_cpu_seconds'])
            self.assertEqual(cost['sampled_cpu_seconds'], result['sampled_cpu_seconds'])
            self.assertIn('non-atomic', cost['process_observation']['scope'])

    def test_invalid_optional_counters_do_not_discard_elapsed_or_cpu_slot_time(self):
        for value in (2**4096, True, -1, float('nan'), float('inf'), [], 'bad'):
            result = command_cost(dict(status='completed', request={'threads': 2},
                usage={'elapsed_seconds': 4}, process_usage={
                    'sampled_cpu_seconds': value, 'sampled_peak_rss_bytes': value}), backend='local')
            self.assertEqual(result['cpu_slot_seconds'], 8)
            self.assertTrue(result['elapsed_complete'])
            self.assertIsNone(result['sampled_cpu_seconds'])
            self.assertIsNone(result['sampled_peak_rss_bytes'])
            self.assertIsNone(result['process_observation'])
            json.dumps(result, allow_nan=False)

    def test_nonfinite_optional_metadata_does_not_escape_cost_projection(self):
        for value in (float('nan'), float('inf'), float('-inf'), 10**400):
            result = command_cost(dict(status='completed', request={'threads': 2},
                usage={'elapsed_seconds': 4}, process_usage={
                    'sampled_cpu_seconds': 2.5, 'extra': [{'counter': value}]}), backend='local')
            self.assertEqual(result['cpu_slot_seconds'], 8)
            self.assertIsNone(result['process_observation'])
            json.dumps(result, allow_nan=False)


if __name__ == '__main__':
    unittest.main()
