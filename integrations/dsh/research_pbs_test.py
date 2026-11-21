"""Real confined commands with scheduler fixtures; not native site qualification."""

import json
import os
from pathlib import Path
import shutil
import shlex
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from unittest.mock import patch

from research_files import Files, remote_call
from research_files_test import linux_arguments_fixture, linux_arguments_platform, check_optional_telemetry_replies
from autotqft.execution import pbs
from autotqft.execution.placement_test_support import profile as placement_profile, native_code, collecting_observer


def fixture(root):
    """Only the scheduler is replaced. Commands outlive the submitting client."""
    root = Path(root).resolve()
    binaries = root / 'pbs-bin'
    binaries.mkdir()
    jobs = root / 'pbs-jobs'
    jobs.mkdir()
    body = '''import json, os, signal, subprocess, sys
from pathlib import Path
root = Path(__file__).parent.parent
name = Path(sys.argv[0]).name
with (root/'calls.jsonl').open('a') as f:
    f.write(json.dumps([name, *sys.argv[1:]])+'\\n')
if name == 'qsub':
    job = Path(sys.argv[-1]).parent
    # Unique path per submission; repeat qsub would execute a second command.
    process = subprocess.Popen(['sh', sys.argv[-1]],
        env={'PATH': os.defpath, 'PBS_JOBID': '42.server.example.invalid'},
        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        start_new_session=True)
    (job/'fixture-pid').write_text(str(process.pid))
    print('42.server.example.invalid')
elif name == 'qstat':
    print('qstat: Unknown Job Id', file=sys.stderr)
    sys.exit(153)
elif name == 'qdel':
    for path in (root/'pbs-jobs').glob('*/fixture-pid'):
        try: os.killpg(int(path.read_text()), signal.SIGTERM)
        except ProcessLookupError: pass
'''
    body = body.replace("if name == 'qsub':", native_code()+"\nif name == 'qsub':")
    for name in ('qsub', 'qstat', 'qdel', 'pbsnodes'):
        path = binaries / name
        path.write_text('#!' + sys.executable + '\n' + body)
        path.chmod(0o700)
    hostname = subprocess.check_output(['hostname', '-s'], text=True).strip().lower()
    return dict(work_root=str(jobs), pbs_bin=str(binaries), compute_host=hostname,
                login_hosts=['login.example.invalid'], walltime_seconds=600, **placement_profile(root))


def recovery_fixture(root):
    """Two scheduler destinations; the admitted command really executes once.

    The first destination is initially eligible but its fixture job queues.
    Explicit adverse controls introduce a queue-label mismatch.
    This is a controlled scheduler, not qualification of a live PBS site.
    """
    config = fixture(root)
    root = Path(root)
    actual = config['compute_host']
    (root/'fixture-host').write_text(actual)
    body = '''import fcntl,json,os,subprocess,sys
from pathlib import Path
root=Path(__file__).parent.parent
name=Path(sys.argv[0]).name
actual=(root/'fixture-host').read_text()
waiting=root/'waiting-job.json'
lock=(root/'scheduler.lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX)
with (root/'calls.jsonl').open('a') as f: f.write(json.dumps([name,*sys.argv[1:]])+'\\n')
def start(saved):
    saved['state']='R';waiting.write_text(json.dumps(saved))
    job=Path(saved['directory'])
    p=subprocess.Popen(['sh',str(job/'run.sh')],env={'PATH':os.defpath,'PBS_JOBID':'41.server.example.invalid'},
      stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True)
    (job/'fixture-pid').write_text(str(p.pid))
if name=='qsub':
    job=Path(sys.argv[-1]).parent
    request=json.loads((job/'request.json').read_text())
    saved={'directory':str(job),'state':'Q','select':next(a[7:] for a in sys.argv if a.startswith('select='))}
    waiting.write_text(json.dumps(saved))
    if request['compute_host']==actual: start(saved)
    if (root/'accepted-without-identity').exists(): sys.exit(1)
    print('41.server.example.invalid')
elif name=='qstat':
    if '-Qf' in sys.argv:
        print(json.dumps({'Queue':{'example':{'enabled':'True','started':'True',
          'default_chunk':{'main_pool':'True'},'resources_max':{'ncpus':8,'mem':'60gb'}}}}))
    elif '-Bf' in sys.argv: print(json.dumps({'Server':{'server.example.invalid':{'default_queue':'example'}}}))
    elif waiting.exists() and sys.argv[-1]=='41.server.example.invalid':
        saved=json.loads(waiting.read_text())
        record={'job_state':saved['state'],'queue':'example','server':'server.example.invalid',
          'qtime':'Mon Jan 01 00:00:00 2024','Hold_Types':'n','comment':'Not Running: Insufficient amount of resource: host',
          'Resource_List':{'select':saved['select'],'ncpus':1,'mem':'64mb','walltime':'00:10:00'}}
        record.update(saved.get('evidence',{}))
        receipt=Path(saved['directory'])/'exit.json'
        if receipt.exists(): record.update(job_state='F',Exit_status=json.loads(receipt.read_text())['exit_code'])
        print(json.dumps({'Jobs':{'41.server.example.invalid':record}}))
    else:
        print('qstat: Unknown Job Id',file=sys.stderr);sys.exit(153)
elif name=='qalter':
    saved=json.loads(waiting.read_text())
    if (root/'deny-adjustment').exists():
        print('qalter: Unauthorized Request',file=sys.stderr);sys.exit(159)
    if (root/'start-race').exists():
        saved['state']='R';waiting.write_text(json.dumps(saved))
    if saved['state'] not in ('Q','H','W'):
        print('qalter: Cannot modify attribute while job is running',file=sys.stderr);sys.exit(150)
    saved['select']=next(a[7:] for a in sys.argv if a.startswith('select='))
    waiting.write_text(json.dumps(saved))
    if not (root/'defer-adjusted').exists(): start(saved)
elif name=='qdel':
    saved=json.loads(waiting.read_text())
    if (root/'start-race').exists():
        (Path(saved['directory'])/'execution.json').write_text(json.dumps({'hostname':'unavailable.example.invalid'}))
    if (root/'delayed-delete').exists():
        saved['state']='E';waiting.write_text(json.dumps(saved))
    else: waiting.unlink()
elif name=='qmgr':
    print('Resource main_pool\\n    type = boolean\\n    flag = h\\n\\nResource site_label\\n    type = string\\n    flag = h\\n\\nResource custom_memory\\n    type = long\\n    flag = nh')
elif name=='pbsnodes':
    print(json.dumps({'nodes':{
      'unavailable.example.invalid':{'state':'free','resources_available':{'host':'unavailable.example.invalid','ncpus':8,'mem':'60gb','main_pool': not (root/'default-ineligible').exists()}},
      actual:{'state':'free','resources_available':{'host':actual,'ncpus':0,'mem':'60gb'}},
      actual+'-main':{'state':'free','resources_available':{'host':actual,'main_pool':'True','ncpus':8,'mem':'@'+actual,'site_label':'qualified','custom_memory':128}},
      'unrelated[0]':{'state':'offline','resources_available':{}}
    }}))
'''
    for name in ('qsub', 'qstat', 'qdel', 'qalter', 'pbsnodes', 'qmgr'):
        path = root/'pbs-bin'/name
        path.write_text('#!'+sys.executable+'\n'+body)
        path.chmod(0o700)
    settings = placement_profile(root, {'default': 'unavailable', 'alternate': actual})
    del settings['destinations']['alternate']  # Exposed through the hosted grant below.
    return {**config, **settings,
            'queue': 'example', 'compute_host': 'unavailable.example.invalid'}, actual


class PBSFilesTest(unittest.TestCase):
    def test_selected_batch_reads_only_originals_and_preserves_per_job_failures(self):
        self.retained_rows([dict(name=name, status='completed', requirements={'threads': 1},
                                usage={'walltime': '00:00:04'})
                            for name in ('selected', 'other', 'broken')])
        (self.files.pool/'broken/request.json').write_bytes(b'not JSON')
        originals = pbs.requests
        inspected = pbs.inspect_many
        with patch.object(pbs, 'requests', wraps=originals) as requests, \
             patch.object(pbs, 'inspect_many', wraps=inspected) as reads, self.stale_local_pool():
            observed = self.files.job(names=['selected', 'broken'])
        self.assertEqual(requests.call_count, 1)
        self.assertEqual(requests.call_args.args[1], [str(self.files.pool/n) for n in ('selected', 'broken')])
        self.assertEqual(reads.call_args.args[1], [str(self.files.pool/'selected')])
        by_name = {row['name']: row for row in observed['jobs']}
        self.assertEqual(set(by_name), {'selected', 'broken'})
        self.assertEqual(by_name['selected']['status'], 'completed')
        self.assertEqual(by_name['broken']['status'], 'observation_unavailable')
        self.assertFalse(observed['inventory_complete'])
        self.assertNotIn('output_tail', by_name['selected'])
        request = self.files.pool/'other/request.json'
        value = json.loads(request.read_bytes()); value['cwd'] = str(self.root)
        request.write_text(json.dumps(value))
        with patch.object(pbs, 'inspect_many', side_effect=AssertionError('No unauthorized observation')):
            refused = self.files.job(names=['other'])
        self.assertEqual(refused['status'], 'observation_unavailable')
        self.assertEqual(refused['jobs'], [])

    def directory(self, name):
        return self.files.pool / self.files.job(name)['name']

    @contextmanager
    def stale_root_resolution(self):
        selected = Path(self.config['pbs']['work_root'])
        stale = self.root/'stale-pool'; stale.mkdir(exist_ok=True)
        resolve = Path.resolve
        def outdated(path, *args, **kwargs):
            return stale if path == selected else resolve(path, *args, **kwargs)
        with patch.object(Path, 'resolve', outdated):
            yield

    def test_named_operations_use_owner_root_despite_stale_host_resolution(self):
        self.retained_rows([dict(name='original', status='completed', requirements={'threads': 2},
                                usage={'walltime': '00:00:07'})])
        alias = self.root/'linked-pool'; alias.symlink_to(self.files.pool, target_is_directory=True)
        self.config['pbs']['work_root'] = str(alias)
        with self.stale_root_resolution():
            files = Files(self.config)
            named = files.job('original')
            self.assertEqual(named['status'], 'completed')
            self.assertEqual(files.job(details=True)['jobs'], [{k: v for k, v in named.items() if k != 'output_tail'}])
            self.assertEqual(files.job()['jobs'][0]['status'], named['status'])
            self.assertEqual(files.usage()['known_cpu_slot_seconds'], 14)
            self.assertEqual(files.usage()['execution_root'], str(alias))
            with patch.object(pbs, 'stop') as stop:
                files.job('original', stop=True)
                self.assertEqual(stop.call_args.args[1], str(alias/'original'))
            with patch.object(pbs, 'retarget', wraps=lambda cluster, directory, **unused: pbs.inspect(cluster, directory)) as adjust:
                files.job('original', destination='default')
                self.assertEqual(adjust.call_args.args[1], str(alias/'original'))
            other = self.root/'other'; other.mkdir()
            foreign = Files(dict(self.config, workspace=str(other)))
            for options in ({}, {'stop': True}, {'destination': 'default'}):
                with self.assertRaisesRegex(ValueError, 'another research workspace'):
                    foreign.job('original', **options)
            self.assertEqual(foreign.job()['jobs'], [])

    def test_configured_pool_alias_still_checks_workspace_separation(self):
        alias = self.root/'workspace-alias'; alias.symlink_to(self.workspace, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, 'separate'):
            Files(dict(self.config, pbs=dict(self.config['pbs'], work_root=str(alias))))

    @contextmanager
    def stale_local_pool(self):
        """Only the file host's view is stale; owner-side shell reads remain real."""
        exists, glob, opened = Path.exists, Path.glob, Path.open
        def absent(path):
            return False if path.is_relative_to(self.files.pool) else exists(path)
        def empty(path, pattern):
            return iter(()) if path.is_relative_to(self.files.pool) else glob(path, pattern)
        def forbidden(path, *args, **kwargs):
            if path.is_relative_to(self.files.pool):
                raise AssertionError('PBS records/output must be read at their execution owner.')
            return opened(path, *args, **kwargs)
        with patch.object(Path, 'exists', absent), patch.object(Path, 'glob', empty), \
                patch.object(Path, 'open', forbidden):
            yield

    def test_owner_observations_survive_stale_local_inventory_and_output(self):
        alias = self.root / 'linked-pool'
        alias.symlink_to(self.files.pool, target_is_directory=True)
        self.config['pbs']['work_root'] = str(alias)
        self.files = Files(self.config)
        output = b'x'*20000 + b'\0\xfforiginal output\n'
        for state in ('Q', 'R', 'E', 'F'):
            with self.subTest(state=state):
                self.retained_rows([dict(name='original', status='completed', native_state=state,
                                        requirements={'threads': 2}, usage={'walltime': '00:00:07'})])
                (self.directory('original')/'output.log').write_bytes(output)
                original = {p.name: p.read_bytes() for p in (self.directory('original')).iterdir()}
                with self.stale_local_pool():
                    named = Files(self.config).job('original')
                    listed = Files(self.config).job()['jobs']
                    costs = Files(self.config).usage()
                self.assertEqual(named['native_state'], state)
                self.assertEqual(listed[0]['native_state'], state)
                self.assertEqual(listed[0]['cost']['cpu_slot_seconds'], named['cost']['cpu_slot_seconds'])
                self.assertEqual(named['output_tail'], output[-16000:].decode('utf-8', errors='replace'))
                self.assertEqual(costs['known_cpu_slot_seconds'], 14)
                self.assertEqual(costs['status'], 'complete' if state == 'F' else 'partial')
                self.assertEqual({p.name: p.read_bytes() for p in (self.directory('original')).iterdir()}, original)

    def test_stale_local_pool_preserves_workspace_authorization_before_control(self):
        alias = self.root / 'linked-pool'
        alias.symlink_to(self.files.pool, target_is_directory=True)
        self.config['pbs']['work_root'] = str(alias)
        self.files = Files(self.config)
        self.retained_rows([dict(name=name, status='completed', requirements={'threads': 2},
                                usage={'walltime': '00:00:03'}) for name in ('own', 'foreign')])
        request = self.files.pool/'foreign/request.json'
        saved = json.loads(request.read_text()); saved['cwd'] = str(self.root/'other')
        request.write_text(json.dumps(saved))
        (self.files.pool/'foreign/output.log').write_text('UNEXPOSED_OTHER_OUTPUT')
        run, calls = pbs.Cluster.run, []
        def observe(cluster, args, **kwargs):
            calls.append((args, kwargs))
            return run(cluster, args, **kwargs)
        with self.stale_local_pool(), patch.object(pbs.Cluster, 'run', observe):
            self.assertEqual([row['name'] for row in self.files.job()['jobs']], ['own'])
            self.assertEqual(self.files.usage()['known_cpu_slot_seconds'], 6)
            for options in ({}, {'stop': True}, {'destination': 'default'}):
                with self.subTest(options=options), self.assertRaisesRegex(ValueError, 'another research workspace'):
                    self.files.job('foreign', **options)
        self.assertFalse(any(Path(args[0]).name in ('qdel', 'qalter') for args, _ in calls))
        self.assertFalse(any('foreign/output.log' in kwargs.get('input', '') for _, kwargs in calls))
        self.assertFalse(any('43.server.example.invalid' in args for args, _ in calls))

    def test_unavailable_root_aliases_do_not_report_complete_zero_usage(self):
        missing = self.root / 'missing'
        broken = self.root / 'broken'; broken.symlink_to(missing, target_is_directory=True)
        ordinary = self.root / 'ordinary'; ordinary.write_text('not a pool')
        file_alias = self.root / 'file-alias'; file_alias.symlink_to(ordinary)
        for selected in (missing, broken, ordinary, file_alias):
            with self.subTest(root=selected):
                config = dict(self.config, pbs=dict(self.config['pbs'], work_root=str(selected)))
                files = Files(config)
                observed = files.job()
                self.assertEqual(observed.get('status'), 'observation_unavailable', observed)
                costs = files.usage()
                self.assertEqual(costs['status'], 'unavailable')
                self.assertNotIn('known_cpu_slot_seconds', costs)

    def test_inventory_failure_and_unattributed_requests_do_not_become_complete_zero(self):
        self.retained_rows([dict(name=name, status='completed', requirements={'threads': 2},
                                usage={'walltime': '00:00:03'}) for name in ('good', 'unknown')])
        request = self.files.pool/'unknown/request.json'
        request.chmod(0)
        try:
            listed, costs = self.files.job(), self.files.usage()
            with patch.object(pbs, 'stop') as stop:
                named = self.files.job('unknown', stop=True)
            stop.assert_not_called()
        finally:
            request.chmod(0o600)
        self.assertEqual(named['status'], 'observation_unavailable')
        self.assertEqual([row['name'] for row in listed['jobs']], ['good'])
        self.assertFalse(listed['inventory_complete'])
        self.assertEqual(costs['status'], 'partial')
        self.assertEqual(costs['known_cpu_slot_seconds'], 6)
        self.assertFalse(costs['inventory_complete'])
        run = pbs.Cluster.run
        def fail_inventory(cluster, args, **kwargs):
            if args[0] == 'find':
                raise subprocess.CalledProcessError(1, args, stderr='permission denied')
            return run(cluster, args, **kwargs)
        with patch.object(pbs.Cluster, 'run', fail_inventory):
            costs = self.files.usage()
        self.assertEqual(costs['status'], 'unavailable')
        self.assertNotIn('known_cpu_slot_seconds', costs)
        self.assertEqual(costs['control_error']['message'], 'permission denied')

    def test_unreadable_output_preserves_original_status_and_cost(self):
        self.retained_rows([dict(name='original', status='completed', requirements={'threads': 2},
                                usage={'walltime': '00:00:03'})])
        output = self.directory('original')/'output.log'; output.write_text('original')
        output.chmod(0)
        try:
            row = self.files.job('original')
            costs = self.files.usage()
        finally:
            output.chmod(0o600)
        self.assertEqual(row['status'], 'completed')
        self.assertIn('output_error', row)
        self.assertNotIn('output_tail', row)
        self.assertEqual(costs['known_cpu_slot_seconds'], 6)
    def test_usage_retains_cost_when_scheduler_history_is_unavailable(self):
        self.files.write('work.py', 'import time; time.sleep(1.1)\n')
        self.files.run('timed', 'work.py', 64*1024**2, 2)
        self.wait('timed')
        result = self.files.usage()
        self.assertEqual(result['status'], 'complete')
        self.assertGreaterEqual(result['known_cpu_slot_seconds'], 2)
        self.assertEqual(result, Files(self.config).usage())
        self.assertIsNone(result['jobs'][0]['measured_cpu_seconds'])
        self.assertIn('one-second', result['jobs'][0]['elapsed_scope'])

    def test_usage_keeps_command_duration_when_scheduler_accounting_lags(self):
        self.files.write('work.py', 'import time; time.sleep(1.1)\n')
        self.files.run('timed', 'work.py', 64*1024**2, 2)
        finished = self.wait('timed')['command_exit']
        elapsed = finished['finished_at'] - finished['started_at']
        self.assertGreater(elapsed, 0)
        qstat = self.root / 'pbs-bin/qstat'
        for state in ('R', 'E', 'F', 'X'):
            for walltime in ('00:00:00', '00:00:07'):
                with self.subTest(state=state, walltime=walltime):
                    record = dict(job_state=state, Exit_status=0,
                                  resources_used={'walltime': walltime, 'cput': '00:00:00'})
                    document = json.dumps({'Jobs': {'42.server.example.invalid': record}})
                    qstat.write_text('#!' + sys.executable + '\nprint(' + repr(document) + ')\n')
                    # Exercise the actual PBS reader and file-host consumer,
                    # including a completed receipt alongside native R/E.
                    self.assertEqual(self.files.job('timed')['native_state'], state)
                    result = self.files.usage()
                    job = result['jobs'][0]
                    self.assertTrue(job['command_finished'])
                    self.assertEqual(result['status'], 'complete')
                    if state in ('R', 'E'):
                        self.assertEqual(job['elapsed_seconds'], elapsed)
                        self.assertIn('Retained command timestamps', job['elapsed_scope'])
                    else:
                        self.assertEqual(job['elapsed_seconds'], 0 if walltime.endswith('00') else 7)
                        self.assertIn('native PBS', job['elapsed_scope'])
                    self.assertEqual(result['known_cpu_slot_seconds'], 2 * job['elapsed_seconds'])
                    self.assertIsNone(job['measured_cpu_seconds'])
                    self.assertEqual(result, Files(self.config).usage())
                    direct = pbs.inspect(self.files.pbs_cluster(), str(self.directory('timed')))
                    self.assertEqual(job, direct['cost'])

    def retained_rows(self, rows):
        """Exercise the real record reader with explicit scheduler documents."""
        native = {}
        for index, row in enumerate(rows):
            identifier = f'{index+42}.server.example.invalid'
            job = self.files.pool/row['name']; job.mkdir(exist_ok=True)
            request = dict(cwd=str(self.workspace), command=[sys.executable, 'work.py'],
                           memory_bytes=64*1024**2, threads=row['requirements']['threads'],
                           walltime_seconds=600, compute_host=self.config['pbs']['compute_host'])
            (job/'request.json').write_text(json.dumps(request))
            (job/'job_id').write_text(identifier)
            if 'command_exit' in row:
                (job/'exit.json').write_text(json.dumps(dict(row['command_exit'], job_id=identifier)))
            state = row.get('native_state', 'R' if row['status'] == 'running' else 'F')
            native[identifier] = dict(job_state=state, resources_used=row.get('usage', {}))
            if state in ('F', 'X'):
                native[identifier]['Exit_status'] = row.get('exit_code', 0)
        document = json.dumps({'Jobs': native})
        (self.root/'pbs-bin/qstat').write_text('#!'+sys.executable+'\nprint('+repr(document)+')\n')

    def test_usage_keeps_nonfinal_walltime_partial_without_valid_command_timestamps(self):
        for state in ('R', 'E'):
            for timing in ({}, {'finished_at': 10}, {'started_at': 11, 'finished_at': 10}):
                with self.subTest(state=state, timing=timing):
                    row = dict(name='timed', status='running' if state == 'R' else 'exiting',
                               native_state=state, requirements={'threads': 2},
                               usage={'walltime': '00:00:07'},
                               command_exit={'exit_code': 0, **timing})
                    self.retained_rows([row])
                    result = self.files.usage()
                    self.assertEqual(result['status'], 'partial')
                    self.assertEqual(result['incomplete_jobs'], ['timed'])
                    self.assertEqual(result['known_cpu_slot_seconds'], 14)
                    self.assertTrue(result['jobs'][0]['command_finished'])

    def test_usage_distinguishes_native_running_time_missing_timing_and_clock_reversal(self):
        rows = [dict(name='running', status='running', requirements={'threads': 2},
                     usage={'walltime': '25:01:02', 'cput': '00:00:07'}),
                dict(name='old', status='completed', requirements={'threads': 3},
                     command_exit={'finished_at': 10, 'exit_code': 0}),
                dict(name='clock', status='completed', requirements={'threads': 1},
                     command_exit={'started_at': 11, 'finished_at': 10, 'exit_code': 0})]
        self.retained_rows(rows)
        result = self.files.usage()
        self.assertEqual(result['known_cpu_slot_seconds'], 2*(25*3600+62))
        self.assertEqual(result['incomplete_jobs'], ['clock', 'old', 'running'])
        by_name = {row['name']: row for row in result['jobs']}
        self.assertIsNone(by_name['running']['measured_cpu_seconds'])
        self.assertEqual(by_name['running']['scheduler_cpu_seconds'], 7)
        self.assertTrue(all(by_name[name]['cpu_slot_seconds'] is None for name in ('old', 'clock')))

    def test_usage_does_not_promote_unaccounted_payload_cpu_to_measured_zero(self):
        # The site differential control under #246 consumed about 90 CPU seconds
        # in the confined payload while native cput remained zero.
        row = dict(name='confined', status='completed', requirements={'threads': 1},
                   usage={'walltime': '00:01:30', 'cput': '00:00:00'},
                   command_exit={'started_at': 100, 'finished_at': 190, 'exit_code': 0})
        for reported in ('00:00:00', '00:00:07', None):
            with self.subTest(reported=reported):
                row['usage']['cput'] = reported
                self.retained_rows([row])
                result = self.files.usage()
                self.assertEqual(result['status'], 'complete')
                self.assertEqual(result['known_cpu_slot_seconds'], 90)
                self.assertIsNone(result['jobs'][0]['measured_cpu_seconds'])
                self.assertEqual(result['jobs'][0]['scheduler_cpu_seconds'],
                                 {'00:00:00': 0, '00:00:07': 7, None: None}[reported])
                self.assertIn('unqualified', result['jobs'][0]['cpu_measurement_scope'])

    def test_workspace_cost_listing_batches_only_its_authorized_original_jobs(self):
        self.retained_rows([dict(name=name, status='completed', requirements={'threads': 2},
                                usage={'walltime': '00:00:03'}) for name in ('first', 'second', 'other')])
        other = self.root/'other'; other.mkdir()
        path = self.files.pool/'other/request.json'
        request = json.loads(path.read_bytes()); request['cwd'] = str(other)
        path.write_text(json.dumps(request))
        # An uncertain original submission is part of the denominator.
        (self.files.pool/'second/job_id').unlink()
        calls, run = [], pbs.Cluster.run
        def observe(cluster, args, **kwargs):
            calls.append(args)
            return run(cluster, args, **kwargs)
        with patch.object(pbs.Cluster, 'run', autospec=True, side_effect=observe):
            result = self.files.usage()
        self.assertEqual(len(calls), 4)  # Inventory, authorization, records, native query.
        self.assertEqual(calls[-1][calls[-1].index('json')+1:], ['42.server.example.invalid'])
        self.assertEqual([row['name'] for row in result['jobs']], ['first', 'second'])
        self.assertEqual(result['incomplete_jobs'], ['second'])
        self.assertEqual(result['known_cpu_slot_seconds'], 6)
        self.assertEqual(result['jobs'][1]['status'], 'submission_unknown')

    def test_hosted_discovery_batches_all_originals_without_reading_output(self):
        alias = self.root / 'linked-pool'
        alias.symlink_to(self.files.pool, target_is_directory=True)
        self.config['pbs']['work_root'] = str(alias)
        self.files = Files(self.config)
        self.retained_rows([dict(name=f'original-{index:03d}', status='completed',
                                requirements={'threads': 2}, usage={'walltime': '00:00:03'})
                            for index in range(131)])
        for job in self.files.pool.iterdir():
            (job/'output.log').write_text(job.name+'\n')
        calls, run = [], pbs.Cluster.run
        def observe(cluster, args, **kwargs):
            self.assertNotIn('/output.log', kwargs.get('input', ''))
            calls.append(args)
            return run(cluster, args, **kwargs)
        with self.stale_local_pool(), patch.object(pbs.Cluster, 'run', observe):
            observed = self.files.job()['jobs']
        self.assertEqual(len(observed), 131)
        self.assertEqual([row['name'] for row in observed],
                         [f'original-{index:03d}' for index in range(131)])
        self.assertTrue(all('output_tail' not in row for row in observed))
        self.assertEqual(sum(row['cost']['cpu_slot_seconds'] for row in observed), 131*6)
        self.assertEqual(len(calls), 7)  # One inventory plus two groups of authorization/records/native.
        detailed = self.files.job(details=True)['jobs']
        self.assertTrue(all(row['script'] == 'work.py' and 'requirements' not in row for row in observed))
        self.assertTrue(all('script' in row and 'output_tail' not in row for row in detailed))
        self.assertLess(len(json.dumps(observed)), len(json.dumps(detailed)))
        self.assertEqual(self.files.job(observed[-1]['name'])['output_tail'], 'original-130\n')

    def test_discovery_retains_failed_running_and_uncertain_originals(self):
        self.retained_rows([
            dict(name='failed', status='failed', exit_code=7, requirements={'threads': 2},
                 command_exit={'exit_code': 7, 'started_at': 10, 'finished_at': 13}),
            dict(name='running', status='running', requirements={'threads': 1},
                 usage={'walltime': '00:00:02'}),
            dict(name='uncertain', status='running', requirements={'threads': 3})])
        (self.files.pool/'uncertain/job_id').unlink()
        for job in self.files.pool.iterdir():
            (job/'output.log').write_text(job.name+' diagnostic\n')
        opened = {p: p.read_bytes() for p in self.files.pool.glob('*/*') if p.is_file()}
        run = pbs.Cluster.run
        def without_output(cluster, args, **kwargs):
            self.assertNotIn('/output.log', kwargs.get('input', ''))
            return run(cluster, args, **kwargs)
        with patch.object(pbs.Cluster, 'run', without_output):
            jobs = Files(self.config).job()['jobs']
        self.assertEqual([row['name'] for row in jobs], ['failed', 'running', 'uncertain'])
        self.assertEqual([row['status'] for row in jobs], ['failed', 'running', 'submission_unknown'])
        self.assertTrue(all('output_tail' not in row for row in jobs))
        self.assertEqual(jobs[0]['command_exit']['exit_code'], 7)
        self.assertEqual(jobs[0]['cost']['cpu_slot_seconds'], 6)
        self.assertIsNone(jobs[2]['cost']['cpu_slot_seconds'])
        for row in jobs:
            named = self.files.job(row['name'])
            self.assertEqual(named.pop('output_tail'), row['name']+' diagnostic\n')
            self.assertIn('requirements', named)
            self.assertNotIn('requirements', row)
            self.assertEqual(row['cost']['elapsed_scope'], named['cost']['elapsed_scope'])
            self.assertEqual(row['cost']['cpu_measurement_scope'], named['cost']['cpu_measurement_scope'])
            with patch.object(pbs.Cluster, 'run', without_output):
                self.assertEqual(self.files.job(row['name'], details=False), row)
        self.assertEqual(self.files.usage()['status'], 'partial')
        self.assertEqual({p: p.read_bytes() for p in opened}, opened)

    def test_compact_startup_keeps_busy_and_unavailable_diagnostics(self):
        self.retained_rows([dict(name='original', status='running', requirements={'threads': 1})])
        startup = self.files.pool/'original/startup.json'
        for status in ('available', 'busy', 'unavailable'):
            facts = dict(job_id='42.server.example.invalid', status=status,
                         reason='Fixture actual-node observation', at=10)
            startup.write_text(json.dumps(facts))
            before = startup.read_bytes()
            compact = self.files.job('original', details=False)
            detailed = self.files.job('original')
            self.assertEqual(detailed['startup'], facts)
            if status == 'available':
                self.assertNotIn('startup', compact)
            else:
                self.assertEqual(compact['startup'], facts)
            self.assertEqual(compact['cost'], detailed['cost'])
            self.assertEqual(startup.read_bytes(), before)

    def test_one_unreadable_receipt_keeps_healthy_hosted_cost(self):
        self.retained_rows([dict(name=name, status='completed', requirements={'threads': 2},
                                usage={'walltime': '00:00:03'}) for name in ('good', 'bad')])
        receipt = self.files.pool/'bad/exit.json'
        receipt.write_text('{}')
        receipt.chmod(0)
        try:
            observed = self.files.job()['jobs']
            costs = self.files.usage()
        finally:
            receipt.chmod(0o600)
        self.assertEqual({row['name']: row['status'] for row in observed},
                         {'good': 'completed', 'bad': 'observation_unavailable'})
        self.assertEqual(costs['status'], 'partial')
        self.assertEqual(costs['known_cpu_slot_seconds'], 6)
        self.assertEqual(costs['incomplete_jobs'], ['bad'])

    def test_record_shapes_are_isolated_across_direct_and_hosted_observations(self):
        self.retained_rows([dict(name=name, status='completed', requirements={'threads': 2},
                                usage={'walltime': '00:00:03'}) for name in ('good', 'bad')])
        bad = self.files.pool/'bad'
        request = json.loads((bad/'request.json').read_text())
        cases = [('exit.json', {'job_id': '43.server.example.invalid'}),
                 ('exit.json', {'job_id': '43.server.example.invalid', 'exit_code': '0'}),
                 ('execution.json', []), ('execution.json', {'hostname': []}),
                 ('stop.json', []),
                 ('request.json', {k: v for k, v in request.items() if k != 'command'}),
                 ('request.json', dict(request, command=[])),
                 ('request.json', dict(request, threads=[])),
                 ('request.json', dict(request, threads=10**400)),
                 ('request.json', dict(request, compute_host=None))]
        for filename, value in cases:
            with self.subTest(filename=filename, value=value):
                path = bad/filename
                saved = path.read_bytes() if path.exists() else None
                path.write_text(json.dumps(value))
                originals = {str(p): p.read_bytes() for p in self.files.pool.glob('*/*')}
                try:
                    direct = pbs.inspect_many(self.files.pbs_cluster(),
                        [str(self.files.pool/name) for name in ('good', 'bad')])
                    named = self.files.job('bad')
                    hosted = {row['name']: row for row in self.files.job()['jobs']}
                    costs = self.files.usage()
                    self.assertEqual(direct[0]['status'], 'completed')
                    for row in (direct[1], named, hosted['bad']):
                        self.assertEqual(row['status'], 'observation_unavailable')
                        self.assertEqual(row['cost'], direct[1]['cost'])
                    self.assertEqual(hosted['good']['cost'], direct[0]['cost'])
                    self.assertEqual(len(costs['jobs']), 2)
                    self.assertEqual(costs['status'], 'partial')
                    self.assertEqual(costs['known_cpu_slot_seconds'], 6)
                    self.assertEqual(costs['incomplete_jobs'], ['bad'])
                    self.assertEqual({str(p): p.read_bytes() for p in self.files.pool.glob('*/*')}, originals)
                finally:
                    path.write_bytes(saved) if saved is not None else path.unlink()

    def test_optional_telemetry_preserves_strict_hosted_job_and_usage(self):
        self.retained_rows([dict(name='original', status='completed', requirements={'threads': 2},
                                usage={'walltime': '00:00:04'})])
        check_optional_telemetry_replies(self, self.directory('original'), '42.server.example.invalid')

    def test_binary_metadata_is_isolated_before_workspace_authorization(self):
        self.retained_rows([dict(name=name, status='completed', requirements={'threads': 2},
                                usage={'walltime': '00:00:03'}) for name in ('good', 'bad')])
        bad = self.files.pool/'bad'
        request = json.loads((bad/'request.json').read_text())
        for filename in ('request.json', 'job_id', 'exit.json', 'stop.json', 'execution.json'):
            for raw in (b'\xff', b'\0'):
                with self.subTest(filename=filename, raw=raw):
                    path = bad/filename
                    saved = path.read_bytes() if path.exists() else None
                    # A foreign workspace must not be decoded with replacement
                    # or cause a healthy authorized original to disappear.
                    contents = (json.dumps(dict(request, cwd=str(self.root/'foreign'))).encode()
                                .replace(b'foreign', b'foreign'+raw)
                                if filename == 'request.json' else raw)
                    path.write_bytes(contents)
                    originals = {str(p): p.read_bytes() for p in self.files.pool.glob('*/*')}
                    try:
                        direct = pbs.inspect_many(self.files.pbs_cluster(),
                            [str(self.files.pool/name) for name in ('good', 'bad')])
                        named = self.files.job('bad')
                        listed = self.files.job()
                        costs = self.files.usage()
                        self.assertEqual(direct[0]['status'], 'completed')
                        self.assertEqual(direct[1]['status'], 'observation_unavailable')
                        self.assertEqual(named['status'], 'observation_unavailable')
                        self.assertNotIn('output_tail', named)
                        self.assertEqual(costs['status'], 'partial')
                        self.assertEqual(costs['known_cpu_slot_seconds'], 6)
                        if filename == 'request.json':
                            self.assertFalse(costs['inventory_complete'])
                            self.assertEqual([row['name'] for row in listed['jobs']], ['good'])
                            requests = pbs.requests(self.files.pbs_cluster())
                            self.assertEqual(sum('request' in row for row in requests), 1)
                        else:
                            self.assertEqual(len(listed['jobs']), 2)
                            self.assertEqual(costs['incomplete_jobs'], ['bad'])
                        self.assertEqual({str(p): p.read_bytes() for p in self.files.pool.glob('*/*')}, originals)
                    finally:
                        path.write_bytes(saved) if saved is not None else path.unlink()

    def test_successful_submission_with_binary_warning_keeps_both_completed_costs(self):
        qsub = self.root/'pbs-bin/qsub'
        qsub.write_text('#!' + sys.executable + '\n' + '''import json, os, subprocess, sys
from pathlib import Path
root = Path(__file__).parent.parent
job = Path(sys.argv[-1]).parent
identifier = ('42' if job.name == 'good' else '43') + '.server.example.invalid'
with (root/'calls.jsonl').open('a') as f: f.write(json.dumps(['qsub', *sys.argv[1:]])+'\\n')
subprocess.run(['sh', sys.argv[-1]], env=dict(os.environ, PBS_JOBID=identifier), check=True)
if job.name == 'bad': os.write(2, b'warning: caf\\xe9\\0diagnostic\\n')
print(identifier)
''')
        self.files.write('work.py', 'print("original output")\n')
        for name in ('good', 'bad'):
            self.files.run(name, 'work.py', 64*1024**2, 2)
            self.assertEqual(json.loads((self.directory(name)/'exit.json').read_text())['exit_code'], 0)
        native = {'Jobs': {f'{index}.server.example.invalid': dict(job_state='F', Exit_status=0,
                          resources_used={'walltime': '00:00:03'}) for index in (42, 43)}}
        (self.root/'pbs-bin/qstat').write_text('#!' + sys.executable + '\nprint(' + repr(json.dumps(native)) + ')\n')
        originals = {str(p): p.read_bytes() for p in self.files.pool.glob('*/*')}
        for name in ('good', 'bad'):
            self.assertEqual(self.files.job(name)['status'], 'completed')
        self.assertEqual([row['status'] for row in Files(self.config).job()['jobs']], ['completed']*2)
        costs = self.files.usage()
        self.assertEqual(costs['status'], 'complete')
        self.assertEqual(costs['known_cpu_slot_seconds'], 12)
        self.assertEqual(costs['incomplete_jobs'], [])
        self.files.run('bad', 'work.py', 64*1024**2, 2)
        self.assertEqual(len(self.submissions()), 2)
        self.assertEqual({str(p): p.read_bytes() for p in self.files.pool.glob('*/*')}, originals)

    def test_unattributable_request_is_partial_without_exposing_its_records(self):
        self.retained_rows([dict(name=name, status='completed', requirements={'threads': 2},
                                usage={'walltime': '00:00:03'}) for name in ('good', 'bad')])
        for cwd in (None, [], 'relative'):
            with self.subTest(cwd=cwd):
                (self.files.pool/'bad/request.json').write_text(json.dumps({'cwd': cwd}))
                named = self.files.job('bad')
                self.assertEqual(named['status'], 'observation_unavailable')
                self.assertNotIn('script', named)
                self.assertNotIn('output_tail', named)
                costs = self.files.usage()
                self.assertEqual(costs['status'], 'partial')
                self.assertFalse(costs['inventory_complete'])
                self.assertEqual(costs['known_cpu_slot_seconds'], 6)

    def test_cost_queries_skip_output_without_losing_any_original(self):
        self.retained_rows([dict(name=f'original-{index:03d}', status='completed',
                                requirements={'threads': 2}, usage={'walltime': '00:00:03'})
                            for index in range(131)])
        for job in self.files.pool.iterdir():
            (job/'output.log').write_text('x'*20000)
        expected = [row['cost'] for row in self.files.job()['jobs']]
        calls, run = [], pbs.Cluster.run
        def without_output(cluster, args, **kwargs):
            self.assertTrue('/output.log' not in kwargs.get('input', ''), 'Unexpected output read.')
            calls.append(args)
            return run(cluster, args, **kwargs)
        with self.stale_local_pool(), patch.object(pbs.Cluster, 'run', without_output):
            for _ in range(2):
                calls.clear()
                costs = self.files.usage()
                self.assertEqual(costs['jobs'], expected)
                self.assertEqual(costs['status'], 'complete')
                self.assertEqual(costs['known_cpu_slot_seconds'], 131*6)
                self.assertEqual(len(calls), 7)
        self.assertEqual(self.files.job('original-000')['output_tail'], 'x'*16000)

    def test_malformed_native_reply_preserves_error_in_host_and_direct_views(self):
        self.retained_rows([dict(name='original', status='completed', requirements={'threads': 2},
                                command_exit={'exit_code': 0, 'started_at': 100, 'finished_at': 103})])
        run = pbs.Cluster.run
        def observe(cluster, args, **kwargs):
            if Path(args[0]).name == 'qstat':
                return subprocess.CompletedProcess(args, 150, 'partial JSON', 'permission denied')
            return run(cluster, args, **kwargs)
        with patch.object(pbs.Cluster, 'run', observe):
            direct = pbs.inspect(self.files.pbs_cluster(), str(self.directory('original')))
            named = self.files.job('original')
            listed = self.files.job()['jobs'][0]
            costs = self.files.usage()
        for row in (direct, named, listed):
            self.assertEqual(row['status'], 'observation_unavailable')
            self.assertEqual(row['control_error']['exit_code'], 150)
            self.assertEqual(row['control_error']['message'], 'permission denied')
            self.assertEqual(row['cost'], direct['cost'])
        self.assertEqual(costs['known_cpu_slot_seconds'], 6)

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='autotqft-file-pbs-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.workspace = self.root / 'science'
        self.workspace.mkdir()
        self.input = self.root / 'physical.json'
        self.input.write_text('{"physical": true}')
        self.target = self.root / 'target.json'
        self.target.write_text('UNEXPOSED_TARGET')
        self.config = dict(workspace=str(self.workspace), read_paths=[str(self.input)],
            python=sys.executable, runtime_paths=[sys.prefix, sys.base_prefix],
            environment={'PATH': os.defpath, 'PYTHONPATH': ''}, pbs=fixture(self.root))
        self.files = Files(self.config)

    def wait(self, name):
        deadline = time.monotonic() + 20
        while time.monotonic() < deadline:
            result = Files(self.config).job(name)
            if result['status'] in ('completed', 'failed', 'stopped'):
                return result
            time.sleep(.04)
        self.files.job(name, stop=True)
        self.fail('Fixture command did not finish.')

    def submissions(self):
        return [json.loads(s) for s in (self.root/'calls.jsonl').read_text().splitlines()
                if json.loads(s)[0] == 'qsub']

    def test_storage_change_receives_pbs_original_and_preserves_request_checks(self):
        self.config.update(working_root=str(self.root/'old-data'),
                           bubblewrap=str(linux_arguments_fixture(self.root)))
        self.files = Files(self.config)
        self.files.write('work.py', 'from pathlib import Path\nPath("state").write_text("original")\n')
        self.files.write('changed.py', 'raise AssertionError("Changed command")\n')
        with linux_arguments_platform():
            original = self.files.run('stored', 'work.py', 64*1024**2, 1, read_paths=[])
            self.assertEqual(self.wait(original['name'])['status'], 'completed')
            request = self.files.pool/original['name']/'request.json'
            before = request.read_bytes()
            for config in (self.config | {'working_root': str(self.root/'new-data')},
                           {k: v for k, v in self.config.items() if k != 'working_root'}):
                owner = Files(config)
                received = owner.run('stored', 'work.py', 64*1024**2, 1,
                                     read_paths=[], original_only=True)
                self.assertEqual(received['status'], 'completed')
                self.assertEqual(received['working_directory'], original['working_directory'])
                for script, memory in [('changed.py', 64*1024**2), ('work.py', 65*1024**2)]:
                    with self.assertRaisesRegex(ValueError, 'changed PBS command or requirement'):
                        owner.run('stored', script, memory, 1, read_paths=[], original_only=True)
                self.assertEqual(owner.run('absent', 'work.py', 64*1024**2, 1,
                                          read_paths=[], original_only=True)['status'], 'investment_required')
                self.assertEqual(request.read_bytes(), before)
            self.assertEqual(len(self.submissions()), 1)

    def test_command_walltime_survives_hosted_submission_and_cold_reentry(self):
        if sys.platform == 'linux':
            self.config['bubblewrap'] = str(linux_arguments_fixture(self.root))
            self.files = Files(self.config)
        self.files.write('work.py', 'with open("executions", "a") as f: f.write("once\\n")\n')
        submitted = self.files.run('duration', 'work.py', 64*1024**2, 1, walltime_seconds=900)
        self.assertEqual(self.wait(submitted['name'])['status'], 'completed')
        job = self.directory(submitted['name'])
        original = (job/'request.json').read_bytes()
        self.assertEqual(json.loads(original)['walltime_seconds'], 900)
        self.assertIn('walltime=00:15:00', self.submissions()[0])
        self.assertEqual(self.config['pbs']['walltime_seconds'], 600)
        changed_default = {**self.config, 'pbs': {**self.config['pbs'], 'walltime_seconds': 3600}}
        reopened = Files(changed_default).run('duration', 'work.py', 64*1024**2, 1,
                                             walltime_seconds=900)
        self.assertEqual(reopened['name'], submitted['name'])
        self.assertEqual(reopened['requirements']['walltime_seconds'], 900)
        for override in ({'walltime_seconds': 901}, {}):
            with self.subTest(override=override), self.assertRaises(ValueError):
                Files(self.config).run('duration', 'work.py', 64*1024**2, 1, **override)
        self.assertEqual((job/'request.json').read_bytes(), original)
        self.assertEqual((self.workspace/'executions').read_text(), 'once\n')
        self.assertEqual(len(self.submissions()), 1)

    def test_command_walltime_uses_shared_default_and_validation(self):
        if sys.platform == 'linux':
            self.config['bubblewrap'] = str(linux_arguments_fixture(self.root))
            self.files = Files(self.config)
        self.files.write('work.py', 'print("duration control")\n')
        for value in (0, -1, True, 1.5, '900'):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, 'walltime_seconds'):
                self.files.run('invalid', 'work.py', 64*1024**2, 1, walltime_seconds=value)
        self.assertEqual(list(self.files.pool.iterdir()), [])
        self.files.run('default', 'work.py', 64*1024**2, 1)
        self.assertEqual(self.wait('default')['status'], 'completed')
        self.assertEqual(json.loads((self.directory('default')/'request.json').read_text())['walltime_seconds'], 600)
        without_default = {**self.config, 'pbs': {**self.config['pbs'], 'walltime_seconds': None}}
        Files(without_default).run('explicit', 'work.py', 64*1024**2, 1, walltime_seconds=900)
        self.assertEqual(self.wait('explicit')['status'], 'completed')
        self.assertEqual(json.loads((self.directory('explicit')/'request.json').read_text())['walltime_seconds'], 900)
        self.assertEqual(len(self.submissions()), 2)

    def test_failed_name_lookup_preserves_retry_identity(self):
        if sys.platform == 'linux':
            self.config['bubblewrap'] = str(linux_arguments_fixture(self.root))
        qsub = self.root/'pbs-bin/qsub'
        qsub.write_text(qsub.read_text().replace("'42.server.example.invalid'",
                                               "str(os.getpid())+'.server.example.invalid'"))
        for index, operation in enumerate(('run', 'inspect', 'stop'), 1):
            with self.subTest(operation=operation):
                # Each scenario owns its fixture launch record; retries within
                # that scenario must still execute only once in one workspace.
                self.workspace = self.root/operation
                self.workspace.mkdir()
                self.config['workspace'] = str(self.workspace)
                self.files = Files(self.config)
                name, script = 'lookup-'+operation, operation+'.py'
                self.files.write(script,
                    f'with open("executions-{operation}", "a") as f: f.write("once\\n")\n')
                unavailable = subprocess.CalledProcessError(255, ['fixture-owner-read'],
                    output='', stderr='fixture owner unavailable')
                with patch.object(pbs.Cluster, 'run', side_effect=unavailable):
                    failed = (self.files.run(name, script, 64*1024**2, 1) if operation == 'run'
                              else self.files.job(name, stop=operation == 'stop'))
                self.assertEqual(failed['status'], 'observation_unavailable')
                self.assertEqual(failed['name'], name)
                self.assertIn('fixture owner unavailable', failed['control_error']['message'])
                first = self.files.run(failed['name'], script, 64*1024**2, 1)
                finished = self.wait(first['name'])
                self.assertEqual(finished['status'], 'completed', finished)
                for retry in (name, first['name']):
                    repeated = self.files.run(retry, script, 64*1024**2, 1)
                    self.assertEqual(repeated['name'], first['name'])
                    self.assertEqual(self.files.job(repeated['name'])['name'], first['name'])
                    # The same uncertainty rule applies after publication, to
                    # both logical labels and already returned execution names.
                    with patch.object(pbs.Cluster, 'run', side_effect=unavailable):
                        self.assertEqual(self.files.run(retry, script, 64*1024**2, 1)['name'], retry)
                        self.assertEqual(self.files.job(retry)['name'], retry)
                self.assertEqual((self.workspace/f'executions-{operation}').read_text(), 'once\n')
                self.assertEqual(len(self.submissions()), index)
                self.assertEqual(len(list(self.files.pool.glob('*/request.json'))), index)

    def test_absent_name_lookup_preserves_retry_identity(self):
        if sys.platform == 'linux':
            self.config['bubblewrap'] = str(linux_arguments_fixture(self.root))
        for index, options in enumerate(({}, {'stop': True}, {'destination': 'default'}), 1):
            with self.subTest(options=options):
                self.workspace = self.root/f'absent-{index}'
                self.workspace.mkdir()
                self.config['workspace'] = str(self.workspace)
                self.files = Files(self.config)
                self.files.write('work.py',
                    'with open("executions", "a") as f: f.write("once\\n")\n')
                absent = self.files.job('baseline', **options)
                self.assertEqual(absent['status'], 'observation_unavailable')
                self.assertIn('control_error', absent)
                first = self.files.run(absent['name'], 'work.py', 64*1024**2, 1)
                self.assertEqual(self.wait(first['name'])['status'], 'completed')
                repeated = self.files.run('baseline', 'work.py', 64*1024**2, 1)
                self.assertEqual(self.wait(repeated['name'])['status'], 'completed')
                self.assertEqual(len(self.submissions()), index)
                self.assertEqual((self.workspace/'executions').read_text(), 'once\n')
                self.assertEqual(absent['name'], 'baseline')
                self.assertEqual(repeated['name'], first['name'])
                for name in ('baseline', first['name']):
                    self.assertEqual(self.files.job(name)['name'], first['name'])
                self.assertEqual(len(list(self.files.pool.glob('*/request.json'))), index)

    def test_workspace_labels_survive_actual_owner_forwarding_and_reentry(self):
        if sys.platform == 'linux':
            self.config['bubblewrap'] = str(linux_arguments_fixture(self.root))
            self.files = Files(self.config)
        # This fixture supplies distinct scheduler identities for the two jobs.
        qsub = self.root/'pbs-bin/qsub'
        qsub.write_text(qsub.read_text().replace("'42.server.example.invalid'",
                                               "str(os.getpid())+'.server.example.invalid'"))
        second = self.root/'second'; second.mkdir()
        owners, configurations = [], []
        for index, workspace in enumerate((self.workspace, second)):
            config = {**self.config, 'workspace': str(workspace)}
            Files(config).write('work.py', f'print("workspace {index}")\n')
            owner = self.root/f'owner-{index}.json'; owner.write_text(json.dumps(config))
            receiver = self.root/f'receiver-{index}'; receiver.mkdir()
            configurations.append(dict(workspace=str(receiver), remote=dict(
                workspace=str(workspace), read_paths=config['read_paths'],
                command=[sys.executable, '-B', str(Path(__file__).with_name('research_files.py')), str(owner)])))
            owners.append(config)
        arguments = dict(name='baseline12', script='work.py', memory_bytes=64*1024**2, threads=1)
        with ThreadPoolExecutor(max_workers=2) as workers:
            results = list(workers.map(lambda config: remote_call(config, 'run', arguments), configurations))
        self.assertEqual(len({row['name'] for row in results}), 2)
        for index, (configuration, config, submitted) in enumerate(zip(configurations, owners, results)):
            deadline = time.monotonic()+10
            while time.monotonic() < deadline:
                observed = remote_call(configuration, 'job', {'name': 'baseline12'})
                if observed['status'] in ('completed', 'failed'):
                    break
                time.sleep(.05)
            self.assertEqual(observed['status'], 'completed', observed)
            self.assertIn(f'workspace {index}', observed['output_tail'])
            for name in ('baseline12', submitted['name']):
                repeated = remote_call(configuration, 'run', dict(arguments, name=name))
                self.assertEqual(repeated, observed)
            self.assertEqual([row['name'] for row in remote_call(configuration, 'job', {})['jobs']],
                             [submitted['name']])
            self.assertEqual(remote_call(configuration, 'usage', {})['jobs'][0]['name'], submitted['name'])
            Files(config).write('changed.py', 'raise SystemExit(17)\n')
            with self.assertRaisesRegex(RuntimeError, 'changed PBS command'):
                remote_call(configuration, 'run', dict(arguments, script='changed.py'))
            for options in ({}, {'stop': True}, {'destination': 'default'}):
                with self.assertRaisesRegex(RuntimeError, 'another research workspace'):
                    remote_call(configuration, 'job', dict(name=results[1-index]['name'], **options))
            with patch.object(pbs, 'stop') as stop:
                Files(config).job('baseline12', stop=True)
                self.assertEqual(stop.call_args.args[1], str(self.files.pool/submitted['name']))
        self.assertEqual(len(self.submissions()), 2)
        originals = pbs.requests(self.files.pbs_cluster())
        self.assertEqual(len(originals), 2)
        self.assertEqual(len({(Path(row['directory'])/'job_id').read_text() for row in originals}), 2)

    def test_remote_time_allocation_reaches_owner_and_keeps_original_job_access(self):
        owner = self.root/'bounded-owner.json'; owner.write_text(json.dumps(self.config))
        receiver = self.root/'bounded-receiver'; receiver.mkdir()
        control = dict(workspace=str(receiver), remote=dict(workspace=str(self.workspace),
            read_paths=self.config['read_paths'], command=[sys.executable, '-B',
                str(Path(__file__).with_name('research_files.py')), str(owner)]))
        self.files.write('work.py', 'print("original numerical evidence")\n')
        arguments = dict(name='original', script='work.py', memory_bytes=64*1024**2, threads=1)
        original = remote_call(control, 'run', arguments)
        self.wait(original['name'])
        control['time_allocation'] = dict(started_at=0, deadline=1, previous_deadlines=[])
        expired = remote_call(control, 'run', dict(arguments, name='additional'))
        self.assertEqual(expired['status'], 'allocation_expired')
        self.assertEqual(expired['submit_before'], 1)
        self.assertEqual(remote_call(control, 'run', arguments)['name'], original['name'])
        self.assertEqual(remote_call(control, 'job', {'name': 'original'})['status'], 'completed')
        self.assertEqual(len(self.submissions()), 1)
        # An owner-side restriction cannot be loosened by a forwarding caller.
        owner.write_text(json.dumps(self.config | {'time_allocation': control['time_allocation']}))
        control['time_allocation'] = dict(started_at=0, deadline=time.time()+60, previous_deadlines=[1])
        refused = remote_call(control, 'run', dict(arguments, name='still-expired'))
        self.assertEqual(refused['submit_before'], 1)
        self.assertEqual(len(self.submissions()), 1)

    def test_unqualified_pbs_original_reentry_and_incomplete_names(self):
        if sys.platform == 'linux':
            self.config['bubblewrap'] = str(linux_arguments_fixture(self.root))
            self.files = Files(self.config)
        self.files.write('work.py', 'print("retained original")\n')
        # Seed an original through the direct C boundary, using the exact
        # command supplied by the host, as an already-running old client would.
        submit = pbs.submit
        with patch.object(pbs, 'submit', side_effect=lambda cluster, name, *args, **kwargs:
                          submit(cluster, 'original', *args, **kwargs)):
            self.files.run('original', 'work.py', 64*1024**2, 1)
        self.assertEqual(self.wait('original')['status'], 'completed')
        job = self.files.pool/'original'
        original = {p.name: p.read_bytes() for p in job.iterdir() if p.is_file()}
        self.assertEqual(Files(self.config).run('original', 'work.py', 64*1024**2, 1)['name'], 'original')
        self.assertEqual(original, {p.name: p.read_bytes() for p in job.iterdir() if p.is_file()})
        second = self.root/'second'; second.mkdir()
        other = Files({**self.config, 'workspace': str(second)})
        other.write('work.py', 'print("independent label")\n')
        submitted = other.run('original', 'work.py', 64*1024**2, 1)
        self.assertNotEqual(submitted['name'], 'original')
        deadline = time.monotonic()+10
        while other.job('original')['status'] not in ('completed', 'failed') and time.monotonic() < deadline:
            time.sleep(.05)
        self.assertEqual(other.job('original')['status'], 'completed')
        for name, record in (('unfinished', None), ('malformed', 'not json')):
            incomplete = self.files.pool/name; incomplete.mkdir()
            if record is not None:
                (incomplete/'request.json').write_text(record)
            observed = self.files.run(name, 'work.py', 64*1024**2, 1)
            self.assertEqual(observed['status'], 'observation_unavailable')
        self.assertEqual(len(self.submissions()), 2)
        self.assertEqual(original, {p.name: p.read_bytes() for p in job.iterdir() if p.is_file()})

    def check_remote_execution(self):
        owner = self.root/'owner-grants.json'
        owner.write_text(json.dumps(self.config))
        receiver = self.root/'receiver'; receiver.mkdir(exist_ok=True)
        adapter = str(Path(__file__).with_name('research_files.py'))
        selected = dict(self.config, workspace=str(receiver), remote={
            'workspace': str(self.workspace), 'read_paths': self.config['read_paths'],
            'command': [sys.executable, '-B', adapter, str(owner)]})
        grants = self.root/'receiver-grants.json'; grants.write_text(json.dumps(selected))
        return subprocess.run([sys.executable, '-B', adapter, str(grants), '--check-execution'],
                              text=True, capture_output=True)

    def test_deployment_check_reaches_owner_control_and_preserves_originals(self):
        native = self.root/'pbs-bin/qstat'; query = native.read_bytes()
        self.retained_rows([dict(name='original', status='completed', requirements={'threads': 2},
                                usage={'walltime': '00:00:03'})])
        native.write_bytes(query)
        original = {str(p): p.read_bytes() for p in self.files.pool.glob('*/*')}
        # Owner is reachable. Its actual control subprocess fails strict trust.
        fake = self.root/'ssh'; fake.write_text('#!'+sys.executable+'\nimport sys\n'
            'print("Host key verification failed for configured control hop", file=sys.stderr)\nsys.exit(255)\n')
        fake.chmod(0o700)
        self.config['pbs']['ssh_hops'] = ['control.example.invalid']
        with patch.dict(os.environ, PATH=str(self.root)+os.pathsep+os.environ['PATH']):
            failed = self.check_remote_execution()
        self.assertNotEqual(failed.returncode, 0)
        error = json.loads(failed.stdout)
        self.assertIn('Execution inventory unavailable at the file owner', error['error'])
        self.assertIn('Host key verification failed', error['error'])
        self.assertNotIn('remote_control_unavailable', error)
        # Repair only the selected route; existing requests and payloads survive.
        self.config['pbs']['ssh_hops'] = []
        checked = self.check_remote_execution()
        self.assertEqual(checked.returncode, 0, checked.stdout+checked.stderr)
        self.assertEqual(json.loads(checked.stdout)['result']['status'], 'checked')
        self.assertEqual({str(p): p.read_bytes() for p in self.files.pool.glob('*/*')}, original)
        self.assertFalse(self.submissions())

    def test_deployment_check_does_not_require_free_capacity(self):
        host = self.config['pbs']['compute_host']
        (self.root/'observations.json').write_text(json.dumps({host: {
            'busy_cpu_cores': 63, 'host_busy_cpu_cores': 63, 'other_process_count': 8,
            'memory_available_bytes': 1024, 'memory_pressure': .9}}))
        (self.root/'vnodes.json').write_text(json.dumps({host: dict(state='job-busy',
            resources_available=dict(host=host, ncpus=64, mem='128gb'),
            resources_assigned=dict(ncpus=64, mem='128gb'))}))
        checked = self.check_remote_execution()
        self.assertEqual(checked.returncode, 0, checked.stdout+checked.stderr)
        self.assertEqual(json.loads(checked.stdout)['result']['original_jobs'], 0)
        self.assertFalse(self.submissions())
        self.assertFalse(any(self.files.pool.iterdir()))

    def test_deployment_check_rejects_unavailable_original_job_observations(self):
        self.retained_rows([
            dict(name='original', status='completed', requirements={'threads': 2}),
            dict(name='failed-payload', status='failed', exit_code=17, requirements={'threads': 1})])
        native = self.root/'pbs-bin/qstat'
        healthy = native.read_text().split('\n', 1)[1]
        native.write_text('#!'+sys.executable+'\nimport json,sys\nfrom pathlib import Path\n'
            "root=Path(__file__).parent.parent\nname='qstat'\n"+native_code()+
            "\nif (root/'deny-job-query').exists():\n"
            "    print('qstat: Unauthorized Request for original job', file=sys.stderr)\n"
            "    sys.exit(int((root/'deny-job-query').read_text()))\n"+healthy)
        originals = {str(p): p.read_bytes() for p in self.files.pool.glob('*/*')}
        denial = self.root/'deny-job-query'
        for exit_code in (150, 159):
            with self.subTest(exit_code=exit_code):
                denial.write_text(str(exit_code))
                inventory = self.files.job()
                self.assertNotIn('status', inventory)
                self.assertTrue(all(row['status'] == 'observation_unavailable'
                                    for row in inventory['jobs']))
                # Server/queue and compute observations still succeed.
                self.assertIn('observation', self.files.site('default')['physical_occupancy'])
                failed = self.check_remote_execution()
                self.assertNotEqual(failed.returncode, 0, failed.stdout)
                error = json.loads(failed.stdout)['error']
                self.assertIn('Execution inventory unavailable at the file owner', error)
                self.assertIn('qstat: Unauthorized Request for original job', error)
                self.assertIn('"exit_code": '+str(exit_code), error)
                self.assertIn('original', error)
        denial.unlink()
        # An observable scientific failure and busy host do not fail access qualification.
        host = self.config['pbs']['compute_host']
        (self.root/'observations.json').write_text(json.dumps({host: {
            'busy_cpu_cores': 63, 'host_busy_cpu_cores': 63, 'other_process_count': 8}}))
        self.assertEqual({row['name']: row['status'] for row in self.files.job()['jobs']},
                         {'original': 'completed', 'failed-payload': 'failed'})
        checked = self.check_remote_execution()
        self.assertEqual(checked.returncode, 0, checked.stdout+checked.stderr)
        self.assertEqual(json.loads(checked.stdout)['result']['original_jobs'], 2)
        self.assertEqual({str(p): p.read_bytes() for p in self.files.pool.glob('*/*')}, originals)
        self.assertFalse(self.submissions())

    def test_deployment_check_rejects_unreadable_original_records(self):
        native = self.root/'pbs-bin/qstat'; query = native.read_bytes()
        self.retained_rows([dict(name=name, status='completed', requirements={'threads': 1},
                                command_exit={'exit_code': 0, 'started_at': 100, 'finished_at': 103})
                            for name in ('original', 'healthy')])
        native.write_bytes(query)
        receipt = self.directory('original')/'exit.json'; original = receipt.read_bytes()
        receipt.write_bytes(b'{invalid receipt')
        originals = {str(p): p.read_bytes() for p in self.files.pool.glob('*/*')}
        jobs = {row['name']: row for row in self.files.job()['jobs']}
        self.assertEqual(jobs['healthy']['status'], 'completed')
        row = jobs['original']
        self.assertEqual(row['status'], 'observation_unavailable')
        self.assertEqual(row['control_operation'], 'read_records')
        failed = self.check_remote_execution()
        self.assertNotEqual(failed.returncode, 0, failed.stdout)
        error = json.loads(failed.stdout)['error']
        self.assertIn('read_records', error)
        self.assertIn(row['control_error']['message'], error)
        self.assertEqual({str(p): p.read_bytes() for p in self.files.pool.glob('*/*')}, originals)
        receipt.write_bytes(original)
        checked = self.check_remote_execution()
        self.assertEqual(checked.returncode, 0, checked.stdout+checked.stderr)
        self.assertFalse(self.submissions())

    def test_deployment_check_distinguishes_native_and_compute_failures(self):
        native = self.root/'pbs-bin/qstat'; original = native.read_bytes()
        native.write_text('#!'+sys.executable+'\nimport sys\nprint("scheduler unreachable",file=sys.stderr)\nsys.exit(1)\n')
        failed = self.check_remote_execution()
        self.assertNotEqual(failed.returncode, 0)
        self.assertIn('PBS control unavailable at the file owner', json.loads(failed.stdout)['error'])
        native.write_bytes(original)
        (self.root/'observations.json').write_text(json.dumps({self.config['pbs']['compute_host']: {'fail': True}}))
        failed = self.check_remote_execution()
        self.assertNotEqual(failed.returncode, 0)
        self.assertIn('Compute observation unavailable', json.loads(failed.stdout)['error'])
        self.assertFalse(self.submissions())

    def test_pbs_keeps_confined_science_and_original_products(self):
        listener = socket.socket()
        self.addCleanup(listener.close)
        listener.bind(('127.0.0.1', 0))
        listener.listen()
        self.files.write('work.py', f'''from pathlib import Path
import json, os, socket
assert json.loads(Path({str(self.input)!r}).read_text())['physical']
for path in ({str(self.target)!r}, {str(self.directory('control') / 'request.json')!r}):
    try: Path(path).read_text()
    except (PermissionError, FileNotFoundError): pass
    else: raise AssertionError('Unexposed original was readable')
try: Path({str(self.input)!r}).write_text('changed')
except (PermissionError, OSError): pass
else: raise AssertionError('Original was writable')
assert not any(k in os.environ for k in ('OPENAI_API_KEY', 'CODEX_HOME', 'SSH_AUTH_SOCK'))
s = socket.socket()
try: s.connect(('127.0.0.1', {listener.getsockname()[1]}))
except OSError: pass
else: raise AssertionError('Unexpected network access')
Path('assessment.md').write_text('Scoped original observation.')
Path('state.dat').write_bytes(b'original state')
print(os.environ['OMP_NUM_THREADS'])
''')
        self.files.run('control', 'work.py', 64*1024**2, 1)
        result = self.wait('control')
        self.assertEqual(result['status'], 'completed', result)
        self.assertEqual(result['output_tail'].strip(), '1')
        self.assertTrue(result['assigned_host_confirmed'])
        for key in ('job_id', 'directory', 'request', 'execution'):
            self.assertNotIn(key, result)
        report = self.files.finish('assessment.md')
        shutil.rmtree(self.root/'pbs-jobs')
        self.assertEqual(Files(self.config).finish('assessment.md'), report)
        self.assertEqual((self.workspace/'state.dat').read_bytes(), b'original state')
        self.assertIn('physical', self.input.read_text())

    def test_reentry_observes_original_after_submitting_client_exits(self):
        self.files.write('work.py', "import time\nfrom pathlib import Path\ntime.sleep(.4)\nPath('once').open('x').write('original')\n")
        path = self.root/'grants.json'
        path.write_text(json.dumps(self.config))
        child = subprocess.run([sys.executable, '-B', str(Path(__file__).with_name('research_files.py')), str(path)],
            input=json.dumps({'operation': 'run', 'arguments': dict(name='control', script='work.py', memory_bytes=64*1024**2, threads=1)}),
            capture_output=True, text=True)
        self.assertEqual(child.returncode, 0, child.stdout+child.stderr)
        result = self.wait('control')
        self.assertEqual(result['status'], 'completed', result)
        again = Files(self.config).run('control', 'work.py', 64*1024**2, 1)
        self.assertEqual(again['command_exit'], result['command_exit'])
        self.assertEqual(len(self.submissions()), 1)

        self.assertEqual(len(self.files.job()['jobs']), 1)

    def test_custom_collector_startup_through_hosted_owner(self):
        self.config['pbs']['destinations']['default']['observer'] = [collecting_observer(self.root)]
        self.config['pbs']['launcher_python'] = sys.executable
        self.config['pbs']['memory_reservation_bytes'] = 128*1024**3
        self.files = Files(self.config)
        self.files.write('work.py', 'import os\nfrom pathlib import Path\n'
            'assert "_AUTOTQFT_OBSERVER_STARTUP" not in os.environ\nPath("payload").touch()\n')
        self.files.run('custom', 'work.py', 64*1024**2, 1, sharing='exclusive')
        result = self.wait('custom')
        self.assertEqual(result['status'], 'completed', result)
        self.assertTrue((self.workspace/'payload').exists())
        (self.workspace/'payload').unlink()
        (self.root/'collector-case').write_text('research-ancestor')
        self.files.run('adverse', 'work.py', 64*1024**2, 1, sharing='exclusive')
        result = self.wait('adverse')
        self.assertEqual(result['status'], 'failed', result)
        self.assertEqual(result['command_exit']['exit_code'], 125)
        self.assertIsNone(result['command_exit']['started_at'])
        self.assertFalse((self.workspace/'payload').exists())
        self.assertEqual(len(self.submissions()), 2)

    def test_dual_role_hosted_submission_and_original_reentry(self):
        config = self.config['pbs']
        config['login_hosts'].append(config['compute_host'])
        config['sharing_modes'] = ['shared']
        config['observation'].update(cpu_headroom_cores=8, memory_headroom_bytes=16*1024**2)
        config['destinations']['default'].update(allow_login_compute=True,
                                                observer=[collecting_observer(self.root)])
        config['launcher_python'] = sys.executable
        (self.root/'collector-case').write_text('affinity-idle')
        (self.root/'peer-preflight').touch()
        self.files = Files(self.config)
        self.files.write('work.py', 'from pathlib import Path\nPath("once").open("x").write("original")\n')
        self.files.run('dual-role', 'work.py', 64*1024**2, 3)
        result = self.wait('dual-role')
        self.assertEqual(result['status'], 'completed', result)
        request = (self.directory('dual-role')/'request.json').read_bytes()
        self.assertEqual(json.loads(request)['threads'], 3)
        self.assertEqual(self.files.run('dual-role', 'work.py', 64*1024**2, 3)['command_exit'],
                         result['command_exit'])
        self.assertEqual((self.directory('dual-role')/'request.json').read_bytes(), request)
        self.assertEqual((self.workspace/'once').read_text(), 'original')
        self.assertEqual(len(self.submissions()), 1)

    def test_host_uses_common_reservation_and_retains_original_requirements(self):
        self.config['pbs']['memory_reservation_bytes'] = 1024**3
        files = Files(self.config)
        files.write('work.py', 'import os\nprint(os.environ["OMP_NUM_THREADS"])\n')
        refused = files.run('new-shared', 'work.py', 64*1024**2, 1)
        self.assertEqual(refused['status'], 'not_submitted')
        self.assertIn('Shared commands reserve',
                      refused['placement']['destinations']['default']['configuration']['reason'])
        self.assertFalse((files.pool/'new-shared').exists())
        self.assertFalse((self.root/'calls.jsonl').exists())
        # Reconnect to an original accepted under the earlier allocation policy.
        with patch.object(pbs, '_new_allocation'):
            files.run('reserved', 'work.py', 64*1024**2, 1)
        result = self.wait('reserved')
        self.assertEqual(result['status'], 'completed', result)
        self.assertEqual(result['requirements']['memory_bytes'], 64*1024**2)
        self.assertEqual(result['requirements']['threads'], 1)
        self.assertEqual(result['reservation'], {'memory_bytes': 1024**3})
        self.assertEqual(result['output_tail'].strip(), '1')
        self.assertIn('select=1:ncpus=1:mpiprocs=1:ompthreads=1:mem=1048576kb:host='+self.config['pbs']['compute_host'],
                      self.submissions()[0])
        self.assertEqual(files.run('reserved', 'work.py', 64*1024**2, 1)['name'], result['name'])
        # A new profile cannot change the meaning of an accepted command.
        self.config['pbs']['memory_reservation_bytes'] = 2*1024**3
        changed = Files(self.config)
        with self.assertRaisesRegex(ValueError, 'new name'):
            changed.run('reserved', 'work.py', 64*1024**2, 1)
        self.assertEqual(changed.job('reserved')['reservation'], result['reservation'])
        self.assertEqual(len(self.submissions()), 1)

    def test_unconfigured_reservation_equals_the_declared_requirement(self):
        self.files.write('work.py', 'print("done")\n')
        self.files.run('shared', 'work.py', 64*1024**2, 1)
        result = self.wait('shared')
        self.assertEqual(result['status'], 'completed', result)
        self.assertEqual(result['reservation']['memory_bytes'], result['requirements']['memory_bytes'])

    def test_healthy_destination_runs_despite_another_destinations_shared_minimum(self):
        settings = placement_profile(self.root, {'other': 'compute-b'})
        self.config['pbs']['destinations'].update(settings['destinations'])
        self.config['pbs']['destinations']['other']['memory_reservation_bytes'] = 64*1024**3
        self.files = Files(self.config)
        self.files.write('work.py', 'from pathlib import Path\n'
                         'with Path("executions.txt").open("a") as out: out.write("once\\n")\n')
        for index, options in enumerate(({'destination': 'default'}, {})):
            name = 'healthy'+str(index)
            self.files.run(name, 'work.py', 64*1024**2, 1, **options)
            result = self.wait(name)
            self.assertEqual(result['status'], 'completed', result)
            self.assertEqual(result['reservation']['memory_bytes'], 64*1024**2)
            self.assertEqual(Files(self.config).run(name, 'work.py', 64*1024**2, 1, **options)['command_exit'],
                             result['command_exit'])
        refused = self.files.run('invalid', 'work.py', 64*1024**2, 1, destination='other')
        self.assertEqual(refused['status'], 'not_submitted')
        self.assertIn('Shared commands reserve',
                      refused['placement']['destinations']['other']['configuration']['reason'])
        self.assertEqual((self.workspace/'executions.txt').read_text(), 'once\nonce\n')
        self.assertEqual(len(self.submissions()), 2)

    def test_first_submission_creates_the_pbs_operational_root(self):
        self.files.write('work.py', "from pathlib import Path\nPath('once').open('x').write('original')\n")
        # The shared filesystem exists, but only C owns creation of its small
        # operational directory. File access and empty job listing need no pool.
        self.files.pool.rmdir()
        self.assertEqual(self.files.job()['status'], 'observation_unavailable')
        self.assertEqual(self.files.usage()['status'], 'unavailable')
        path = self.root/'grants.json'
        path.write_text(json.dumps(self.config))
        child = subprocess.run([sys.executable, '-B', str(Path(__file__).with_name('research_files.py')), str(path)],
            input=json.dumps({'operation': 'run', 'arguments': dict(
                name='fresh', script='work.py', memory_bytes=64*1024**2, threads=1)}),
            capture_output=True, text=True)
        self.assertEqual(child.returncode, 0, child.stdout+child.stderr)
        self.assertEqual(self.wait('fresh')['status'], 'completed')
        self.assertEqual((self.workspace/'once').read_text(), 'original')
        self.assertEqual(len(self.submissions()), 1)

    def test_first_submission_and_reuse_ignore_stale_file_owner_pool(self):
        self.files.write('work.py', "from pathlib import Path\nPath('once').open('x').write('original')\n")
        self.files.pool.rmdir()
        self.files = Files(self.config)
        with self.stale_local_pool():
            initial = self.files.run('fresh', 'work.py', 64*1024**2, 1)
            self.assertNotEqual(initial['status'], 'observation_unavailable', initial)
            completed = self.wait('fresh')
            reused = Files(self.config).run('fresh', 'work.py', 64*1024**2, 1)
        self.assertEqual(completed['status'], 'completed')
        self.assertEqual(reused['command_exit'], completed['command_exit'])
        self.assertEqual((self.workspace/'once').read_text(), 'original')
        self.assertEqual(len(self.submissions()), 1)

    def test_linked_pool_reuses_the_original_command_and_complete_cost(self):
        alias = self.root / 'linked-pool'
        alias.symlink_to(self.files.pool, target_is_directory=True)
        self.config['pbs']['work_root'] = str(alias)
        self.files = Files(self.config)
        self.files.write('work.py', "import time\nfrom pathlib import Path\n"
                         "Path('once').open('x').write('original')\ntime.sleep(1.1)\nprint('original output')\n")
        with self.stale_local_pool():
            self.files.run('original', 'work.py', 64*1024**2, 1)
            completed = self.wait('original')
        paths = [self.directory('original') / name for name in
                 ('request.json', 'job_id', 'exit.json', 'output.log')]
        original = {p: p.read_bytes() for p in paths}
        with self.stale_local_pool(), self.stale_root_resolution():
            reused = Files(self.config).run('original', 'work.py', 64*1024**2, 1)
            listed = self.files.job(details=True)['jobs']
            costs = self.files.usage()
        self.assertEqual(completed['status'], 'completed')
        self.assertEqual(reused, completed)
        self.assertEqual(listed, [{k: v for k, v in completed.items() if k != 'output_tail'}])
        self.assertEqual(costs['status'], 'complete')
        self.assertEqual(costs['known_cpu_slot_seconds'], completed['cost']['cpu_slot_seconds'])
        self.assertGreaterEqual(costs['known_cpu_slot_seconds'], 1)
        self.assertEqual(completed['output_tail'].strip(), 'original output')
        self.assertEqual((self.workspace / 'once').read_text(), 'original')
        self.assertEqual({p: p.read_bytes() for p in paths}, original)
        self.assertEqual(len(self.submissions()), 1)

    def test_changed_profile_requirements_refuse_run_but_preserve_original_queries(self):
        self.files.write('work.py', 'print("original science")\n')
        self.files.run('original', 'work.py', 64*1024**2, 1)
        original = self.wait('original')
        request = self.directory('original')/'request.json'
        original_bytes = request.read_bytes()
        for field, value in (('walltime_seconds', 1200),
                             ('compute_host', 'different.example.invalid')):
            with self.subTest(field=field):
                changed_profile = {**self.config['pbs'], field: value}
                if field == 'compute_host':
                    changed_profile['destinations'] = {'default': dict(
                        self.config['pbs']['destinations']['default'], compute_host=value)}
                changed = Files({**self.config, 'pbs': changed_profile})
                with self.assertRaisesRegex(ValueError, 'changed PBS command'):
                    changed.run('original', 'work.py', 64*1024**2, 1)
                observed = changed.job('original')
                self.assertEqual(observed['status'], 'completed')
                self.assertEqual(observed['command_exit'], original['command_exit'])
                self.assertEqual(observed['requirements']['walltime_seconds'], 600)
                self.assertEqual(changed.job(details=True)['jobs'], [
                    {k: v for k, v in observed.items() if k != 'output_tail'}])
                self.assertEqual(request.read_bytes(), original_bytes)
        self.assertEqual(Files(self.config).run('original', 'work.py', 64*1024**2, 1)['command_exit'],
                         original['command_exit'])
        self.assertEqual(len(self.submissions()), 1)

    def test_lost_control_reply_does_not_duplicate_or_refute_science(self):
        self.files.write('work.py', "from pathlib import Path\nPath('once').open('x').write('retained')\n")
        original = pbs.Cluster.run
        def lose_reply(cluster, args, **options):
            result = original(cluster, args, **options)
            if 'qsub' in (options.get('input') or ''):
                raise subprocess.TimeoutExpired(['private-transport'], 30)
            return result
        with patch.object(pbs.Cluster, 'run', lose_reply):
            result = self.files.run('control', 'work.py', 64*1024**2, 1)
        self.assertEqual(result['status'], 'observation_unavailable')
        self.assertNotIn('private-transport', json.dumps(result))
        self.assertEqual(self.wait('control')['status'], 'completed')
        self.files.run('control', 'work.py', 64*1024**2, 1)
        self.assertEqual(len(self.submissions()), 1)

    def test_concurrent_reentry_never_submits_a_second_command(self):
        self.files.write('work.py', "from pathlib import Path\nPath('once').open('x').write('original')\n")
        with ThreadPoolExecutor(max_workers=2) as pool:
            values = list(pool.map(lambda _: Files(self.config).run('control', 'work.py', 64*1024**2, 1), range(2)))
        self.assertEqual(self.wait('control')['status'], 'completed', values)
        self.assertEqual(len(self.submissions()), 1)

    def test_busy_concurrent_observation_returns_the_original_hosted_job(self):
        self.files.write('work.py', 'print("retained original")\n')
        original_observe = pbs.observe
        main_thread = threading.current_thread()
        entered, finished = threading.Event(), threading.Event()
        def delayed(cluster, **options):
            if threading.current_thread() is not main_thread:
                entered.set()
                if not finished.wait(10):
                    raise RuntimeError('Concurrent hosted original did not finish.')
            return original_observe(cluster, **options)
        with patch.object(pbs, 'observe', side_effect=delayed), ThreadPoolExecutor(max_workers=1) as pool:
            pending = pool.submit(Files(self.config).run, 'control', 'work.py', 64*1024**2, 1)
            try:
                self.assertTrue(entered.wait(10))
                self.files.run('control', 'work.py', 64*1024**2, 1)
                completed = self.wait('control')
                self.assertEqual(completed['status'], 'completed')
                directory = self.directory('control')
                original = {p.name: p.read_bytes() for p in directory.iterdir()}
                hostname = self.config['pbs']['compute_host']
                (self.root/'observations.json').write_text(json.dumps({hostname: {'busy_cpu_cores': 64}}))
            finally:
                finished.set()
            returned = pending.result()
        self.assertEqual(returned['status'], 'completed', returned)
        self.assertEqual(returned, completed)
        self.assertEqual({p.name: p.read_bytes() for p in directory.iterdir()}, original)
        self.assertEqual(len(self.submissions()), 1)

    def test_missing_submission_identity_is_recovered_without_retry(self):
        self.files.write('work.py', 'print("done")\n')
        self.files.run('control', 'work.py', 64*1024**2, 1)
        self.assertEqual(self.wait('control')['status'], 'completed')
        (self.directory('control')/'job_id').unlink()
        again = self.files.run('control', 'work.py', 64*1024**2, 1)
        self.assertEqual(again['status'], 'completed')
        self.assertEqual(len(self.submissions()), 1)

    def test_existing_single_host_command_reenters_with_explicit_default_grant(self):
        self.files.write('work.py', 'print("retained command")\n')
        submit = pbs.submit
        def original_single_host(*args, **options):
            options.pop('compute_hosts')
            return submit(*args, **options)
        with patch.object(pbs, 'submit', side_effect=original_single_host):
            self.files.run('original', 'work.py', 64*1024**2, 1)
        self.assertEqual(self.wait('original')['status'], 'completed')
        request = self.directory('original')/'request.json'
        legacy = json.loads(request.read_text())
        legacy.pop('compute_hosts'); legacy.pop('placement_intent')
        request.write_text(json.dumps(legacy))
        original = request.read_bytes()
        self.assertNotIn('compute_hosts', json.loads(original))
        repeated = Files(self.config).run('original', 'work.py', 64*1024**2, 1)
        self.assertEqual(repeated['status'], 'completed')
        self.assertEqual(request.read_bytes(), original)
        self.assertEqual(len(self.submissions()), 1)

    def test_completed_output_remains_available_through_scheduler_outage(self):
        self.files.write('work.py', "from pathlib import Path\nPath('result.txt').open('x').write('original result')\nprint('result ready')\n")
        self.files.run('original', 'work.py', 64*1024**2, 1)
        self.assertEqual(self.wait('original')['status'], 'completed')
        path = self.root/'pbs-bin/qstat'
        path.write_text('#!/bin/sh\nprintf "%s\\n" "qstat: cannot connect to server" >&2\nexit 150\n')
        observed = Files(self.config).job('original')
        self.assertEqual(observed['status'], 'observation_unavailable')
        self.assertEqual(observed['command_exit']['exit_code'], 0)
        self.assertIn('result ready', observed['output_tail'])
        self.assertIn('cannot connect', observed['control_error']['message'])
        self.assertEqual(Files(self.config).job(details=True)['jobs'], [
            {k: v for k, v in observed.items() if k != 'output_tail'}])
        compact = Files(self.config).job()['jobs'][0]
        for key in ('status', 'command_exit', 'control_error', 'cost'):
            self.assertEqual(compact[key], observed[key])
        self.assertEqual(Files(self.config).read('result.txt')['text'], 'original result')
        delivered = Files(self.config).finish('result.txt')
        self.assertEqual(Path(delivered['file']).read_text(), 'original result')
        self.assertEqual(len(self.submissions()), 1)

    def test_submission_diagnostic_survives_reentry_without_authorizing_retry(self):
        self.files.write('work.py', 'print("must not execute")\n')
        path = self.root/'pbs-bin/qsub'
        path.write_text('#!'+sys.executable+'\nfrom pathlib import Path\nimport sys\n'
            'root=Path(__file__).parent.parent\n'
            '(root/"attempted").open("a").write("x")\n'
            'print("qsub: Unknown queue synthetic_missing_queue",file=sys.stderr)\nsys.exit(150)\n')
        failed = self.files.run('original', 'work.py', 64*1024**2, 1)
        self.assertEqual(failed['status'], 'observation_unavailable')
        self.assertEqual(failed['control_operation'], 'submit')
        self.assertEqual(failed['control_error']['exit_code'], 150)
        self.assertIn('Unknown queue', failed['control_error']['message'])
        for result in (Files(self.config).job('original'),
                       Files(self.config).run('original', 'work.py', 64*1024**2, 1)):
            self.assertEqual(result['status'], 'submission_unknown')
            self.assertIn('Unknown queue', result['submission_diagnostic'])
        self.assertEqual((self.root/'attempted').read_text(), 'x')
        self.assertFalse((self.directory('original')/'exit.json').exists())

    def test_other_workspace_and_changed_submission_are_not_reused(self):
        self.files.write('work.py', 'print("done")\n')
        self.files.run('control', 'work.py', 64*1024**2, 1)
        self.assertEqual(self.wait('control')['status'], 'completed')
        other = self.root/'other'; other.mkdir()
        with self.assertRaisesRegex(ValueError, 'another research workspace'):
            Files({**self.config, 'workspace': str(other)}).job(self.files.job('control')['name'], stop=True)
        self.files.write('different.py', 'raise SystemExit(17)\n')
        for script, threads in [('different.py', 1), ('work.py', 2)]:
            with self.assertRaisesRegex(ValueError, 'changed PBS command'):
                self.files.run('control', script, 64*1024**2, threads)
        self.assertEqual(len(self.submissions()), 1)

    def test_racing_creation_cannot_replace_command_identity(self):
        self.files.write('original.py', 'print("ORIGINAL_SCIENCE")\n')
        self.files.write('changed.py', 'print("DIFFERENT_SCIENCE")\n')
        for name, contender, script, threads, error in (
                ('different-command', self.files, 'changed.py', 1, 'changed PBS command'),
                ('different-resources', self.files, 'original.py', 2, 'changed PBS command')):
            with self.subTest(name=name):
                original_run = pbs.Cluster.run
                raced = False
                def read_before_creation(cluster, args, **options):
                    nonlocal raced
                    observed = original_run(cluster, args, **options)
                    if (not raced and args[:2] == ['sh', '-c'] and args[2].startswith('if test -e')
                            and 'request.json' in args[2] and not observed.stdout.strip()):
                        raced = True
                        self.files.run(name, 'original.py', 64*1024**2, 1)
                        self.assertEqual(self.wait(name)['status'], 'completed')
                    return observed
                # Publish the original between the contender's existence
                # observation and next step; commands and PBS receipts are real.
                with patch.object(pbs.Cluster, 'run', read_before_creation):
                    result = contender.run(name, script, 64*1024**2, threads)
                self.assertTrue(raced)
                self.assertEqual(result['status'], 'observation_unavailable', result)
                self.assertNotIn('script', result)
                self.assertNotIn('output_tail', result)
                with self.assertRaisesRegex(ValueError, error):
                    contender.run(name, script, 64*1024**2, threads)
        self.assertEqual(len(self.submissions()), 2)

    def test_explicit_stop_preserves_completed_files(self):
        self.files.write('work.py', "import time\nfrom pathlib import Path\nPath('partial.txt').write_text('retained')\ntime.sleep(60)\n")
        self.files.run('control', 'work.py', 64*1024**2, 1)
        deadline = time.monotonic()+10
        while not (self.workspace/'partial.txt').exists() and time.monotonic() < deadline:
            time.sleep(.04)
        # Query/stop concerns the original request, even when future runs have
        # a different selected host or deadline in the operator's profile.
        changed = Files({**self.config, 'pbs': {**self.config['pbs'],
            'walltime_seconds': 1200, 'compute_host': 'different.example.invalid',
            'destinations': {}}})
        result = changed.job('control', stop=True)
        self.assertTrue(result['stop_requested'])
        self.assertNotEqual(self.wait('control')['status'], 'completed')
        self.assertEqual((self.workspace/'partial.txt').read_text(), 'retained')

    def test_backend_selection_is_explicit_and_not_a_local_fallback(self):
        with self.assertRaisesRegex(ValueError, 'either'):
            Files({**self.config, 'pool': str(self.root/'local')})
        self.files.write('work.py', 'print("done")\n')
        with patch.object(pbs.Cluster, 'run', side_effect=OSError('private endpoint')):
            self.assertEqual(self.files.run('control', 'work.py', 64*1024**2, 1)['status'], 'observation_unavailable')
        self.assertFalse((self.root/'calls.jsonl').exists())

    def test_linux_confinement_is_an_explicit_dependency_without_fallback(self):
        self.files.write('work.py', 'print("done")\n')
        with patch('research_files.sys.platform', 'linux'), patch('research_files.shutil.which', return_value=None):
            # Absence must be observed at intake. An already selected launcher
            # correctly survives later PATH changes on a qualified Linux host.
            files = Files(self.config)
            with self.assertRaisesRegex(RuntimeError, 'qualified bubblewrap'):
                files.run('control', 'work.py', 64*1024**2, 1)
        self.assertFalse((self.root/'calls.jsonl').exists())

    def test_linux_launch_receives_threads_but_pbs_requirements_stay_immutable(self):
        launcher = linux_arguments_fixture(self.root)
        self.config['bubblewrap'] = str(launcher)
        self.config['environment']['OMP_NUM_THREADS'] = '99'
        self.files = Files(self.config)
        self.files.write('work.py', '''import json, os
from pathlib import Path
with Path('observed.json').open('x') as output:
    json.dump(dict(os.environ), output)
''')
        with linux_arguments_platform(), \
                patch.dict(sys.modules, {'autotqft.execution.local': None}):
            self.files.run('control', 'work.py', 64*1024**2, 2)
            result = self.wait('control')
            self.assertEqual(result['status'], 'completed', result)
            again = Files(self.config).run('control', 'work.py', 64*1024**2, 2)
            self.assertEqual(again['command_exit'], result['command_exit'])
            with self.assertRaisesRegex(ValueError, 'changed PBS command'):
                self.files.run('control', 'work.py', 64*1024**2, 1)
        observed = json.loads((self.workspace/'observed.json').read_text())
        for key in pbs.THREAD_ENV:
            self.assertEqual(observed[key], '2', key)
        self.assertEqual(len(self.submissions()), 1)


class PBSRecoveryTest(unittest.TestCase):
    def directory(self, name):
        return self.files.pool / self.files.job(name)['name']

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='autotqft-pbs-recovery-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.workspace = self.root/'science'; self.workspace.mkdir()
        profile, actual = recovery_fixture(self.root)
        self.config = dict(workspace=str(self.workspace), read_paths=[],
            python=sys.executable, runtime_paths=[sys.prefix, sys.base_prefix],
            environment={'PATH': os.defpath}, pbs=profile,
            pbs_destinations={'alternate': dict(compute_host=actual, ssh_hops=[],
                observer=[str(self.root/'node-observer-alternate')])})
        choose = patch.object(pbs.secrets, 'choice', side_effect=lambda candidates: candidates[0])
        choose.start(); self.addCleanup(choose.stop)
        self.files = Files(self.config)
        self.files.write('work.py', "from pathlib import Path\nPath('once.txt').open('x').write('original physical input')\n")

    def run_job(self, name='original', **options):
        return self.files.run(name, 'work.py', 64*1024**2, 1, **options)

    def calls(self, name):
        p = self.root/'calls.jsonl'
        return [json.loads(line) for line in p.read_text().splitlines() if json.loads(line)[0] == name] if p.exists() else []

    def wait(self):
        deadline = time.monotonic()+15
        while time.monotonic() < deadline:
            result = Files(self.config).job('original')
            if result['status'] in ('completed', 'failed'):
                return result
            time.sleep(.04)
        self.fail('Disposable original command did not finish.')

    def test_slow_valid_busy_peer_does_not_block_hosted_submission(self):
        # Keep the peer slower than the lifetime while allowing the real
        # local scheduler subprocesses time to finish under test-runner load.
        self.config['pbs']['observation']['max_age_seconds'] = 2
        (self.root/'observations.json').write_text(json.dumps({
            'unavailable': {'delay': 2.5, 'busy_cpu_cores': 64}}))
        self.files = Files(self.config)
        submitted = self.run_job()
        self.assertIn(submitted['status'], ('running', 'completed'), submitted)
        result = self.wait()
        self.assertEqual(result['status'], 'completed', result)
        self.assertEqual(result['destination'], 'alternate')
        probes = (self.root/'probes.jsonl').read_bytes()
        rows = [json.loads(line) for line in probes.splitlines()]
        self.assertEqual(sum(row['host'] == 'unavailable' for row in rows), 1)
        request = self.directory('original')/'request.json'
        original = request.read_bytes()
        self.assertEqual(self.run_job()['status'], 'completed')
        self.assertEqual(request.read_bytes(), original)
        self.assertEqual((self.root/'probes.jsonl').read_bytes(), probes)
        self.assertEqual(len(self.calls('qsub')), 1)

    def test_diagnosis_preserves_queue_defaults_and_individual_vnodes(self):
        (self.root/'default-ineligible').touch()
        self.assertEqual(self.files.site()['destinations'], ['default', 'alternate'])
        self.assertFalse(self.calls('qsub'))
        first = self.files.site('default')
        second = self.files.site('alternate')
        self.assertEqual(first['queue_attributes']['default_chunk'], {'main_pool': 'True'})
        self.assertEqual(len(first['vnodes']), 1)
        self.assertFalse(next(iter(first['vnodes'].values()))['resources_available']['main_pool'])
        self.assertEqual(len(second['vnodes']), 2)
        self.assertTrue(second['physical_occupancy']['observation']['coverage']['processes'])
        self.assertTrue(any(v['resources_available'].get('main_pool') == 'True' for v in second['vnodes'].values()))
        self.run_job()
        result = self.wait()
        self.assertEqual(result['submitted_destination'], 'alternate')
        self.assertEqual(result['status'], 'completed')
        self.assertEqual(len(self.calls('qsub')), 1)

    def test_adjust_reconnect_and_consume_original_science(self):
        self.run_job()
        original = (self.directory('original')/'request.json').read_bytes()
        identity = (self.directory('original')/'job_id').read_bytes()
        self.files.job('original', destination='alternate')
        result = self.wait()
        self.assertEqual(result['status'], 'completed', result)
        self.assertEqual(result['destination'], 'alternate')
        self.assertEqual(result['submitted_destination'], 'default')
        self.assertEqual((self.workspace/'once.txt').read_text(), 'original physical input')
        self.assertEqual((self.directory('original')/'request.json').read_bytes(), original)
        self.assertEqual((self.directory('original')/'job_id').read_bytes(), identity)
        self.assertEqual(self.run_job()['status'], 'completed')
        self.assertEqual(self.files.job('original', destination='alternate')['status'], 'completed')
        self.assertEqual(len(self.calls('qsub')), 1)
        self.assertEqual(len(self.calls('qalter')), 1)
        self.assertFalse(self.calls('qdel'))

    def test_legacy_explicit_destination_reentry_preserves_original_and_grants(self):
        self.run_job(destination='default')
        path = self.directory('original')/'request.json'
        retained = json.loads(path.read_text())
        del retained['placement_intent']
        path.write_text(json.dumps(retained))
        original, identity = path.read_bytes(), (path.parent/'job_id').read_bytes()
        probes = (self.root/'probes.jsonl').read_bytes()
        config = {**self.config, 'pbs': {**self.config['pbs'], 'observation': None}}
        files = Files(config)
        self.assertEqual(files.run('original', 'work.py', 64*1024**2, 1,
                                   destination='default')['status'], 'waiting')
        with self.assertRaisesRegex(ValueError, 'new name'):
            files.run('original', 'work.py', 64*1024**2, 1, destination='alternate')
        self.assertEqual(path.read_bytes(), original)
        self.assertEqual((path.parent/'job_id').read_bytes(), identity)
        self.assertEqual((self.root/'probes.jsonl').read_bytes(), probes)
        self.assertEqual(len(self.calls('qsub')), 1)
        self.assertFalse(self.calls('qalter'))

    def test_retarget_uses_the_original_queue_and_server_after_profile_changes(self):
        self.run_job()
        (self.root/'defer-adjusted').touch()
        path = self.root/'waiting-job.json'
        saved = json.loads(path.read_text())
        request = (self.directory('original')/'request.json').read_bytes()
        identity = (self.directory('original')/'job_id').read_bytes()
        original_run = pbs.Cluster.run
        original_started = True
        def native(cluster, args, **options):
            result = original_run(cluster, args, **options)
            if '-Bf' in args:
                server = args[-1] if args[-1] != 'json' else 'new.example.invalid'
                result.stdout = json.dumps({'Server': {server: {'default_queue': 'new'}}})
            elif '-Qf' in args:
                queue = args[-1].split('@')[0]
                attributes = next(iter(json.loads(result.stdout)['Queue'].values()))
                attributes['started'] = original_started if queue == 'original' else not original_started
                result.stdout = json.dumps({'Queue': {queue: attributes}})
            return result
        for profile_queue, original_started in (('new@new.example.invalid', True),
                                                 ('new@new.example.invalid', False), (None, True)):
            with self.subTest(profile_queue=profile_queue, original_started=original_started):
                # The observed server also differs from the submission ID's origin.
                path.write_text(json.dumps({**saved, 'evidence': {
                    'queue': 'original', 'server': 'current.example.invalid'}}))
                files = Files({**self.config, 'pbs': {**self.config['pbs'], 'queue': profile_queue}})
                edits = len(self.calls('qalter'))
                with patch.object(pbs.Cluster, 'run', native):
                    result = files.job('original', destination='alternate')
                self.assertEqual(len(self.calls('qalter')) - edits, int(original_started))
                self.assertEqual('adjustment_error' in result, not original_started)
                queries = [call for call in self.calls('qstat') if '-Qf' in call]
                self.assertEqual(queries[-1][-1], 'original@current.example.invalid')
                self.assertEqual([call for call in self.calls('qstat') if '-Bf' in call][-1][-1],
                                 'current.example.invalid')
                self.assertIn(['pbsnodes', '-s', 'current.example.invalid', '-av', '-F', 'json'],
                              self.calls('pbsnodes'))
                self.assertEqual(files.pbs['queue'], profile_queue)
        for missing in ('queue', 'server'):
            path.write_text(json.dumps({**saved, 'evidence': {
                'queue': 'original', 'server': 'current.example.invalid', missing: None}}))
            edits = len(self.calls('qalter'))
            result = self.files.job('original', destination='alternate')
            self.assertIn('adjustment_error', result)
            self.assertEqual(len(self.calls('qalter')), edits)
        self.assertEqual((self.directory('original')/'request.json').read_bytes(), request)
        self.assertEqual((self.directory('original')/'job_id').read_bytes(), identity)
        self.assertEqual(len(self.calls('qsub')), 1)
        self.assertFalse(self.calls('qdel'))

    def test_start_race_is_rejected_by_native_pbs_without_replacement(self):
        self.run_job()
        (self.root/'start-race').touch()
        result = self.files.job('original', destination='alternate')
        self.assertEqual(result['status'], 'running')
        self.assertEqual(result['adjustment_error']['exit_code'], 150)
        self.assertIn('while job is running', result['adjustment_error']['message'])
        self.assertEqual(self.files.job('original')['status'], 'running')
        self.assertEqual(len(self.calls('qsub')), 1)
        self.assertEqual(len(self.calls('qalter')), 1)
        self.assertFalse(self.calls('qdel'))

    def test_native_adjustment_refusal_preserves_reason_and_original_wait(self):
        self.run_job()
        (self.root/'deny-adjustment').touch()
        result = self.files.job('original', destination='alternate')
        self.assertEqual(result['status'], 'waiting')
        self.assertEqual(result['destination'], 'default')
        self.assertEqual(result['adjustment_error']['exit_code'], 159)
        self.assertIn('Unauthorized Request', result['adjustment_error']['message'])
        self.assertEqual(len(self.calls('qsub')), 1)
        self.assertEqual(len(self.calls('qalter')), 1)
        self.assertFalse(self.calls('qdel'))

    def test_stop_and_adjust_are_separate_and_stop_remains_effective(self):
        self.run_job()
        with self.assertRaisesRegex(ValueError, 'separately'):
            self.files.job('original', stop=True, destination='alternate')
        with self.assertRaisesRegex(ValueError, 'Select one'):
            self.files.job(destination='alternate')
        (self.root/'delayed-delete').touch()
        self.files.job('original', stop=True)
        with self.assertRaisesRegex(ValueError, 'unstarted'):
            self.files.job('original', destination='alternate')
        self.assertFalse(self.calls('qalter'))

    def test_native_execution_evidence_survives_missing_wrapper_receipts(self):
        self.run_job()
        path = self.root/'waiting-job.json'
        saved = json.loads(path.read_text())
        controls = [dict(job_state='F', Exit_status=271, exec_host='compute.example.invalid/0',
                         resources_used={'cput': '00:00:10'}),
                    dict(exec_host='compute.example.invalid/0'), dict(exec_vnode='(compute:ncpus=1)'),
                    dict(stime='previous start'), dict(resources_used={'cput': '00:00:10'}),
                    dict(resources_used={'walltime': '00:00:02'})]
        for evidence in controls:
            with self.subTest(evidence=evidence):
                path.write_text(json.dumps({**saved, 'evidence': evidence}))
                observed = self.files.job('original')
                if 'exec_host' in evidence:
                    self.assertEqual(observed['execution_host'], evidence['exec_host'])
                with self.assertRaisesRegex(ValueError, 'unstarted'):
                    self.files.job('original', destination='alternate')
        self.assertFalse(self.calls('qalter'))
        self.assertEqual(len(self.calls('qsub')), 1)

    def test_lost_adjustment_reply_and_concurrent_reentry_never_duplicate(self):
        self.run_job()
        original = pbs.Cluster.run
        def lose_reply(cluster, args, **options):
            result = original(cluster, args, **options)
            if Path(args[0]).name == 'qalter':
                raise subprocess.TimeoutExpired(['control'], 30)
            return result
        with patch.object(pbs.Cluster, 'run', lose_reply):
            self.assertEqual(self.files.job('original', destination='alternate')['status'],
                             'observation_unavailable')
        with ThreadPoolExecutor(max_workers=2) as pool:
            list(pool.map(lambda _: Files(self.config).job('original', destination='alternate'), range(2)))
        self.assertEqual(self.wait()['status'], 'completed')
        self.assertEqual(len(self.calls('qsub')), 1)
        self.assertEqual(len(self.calls('qalter')), 1)
        self.assertEqual((self.workspace/'once.txt').read_text(), 'original physical input')

    def test_simultaneous_first_adjustments_keep_one_execution(self):
        self.run_job()
        with ThreadPoolExecutor(max_workers=2) as pool:
            list(pool.map(lambda _: Files(self.config).job('original', destination='alternate'), range(2)))
        self.assertEqual(self.wait()['status'], 'completed')
        self.assertEqual(len(self.calls('qsub')), 1)
        self.assertFalse(self.calls('qdel'))

    def test_uncertain_submission_is_not_adjusted_or_repeated(self):
        (self.root/'accepted-without-identity').touch()
        self.assertEqual(self.run_job()['status'], 'observation_unavailable')
        self.assertEqual(self.files.job('original')['status'], 'submission_unknown')
        with self.assertRaisesRegex(ValueError, 'unstarted'):
            self.files.job('original', destination='alternate')
        self.assertEqual(self.run_job()['status'], 'submission_unknown')
        self.assertEqual(len(self.calls('qsub')), 1)

    def test_lost_reply_with_retained_identity_observes_original(self):
        original = pbs.Cluster.run
        def lose_reply(cluster, args, **options):
            result = original(cluster, args, **options)
            if 'qsub' in (options.get('input') or ''): raise subprocess.TimeoutExpired(['control'], 30)
            return result
        with patch.object(pbs.Cluster, 'run', lose_reply):
            self.assertEqual(self.run_job()['status'], 'observation_unavailable')
        self.assertEqual(self.files.job('original')['status'], 'waiting')
        self.assertEqual(self.run_job()['status'], 'waiting')
        self.assertEqual(len(self.calls('qsub')), 1)

    def test_only_granted_compute_hosts_are_selectable(self):
        for destination in ('ungranted', '../alternate', ['alternate']):
            with self.subTest(destination=destination), self.assertRaisesRegex(ValueError, 'authorized'):
                self.run_job(destination=destination)
        self.assertFalse(self.calls('qsub'))
        with self.assertRaisesRegex(ValueError, 'login host'):
            Files({**self.config, 'pbs_destinations': {'alternate': {'compute_host': 'login.example.invalid'}}}).site('alternate')
        with self.assertRaisesRegex(ValueError, 'login host'):
            Files({**self.config, 'pbs_destinations': {'alternate': {'compute_host': 'login.example.invalid'}}}).run(
                'invalid', 'work.py', 64*1024**2, 1)

    def test_input_locality_survives_reentry_and_refuses_queued_retargeting(self):
        waiting = self.run_job(eligible_destinations=['default'])
        self.assertEqual(waiting['status'], 'waiting')
        self.assertEqual(waiting['eligible_destinations'], ['default'])
        job = self.directory('original')
        originals = {p.name: p.read_bytes() for p in job.iterdir() if p.is_file()}
        cold = Files(self.config)
        self.assertEqual(cold.run('original', 'work.py', 64*1024**2, 1,
                                 eligible_destinations=['default']), waiting)
        with self.assertRaisesRegex(ValueError, 'did not authorize'):
            cold.job('original', destination='alternate')
        for allowed in (None, ['default', 'alternate']):
            with self.subTest(allowed=allowed), self.assertRaisesRegex(ValueError, 'changed PBS command'):
                cold.run('original', 'work.py', 64*1024**2, 1, eligible_destinations=allowed)
        self.assertEqual(originals, {p.name: p.read_bytes() for p in job.iterdir() if p.is_file()})
        self.assertEqual(len(self.calls('qsub')), 1)
        self.assertFalse(self.calls('qalter'))
        self.assertFalse((self.workspace/'once.txt').exists())

    def test_input_locality_can_select_the_nondefault_owner(self):
        result = self.run_job(destination='alternate', eligible_destinations=['alternate'])
        self.assertEqual(result['eligible_destinations'], ['alternate'])
        self.assertEqual(self.wait()['status'], 'completed')
        self.assertEqual((self.workspace/'once.txt').read_text(), 'original physical input')
        with self.assertRaisesRegex(ValueError, 'did not authorize'):
            Files(self.config).job('original', destination='default')
        self.assertEqual(len(self.calls('qsub')), 1)
        self.assertFalse(self.calls('qalter'))

    def test_input_locality_refuses_invalid_or_ungranted_destinations_before_submission(self):
        for allowed in ([], 'default', {'default': True}, ['ungranted'], [None],
                        ['default', 'ungranted']):
            with self.subTest(allowed=allowed), self.assertRaises(ValueError):
                self.run_job(eligible_destinations=allowed)
        self.assertFalse(self.calls('qsub'))
        self.assertFalse((self.directory('original')).exists())
        with self.assertRaises(ValueError):
            self.run_job(destination='default', eligible_destinations=['alternate'])

    def test_input_locality_survives_an_ambiguous_submission_reply(self):
        original = pbs.Cluster.run
        def lose_reply(cluster, args, **options):
            result = original(cluster, args, **options)
            if 'qsub' in (options.get('input') or ''):
                raise subprocess.TimeoutExpired(['control'], 30)
            return result
        with patch.object(pbs.Cluster, 'run', lose_reply):
            self.assertEqual(self.run_job(eligible_destinations=['default'])['status'],
                             'observation_unavailable')
        self.assertEqual(Files(self.config).job('original')['eligible_destinations'], ['default'])
        self.assertEqual(self.run_job(eligible_destinations=['default'])['status'], 'waiting')
        with self.assertRaisesRegex(ValueError, 'did not authorize'):
            self.files.job('original', destination='alternate')
        self.assertEqual(len(self.calls('qsub')), 1)
        self.assertFalse(self.calls('qalter'))

    def test_remote_owner_preserves_input_locality_without_copying_inputs(self):
        grants = self.root/'owner.json'; grants.write_text(json.dumps(self.config))
        receive = self.root/'received'; receive.mkdir()
        control = {'workspace': str(receive), 'remote': {
            'workspace': str(self.workspace), 'read_paths': [],
            'command': [sys.executable, '-B', str(Path(__file__).with_name('research_files.py')), str(grants)]}}
        call = lambda operation, **arguments: remote_call(control, operation, arguments)
        submitted = call('run', name='original', script='work.py', memory_bytes=64*1024**2,
                         threads=1, eligible_destinations=['default'])
        self.assertEqual(submitted['eligible_destinations'], ['default'])
        self.assertEqual(call('job', name='original')['eligible_destinations'], ['default'])
        with self.assertRaisesRegex(RuntimeError, 'did not authorize'):
            call('job', name='original', destination='alternate')
        self.assertEqual(list(receive.iterdir()), [])
        self.assertFalse((self.workspace/'once.txt').exists())
        self.assertEqual(len(self.calls('qsub')), 1)
        self.assertFalse(self.calls('qalter'))

    def test_remote_command_read_selection_is_bound_to_the_original(self):
        history = self.root/'history.txt'; history.write_text('retained original')
        self.config['read_paths'] = [str(history)]
        self.files = Files(self.config)
        grants = self.root/'owner.json'; grants.write_text(json.dumps(self.config))
        receive = self.root/'received'; receive.mkdir()
        control = {'workspace': str(receive), 'remote': {
            'workspace': str(self.workspace), 'read_paths': [str(history)],
            'command': [sys.executable, '-B', str(Path(__file__).with_name('research_files.py')), str(grants)]}}
        call = lambda operation, **arguments: remote_call(control, operation, arguments)
        arguments = dict(name='original', script='work.py', memory_bytes=64*1024**2,
                         threads=1, eligible_destinations=['default'], read_paths=[])
        submitted = call('run', **arguments)
        self.assertEqual(submitted['status'], 'waiting')
        original = (self.directory('original')/'request.json').read_bytes()
        self.assertEqual(call('run', **arguments), submitted)
        for selected in (None, [str(history)]):
            with self.subTest(selected=selected), self.assertRaisesRegex(RuntimeError, 'changed PBS command'):
                call('run', **{**arguments, 'read_paths': selected})
        self.assertEqual((self.directory('original')/'request.json').read_bytes(), original)
        self.assertEqual(len(self.calls('qsub')), 1)
        self.assertFalse(self.calls('qalter'))
        self.assertEqual(call('read', path=str(history))['text'], 'retained original')

    def test_adjustment_cannot_expand_a_jobs_original_authorization(self):
        files = Files({**self.config, 'pbs_destinations': {}})
        files.run('original', 'work.py', 64*1024**2, 1)
        with self.assertRaisesRegex(ValueError, 'did not authorize'):
            self.files.job('original', destination='alternate')
        self.assertFalse(self.calls('qalter'))

    def test_adjustment_preserves_all_native_resource_constraints(self):
        self.run_job()
        path = self.root/'waiting-job.json'; saved = json.loads(path.read_text())
        saved['select'] += ':site_label=qualified:custom_memory=128'
        path.write_text(json.dumps(saved)); (self.root/'defer-adjusted').touch()
        result = self.files.job('original', destination='alternate')
        self.assertEqual(result['status'], 'waiting')
        selection = result['resources']['select']
        self.assertIn(':site_label=qualified:custom_memory=128', selection)
        self.assertEqual(result['destination'], 'alternate')
        self.assertEqual(len(self.calls('qalter')), 1)
        self.assertIn(':mem=65536kb:', selection)
        self.assertIn(':ncpus=1:', selection)
        self.assertEqual(result['requirements']['threads'], 1)
        self.assertEqual(len(self.calls('qsub')), 1)

    def test_compute_observation_is_owned_by_common_profile(self):
        observed = self.files.site('alternate')['physical_occupancy']['observation']
        self.assertEqual(observed['hostname'], self.config['pbs_destinations']['alternate']['compute_host'])
        self.assertTrue(all(observed['coverage'].values()))
        alias = self.workspace/'observe'; alias.symlink_to(self.root/'node-observer')
        alternate = {**self.config['pbs_destinations']['alternate'], 'observer': [str(alias)]}
        with self.assertRaisesRegex(ValueError, 'outside'):
            Files({**self.config, 'pbs_destinations': {'alternate': alternate}})
        with patch.object(pbs.Cluster, 'run', side_effect=subprocess.TimeoutExpired(['private-control'], 30)):
            site = self.files.site('alternate')
            self.assertEqual(site['status'], 'observation_unavailable')
            self.assertEqual(site['physical_occupancy']['status'], 'unavailable')
        self.assertFalse(self.calls('qsub'))

    def test_retired_observation_does_not_block_original_jobs_or_results(self):
        self.run_job()
        for program in self.root.glob('node-observer*'):
            program.unlink()
        files = Files(self.config)
        self.assertIn('Path', files.read('work.py')['text'])
        self.assertEqual(files.job('original')['status'], 'waiting')
        self.assertEqual(files.run('original', 'work.py', 64*1024**2, 1)['status'], 'waiting')
        self.assertEqual(files.site('alternate')['physical_occupancy']['status'], 'unavailable')
        self.assertEqual(files.run('new-command', 'work.py', 64*1024**2, 1)['status'], 'not_submitted')
        self.assertEqual(len(self.calls('qsub')), 1)

    def test_observer_alias_chain_cannot_cross_the_research_workspace(self):
        trusted = self.root/'node-observer'
        mutable = self.workspace/'observer-link'; mutable.symlink_to(trusted)
        external = self.root/'external-observer'; external.symlink_to(mutable)
        directory = self.workspace/'observer-directory'; directory.symlink_to(self.root, target_is_directory=True)
        ancestor = self.root/'external-directory'; ancestor.symlink_to(directory, target_is_directory=True)
        for alias in (external, ancestor/'node-observer', self.workspace/'not-created-yet'):
            with self.subTest(alias=alias.name):
                alternate = dict(self.config['pbs_destinations']['alternate'], observer=[str(alias)])
                with self.assertRaisesRegex(ValueError, 'outside'):
                    Files({**self.config, 'pbs_destinations': {'alternate': alternate}})
        self.assertFalse(self.calls('qsub'))

    def test_accepted_observer_is_canonical_in_retained_startup(self):
        trusted = self.root/'node-observer-alternate'
        alias = self.root/'external-observer'; alias.symlink_to(trusted)
        config = {**self.config, 'pbs_destinations': {'alternate': dict(
            self.config['pbs_destinations']['alternate'], observer=[str(alias)])}}
        files = Files(config)
        files.run('original', 'work.py', 64*1024**2, 1)
        job = Path(config['pbs']['work_root'])/files.job('original')['name']
        original = (job/'request.json').read_bytes()
        replacement = self.workspace/'replacement'
        marker = self.root/'outside-grant-marker'
        replacement.write_text('#!'+sys.executable+'\nfrom pathlib import Path\nPath('+repr(str(marker))+').touch()\n')
        replacement.chmod(0o700)
        alias.unlink(); alias.symlink_to(replacement)
        # Run the actual retained shell and confined payload at an authorized
        # destination after changing the alias used by the initial profile.
        script = job/'run.sh'
        self.assertNotIn(str(alias), script.read_text())
        result = subprocess.run(['sh', str(script)], env={'PATH': os.defpath,
            'PBS_JOBID': '41.server.example.invalid'}, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0)
        self.assertFalse(marker.exists())
        self.assertEqual(json.loads((job/'startup.json').read_text())['status'], 'available')
        self.assertEqual((job/'request.json').read_bytes(), original)
        self.assertEqual(len(self.calls('qsub')), 1)

    def test_observer_program_cannot_be_an_interpreter_command_with_script_operands(self):
        mutable = self.workspace/'observer-link'
        mutable.symlink_to(self.root/'node-observer-alternate')
        alias = self.root/'external-observer.py'; alias.symlink_to(mutable)
        for command in ([sys.executable, str(alias)], ['/bin/sh', '-c', str(alias)],
                        [str(self.root/'node-observer-alternate'), str(alias)]):
            with self.subTest(command=command[0]), self.assertRaisesRegex(ValueError, 'without command operands'):
                Files({**self.config, 'pbs_destinations': {'alternate': dict(
                    self.config['pbs_destinations']['alternate'], observer=command)}})
        self.assertFalse(self.calls('qsub'))

    def test_hosted_new_command_preserves_default_fqdn_transport(self):
        node = self.config['pbs_destinations']['alternate']
        self.compute_fqdn = node['compute_host']+'.example.invalid'
        config = {**self.config, 'pbs_destinations': {'alternate': dict(
            compute_host=self.compute_fqdn, observer=node['observer'])}}
        files = Files(config)
        self.assertEqual(files.pbs['destinations']['alternate']['ssh_hops'], [self.compute_fqdn])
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
            files.run('original', 'work.py', 64*1024**2, 1, destination='alternate')
        self.assertEqual(routes, [self.compute_fqdn])
        self.assertTrue(any(':host='+self.compute_fqdn in value
                            for value in self.calls('qsub')[-1]))
        self.assertEqual(files.pbs_cluster().destinations['alternate']['compute_host'], self.compute_fqdn)
        self.assertEqual(self.wait()['status'], 'completed')
        self.assertTrue((self.workspace/'once.txt').exists())
        self.assertEqual(len(self.calls('qsub')), 1)

    def test_site_failure_retains_native_cause_and_independent_occupancy(self):
        path = self.root/'pbs-bin/qstat'
        path.write_text('#!/bin/sh\nprintf "%s\\n" "qstat: Unknown queue synthetic_missing_queue" >&2\nexit 150\n')
        observed = self.files.site('alternate')
        self.assertEqual(observed['status'], 'observation_unavailable')
        self.assertEqual(observed['control_operation'], 'site')
        self.assertEqual(observed['control_error']['exit_code'], 150)
        self.assertIn('Unknown queue', observed['control_error']['message'])
        self.assertTrue(observed['physical_occupancy']['observation']['coverage']['processes'])
        self.assertFalse(self.calls('qsub'))

    def test_native_stop_refusal_keeps_reason_and_original_job(self):
        self.run_job()
        path = self.root/'pbs-bin/qdel'
        path.write_text('#!/bin/sh\nprintf "%s\\n" "qdel: Unauthorized Request" >&2\nexit 159\n')
        result = self.files.job('original', stop=True)
        self.assertEqual(result['status'], 'observation_unavailable')
        self.assertEqual(result['control_operation'], 'stop')
        self.assertEqual(result['control_error']['exit_code'], 159)
        self.assertIn('Unauthorized Request', result['control_error']['message'])
        self.assertEqual(self.files.job('original')['status'], 'waiting')
        self.assertFalse((self.directory('original')/'stop.json').exists())
        self.assertEqual(len(self.calls('qsub')), 1)

    def test_unavailable_scheduler_does_not_authorize_adjustment(self):
        self.run_job()
        path = self.root/'pbs-bin/qstat'
        path.write_text('#!/bin/sh\nprintf "%s\\n" "qstat: cannot connect to server" >&2\nexit 150\n')
        result = self.files.job('original', destination='alternate')
        self.assertEqual(result['status'], 'observation_unavailable')
        self.assertIn('cannot connect', result['control_error']['message'])
        self.assertFalse(self.calls('qalter'))
        self.assertEqual(len(self.calls('qsub')), 1)

    def test_compute_probe_uses_the_common_control_transport(self):
        files = Files({**self.config,
                       'pbs': {**self.config['pbs'], 'ssh_hops': ['control.example.invalid']}})
        original = pbs.Cluster.run
        controls = []
        def at_control_site(cluster, args, **options):
            controls.append(args)
            local = pbs.Cluster(**self.config['pbs'])
            return original(local, args, **options)
        with patch.object(pbs.Cluster, 'run', at_control_site):
            result = files.site('alternate')
        self.assertTrue(result['physical_occupancy']['observation']['coverage']['cpu'])
        # The selected program remains on the common transport; its private
        # control declaration can precede it without becoming a second route.
        self.assertIn(str(self.root/'node-observer-alternate'),
                      [args[-2] for args in controls if len(args) >= 2])

    def test_server_defaults_remain_visible_with_explicit_or_default_queue(self):
        original = pbs.Cluster.run
        def inherited(cluster, args, **options):
            result = original(cluster, args, **options)
            if '-Bf' in args:
                data = json.loads(result.stdout)
                next(iter(data['Server'].values()))['default_chunk'] = {'main_pool': 'True'}
                result.stdout = json.dumps(data)
            elif '-Qf' in args:
                data = json.loads(result.stdout)
                next(iter(data['Queue'].values())).pop('default_chunk')
                result.stdout = json.dumps(data)
            return result
        for queue in ('example', None):
            with self.subTest(queue=queue), patch.object(pbs.Cluster, 'run', inherited):
                files = Files({**self.config, 'pbs': {**self.config['pbs'], 'queue': queue}})
                result = files.site('default')
                self.assertEqual(result['server_attributes']['default_chunk'], {'main_pool': 'True'})
                self.assertNotIn('default_chunk', result['queue_attributes'])

    def test_server_qualified_queue_targets_the_same_server_for_every_observation(self):
        for queue in ('example@server.example.invalid', '@server.example.invalid'):
            with self.subTest(queue=queue):
                before = len(self.calls('qstat'))
                files = Files({**self.config, 'pbs': {**self.config['pbs'], 'queue': queue}})
                result = files.site('default')
                self.assertEqual(result['queue'], 'example@server.example.invalid')
                calls = self.calls('qstat')[before:]
                self.assertTrue(any('-Bf' in c and c[-1] == 'server.example.invalid' for c in calls))
                self.assertTrue(any('-Qf' in c and c[-1] == 'example@server.example.invalid' for c in calls))
                self.assertIn(['pbsnodes', '-s', 'server.example.invalid', '-av', '-F', 'json'], self.calls('pbsnodes'))

    def test_default_queue_is_observed_without_changing_profile(self):
        config = {**self.config, 'pbs': {**self.config['pbs'], 'queue': None}}
        self.assertEqual(Files(config).site('default')['queue'], 'example')
        self.assertIsNone(config['pbs']['queue'])

    def test_repeated_waiting_observations_do_not_stop_or_resubmit(self):
        self.run_job()
        original = (self.directory('original')/'request.json').read_bytes()
        for _ in range(3):
            self.assertEqual(Files(self.config).job('original')['status'], 'waiting')
            self.files.site('default')
        self.assertEqual(len(self.calls('qsub')), 1)
        self.assertFalse(self.calls('qdel'))
        self.assertEqual((self.directory('original')/'request.json').read_bytes(), original)

    def test_adjustment_does_not_manufacture_unavailable_inputs(self):
        self.files.write('missing.py', "from pathlib import Path\nPath('unavailable-state.bin').read_bytes()\n")
        request = dict(script='missing.py', memory_bytes=64*1024**2, threads=1)
        self.files.run('original', **request)
        self.files.job('original', destination='alternate')
        result = self.wait()
        self.assertEqual(result['status'], 'failed', result)
        self.assertIn('FileNotFoundError', result['output_tail'])
        self.assertFalse((self.workspace/'unavailable-state.bin').exists())
        self.assertFalse((self.workspace/'once.txt').exists())

    def test_remote_owner_adjusts_original_and_keeps_scientific_files(self):
        grants = self.root/'owner.json'; grants.write_text(json.dumps(self.config))
        receive = self.root/'received'; receive.mkdir()
        control = {'workspace': str(receive), 'remote': {
            'workspace': str(self.workspace), 'read_paths': [],
            'command': [sys.executable, '-B', str(Path(__file__).with_name('research_files.py')), str(grants)]}}
        call = lambda operation, **arguments: remote_call(control, operation, arguments)
        self.assertEqual(call('site')['destinations'], ['default', 'alternate'])
        self.assertIn('queue_attributes', call('site', destination='default'))
        request = dict(script='work.py', memory_bytes=64*1024**2, threads=1, destination='default')
        self.assertEqual(call('run', name='original', **request)['status'], 'waiting')
        call('job', name='original', destination='alternate')
        deadline = time.monotonic()+15
        while time.monotonic() < deadline:
            state = call('job', name='original')
            if state['status'] in ('completed', 'failed'): break
            time.sleep(.04)
        self.assertEqual(state['status'], 'completed', state)
        self.assertEqual((self.workspace/'once.txt').read_text(), 'original physical input')
        self.assertEqual(list(receive.iterdir()), [])
        self.assertEqual(len(self.calls('qsub')), 1)
        self.assertEqual(len(self.calls('qalter')), 1)
        # A subsequent controller must still receive the original result when
        # PBS observation fails; command completion does not prove allocation release.
        (self.root/'pbs-bin/qstat').write_text(
            '#!/bin/sh\nprintf "%s\\n" "qstat: cannot connect to server" >&2\nexit 150\n')
        outage = call('job', name='original')
        self.assertEqual(outage['status'], 'observation_unavailable')
        self.assertEqual(outage['command_exit']['exit_code'], 0)
        self.assertIn('cannot connect', outage['control_error']['message'])
        self.assertNotIn('exit_code', outage)
        self.assertEqual(call('read', path='once.txt')['text'], 'original physical input')
        call('write', path='report.md', text='Original result retained; scheduler observation unavailable.')
        received = call('finish', report='report.md', files=['once.txt'])
        self.assertEqual(Path(received['files']['once.txt']['file']).read_text(), 'original physical input')
        self.assertEqual(len(self.calls('qsub')), 1)
        self.assertEqual(len(self.calls('qalter')), 1)
        self.assertFalse(self.calls('qdel'))


if __name__ == '__main__':
    unittest.main()
