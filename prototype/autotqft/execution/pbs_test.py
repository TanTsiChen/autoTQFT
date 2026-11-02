"""Portable command/SSH controls; real PBS receiving is recorded separately."""

import base64
import json
import importlib.util
import os
from pathlib import Path
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

from autotqft.execution import pbs, usage
from autotqft.execution.placement_test_support import profile as placement_profile, native_code


class PBSCommandTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix='autotqft-pbs-')
        self.root = Path(self.temporary.name)
        self.hostname = subprocess.check_output(['hostname', '-s'], text=True).strip().lower()
        self.bin = self.root/'bin'; self.bin.mkdir()
        # These executable command fixtures run the actual generated shell
        # script. They do not purport to emulate PBS scheduling or enforcement.
        body = '''import json,os,subprocess,sys
from pathlib import Path
root=Path(__file__).parent.parent
name=Path(sys.argv[0]).name
with (root/'calls.jsonl').open('a') as f: f.write(json.dumps([name,*sys.argv[1:]])+'\\n')
if name=='qsub':
    if not (root/'defer-command').exists():
        subprocess.run(['sh',sys.argv[-1]],env={'PATH':os.defpath,'PBS_JOBID':'42.server.example.invalid'})
    print('42.server.example.invalid')
elif name=='qstat':
    p=root/'native.json'
    if p.exists(): print(p.read_text())
    else:
        print('qstat: Unknown Job Id',file=sys.stderr); sys.exit(153)
elif name=='qdel': (root/'cancelled').touch()
'''
        body = body.replace("if name=='qsub':", native_code()+"\nif name=='qsub':")
        for name in ('qsub','qstat','qdel','qalter','pbsnodes'):
            path=self.bin/name
            path.write_text('#!'+sys.executable+'\n'+body); path.chmod(0o700)
        self.cluster=pbs.Cluster(work_root=str(self.root/'jobs'), pbs_bin=str(self.bin),
                                 compute_host=self.hostname, login_hosts=['login.example.invalid'],
                                 queue='example', walltime_seconds=7*86400, **placement_profile(self.root))

    def tearDown(self):
        self.temporary.cleanup()

    def submit(self, name='probe', code='print("done")', **kwargs):
        return pbs.submit(self.cluster,name,[sys.executable,'-c',code],
                          cwd=str(self.root),memory_bytes=1025,threads=3,**kwargs)

    def calls(self):
        return [json.loads(line) for line in (self.root/'calls.jsonl').read_text().splitlines()]

    def test_time_admission_keeps_originals_and_rechecks_at_control_owner(self):
        from autotqft.execution.grants import AdmissionExpired
        directory = self.submit(submit_before=time.time()+60)
        self.assertEqual(self.submit(submit_before=0), directory)
        with self.assertRaisesRegex(ValueError, 'changed'):
            self.submit(code='print("changed")', submit_before=0)
        with self.assertRaises(AdmissionExpired): self.submit(name='expired', submit_before=0)
        # Model an earlier successful client admission check; the actual
        # control process is now past the deadline and must refuse before qsub.
        with patch('autotqft.execution.grants.require_submission_time'):
            with self.assertRaises(AdmissionExpired): self.submit(name='late', submit_before=1)
        self.assertFalse((self.root/'jobs/late').exists())
        self.assertFalse((self.root/'jobs/expired').exists())
        self.assertEqual(len([call for call in self.calls() if call[0] == 'qsub']), 1)
        self.assertEqual(pbs.inspect(self.cluster, directory)['status'], 'completed')

    def test_native_exit_74_is_not_misreported_as_time_expiry_or_success(self):
        program = self.bin/'qsub'
        program.write_text('#!'+sys.executable+'\nimport sys\n'
                           'print("native qsub failure", file=sys.stderr)\nsys.exit(74)\n')
        with self.assertRaises(subprocess.CalledProcessError) as caught:
            self.submit(submit_before=time.time()+60)
        self.assertIn('native qsub failure', caught.exception.stderr)
        self.assertTrue((self.root/'jobs/probe/request.json').exists())
        self.assertFalse((self.root/'jobs/probe/job_id').exists())

    def test_expiry_during_placement_recovers_a_concurrent_original(self):
        select = pbs._select
        original = []
        def peer_submit(cluster, intent):
            with patch.object(pbs, '_select', side_effect=select):
                original.append(self.submit(name='racing'))
            return select(cluster, intent)
        with patch('autotqft.execution.grants.require_submission_time'), \
             patch.object(pbs, '_select', side_effect=peer_submit):
            recovered = self.submit(name='racing', submit_before=1)
        self.assertEqual(recovered, original[0])
        self.assertEqual(len([call for call in self.calls() if call[0] == 'qsub']), 1)
        self.assertEqual(pbs.inspect(self.cluster, recovered)['status'], 'completed')

    def test_admission_does_not_require_compute_python_on_control_host(self):
        from autotqft.execution.grants import AdmissionExpired
        self.cluster.launcher_python = '/compute-only/python'
        (self.root/'defer-command').touch()
        directory = self.submit(submit_before=time.time()+60)
        self.assertTrue((Path(directory)/'job_id').exists())
        with patch('autotqft.execution.grants.require_submission_time'):
            with self.assertRaises(AdmissionExpired): self.submit(name='late', submit_before=1)
        self.assertEqual(len([call for call in self.calls() if call[0] == 'qsub']), 1)

    def native(self, state='R', **updates):
        record=dict(job_state=state,queue='example',server='server.example.invalid',
                    Resource_List={'walltime':'240:00:00','ncpus':3},
                    resources_used={'walltime':'00:00:02','mem':'20kb'},comment='native status')
        record.update(updates)
        (self.root/'native.json').write_text(json.dumps({'Jobs':{'42.server.example.invalid':record}}))

    def test_config_supports_multiple_sites_and_no_transport(self):
        cfg=self.root/'profiles.json'
        cfg.write_text(json.dumps({'clusters':{
            'first':{'ssh_hops':['user@gateway.example.invalid','user@login.example.invalid'],
                     'work_root':'/shared/example/jobs','queue':'batch','walltime_seconds':86400,
                     'launcher_python':'/shared/example/bootstrap/bin/python3',
                     'compute_host':'compute-a.example.invalid','login_hosts':['login.example.invalid']},
            'second':{'work_root':str(self.root),'pbs_bin':str(self.bin),
                      'compute_host':self.hostname,'login_hosts':['login.example.invalid']}}}))
        first=pbs.load(cfg,'first'); second=pbs.load(cfg,'second')
        self.assertEqual(len(first.ssh_hops),2)
        self.assertEqual(first.launcher_python,'/shared/example/bootstrap/bin/python3')
        self.assertEqual(second.ssh_hops,())
        self.assertIsNone(second.walltime_seconds)

    def test_optional_process_observation_preserves_original_completion(self):
        directory = Path(self.submit())
        before = pbs.inspect(self.cluster, str(directory))
        for raw in ('broken', json.dumps({'job_id': '99.other'}), '['*2000+'0'+']'*2000):
            (directory/'process-usage.json').write_text(raw)
            observed = pbs.inspect(self.cluster, str(directory))
            self.assertEqual(observed['command_exit'], before['command_exit'])
            self.assertEqual(observed['status'], before['status'])
            self.assertEqual(observed['cost']['cpu_slot_seconds'], before['cost']['cpu_slot_seconds'])
            self.assertIn('process_usage_error', observed)
            self.assertIsNone(observed['cost']['sampled_cpu_seconds'])
        (directory/'process-usage.json').write_text(json.dumps(dict(
            job_id='42.server.example.invalid', sampled_cpu_seconds=2.5,
            sampled_peak_rss_bytes=1234, command_finished=True, scope='sampled')))
        observed = pbs.inspect(self.cluster, str(directory))
        self.assertEqual(observed['cost']['sampled_cpu_seconds'], 2.5)
        self.assertEqual(observed['cost']['sampled_peak_rss_bytes'], 1234)
        self.assertIsNone(observed['cost']['measured_cpu_seconds'])
        self.assertEqual(len([call for call in self.calls() if call[0] == 'qsub']), 1)

    @unittest.skipUnless(sys.platform == 'linux', 'Linux procfs observation.')
    def test_generated_launcher_preserves_child_only_signal_exit(self):
        for name, code, expected in (
                ('zero', 'raise SystemExit(0)', 0),
                ('seven', 'raise SystemExit(7)', 7),
                ('term', 'import os,signal; os.kill(os.getpid(), signal.SIGTERM)', 143),
                ('kill', 'import os,signal; os.kill(os.getpid(), signal.SIGKILL)', 137)):
            with self.subTest(payload=name):
                directory = self.submit(name=name, code=code)
                observed = pbs.inspect(self.cluster, directory)
                self.assertEqual(observed['command_exit']['exit_code'], expected)
                self.assertEqual(observed['status'], 'completed' if expected == 0 else 'failed')
                self.assertNotIn('Traceback', Path(directory, 'output.log').read_text())

    @unittest.skipUnless(sys.platform == 'linux', 'Linux procfs observation.')
    def test_generated_launcher_observes_payload_and_waited_children(self):
        code = '''import subprocess,sys,time
buffer=bytearray(8*1024**2)
child="import time; buffer=bytearray(8*1024**2); start=time.process_time();\\nwhile time.process_time()-start<1: pass\\ntime.sleep(.4)"
children=[subprocess.Popen([sys.executable,'-c',child]) for _ in range(2)]
start=time.process_time()
while time.process_time()-start<1: pass
for process in children: assert process.wait()==0
'''
        directory = self.submit(code=code)
        result = pbs.inspect(self.cluster, directory)
        self.assertEqual(result['command_exit']['exit_code'], 0)
        self.assertGreater(result['cost']['sampled_cpu_seconds'], 2)
        self.assertGreaterEqual(result['cost']['sampled_peak_rss_bytes'], 24*1024**2)
        self.assertIsNone(result['cost']['measured_cpu_seconds'])
        self.assertEqual(result['process_usage']['observed_processes'], 3)
        self.assertEqual(result['process_usage']['read_errors'], 0)
        self.assertTrue(result['process_usage']['command_finished'])

    @unittest.skipUnless(sys.platform == 'linux', 'Linux procfs observation.')
    def test_observation_write_failure_does_not_fail_payload(self):
        (self.root/'defer-command').touch()
        directory = Path(self.submit(code='print("scientific output")'))
        (directory/'process-usage.json.tmp').mkdir()
        value = subprocess.run(['sh', str(directory/'run.sh')],
            env=dict(os.environ, PBS_JOBID='42.server.example.invalid'))
        self.assertEqual(value.returncode, 0)
        result = pbs.inspect(self.cluster, str(directory))
        self.assertEqual(result['command_exit']['exit_code'], 0)
        self.assertIn('scientific output', (directory/'output.log').read_text())
        self.assertIsNone(result['cost']['sampled_cpu_seconds'])

    def test_nested_ssh_preserves_argument_boundaries_and_known_hosts(self):
        self.cluster.ssh_hops=('user@gateway.example.invalid','user@login.example.invalid')
        args=['sh','-c','printf %s "$HOME is not a local substitution"']
        with patch.object(pbs.subprocess,'run') as run:
            self.cluster.run(args,input='payload')
        outer=run.call_args.args[0]
        inner=shlex.split(outer[-1])
        self.assertEqual(shlex.split(inner[-1]),args)
        self.assertIn('StrictHostKeyChecking=yes',outer)
        self.assertNotIn('-A',outer)
        self.assertEqual(run.call_args.kwargs['input'],'payload')

    def test_default_compute_route_preserves_fqdn_through_new_submission(self):
        self.compute_fqdn = self.hostname+'.example.invalid'
        settings = placement_profile(self.root, {'default': self.compute_fqdn})
        del settings['destinations']['default']['ssh_hops']
        arguments = dict(work_root=str(self.root/'jobs'), pbs_bin=str(self.bin),
            compute_host=self.compute_fqdn, login_hosts=['login.example.invalid'], walltime_seconds=60, **settings)
        self.cluster = pbs.Cluster(**arguments)
        self.assertEqual(self.cluster.destinations['default']['compute_host'], self.compute_fqdn)
        (self.root/'defer-command').touch()
        original = pbs.Cluster.run
        routes = []
        def resolver(cluster, args, **options):
            if args[0] == 'ssh':
                routes.append(args[-2])
                if args[-2] != self.compute_fqdn:
                    raise subprocess.CalledProcessError(255, ['ssh'], stderr='Short names do not resolve here.')
                return original(cluster, shlex.split(args[-1]), **options)
            return original(cluster, args, **options)
        with patch.object(pbs.Cluster, 'run', resolver):
            directory = self.submit()
        self.assertEqual(routes, [self.compute_fqdn])
        self.assertEqual(sum(row[0] == 'qsub' for row in self.calls()), 1)
        self.assertEqual(json.loads(Path(directory, 'request.json').read_text())['compute_host'], self.hostname)
        # The normalized common profile may be serialized and reconstructed by
        # an adapter; its effective transport must survive that round trip.
        again = pbs.Cluster(**dict(arguments, destinations=self.cluster.destinations))
        self.assertEqual(again.destinations['default']['ssh_hops'], [self.compute_fqdn])
        self.assertEqual(again.destinations['default']['compute_host'], self.compute_fqdn)

    def test_explicit_resources_thread_environment_and_no_ambient_export(self):
        job=self.submit(code='import os,json; print(json.dumps(dict(os.environ)))',
                        env={'OMP_NUM_THREADS':'99','NUMBA_NUM_THREADS':'99','LABEL':'a b'})
        args=next(call for call in self.calls() if call[0] == 'qsub')
        self.assertIn('select=1:ncpus=3:mpiprocs=1:ompthreads=3:mem=2kb:host='+self.hostname,args)
        self.assertIn('walltime=168:00:00',args)
        self.assertNotIn('-V',args)
        self.assertEqual(args[args.index('-r')+1],'n')
        self.assertEqual(args[args.index('-k')+1],'oe')
        env=json.loads(Path(job,'output.log').read_text())
        self.assertTrue(all(env[k]=='3' for k in pbs.THREAD_ENV))
        self.assertEqual(env['LABEL'],'a b')

    def test_command_timing_survives_missing_scheduler_history_and_reentry(self):
        job = self.submit(code='import time; time.sleep(1.1)')
        original = Path(job, 'exit.json').read_bytes()
        receipt = json.loads(original)
        self.assertIsInstance(receipt['started_at'], int)
        self.assertGreaterEqual(receipt['finished_at'] - receipt['started_at'], 1)
        first = pbs.inspect(self.cluster, job)
        second = pbs.inspect(self.cluster, job)
        self.assertEqual(first['command_exit'], second['command_exit'])
        self.assertEqual(Path(job, 'exit.json').read_bytes(), original)
        self.assertEqual(sum(call[0] == 'qsub' for call in self.calls()), 1)

    def test_failed_command_retains_elapsed_timing_without_success(self):
        job = self.submit(code='import sys; sys.exit(17)')
        facts = pbs.inspect(self.cluster, job)
        self.assertEqual(facts['status'], 'failed')
        self.assertEqual(facts['command_exit']['exit_code'], 17)
        self.assertGreaterEqual(facts['command_exit']['finished_at'],
                                facts['command_exit']['started_at'])

    @unittest.skipUnless(importlib.util.find_spec('numba'), 'Optional Numba runtime is absent.')
    def test_submitted_script_initializes_numba_with_requested_threads(self):
        job = self.submit(code='import json; from numba import config,get_num_threads; '
            'print(json.dumps([config.NUMBA_NUM_THREADS,get_num_threads()]))',
            env={'NUMBA_NUM_THREADS':'99'})
        self.assertEqual(json.loads(Path(job, 'output.log').read_text()), [3, 3])

    def test_new_shared_command_refuses_inflating_profile_and_destination_minima(self):
        for owner in ('profile', 'destination'):
            with self.subTest(owner=owner):
                self.cluster.memory_reservation_bytes = 1024**3 + 1 if owner == 'profile' else None
                self.cluster.destinations['default']['memory_reservation_bytes'] = (
                    1024**3 + 1 if owner == 'destination' else 1)
                with self.assertRaises(pbs.PlacementUnavailable) as raised:
                    self.submit()
                self.assertIn('Shared commands reserve their declared memory',
                              raised.exception.facts['destinations']['default']['configuration']['reason'])
                self.assertFalse((self.root/'jobs'/'probe').exists())
                self.assertFalse((self.root/'calls.jsonl').exists())
                self.assertFalse((self.root/'probes.jsonl').exists())
        # A minimum below the actual demand does not limit useful computation.
        larger = pbs.submit(self.cluster, 'larger', [sys.executable, '-c', 'print("done")'],
                            cwd=str(self.root), memory_bytes=2*1024**3, threads=1)
        self.assertEqual(pbs.inspect(self.cluster, larger)['request']['memory_reservation_bytes'], 2*1024**3)

    def test_original_reservation_survives_profile_changes_and_reconnection(self):
        self.cluster.memory_reservation_bytes = 1024**3
        # Retain a command accepted by the earlier shared-minimum policy.
        with patch.object(pbs, '_new_allocation'):
            job = self.submit()
        original = Path(job, 'request.json').read_bytes()
        self.assertEqual(self.submit(), job)
        with self.assertRaises(pbs.PlacementUnavailable):
            self.submit(name='new-command')
        self.cluster.memory_reservation_bytes = 2*1024**3
        with self.assertRaisesRegex(ValueError, 'new name'):
            self.submit()
        self.assertEqual(pbs.inspect(self.cluster, job)['request']['memory_reservation_bytes'], 1024**3)
        self.assertEqual(Path(job, 'request.json').read_bytes(), original)
        self.assertEqual(sum(call[0] == 'qsub' for call in self.calls()), 1)

    def test_unchanged_allocation_reuses_original_without_rewriting_it(self):
        job = self.submit()
        original = Path(job, 'request.json').read_bytes()
        self.cluster.memory_reservation_bytes = 1025
        self.assertEqual(self.submit(), job)
        self.assertEqual(Path(job, 'request.json').read_bytes(), original)
        self.assertEqual(sum(call[0] == 'qsub' for call in self.calls()), 1)

    def test_legacy_explicit_destination_reuses_only_the_retained_physical_host(self):
        self.cluster.destinations.update(placement_profile(self.root, {'other': 'compute-b'})['destinations'])
        job = self.submit(destination='default')
        path = Path(job, 'request.json')
        retained = json.loads(path.read_text())
        del retained['placement_intent']  # Request fields produced before per-command placement.
        path.write_text(json.dumps(retained))
        original = {name: Path(job, name).read_bytes() for name in ('request.json', 'job_id', 'exit.json')}
        calls = (self.root/'calls.jsonl').read_bytes()
        probes = (self.root/'probes.jsonl').read_bytes()
        self.cluster.observation = None
        self.assertEqual(self.submit(destination='default'), job)
        self.cluster.destinations['renamed'] = self.cluster.destinations.pop('default')
        self.assertEqual(self.submit(destination='renamed'), job)
        self.assertEqual(self.submit(), job)
        for options in ({'destination': 'other'}, {'destination': 'renamed', 'sharing': 'shared'},
                        {'destination': 'renamed', 'compute_hosts': [self.hostname]},
                        {'destination': 'renamed', 'code': 'print("changed")'}):
            with self.subTest(options=options), self.assertRaisesRegex(ValueError, 'new name'):
                self.submit(**options)
        self.assertEqual((self.root/'calls.jsonl').read_bytes(), calls)
        self.assertEqual((self.root/'probes.jsonl').read_bytes(), probes)
        for name, value in original.items():
            self.assertEqual(Path(job, name).read_bytes(), value)

    def test_selected_profile_validates_reservation_without_observation(self):
        cfg = self.root/'profiles.json'
        selected = dict(work_root=str(self.root/'jobs'), compute_host=self.hostname,
                        login_hosts=['login.example.invalid'])
        for value in (0, -1, True, 1.5, '100'):
            cfg.write_text(json.dumps({'clusters': {'selected': dict(selected, memory_reservation_bytes=value)}}))
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, 'positive integer'):
                pbs.load(cfg, 'selected')
        cfg.write_text(json.dumps({'clusters': {
            'selected': dict(selected, memory_reservation_bytes=1024**3), 'unselected': {'invalid': True}}}))
        self.assertEqual(pbs.load(cfg, 'selected').memory_reservation_bytes, 1024**3)
        self.assertFalse((self.root/'calls.jsonl').exists())

    def test_login_host_is_not_an_execution_destination(self):
        with self.assertRaisesRegex(ValueError,'login host'):
            pbs.Cluster(work_root=str(self.root),compute_host='LOGIN.example.invalid',
                        login_hosts=['login.example.invalid'])
        self.assertFalse((self.root/'calls.jsonl').exists())

    def test_selected_profile_is_independent_of_other_profiles(self):
        cfg=self.root/'profiles.json'
        selected=dict(work_root=str(self.root/'jobs'),pbs_bin=str(self.bin),
                      compute_host=self.hostname,login_hosts=['login.example.invalid'],
                      queue='example',walltime_seconds=60, **placement_profile(self.root))
        for name, other in (
                ('alone', {}),
                ('alternate_queue', {'other':dict(selected,queue='example-alternate')}),
                ('unfinished', {'other':{'queue':'example-alternate'}})):
            with self.subTest(name=name):
                cfg.write_text(json.dumps({'clusters':dict(selected=selected,**other)}))
                cluster=pbs.load(cfg,'selected')
                self.assertEqual(cluster.queue,'example')
                job=pbs.submit(cluster,name,[sys.executable,'-c','print("selected runtime")'],
                               cwd=str(self.root),memory_bytes=1025,threads=1)
                self.assertEqual(pbs.inspect(cluster,job)['status'],'completed')
                self.assertEqual(pbs.tail(cluster,job).strip(),'selected runtime')
        submissions=[args for args in self.calls() if args[0]=='qsub']
        self.assertEqual(len(submissions),3)
        self.assertTrue(all(args[args.index('-q')+1]=='example' for args in submissions))

    def test_selected_profile_still_requires_valid_execution_settings(self):
        cfg=self.root/'profiles.json'
        selected=dict(work_root=str(self.root),compute_host='compute.example.invalid',
                      login_hosts=['login.example.invalid'])
        for change, message in ((dict(compute_host='LOGIN.example.invalid'),'login host'),
                                (dict(work_root='relative'),'absolute'),
                                (dict(walltime_seconds=0),'walltime_seconds')):
            with self.subTest(change=change):
                cfg.write_text(json.dumps({'clusters':{
                    'selected':dict(selected,**change),'other':selected}}))
                with self.assertRaisesRegex(ValueError,message): pbs.load(cfg,'selected')
        self.assertFalse((self.root/'calls.jsonl').exists())

    def test_misplaced_job_does_not_start_science(self):
        destination = 'different-compute'
        self.cluster.destinations = placement_profile(self.root, {'default': destination})['destinations']
        (self.root/'vnodes.json').write_text(json.dumps({destination: dict(state='free',
            resources_available=dict(host=destination, ncpus=64, mem='128gb'))}))
        job=self.submit(code='from pathlib import Path; Path("science-started").touch()')
        state=pbs.inspect(self.cluster,job)
        self.assertEqual(state['exit_code'],125)
        self.assertFalse((self.root/'science-started').exists())
        self.assertIn('Unexpected execution host',pbs.tail(self.cluster,job))

    def test_actual_compute_host_survives_missing_pbs_history(self):
        job=self.submit()
        self.assertEqual(pbs.inspect(self.cluster,job)['execution']['hostname'].lower(), self.hostname)

    def test_foreground_script_cannot_be_run_without_pbs_allocation(self):
        job=self.submit()
        result=subprocess.run(['sh',str(Path(job,'run.sh'))],env={'PATH':os.defpath})
        self.assertEqual(result.returncode,125)
        self.assertIn('PBS allocation required',Path(job,'output.log').read_text())

    def test_no_hidden_walltime_and_explicit_override(self):
        self.cluster.walltime_seconds=None
        with self.assertRaisesRegex(ValueError,'walltime_seconds'):
            self.submit()
        self.assertFalse((self.root/'jobs').exists())
        self.submit(walltime_seconds=100*3600+61)
        self.assertIn('walltime=100:01:01',next(call for call in self.calls() if call[0] == 'qsub'))

    def test_completed_command_survives_missing_scheduler_history(self):
        job=self.submit()
        state=pbs.inspect(self.cluster,job)
        self.assertEqual(state['status'],'completed')
        self.assertEqual(state['command_exit']['exit_code'],0)
        self.assertEqual(pbs.tail(self.cluster,job).strip(),'done')

    def test_original_completion_recovers_lost_submission_identity(self):
        job = self.submit()
        Path(job, 'job_id').unlink()
        state = pbs.inspect(self.cluster, job)
        self.assertEqual(state['status'], 'completed')
        self.assertEqual(state['job_id'], state['command_exit']['job_id'])
        self.assertEqual(len([call for call in self.calls() if call[0] == 'qsub']), 1)
        self.assertFalse(Path(job, 'job_id').exists())

    def test_nonzero_exit_and_no_scientific_interpretation(self):
        job=self.submit(code='raise SystemExit(17)')
        state=pbs.inspect(self.cluster,job)
        self.assertEqual(state['status'],'failed')
        self.assertEqual(state['exit_code'],17)
        self.assertNotIn('converged',state)

    def test_command_environment_does_not_change_completion_receipt(self):
        for code in (0, 17):
            with self.subTest(exit_code=code):
                job=self.submit(name=f'environment-{code}',
                    code='import os,json; print(json.dumps(dict(os.environ))); '
                         f'raise SystemExit({code})',
                    env={'PATH':str(self.bin), 'PBS_JOBID':'child-value',
                         'LABEL':'spaces; $(false) "quoted"\nsecond line'})
                observed=json.loads(Path(job,'output.log').read_text())
                self.assertEqual(observed['PATH'],str(self.bin))
                self.assertEqual(observed['PBS_JOBID'],'child-value')
                self.assertEqual(observed['LABEL'],'spaces; $(false) "quoted"\nsecond line')
                state=pbs.inspect(self.cluster,job)
                self.assertEqual(state['status'],'completed' if code==0 else 'failed')
                self.assertEqual(state['exit_code'],code)
                self.assertEqual(state['command_exit']['job_id'],'42.server.example.invalid')
                self.assertGreater(state['command_exit']['finished_at'],0)

    def test_command_paths_and_arguments_keep_their_literal_meaning(self):
        directory=self.root/'run=1 quoted'
        directory.mkdir()
        executable=directory/'compute=phase'
        marker=self.root/'executed.json'
        executable.write_text('#!'+sys.executable+'\n'
            'import json,os,sys\nfrom pathlib import Path\n'
            f'Path({str(marker)!r}).write_text(json.dumps(sys.argv[1:]))\n'
            'raise SystemExit(int(os.environ["RESULT_CODE"]))\n')
        executable.chmod(0o700)
        spellings=[str(executable),str(executable.relative_to(self.root)),executable.name]
        for index,spelling in enumerate(spellings):
            for code,args in [(0,[]),(17,['a b','literal=$(false)',"quote'\nnext"])]:
                with self.subTest(spelling=index,exit_code=code):
                    marker.unlink(missing_ok=True)
                    job=pbs.submit(self.cluster,f'literal-{index}-{code}',[spelling,*args],
                        cwd=str(self.root),memory_bytes=1025,threads=3,
                        env={'PATH':str(directory),'RESULT_CODE':str(code),'PBS_JOBID':'child-value'})
                    self.assertTrue(marker.exists(),Path(job,'output.log').read_text())
                    self.assertEqual(json.loads(marker.read_text()),args)
                    state=pbs.inspect(self.cluster,job)
                    self.assertEqual(state['status'],'completed' if code==0 else 'failed')
                    self.assertEqual(state['exit_code'],code)
                    self.assertEqual(state['command_exit']['job_id'],'42.server.example.invalid')

    def test_external_commands_are_neither_shell_builtins_nor_exec_options(self):
        (self.root/'defer-command').touch()
        marker=self.root/'external-command.json'
        arguments=['nonempty','a b','x=y','$(false)','--']
        names=('test','true','printf','exec','-c','--','-a','-l')
        for name in names:
            executable=self.bin/name
            executable.write_text('#!'+sys.executable+'\n'
                'import json,os,sys\nfrom pathlib import Path\n'
                f'Path({str(marker)!r}).write_text(json.dumps(sys.argv[1:]))\n'
                'raise SystemExit(int(os.environ["RESULT_CODE"]))\n')
            executable.chmod(0o700)
        shells=[['sh']]
        if shutil.which('bash'):
            shells.append(['bash','--posix'])
        if shutil.which('dash'):
            shells.append(['dash'])
        for shell in shells:
            for index,name in enumerate(names):
                for code,args in ((0,arguments),(17,[]),(17,arguments)):
                    with self.subTest(shell=shell,command=name,exit_code=code):
                        marker.unlink(missing_ok=True)
                        job=pbs.submit(self.cluster,f'{shell[0]}-{index}-{code}-{len(args)}',
                            [name,*args],cwd=str(self.root),memory_bytes=1025,threads=1,
                            env={'PATH':str(self.bin),'RESULT_CODE':str(code)})
                        completed=subprocess.run([*shell,str(Path(job,'run.sh'))],
                            env={'PATH':os.defpath,'PBS_JOBID':'42.server.example.invalid'},
                            capture_output=True,text=True,timeout=5)
                        self.assertTrue(marker.exists(),Path(job,'output.log').read_text())
                        self.assertEqual(json.loads(marker.read_text()),args)
                        self.assertEqual(completed.returncode,code)
                        state=pbs.inspect(self.cluster,job)
                        self.assertEqual(state['exit_code'],code)
                        self.assertEqual(state['status'],'completed' if code==0 else 'failed')

    def test_external_path_search_preserves_order_empty_entries_and_environment(self):
        (self.root/'defer-command').touch()
        marker=self.root/'path-command.json'
        selected=self.root/'selected path=1 [literal]\n'
        selected.mkdir()
        blocked=self.root/'not-executable'; blocked.mkdir()
        (blocked/'-c').write_text('not executable\n')
        directory=self.root/'directory-command'; (directory/'-c').mkdir(parents=True)
        missing=self.root/'missing'
        inherited={'program':'preserved', 'executable':'unchanged',
                   'remaining':'a b\nnext', 'path':'literal=$(false)', 'IFS':' ,'}
        arguments=['a b',"quote'\nnext",'x=y','--']
        for folder,label in ((self.root,'cwd'),(selected,'selected')):
            executable=folder/'-c'
            executable.write_text('#!'+sys.executable+'\n'
                'import json,os,sys\nfrom pathlib import Path\n'
                f'Path({str(marker)!r}).write_text(json.dumps(dict(selected={label!r}, '
                f'args=sys.argv[1:], env={{k:os.environ[k] for k in {list(inherited)!r}}})))\n'
                'raise SystemExit(17)\n')
            executable.chmod(0o700)
        cases=[
            ('', 'cwd', 17),
            (str(selected)+':', 'selected', 17),
            (':'+str(selected), 'cwd', 17),
            (str(missing)+':', 'cwd', 17),
            (str(missing)+'::'+str(selected), 'cwd', 17),
            ('./'+selected.name, 'selected', 17),
            (str(blocked)+':'+str(directory)+':'+str(selected), 'selected', 17),
            (str(missing), None, 127),
            (str(blocked), None, 126),
        ]
        shells=[['sh']]
        if shutil.which('bash'): shells.append(['bash','--posix'])
        if shutil.which('dash'): shells.append(['dash'])
        for shell in shells:
            for index,(search_path,selection,code) in enumerate(cases):
                with self.subTest(shell=shell,case=index):
                    marker.unlink(missing_ok=True)
                    job=pbs.submit(self.cluster,f'path-{shell[0]}-{index}',
                        ['-c',*arguments],cwd=str(self.root),memory_bytes=1025,threads=1,
                        env={'PATH':search_path, 'IFS':inherited['IFS']})
                    completed=subprocess.run([*shell,str(Path(job,'run.sh'))],
                        env={'PATH':os.defpath,'PBS_JOBID':'42.server.example.invalid',**inherited},
                        capture_output=True,text=True,timeout=5)
                    self.assertEqual(completed.returncode,code,Path(job,'output.log').read_text())
                    if selection is None:
                        self.assertFalse(marker.exists())
                    else:
                        observed=json.loads(marker.read_text())
                        self.assertEqual(observed['selected'],selection)
                        self.assertEqual(observed['args'],arguments)
                        self.assertEqual(observed['env'],inherited)
                    state=pbs.inspect(self.cluster,job)
                    self.assertEqual(state['exit_code'],code)
                    self.assertEqual(state['status'],'failed')

    def test_exec_time_path_failures_try_later_programs_but_real_exits_do_not(self):
        (self.root/'defer-command').touch()
        first=self.root/'first'; first.mkdir()
        later=self.root/'later'; later.mkdir()
        marker=self.root/'selected-command'
        blocked=self.root/'blocked-interpreter'
        blocked.write_text('#!/bin/sh\nexit 0\n'); blocked.chmod(0o600)
        shells=[['sh']]
        if shutil.which('bash'): shells.append(['bash','--posix'])
        if shutil.which('dash'): shells.append(['dash'])
        for name in ('program', '-c', 'key=value'):
            (later/name).write_text('#!/bin/sh\nprintf later > '+shlex.quote(str(marker))+'\nexit 17\n')
            (later/name).chmod(0o700)
            for failure, expected in (('missing',17), ('blocked',17), ('exit126',126), ('exit127',127)):
                if failure.startswith('exit'):
                    body='#!/bin/sh\nprintf first > '+shlex.quote(str(marker))+'\nexit '+str(expected)+'\n'
                else:
                    body='#!'+str(blocked if failure=='blocked' else self.root/'missing-interpreter')+'\n'
                (first/name).write_text(body); (first/name).chmod(0o700)
                for shell in shells:
                    with self.subTest(program=name,failure=failure,shell=shell):
                        marker.unlink(missing_ok=True)
                        job=pbs.submit(self.cluster,f'lookup-{shell[0]}-{name.replace("=", "-")}-{failure}'.replace('--','-'),
                            [name],cwd=str(self.root),memory_bytes=1025,threads=1,
                            env={'PATH':str(first)+':'+str(later)})
                        result=subprocess.run([*shell,str(Path(job,'run.sh'))],
                            env={'PATH':os.defpath,'PBS_JOBID':'42.server.example.invalid'},
                            capture_output=True,text=True,timeout=5)
                        self.assertEqual(result.returncode,expected,Path(job,'output.log').read_text())
                        self.assertEqual(marker.read_text(),'first' if failure.startswith('exit') else 'later')
                        self.assertEqual(pbs.inspect(self.cluster,job)['exit_code'],expected)

    def test_launcher_is_separate_from_the_command_environment(self):
        launcher=self.root/'launcher python'
        launcher.symlink_to(sys.executable)
        self.cluster.launcher_python=str(launcher)
        command=self.bin/'key=value'
        command.write_text('#!/bin/sh\nprintf "%s\\n" "$PYTHONHOME" "$PYTHONPATH" "$LABEL"\nexit 17\n')
        command.chmod(0o700)
        job=pbs.submit(self.cluster,'separate-launcher',['key=value'],cwd=str(self.root),
            memory_bytes=1025,threads=1,
            env={'PATH':str(self.bin), 'PYTHONHOME':'not-a-python-home',
                 'PYTHONPATH':'not-a-python-path', 'LABEL':'literal value'})
        self.assertEqual(Path(job,'output.log').read_text().splitlines(),
                         ['not-a-python-home','not-a-python-path','literal value'])
        self.assertEqual(pbs.inspect(self.cluster,job)['exit_code'],17)

    def test_runtime_startup_failure_keeps_a_failed_receipt(self):
        job=pbs.submit(self.cluster,'missing-runtime',['unavailable-runtime'],
            cwd=str(self.root),memory_bytes=1025,threads=1,env={'PATH':str(self.bin)})
        state=pbs.inspect(self.cluster,job)
        self.assertEqual(state['status'],'failed')
        self.assertEqual(state['exit_code'],127)

    def test_native_commands_preserve_signal_defaults(self):
        (self.root/'defer-command').touch()
        self.cluster.launcher_python=sys.executable
        shells=[['sh']]
        if shutil.which('bash'): shells.append(['bash','--posix'])
        if shutil.which('dash'): shells.append(['dash'])
        for name in ('SIGPIPE','SIGXFZ','SIGXFSZ'):
            if not hasattr(signal,name): continue
            marker=self.root/('survived-'+name)
            command=['/bin/sh','-c',f'kill -{name[3:]} $$; printf survived > '+shlex.quote(str(marker))]
            reference=subprocess.run(command,capture_output=True)
            self.assertEqual(reference.returncode,-getattr(signal,name))
            self.assertFalse(marker.exists())
            for shell in shells:
                with self.subTest(signal=name,shell=shell):
                    job=pbs.submit(self.cluster,f'signal-{name}-{shell[0]}',command,
                        cwd=str(self.root),memory_bytes=1025,threads=1)
                    result=subprocess.run([*shell,str(Path(job,'run.sh'))],
                        env={'PATH':os.defpath,'PBS_JOBID':'42.server.example.invalid'},
                        capture_output=True,timeout=5)
                    self.assertEqual(result.returncode,128-reference.returncode)
                    self.assertFalse(marker.exists())
                    state=pbs.inspect(self.cluster,job)
                    self.assertEqual(state['status'],'failed')
                    self.assertEqual(state['exit_code'],128-reference.returncode)

    def test_native_commands_preserve_job_locale_and_explicit_overrides(self):
        (self.root/'defer-command').touch()
        self.cluster.launcher_python=sys.executable
        shells=[['sh']]
        if shutil.which('bash'): shells.append(['bash','--posix'])
        if shutil.which('dash'): shells.append(['dash'])
        command=['/bin/sh','-c',
            'printf "%s\\n" "${LANG+x}:$LANG" "${LC_CTYPE+x}:$LC_CTYPE" "${LC_ALL+x}:$LC_ALL"; '
            "printf '\\303\\251\\n' | "+shlex.quote(shutil.which('grep'))+" -q '^[[:alpha:]]$'"]
        cases=[
            ({},{}), ({'LANG':'C'},{}), ({'LANG':'C','LC_CTYPE':'C'},{}),
            ({'LANG':'C','LC_CTYPE':''},{}), ({'LANG':'POSIX','LC_CTYPE':'POSIX'},{}),
            ({'LANG':'C','LC_ALL':'C'},{}),
            ({},{'LANG':'C'}), ({},{'LC_CTYPE':'C'}),
            ({'LANG':'C','LC_CTYPE':'C'},{'LC_CTYPE':''}),
            ({'LANG':'C','LC_CTYPE':'C'},{'LANG':'POSIX','LC_ALL':'C'}),
        ]
        for index,(inherited,overrides) in enumerate(cases):
            environment={'PATH':os.defpath,'PBS_JOBID':'42.server.example.invalid',**inherited}
            reference=subprocess.run(command,env=dict(environment,**overrides),capture_output=True)
            for shell in shells:
                with self.subTest(case=index,shell=shell):
                    job=pbs.submit(self.cluster,f'locale-{index}-{shell[0]}',command,
                        cwd=str(self.root),memory_bytes=1025,threads=1,env=overrides)
                    result=subprocess.run([*shell,str(Path(job,'run.sh'))],
                        env=environment,capture_output=True,timeout=5)
                    self.assertEqual(Path(job,'output.log').read_bytes(),reference.stdout+reference.stderr)
                    self.assertEqual(result.returncode,reference.returncode)
                    state=pbs.inspect(self.cluster,job)
                    self.assertEqual(state['exit_code'],reference.returncode)
                    self.assertEqual(state['status'],'completed' if reference.returncode==0 else 'failed')

    def test_unavailable_launcher_keeps_a_failed_receipt_without_running_command(self):
        self.cluster.launcher_python=str(self.root/'missing-python')
        job=self.submit(name='missing-launcher')
        state=pbs.inspect(self.cluster,job)
        self.assertEqual(state['status'],'failed')
        self.assertNotEqual(state['exit_code'],0)
        self.assertNotIn('done',Path(job,'output.log').read_text())

    def test_first_start_waits_for_original_directory_then_executes_once(self):
        (self.root/'defer-command').touch()
        code = ('import os; from pathlib import Path\n'
                'try: os.fstat(3)\n'
                'except OSError: pass\n'
                'else: raise AssertionError("native diagnostic descriptor reached payload")\n'
                'Path("science").open("x").write("retained")\n')
        with patch.object(pbs, '_DIRECTORY_WAIT_SECONDS', 4):
            job = Path(self.submit(code=code))
        original = {name: (job/name).read_bytes() for name in ('request.json', 'job_id', 'run.sh')}
        spool = self.root/'spooled.sh'
        spool.write_bytes(original['run.sh'])
        hidden = self.root/'not-yet-visible'
        job.rename(hidden)
        process = subprocess.Popen(['sh', str(spool)],
            env={'PATH': os.defpath, 'PBS_JOBID': '42.server.example.invalid'},
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            # The accepted script is already spooled, but the compute-side
            # directory is absent for more than one actual readiness attempt.
            time.sleep(1.1)
            self.assertIsNone(process.poll())
            self.assertFalse((self.root/'science').exists())
            hidden.rename(job)
            stdout, stderr = process.communicate(timeout=8)
            self.assertEqual(process.returncode, 0, stderr)
            self.assertEqual(pbs.inspect(self.cluster, str(job))['status'], 'completed')
            self.assertEqual((self.root/'science').read_text(), 'retained')
            self.assertEqual(self.submit(code=code), str(job))
            self.assertEqual({name: (job/name).read_bytes() for name in original}, original)
            self.assertEqual(sum(call[0] == 'qsub' for call in self.calls()), 1)
        finally:
            if process.poll() is None:
                process.kill()
                process.communicate()

    def test_unavailable_startup_keeps_native_diagnostic_and_never_replays_original(self):
        (self.root/'defer-command').touch()
        code = 'from pathlib import Path; Path("science").touch()'
        with patch.object(pbs, '_DIRECTORY_WAIT_SECONDS', 1):
            job = Path(self.submit(code=code))
        original = {name: (job/name).read_bytes() for name in ('request.json', 'job_id', 'run.sh')}
        spool = self.root/'spooled.sh'
        spool.write_bytes(original['run.sh'])
        hidden = self.root/'unavailable'
        job.rename(hidden)
        result = subprocess.run(['sh', str(spool)], capture_output=True, text=True,
            env={'PATH': os.defpath, 'PBS_JOBID': '42.server.example.invalid'}, timeout=5)
        self.assertEqual(result.returncode, 125)
        self.assertIn('PBS operational directory unavailable; command not started', result.stderr)
        marker = 'autoTQFT PBS receipt unavailable: '
        receipt = json.loads(next(line[len(marker):] for line in result.stderr.splitlines()
                                 if line.startswith(marker)))
        self.assertEqual(receipt['job_id'], '42.server.example.invalid')
        self.assertEqual(receipt['exit_code'], 125)
        self.assertIsNone(receipt['started_at'])
        self.assertFalse(job.exists())  # No shadow original is manufactured.
        self.assertFalse((self.root/'science').exists())
        hidden.rename(job)
        self.assertEqual(self.submit(code=code), str(job))
        self.assertEqual({name: (job/name).read_bytes() for name in original}, original)
        # Native stdout is positive external evidence, not a forged shared
        # receipt. Without that observation the ordinary reader stays unknown.
        self.assertEqual(pbs.inspect(self.cluster, str(job))['status'], 'unknown')
        self.assertEqual(sum(call[0] == 'qsub' for call in self.calls()), 1)
        (self.root/'defer-command').unlink()
        independent = self.submit(name='next-command')
        self.assertEqual(pbs.inspect(self.cluster, independent)['status'], 'completed')
        self.assertFalse((self.root/'science').exists())

    def test_failed_receipt_write_preserves_command_result_in_native_diagnostic(self):
        # Failure after a real payload exit must not turn into a pre-start
        # failure or imply permission to repeat the completed command.
        (self.root/'defer-command').touch()
        code = ('from pathlib import Path; '
                'Path("jobs/probe/exit.json.tmp").mkdir(); raise SystemExit(7)')
        job = self.submit(code=code)
        result = subprocess.run(['sh', str(Path(job)/'run.sh')], capture_output=True, text=True,
            env={'PATH': os.defpath, 'PBS_JOBID': '42.server.example.invalid'}, timeout=5)
        self.assertEqual(result.returncode, 7)
        marker = 'autoTQFT PBS receipt unavailable: '
        receipt = json.loads(next(line[len(marker):] for line in result.stderr.splitlines()
                                 if line.startswith(marker)))
        self.assertEqual(receipt['exit_code'], 7)
        self.assertIsInstance(receipt['started_at'], int)
        self.assertFalse(Path(job, 'exit.json').exists())
        self.assertEqual(pbs.inspect(self.cluster, job)['status'], 'unknown')

    def test_termination_is_failed_without_scheduler_history(self):
        (self.root/'defer-command').touch()
        shells=[['sh']]
        if shutil.which('bash'):
            shells.append(['bash','--posix'])
        if shutil.which('dash'):
            shells.append(['dash'])
        for shell in shells:
            for sig in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT, signal.SIGKILL):
                with self.subTest(shell=shell,signal=sig):
                    name=f'{shell[0]}-{sig.name}'
                    started=self.root/(name+'-started')
                    finished=self.root/(name+'-finished')
                    job=self.submit(name=name,
                        code=f'from pathlib import Path; import time; '
                             f'Path({str(started)!r}).touch(); time.sleep(30); '
                             f'Path({str(finished)!r}).touch()')
                    process=subprocess.Popen([*shell,str(Path(job,'run.sh'))],
                        env={'PATH':os.defpath,'PBS_JOBID':'42.server.example.invalid'},
                        start_new_session=True)
                    try:
                        deadline=time.monotonic()+5
                        while not started.exists() and time.monotonic()<deadline:
                            time.sleep(.01)
                        self.assertTrue(started.exists())
                        os.killpg(process.pid,sig)
                        process.wait(timeout=5)
                        self.assertFalse(finished.exists())
                        state=pbs.inspect(self.cluster,job)
                        self.assertEqual(state['status'],'unknown' if sig==signal.SIGKILL else 'failed')
                        if sig==signal.SIGKILL:
                            self.assertNotIn('command_exit',state)
                        else:
                            self.assertEqual(state['exit_code'],128+sig)
                    finally:
                        if process.poll() is None:
                            os.killpg(process.pid,signal.SIGKILL)
                            process.wait(timeout=5)

    def test_existing_directory_never_resubmits(self):
        code='from pathlib import Path; Path("science").open("x").write("retained")'
        job=self.submit(code=code)
        self.assertEqual(self.submit(code=code), job)
        with self.assertRaisesRegex(ValueError, 'changed PBS command'): self.submit()
        self.assertEqual(sum(x[0]=='qsub' for x in self.calls()),1)
        self.assertEqual((self.root/'science').read_text(),'retained')
        self.assertEqual(pbs.inspect(self.cluster,job)['status'],'completed')

    def test_single_host_defaults_are_effectively_equal_without_rewriting(self):
        for explicit in (False, True):
            with self.subTest(explicit=explicit):
                kwargs = {'compute_hosts': [self.hostname]} if explicit else {}
                job = self.submit(name='explicit' if explicit else 'implicit', **kwargs)
                original = Path(job, 'request.json').read_bytes()
                equivalent = self.hostname.upper()+'.example.invalid'
                opposite = {} if explicit else {'compute_hosts': [equivalent]}
                self.assertEqual(self.submit(name=Path(job).name, **opposite), job)
                self.assertEqual(Path(job, 'request.json').read_bytes(), original)
                with self.assertRaisesRegex(ValueError, 'authorized compute hosts'):
                    self.submit(name=Path(job).name, compute_hosts=[self.hostname, 'another.example.invalid'])
        self.assertEqual(sum(x[0]=='qsub' for x in self.calls()), 2)

    def test_hostname_spellings_do_not_change_original_selected_host(self):
        job = self.submit()
        original = Path(job, 'request.json').read_bytes()
        self.cluster.compute_host = self.hostname.upper().split('.')[0]+'.example.invalid'
        self.assertEqual(self.submit(), job)
        self.assertEqual(Path(job, 'request.json').read_bytes(), original)
        self.assertEqual(sum(x[0]=='qsub' for x in self.calls()), 1)

    def test_changed_authorization_is_not_equivalent(self):
        self.cluster.destinations = placement_profile(self.root, {'default': self.hostname,
            'another': 'another', 'third': 'third'})['destinations']
        job = self.submit(compute_hosts=[self.hostname, 'another.example.invalid'])
        original = Path(job, 'request.json').read_bytes()
        self.assertEqual(self.submit(compute_hosts=[
            'another.example.invalid', self.hostname, 'another.example.invalid']), job)
        for hosts in ([self.hostname], [self.hostname, 'third.example.invalid']):
            with self.subTest(hosts=hosts), self.assertRaisesRegex(ValueError, 'changed PBS command'):
                self.submit(compute_hosts=hosts)
        self.assertEqual(Path(job, 'request.json').read_bytes(), original)
        self.assertEqual(sum(x[0]=='qsub' for x in self.calls()), 1)

    def test_lost_submission_response_reconnects_without_repeating_science(self):
        original=self.cluster.run
        def lost(args,**kwargs):
            value=original(args,**kwargs)
            if args[:2]==['sh','-c'] and 'mkdir --' in kwargs.get('input', ''):
                raise subprocess.TimeoutExpired('control connection',30)
            return value
        with patch.object(self.cluster,'run',side_effect=lost):
            with self.assertRaises(subprocess.TimeoutExpired): self.submit()
        job=str(self.root/'jobs/probe')
        self.assertEqual(pbs.inspect(self.cluster,job)['status'],'completed')
        self.assertEqual(self.submit(), job)
        self.assertEqual(sum(x[0]=='qsub' for x in self.calls()),1)

    def test_command_completion_does_not_hide_scheduler_cleanup(self):
        job=self.submit(); self.native('E')
        state=pbs.inspect(self.cluster,job)
        self.assertEqual(state['status'],'exiting')
        self.assertEqual(state['command_exit']['exit_code'],0)
        self.assertEqual(state['resources']['walltime'],'240:00:00')
        self.assertEqual(state['request']['walltime_seconds'],7*86400)

    def test_native_terminal_exit_and_accounting_are_preserved(self):
        job=self.submit(); Path(job,'exit.json').unlink()
        self.native('F',Exit_status=0)
        state=pbs.inspect(self.cluster,job)
        self.assertEqual(state['status'],'completed')
        self.assertEqual(state['usage']['mem'],'20kb')
        self.native('F',Exit_status=-29)
        self.assertEqual(pbs.inspect(self.cluster,job)['status'],'failed')

    def test_disabled_history_cannot_hide_live_scheduler_occupation(self):
        job=self.submit(); self.native('E'); original=self.cluster.run
        def history_disabled(args,**kwargs):
            if Path(args[0]).name=='qstat' and '-x' in args:
                return subprocess.CompletedProcess(args,0,'{}','history disabled')
            return original(args,**kwargs)
        with patch.object(self.cluster,'run',side_effect=history_disabled):
            self.assertEqual(pbs.inspect(self.cluster,job)['status'],'exiting')

    def test_history_is_queried_after_a_job_leaves_live_listing(self):
        job=self.submit(); Path(job,'exit.json').unlink(); original=self.cluster.run
        def historical(args,**kwargs):
            if Path(args[0]).name=='qstat' and '-x' in args:
                data={'Jobs':{'42.server.example.invalid':{'job_state':'F','Exit_status':0}}}
                return subprocess.CompletedProcess(args,0,json.dumps(data),'')
            return original(args,**kwargs)
        with patch.object(self.cluster,'run',side_effect=historical):
            self.assertEqual(pbs.inspect(self.cluster,job)['status'],'completed')

    def test_absent_history_and_receipt_remain_unknown(self):
        job=self.submit(); Path(job,'exit.json').unlink()
        self.assertEqual(pbs.inspect(self.cluster,job)['status'],'unknown')
        Path(job,'job_id').unlink()
        self.assertEqual(pbs.inspect(self.cluster,job)['status'],'submission_unknown')

    def retained_jobs(self, count):
        """Small original-record fixtures; no new commands or scientific work."""
        jobs = []
        for index in range(count):
            directory = self.root/'jobs'/f'observed-{index:03d}'; directory.mkdir(parents=True)
            request = dict(cwd=str(self.root), command=[sys.executable, '-c', 'pass'],
                           threads=2, memory_bytes=64*1024**2, walltime_seconds=600,
                           compute_host=self.hostname)
            (directory/'request.json').write_text(json.dumps(request))
            (directory/'job_id').write_text(f'{index+42}.server.example.invalid')
            jobs.append(str(directory))
        return jobs

    def test_inventory_follows_the_configured_root_and_preserves_originals(self):
        jobs = self.retained_jobs(2)
        root = Path(self.cluster.work_root)
        alias = self.root / "pool alias ' [literal]"
        alias.symlink_to(root, target_is_directory=True)
        chained = self.root / 'chained-pool'
        chained.symlink_to(alias.name, target_is_directory=True)
        # Root traversal must not expand into other trees linked below it.
        outside = self.root / 'outside'; outside.mkdir()
        (outside / 'request.json').write_text('{"threads": 7}')
        (root / 'other-tree').symlink_to(outside, target_is_directory=True)
        original = {str(p): p.read_bytes() for job in jobs for p in Path(job).iterdir()}
        request = json.loads(Path(jobs[0], 'request.json').read_text())
        for selected in (str(root), str(alias), str(chained), str(alias) + '///'):
            with self.subTest(root=selected):
                self.cluster.work_root = selected
                observed = pbs.requests(self.cluster)
                self.assertEqual([Path(row['directory']).resolve() for row in observed],
                                 [Path(job).resolve() for job in jobs])
                self.assertEqual([row['request'] for row in observed], [request] * 2)
                self.assertEqual(pbs.requests(self.cluster, [selected + '/observed-000']),
                                 [dict(directory=selected + '/observed-000', request=request)])
        self.assertEqual({str(p): p.read_bytes() for job in jobs for p in Path(job).iterdir()}, original)

    def test_inventory_distinguishes_empty_directories_from_unavailable_roots(self):
        empty = self.root / 'empty'; empty.mkdir()
        alias = self.root / 'empty-alias'; alias.symlink_to(empty, target_is_directory=True)
        for selected in (empty, alias):
            self.cluster.work_root = str(selected)
            self.assertEqual(pbs.requests(self.cluster), [])
        missing = self.root / 'missing'
        broken = self.root / 'broken'; broken.symlink_to(missing, target_is_directory=True)
        ordinary = self.root / 'ordinary'; ordinary.write_text('not a pool')
        file_alias = self.root / 'file-alias'; file_alias.symlink_to(ordinary)
        loop = self.root / 'loop'; loop.symlink_to(loop.name)
        for selected in (missing, broken, ordinary, file_alias, loop):
            with self.subTest(root=selected):
                self.cluster.work_root = str(selected)
                with self.assertRaises(subprocess.CalledProcessError):
                    pbs.requests(self.cluster)

    def test_selected_name_lookup_distinguishes_absence_from_incomplete_originals(self):
        jobs = self.retained_jobs(1)
        root = Path(self.cluster.work_root)
        missing = root/'absent'
        incomplete = root/'unfinished'; incomplete.mkdir()
        broken = root/'broken'; broken.symlink_to(missing)
        malformed = root/'malformed'; malformed.mkdir()
        (malformed/'request.json').write_bytes(b'not-json\0\xff')
        paths = [jobs[0], str(missing), str(incomplete), str(broken), str(malformed)]
        originals = pbs.requests(self.cluster, paths, allow_missing=True)
        self.assertIn('request', originals[0])
        self.assertEqual(originals[1], {'directory': str(missing), 'status': 'absent'})
        self.assertTrue(all(row['status'] == 'observation_unavailable' for row in originals[2:]))
        self.assertEqual(pbs.requests(self.cluster, [str(missing)])[0]['status'], 'observation_unavailable')
        with self.assertRaises(ValueError):
            pbs.requests(self.cluster, allow_missing=True)

    def test_malformed_native_row_preserves_other_originals_and_retained_receipt(self):
        jobs = self.retained_jobs(131)
        run = self.cluster.run
        cases = [None, [], {}, {'job_state': []}, {'job_state': 'F', 'Exit_status': '0'},
                 {'job_state': 'F', 'Resource_List': []},
                 {'job_state': 'F', 'Resource_List': {'select': []}},
                 {'job_state': 'F', 'resources_used': []}]
        for malformed in cases:
            with self.subTest(record=malformed):
                def observe(args, **kwargs):
                    if Path(args[0]).name == 'qstat':
                        records = {key: {'job_state': 'F', 'Exit_status': 0,
                                        'resources_used': {'walltime': '00:00:03'}}
                                   for key in args[args.index('json')+1:]}
                        if '171.server.example.invalid' in records:
                            records['171.server.example.invalid'] = malformed
                        return subprocess.CompletedProcess(args, 150, json.dumps({'Jobs': records}), 'native row unavailable')
                    return run(args, **kwargs)
                with patch.object(self.cluster, 'run', side_effect=observe):
                    observed = pbs.inspect_many(self.cluster, jobs)
                self.assertEqual([row['directory'] for row in observed], jobs)
                self.assertEqual(observed[129]['status'], 'observation_unavailable')
                self.assertEqual(observed[129]['control_error']['exit_code'], 150)
                self.assertEqual(observed[129]['control_error']['message'], 'native row unavailable')
                self.assertEqual(usage(observed)['known_cpu_slot_seconds'], 130*6)
                self.assertEqual(usage(observed)['incomplete_jobs'], ['observed-129'])
        Path(jobs[129], 'exit.json').write_text(json.dumps(
            dict(job_id='171.server.example.invalid', exit_code=0, started_at=10, finished_at=15)))
        with patch.object(self.cluster, 'run', side_effect=observe):
            observed = pbs.inspect_many(self.cluster, jobs)
        self.assertEqual(observed[129]['status'], 'observation_unavailable')
        self.assertEqual(observed[129]['cost']['cpu_slot_seconds'], 10)
        self.assertEqual(usage(observed)['known_cpu_slot_seconds'], 130*6+10)

    def test_cost_only_inspection_retains_status_and_cost_without_reading_output(self):
        jobs = self.retained_jobs(2)
        for index, job in enumerate(jobs):
            Path(job, 'output.log').write_text('retained output\n')
            Path(job, 'exit.json').write_text(json.dumps(dict(
                job_id=f'{42+index}.server.example.invalid', exit_code=0, started_at=10, finished_at=13)))
        expected = pbs.inspect_many(self.cluster, jobs)
        run = self.cluster.run
        def without_output(args, **kwargs):
            self.assertTrue('/output.log' not in kwargs.get('input', ''), 'Unexpected output read.')
            return run(args, **kwargs)
        with patch.object(self.cluster, 'run', side_effect=without_output):
            observed = pbs.inspect_many(self.cluster, jobs, include_output=False)
            self.assertEqual(pbs.inspect(self.cluster, jobs[0], include_output=False), observed[0])
        self.assertEqual(observed, [{key: value for key, value in row.items() if key != 'output_tail'}
                                    for row in expected])

    def test_batch_keeps_all_jobs_with_bounded_control_calls_and_no_writes(self):
        jobs = self.retained_jobs(131)
        original = {str(path): path.read_bytes() for job in jobs for path in Path(job).iterdir()}
        calls, run = [], self.cluster.run
        def observe(args, **kwargs):
            calls.append(args)
            if Path(args[0]).name == 'qstat':
                records = {key: {'job_state': 'F', 'Exit_status': 0,
                                'resources_used': {'walltime': '00:00:03', 'cput': '00:00:00'}}
                           for key in args[args.index('json')+1:]}
                return subprocess.CompletedProcess(args, 0, json.dumps({'Jobs': records}), '')
            return run(args, **kwargs)
        with patch.object(self.cluster, 'run', side_effect=observe):
            self.assertEqual(pbs.inspect_many(self.cluster, []), [])
            self.assertEqual(calls, [])
            observed = pbs.inspect_many(self.cluster, jobs)
        self.assertEqual(len(calls), 4)  # Two groups: records + live query each.
        self.assertEqual([row['directory'] for row in observed], jobs)
        self.assertEqual(usage(observed)['known_cpu_slot_seconds'], 131*6)
        self.assertEqual(usage(observed)['status'], 'complete')
        self.assertTrue(all(row['cost']['measured_cpu_seconds'] is None for row in observed))
        self.assertEqual({str(path): path.read_bytes() for job in jobs for path in Path(job).iterdir()}, original)

    def test_batch_partial_native_success_history_and_retained_exit_are_distinct(self):
        jobs = self.retained_jobs(4)
        Path(jobs[2], 'exit.json').write_text(json.dumps({'job_id': '44.server.example.invalid',
            'exit_code': 17, 'started_at': 100, 'finished_at': 105}))
        # The last submission has no known native identity and must stay visible.
        Path(jobs[3], 'job_id').unlink()
        calls, run = [], self.cluster.run
        def observe(args, **kwargs):
            calls.append(args)
            if Path(args[0]).name != 'qstat':
                return run(args, **kwargs)
            if '-x' in args:
                self.assertEqual(args[args.index('json')+1:], ['43.server.example.invalid', '44.server.example.invalid'])
                record = {'43.server.example.invalid': {'job_state': 'F', 'Exit_status': 0,
                          'resources_used': {'walltime': '00:00:07'}}}
            else:
                record = {'42.server.example.invalid': {'job_state': 'R',
                          'resources_used': {'walltime': '00:00:02'}}}
            return subprocess.CompletedProcess(args, 153, json.dumps({'Jobs': record}), 'qstat: Unknown Job Id')
        with patch.object(self.cluster, 'run', side_effect=observe):
            observed = pbs.inspect_many(self.cluster, jobs)
        self.assertEqual(len(calls), 3)
        self.assertEqual([row['status'] for row in observed], ['running', 'completed', 'failed', 'submission_unknown'])
        costs = usage(observed)
        self.assertEqual(costs['known_cpu_slot_seconds'], 2*(2+7+5))
        self.assertEqual(costs['incomplete_jobs'], ['observed-000', 'observed-003'])

    def test_batch_absence_cannot_mask_access_failure_or_corrupt_output(self):
        jobs = self.retained_jobs(2)
        run = self.cluster.run
        record = {'Jobs': {'42.server.example.invalid': {'job_state': 'R'}}}
        for output in (json.dumps(record), 'incomplete json', 'null', '{"Jobs": []}',
                       '{"Jobs": {"42.server.example.invalid": {}}}'):
            with self.subTest(output=output):
                calls = []
                def observe(args, **kwargs):
                    if Path(args[0]).name != 'qstat':
                        return run(args, **kwargs)
                    calls.append(args)
                    return subprocess.CompletedProcess(args, 150, output,
                        'qstat: Unknown Job Id\nqstat: permission denied')
                with patch.object(self.cluster, 'run', side_effect=observe):
                    observed = pbs.inspect_many(self.cluster, jobs)
                self.assertEqual(len(calls), 1)
                self.assertEqual(observed[1]['status'], 'observation_unavailable')
                self.assertEqual(observed[0]['status'], 'running' if output == json.dumps(record) else 'observation_unavailable')
                self.assertEqual(len(usage(observed)['incomplete_jobs']), 2)
                self.assertEqual(observed[1]['control_error']['exit_code'], 150)
                self.assertIn('permission denied', observed[1]['control_error']['message'])

    def test_unreadable_or_invalid_record_preserves_other_jobs_and_batches(self):
        jobs = self.retained_jobs(131)
        receipt = Path(jobs[129], 'exit.json')
        receipt.write_text('invalid receipt')
        original, run = {str(p): p.read_bytes() for job in jobs for p in Path(job).iterdir()}, self.cluster.run
        def observe(args, **kwargs):
            if Path(args[0]).name == 'qstat':
                records = {key: {'job_state': 'F', 'Exit_status': 0,
                                'resources_used': {'walltime': '00:00:03'}}
                           for key in args[args.index('json')+1:]}
                self.assertNotIn('171.server.example.invalid', records)
                return subprocess.CompletedProcess(args, 0, json.dumps({'Jobs': records}), '')
            return run(args, **kwargs)
        for mode in (0, 0o600):
            with self.subTest(mode=mode):
                receipt.chmod(mode)
                try:
                    with patch.object(self.cluster, 'run', side_effect=observe):
                        observed = pbs.inspect_many(self.cluster, jobs)
                finally:
                    receipt.chmod(0o600)
                self.assertEqual([row['directory'] for row in observed], jobs)
                self.assertEqual(observed[129]['status'], 'observation_unavailable')
                self.assertEqual(observed[129]['control_error']['error_type'],
                                 'CalledProcessError' if mode == 0 else 'JSONDecodeError')
                self.assertNotIn('command_exit', observed[129])
                self.assertEqual(usage(observed)['known_cpu_slot_seconds'], 130*6)
                self.assertEqual(usage(observed)['incomplete_jobs'], ['observed-129'])
        self.assertEqual({str(p): p.read_bytes() for job in jobs for p in Path(job).iterdir()}, original)

    def test_failed_batch_transfer_keeps_earlier_and_later_observations(self):
        jobs = self.retained_jobs(257)
        calls, run = [], self.cluster.run
        for failure in ('timeout', 'framing'):
            with self.subTest(failure=failure):
                def observe(args, **kwargs):
                    calls.append(args)
                    if Path(args[0]).name == 'qstat':
                        records = {key: {'job_state': 'F', 'Exit_status': 0,
                                        'resources_used': {'walltime': '00:00:03'}}
                                   for key in args[args.index('json')+1:]}
                        return subprocess.CompletedProcess(args, 0, json.dumps({'Jobs': records}), '')
                    if 'observed-128/request.json' in kwargs.get('input', ''):
                        if failure == 'timeout':
                            raise subprocess.TimeoutExpired(args, 30, stderr='record transfer lost')
                        return subprocess.CompletedProcess(args, 0, '{}\0', '')
                    return run(args, **kwargs)
                with patch.object(self.cluster, 'run', side_effect=observe):
                    observed = pbs.inspect_many(self.cluster, jobs)
                self.assertEqual([row['directory'] for row in observed], jobs)
                self.assertEqual(usage(observed)['known_cpu_slot_seconds'], 129*6)
                self.assertEqual(len(usage(observed)['incomplete_jobs']), 128)
                self.assertEqual(observed[-1]['status'], 'completed')

    def test_binary_records_keep_other_originals_across_batches(self):
        jobs = self.retained_jobs(131)
        Path(jobs[1], 'submission.err').write_bytes(b'warning\xff\0')
        Path(jobs[128], 'submission.err').write_bytes(b'warning\0\xff')
        receipt = Path(jobs[129], 'exit.json')
        run = self.cluster.run
        def observe(args, **kwargs):
            if Path(args[0]).name == 'qstat':
                records = {key: {'job_state': 'F', 'Exit_status': 0,
                                'resources_used': {'walltime': '00:00:03'}}
                           for key in args[args.index('json')+1:]}
                return subprocess.CompletedProcess(args, 0, json.dumps({'Jobs': records}), '')
            return run(args, **kwargs)
        for raw in (None, b'\xff', b'\0'):
            with self.subTest(receipt=raw):
                if raw is not None:
                    receipt.write_bytes(raw)
                original = {str(p): p.read_bytes() for job in jobs for p in Path(job).iterdir()}
                with patch.object(self.cluster, 'run', side_effect=observe) as calls:
                    observed = pbs.inspect_many(self.cluster, jobs, include_output=False)
                self.assertEqual([row['directory'] for row in observed], jobs)
                self.assertEqual(len(calls.call_args_list), 4)
                costs = usage(observed)
                self.assertEqual(costs['known_cpu_slot_seconds'], (131 if raw is None else 130)*6)
                self.assertEqual(costs['incomplete_jobs'], [] if raw is None else ['observed-129'])
                self.assertEqual({str(p): p.read_bytes() for job in jobs for p in Path(job).iterdir()}, original)

    def test_binary_submission_diagnostic_is_bounded_without_authorizing_retry(self):
        jobs = self.retained_jobs(2)
        Path(jobs[1], 'job_id').unlink()
        warning = b'x'*5000 + b'warning\xff\0diagnostic\n'
        Path(jobs[1], 'submission.err').write_bytes(warning)
        rows = pbs.inspect_many(self.cluster, jobs)
        self.assertEqual(rows[1]['status'], 'submission_unknown')
        self.assertIsNone(rows[1]['job_id'])
        self.assertEqual(rows[1]['submission_diagnostic'], warning.decode('utf-8', errors='replace').strip()[-4000:])
        self.assertEqual(len(pbs.requests(self.cluster)), 2)
        self.assertFalse(any(call[0] in ('qsub', 'qdel', 'qalter') for call in self.calls()))

    def test_encoded_read_failure_is_not_an_absent_or_empty_record(self):
        jobs = self.retained_jobs(2)
        native = {}
        for index, job in enumerate(jobs):
            identifier = f'{index+42}.server.example.invalid'
            Path(job, 'exit.json').write_text(json.dumps(dict(job_id=identifier, exit_code=0,
                                                            started_at=10, finished_at=13)))
            native[identifier] = dict(job_state='F', Exit_status=0,
                                      resources_used={'walltime': '00:00:03'})
        (self.root/'native.json').write_text(json.dumps({'Jobs': native}))
        for filename in ('request.json', 'job_id', 'exit.json', 'stop.json',
                         'execution.json', 'submission.err', 'output.log'):
            with self.subTest(filename=filename):
                path = Path(jobs[1], filename)
                saved = path.read_bytes() if path.exists() else None
                path.unlink(missing_ok=True)
                try:
                    for state in ('absent', 'empty', 'unreadable'):
                        with self.subTest(state=state):
                            if state != 'absent':
                                path.write_bytes(b'')
                            if state == 'unreadable':
                                path.chmod(0)
                            observed = pbs.inspect_many(self.cluster, jobs)
                            self.assertEqual(observed[0]['status'], 'completed')
                            unavailable = filename == 'request.json' or state == 'unreadable' and filename != 'output.log'
                            self.assertEqual(observed[1]['status'], 'observation_unavailable' if unavailable else 'completed')
                            self.assertEqual(usage(observed)['known_cpu_slot_seconds'], 6 if unavailable else 12)
                            if state == 'unreadable':
                                key = 'output_error' if filename == 'output.log' else 'control_error'
                                self.assertEqual(observed[1][key]['error_type'], 'CalledProcessError')
                                self.assertNotEqual(observed[1][key]['exit_code'], 0)
                finally:
                    if path.exists():
                        path.chmod(0o600)
                    path.write_bytes(saved) if saved is not None else path.unlink(missing_ok=True)

    def test_damaged_encoded_payload_or_status_is_local_to_its_original(self):
        jobs = self.retained_jobs(2)
        Path(jobs[1], 'exit.json').write_text('{}')
        self.native(state='F', Exit_status=0, resources_used={'walltime': '00:00:03'})
        run = self.cluster.run
        for failure in ('payload', 'reader_status', 'encoder_status'):
            with self.subTest(failure=failure):
                def damaged(args, **kwargs):
                    result = run(args, **kwargs)
                    if '/exit.json' in kwargs.get('input', ''):
                        fields = result.stdout.split('\0')
                        offset = 2*(7+2)  # Second original's receipt; all outer frames remain intact.
                        if failure == 'encoder_status':
                            fields[offset+1] = '2'
                        else:
                            fields[offset] = ('invalid%base64' if failure == 'payload' else
                                              base64.b64encode(b'{}\0invalid-status').decode('ascii'))
                        result.stdout = '\0'.join(fields)
                    return result
                with patch.object(self.cluster, 'run', side_effect=damaged):
                    observed = pbs.inspect_many(self.cluster, jobs)
                self.assertEqual(observed[0]['status'], 'completed')
                self.assertEqual(observed[1]['status'], 'observation_unavailable')
                self.assertEqual(usage(observed)['known_cpu_slot_seconds'], 6)
                self.assertEqual(usage(observed)['incomplete_jobs'], ['observed-001'])

    def test_malformed_live_and_history_replies_retain_native_diagnostics(self):
        job = self.submit()
        run = self.cluster.run
        for stage in ('live', 'history'):
            for code in (0, 150):
                with self.subTest(stage=stage, code=code):
                    def observe(args, **kwargs):
                        if Path(args[0]).name != 'qstat':
                            return run(args, **kwargs)
                        if stage == 'history' and '-x' not in args:
                            return subprocess.CompletedProcess(args, 0, '{}', '')
                        return subprocess.CompletedProcess(args, code, 'partial JSON',
                                                           'x'*4500+'permission denied')
                    with patch.object(self.cluster, 'run', side_effect=observe):
                        row = pbs.inspect(self.cluster, job)
                    self.assertEqual(row['status'], 'observation_unavailable')
                    self.assertEqual(row['command_exit']['exit_code'], 0)
                    self.assertEqual(row['control_error']['error_type'], 'JSONDecodeError')
                    self.assertEqual(row['control_error']['exit_code'], code)
                    self.assertEqual(len(row['control_error']['message']), 4000)
                    self.assertTrue(row['control_error']['message'].endswith('permission denied'))

    def test_batch_rejects_incomplete_record_transfer_before_querying_native_jobs(self):
        jobs = self.retained_jobs(1)
        with patch.object(self.cluster, 'run', return_value=subprocess.CompletedProcess(['sh'], 0, '{}\0', '')) as run:
            observed = pbs.inspect_many(self.cluster, jobs)
        self.assertEqual(observed[0]['status'], 'observation_unavailable')
        self.assertIn('record framing', observed[0]['control_error']['message'])
        self.assertEqual(usage(observed)['status'], 'partial')
        self.assertEqual(run.call_count, 1)

    def test_transport_error_preserves_exit_without_claiming_scheduler_release(self):
        job=self.submit(); original=self.cluster.run
        def fail(args,**kwargs):
            if Path(args[0]).name=='qstat':
                return subprocess.CompletedProcess(args,255,'','connection lost')
            return original(args,**kwargs)
        with patch.object(self.cluster,'run',side_effect=fail):
            observed = pbs.inspect(self.cluster,job)
        self.assertEqual(observed['status'], 'observation_unavailable')
        self.assertIsNone(observed['native_state'])
        self.assertEqual(observed['command_exit']['exit_code'], 0)
        self.assertEqual(observed['control_error']['exit_code'], 255)
        self.assertEqual(observed['control_error']['message'], 'connection lost')
        self.assertNotIn('exit_code', observed)

    def test_failed_history_query_preserves_failed_command_receipt(self):
        job=self.submit(code='raise SystemExit(17)'); original=self.cluster.run
        def fail_history(args,**kwargs):
            if Path(args[0]).name=='qstat' and '-x' in args:
                raise subprocess.TimeoutExpired(['private-transport'],30,stderr=b'history unavailable')
            return original(args,**kwargs)
        with patch.object(self.cluster,'run',side_effect=fail_history):
            observed = pbs.inspect(self.cluster,job)
        self.assertEqual(observed['status'], 'observation_unavailable')
        self.assertEqual(observed['command_exit']['exit_code'], 17)
        self.assertIn('history unavailable', observed['control_error']['message'])
        self.assertNotIn('private-transport', json.dumps(observed))

    def test_query_failure_does_not_hide_invalid_receipt_or_confirm_deletion(self):
        job=self.submit(); original=self.cluster.run
        def fail(args,**kwargs):
            if Path(args[0]).name=='qstat':
                return subprocess.CompletedProcess(args,150,'','scheduler unavailable')
            return original(args,**kwargs)
        with patch.object(self.cluster,'run',side_effect=fail):
            receipt = Path(job, 'exit.json')
            value = json.loads(receipt.read_text()); value['job_id'] = '43.server.example.invalid'
            receipt.write_text(json.dumps(value))
            observed = pbs.inspect(self.cluster,job)
            self.assertEqual(observed['status'], 'observation_unavailable')
            self.assertIn('different PBS job', observed['control_error']['message'])
            self.assertNotIn('command_exit', observed)
            receipt.unlink()
            pbs.stop(self.cluster,job)
            observed = pbs.inspect(self.cluster,job)
            self.assertEqual(observed['status'], 'observation_unavailable')
            self.assertTrue(observed['stop_requested'])
            self.assertNotIn('command_exit', observed)
            Path(job, 'stop.json').write_text('{"job_id":"43.server.example.invalid"}')
            observed = pbs.inspect(self.cluster,job)
            self.assertEqual(observed['status'], 'observation_unavailable')
            self.assertIn('different PBS job', observed['control_error']['message'])
            self.assertNotIn('stop_requested', observed)

    def test_control_diagnostics_do_not_include_argv_or_unbounded_output(self):
        error = subprocess.CalledProcessError(150, ['private-transport', 'credential-argument'],
                                             output='private-stdout', stderr='x'*5000+'native reason')
        observed = pbs.control_error(error)
        self.assertEqual(observed['exit_code'],150)
        self.assertEqual(len(observed['message']),4000)
        self.assertTrue(observed['message'].endswith('native reason'))
        for private in ('private-transport','credential-argument','private-stdout'):
            self.assertNotIn(private,json.dumps(observed))
        self.assertIn('timed out', pbs.control_error(subprocess.TimeoutExpired(['private'],30))['message'])

    def test_receipt_from_another_job_is_rejected(self):
        job=self.submit(); p=Path(job,'exit.json'); d=json.loads(p.read_text())
        d['job_id']='43.server.example.invalid'; p.write_text(json.dumps(d))
        observed = pbs.inspect(self.cluster,job)
        self.assertEqual(observed['status'], 'observation_unavailable')
        self.assertIn('different PBS job', observed['control_error']['message'])
        self.assertNotIn('command_exit', observed)

    def test_command_quoting_and_live_log_are_plain_files(self):
        value='spaces; $(touch UNWANTED) `touch ALSO_UNWANTED` "quoted"\nsecond line'
        job=pbs.submit(self.cluster,'quoting',[sys.executable,'-c','import sys; print(sys.argv[1],end="")',value],
                       cwd=str(self.root),memory_bytes=1024,threads=1)
        self.assertEqual(pbs.tail(self.cluster,job),value)
        self.assertFalse((self.root/'UNWANTED').exists())
        self.assertFalse((self.root/'ALSO_UNWANTED').exists())

    def test_explicit_walltime_change_and_stop_use_native_commands(self):
        job=self.submit(); self.native('R')
        state=pbs.set_walltime(self.cluster,job,10*86400)
        self.assertEqual(state['resources']['walltime'],'240:00:00')
        pbs.stop(self.cluster,job)
        self.assertTrue((self.root/'cancelled').exists())
        self.assertIn(['qalter','-l','walltime=240:00:00','42.server.example.invalid'],self.calls())
        self.assertEqual(pbs.inspect(self.cluster,job)['status'],'running')

    def test_confirmed_deletion_without_command_exit_is_not_invented_success(self):
        job=self.submit(); Path(job,'exit.json').unlink()
        pbs.stop(self.cluster,job)
        state=pbs.inspect(self.cluster,job)
        self.assertEqual(state['status'],'stopped')
        self.assertTrue(state['stop_requested'])
        self.assertNotIn('exit_code',state)

    def test_walltime_refusal_does_not_stop_or_replace_the_job(self):
        job=self.submit(); self.native('R'); original=self.cluster.run
        def refuse(args,**kwargs):
            if Path(args[0]).name=='qalter':
                raise subprocess.CalledProcessError(159,args,stderr='Unauthorized Request')
            return original(args,**kwargs)
        with patch.object(self.cluster,'run',side_effect=refuse):
            with self.assertRaises(subprocess.CalledProcessError):
                pbs.set_walltime(self.cluster,job,8*86400)
        self.assertEqual(pbs.inspect(self.cluster,job)['status'],'running')
        self.assertFalse((self.root/'cancelled').exists())
        self.assertEqual(sum(x[0]=='qsub' for x in self.calls()),1)


if __name__=='__main__':
    unittest.main()
