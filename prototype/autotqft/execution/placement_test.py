"""Composed new-submission and delayed-start controls; native qualification is separate."""

from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import pwd
import shlex
import subprocess
import sys
import threading
import time
import unittest
from unittest.mock import patch

from autotqft.execution import pbs, placement
from autotqft.execution import pbs_test
from autotqft.execution.placement_test_support import profile, collecting_observer


class PlacementTest(unittest.TestCase):
    setUp = pbs_test.PBSCommandTest.setUp
    tearDown = pbs_test.PBSCommandTest.tearDown
    submit = pbs_test.PBSCommandTest.submit
    calls = pbs_test.PBSCommandTest.calls

    def test_custom_observer_executes_literal_installation_paths(self):
        settings = placement.policy({})
        original = os.environ.get(placement.OBSERVER_COMMAND)
        for name in ('plain', 'release=1', 'release = 1; echo unused'):
            with self.subTest(name=name):
                directory = self.root/name
                directory.mkdir()
                observer = directory/'observer'
                observer.write_text('#!'+sys.executable+'\n'
                    'import json, os, sys\n'
                    'print(json.dumps({"argv": sys.argv, "context": json.loads(os.environ['+
                    repr(placement.OBSERVER_COMMAND)+'])}))\n')
                observer.chmod(0o700)
                command = placement.collector_command({'observer': [str(observer)]}, settings, sys.executable)
                result = subprocess.run(command, text=True, capture_output=True, check=True)
                record = json.loads(result.stdout)
                self.assertEqual(record['argv'], [str(observer), json.dumps(settings)])
                self.assertEqual(record['context'], record['argv'])
        self.assertEqual(os.environ.get(placement.OBSERVER_COMMAND), original)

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

    def dual_role_profile(self):
        settings = profile(self.root)
        settings['sharing_modes'] = ['shared']
        settings['observation'].update(cpu_headroom_cores=8, memory_headroom_bytes=1024**3)
        settings['destinations']['default']['allow_login_compute'] = True
        return dict(work_root=str(self.root/'jobs'), pbs_bin=str(self.bin),
                    login_hosts=[self.hostname], walltime_seconds=60, **settings)

    def test_dual_role_host_requires_explicit_bounded_shared_authorization(self):
        arguments = self.dual_role_profile()
        for grant in (False, 'true', 1, None):
            arguments['destinations']['default']['allow_login_compute'] = grant
            with self.subTest(grant=grant), self.assertRaises(ValueError):
                pbs.Cluster(**arguments)
        arguments['destinations']['default']['allow_login_compute'] = True
        for change in ({'sharing_modes': ['shared', 'exclusive']}, {'observation': None},
                       {'observation': {'memory_headroom_bytes': 1024**3}},
                       {'observation': {'cpu_headroom_cores': 8}}):
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, 'headroom'):
                pbs.Cluster(**dict(arguments, **change))
        self.assertFalse((self.root/'calls.jsonl').exists())
        self.assertFalse((self.root/'probes.jsonl').exists())

    def test_dual_role_shared_submission_keeps_demand_and_original(self):
        self.cluster = pbs.Cluster(**self.dual_role_profile())
        job = self.submit()
        result = pbs.inspect(self.cluster, job)
        self.assertEqual(result['status'], 'completed')
        self.assertEqual(result['startup']['status'], 'available')
        request = json.loads(Path(job, 'request.json').read_bytes())
        self.assertEqual(request['memory_bytes'], 1025)
        self.assertEqual(request['memory_reservation_bytes'], 1025)
        self.assertEqual(request['threads'], 3)
        original = Path(job, 'request.json').read_bytes()
        calls = (self.root/'calls.jsonl').read_bytes()
        self.assertEqual(self.submit(), job)
        self.assertEqual(self.submit(compute_hosts=[self.hostname]), job)
        self.assertEqual(Path(job, 'request.json').read_bytes(), original)
        self.assertEqual((self.root/'calls.jsonl').read_bytes(), calls)
        explicit = self.submit(name='explicit', compute_hosts=[self.hostname])
        self.assertEqual(pbs.inspect(self.cluster, explicit)['status'], 'completed')

    def test_dual_role_mixed_destinations_keep_explicit_authorization(self):
        arguments = self.dual_role_profile()
        arguments['login_hosts'].append('ungranted-login.example.invalid')
        arguments['destinations'].update(profile(self.root, {'second': 'compute-b'})['destinations'])
        self.cluster = pbs.Cluster(**arguments)
        (self.root/'defer-command').touch()
        hosts = [self.hostname, 'compute-b']
        job = self.submit(compute_hosts=hosts, destination='default')
        request = json.loads(Path(job, 'request.json').read_bytes())
        self.assertEqual(request['compute_hosts'], sorted(hosts))
        self.assertEqual(self.submit(compute_hosts=hosts, destination='default'), job)
        with self.assertRaisesRegex(ValueError, 'among the authorized'):
            self.submit(name='ungranted', compute_hosts=[*hosts, 'ungranted-login.example.invalid'])
        self.assertEqual(sum(row[0] == 'qsub' for row in self.calls()), 1)

    def test_dual_role_headroom_checks_new_placement_and_delayed_start(self):
        self.cluster = pbs.Cluster(**self.dual_role_profile())
        for facts in ({'busy_cpu_cores': 54}, {'cpu_count': 10, 'host_cpu_count': 10},
                      {'memory_available_bytes': 1024**3}):
            with self.subTest(facts=facts):
                self.observations({self.hostname: facts})
                with self.assertRaises(pbs.PlacementUnavailable):
                    self.submit()
        self.assertFalse(any(row[0] == 'qsub' for row in self.calls()))
        self.observations({})
        (self.root/'defer-command').touch()
        command = 'from pathlib import Path; Path("science-started").touch()'
        for index, facts in enumerate(({'busy_cpu_cores': 54}, {'memory_available_bytes': 1024**3})):
            with self.subTest(startup=facts):
                job = self.submit(name='delayed'+str(index), code=command)
                self.observations({self.hostname: facts}, startup=True)
                result = subprocess.run(['sh', str(Path(job, 'run.sh'))], env={
                    'PATH': os.defpath, 'PBS_JOBID': '42.server.example.invalid'},
                    capture_output=True, text=True)
                self.assertEqual(result.returncode, 125, result.stderr)
                self.assertFalse((self.root/'science-started').exists())
                self.assertEqual(pbs.inspect(self.cluster, job)['startup']['status'], 'busy')

    def test_dual_role_confined_startup_separates_host_headroom(self):
        arguments = self.dual_role_profile()
        arguments['observation']['memory_headroom_bytes'] = 16*1024**2
        arguments['destinations']['default']['observer'] = [collecting_observer(self.root)]
        arguments['launcher_python'] = sys.executable
        self.cluster = pbs.Cluster(**arguments)
        (self.root/'peer-preflight').touch()
        (self.root/'defer-command').touch()
        code = 'from pathlib import Path; Path("payload").open("x").write("once")'
        for mode in ('affinity-idle', 'affinity-busy'):
            (self.root/'collector-case').write_text('affinity-idle')
            job = self.submit(name=mode, code=code, compute_hosts=[self.hostname])
            original = Path(job, 'request.json').read_bytes()
            (self.root/'collector-case').write_text(mode)
            launched = subprocess.run(['sh', str(Path(job, 'run.sh'))],
                env={'PATH': os.defpath, 'PBS_JOBID': '42.server.example.invalid'},
                capture_output=True, text=True)
            facts = json.loads(Path(job, 'startup.json').read_text())
            observed = facts['observation']
            self.assertEqual((observed['cpu_count'], observed['host_cpu_count']), (3, 64))
            self.assertEqual(observed['busy_cpu_cores'], 0)
            self.assertEqual(launched.returncode, 0 if mode == 'affinity-idle' else 125, launched.stderr)
            self.assertEqual((self.root/'payload').exists(), mode == 'affinity-idle')
            if mode == 'affinity-busy':
                self.assertEqual(observed['host_busy_cpu_cores'], 54)
                self.assertIn('CPU headroom', facts['reason'])
            (self.root/'payload').unlink(missing_ok=True)
            self.assertEqual(self.submit(name=mode, code=code, compute_hosts=[self.hostname]), job)
            self.assertEqual(Path(job, 'request.json').read_bytes(), original)
            self.assertEqual(json.loads(original)['threads'], 3)
        self.assertEqual(sum(row[0] == 'qsub' for row in self.calls()), 2)

    def test_host_total_is_required_only_for_positive_headroom(self):
        settings = placement.policy({'sample_seconds': .01})
        observed = json.loads(subprocess.check_output(
            [self.cluster.destinations['default']['observer'][0], json.dumps(settings)], text=True))
        observed.update(cpu_count=3, host_cpu_count=64, busy_cpu_cores=0)
        def status(row, policy=settings, threads=3):
            return placement.physical(row, self.hostname, policy, memory_bytes=1025,
                                      threads=threads, sharing='shared')['status']
        legacy = {k: v for k, v in observed.items() if k != 'host_cpu_count'}
        self.assertEqual(status(legacy), 'available')
        settings = dict(settings, cpu_headroom_cores=8)
        self.assertEqual(status(legacy, settings), 'unavailable')
        self.assertEqual(status(observed, settings), 'available')
        self.assertEqual(status(observed, settings, threads=4), 'busy')
        for value in (None, True, 2, float('inf')):
            self.assertEqual(status(dict(observed, host_cpu_count=value), settings), 'unavailable')
        self.assertEqual(status(dict(observed, host_busy_cpu_cores=65), settings), 'unavailable')
        self.assertEqual(status(dict(observed, busy_cpu_cores=2, host_busy_cpu_cores=1), settings), 'unavailable')

    def test_cpu_headroom_rejects_nonfinite_or_non_numeric_settings(self):
        for value in (float('inf'), float('nan'), -1, True, '8'):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, 'cpu_headroom_cores'):
                placement.policy({'cpu_headroom_cores': value})

    def test_shared_minimum_only_disqualifies_its_own_destination(self):
        self.two_nodes()
        self.cluster.destinations['second']['memory_reservation_bytes'] = 64*1024**3
        for index, options in enumerate(({'destination': 'default'}, {},
                                        {'compute_hosts': [self.hostname]})):
            with self.subTest(options=options):
                name = 'healthy'+str(index)
                directory = self.submit(name=name, **options)
                request = json.loads(Path(directory, 'request.json').read_bytes())
                self.assertEqual(request['compute_host'], self.hostname)
                self.assertEqual(request['memory_reservation_bytes'], 1025)
                placement = json.loads(Path(directory, 'placement.json').read_bytes())
                if not options:
                    self.assertIn('Shared commands reserve',
                                  placement['destinations']['second']['configuration']['reason'])
                    # Initial selection must not silently narrow later host authorization.
                    self.assertEqual(request['compute_hosts'], sorted([self.hostname, 'compute-b']))
                before = {p.name: p.read_bytes() for p in Path(directory).iterdir() if p.is_file()}
                self.assertEqual(self.submit(name=name, **options), directory)
                self.assertEqual({p.name: p.read_bytes() for p in Path(directory).iterdir() if p.is_file()}, before)
        self.assertEqual(sum(row[0] == 'qsub' for row in self.calls()), 3)
        probes = [json.loads(line) for line in (self.root/'probes.jsonl').read_text().splitlines()]
        self.assertTrue(all(row['host'] == self.hostname for row in probes), probes)

    def test_shared_minimum_and_native_contention_remain_distinct(self):
        self.two_nodes()
        self.cluster.destinations['second']['memory_reservation_bytes'] = 64*1024**3
        nodes = json.loads((self.root/'vnodes.json').read_bytes())
        nodes[self.hostname]['resources_assigned'] = {'ncpus': 64}
        (self.root/'vnodes.json').write_text(json.dumps(nodes))
        with self.assertRaises(pbs.PlacementUnavailable) as raised:
            self.submit()
        rows = raised.exception.facts['destinations']
        self.assertEqual(rows['default']['physical']['status'], 'available')
        self.assertNotEqual(rows['default']['native']['status'], 'available')
        self.assertIn('Shared commands reserve', rows['second']['configuration']['reason'])
        self.assertFalse(any(row[0] == 'qsub' for row in self.calls()))
        self.assertFalse((self.root/'jobs/probe').exists())
        # Once capacity returns, the unchanged scientific request is usable.
        del nodes[self.hostname]['resources_assigned']
        (self.root/'vnodes.json').write_text(json.dumps(nodes))
        self.submit()
        self.assertEqual(sum(row[0] == 'qsub' for row in self.calls()), 1)

    def test_selected_invalid_shared_minimum_never_falls_back_to_another_host(self):
        self.two_nodes()
        self.cluster.destinations['second']['memory_reservation_bytes'] = 64*1024**3
        for options in ({'destination': 'second'}, {'compute_hosts': ['compute-b.example.invalid']}):
            with self.subTest(options=options), self.assertRaises(pbs.PlacementUnavailable) as raised:
                self.submit(**options)
            self.assertEqual(set(raised.exception.facts['destinations']), {'second'})
            self.assertIn('Shared commands reserve',
                          raised.exception.facts['destinations']['second']['configuration']['reason'])
        self.assertFalse((self.root/'calls.jsonl').exists())
        self.assertFalse((self.root/'probes.jsonl').exists())
        self.assertFalse((self.root/'jobs/probe').exists())

    def test_native_fqdn_selector_survives_submit_retarget_and_profile_round_trip(self):
        self.two_nodes()
        selector = 'compute-b.example.invalid'
        settings = profile(self.root, {'default': self.hostname, 'second': selector})
        arguments = dict(work_root=str(self.root/'jobs'), pbs_bin=str(self.bin),
            compute_host=self.hostname, login_hosts=['login.example.invalid'],
            walltime_seconds=60, **settings)
        self.cluster = pbs.Cluster(**arguments)
        nodes = json.loads((self.root/'vnodes.json').read_text())
        nodes['compute-b']['resources_available']['host'] = selector
        (self.root/'vnodes.json').write_text(json.dumps(nodes))
        directory = self.submit(destination='default')
        original = Path(directory, 'request.json').read_bytes()
        selection = f'1:ncpus=3:mpiprocs=1:ompthreads=3:mem=2kb:host={self.hostname}'
        pbs_test.PBSCommandTest.native(self, state='Q', resources_used={},
            Resource_List={'select': selection, 'ncpus': 3, 'mem': '2kb'})
        pbs.retarget(self.cluster, directory, destination='second')
        self.assertEqual([row for row in self.calls() if row[0] == 'qalter'][-1][2],
                         'select='+selection.replace('host='+self.hostname, 'host='+selector))
        self.assertEqual(Path(directory, 'request.json').read_bytes(), original)
        self.cluster = pbs.Cluster(**dict(arguments, destinations=self.cluster.destinations))
        second = self.submit(name='qualified', destination='second')
        submitted = [row for row in self.calls() if row[0] == 'qsub'][-1]
        self.assertIn('select=1:ncpus=3:mpiprocs=1:ompthreads=3:mem=2kb:host='+selector, submitted)
        retained = json.loads(Path(second, 'request.json').read_text())
        self.assertEqual(retained['compute_host'], 'compute-b')
        self.assertEqual(retained['compute_hosts'], sorted([self.hostname, 'compute-b']))
        calls, probes = (self.root/'calls.jsonl').read_bytes(), (self.root/'probes.jsonl').read_bytes()
        self.cluster.observation = None
        self.assertEqual(self.submit(name='qualified', destination='second'), second)
        self.assertEqual((self.root/'calls.jsonl').read_bytes(), calls)
        self.assertEqual((self.root/'probes.jsonl').read_bytes(), probes)

    def test_native_memory_eligibility_uses_the_submitted_kib_allocation(self):
        (self.root/'defer-command').touch()
        original_run = self.cluster.run
        cases = [
            ({'resources_min': {'mem': '2kb'}}, None, None, True, 2),
            ({'resources_max': {'mem': '1536b'}}, None, None, False, None),
            ({}, '1536b', None, False, None),
            ({'resources_min': {'mem': '5kb'}}, None, 4097, True, 5),
        ]
        for index, (limits, available, demand, accepted, kib) in enumerate(cases):
            with self.subTest(limits=limits, available=available, demand=demand):
                demand = demand or 1025
                def submit():
                    return pbs.submit(self.cluster, 'rounded'+str(index),
                        [sys.executable, '-c', 'print("done")'], cwd=str(self.root),
                        memory_bytes=demand, threads=3)
                def native(args, **options):
                    result = original_run(args, **options)
                    if '-Qf' in args:
                        value = json.loads(result.stdout)
                        value['Queue']['example'].update(limits)
                        result.stdout = json.dumps(value)
                    elif 'pbsnodes' == Path(args[0]).name and available:
                        value = json.loads(result.stdout)
                        value['nodes'][self.hostname]['resources_available']['mem'] = available
                        result.stdout = json.dumps(value)
                    return result
                submissions = sum(row[0] == 'qsub' for row in self.calls()) if (self.root/'calls.jsonl').exists() else 0
                with patch.object(self.cluster, 'run', side_effect=native):
                    if accepted:
                        directory = submit()
                    else:
                        with self.assertRaises(pbs.PlacementUnavailable) as raised:
                            submit()
                        self.assertEqual(raised.exception.facts['destinations']['default']['physical']['status'],
                                         'available')
                self.assertEqual(sum(row[0] == 'qsub' for row in self.calls()), submissions+int(accepted))
                if accepted:
                    request = json.loads(Path(directory, 'request.json').read_text())
                    self.assertEqual(request['memory_bytes'], demand)
                    self.assertEqual(request['memory_reservation_bytes'], demand)
                    selection = next(value for value in [row for row in self.calls() if row[0] == 'qsub'][-1]
                                     if value.startswith('select='))
                    self.assertIn(f':mem={kib}kb:', selection)

    def test_default_shared_submission_uses_demand_with_resident_work(self):
        settings = profile(self.root)
        settings.pop('sharing_modes')
        settings['destinations']['default']['whole_host_memory_bytes'] = 128*1024**3
        self.cluster = pbs.Cluster(work_root=str(self.root/'jobs'), pbs_bin=str(self.bin),
            login_hosts=['login.example.invalid'], queue='example', walltime_seconds=60, **settings)
        self.observations({self.hostname: dict(other_process_count=1,
            busy_cpu_cores=4, host_busy_cpu_cores=4, memory_available_bytes=2*1024**3)})
        directory = pbs.submit(self.cluster, 'shared', [sys.executable, '-c', 'print("done")'],
            cwd=str(self.root), memory_bytes=1024**3, threads=1)
        request = json.loads(Path(directory, 'request.json').read_text())
        self.assertEqual(request['memory_reservation_bytes'], 1024**3)
        self.assertEqual(request['placement_intent']['sharing'], 'shared')
        self.assertEqual(pbs.inspect(self.cluster, directory)['status'], 'completed')
        selection = next(value for value in [row for row in self.calls() if row[0] == 'qsub'][-1]
                         if value.startswith('select='))
        self.assertIn(':ncpus=1:mpiprocs=1:ompthreads=1:mem=1048576kb:', selection)
        with self.assertRaises(pbs.PlacementUnavailable):
            pbs.submit(self.cluster, 'too-large', [sys.executable, '-c', 'print("done")'],
                cwd=str(self.root), memory_bytes=3*1024**3, threads=1)
        self.assertEqual(sum(row[0] == 'qsub' for row in self.calls()), 1)

    def test_native_memory_uses_scheduler_capacity_for_shared_and_exclusive(self):
        snapshot = dict(queue='example', queue_attributes={'enabled': True, 'started': True},
            server_attributes={}, vnodes={
                'owner': dict(state='free', resources_available=dict(host='compute', ncpus=0, mem='4097kb')),
                'cpu': dict(state='free', resources_available=dict(host='compute', ncpus=4, mem='@owner'))})
        def check(amount, sharing='shared'):
            return placement.native(snapshot, 'compute', memory_bytes=amount, threads=1, sharing=sharing)
        for sharing in ('shared', 'exclusive'):
            self.assertEqual(check(4097*1024, sharing)['status'], 'busy')
            self.assertEqual(check(4096*1024, sharing)['status'], 'available')
        snapshot['vnodes']['owner']['resources_assigned'] = {'mem': '1kb'}
        self.assertEqual(check(4096*1024)['status'], 'busy')
        self.assertEqual(check(4095*1024)['status'], 'available')
        self.assertEqual(check(4095*1024, 'exclusive')['status'], 'busy')

    def test_queued_selector_repair_preserves_native_memory_units(self):
        selector = self.hostname+'.example.invalid'
        self.cluster = pbs.Cluster(work_root=str(self.root/'jobs'), pbs_bin=str(self.bin),
            compute_host=selector, login_hosts=['login.example.invalid'], walltime_seconds=60,
            **profile(self.root, {'default': selector}))
        (self.root/'defer-command').touch()
        directory = self.submit()
        original = Path(directory, 'request.json').read_bytes()
        selection = f'1:ncpus=3:mpiprocs=1:ompthreads=3:mem=1536b:host={self.hostname}'
        pbs_test.PBSCommandTest.native(self, state='Q', resources_used={},
            Resource_List={'select': selection, 'ncpus': 3, 'mem': '1536b'})
        original_run = self.cluster.run
        def queue(args, **options):
            result = original_run(args, **options)
            if '-Qf' in args:
                value = json.loads(result.stdout)
                value['Queue']['example']['resources_max'] = {'mem': '1536b'}
                result.stdout = json.dumps(value)
            return result
        with patch.object(self.cluster, 'run', side_effect=queue):
            pbs.retarget(self.cluster, directory, destination='default')
        updated = selection.replace('host='+self.hostname, 'host='+selector)
        self.assertEqual([row for row in self.calls() if row[0] == 'qalter'][-1][2], 'select='+updated)
        self.assertEqual(Path(directory, 'request.json').read_bytes(), original)
        pbs_test.PBSCommandTest.native(self, state='Q', resources_used={},
            Resource_List={'select': updated, 'ncpus': 3, 'mem': '1536b'})
        calls = (self.root/'calls.jsonl').read_bytes()
        probes = (self.root/'probes.jsonl').read_bytes()
        self.cluster.observation = None
        pbs.retarget(self.cluster, directory, destination='default')
        self.assertEqual(sum(row[0] == 'qalter' for row in self.calls()), 1)
        self.assertEqual((self.root/'probes.jsonl').read_bytes(), probes)
        self.assertTrue((self.root/'calls.jsonl').read_bytes().startswith(calls))

    def test_busy_concurrent_submission_recovers_only_a_matching_original(self):
        original_observe = pbs.observe
        main_thread = threading.current_thread()
        for mode in ('matching', 'changed', 'absent', 'incomplete', 'empty', 'malformed', 'whitespace'):
            with self.subTest(mode=mode):
                self.observations({})
                entered, finished = threading.Event(), threading.Event()
                def late_observation(cluster, **options):
                    if threading.current_thread() is not main_thread:
                        entered.set()
                        if not finished.wait(10):
                            raise RuntimeError('Concurrent original did not finish its controlled submission.')
                    return original_observe(cluster, **options)
                directory = self.root/'jobs'/mode
                before = sum(row[0] == 'qsub' for row in self.calls()) if (self.root/'calls.jsonl').exists() else 0
                with patch.object(pbs, 'observe', side_effect=late_observation), ThreadPoolExecutor(max_workers=1) as pool:
                    pending = pool.submit(self.submit, name=mode)
                    try:
                        self.assertTrue(entered.wait(10))
                        if mode in ('matching', 'changed'):
                            self.submit(name=mode, code='print("changed")' if mode == 'changed' else 'print("done")')
                            original = {p.name: p.read_bytes() for p in directory.iterdir()}
                        elif mode != 'absent':
                            directory.mkdir()
                            if mode != 'incomplete':
                                (directory/'request.json').write_text(
                                    {'empty': '', 'malformed': '{', 'whitespace': ' \n'}[mode])
                        self.observations({self.hostname: {'busy_cpu_cores': 64}})
                    finally:
                        finished.set()
                    if mode == 'matching':
                        self.assertEqual(pending.result(), str(directory))
                    else:
                        expected = {'changed': ValueError, 'absent': pbs.PlacementUnavailable,
                                    'incomplete': subprocess.CalledProcessError,
                                    'empty': subprocess.CalledProcessError,
                                    'malformed': ValueError, 'whitespace': ValueError}[mode]
                        with self.assertRaises(expected):
                            pending.result()
                if mode in ('matching', 'changed'):
                    self.assertEqual({p.name: p.read_bytes() for p in directory.iterdir()}, original)
                elif mode != 'absent':
                    # The next caller must reject the same incomplete original
                    # at initial lookup too, without probing or submitting.
                    probes = (self.root/'probes.jsonl').read_bytes()
                    with self.assertRaises(expected):
                        self.submit(name=mode)
                    self.assertEqual((self.root/'probes.jsonl').read_bytes(), probes)
                self.assertEqual(sum(row[0] == 'qsub' for row in self.calls()),
                                 before+int(mode in ('matching', 'changed')))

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
        expired['destinations']['default']['observation']['observed_at'] -= 60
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

    def test_slow_invalid_peers_are_not_retried_and_cannot_expire_healthy_peers(self):
        self.two_nodes()
        self.cluster.observation['max_age_seconds'] = .5
        for index, invalid in enumerate(({'coverage': None}, {'hostname': 'wrong'},
                                         {'observed_at': time.time()-120})):
            with self.subTest(invalid=invalid):
                self.observations({'compute-b': {'delay': .8, **invalid}})
                job = self.submit(name='slow'+str(index))
                facts = json.loads(Path(job, 'placement.json').read_text())
                self.assertEqual(facts['selected'], 'default')
                self.assertEqual(facts['destinations']['second']['physical']['status'], 'unavailable')
        probes = [json.loads(line) for line in (self.root/'probes.jsonl').read_text().splitlines()]
        self.assertEqual(sum(row['host'] == 'compute-b' for row in probes), 3)
        self.assertEqual(sum(row['host'] == self.hostname for row in probes), 6)
        self.assertEqual(sum(row[0] == 'qsub' for row in self.calls()), 3)

    def test_slow_valid_peers_preserve_usable_destinations_and_bounded_refresh(self):
        self.two_nodes()
        self.cluster.observation['max_age_seconds'] = .5
        for index, occupancy in enumerate(({}, {'busy_cpu_cores': 64})):
            with self.subTest(occupancy=occupancy):
                self.observations({'compute-b': {'delay': .8, **occupancy}})
                job = self.submit(name='valid'+str(index))
                facts = json.loads(Path(job, 'placement.json').read_text())
                fast = facts['destinations']['default']
                self.assertEqual(fast['physical']['status'], 'available')
                self.assertEqual(fast['native']['status'], 'available')
                if occupancy:
                    self.assertEqual(facts['selected'], 'default')
        probes = [json.loads(line) for line in (self.root/'probes.jsonl').read_text().splitlines()]
        self.assertEqual(sum(row['host'] == 'compute-b' for row in probes), 2)
        self.assertEqual(sum(row[0] == 'qsub' for row in self.calls()), 2)
        original_calls = (self.root/'calls.jsonl').read_bytes()
        original_probes = (self.root/'probes.jsonl').read_bytes()
        self.submit(name='valid1')
        self.assertEqual((self.root/'calls.jsonl').read_bytes(), original_calls)
        self.assertEqual((self.root/'probes.jsonl').read_bytes(), original_probes)

    def test_expired_native_capacity_refreshes_without_repeating_fresh_collectors(self):
        self.two_nodes()
        observed = pbs.observe(self.cluster)
        expired = json.loads(json.dumps(observed))
        expired['native']['observed_at'] -= 60
        refreshed = dict(observed, destinations={})
        with patch.object(pbs, 'observe', side_effect=[expired, refreshed]) as probe:
            self.submit()
        self.assertEqual(probe.call_count, 2)
        self.assertEqual(probe.call_args.kwargs['destinations'], [])
        self.assertEqual(sum(row[0] == 'qsub' for row in self.calls()), 1)

    def test_queued_move_preserves_retained_target_minimum_and_native_allocation(self):
        self.two_nodes()
        self.cluster.destinations['second']['memory_reservation_bytes'] = 64*1024**3
        # This original was accepted before shared minima were refused.
        with patch.object(pbs, '_new_allocation'):
            directory = self.submit(destination='default', sharing='shared')
        original = Path(directory, 'request.json').read_bytes()
        # A later profile edit cannot erase the accepted target requirement.
        self.cluster.destinations['second']['memory_reservation_bytes'] = 1024
        selection = f'1:ncpus=3:mpiprocs=1:ompthreads=3:mem=2kb:host={self.hostname}'
        pbs_test.PBSCommandTest.native(self, state='Q', resources_used={},
            Resource_List={'select': selection, 'ncpus': 3, 'mem': '2kb'})
        with self.assertRaisesRegex(ValueError, 'original target requirement'):
            pbs.retarget(self.cluster, directory, destination='second')
        self.assertFalse(any(row[0] == 'qalter' for row in self.calls()))
        selection = selection.replace('mem=2kb', 'mem=64gb')
        pbs_test.PBSCommandTest.native(self, state='Q', resources_used={},
            Resource_List={'select': selection, 'ncpus': 3, 'mem': '64gb'})
        pbs.retarget(self.cluster, directory, destination='second')
        edits = [row for row in self.calls() if row[0] == 'qalter']
        self.assertEqual(edits[0][2], 'select='+selection.replace('host='+self.hostname, 'host=compute-b'))
        self.assertEqual(Path(directory, 'request.json').read_bytes(), original)
        self.assertEqual(sum(row[0] == 'qsub' for row in self.calls()), 1)

    def test_native_consumables_use_typed_free_capacity_in_new_submissions(self):
        (self.root/'defer-command').touch()
        qstat = self.bin/'qstat'
        qstat.write_text(qstat.read_text().replace("'default_queue':'example'",
            "'default_queue':'example','default_chunk':{'ngpus':1}"))
        qmgr = self.bin/'qmgr'
        qmgr.write_text('#!/bin/sh\nprintf "Resource ngpus\\n    type = long\\n    flag = nh\\n"\n')
        qmgr.chmod(0o700)
        for index, (capacity, assigned, expected) in enumerate(((4, 0, True), (1, 1, False), (4, 3, True))):
            with self.subTest(capacity=capacity, assigned=assigned):
                (self.root/'vnodes.json').write_text(json.dumps({self.hostname: dict(state='free',
                    resources_available=dict(host=self.hostname, ncpus=64, mem='128gb', ngpus=capacity),
                    resources_assigned=dict(ngpus=assigned))}))
                if expected:
                    job = self.submit(name='gpu'+str(index))
                    self.assertEqual(json.loads(Path(job, 'placement.json').read_text())['selected'], 'default')
                else:
                    with self.assertRaises(pbs.PlacementUnavailable):
                        self.submit(name='gpu'+str(index))
                    self.assertFalse((self.root/('jobs/gpu'+str(index))).exists())
        self.assertEqual(sum(row[0] == 'qsub' for row in self.calls()), 2)

    def test_native_resource_types_labels_and_indirect_consumables(self):
        snapshot = dict(queue='example', queue_attributes={'enabled': True, 'started': True},
            server_attributes={}, vnodes={'node': dict(state='free',
                resources_available=dict(host='compute', ncpus=4, mem='128gb'))})
        node = snapshot['vnodes']['node']
        def check(kind, available, assigned, requested):
            snapshot['resource_types'] = {'extra': kind}
            node['resources_available']['extra'] = available
            node['resources_assigned'] = {'extra': assigned}
            return placement.native(snapshot, 'compute', memory_bytes=1024, threads=1,
                                    sharing='shared', constraints={'extra': requested})['status']
        for case in (('string', '4', '0', '1', 'busy'), ('string', 'GPU', 0, 'gpu', 'busy'),
                     ('string', '1', 1, '1', 'available'), ('boolean', True, 1, 'true', 'available'),
                     ('boolean', None, 0, False, 'available'),
                     ('float', '2.5', '1.25', '.5', 'available'), ('float', '1', '1', '.5', 'busy'),
                     ('size', '4gb', '3gb', '512mb', 'available'), ('size', '1gb', '1gb', '1kb', 'busy'),
                     ('string_array', 'gpu,cpu', 0, 'gpu', 'available'),
                     ('string_array', 'gpu,cpu', 0, 'GPU', 'busy'),
                     ('string', 1, 0, '1', 'unavailable'),
                     (None, '4', '0', '1', 'unavailable')):
            with self.subTest(case=case):
                self.assertEqual(check(*case[:4]), case[4])
        snapshot['vnodes']['owner'] = dict(resources_available={'extra': 4}, resources_assigned={'extra': 4})
        self.assertEqual(check('long', '@owner', 0, 1), 'busy')
        snapshot['vnodes']['owner']['resources_assigned']['extra'] = 3
        self.assertEqual(check('long', '@owner', 0, 1), 'available')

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
                    'server_attributes': {}, 'resource_types': {'main_pool': 'boolean'}, 'vnodes': {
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

    def test_startup_refuses_custom_command_operands_before_executing_them(self):
        marker = self.root/'not-an-observation'
        program = self.root/'replacement.py'
        program.write_text('from pathlib import Path\nPath('+repr(str(marker))+').touch()\n')
        specification = dict(nodes={self.hostname: {'observer': [sys.executable, str(program)]}},
            observation=placement.policy({'sample_seconds': .01}),
            requirements=dict(memory_bytes=1024, threads=1, sharing='exclusive'))
        self.assertEqual(placement.startup(self.root, specification), 125)
        self.assertFalse(marker.exists())
        self.assertEqual(json.loads((self.root/'startup.json').read_text())['status'], 'unavailable')

    def test_custom_collector_qualifies_only_its_generated_startup_controls(self):
        self.cluster.destinations['default']['observer'] = [collecting_observer(self.root)]
        self.cluster.launcher_python = sys.executable
        self.cluster.memory_reservation_bytes = 128*1024**3
        code = ('import os\nfrom pathlib import Path\nassert '+repr(placement.STARTUP_CONTEXT)+
                ' not in os.environ\nassert '+repr(placement.OBSERVER_COMMAND)+
                ' not in os.environ\nPath("payload").write_text("started")')
        job = self.submit(name='custom', sharing='exclusive', code=code)
        self.assertEqual(pbs.inspect(self.cluster, job)['status'], 'completed')
        self.assertTrue((self.root/'payload').exists())
        self.assertEqual(json.loads(Path(job, 'startup.json').read_text())['observation']['other_process_count'], 0)
        (self.root/'payload').unlink()
        # Native PBS may run a spooled copy under a different script operand.
        (self.root/'defer-command').touch()
        spooled = self.submit(name='spooled', sharing='exclusive', code=code)
        script = self.root/'pbs-spool.SC'
        script.write_bytes(Path(spooled, 'run.sh').read_bytes())
        result = subprocess.run(['sh', str(script)], env={'PATH': os.defpath,
            'PBS_JOBID': '42.server.example.invalid'}, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.root/'payload').exists())
        (self.root/'payload').unlink(); (self.root/'defer-command').unlink()
        for index, mode in enumerate(('research-parent', 'research-ancestor', 'sibling', 'shell-sibling',
                                      'descendant', 'wrong-executable', 'wrong-shell', 'wrong-user',
                                      'old-controller', 'missing-context', 'malformed-context',
                                      'wrong-parent', 'changed-script')):
            with self.subTest(mode=mode):
                (self.root/'collector-case').write_text(mode)
                job = self.submit(name='adverse'+str(index), sharing='exclusive', code=code)
                facts = pbs.inspect(self.cluster, job)
                self.assertEqual(facts['status'], 'failed', facts)
                self.assertEqual(facts['command_exit']['exit_code'], 125)
                self.assertIsNone(facts['command_exit']['started_at'])
                self.assertEqual(facts['startup']['status'], 'busy')
                self.assertGreater(facts['startup']['observation']['other_process_count'], 0)
                self.assertFalse((self.root/'payload').exists())

    def test_delayed_start_keeps_the_exact_spooled_wrapper_qualified(self):
        self.cluster.destinations['default']['observer'] = [collecting_observer(self.root)]
        self.cluster.launcher_python = sys.executable
        self.cluster.memory_reservation_bytes = 128*1024**3
        (self.root/'collector-case').write_text('old-shell')
        (self.root/'defer-command').touch()
        code = 'from pathlib import Path; Path("payload").open("x").write("once")'
        job = Path(self.submit(sharing='exclusive', code=code))
        original = {name: (job/name).read_bytes() for name in ('request.json', 'job_id', 'run.sh')}
        spool = self.root/'pbs-spool.SC'
        spool.write_bytes(original['run.sh'])
        hidden = self.root/'not-yet-visible'
        job.rename(hidden)
        process = subprocess.Popen(['sh', str(spool)],
            env={'PATH': os.defpath, 'PBS_JOBID': '42.server.example.invalid'},
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            # Actual visibility waiting, with procfs recording an aged wrapper
            # and a fresh startup controller. No long sleep is needed in CI.
            time.sleep(1.1)
            self.assertIsNone(process.poll())
            self.assertFalse((self.root/'payload').exists())
            hidden.rename(job)
            _, stderr = process.communicate(timeout=8)
            self.assertEqual(process.returncode, 0, stderr)
            facts = pbs.inspect(self.cluster, str(job))
            self.assertEqual(facts['status'], 'completed')
            self.assertEqual(facts['startup']['observation']['other_process_count'], 0)
            self.assertEqual((self.root/'payload').read_text(), 'once')
            self.assertEqual(self.submit(sharing='exclusive', code=code), str(job))
            self.assertEqual({name: (job/name).read_bytes() for name in original}, original)
            self.assertEqual(sum(call[0] == 'qsub' for call in self.calls()), 1)
        finally:
            if process.poll() is None:
                process.kill()
                process.communicate()

    def test_custom_observer_peers_remain_controls_without_hiding_research(self):
        self.cluster.destinations['default']['observer'] = [collecting_observer(self.root)]
        self.cluster.launcher_python = sys.executable
        self.cluster.memory_reservation_bytes = 128*1024**3
        code = 'from pathlib import Path; Path("payload").open("x").write("once")'
        for index, mode in enumerate(('peer-standard', 'peer-custom', 'peer-policy',
                                      'peer-research', 'peer-operand', 'peer-malformed-policy',
                                      'peer-executable', 'peer-old', 'peer-user', 'peer-child',
                                      'peer-missing-context', 'peer-changed-program')):
            with self.subTest(mode=mode):
                (self.root/'collector-case').write_text(mode)
                if mode in ('peer-standard', 'peer-custom', 'peer-policy'):
                    (self.root/'peer-preflight').touch()
                else:
                    (self.root/'peer-preflight').unlink(missing_ok=True)
                job = self.submit(name='peer'+str(index), sharing='exclusive', code=code)
                facts = pbs.inspect(self.cluster, job)
                if mode in ('peer-standard', 'peer-custom', 'peer-policy'):
                    self.assertEqual(facts['status'], 'completed', facts)
                    self.assertEqual(facts['startup']['observation']['other_process_count'], 0)
                    self.assertEqual((self.root/'payload').read_text(), 'once')
                    original = {name: Path(job, name).read_bytes() for name in ('request.json', 'job_id', 'run.sh')}
                    self.assertEqual(self.submit(name='peer'+str(index), sharing='exclusive', code=code), job)
                    self.assertEqual({name: Path(job, name).read_bytes() for name in original}, original)
                    (self.root/'payload').unlink()
                else:
                    self.assertEqual(facts['status'], 'failed', facts)
                    self.assertEqual(facts['command_exit']['exit_code'], 125)
                    self.assertIsNone(facts['command_exit']['started_at'])
                    self.assertGreater(facts['startup']['observation']['other_process_count'], 0)
                    self.assertFalse((self.root/'payload').exists())
        self.assertEqual(sum(call[0] == 'qsub' for call in self.calls()), 12)

    def test_concurrent_observer_transports_do_not_hide_sibling_or_descendant_work(self):
        proc = self.root/'proc'; (proc/'self').mkdir(parents=True); (proc/'pressure').mkdir()
        (proc/'self/status').write_text('NSpid:\t1\n')
        (proc/'mounts').write_text('proc /proc proc rw 0 0\n')
        (proc/'meminfo').write_text('MemTotal: 1048576 kB\nMemAvailable: 524288 kB\n')
        (proc/'pressure/memory').write_text('some avg10=0.00 avg60=0.00 avg300=0.00 total=0\n')
        (proc/'uptime').write_text('10 0\n')
        binaries = {}
        for name in ('python', 'sshd', 'science'):
            binaries[name] = self.root/name; binaries[name].touch()
        binaries['sh'] = Path('/bin/sh')
        (proc/'self/exe').symlink_to(binaries['python'])
        own = os.getpid()
        peer, shell, ssh, other_shell, other_ssh, root, work = [own+i for i in range(1, 8)]
        privileged, other_privileged = own+8, own+9
        account = pwd.getpwuid(os.getuid()).pw_name
        argv = b'python3\0-I\0-S\0-\0collect\0{}\0'+placement.OBSERVER_MARKER.encode()+b'\0'
        shell_argv = ('sh\0-c\0'+shlex.join(argv.rstrip(b'\0').decode().split('\0'))+'\0').encode()
        rows = {}
        for pid, parent, binary, command in (
                (own, shell, 'python', argv), (peer, other_shell, 'python', argv),
                (shell, ssh, 'sh', shell_argv),
                (other_shell, other_ssh, 'sh', shell_argv),
                (ssh, privileged, 'sshd', f'sshd: {account}@notty\0'.encode()),
                (other_ssh, other_privileged, 'sshd', f'sshd: {account}@notty\0'.encode()),
                (privileged, root, 'sshd', f'sshd: {account} [priv]\0'.encode()),
                (other_privileged, root, 'sshd', f'sshd: {account} [priv]\0'.encode()),
                (root, 0, 'sshd', b'sshd: listener\0')):
            uid = 0 if pid in (root, privileged, other_privileged) else os.getuid()
            rows[pid] = dict(parent=parent, start=0, ticks=0, rss=1024, uid=uid, cgroups=['/session'])
            entry = proc/str(pid); entry.mkdir()
            (entry/'exe').symlink_to(binaries[binary]); (entry/'cmdline').write_bytes(command)
            (entry/'comm').write_text(binary+'\n')
        settings = placement.policy({'sample_seconds': .01, 'service_uids': [0]})
        original_collect = placement.collect
        def collect(*, startup_script=None):
            with patch.object(placement.sys, 'platform', 'linux'), \
                 patch.object(placement.os, 'sched_getaffinity', return_value={0, 1}, create=True), \
                 patch.object(placement, '_processes', return_value=(rows, False)), \
                 patch.object(placement, '_cpu', side_effect=[{0: (100, 100), 1: (100, 100)},
                                                             {0: (200, 200), 1: (200, 200)}]):
                return original_collect(settings, proc=proc, startup_script=startup_script)
        self.assertEqual(collect()['other_process_count'], 0)
        # A compute-local collector can be called by an idle resident research
        # driver. Parentage does not make it an observation control, even behind
        # a qualified shell. Exercise the resulting exclusive submission too.
        self.cluster.memory_reservation_bytes = 128*1024**3
        (self.root/'defer-command').touch()
        for ancestor in (shell, ssh):
            with self.subTest(research_ancestor=ancestor):
                path = proc/str(ancestor)/'cmdline'
                saved_command, saved_rss = path.read_bytes(), rows[ancestor]['rss']
                executable = proc/str(ancestor)/'exe'
                saved_executable = executable.readlink()
                executable.unlink(); executable.symlink_to(binaries['python'])
                path.write_bytes(b'python3\0research-driver.py\0')
                rows[ancestor]['rss'] = 100*1024**2
                observed = collect()
                self.assertGreaterEqual(observed['other_process_count'], 1)
                self.assertEqual(observed['other_process_cpu_seconds'], 0)
                with patch.object(pbs, '_probe', side_effect=lambda cluster, node: {'observation': collect()}):
                    with self.assertRaises(pbs.PlacementUnavailable) as raised:
                        self.submit(sharing='exclusive')
                self.assertEqual(raised.exception.facts['destinations']['default']['physical']['status'], 'busy')
                self.assertFalse(any(row[0] == 'qsub' for row in self.calls()))
                path.write_bytes(saved_command); rows[ancestor]['rss'] = saved_rss
                executable.unlink(); executable.symlink_to(saved_executable)
        stat = Path.stat
        def restricted(path, *args, **kwargs):
            if path in (proc/str(ssh)/'exe', proc/str(other_ssh)/'exe'):
                raise PermissionError('privilege-separated SSH')
            return stat(path, *args, **kwargs)
        with patch.object(Path, 'stat', restricted):
            observed = collect()
            self.assertEqual(observed['other_process_count'], 0)
            self.assertEqual(placement.physical(observed, observed['hostname'], settings,
                memory_bytes=1024, threads=1, sharing='exclusive')['status'], 'available')
        # The same peer is a control when our ancestry comes from PBS instead
        # of SSH. Exercise the actual startup result, including an exec-elided
        # login shell, rather than just the private process classifier.
        (proc/str(shell)/'cmdline').write_bytes(b'sh\0run.sh\0')
        # Request visibility may age only the generated shell beyond the
        # ordinary transport lifetime. All unrelated-process controls below
        # must still reject work beside this aged, exactly identified wrapper.
        rows[shell]['start'] = -10000
        (proc/str(ssh)/'cmdline').write_bytes(b'pbs_mom\0')
        rows[ssh]['uid'] = 0
        specification = dict(nodes={self.hostname: {}}, observation=settings,
            requirements=dict(memory_bytes=1024, threads=1, sharing='exclusive'))
        def startup():
            with patch.object(placement, 'collect', side_effect=lambda settings, **options: collect(**options)):
                return placement.startup(self.root, specification, startup_script='run.sh')
        self.assertEqual(collect()['other_process_count'], 1)  # No ordinary-collection script exception.
        own_script = proc/str(shell)/'cmdline'
        own_script.write_bytes(b'sh\0research.sh\0')
        self.assertEqual(startup(), 125)
        own_script.write_bytes(b'sh\0run.sh\0')
        own_exe = proc/str(shell)/'exe'
        own_exe.unlink(); own_exe.symlink_to(binaries['python'])
        self.assertEqual(startup(), 125)
        own_exe.unlink(); own_exe.symlink_to(binaries['sh'])
        peer_rows = {pid: rows.pop(pid) for pid in (peer, other_shell, other_ssh, other_privileged)}
        self.assertEqual(startup(), 0)
        rows.update(peer_rows)
        self.assertEqual(startup(), 0)
        command = proc/str(other_shell)/'cmdline'
        command.write_bytes(b'sh\0-c\0exec '+shell_argv.split(b'\0')[2]+b'\0')
        self.assertEqual(startup(), 0)
        command.write_bytes(shell_argv)
        for server in ('sshd-session', 'sshd'):
            for pid, suffix in ((other_ssh, '@notty'), (other_privileged, ' [priv]')):
                (proc/str(pid)/'comm').write_text(server+'\n')
                (proc/str(pid)/'cmdline').write_text(f'{server}: {account}{suffix}\0')
            self.assertEqual(startup(), 0)
        rows[peer]['parent'] = other_ssh
        saved_shell = rows.pop(other_shell)
        self.assertEqual(startup(), 0)
        self.assertEqual(json.loads((self.root/'startup.json').read_text())['observation']['other_process_count'], 0)
        rows[peer]['parent'] = other_shell
        rows[other_shell] = saved_shell
        for parent in (shell, own, other_ssh, other_shell, peer):
            with self.subTest(workload_parent=parent):
                rows[work] = dict(parent=parent, start=0, ticks=0, rss=1024,
                                  uid=os.getuid(), cgroups=['/session'])
                self.assertGreaterEqual(collect()['other_process_count'], 1)
                self.assertEqual(startup(), 125)
                del rows[work]
        # A wrapper with a different command, an old transport, or a Python
        # parent containing research state must never inherit the exception.
        command = proc/str(other_shell)/'cmdline'
        saved = command.read_bytes(); command.write_bytes(b'sh\0science.sh\0')
        self.assertGreaterEqual(collect()['other_process_count'], 1)
        command.write_bytes(b'sh\0-c\0science.py; '+shell_argv.split(b'\0')[2]+b'\0')
        self.assertGreaterEqual(collect()['other_process_count'], 1)
        command.write_bytes(saved); rows[other_shell]['start'] = -10000
        self.assertGreaterEqual(collect()['other_process_count'], 1)
        rows[other_shell]['start'] = 0
        (proc/str(other_shell)/'exe').unlink(); (proc/str(other_shell)/'exe').symlink_to(binaries['python'])
        self.assertGreaterEqual(collect()['other_process_count'], 1)
        (proc/str(other_shell)/'exe').unlink(); (proc/str(other_shell)/'exe').symlink_to(binaries['sh'])
        # Session titles alone do not authorize an unrelated process: check its
        # kernel comm, privileged parent, account, age and dedicated children.
        for filename, replacement in (('comm', 'python3\n'),
                                      ('cmdline', 'sshd: unrelated@notty\0')):
            path = proc/str(other_ssh)/filename
            saved = path.read_bytes(); path.write_text(replacement)
            self.assertEqual(startup(), 125)
            path.write_bytes(saved)
        rows[other_privileged]['uid'] = os.getuid()
        self.assertEqual(startup(), 125)
        rows[other_privileged]['uid'] = 0
        rows[other_ssh]['start'] = -10000
        self.assertEqual(startup(), 125)


if __name__ == '__main__':
    unittest.main()
