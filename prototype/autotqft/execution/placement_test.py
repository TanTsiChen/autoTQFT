"""Composed new-submission and delayed-start controls; native qualification is separate."""

from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import time
import unittest
from unittest.mock import patch

from autotqft.execution import pbs, placement
from autotqft.execution import pbs_test
from autotqft.execution.placement_test_support import profile


class PlacementTest(unittest.TestCase):
    setUp = pbs_test.PBSCommandTest.setUp
    tearDown = pbs_test.PBSCommandTest.tearDown
    submit = pbs_test.PBSCommandTest.submit
    calls = pbs_test.PBSCommandTest.calls

    def two_nodes(self):
        settings = profile(self.root, {'default': self.hostname, 'second': 'compute-b'})
        self.cluster = pbs.Cluster(work_root=str(self.root/'jobs'), pbs_bin=str(self.bin),
            compute_host=self.hostname, login_hosts=['login.example.invalid'], walltime_seconds=60,
            **settings)
        (self.root/'vnodes.json').write_text(json.dumps({name: dict(state='free',
            resources_available=dict(host=name, ncpus=64, mem='128gb'))
            for name in (self.hostname, 'compute-b')}))
        (self.root/'defer-command').touch()

    def observations(self, rows, *, startup=False):
        (self.root/('startup-observations.json' if startup else 'observations.json')).write_text(json.dumps(rows))

    def test_every_new_command_observes_and_selects_again_original_reentry_does_not(self):
        self.two_nodes()
        self.observations({'compute-b': {'busy_cpu_cores': 64}})
        first = self.submit(name='first')
        self.assertEqual(json.loads(Path(first, 'request.json').read_text())['compute_host'], self.hostname)
        self.observations({self.hostname: {'busy_cpu_cores': 64}})
        second = self.submit(name='second')
        self.assertEqual(json.loads(Path(second, 'request.json').read_text())['compute_host'], 'compute-b')
        calls = (self.root/'calls.jsonl').read_bytes()
        probes = (self.root/'probes.jsonl').read_bytes()
        self.cluster.observation = None
        self.assertEqual(self.submit(name='first'), first)
        self.assertEqual((self.root/'calls.jsonl').read_bytes(), calls)
        self.assertEqual((self.root/'probes.jsonl').read_bytes(), probes)
        self.assertEqual(sum(row[0] == 'qsub' for row in self.calls()), 2)
        self.assertEqual(sum(row[0] == 'pbsnodes' for row in self.calls()), 2)
        self.assertEqual(len(probes.splitlines()), 4)

    def test_pbs_free_does_not_override_external_computation(self):
        self.cluster.memory_reservation_bytes = 128*1024**3
        for override in ({'other_process_count': 1}, {'host_busy_cpu_cores': 1},
                         {'memory_available_bytes': 1024}, {'memory_pressure': .5}):
            with self.subTest(override=override):
                self.observations({self.hostname: override})
                with self.assertRaises(pbs.PlacementUnavailable) as raised:
                    self.submit(sharing='exclusive')
                row = raised.exception.facts['destinations']['default']
                self.assertEqual(row['native']['status'], 'available')
                self.assertEqual(row['physical']['status'], 'busy')
                self.assertFalse((self.root/'jobs/probe').exists())
        self.observations({})
        self.assertEqual(pbs.inspect(self.cluster, self.submit(sharing='exclusive'))['status'], 'completed')
        self.assertEqual(sum(row[0] == 'qsub' for row in self.calls()), 1)

    def test_unusable_observation_is_not_an_idle_node_and_peers_remain_independent(self):
        self.two_nodes()
        for override in ({'fail': True}, {'hostname': 'wrong-host'},
                         {'observed_at': time.time()-120}, {'started_at': time.time()+60},
                         {'cpu_count': True}, {'memory_available_bytes': float('nan')},
                         {'coverage': None}, {'coverage': []}, {'coverage': 'unavailable'},
                         {'coverage': {'cpu': True, 'memory': True, 'pressure': True}}):
            with self.subTest(override=override):
                self.observations({self.hostname: override})
                report = pbs.observe(self.cluster)
                name = 'case'+str(len(self.calls()))
                job = self.submit(name=name)
                self.assertEqual(json.loads(Path(job, 'request.json').read_text())['compute_host'], 'compute-b')
                retained = json.loads(Path(job, 'placement.json').read_text())
                self.assertEqual(retained['destinations']['default']['physical']['status'], 'unavailable')
                self.assertIn('second', report['destinations'])

    def test_explicit_destination_and_input_locality_cannot_bypass_observation(self):
        self.two_nodes()
        self.observations({self.hostname: {'busy_cpu_cores': 64}})
        for options in ({'destination': 'default'}, {'compute_hosts': [self.hostname]}):
            with self.subTest(options=options), self.assertRaises(pbs.PlacementUnavailable):
                self.submit(**options)
        self.assertFalse(any(row[0] == 'qsub' for row in self.calls()))
        with self.assertRaises(ValueError):
            self.submit(destination='second', compute_hosts=[self.hostname])
        job = self.submit(compute_hosts=['compute-b.example.invalid'])
        self.assertEqual(json.loads(Path(job, 'request.json').read_text())['compute_hosts'], ['compute-b'])

    def test_slow_failed_peer_cannot_age_every_responsive_destination_out_of_use(self):
        self.two_nodes()
        observed = pbs.observe(self.cluster)
        observed['destinations']['second'] = {'status': 'unavailable', 'reason': 'timed out'}
        expired = json.loads(json.dumps(observed))
        expired['native']['observed_at'] -= 60
        refreshed = dict(observed, destinations={'default': observed['destinations']['default']})
        with patch.object(pbs, 'observe', side_effect=[expired, refreshed]) as probe:
            job = self.submit()
        self.assertEqual(probe.call_count, 2)
        self.assertEqual(probe.call_args.kwargs['destinations'], ['default'])
        self.assertEqual(json.loads(Path(job, 'request.json').read_text())['compute_host'], self.hostname)
        self.assertEqual(sum(row[0] == 'qsub' for row in self.calls()), 1)

    def test_observation_refresh_is_bounded_and_cannot_accept_expired_native_capacity(self):
        self.two_nodes()
        observed = pbs.observe(self.cluster)
        observed['native']['observed_at'] -= 60
        with patch.object(pbs, 'observe', return_value=observed) as probe:
            with self.assertRaises(pbs.PlacementUnavailable) as raised:
                self.submit()
        self.assertEqual(probe.call_count, 2)
        self.assertTrue(all(row['native']['status'] == 'unavailable'
                            for row in raised.exception.facts['destinations'].values()))
        self.assertFalse(any(row[0] == 'qsub' for row in self.calls()))

    def test_missing_observation_policy_refuses_new_work_but_reads_original(self):
        job = self.submit()
        self.cluster.observation = None
        self.assertEqual(self.submit(), job)
        self.assertEqual(pbs.inspect(self.cluster, job)['status'], 'completed')
        with self.assertRaises(pbs.PlacementUnavailable):
            self.submit(name='unobserved')
        self.assertFalse((self.root/'jobs/unobserved').exists())

    def test_simultaneous_same_intent_keeps_one_original_submission(self):
        (self.root/'defer-command').touch()
        self.observations({self.hostname: {'delay': .2}})
        def attempt(_):
            try:
                return self.submit()
            except subprocess.CalledProcessError:
                # A winner which has mkdir but not yet published request.json
                # remains an incomplete original, never a second submission.
                return None
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(attempt, range(2)))
        self.assertTrue(any(results))
        self.assertEqual(sum(row[0] == 'qsub' for row in self.calls()), 1)
        self.assertEqual(self.submit(), str(self.root/'jobs/probe'))

    def test_delayed_start_rechecks_before_payload_and_does_not_restart_original(self):
        (self.root/'defer-command').touch()
        code = 'from pathlib import Path; Path("science-started").touch()'
        job = self.submit(code=code)
        self.observations({self.hostname: {'busy_cpu_cores': 64}}, startup=True)
        result = subprocess.run(['sh', str(Path(job, 'run.sh'))], env={
            'PATH': os.defpath, 'PBS_JOBID': '42.server.example.invalid'})
        self.assertEqual(result.returncode, 125)
        self.assertFalse((self.root/'science-started').exists())
        facts = pbs.inspect(self.cluster, job)
        self.assertEqual(facts['startup']['status'], 'busy')
        self.assertIsNone(facts['command_exit']['started_at'])
        original = Path(job, 'startup.json').read_bytes()
        self.observations({}, startup=True)
        self.assertEqual(self.submit(code=code), job)
        self.assertEqual(Path(job, 'startup.json').read_bytes(), original)
        self.assertEqual(sum(row[0] == 'qsub' for row in self.calls()), 1)

    def test_exclusive_native_reservation_covers_all_cpu_pools_on_the_host(self):
        snapshot = {'queue_attributes': {'enabled': True, 'started': True,
                                        'default_chunk': {'main_pool': True}},
                    'server_attributes': {}, 'vnodes': {
                        'owner': {'state': 'free', 'resources_available': {
                            'host': 'compute', 'ncpus': 0, 'mem': '128gb'}},
                        'main': {'state': 'free', 'resources_available': {
                            'host': 'compute', 'ncpus': 32, 'mem': '@owner', 'main_pool': True}},
                        'short': {'state': 'free', 'resources_available': {
                            'host': 'compute', 'ncpus': 4, 'mem': '@owner'}}}}
        check = lambda memory, sharing: placement.native(snapshot, 'compute',
            memory_bytes=memory, threads=3, sharing=sharing)
        self.assertEqual(check(64*1024**3, 'exclusive')['status'], 'busy')
        self.assertEqual(check(128*1024**3, 'exclusive')['status'], 'available')
        snapshot['vnodes']['owner']['resources_assigned'] = {'mem': '1gb'}
        self.assertEqual(check(128*1024**3, 'exclusive')['status'], 'busy')
        self.assertEqual(check(64*1024**3, 'shared')['status'], 'available')

    def test_system_service_exceptions_keep_sibling_and_descendant_work_visible(self):
        proc = self.root/'proc'; proc.mkdir()
        (proc/'self').mkdir(); (proc/'pressure').mkdir()
        (proc/'self/status').write_text('NSpid:\t1\n')
        (proc/'mounts').write_text('proc /proc proc rw 0 0\n')
        (proc/'meminfo').write_text('MemTotal: 1048576 kB\nMemAvailable: 524288 kB\n')
        (proc/'pressure/memory').write_text('some avg10=0.00 avg60=0.00 avg300=0.00 total=0\n')
        own = os.getpid()
        rows = {own: dict(parent=0, start=1, ticks=0, rss=1024, uid=os.getuid(), cgroups=['/session'])}
        for index, group in enumerate(('/services/init.scope', '/services/work.scope',
                                       '/services/init.scope/child'), 1):
            rows[own+index] = dict(parent=0, start=1, ticks=0, rss=1024,
                                  uid=os.getuid(), cgroups=[group])
        with patch.object(placement.sys, 'platform', 'linux'), \
             patch.object(placement.os, 'sched_getaffinity', return_value={0, 1}, create=True), \
             patch.object(placement, '_processes', return_value=(rows, False)), \
             patch.object(placement, '_cpu', side_effect=[{0: (100, 100), 1: (100, 100)},
                                                         {0: (200, 200), 1: (200, 200)}]):
            observed = placement.collect({'sample_seconds': .01,
                'service_cgroups': ['/services/init.scope']}, proc=proc)
        self.assertEqual(observed['other_process_count'], 2)
        self.assertTrue(observed['coverage']['processes'])
        self.assertEqual(observed['memory_available_bytes'], 512*1024**2)

    def test_concurrent_observer_identity_does_not_hide_ordinary_python_or_other_users(self):
        proc = self.root/'proc'; (proc/'self').mkdir(parents=True); (proc/'42').mkdir()
        binary = self.root/'interpreter'; binary.touch()
        (proc/'self/exe').symlink_to(binary); (proc/'42/exe').symlink_to(binary)
        (proc/'uptime').write_text('10.0 0.0\n')
        row = dict(uid=os.getuid(), start=0)
        path = proc/'42/cmdline'
        argv = ['python3', '-I', '-S', '-', 'collect', '{}', placement.OBSERVER_MARKER]
        path.write_bytes(('\0'.join(argv)+'\0').encode())
        self.assertTrue(placement._observer_process(proc, 42, row))
        self.assertFalse(placement._observer_process(proc, 42, dict(row, uid=os.getuid()+1)))
        path.write_bytes(('\0'.join([*argv[:4], 'science.py', *argv[5:]])+'\0').encode())
        self.assertFalse(placement._observer_process(proc, 42, row))
        path.write_bytes(('\0'.join(argv)+'\0').encode()); (proc/'uptime').write_text('31 0\n')
        self.assertFalse(placement._observer_process(proc, 42, row))


if __name__ == '__main__':
    unittest.main()
