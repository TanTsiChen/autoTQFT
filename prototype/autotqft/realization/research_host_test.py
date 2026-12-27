"""Ordinary-file receiving and recovery through the actual lattice consumer.

Scripted role choices test transport, not scientific acceptance. The public
mathematical-reader fixture is substituted; no positive proof is invented.
"""

import errno
import io
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import tracemalloc
import unittest
from contextlib import chdir
from unittest.mock import patch
from types import SimpleNamespace

from autotqft.dshworker import Worker
from autotqft.execution.grants import AdmissionExpired
from autotqft.lattice import materials
from autotqft.realization import lattice_task, research_host, research_loop, study_handoff
from autotqft.realization.lattice_program_test import candidate_ref


REPO = Path(__file__).resolve().parents[3]


class ResearchRecordTest(unittest.TestCase):
    def test_comparison_materials_keep_only_selected_target_and_indexed_originals(self):
        category = b'{"target":"input-selection fixture"}'
        original = materials.Material(Path('/fixture/original.json'), b'{"original":"unchanged"}')
        index = json.dumps({'resources': [{'resource': 'retained-presentation.json'}]}).encode()
        context = {
            'category.json': ('category', category),
            'selected-interpretation.json': ('physical_interpretation', b'{"branch":"given-braiding"}'),
            'qualified.json': ('topological_qualification', b'{"scope":"selected fixture"}'),
            'construction-context.json': ('reference', index),
            'retained-presentation.json': ('reference', original),
            'history-interpretation.json': ('reference', b'{"branch":"old"}'),
            'policy.json': ('research_policy', b'{}'),
            'catalogue.json': ('research_catalogue', b'{}'),
            'owner-notes.md': ('reference', b'Unselected research history'),
        }
        selected = lattice_task.comparison_materials(context)
        self.assertEqual(set(selected), {'category.json', 'selected-interpretation.json',
            'qualified.json', 'construction-context.json', 'retained-presentation.json'})
        self.assertIs(selected['retained-presentation.json'], original)
        self.assertIs(selected['category.json'], category)
        del context['retained-presentation.json']
        with self.assertRaisesRegex(ValueError, 'retained-presentation.json'):
            lattice_task.comparison_materials(context)

    def test_default_host_working_data_is_workspace_scoped_with_explicit_reuse(self):
        from autotqft.execution.files import FileGrants

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            runtime = dict(read_paths=[], runtime_paths=[], python=sys.executable,
                           pool=str(root/'pool'), working_root=str(root/'data'), environment={})
            host = research_host.Host(runtime, launch=lambda *a, **k: self.fail('No inference'))
            configs = []
            with patch.object(host, 'file_access', return_value='Controlled owner unavailability'):
                for name, role in [('first', 'numerical'), ('first', 'comparison'), ('second', 'numerical')]:
                    episode = root/name; episode.mkdir(exist_ok=True)
                    host._files_role(episode, role, [], 'Grant construction control.')
                    configs.append(json.loads((episode/(role+'-0001-grants.json')).read_bytes()))
            grants = list(map(FileGrants, configs))
            self.assertEqual(len({g.working_data for g in grants}), 3)
            comparison = grants[1].working_data/'job'/'target-aware.txt'
            comparison.parent.mkdir(parents=True); comparison.write_text('Synthetic comparison only.')
            own = grants[0].working_data/'job'/'state.txt'
            own.parent.mkdir(parents=True); own.write_text('Own numerical state.')
            self.assertEqual(grants[0].command_reads([str(own)])[0], [own])
            for ungranted in (comparison, root/'data', grants[2].working_data):
                with self.subTest(path=ungranted), self.assertRaises(PermissionError):
                    grants[0].command_reads([str(ungranted)])
            explicit = FileGrants(configs[0] | {'read_paths': [str(grants[1].working_data)]})
            self.assertEqual(explicit.command_reads([str(comparison)])[0], [comparison])

    def test_cold_receipt_validates_each_file_without_retaining_all_payloads(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            report = root/'report.txt'
            report.write_text('Transport fixture; no scientific claim.')
            files = {}
            for i in range(16):
                path = root/f'data-{i}.csv'
                path.write_bytes(b'0,1\n'*(2**18))
                files[path.name] = research_host.selected_file(path)
            runtime = {'python':sys.executable, 'read_paths':[], 'runtime_paths':[],
                       'pool':str(root/'unused-pool'), 'environment':{}}
            host = research_host.Host(runtime, launch=lambda *a, **k: self.fail('Cold receipt must not launch.'))
            peaks = []
            for count in (1, 16):
                episode = root/str(count)
                episode.mkdir()
                receipt = {'status':'delivered', 'report':research_host.selected_file(report),
                           'files':dict(list(files.items())[:count])}
                research_host.store(episode/'numerical-report.json', receipt)
                tracemalloc.start()
                try:
                    self.assertEqual(host._files_role(episode, 'numerical', [], ''), receipt)
                    peaks.append(tracemalloc.get_traced_memory()[1])
                finally:
                    tracemalloc.stop()
            # A generous residency check, not an exact memory/time requirement.
            self.assertLess(peaks[1], 3*peaks[0])
            retained, selected = research_host.read_file_report(episode/'numerical-report.json')
            self.assertEqual(retained, receipt)
            self.assertEqual(len(selected['files/data-15.csv'].raw), 2**20)
            (root/'data-15.csv').write_text('Changed original attachment.')
            with self.assertRaises(ValueError):
                host._files_role(episode, 'numerical', [], '')

    def test_storage_failure_preserves_original_delivery_without_relaunch(self):
        from autotqft.realization import research_invocation

        for role in ('numerical', 'comparison'):
            for boundary in ('receipt', 'continuation'):
                with self.subTest(role=role, boundary=boundary), tempfile.TemporaryDirectory() as directory:
                    root = Path(directory).resolve()
                    runtime = {'read_paths': [], 'runtime_paths': [], 'python': sys.executable,
                               'pool': str(root/'unused-pool'), 'environment': {}}
                    launches = []
                    def launch(program, task, run, **options):
                        launches.append(run.name)
                        report = root/role/'report.md'
                        report.write_text('Transport control; no scientific conclusion.\n')
                        ref = research_host.selected_file(report)
                        research_host.store(run/'delivered.json', {'file': ref['file'],
                            'sha256': ref['sha256'], 'bytes': ref['byte_count'], 'files': {}})
                        return 0
                    host = research_host.Host(runtime, launch=launch)
                    checkpoint = root/'continuation.json'
                    prior = {'status': 'research_pending', 'review_at': 0, 'reason': 'Original work'}
                    checkpoint.write_text(json.dumps(prior))
                    failed_name = role+'-report.json' if boundary == 'receipt' else 'continuation.json.tmp'
                    original_open = Path.open
                    class FullDisk:
                        def __init__(self, stream): self.stream = stream
                        def __enter__(self): return self
                        def __exit__(self, *args): self.stream.close()
                        def write(self, text):
                            self.stream.write(text[:18]); self.stream.flush()
                            raise OSError(errno.ENOSPC, 'Injected local write failure')
                    def failing_open(path, *args, **kwargs):
                        stream = original_open(path, *args, **kwargs)
                        mode = args[0] if args else kwargs.get('mode', 'r')
                        return FullDisk(stream) if path.name == failed_name and mode in ('x', 'w') else stream
                    step = lambda: host._files_role(root, role, [], 'Transport only')
                    with patch.object(Path, 'open', failing_open), self.assertRaises(OSError) as caught:
                        research_invocation.supervise(step, checkpoint, follow=False)
                    self.assertEqual(caught.exception.errno, errno.ENOSPC)
                    if boundary == 'receipt':
                        self.assertFalse((root/(role+'-report.json')).exists())
                    else:
                        self.assertEqual(json.loads(checkpoint.read_bytes()), prior)
                    original = root/'hosts'/(role+'-0001')/'delivered.json'
                    evidence = original.read_bytes()
                    result = research_invocation.supervise(step, checkpoint, follow=False)
                    self.assertEqual(result['status'], 'delivered')
                    self.assertEqual(launches, [role+'-0001'])
                    self.assertEqual(original.read_bytes(), evidence)
                    self.assertFalse(list(root.glob('.*-report.json-*')))
                    # Atomic publication is not permission to accept changed science.
                    Path(result['report']['file']).write_text('Changed original')
                    with self.assertRaises(ValueError): step()

    def test_record_creation_does_not_replace_an_existing_commitment(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'record.json'
            research_host.store(path, {'original': True})
            raw = path.read_bytes()
            with self.assertRaises(FileExistsError): research_host.store(path, {'replacement': True})
            self.assertEqual(path.read_bytes(), raw)
            self.assertEqual(list(path.parent.iterdir()), [path])

    def test_receiving_commit_survives_cleanup_failure_without_relaunch(self):
        from autotqft.realization import research_invocation

        for role in ('numerical', 'comparison'):
            with self.subTest(role=role), tempfile.TemporaryDirectory() as directory:
                root = Path(directory).resolve()
                runtime = {'read_paths': [], 'runtime_paths': [], 'python': sys.executable,
                           'pool': str(root/'unused-pool'), 'environment': {}}
                launches = []
                def launch(program, task, run, **options):
                    launches.append(run.name)
                    report = root/role/'report.md'
                    report.write_text('Transport control; no scientific conclusion.\n')
                    ref = research_host.selected_file(report)
                    research_host.store(run/'delivered.json', {'file': ref['file'],
                        'sha256': ref['sha256'], 'bytes': ref['byte_count'], 'files': {}})
                    return 0
                host = research_host.Host(runtime, launch=launch)
                remove = shutil.rmtree
                def cleanup(path, *args, **kwargs):
                    if Path(path).name.startswith('.'+role+'-report.json-'):
                        raise OSError(errno.EIO, 'Injected post-publication cleanup failure')
                    return remove(path, *args, **kwargs)
                step = lambda: host._files_role(root, role, [], 'Transport only')
                warning = io.StringIO()
                with patch.object(shutil, 'rmtree', cleanup), patch.object(sys, 'stderr', warning):
                    result = research_invocation.supervise(step, root/'continuation.json', follow=False)
                self.assertEqual(result['status'], 'delivered')
                raw = (root/(role+'-report.json')).read_bytes()
                self.assertEqual(step(), result)
                self.assertEqual((root/(role+'-report.json')).read_bytes(), raw)
                self.assertEqual(launches, [role+'-0001'])
                self.assertFalse((root/'unused-pool').exists())
                self.assertIn('staging cleanup failed', warning.getvalue())
                self.assertNotIn(str(root), warning.getvalue())

    def test_cleanup_and_diagnostic_failures_cannot_change_publication_outcome(self):
        class UnavailableDiagnostic:
            def write(self, text): raise OSError(errno.ENOSPC, 'Diagnostic sink unavailable')

        for boundary in ('write', 'existing', 'committed'):
            for diagnostic_available in (True, False):
                with self.subTest(boundary=boundary, diagnostic_available=diagnostic_available), tempfile.TemporaryDirectory() as directory:
                    path = Path(directory)/'record.json'
                    if boundary == 'existing': research_host.store(path, {'original': True})
                    failure = OSError(errno.ENOSPC, 'Injected write failure') if boundary == 'write' else None
                    sink = io.StringIO() if diagnostic_available else UnavailableDiagnostic()
                    with patch.object(shutil, 'rmtree', side_effect=OSError(errno.EIO, 'Cleanup failed')), \
                         patch.object(os, 'fsync', side_effect=failure), patch.object(sys, 'stderr', sink):
                        if boundary == 'committed':
                            research_host.store(path, {'committed': True})
                        else:
                            with self.assertRaises(OSError) as caught:
                                research_host.store(path, {'committed': True})
                            self.assertEqual(caught.exception.errno, errno.ENOSPC if boundary == 'write' else errno.EEXIST)
                    if boundary == 'write':
                        self.assertFalse(path.exists())
                    else:
                        self.assertEqual(json.loads(path.read_bytes()),
                                         {'original': True} if boundary == 'existing' else {'committed': True})


class WorkerStartupRecoveryTest(unittest.TestCase):
    def fixture(self, program):
        from autotqft.realization.lattice_program_test import LatticeProgramTest
        from autotqft.realization.proposal_check_program_test import CheckRoleTest
        fixture = LatticeProgramTest() if program == 'lattice-proposal' else CheckRoleTest()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        self.addCleanup(fixture.worker.close)
        original = fixture.root/'run'
        fixture.worker.dispatch(program+'.write', {'name': 'notes.md', 'text': 'Retained unfinished work.'})
        fixture.worker.checkpoint()
        return fixture, original

    def restored(self, fixture, original, program, name='restored'):
        run = fixture.root/name
        options = ({'lattice_task': fixture.task, 'lattice_context': original} if program == 'lattice-proposal'
                   else {'check_task': fixture.root/'task', 'check_context': original})
        worker = Worker(run, program, **options)
        self.addCleanup(worker.close)
        worker.checkpoint()
        (run/'worker/operations').mkdir()
        research_host.store(run/'worker/owner.json', {'state': 'closed', 'pid': os.getpid(), 'created_at': 0})
        research_host.store(run/'launch.json', {'program': program, 'resume_run': str(original)})
        return run, worker

    def test_closed_unchanged_restore_chain_selects_original_without_writing(self):
        for program in ('lattice-proposal', 'proposal-check'):
            with self.subTest(program=program):
                fixture, original = self.fixture(program)
                first, _ = self.restored(fixture, original, program)
                second, _ = self.restored(fixture, first, program, 'restored-again')
                before = {str(p): p.read_bytes() for p in fixture.root.rglob('*') if p.is_file()}
                self.assertEqual(research_host.worker_resume_context(second, fixture.root/'next'), original.resolve())
                self.assertEqual(before, {str(p): p.read_bytes() for p in fixture.root.rglob('*') if p.is_file()})

    def test_later_or_ambiguous_work_is_never_skipped(self):
        for program in ('lattice-proposal', 'proposal-check'):
            for kind in ('native-started', 'operation', 'active', 'owner-alive', 'owner-failed', 'ledger-changed',
                         'missing-owner', 'missing-operations', 'no-resume', 'manifest', 'delivered'):
                with self.subTest(program=program, kind=kind):
                    fixture, original = self.fixture(program)
                    run, worker = self.restored(fixture, original, program)
                    if kind == 'native-started': research_host.store(run/'session/resume.json', {'original': True})
                    elif kind == 'operation': research_host.store(run/'worker/operations/first.json', {'method': program+'.read'})
                    elif kind == 'active': research_host.store(run/'worker/active.json', {'method': program+'.calculate'})
                    elif kind in ('owner-alive', 'owner-failed'):
                        import psutil
                        owner = json.loads((run/'worker/owner.json').read_bytes())
                        owner['created_at'] = psutil.Process().create_time() if kind == 'owner-alive' else 0
                        owner['state'] = 'closed' if kind == 'owner-alive' else 'failed'
                        (run/'worker/owner.json').write_text(json.dumps(owner))
                    elif kind == 'ledger-changed':
                        worker.dispatch(program+'.write', {'name': 'new.md', 'text': 'Later work.'}); worker.checkpoint()
                    elif kind == 'missing-owner': (run/'worker/owner.json').unlink()
                    elif kind == 'missing-operations': (run/'worker/operations').rmdir()
                    elif kind == 'no-resume': (run/'launch.json').write_text(json.dumps({'program': program}))
                    elif kind == 'manifest': research_host.store(run/'autotqft-dsh-run.json', {'invalid': 'native reader must diagnose'})
                    elif program == 'lattice-proposal':
                        worker.dispatch(program+'.decide', {'action': 'stop', 'stop_kind': 'complete_episode',
                            'reason': 'A committed delivery must not be discarded.', 'sources': ['inputs/brief.md']})
                        worker.checkpoint()
                    else:
                        worker.dispatch(program+'.write', {'name': 'report.json', 'text': fixture.report_draft()})
                        worker.dispatch(program+'.report', {'report': 'report.json', 'checker': 'inputs/method.txt', 'evidence': ['inputs/claim.json']})
                        worker.checkpoint()
                    if kind == 'ledger-changed' and program == 'lattice-proposal':
                        # Lattice drafts live outside the committed ledger.
                        with self.assertRaises(ValueError):
                            research_host.worker_resume_context(run, fixture.root/'next')
                    else:
                        self.assertEqual(research_host.worker_resume_context(run, fixture.root/'next'), run.resolve())

    def test_altered_material_and_overlapping_output_are_refused(self):
        for program in ('lattice-proposal', 'proposal-check'):
            fixture, original = self.fixture(program)
            run, _ = self.restored(fixture, original, program)
            with self.assertRaises(ValueError): research_host.worker_resume_context(run, original/'nested')
            with self.assertRaises(ValueError):
                research_host.worker_resume_context(run, fixture.root/'next', extra_outputs=[run/'new-home'])
            role = 'lattice' if program == 'lattice-proposal' else 'checks'
            (run/role/'unregistered.txt').write_text('Unaccounted material must not be discarded.')
            with self.assertRaises(ValueError): research_host.worker_resume_context(run, fixture.root/'next')

    def test_missing_selected_material_remains_an_error(self):
        fixture, original = self.fixture('proposal-check')
        run, _ = self.restored(fixture, original, 'proposal-check')
        index = run/'checks/inputs'/materials.INDEX
        value = json.loads(index.read_bytes()); del value['claim.json']
        index.write_text(json.dumps(value))
        with self.assertRaises(ValueError): research_host.worker_resume_context(run, fixture.root/'next')

    def test_missing_lattice_draft_and_cyclic_startup_are_refused(self):
        fixture, original = self.fixture('lattice-proposal')
        run, _ = self.restored(fixture, original, 'lattice-proposal')
        (run/'lattice/drafts/notes.md').unlink()
        with self.assertRaises(ValueError): research_host.worker_resume_context(run, fixture.root/'next')
        fixture, original = self.fixture('proposal-check')
        run, _ = self.restored(fixture, original, 'proposal-check')
        (original/'worker/operations').mkdir()
        research_host.store(original/'worker/owner.json', {'state': 'closed', 'pid': os.getpid(), 'created_at': 0})
        research_host.store(original/'launch.json', {'program': 'proposal-check', 'resume_run': str(run)})
        with self.assertRaises(ValueError): research_host.worker_resume_context(run, fixture.root/'next')


class EarlyResultReviewTest(unittest.TestCase):
    """Real original commands and file-owner reads, with scripted research decisions."""

    @staticmethod
    def process_alive(pid):
        import psutil
        try:
            return psutil.Process(pid).status() != psutil.STATUS_ZOMBIE
        except psutil.NoSuchProcess:
            return False

    def setUp(self):
        from autotqft.execution import local
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.workspace = self.root/'numerical'
        self.workspace.mkdir()
        self.pool = local.configure(self.root/'pool', memory_bytes=128*1024**2, threads=1)
        self.runtime = {'read_paths': [], 'runtime_paths': [], 'python': sys.executable,
                        'pool': str(self.pool), 'environment': {}}
        self.launches = []
        self.host = research_host.Host(self.runtime, launch=self.launch)
        self.state = self.root/'continuation.json'
        self.deadline = time.time()+120
        self.selected_jobs = ['original']

    def launch(self, program, grants, run, **options):
        self.launches.append((run, options))
        if len(self.launches) == 1:
            research_host.store(run/'pending.json', {'review_at': self.deadline,
                'review_jobs': self.selected_jobs, 'reason': 'The selected result permits a useful decision.'})
        else:
            self.assertEqual(options['resume'], self.launches[0][0])
            self.assertIn('finished before the saved review time', options['prompt'])
            self.assertLess(time.time(), self.deadline)
            report = self.workspace/'report.txt'
            report.write_text('Original command received. Transport control, no scientific claim.')
            reference = research_host.selected_file(report)
            research_host.store(run/'delivered.json', dict(file=reference['file'],
                sha256=reference['sha256'], bytes=reference['byte_count']))
        return 0

    def step(self):
        return self.host._files_role(self.root, 'numerical', [], 'Receive a selected original result.')

    def command(self, *, failing=False):
        from autotqft.execution import local
        code = ("from pathlib import Path\nimport time\n"
                "while not Path('release').exists(): time.sleep(.01)\n"
                "with Path('executions').open('a') as output: output.write('once')\n"
                + ('raise RuntimeError("failure control")' if failing else ''))
        job = local.submit(self.pool, 'original', [sys.executable, '-c', code],
                           cwd=self.workspace, memory_bytes=64*1024**2, threads=1)
        self.addCleanup(lambda: local.stop(job, force=True)
                        if local.inspect(job)['status'] not in local.TERMINAL else None)
        return job

    def complete(self, job):
        from autotqft.execution import local
        (self.workspace/'release').touch()
        limit = time.monotonic()+5
        while local.inspect(job)['status'] not in local.TERMINAL and time.monotonic() < limit:
            time.sleep(.02)
        self.assertIn(local.inspect(job)['status'], local.TERMINAL)

    def test_selected_completion_after_pause_is_received_without_another_solve(self):
        from autotqft.realization import research_invocation as invocation
        job = self.command()
        first = invocation.supervise(self.step, self.state, follow=False)
        self.assertEqual(first['review_jobs'], ['original'])
        raw = (self.launches[0][0]/'pending.json').read_bytes()
        waiting = invocation.supervise(self.step, self.state, follow=False)
        self.assertFalse(waiting['inference_attempted'])
        self.assertEqual(waiting['review_at'], self.deadline)
        self.assertLess(waiting['observe_at'], self.deadline)
        self.assertEqual(len(self.launches), 1)
        self.complete(job)
        # A cold caller retains the same committed native context and grants.
        self.host = research_host.Host(self.runtime, launch=self.launch)
        received = invocation.supervise(self.step, self.state, follow=False)
        self.assertEqual(received['status'], 'delivered')
        self.assertEqual(len(self.launches), 2)
        self.assertEqual((self.workspace/'executions').read_text(), 'once')
        self.assertEqual((self.launches[0][0]/'pending.json').read_bytes(), raw)
        self.assertEqual(len(list((self.pool/'jobs').iterdir())), 1)

    def test_failure_already_finished_before_pause_is_not_missed(self):
        from autotqft.realization import research_invocation as invocation
        job = self.command(failing=True)
        self.complete(job)
        received = invocation.supervise(self.step, self.state)
        self.assertEqual(received['status'], 'delivered')
        self.assertEqual(len(self.launches), 2)
        self.assertIn('failed', self.launches[-1][1]['prompt'])

    def mixed_originals(self, filename, *, empty_command=False, bad_first=True):
        from autotqft.realization import research_invocation as invocation
        job = self.command()
        self.selected_jobs = ['unreadable', 'original'] if bad_first else ['original', 'unreadable']
        invocation.supervise(self.step, self.state, follow=False)
        original_pause = self.launches[0][0]/'pending.json'
        saved = original_pause.read_bytes()
        self.complete(job)
        bad = self.pool/'jobs'/'unreadable'; bad.mkdir()
        for name in ('request.json', 'state.json'):
            (bad/name).write_bytes((job/name).read_bytes())
        content = (json.dumps(dict(json.loads((bad/filename).read_bytes()), command=[]))
                   if empty_command else '{')
        (bad/filename).write_text(content)
        active = self.pool/'active.json'
        saved_active = active.read_bytes()
        self.addCleanup(active.write_bytes, saved_active)
        active.write_text(json.dumps(['unreadable']))
        # Actual file-owner CLI and receiving; no mocked batch response.
        received = invocation.supervise(self.step, self.state, follow=False)
        self.assertEqual(received['status'], 'delivered')
        self.assertEqual(len(self.launches), 2)
        self.assertEqual(original_pause.read_bytes(), saved)
        self.assertEqual((self.workspace/'executions').read_text(), 'once')
        self.assertEqual((bad/filename).read_text(), content)
        self.assertEqual({p.name for p in (self.pool/'jobs').iterdir()}, {'original', 'unreadable'})

    def test_completed_original_is_received_alongside_an_unreadable_request(self):
        self.mixed_originals('request.json')

    def test_completed_original_is_received_alongside_an_unreadable_state(self):
        self.mixed_originals('state.json')

    def test_completed_original_is_received_after_an_empty_command(self):
        self.mixed_originals('request.json', empty_command=True)

    def test_completed_original_is_received_before_an_empty_command(self):
        self.mixed_originals('request.json', empty_command=True, bad_first=False)

    def test_unavailable_or_partial_observations_do_not_invoke_or_lose_original(self):
        from autotqft.realization import research_invocation as invocation
        job = self.command()
        invocation.supervise(self.step, self.state, follow=False)
        for value in (OSError('Lost connection'), subprocess.TimeoutExpired('read-only pull', .1),
                      {'status': 'partial', 'jobs': [{'name': 'original', 'status': 'observation_unavailable'}]},
                      {'jobs': [{'name': 'unselected', 'status': 'completed'},
                                {'name': 'original', 'status': 'running'}]}):
            with self.subTest(value=value):
                options = {'side_effect': value} if isinstance(value, Exception) else {'return_value': value}
                with patch.object(self.host, 'review_jobs', **options):
                    pending = invocation.supervise(self.step, self.state, follow=False)
                self.assertFalse(pending['inference_attempted'])
                self.assertEqual(pending['review_at'], self.deadline)
                self.assertEqual(len(self.launches), 1)
        self.complete(job)
        self.assertEqual(invocation.supervise(self.step, self.state, follow=False)['status'], 'delivered')

    def test_validated_payload_completion_warrants_review_without_scheduler_release(self):
        from autotqft.realization import research_invocation as invocation
        job = self.command()
        invocation.supervise(self.step, self.state, follow=False)
        self.complete(job)
        observation = {'jobs': [{'name': 'original', 'status': 'observation_unavailable',
                                'command_exit': {'started_at': 1, 'finished_at': 2, 'exit_code': 0}}]}
        with patch.object(self.host, 'review_jobs', return_value=observation):
            self.assertEqual(invocation.supervise(self.step, self.state, follow=False)['status'], 'delivered')
        self.assertIn('not scientific acceptance or proof of allocation release', self.launches[-1][1]['prompt'])

    def test_disconnected_selected_pulls_recover_through_the_real_file_owner(self):
        from autotqft.realization import research_invocation as invocation
        job = self.command()
        owner = self.root/'owner.json'
        owner.write_text(json.dumps({**self.runtime, 'workspace': str(self.workspace)}))
        transport = self.root/'intermittent.py'
        calls = self.root/'pulls.jsonl'
        adapter = research_host.REPO/'integrations/dsh/research_files.py'
        transport.write_text('import json,pathlib,subprocess,sys\n'
            f'calls=pathlib.Path({str(calls)!r})\n'
            'raw=sys.stdin.read();request=json.loads(raw)\n'
            "if request['operation']=='job':\n"
            " count=len(calls.read_text().splitlines()) if calls.exists() else 0\n"
            " with calls.open('a') as stream: stream.write(raw+'\\n')\n"
            " if count<2: sys.stderr.write('Connection unavailable');sys.exit(255)\n"
            f'run=subprocess.run([sys.executable,{str(adapter)!r},{str(owner)!r}],input=raw,text=True,capture_output=True)\n'
            'sys.stdout.write(run.stdout);sys.stderr.write(run.stderr);sys.exit(run.returncode)\n')
        self.runtime = {**self.runtime, 'remote': {'workspace': str(self.workspace), 'read_paths': [],
            'command': [sys.executable, str(transport)]}}
        self.host = research_host.Host(self.runtime, launch=self.launch)
        invocation.supervise(self.step, self.state, follow=False)
        self.complete(job)
        for _ in range(2):
            waiting = invocation.supervise(self.step, self.state, follow=False)
            self.assertEqual(waiting['status'], 'research_pending')
            self.assertFalse(waiting['inference_attempted'])
            self.assertIn('Connection unavailable', waiting['observation_error']['error_message'])
            self.assertEqual(waiting['review_at'], self.deadline)
            self.assertEqual(len(self.launches), 1)
        self.assertEqual(invocation.supervise(self.step, self.state, follow=False)['status'], 'delivered')
        requests = [json.loads(line) for line in calls.read_text().splitlines()]
        self.assertEqual(requests, [{'operation': 'job', 'arguments': {'names': ['original'], 'details': False}}]*3)
        self.assertEqual((self.workspace/'executions').read_text(), 'once')
        self.assertEqual(len(self.launches), 2)

    def test_selected_observation_needs_no_scientific_imports(self):
        job = self.command()
        self.complete(job)
        source = self.root/'observer-source'
        prototype = source/'prototype'
        adapter = source/'integrations/dsh'
        prototype.mkdir(parents=True)
        adapter.mkdir(parents=True)
        (prototype/'autotqft').symlink_to(research_host.REPO/'prototype/autotqft', target_is_directory=True)
        (adapter/'research_files.py').symlink_to(research_host.REPO/'integrations/dsh/research_files.py')
        installed = self.root/'import-boundary.txt'
        (prototype/'sitecustomize.py').write_text(
            'import pathlib,sys\n'
            'class ObservationImports:\n'
            '    def find_spec(self, fullname, path=None, target=None):\n'
            '        if any(fullname == name or fullname.startswith(name+".")\n'
            '               for name in ("sympy","autotqft.lattice","autotqft.realization")):\n'
            '            raise ImportError("Scientific modules unavailable to observation: "+fullname)\n'
            'sys.meta_path.insert(0, ObservationImports())\n'
            f'pathlib.Path({str(installed)!r}).write_text("installed")\n')
        config = self.root/'owner.json'
        config.write_text(json.dumps({**self.runtime, 'workspace': str(self.workspace)}))
        with patch.object(research_host, 'REPO', source):
            result = self.host.review_jobs(config, ['original'], 5)
        self.assertEqual(installed.read_text(), 'installed')
        row, = result['jobs']
        self.assertEqual((row['name'], row['status']), ('original', 'completed'))
        self.assertEqual((self.workspace/'executions').read_text(), 'once')

    def test_stalled_observation_is_bounded_without_stopping_original_command(self):
        from autotqft.execution import local
        job = self.command()
        transport = self.root/'stalled.py'
        marker = self.root/'observer-child.pid'
        transport.write_text('import pathlib,subprocess,sys,time\n'
            'time.sleep(1)\n'
            "child=subprocess.Popen([sys.executable,'-c','import time;time.sleep(30)'])\n"
            f'pathlib.Path({str(marker)!r}).write_text(str(child.pid))\n'
            'time.sleep(30)\n')
        config = self.root/'remote.json'
        config.write_text(json.dumps({**self.runtime, 'workspace': str(self.workspace),
            'remote': {'command': [sys.executable, str(transport)]}}))
        started = time.monotonic()
        with self.assertRaises(subprocess.TimeoutExpired):
            # Startup is inside the production deadline. Leave headroom for a
            # cold interpreter and delayed transport before testing cleanup.
            self.host.review_jobs(config, ['original'], 5)
        self.assertLess(time.monotonic()-started, 8)
        self.assertTrue(marker.exists())
        child = int(marker.read_text())
        until = time.monotonic()+2
        while self.process_alive(child) and time.monotonic() < until:
            time.sleep(.01)
        self.assertFalse(self.process_alive(child))
        self.assertEqual(local.inspect(job)['status'], 'running')
        self.complete(job)

    def test_interruption_before_observer_handle_return_closes_its_lifetime(self):
        created = []
        popen = subprocess.Popen
        grants = self.root/'owner.json'
        grants.write_text(json.dumps({**self.runtime, 'workspace': str(self.workspace)}))
        def interrupted(*args, **kwargs):
            created.append(popen(*args, **kwargs))
            raise KeyboardInterrupt
        try:
            with patch.object(research_host.subprocess, 'Popen', side_effect=interrupted), \
                    self.assertRaises(KeyboardInterrupt):
                self.host.review_jobs(grants, ['original'], 1)
            process, = created
            # Keep its stdin open: only the observation lifetime closure can
            # finish this child while it waits for the never-published request.
            process.wait(timeout=3)
            self.assertEqual(process.returncode, -signal.SIGKILL)
        finally:
            for process in created:
                if process.poll() is None:
                    os.killpg(process.pid, signal.SIGKILL)
                process.communicate(timeout=3)

    def test_caller_loss_cleans_observation_groups_without_stopping_original(self):
        from autotqft.execution import local
        job = self.command()
        transport = self.root/'stalled.py'
        marker = self.root/'observer.json'
        transport.write_text('import json,os,pathlib,subprocess,sys,time\n'
            "child=subprocess.Popen([sys.executable,'-c','import time;time.sleep(30)'])\n"
            f'pathlib.Path({str(marker)!r}).write_text(json.dumps(dict(observer=os.getppid(),'
            'transport=os.getpid(),group=os.getpgrp(),child=child.pid)))\n'
            'time.sleep(30)\n')
        config = self.root/'remote.json'
        config.write_text(json.dumps({**self.runtime, 'workspace': str(self.workspace),
            'remote': {'command': [sys.executable, str(transport)]}}))
        for signum, threaded in ((signal.SIGTERM, False), (signal.SIGTERM, True),
                                 (signal.SIGINT, False), (signal.SIGKILL, False)):
            with self.subTest(signum=signum, threaded=threaded):
                marker.unlink(missing_ok=True)
                code = ('import threading\nfrom autotqft.realization.research_host import Host\n'
                        f'def observe(): Host({self.runtime!r}).review_jobs({str(config)!r},["original"],30)\n')
                code += ('worker=threading.Thread(target=observe);worker.start();worker.join()\n'
                         if threaded else 'observe()\n')
                caller = subprocess.Popen([sys.executable, '-B', '-c', code],
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True)
                owned = None
                try:
                    # Establish the process tree before terminating the caller;
                    # its query deadline must not race this lifetime control.
                    limit = time.monotonic()+10
                    while not marker.exists() and caller.poll() is None and time.monotonic()<limit:
                        time.sleep(.01)
                    self.assertTrue(marker.exists())
                    owned = json.loads(marker.read_text())
                    self.assertNotIn(owned['group'], (os.getpgrp(), caller.pid))
                    caller.send_signal(signum)
                    caller.communicate(timeout=3)
                    self.assertEqual(caller.returncode, -signum)
                    limit = time.monotonic()+1.25
                    while any(self.process_alive(owned[n]) for n in ('observer','transport','child')) and time.monotonic()<limit:
                        time.sleep(.01)
                    self.assertFalse(any(self.process_alive(owned[n]) for n in ('observer','transport','child')))
                    self.assertEqual(local.inspect(job)['status'], 'running')
                finally:
                    if owned is not None:
                        try: os.killpg(owned['group'], signal.SIGKILL)
                        except ProcessLookupError: pass
                    if caller.poll() is None: caller.kill()
                    caller.communicate(timeout=3)
        self.complete(job)

    def test_pull_timeout_does_not_postpone_the_original_scientific_review(self):
        from autotqft.realization import research_invocation as invocation
        self.deadline = 100
        clock = [90.]
        with patch.object(research_host.time, 'time', side_effect=lambda: clock[0]), \
             patch.object(self.host, 'file_access', return_value=None):
            invocation.supervise(self.step, self.state, follow=False)
            prior = self.launches[0][0]
            original = (prior/'pending.json').read_bytes()
            clock[0] = 98.
            def timeout(grants, names, seconds):
                self.assertEqual((names, seconds), (['original'], 2.))
                clock[0] = 100.
                raise subprocess.TimeoutExpired('selected read', seconds)
            def due_review(program, grants, run, **options):
                self.assertEqual(options['resume'], prior)
                self.assertIn('original scientific review is now due', options['prompt'])
                self.assertIn('TimeoutExpired', options['prompt'])
                self.assertNotIn('finished before the saved review time', options['prompt'])
                research_host.store(run/'pending.json', {'review_at': 150,
                    'reason': 'Due review received the diagnostic; original work remains pending.'})
                return 0
            self.host.launch = due_review
            with patch.object(self.host, 'review_jobs', side_effect=timeout):
                result = invocation.supervise(self.step, self.state, follow=False)
            self.assertEqual(result['review_at'], 150)
            self.assertEqual((prior/'pending.json').read_bytes(), original)


class ResearchHostTest(unittest.TestCase):
    def test_local_conditions_reach_the_ordinary_numerical_input(self):
        from autotqft.lattice import interpret
        from autotqft.lattice.physical_conditions import resolve_charges
        from autotqft.lattice.physical_conditions_test import square, pair_conditions, selected_states

        source = square(); source['terms'] = []
        conditions = pair_conditions()
        for name, value in [('local-model.json', source), ('local-conditions.json', conditions)]:
            self.author.dispatch('lattice-proposal.write', {'name': name, 'text': json.dumps(value)})
        result = self.author.dispatch('lattice-proposal.propose', {
            'model': 'local-model.json', 'source': 'source.md', 'physical_conditions': 'local-conditions.json',
            'assembly_notes': ['Only the mechanical condition transfer is under test.']})
        self.assertEqual(result['status'], 'definition_valid_proposal')
        self.author.checkpoint()
        candidate = study_handoff.reopen_proposal(self.author.run_root, 'r0002', self.category)
        self.assertEqual(candidate['proposal']['physical_conditions'], conditions)
        episode = self.host.prepare(self.root/'local-episode', candidate, None, self.category)
        transported = json.loads((episode/'input/physical_conditions.json').read_bytes())
        model = interpret(json.loads((episode/'input/model.json').read_bytes()))
        self.assertEqual(selected_states(model, resolve_charges(model, transported)),
                         [(0, 1, 1, 0), (1, 0, 0, 1)])
        self.assertNotIn('TARGET_CONTEXT', (episode/'input/physical_conditions.json').read_text())

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.category = self.root / 'category'
        self.category.mkdir()
        self.target = {'fixture': 'TARGET_CONTEXT: transport only', 'retained_members': {},
                       'retained_result_reference': {'sha256': '1'*64, 'byte_count': 1},
                       'retained_result': {'body': {'artifacts': {
                           'complete_presentation': {'sha256': '2'*64, 'byte_count': 1}}}}}
        exporter = patch.object(study_handoff, 'export_category_input', return_value=self.target)
        exporter.start(); self.addCleanup(exporter.stop)
        brief = self.root / 'brief.md'
        brief.write_text('Research a physical family. TARGET_CONTEXT stays outside numerics.\n')
        self.old_interpretation = {'profile': 'fixture-old-profile', 'status': 'unsupported',
            'derived_data': None, 'reason': 'No scientific prediction in this transport fixture.',
            'retained_result_reference': self.target['retained_result_reference'],
            'complete_presentation_reference': self.target['retained_result']['body']['artifacts']['complete_presentation']}
        with patch.object(lattice_task, 'read_category_input', return_value=(self.target, {})):
            lattice_task.prepare_lattice_task(self.root/'task', category_root=self.category, brief=brief,
                interpretation=lattice_task.json_text(self.old_interpretation).encode())
        self.author = Worker(self.root/'author', 'lattice-proposal', self.root/'task')
        self.propose_fermion_model(self.author)
        self.candidate = study_handoff.reopen_proposal(self.author.run_root, 'r0001', self.category)
        self.check = self.root / 'check.json'
        self.check.write_text(lattice_task.json_text({
            'subject': {k: self.candidate['record'][k] for k in ('model_binding', 'source_binding')},
            'checker': {'name': 'transport control', 'source_binding': lattice_task.binding(b'fixture')},
            'checks': [{'id': 'source', 'area': 'source_fidelity', 'status': 'unsupported',
                        'claim': 'Transport only.', 'scope': 'No scientific check claim.', 'findings': {}}],
            'phase_assessment': 'not_assessed'}))
        self.calls = []
        self.stop = True
        self.fail_role = None
        self.followup_question = 'Resolve a distinct finite-size uncertainty.'
        self.numerical_assessment = 'Read record.json. Original scripted evidence; no phase claim.\n'
        self.runtime = {'read_paths': [], 'python': '/operator/python', 'runtime_paths': [],
                        'pool': str(self.root/'pool'), 'environment': {}}
        self.host = research_host.Host(self.runtime, launch=self.launch)

    @staticmethod
    def propose_fermion_model(author):
        for name, text in [('model.json', (REPO/'harness/contracts/examples/lattice-v2/square-fermion.json').read_text()),
                           ('source.md', 'The explicitly ordered interacting fermion Hamiltonian.\n'),
                           ('conditions.json', '{"charges":[{"sum":{"F":"n"},"value":2}]}')]:
            author.dispatch('lattice-proposal.write', {'name': name, 'text': text})
        author.dispatch('lattice-proposal.propose', {'model': 'model.json', 'source': 'source.md',
            'physical_conditions': 'conditions.json', 'assembly_notes': ['Physical filling is explicit.']})
        author.checkpoint()

    def launch(self, program, task, run, **options):
        role = 'lattice' if program == 'lattice-proposal' else run.name.split('-')[0]
        self.calls.append(role)
        if self.fail_role == role:
            run.mkdir(parents=True)
            return 17
        if program == 'research-files':
            grants = json.loads(task.read_bytes())
            workspace = Path(grants['workspace'])
            exposed = [Path(p) for p in grants['read_paths']]
            if role == 'numerical':
                self.assertFalse(any('candidate' in p.parts or p == self.category for p in exposed))
                self.assertFalse(any(b'TARGET_CONTEXT' in p.read_bytes() for p in exposed if p.is_file()))
                conditions = json.loads(next(p for p in exposed if p.name == 'physical_conditions.json').read_bytes())
                self.assertEqual(conditions['charges'][0]['value'], 2)
            else:
                self.assertTrue(any(b'TARGET_CONTEXT' in p.read_bytes() for p in exposed if p.is_file()))
            (workspace/'record.json').write_text('{"scope":"scripted transport only; not a numerical observation"}')
            (workspace/'assessment.md').write_text(self.numerical_assessment if role == 'numerical' else
                'Read record.json. Original scripted comparison; no phase claim.\n')
            # A binary state remains with the numerical owner, never in feedback.
            if role == 'numerical':
                (workspace/'state.npz').write_bytes(b'not a real state; transport sentinel')
            report = research_host.selected_file(workspace/'assessment.md')
            research_host.store(run/'delivered.json', {'file': report['file'],
                'sha256': report['sha256'], 'bytes': report['byte_count'],
                'files': {'record.json': research_host.selected_file(workspace/'record.json')}})
        else:
            worker = Worker(run, 'lattice-proposal', task)
            index = json.loads(worker.lattice_session.resources['inputs/numerical-feedback.json'])
            self.assertNotIn('state.npz', index['observations'])
            sources = worker.dispatch('lattice-proposal.describe', {})['decision_guidance']['required_sources']
            self.assertEqual(len(sources), 2)
            worker.dispatch('lattice-proposal.decide', {
                'action': 'stop' if self.stop else 'study',
                'candidate': candidate_ref(worker, 'previous'), 'sources': sources,
                'reason': 'Both original reports inform this explicitly scoped research choice.',
                **({'stop_kind': 'complete_episode'} if self.stop else {
                    'numerical_research': {'question': self.followup_question,
                        'resources': {}, 'target_answers': 'not_supplied'}})})
            worker.checkpoint()
        return 0

    def prepare(self, name='episode', **extra):
        root = self.root/name
        self.host.prepare(root, self.candidate, None, self.category, checks=[self.check], **extra)
        return root

    def test_time_expiry_blocks_new_roles_but_receives_committed_deliveries(self):
        allocation = dict(started_at=0, deadline=20, previous_deadlines=[])
        self.host.time_allocation = allocation
        with patch('autotqft.realization.research_host.time.time', return_value=10):
            episode = self.prepare()
            self.assertEqual(self.host.episode(episode)['status'], 'feedback_ready')
        calls = list(self.calls)
        # Cold re-entry inherits the original absolute allocation, even when
        # the operator supplies no new selection.
        cold = research_host.Host(self.runtime, launch=lambda *a, **k: self.fail('No new invocation'))
        with patch('autotqft.realization.research_host.time.time', return_value=20):
            self.assertEqual(cold.episode(episode)['status'], 'feedback_ready')
            self.assertEqual(cold.time_allocation, allocation)
            delivery, disposition = cold.receive('lattice-proposal', self.root/'task',
                self.root/'unstarted', lambda run: None)
            self.assertIsNone(delivery)
            self.assertEqual(disposition['status'], 'research_allocation_expired')
            with self.assertRaises(AdmissionExpired) as expired:
                cold.prepare(self.root/'new-episode', self.candidate, None, self.category)
            self.assertEqual(expired.exception.deadline, 20)
        self.assertFalse((self.root/'new-episode').exists())
        self.assertEqual(self.calls, calls)

    def test_expiry_receives_existing_numerical_work_then_requires_explicit_renewal(self):
        allocation = dict(started_at=0, deadline=20, previous_deadlines=[])
        self.host.time_allocation = allocation
        def pause(program, task, run, **options):
            run.mkdir(parents=True)
            research_host.store(run/'pending.json', {'reason': 'Original command is still running',
                                                      'review_at': 1000})
            return 0
        with patch('autotqft.realization.research_host.time.time', return_value=10):
            episode = self.prepare()
            self.host.launch = pause
            pending = self.host.episode(episode, follow=False)
            self.assertEqual(pending['review_at'], 1000)
        old_grants = (episode/'numerical-0001-grants.json').read_bytes()
        def receive_original(program, task, run, **options):
            self.assertEqual(options['resume'], episode/'hosts/numerical-0001')
            self.assertIn('After expiry do not expand research', options['prompt'])
            self.assertEqual(json.loads(task.read_bytes())['time_allocation'], allocation)
            return self.launch(program, task, run, **options)
        self.host.launch = receive_original
        with patch('autotqft.realization.research_host.time.time', return_value=20):
            stopped = self.host.episode(episode)
            self.assertEqual(stopped['status'], 'research_allocation_expired')
            self.assertEqual(stopped['stage'], 'comparison')
            self.assertTrue((episode/'numerical-report.json').exists())
            self.assertFalse((episode/'comparison-report.json').exists())
            for value in (dict(started_at=1, deadline=40, previous_deadlines=[20]),
                          dict(started_at=0, deadline=40, previous_deadlines=[])):
                invalid = research_host.Host(self.runtime, launch=self.launch, time_allocation=value)
                with self.assertRaisesRegex(ValueError, 'original time allocation'):
                    invalid.episode(episode)
            renewed = dict(started_at=0, deadline=40, previous_deadlines=[20])
            next_host = research_host.Host(self.runtime, launch=self.launch, time_allocation=renewed)
            self.assertEqual(next_host.episode(episode)['status'], 'feedback_ready')
        self.assertEqual(self.calls, ['numerical', 'comparison', 'lattice'])
        self.assertEqual((episode/'numerical-0001-grants.json').read_bytes(), old_grants)
        self.assertEqual(json.loads((episode/'time-allocation.json').read_bytes()), renewed)

    def test_cli_research_continuation_inherits_time_and_retains_question_and_history(self):
        self.stop = False
        first = self.prepare('first'); self.host.episode(first)
        config = self.root/'runtime.json'; config.write_text(json.dumps(self.runtime))
        policy = self.root/'allocation.json'
        allocation = dict(started_at=0, deadline=1, previous_deadlines=[])
        policy.write_text(json.dumps(allocation))
        common = ['--category-root', str(self.category), '--runtime', str(config), '--max-studies', '1']
        def run(start, original, name, *options):
            args = ['research-host', start, str(original), *common, '--output', str(self.root/name), *options]
            with patch('sys.argv', args), patch('builtins.print'), \
                 patch.object(research_host.Host, 'launch_native', side_effect=self.launch):
                code = research_host.main()
            return code, json.loads((self.root/name/'research/result.json').read_bytes())
        code, expired = run('--continue-episode', first, 'expired', '--time-allocation', str(policy))
        self.assertEqual(code, 1)
        self.assertEqual(expired['status'], 'research_allocation_expired')
        code, inherited = run('--continue-research', self.root/'expired', 'inherited')
        self.assertEqual(code, 1)
        self.assertEqual(inherited['time_allocation'], allocation)
        self.assertEqual(inherited['numerical_research'], expired['numerical_research'])
        self.assertEqual(inherited['candidate'], expired['candidate'])
        self.assertEqual(self.calls, ['numerical', 'comparison', 'lattice'])
        renewed = dict(started_at=0, deadline=time.time()+60, previous_deadlines=[1])
        policy.write_text(json.dumps(renewed))
        self.stop = True
        code, received = run('--continue-research', self.root/'inherited', 'renewed',
                             '--time-allocation', str(policy))
        self.assertEqual(code, 0)
        self.assertEqual(received['time_allocation'], renewed)
        self.assertEqual(self.calls, ['numerical', 'comparison', 'lattice'] * 2)
        episode = self.root/'renewed/research/study-0001'
        self.assertEqual(json.loads((episode/'episode.json').read_bytes())['history'], [str(first)])
        self.assertEqual(json.loads((episode/'input/question.json').read_bytes()), expired['numerical_research'])

    def test_cli_preparation_expiry_preserves_the_recovery_boundary(self):
        for boundary in ('before_episode', 'after_episode', 'invalid_context'):
            with self.subTest(boundary=boundary):
                self.stop = False
                first = self.prepare(boundary+'-first')
                self.assertEqual(self.host.episode(first)['status'], 'feedback_ready')
                original = {p: p.read_bytes() for p in
                            (first/'episode.json', first/'numerical-report.json', self.check)}
                calls = list(self.calls)
                config, policy = self.root/(boundary+'-runtime.json'), self.root/(boundary+'-allocation.json')
                config.write_text(json.dumps(self.runtime))
                allocation = dict(started_at=0, deadline=20, previous_deadlines=[])
                policy.write_text(json.dumps(allocation))
                clock, preparing, entered = [10], [False], []
                prepare, inherit = research_host.Host.prepare, research_host.inherited_context

                def observed_prepare(*args, **kwargs):
                    entered.append(clock[0])
                    preparing[0] = True
                    try:
                        result = prepare(*args, **kwargs)
                    finally:
                        preparing[0] = False
                    if boundary == 'after_episode':
                        clock[0] = 20
                    return result

                def validate(context, *, current=None):
                    if preparing[0] and boundary == 'invalid_context':
                        clock[0] = 20
                        current = {'category.json': ('category', b'{"different":"target"}')}
                    result = inherit(context, current=current)
                    if preparing[0] and boundary == 'before_episode':
                        clock[0] = 20
                    return result

                def cli(start, previous, name, *, selected=True):
                    output = self.root/(boundary+'-'+name)
                    args = ['research-host', start, str(previous), '--category-root', str(self.category),
                            '--runtime', str(config), '--output', str(output), '--max-studies', '1', '--once']
                    if selected:
                        args += ['--time-allocation', str(policy)]
                    with patch('sys.argv', args), patch('builtins.print'), \
                         patch.object(research_host.Host, 'launch_native', side_effect=self.launch):
                        code = research_host.main()
                    return output, code, json.loads((output/'research/result.json').read_bytes())

                with patch.object(research_host.time, 'time', side_effect=lambda: clock[0]):
                    with patch.object(research_host.Host, 'prepare', observed_prepare), \
                         patch.object(research_host, 'inherited_context', validate):
                        output, code, result = cli('--continue-episode', first, 'expired')
                    self.assertEqual(entered, [10])
                    self.assertEqual(code, 1)
                    self.assertEqual(self.calls, calls)
                    episode = output/'research/study-0001'
                    if boundary == 'invalid_context':
                        self.assertEqual(result['status'], 'stage_incomplete')
                        self.assertEqual(result['error_type'], 'ValueError')
                        self.assertIn('cannot change the candidate category', result['error_message'])
                        self.assertFalse(episode.exists())
                        with self.assertRaisesRegex(ValueError, 'allocation-deferred decision'):
                            research_host.continue_research(output)
                        self.assertEqual({p: p.read_bytes() for p in original}, original)
                        continue
                    self.assertEqual(result['status'], 'research_allocation_expired')
                    self.assertNotIn('stage', result)
                    self.assertEqual(result['numerical_research']['question'], self.followup_question)
                    if boundary == 'before_episode':
                        self.assertFalse(episode.exists())
                        self.assertNotIn('episode', result['pending_episode'])
                        continued = research_host.continue_research(output)
                        self.assertEqual(continued['history'], [str(first)])
                        self.assertEqual(continued['question'], result['numerical_research'])
                        self.assertEqual(continued['candidate'], result['candidate'])
                        previous, code, waiting = cli('--continue-research', output, 'waiting', selected=False)
                        self.assertEqual((code, waiting['status']), (1, 'research_allocation_expired'))
                        self.assertEqual(waiting['time_allocation'], allocation)
                        self.assertEqual(self.calls, calls)
                        policy.write_text(json.dumps(dict(started_at=0, deadline=40, previous_deadlines=[])))
                        with self.assertRaisesRegex(ValueError, 'explicitly extend'):
                            cli('--continue-research', previous, 'invalid-renewal')
                        start = '--continue-research'
                    else:
                        self.assertTrue(episode.exists())
                        self.assertEqual(result['pending_episode']['episode'], str(episode))
                        with self.assertRaisesRegex(ValueError, 'original pending episode'):
                            research_host.continue_research(output)
                        original[episode/'episode.json'] = (episode/'episode.json').read_bytes()
                        start, previous = '--continue-episode', episode
                    renewed = dict(started_at=0, deadline=40, previous_deadlines=[20])
                    policy.write_text(json.dumps(renewed))
                    self.stop = True
                    resumed, code, delivered = cli(start, previous, 'renewed')
                    self.assertEqual((code, delivered['status']), (0, 'stopped_by_proposer'))
                    self.assertEqual(delivered['time_allocation'], renewed)
                    self.assertEqual(self.calls[len(calls):], ['numerical', 'comparison', 'lattice'])
                    if boundary == 'before_episode':
                        episode = resumed/'research/study-0001'
                    else:
                        self.assertFalse((resumed/'research/study-0001').exists())
                    self.assertEqual(json.loads((episode/'episode.json').read_bytes())['history'], [str(first)])
                    self.assertEqual(json.loads((episode/'input/question.json').read_bytes()),
                                     result['numerical_research'])
                    self.assertEqual({p: p.read_bytes() for p in original}, original)

    def test_expired_pending_episode_requires_original_cli_recovery(self):
        for wait in ('research_pause', 'provider_retry'):
            with self.subTest(wait=wait):
                self.stop = False
                first = self.prepare(wait+'-first')
                self.assertEqual(self.host.episode(first)['status'], 'feedback_ready')
                config = self.root/(wait+'-runtime.json')
                config.write_text(json.dumps(self.runtime))
                policy = self.root/(wait+'-allocation.json')
                policy.write_text(json.dumps(dict(started_at=0, deadline=20, previous_deadlines=[])))
                clock = [10]
                def sleep(seconds): clock[0] += seconds
                def pending(program, task, run, **options):
                    self.assertEqual(program, 'research-files')
                    run.mkdir(parents=True)
                    if wait == 'research_pause':
                        research_host.store(run/'pending.json', dict(
                            reason='The original calculation remains running.', review_at=1000))
                        clock[0] = 20
                        return 0
                    research_host.store(run/'turn.json', dict(kind='error', code='SERVER',
                        retryable=True, retry_after_ms=990000))
                    return 1
                def cli(start, original, name, launcher, studies=1):
                    output = self.root/(wait+'-'+name)
                    args = ['research-host', start, str(original), '--category-root', str(self.category),
                            '--runtime', str(config), '--output', str(output), '--max-studies', str(studies),
                            '--time-allocation', str(policy)]
                    with patch('sys.argv', args), patch('builtins.print'), \
                         patch.object(research_host.Host, 'launch_native', side_effect=launcher), \
                         patch.object(research_host.time, 'time', side_effect=lambda: clock[0]), \
                         patch.object(research_host.time, 'sleep', side_effect=sleep):
                        code = research_host.main()
                    return code, json.loads((output/'research/result.json').read_bytes())
                code, expired = cli('--continue-episode', first, 'expired', pending)
                self.assertEqual((code, expired['status']), (1, 'research_allocation_expired'))
                caller = self.root/(wait+'-expired')
                episode = caller/'research/study-0001'
                self.assertEqual(expired['pending_episode'].get('episode'), str(episode))
                self.assertEqual(expired['pending_episode'].get('stage'), 'numerical')
                self.assertEqual(expired['studies'][0]['episode'], str(episode))
                original = episode/'hosts/numerical-0001'
                selection = (episode/'episode.json').read_bytes()
                grants = (episode/'numerical-0001-grants.json').read_bytes()
                policy.write_text(json.dumps(dict(started_at=0, deadline=2000, previous_deadlines=[20])))
                with self.assertRaisesRegex(ValueError, 'original pending episode'):
                    cli('--continue-research', caller, 'wrong-continuation',
                        lambda *a, **k: self.fail('Unfinished research must not launch a fresh episode.'))
                self.assertFalse(list((self.root/(wait+'-wrong-continuation')).rglob('study-*')))
                self.stop = True
                resumed = []
                def deliver(program, task, run, **options):
                    if program == 'research-files' and run.name.startswith('numerical-'):
                        resumed.append(run)
                        self.assertEqual(options['resume'], original)
                        self.assertEqual(json.loads(task.read_bytes())['workspace'], str(episode/'numerical'))
                    return self.launch(program, task, run, **options)
                code, received = cli('--continue-episode', episode, 'received', deliver, studies=0)
                self.assertEqual((code, received['status']), (0, 'stopped_by_proposer'))
                self.assertEqual(resumed, [episode/'hosts/numerical-0002'])
                self.assertEqual((episode/'episode.json').read_bytes(), selection)
                self.assertEqual((episode/'numerical-0001-grants.json').read_bytes(), grants)
                self.assertTrue((episode/'numerical-report.json').exists())
                request = json.loads((self.root/(wait+'-received')/'request.json').read_bytes())
                self.assertEqual(request['history'], [str(first), str(episode)])

    def test_expiry_preserves_due_worker_retry_and_receives_original_delivery(self):
        for expired_at, retry_after_ms in ((20, 0), (25, 0), (20, 10000)):
            for follow in (False, True):
                with self.subTest(expired_at=expired_at, retry_after_ms=retry_after_ms, follow=follow):
                    root = self.root/f'worker-{expired_at}-{retry_after_ms}-{follow}'
                    task = self.root/'task'
                    clock, workers, launches = [19], [], []
                    def fail(program, selected, run, **options):
                        context = options.get('resume')
                        self.assertEqual(context, launches[-1] if launches else None)
                        worker = Worker(run, program, lattice_task=selected, lattice_context=context)
                        self.addCleanup(worker.close)
                        worker.dispatch('lattice-proposal.write', {
                            'name': f'note-{len(launches)}.md', 'text': 'Retained research; no phase claim.'})
                        worker.checkpoint()
                        workers.append(worker); launches.append(run)
                        research_host.store(run/'turn.json', dict(kind='error', code='SERVER',
                            retryable=True, retry_after_ms=retry_after_ms))
                        return 1
                    allocation = dict(started_at=0, deadline=20, previous_deadlines=[])
                    host = research_host.Host(launch=fail, time_allocation=allocation)
                    host.review_seconds = 1
                    def receive(follow=False):
                        return host.receive('lattice-proposal', task, root,
                            lambda run: study_handoff.read_lattice_decision(run, checkpoint=True, task=task),
                            follow=follow)
                    with patch.object(research_host.time, 'time', side_effect=lambda: clock[0]):
                        _, first = receive()
                        original = (launches[0]/'worker/ledger.json').read_bytes()
                        clock[0] = expired_at
                        _, expired = receive(follow)
                        self.assertEqual(expired['status'], 'research_allocation_expired')
                        self.assertEqual(expired.get('pending'), first)
                        self.assertEqual(len(launches), 1)
                        self.assertEqual(receive(follow)[1], expired)
                        host.time_allocation = dict(started_at=0, deadline=100, previous_deadlines=[20])
                        clock[0] += 1
                        if clock[0] < first['review_at']:
                            _, waiting = receive()
                            self.assertEqual(waiting, first)
                            self.assertEqual(len(launches), 1)
                            clock[0] = first['review_at']
                        _, renewed = receive()
                        self.assertEqual(renewed['inference_retry'], dict(failures=2, first_failed_at=19,
                            backoff_seconds=first['inference_retry']['backoff_seconds']*2))
                        self.assertEqual(len(launches), 2)
                        self.assertEqual((launches[0]/'worker/ledger.json').read_bytes(), original)
                        # Accepted work can publish a decision after the last
                        # return. Expiry must still allow the owning reader.
                        workers[-1].dispatch('lattice-proposal.decide', dict(action='stop',
                            stop_kind='complete_episode', sources=['inputs/brief.md'],
                            reason='This transport control is complete; no scientific claim.'))
                        workers[-1].checkpoint()
                        clock[0] = 100
                        delivery, result = receive(follow)
                        self.assertIsNotNone(delivery)
                        self.assertEqual(result['status'], 'delivered')
                        self.assertNotIn('inference_retry', result)
                        self.assertEqual(len(launches), 2)

    def test_expiry_at_completed_stage_boundary_does_not_carry_old_retries(self):
        clock, launched = [19], []
        allocation = dict(started_at=0, deadline=20, previous_deadlines=[])
        def launch(program, task, run, **options):
            launched.append(run.name)
            if run.name == 'numerical-0002':
                return self.launch(program, task, run, **options)
            run.mkdir(parents=True)
            research_host.store(run/'turn.json', dict(kind='error', code='SERVER', retryable=True))
            return 1
        host = research_host.Host({**self.runtime, 'review_interval_seconds': 1},
                                  launch=launch, time_allocation=allocation)
        with patch.object(research_host.time, 'time', side_effect=lambda: clock[0]):
            episode = host.prepare(self.root/'stage-boundary', self.candidate, None,
                                   self.category, checks=[self.check])
            first = host.episode(episode, follow=False)
            self.assertEqual(first['inference_retry']['failures'], 1)
            self.assertEqual(first['stage'], 'numerical')
            clock[0] = 20
            expired = host.episode(episode)
            self.assertEqual(expired['status'], 'research_allocation_expired')
            self.assertEqual(expired['stage'], 'comparison')
            self.assertNotIn('pending', expired)
            self.assertNotIn('inference_retry', expired)
            report = (episode/'numerical-report.json').read_bytes()
            host.time_allocation = dict(started_at=0, deadline=40, previous_deadlines=[20])
            clock[0] = 21
            renewed = host.episode(episode, follow=False)
            self.assertEqual(renewed['stage'], 'comparison')
            self.assertEqual(renewed['inference_retry'], dict(failures=1, first_failed_at=21,
                                                            backoff_seconds=1))
            self.assertEqual((episode/'numerical-report.json').read_bytes(), report)
        self.assertEqual(launched, ['numerical-0001', 'numerical-0002', 'comparison-0001'])

    def test_standalone_workers_receive_and_reenter_without_file_runtime(self):
        from autotqft.realization import proposal_check_program

        check_task = self.root/'check-task'
        proposal_check_program.prepare_check_task(check_task, brief='Check the supplied finite claim.',
            subjects={'claim': ('claim.txt', b'A transport fixture, not an established claim.')},
            references=[('method.txt', b'No mathematical computation in this control.')])
        for program in ('lattice-proposal', 'proposal-check'):
            with self.subTest(program=program):
                task = self.root/'task' if program == 'lattice-proposal' else check_task
                root = self.root/(program+'-receiving')
                calls = []
                def launch(selected, selected_task, run, **options):
                    self.assertEqual((selected, selected_task), (program, task))
                    calls.append(run)
                    worker = (Worker(run, program, lattice_task=task) if program == 'lattice-proposal'
                              else Worker(run, program, check_task=task))
                    self.addCleanup(worker.close)
                    if program == 'lattice-proposal':
                        worker.dispatch('lattice-proposal.decide', {'action': 'stop',
                            'stop_kind': 'complete_episode', 'sources': ['inputs/brief.md'],
                            'reason': 'Complete this transport control without a scientific claim.'})
                    else:
                        report = {'checks': [{'id': 'finite', 'role': 'subject_claim',
                            'area': 'mechanism', 'status': 'unresolved', 'claim': 'Supplied finite claim',
                            'scope': 'Transport only', 'findings': 'No mathematical check performed.'}],
                            'phase_assessment': 'not_assessed'}
                        worker.dispatch('proposal-check.write', {'name': 'report.json', 'text': json.dumps(report)})
                        worker.dispatch('proposal-check.report', {'report': 'report.json',
                            'checker': 'inputs/method.txt', 'evidence': ['inputs/claim.txt']})
                    worker.checkpoint()
                    return 0
                read = (lambda run: study_handoff.read_lattice_decision(run, checkpoint=True, task=task)
                        if program == 'lattice-proposal' else research_loop._check_delivery(run, task))
                host = research_host.Host(launch=launch)
                with patch.object(host, 'file_access', side_effect=AssertionError('No file-owner access')):
                    delivered, result = host.receive(program, task, root, read)
                self.assertEqual(result['status'], 'delivered')
                self.assertIsNotNone(delivered)
                original = (calls[0]/'worker/ledger.json').read_bytes()
                cold = research_host.Host(launch=lambda *a, **k: self.fail('Do not repeat completed research'))
                self.assertEqual(cold.receive(program, task, root, read)[0], delivered)
                self.assertEqual((calls[0]/'worker/ledger.json').read_bytes(), original)
                self.assertEqual(len(calls), 1)
                self.assertFalse(list(root.rglob('*grants.json')))
        self.assertFalse(Path(self.runtime['pool']).exists())

    def test_missing_episode_grants_refuse_before_preparation_or_reentry_writes(self):
        host = research_host.Host(launch=lambda *a, **k: self.fail('No implicit local research'))
        fresh = self.root/'unconfigured'
        with self.assertRaisesRegex(ValueError, 'explicit ordinary-file runtime grants'):
            host.prepare(fresh, self.candidate, None, self.category)
        self.assertFalse(fresh.exists())
        original = self.prepare('configured')
        before = {p: p.read_bytes() for p in original.rglob('*') if p.is_file()}
        with self.assertRaisesRegex(ValueError, 'explicit ordinary-file runtime grants'):
            host.episode(original)
        self.assertEqual({p: p.read_bytes() for p in original.rglob('*') if p.is_file()}, before)
        self.assertFalse((original/'hosts').exists())
        self.assertFalse((original/'continuation.json').exists())
        self.assertFalse(Path(self.runtime['pool']).exists())

    def test_native_task_messages_match_each_roles_start_and_resume_boundary(self):
        host = research_host.Host()
        with patch.object(research_host.subprocess, 'run', return_value=SimpleNamespace(returncode=0)) as process:
            host.launch_native('lattice-proposal', self.root/'task', self.root/'initial')
            initial = process.call_args.args[0]
            self.assertIn('prepared task', initial[-1])
            self.assertIn('decide', initial[-1])
            host.launch_native('lattice-proposal', self.root/'task', self.root/'resumed',
                               resume=self.root/'initial')
            resumed = process.call_args.args[0]
            self.assertEqual(resumed[-2:], ['--resume-run', str(self.root/'initial')])
            self.assertNotIn(initial[-1], resumed)
            host.launch_native('proposal-check', self.root/'task', self.root/'checker')
            checked = process.call_args.args[0]
            self.assertEqual(checked[-1], '--no-tmux-check')
            self.assertNotIn(initial[-1], checked)
            host.launch_native('research-files', self.root/'grants.json', self.root/'files-next',
                               resume=self.root/'files-prior', prompt='Inspect changed output.')
            self.assertEqual(process.call_args.args[0][-3:],
                             ['--resume-run', str(self.root/'files-prior'), 'Inspect changed output.'])

    def test_explicit_pbs_grant_keeps_the_existing_blind_file_handoff(self):
        runtime = {key: value for key, value in self.runtime.items() if key != 'pool'}
        runtime['pbs'] = dict(work_root=str(self.root/'commands'),
            compute_host='compute.example.invalid', login_hosts=['login.example.invalid'],
            walltime_seconds=3600)
        self.host = research_host.Host(runtime, launch=self.launch)
        root = self.prepare('shared-files')
        self.assertEqual(self.host.episode(root)['status'], 'feedback_ready')
        for role in ('numerical', 'comparison'):
            grants = json.loads((root/(role+'-0001-grants.json')).read_bytes())
            self.assertEqual(grants['pbs'], runtime['pbs'])
            self.assertNotIn('pool', grants)
        self.assertEqual(self.calls, ['numerical', 'comparison', 'lattice'])

    def test_remote_blind_delivery_reaches_separate_local_comparison_and_cli_reentry(
            self, controlled=False, remote_comparison=False):
        remote_workspace = self.root/'remote-workspace'; remote_workspace.mkdir()
        remote_inputs = self.root/'remote-inputs'; remote_inputs.mkdir()
        owner_path = self.root/'remote-owner.json'
        endpoint = ['/usr/bin/env', 'PYTHONPATH='+str(REPO/'prototype'),
                    'PYTHONDONTWRITEBYTECODE=1', sys.executable, '-B',
                    str(REPO/'integrations/dsh/research_files.py'), str(owner_path)]
        owner = {**self.runtime, 'python': sys.executable, 'workspace': str(remote_workspace),
                 'read_paths': [str(remote_inputs)]}
        owner_path.write_text(json.dumps(owner))
        remote = {'workspace': str(remote_workspace), 'read_paths': owner['read_paths'], 'command': endpoint}
        numerical = {**self.runtime, 'python': sys.executable, 'remote': remote,
                     'review_interval_seconds': 90}
        comparison = {**self.runtime, 'python': sys.executable, 'review_interval_seconds': 20}
        comparison_inputs = self.root/'comparison-inputs'
        comparison_workspace = self.root/'comparison-workspace'
        comparison_owner_path = self.root/'comparison-owner.json'
        if remote_comparison:
            comparison_inputs.mkdir(); comparison_workspace.mkdir()
            comparison_owner = {**comparison, 'workspace': str(comparison_workspace),
                'read_paths': [str(comparison_inputs), str(remote_workspace)]}
            comparison_owner_path.write_text(json.dumps(comparison_owner))
            comparison['remote'] = {'workspace': str(comparison_workspace),
                'read_paths': comparison_owner['read_paths'],
                'command': [*endpoint[:-1], str(comparison_owner_path)]}
        self.host = research_host.Host(numerical, comparison_runtime=comparison)
        root = self.prepare()
        if controlled:
            from autotqft.realization.research_investment import Program
            from autotqft.realization.research_investment_test import SCOPE
            control_program = Program.create(self.root/'control', owner='consumption owner', purpose='Remote receiving control.')
            request = control_program.request('numerical-episode', root, purpose='Blind remote receiving.')['request']
            work = control_program.accept([request], scope=SCOPE, reason='Select the finite transport control.')
        for path in (root/'input').iterdir():
            (remote_inputs/path.name).write_bytes(path.read_bytes())
        target = materials.select(root/'candidate',
            self.candidate['proposal']['category_resource']['resource']).path

        def call(grants, operation, **arguments):
            # Actual local adapter and subprocess remote owner; only inference
            # and the fixture's mathematical reader are substituted.
            result = subprocess.run([sys.executable, '-B', str(REPO/'integrations/dsh/research_files.py'),
                str(grants)], input=json.dumps({'operation': operation, 'arguments': arguments}),
                text=True, capture_output=True, check=False,
                env={**os.environ, 'PYTHONPATH': str(REPO/'prototype'), 'PYTHONDONTWRITEBYTECODE': '1'})
            return json.loads(result.stdout)

        if remote_comparison:
            selected = lattice_task.comparison_materials(lattice_task.inherited_context(
                self.candidate['context']))
            (self.root/'receiving').mkdir()
            comparison_config = self.root/'comparison-client.json'
            comparison_config.write_text(json.dumps({**comparison,
                'workspace': str(self.root/'receiving'), 'read_paths': [str(target)]}))
            # Local Host paths neither deploy an input nor expand remote grants.
            self.assertIn('entries', call(comparison_config, 'read', path='.')['result'])
            self.assertIn('error', call(comparison_config, 'read', path=str(target)))
            self.assertIn('error', call(comparison_config, 'read',
                path=str(comparison_inputs/'category.json')))
            # Explicit preparation copies original bytes under their logical names.
            for name, raw in selected.items():
                (comparison_inputs/name).write_bytes(materials.data(raw))
            for path in (root/'input').iterdir():
                (comparison_inputs/path.name).write_bytes(path.read_bytes())

        observed = []
        def launch(program, task, run, **options):
            if program != 'research-files':
                return self.launch(program, task, run, **options)
            role = run.name.split('-')[0]
            observed.append(role)
            grants = json.loads(task.read_bytes())
            target_read = call(task, 'read', path=str(
                comparison_inputs/'category.json' if remote_comparison else target))
            if role == 'numerical':
                self.assertEqual(grants['remote'], remote)
                if controlled:
                    self.assertEqual(grants['investment'], control_program.binding(work))
                    self.assertNotIn('investment', json.loads(owner_path.read_bytes()))
                    self.assertNotIn('TARGET_CONTEXT', json.dumps(grants))
                self.assertEqual(grants['review_interval_seconds'], 90)
                self.assertIn('error', target_read)
                self.assertIn('lattice-model@v2', call(task, 'read',
                    path=str(remote_inputs/'model.json'))['result']['text'])
            else:
                if remote_comparison:
                    self.assertEqual(grants['remote'], comparison['remote'])
                    for name, raw in selected.items():
                        self.assertEqual(call(task, 'read', path=str(comparison_inputs/name))['result']['text'],
                                         materials.data(raw).decode())
                    report = remote_workspace/'assessment.md'
                else:
                    self.assertNotIn('remote', grants)
                    report = root/'numerical/assessment.md'
                self.assertEqual(grants['review_interval_seconds'], 20)
                self.assertIn('TARGET_CONTEXT', target_read['result']['text'])
                self.assertIn('Transport only', call(task, 'read',
                    path=str(report))['result']['text'])
                # A distinct comparison workspace cannot rewrite the blind result.
                self.assertIn('error', call(task, 'write',
                    path=str(report), text='changed'))
                if observed.count('comparison') == 1:
                    run.mkdir()
                    return 17
            for name, text in [('assessment.md', 'Transport only; no scientific conclusion.\n'),
                               ('record.json', '{"scope":"transport only"}')]:
                self.assertIn('result', call(task, 'write', path=name, text=text))
            delivery = call(task, 'finish', report='assessment.md', files=['record.json'])['result']
            research_host.store(run/'delivered.json', delivery)
            return 0

        self.host.launch = launch
        result = (control_program.dispatch(request, self.host, follow=False) if controlled
                  else self.host.episode(root, follow=False))
        self.assertEqual((result['status'], result['stage']), ('stage_incomplete', 'comparison'))
        originals = {p: p.read_bytes() for p in [owner_path, root/'runtime.json',
            root/'comparison-runtime.json', root/'numerical-report.json',
            root/'numerical-0001-grants.json', root/'numerical/assessment.md',
            root/'hosts/numerical-0001/delivered.json']}
        args = ['research_host', '--continue-episode', str(root), '--category-root', str(self.category),
            '--runtime', str(root/'runtime.json'), '--comparison-runtime', str(root/'comparison-runtime.json'),
            '--output', str(self.root/'continued'), '--max-studies', '0', '--once']
        with patch('sys.argv', args), patch('builtins.print'), \
             patch.object(research_host.Host, 'launch_native', side_effect=launch):
            self.assertEqual(research_host.main(), 0)
        self.assertEqual(observed, ['numerical', 'comparison', 'comparison'])
        self.assertEqual(self.calls, ['lattice'])
        self.assertTrue(all(p.read_bytes() == raw for p, raw in originals.items()))
        self.assertNotIn('comparison', (remote_workspace/'assessment.md').read_text())
        with patch.object(self.host, 'file_access', side_effect=AssertionError('Already delivered')):
            self.assertEqual(self.host.episode(root, follow=False)['status'], 'feedback_ready')
        self.assertEqual(observed, ['numerical', 'comparison', 'comparison'])

    def test_controlled_remote_blind_delivery_keeps_original_authority_on_cold_reentry(self):
        self.test_remote_blind_delivery_reaches_separate_local_comparison_and_cli_reentry(controlled=True)

    def test_separate_remote_comparison_staging_receiving_and_cold_reentry(self):
        self.test_remote_blind_delivery_reaches_separate_local_comparison_and_cli_reentry(
            controlled=True, remote_comparison=True)

    def test_current_target_selection_and_indexed_members_reach_only_comparison(self):
        # Reuse the resolved context at the actual Host role boundary. The
        # mathematical-reader fixture remains a transport fixture, not a proof.
        current_interpretation = {**self.old_interpretation, 'profile': 'fixture-current-profile'}
        current = {'interpretation.json': ('physical_interpretation',
                                          lattice_task.json_text(current_interpretation).encode())}
        original = self.root/'original-member.json'
        original.write_text('{"scope":"original input fixture"}')
        index = self.root/'construction-context.json'
        index.write_text(json.dumps({'resources': [{'resource': 'retained-member.json'}]}))
        inherit = lattice_task.inherited_context
        def with_originals(*args, **kwargs):
            return {**inherit(*args, **kwargs),
                'construction-context.json': ('reference', materials.select(index.parent, index.name)),
                'retained-member.json': ('reference', materials.select(original.parent, original.name))}
        with patch.object(research_host, 'inherited_context', with_originals):
            root = self.prepare(lattice_context=current)
            self.assertEqual(self.host.episode(root)['status'], 'feedback_ready')
        comparison = json.loads((root/'comparison-0001-grants.json').read_bytes())['read_paths']
        numerical = json.loads((root/'numerical-0001-grants.json').read_bytes())['read_paths']
        for path in (original, index):
            self.assertIn(str(path), comparison)
            self.assertNotIn(str(path), numerical)
        interpretation_bytes = [Path(p).read_bytes() for p in comparison
                                if Path(p).is_file() and Path(p).name == 'interpretation.json']
        self.assertEqual(interpretation_bytes, [lattice_task.json_text(current_interpretation).encode()])

    def test_comparison_owner_handoff_preserves_blind_originals_and_prepared_grants(self):
        route = ['/operator/original-comparison']
        comparison = {**self.runtime, 'remote': {'workspace': '/shared/comparison',
            'read_paths': ['/shared/comparison-inputs'], 'command': route}}
        self.host = research_host.Host(self.runtime, comparison_runtime=comparison, launch=self.launch)
        root = self.prepare()
        def unavailable(grants):
            return 'Connection unavailable' if grants.name.startswith('comparison') else None
        with patch.object(self.host, 'file_access', side_effect=unavailable):
            self.assertFalse(self.host.episode(root, follow=False)['inference_attempted'])
        originals = {p: p.read_bytes() for p in [root/'runtime.json', root/'comparison-runtime.json',
            root/'numerical-report.json', root/'numerical-0001-grants.json', root/'comparison-0001-grants.json']}
        moved = {**self.host.comparison_runtime, 'remote': {**comparison['remote'],
            'command': ['/operator/recovered-comparison'], 'previous_commands': [route]}}
        for changed in (None, {**moved, 'read_paths': [str(self.check)]},
                        {**moved, 'remote': {k: v for k, v in moved['remote'].items()
                                             if k != 'previous_commands'}}):
            host = research_host.Host(self.runtime, comparison_runtime=changed, launch=self.launch)
            with self.assertRaisesRegex(ValueError, 'original comparison runtime grants'):
                host.episode(root, follow=False)
        self.assertEqual(self.calls, ['numerical'])
        host = research_host.Host(self.runtime, comparison_runtime=moved, launch=self.launch)
        with patch.object(host, 'file_access', return_value=None):
            self.assertEqual(host.episode(root, follow=False)['status'], 'feedback_ready')
        current = json.loads((root/'comparison-0002-grants.json').read_bytes())
        self.assertEqual(current['remote'], moved['remote'])
        self.assertTrue(all(p.read_bytes() == raw for p, raw in originals.items()))
        self.assertEqual(self.calls, ['numerical', 'comparison', 'lattice'])

    def test_comparison_selection_cannot_be_added_or_removed_during_reentry(self):
        root = self.prepare()
        host = research_host.Host(self.runtime, comparison_runtime=self.runtime, launch=self.launch)
        with self.assertRaisesRegex(ValueError, 'original comparison runtime grants'):
            host.episode(root, follow=False)
        separate = host.prepare(self.root/'separate', self.candidate, None, self.category)
        (separate/'comparison-runtime.json').unlink()
        with self.assertRaises((ValueError, FileNotFoundError)):
            host.episode(separate, follow=False)
        self.assertEqual(self.calls, [])

    def test_separate_comparison_resolves_paths_without_replacing_venv_entry(self):
        runtime = self.root/'comparison-environment'; runtime.mkdir()
        python = runtime/'python'; python.symlink_to(sys.executable)
        declared = {**self.runtime, 'python': 'comparison-environment/python',
                    'read_paths': ['check.json'], 'runtime_paths': ['comparison-environment'],
                    'pool': 'comparison-pool'}
        with chdir(self.root):
            host = research_host.Host(self.runtime, comparison_runtime=declared, launch=self.launch)
        root = host.prepare(self.root/'separate', self.candidate, None, self.category)
        frozen = json.loads((root/'comparison-runtime.json').read_bytes())
        self.assertEqual(frozen['python'], str(python))
        self.assertEqual(frozen['read_paths'], [str(self.check)])
        self.assertEqual(frozen['runtime_paths'], [str(runtime)])
        self.assertEqual(frozen['pool'], str(self.root/'comparison-pool'))
        with chdir(runtime):
            resumed = research_host.Host(host.runtime, comparison_runtime=frozen, launch=self.launch)
            self.assertEqual(resumed.episode(root, follow=False)['status'], 'feedback_ready')

    def test_relative_runtime_is_bound_before_launch_and_reused_from_another_directory(self):
        # Runtime availability is checked by execution, not by report reuse.
        # Preserve the configured executable even when it is a symlink.
        runtime = self.root/'runtime'; runtime.mkdir()
        python = runtime/'python'; python.symlink_to(sys.executable)
        launcher = runtime/'bwrap'; launcher.write_text('#!/bin/sh\nexit 0\n'); launcher.chmod(0o700)
        declared = {**self.runtime, 'python': 'runtime/python', 'pool': 'pool',
                    'read_paths': ['check.json'], 'runtime_paths': ['runtime'], 'bubblewrap': 'runtime/bwrap'}
        with chdir(self.root):
            host = research_host.Host(declared, launch=self.launch)
        root = self.root/'relative-episode'
        host.prepare(root, self.candidate, None, self.category)
        frozen = json.loads((root/'runtime.json').read_bytes())
        self.assertEqual(frozen['python'], str(python))
        self.assertEqual(frozen['pool'], str(self.root/'pool'))
        self.assertEqual(frozen['read_paths'], [str(self.check)])
        self.assertEqual(frozen['runtime_paths'], [str(runtime)])
        self.assertEqual(frozen['bubblewrap'], str(launcher))
        self.assertEqual(declared['python'], 'runtime/python')

        def pause(program, task, run, **options):
            run.mkdir()
            research_host.store(run/'pending.json', {'reason': 'Continue existing research',
                                                    'review_at': time.time()+.01})
            return 0
        host.launch = pause
        self.assertEqual(host.episode(root, follow=False)['status'], 'research_pending')
        elsewhere = self.root/'elsewhere'; elsewhere.mkdir()
        with chdir(elsewhere):
            resumed = research_host.Host(frozen, launch=self.launch)
            self.assertEqual(resumed.episode(root)['status'], 'feedback_ready')
        first = json.loads((root/'numerical-0001-grants.json').read_bytes())
        second = json.loads((root/'numerical-0002-grants.json').read_bytes())
        self.assertEqual(first, second)
        self.assertEqual(self.calls, ['numerical', 'comparison', 'lattice'])

    def test_episode_transport_handoff_keeps_original_runtime_and_input_grants(self):
        remote = dict(workspace='/shared/science', read_paths=['/shared/input'],
                      command=['/usr/bin/ssh', 'old.example.invalid', 'file-owner'])
        self.host = research_host.Host({**self.runtime, 'remote': remote}, launch=self.launch)
        root = self.prepare('transport-handoff')
        original = (root/'runtime.json').read_bytes()
        moved = {**self.host.runtime, 'remote': {**remote,
            'command': ['/usr/bin/ssh', 'new.example.invalid', 'file-owner'],
            'previous_commands': [remote['command']]}}
        for runtime in ({**moved, 'read_paths': [str(self.check)]},
                        {**moved, 'remote': {k:v for k,v in moved['remote'].items()
                                            if k != 'previous_commands'}}):
            host = research_host.Host(runtime, launch=self.launch)
            with self.assertRaisesRegex(ValueError, 'original runtime grants'):
                host.episode(root, follow=False)
        host = research_host.Host(moved, launch=self.launch)
        with patch.object(host, '_files_role', return_value={'status': 'research_pending',
                'review_at': time.time()+10, 'reason': 'Transport control; scientific work retained.'}) as role:
            self.assertEqual(host.episode(root, follow=False)['status'], 'research_pending')
            self.assertEqual(role.call_args.args[1], 'numerical')
        self.assertEqual((root/'runtime.json').read_bytes(), original)
        self.assertEqual(self.calls, [])

    def test_transport_handoff_after_access_failure_preserves_preparation_and_context(self):
        route = ['/operator/original-control']
        for role in ('numerical', 'comparison'):
            for started in (False, True):
                with self.subTest(role=role, started=started):
                    self.calls.clear()
                    self.host = research_host.Host({**self.runtime, 'remote': {
                        'workspace': '/shared/science', 'read_paths': ['/shared/input'],
                        'command': route}}, launch=self.launch)
                    root = self.prepare(f'preparation-handoff-{role}-{started}')
                    context = root/'hosts'/(role+'-0001') if started else None
                    if context is not None:
                        research_host.store(context/'native-session.json', {'session_id': 'original'})
                        research_host.store(context/'pending.json', {
                            'reason': 'Inspect the original calculation.', 'review_at': 1})
                    ordinal = 2 if started else 1
                    preparation = root/(f'{role}-{ordinal:04d}-grants.json')
                    def unavailable(grants):
                        return 'Connection unavailable' if grants.name.startswith(role) else None
                    with patch.object(self.host, 'file_access', side_effect=unavailable):
                        for _ in range(2):
                            result = self.host.episode(root, follow=False)
                            self.assertEqual(result['status'], 'research_pending')
                            self.assertFalse(result['inference_attempted'])
                    before = {p: p.read_bytes() for p in
                              [root/'runtime.json', preparation, *(context.iterdir() if context else [])]}
                    self.assertFalse((root/'hosts'/f'{role}-{ordinal:04d}').exists())
                    self.assertEqual(len(list(root.glob(role+'-*-grants.json'))), 1)
                    self.host.runtime['remote'] = {**self.host.runtime['remote'],
                        'command': ['/operator/recovered-control'], 'previous_commands': [route]}
                    # A failed access on the new route also consumes no model turn.
                    with patch.object(self.host, 'file_access', side_effect=unavailable):
                        for _ in range(2):
                            self.assertFalse(self.host.episode(root, follow=False)['inference_attempted'])
                    self.assertEqual(len(list(root.glob(role+'-*-grants.json'))), 2)
                    def launch(program, grants, run, **options):
                        if run.name.startswith(role+'-'):
                            self.assertEqual(run.name, f'{role}-{ordinal+1:04d}')
                            self.assertEqual(options.get('resume'), context)
                            self.assertEqual(json.loads(grants.read_bytes())['remote'], self.host.runtime['remote'])
                        return self.launch(program, grants, run, **options)
                    self.host.launch = launch
                    with patch.object(self.host, 'file_access', return_value=None):
                        self.assertEqual(self.host.episode(root, follow=False)['status'], 'feedback_ready')
                    self.assertEqual(self.calls, ['numerical', 'comparison', 'lattice'])
                    self.assertTrue(all(p.read_bytes() == raw for p, raw in before.items()))
                    # Reentry receives the retained reports without another access or invocation.
                    with patch.object(self.host, 'file_access', side_effect=AssertionError('Already delivered')):
                        self.assertEqual(self.host.episode(root, follow=False)['status'], 'feedback_ready')
                    self.assertEqual(self.calls, ['numerical', 'comparison', 'lattice'])

    def test_confinement_path_search_is_frozen_with_the_runtime(self):
        runtime = self.root/'confinement'; runtime.mkdir()
        launcher = runtime/'bwrap'; launcher.write_text('#!/bin/sh\nexit 0\n'); launcher.chmod(0o700)
        with chdir(self.root), patch.dict(os.environ, {'PATH': 'confinement'}):
            host = research_host.Host({**self.runtime, 'bubblewrap': 'bwrap'}, launch=self.launch)
            absent = research_host.Host({**self.runtime, 'bubblewrap': 'not-installed'}, launch=self.launch)
        self.assertEqual(host.runtime['bubblewrap'], str(launcher))
        self.assertIsNone(absent.runtime['bubblewrap'])
        launcher.unlink()
        elsewhere = self.root/'elsewhere'; elsewhere.mkdir()
        with chdir(elsewhere), patch.dict(os.environ, {'PATH': str(runtime)}):
            self.assertEqual(research_host.Host(host.runtime, launch=self.launch).runtime, host.runtime)
            self.assertIsNone(research_host.Host(absent.runtime, launch=self.launch).runtime['bubblewrap'])

    def test_complete_episode_reopens_without_producer_or_c(self):
        root = self.prepare()
        shutil.rmtree(self.author.run_root)
        result = self.host.episode(root)
        self.assertEqual(result['status'], 'feedback_ready', result)
        self.assertEqual(self.calls, ['numerical', 'comparison', 'lattice'])
        self.host.episode(root)
        self.assertEqual(len(self.calls), 3)
        _, files, _ = lattice_task.read_task(root/'feedback-input')
        index = json.loads(files['numerical-feedback.json'])
        path, _ = materials.location(root/'feedback-input', index['assessment']['resource'].removeprefix('inputs/'))
        self.assertEqual(path, root/'numerical/assessment.md')
        self.assertEqual((root/'numerical/state.npz').read_bytes(), b'not a real state; transport sentinel')

    def test_completed_feedback_does_not_depend_on_an_unselected_attempt(self):
        from autotqft.lattice.materials_test import fixture_file

        original = self.host.launch
        def launch(program, task, run, **options):
            if program != 'lattice-proposal':
                return original(program, task, run, **options)
            self.calls.append('lattice')
            worker = Worker(run, program, task)
            worker.dispatch('lattice-proposal.write', {'name': 'model.json', 'text': '{}'})
            worker.dispatch('lattice-proposal.write', {'name': 'source.md', 'text': 'Discarded incomplete trial.'})
            worker.dispatch('lattice-proposal.propose', {'model': 'model.json', 'source': 'source.md',
                                                       'assembly_notes': ['Incomplete definition.']})
            worker.dispatch('lattice-proposal.decide', {
                'action': 'stop', 'candidate': candidate_ref(worker, 'previous'),
                'sources': worker.dispatch('lattice-proposal.describe', {})['decision_guidance']['required_sources'],
                'reason': 'Retain the original candidate and both independent reports.',
                'stop_kind': 'complete_episode'})
            worker.checkpoint()
            fixture_file(run/'lattice/revisions/r0001/record.json').write_text('{}')
            return 0
        self.host.launch = launch
        root = self.prepare()
        result = self.host.episode(root)
        self.assertEqual(result['status'], 'feedback_ready', result)
        self.assertEqual(self.host.episode(root)['status'], 'feedback_ready')
        self.assertEqual(self.calls, ['numerical', 'comparison', 'lattice'])
        with self.assertRaises(ValueError):
            study_handoff.reopen_lattice_run(result['feedback_run'], checkpoint=True)

    def test_check_locator_becomes_an_original_file_not_a_producer_dependency(self):
        view = self.root/'check-invocation'
        materials.retain(view, 'report.json', materials.select(self.check.parent, self.check.name))
        self.assertFalse((view/'report.json').exists())
        root = self.root/'episode'
        self.host.prepare(root, self.candidate, None, self.category, checks=[view/'report.json'])
        selected = json.loads((root/'episode.json').read_bytes())
        self.assertEqual(selected['checks'], [research_host.selected_file(self.check)])
        shutil.rmtree(view)
        self.assertEqual(self.host.episode(root)['status'], 'feedback_ready')

    def test_generated_check_view_preserves_its_original_evidence_owner(self):
        from autotqft.realization import proposal_check_program as checks

        task = self.root/'check-task'
        checks.prepare_check_task(task, brief='Inspect the selected source correspondence.',
            subjects={name+'_binding': (name+'.json' if name == 'model' else 'source.md',
                self.candidate['files'][name+'.json' if name == 'model' else 'source.md'])
                for name in ('model', 'source')})
        worker = Worker(self.root/'checker', 'proposal-check', check_task=task)
        self.addCleanup(worker.close)
        worker.dispatch('proposal-check.write', {'name': 'checker.txt', 'text': 'print(21)'})
        draft = {'checks': [{'id': 'scope', 'role': 'subject_claim', 'area': 'source_fidelity',
            'status': 'unresolved', 'claim': 'The source corresponds to the supplied model.',
            'scope': 'Evidence transport only.', 'findings': 'No scientific conclusion.'}],
            'phase_assessment': 'not_assessed'}
        worker.dispatch('proposal-check.write', {'name': 'report.json', 'text': json.dumps(draft)})
        ref = worker.dispatch('proposal-check.report', {'report': 'report.json',
            'checker': 'drafts/checker.txt', 'evidence': ['inputs/inputs.json']})
        product = worker.check_session.products
        original = materials.select(product, 'report.json', ref)
        view = self.root/'report-view'
        materials.retain(view, 'report.json', original)
        self.assertEqual(materials.names(view), {'report.json'})
        worker.close()
        shutil.rmtree(worker.run_root)

        direct = checks.read_check_product(product, task, report=ref)
        self.assertEqual(checks.read_check_product(view, task, report=ref), direct)
        selected = study_handoff.candidate_inputs(candidate=self.candidate, checks=[view/'report.json'])
        expected = study_handoff.candidate_inputs(candidate=self.candidate, checks=[product/'report.json'])
        self.assertEqual({k: (kind, materials.data(raw)) for k, (kind, raw) in selected.items()},
                         {k: (kind, materials.data(raw)) for k, (kind, raw) in expected.items()})
        for name, (kind, raw) in selected.items():
            if name.startswith('check-evidence-'):
                self.assertIsInstance(raw, materials.Material)
                self.assertEqual(raw.path, expected[name][1].path)
        episode = self.root/'selected-episode'
        self.host.prepare(episode, self.candidate, None, self.category, checks=[view/'report.json'])
        self.assertEqual(self.host.episode(episode)['status'], 'feedback_ready')
        source = materials.select(product, 'materials/checker.txt').path
        for mode in ('changed', 'missing'):
            if mode == 'changed':
                source.write_bytes(b'Not the committed checker.')
            else:
                source.unlink()
            for root in (product, view):
                with self.subTest(mode=mode, selection=root.name):
                    with self.assertRaises(ValueError):
                        checks.read_check_product(root, task, report=ref)
                    with self.assertRaises(ValueError):
                        study_handoff.candidate_inputs(candidate=self.candidate, checks=[root/'report.json'])

    def test_selected_check_and_evidence_survive_numerics_without_exposure(self):
        source = self.root/'checker.txt'
        source.write_text('TARGET_CONTEXT: independently checked coefficient correction.\n')
        report = json.loads(self.check.read_bytes())
        report['checker']['source_binding'] = lattice_task.binding(source.read_bytes())
        report['qualification'] = 'required_separately'
        report['evidence'] = [{'resource': source.name, **lattice_task.binding(source.read_bytes())}]
        self.check.write_text(lattice_task.json_text(report))
        root = self.prepare()
        received = self.host.episode(root)
        manifest, inputs, _ = lattice_task.read_task(root/'feedback-input')
        self.assertEqual(inputs['check-0001.json'], self.check.read_bytes())
        evidence = json.loads(inputs['check-evidence.json'])['resources']
        ref = evidence['check-0001.json/checker.txt']
        self.assertEqual(inputs[ref['resource'].removeprefix('inputs/')], source.read_bytes())
        original = inputs.selected(ref['resource'].removeprefix('inputs/'))
        self.assertEqual(original.path, source)
        context = lattice_task.candidate_context(manifest, inputs)
        self.assertIn('check-0001.json', context)
        self.assertIn('check-evidence.json', context)
        self.assertIn(ref['resource'].removeprefix('inputs/'), context)
        # The existing launch control verifies target blindness and exactly two
        # required feedback sources. Prior checks are available, not re-armed.
        self.assertEqual(received['status'], 'feedback_ready')
        for role in ('numerical', 'comparison'):
            reads = json.loads((root/(role+'-0001-grants.json')).read_bytes())['read_paths']
            self.assertNotIn(str(self.check), reads)
            self.assertNotIn(str(source), reads)

    def test_changed_selected_check_is_not_silently_reselected_for_feedback(self):
        root = self.prepare()
        report = json.loads(self.check.read_bytes())
        report['checks'][0]['status'] = 'passed'
        self.check.write_text(lattice_task.json_text(report))
        with self.assertRaises(ValueError):
            self.host.episode(root)
        self.assertNotIn('lattice', self.calls)
        self.assertFalse((root/'feedback-input').exists())
        self.assertTrue((root/'numerical-report.json').exists())

    def test_missing_check_evidence_does_not_publish_incomplete_feedback(self):
        source = self.root/'checker.txt'
        source.write_text('Original selected check source.\n')
        report = json.loads(self.check.read_bytes())
        report['checker']['source_binding'] = lattice_task.binding(source.read_bytes())
        report['qualification'] = 'required_separately'
        report['evidence'] = [{'resource': source.name, **lattice_task.binding(source.read_bytes())}]
        self.check.write_text(lattice_task.json_text(report))
        root = self.prepare()
        source.unlink()
        with self.assertRaises(ValueError):
            self.host.episode(root)
        self.assertFalse((root/'feedback-input').exists())
        self.assertNotIn('lattice', self.calls)

    def test_multiple_checks_keep_distinct_evidence_namespaces(self):
        checks = []
        for ordinal in (1, 2):
            root = self.root/('check-owner-%d' % ordinal)
            root.mkdir()
            source = root/'checker.txt'
            source.write_text('Selected derivation %d; independent scope.\n' % ordinal)
            report = json.loads(self.check.read_bytes())
            report['checker']['source_binding'] = lattice_task.binding(source.read_bytes())
            report['qualification'] = 'required_separately'
            report['evidence'] = [{'resource': source.name, **lattice_task.binding(source.read_bytes())}]
            selected = root/'report.json'
            selected.write_text(lattice_task.json_text(report))
            checks.append(selected)
        root = self.root/'two-checks'
        self.host.prepare(root, self.candidate, None, self.category, checks=checks)
        self.assertEqual(self.host.episode(root)['status'], 'feedback_ready')
        _, inputs, _ = lattice_task.read_task(root/'feedback-input')
        index = json.loads(inputs['check-evidence.json'])['resources']
        self.assertEqual(set(index), {'check-0001.json/checker.txt', 'check-0002.json/checker.txt'})
        for ordinal, path in enumerate(checks, 1):
            name = 'check-%04d.json' % ordinal
            self.assertEqual(inputs[name], path.read_bytes())
            ref = index[name+'/checker.txt']
            self.assertEqual(inputs[ref['resource'].removeprefix('inputs/')],
                             (path.parent/'checker.txt').read_bytes())

    def test_continue_after_comparison_failure_reuses_original_numerics(self):
        root = self.prepare()
        self.fail_role = 'comparison'
        result = self.host.episode(root)
        self.assertEqual(result['status'], 'stage_incomplete')
        original = (root/'numerical/record.json').read_bytes()
        self.fail_role = None
        self.assertEqual(self.host.episode(root)['status'], 'feedback_ready')
        self.assertEqual(self.calls, ['numerical', 'comparison', 'comparison', 'lattice'])
        self.assertEqual((root/'numerical/record.json').read_bytes(), original)

    def test_pending_return_reenters_numerics_before_any_comparison_or_feedback(self):
        root = self.prepare()
        visits = []
        original = self.host.launch
        def launch(program, task, run, **options):
            visits.append(run.name)
            if run.name == 'numerical-0001':
                run.mkdir()
                research_host.store(run/'pending.json', {'reason': 'Review the quiet command',
                                                        'review_at': time.time()+.02})
                return 0
            if run.name == 'numerical-0002':
                self.assertFalse((root/'numerical-report.json').exists())
            return original(program, task, run, **options)
        self.host.launch = launch
        self.assertEqual(self.host.episode(root)['status'], 'feedback_ready')
        self.assertEqual(visits, ['numerical-0001', 'numerical-0002', 'comparison-0001', 'feedback-0001'])
        self.assertEqual(json.loads((root/'continuation.json').read_text())['status'], 'feedback_ready')

    def test_manual_pending_is_preserved_without_feedback_and_resumes_existing_workspace(self):
        root = self.prepare()
        original = self.host.launch
        def pause(program, task, run, **options):
            run.mkdir()
            (root/'numerical/notes.md').write_text('Next action; no final physical assessment.')
            research_host.store(run/'pending.json', {'reason': 'Await resource availability', 'review_at': time.time()+.01})
            return 17  # Durable pause is authoritative despite later shutdown failure.
        self.host.launch = pause
        result = self.host.episode(root, follow=False)
        self.assertEqual(result['status'], 'research_pending')
        self.assertFalse((root/'feedback-input').exists())
        self.host.launch = original
        self.assertEqual(self.host.episode(root)['status'], 'feedback_ready')
        self.assertEqual((root/'numerical/notes.md').read_text(), 'Next action; no final physical assessment.')

    def test_restart_honors_committed_pause_before_continuation_checkpoint(self):
        root = self.prepare()
        # The old continuation is overdue. A separate process commits a later
        # attention time, then exits before the outer caller saves it.
        research_host.store(root/'continuation.json', {'status': 'research_pending', 'review_at': 1})
        script = """
import json, os, pathlib, sys, time
run = pathlib.Path(sys.argv[1])/'hosts/numerical-0001'
run.mkdir(parents=True)
(run/'pending.json').write_text(json.dumps({'reason': 'Review original output later',
                                          'review_at': time.time()+.4}))
os._exit(19)
"""
        self.assertEqual(subprocess.run([sys.executable, '-c', script, str(root)], timeout=5).returncode, 19)
        pending = root/'hosts/numerical-0001/pending.json'
        original_bytes = pending.read_bytes()
        due = json.loads(original_bytes)['review_at']
        original = self.host.launch
        visits = []
        def launch(program, task, run, **options):
            visits.append((run.name, time.time()))
            self.assertGreaterEqual(visits[-1][1], due)
            return original(program, task, run, **options)
        self.host.launch = launch
        self.assertEqual(self.host.episode(root)['status'], 'feedback_ready')
        self.assertEqual([name for name, _ in visits], ['numerical-0002', 'comparison-0001', 'feedback-0001'])
        self.assertEqual(pending.read_bytes(), original_bytes)

    def test_resume_carries_same_role_handoff_without_target_context(self):
        root = self.prepare()
        original = self.host.launch
        reasons = {'numerical': 'Original solve: sector 2 is active; read progress.json after its next iteration.',
                   'comparison': 'TARGET_CONTEXT comparison still needs a convention check.'}
        seen = {}
        def launch(program, task, run, **options):
            if program == 'research-files':
                role = run.name.split('-')[0]
                prompt = options['prompt']
                seen.setdefault(role, []).append(prompt)
                if role == 'numerical':
                    self.assertNotIn('TARGET_CONTEXT', prompt)
                    self.assertNotIn(study_handoff.COMPARISON_INQUIRY_GUIDANCE, prompt)
                if run.name.endswith('-0001'):
                    if role == 'comparison':
                        self.assertIn(study_handoff.COMPARISON_INQUIRY_GUIDANCE, prompt)
                    run.mkdir()
                    research_host.store(run/'native-session.json', {'session_id': role + '-context'})
                    research_host.store(run/'pending.json', {'reason': reasons[role],
                                                            'review_at': time.time()+.01})
                    return 0
                self.assertEqual(options['resume'], root/'hosts'/(role+'-0001'))
                self.assertIn('retained conversation', prompt)
                self.assertIn(reasons[role], prompt)
                other = 'comparison' if role == 'numerical' else 'numerical'
                self.assertNotIn(reasons[other], prompt)
            return original(program, task, run, **options)
        self.host.launch = launch
        self.assertEqual(self.host.episode(root)['status'], 'feedback_ready')
        self.assertEqual({k: len(v) for k, v in seen.items()}, {'numerical': 2, 'comparison': 2})

    def test_startup_failure_does_not_displace_the_same_role_native_context(self):
        root = self.prepare()
        for name in ('numerical-0001', 'numerical-0002', 'comparison-0003'):
            run = root/'hosts'/name
            run.mkdir(parents=True)
            if name != 'numerical-0002':
                research_host.store(run/'native-session.json', {'session_id': name})
        def launch(program, task, run, **options):
            self.assertEqual(options['resume'], root/'hosts/numerical-0001')
            self.assertNotIn('TARGET_CONTEXT', options['prompt'])
            return self.launch(program, task, run, **options)
        self.host.launch = launch
        result = self.host._files_role(root, 'numerical', list((root/'input').iterdir()), 'Original task.')
        self.assertEqual(result['status'], 'delivered')

    def test_plain_response_does_not_stop_ordinary_file_research(self):
        self.host = research_host.Host({**self.runtime, 'review_interval_seconds': .01}, launch=self.launch)
        root = self.prepare()
        visits = []
        original = self.host.launch
        def launch(program, task, run, **options):
            visits.append(run.name)
            if run.name == 'numerical-0001':
                run.mkdir()
                (root/'numerical/notes.md').write_text('Review original output later; no final assessment.')
                research_host.store(run/'turn.json', {'kind': 'completed'})
                return 0
            if run.name == 'numerical-0002':
                self.assertFalse((root/'numerical-report.json').exists())
                self.assertTrue((root/'numerical/notes.md').exists())
            return original(program, task, run, **options)
        self.host.launch = launch
        self.assertEqual(self.host.episode(root)['status'], 'feedback_ready')
        self.assertEqual(visits, ['numerical-0001', 'numerical-0002', 'comparison-0001', 'feedback-0001'])

    def test_invalid_local_owner_is_rejected_before_inference_and_preserves_context(self):
        for resumed in (False, True):
            with self.subTest(resumed=resumed):
                self.host = research_host.Host(
                    {k: v for k, v in self.runtime.items() if k != 'pool'}, launch=self.launch)
                root = self.prepare('local-invalid-' + str(resumed))
                original = root/'hosts/numerical-0001'
                saved = {}
                if resumed:
                    research_host.store(original/'native-session.json', {'session_id': 'original-context'})
                    research_host.store(original/'pending.json', {'reason': 'Inspect original work.',
                                                                  'review_at': 1})
                    saved = {p: p.read_bytes() for p in original.iterdir()}
                for _ in range(2):
                    with self.assertRaisesRegex(RuntimeError, 'pool'):
                        self.host.episode(root, follow=False)
                self.assertEqual(self.calls, [])
                self.assertEqual(research_host.attempts(root/'hosts', 'numerical'),
                                 [original] if resumed else [])
                self.assertEqual({p: p.read_bytes() for p in saved}, saved)
                prepared = list(root.glob('numerical-*-grants.json'))
                self.assertEqual(len(prepared), 1)
                self.assertNotIn('pool', json.loads(prepared[0].read_bytes()))
                self.assertFalse((root/'numerical-report.json').exists())

    def test_local_file_access_does_not_require_a_command_allocation(self):
        root = self.prepare()
        self.assertFalse(Path(self.runtime['pool']).exists())
        self.assertEqual(self.host.episode(root, follow=False)['status'], 'feedback_ready')
        self.assertEqual(self.calls, ['numerical', 'comparison', 'lattice'])
        self.assertFalse(Path(self.runtime['pool']).exists())

    def test_unreachable_owner_waits_without_inference_or_new_attempts(self):
        self.host.runtime['remote'] = {'workspace': '/shared/example/science', 'read_paths': [],
                                      'command': ['/operator/remote-control']}
        root = self.prepare()
        original = root/'hosts/numerical-0001'
        research_host.store(original/'native-session.json', {'session_id': 'original-context'})
        research_host.store(original/'pending.json', {'reason': 'Inspect the original solve after access returns.',
                                                    'review_at': 1})
        before = (original/'pending.json').read_bytes()
        with patch.object(self.host, 'file_access', return_value='Connection timed out') as probe:
            for _ in range(4):
                result = self.host.episode(root, follow=False)
                self.assertEqual(result['status'], 'research_pending')
                self.assertEqual(result['host'], str(original))
                self.assertIn('without inference', result['reason'])
                self.assertFalse(result['inference_attempted'])
                self.assertNotIn('inference_retry', result)
            self.assertEqual(probe.call_count, 4)
        self.assertEqual(self.calls, [])
        self.assertEqual(research_host.attempts(root/'hosts', 'numerical'), [original])
        self.assertEqual((original/'pending.json').read_bytes(), before)
        def launch(program, task, run, **options):
            if run.name.startswith('numerical'):
                self.assertEqual(options['resume'], original)
                self.assertIn('Inspect the original solve', options['prompt'])
            return self.launch(program, task, run, **options)
        self.host.launch = launch
        with patch.object(self.host, 'file_access', return_value=None):
            self.assertEqual(self.host.episode(root, follow=False)['status'], 'feedback_ready')
        self.assertEqual(self.calls, ['numerical', 'comparison', 'lattice'])

    def test_access_wait_before_first_turn_has_no_fake_context_or_product(self):
        self.host.runtime['remote'] = {'workspace': '/shared/example/science', 'read_paths': [],
                                      'command': ['/operator/remote-control']}
        root = self.prepare()
        with patch.object(self.host, 'file_access', return_value='Connection refused'):
            result = self.host.episode(root, follow=False)
        self.assertEqual(result['status'], 'research_pending')
        self.assertNotIn('host', result)
        self.assertFalse(result['inference_attempted'])
        self.assertEqual(self.calls, [])
        self.assertEqual(research_host.attempts(root/'hosts', 'numerical'), [])
        self.assertFalse((root/'numerical-report.json').exists())

    def test_access_probe_cadence_does_not_inherit_long_research_attention(self):
        self.host = research_host.Host({**self.runtime, 'review_interval_seconds': 7200,
            'remote': {'workspace': '/shared/example/science', 'read_paths': [],
                       'command': ['/operator/remote-control']}}, launch=self.launch)
        root = self.prepare()
        original = root/'hosts/numerical-0001'
        research_host.store(original/'native-session.json', {'session_id': 'original-context'})
        research_host.store(original/'access-failure.json', {'operation': 'read', 'error': 'Connection lost'})
        clock, pauses, observed = [1000.0], [], []
        def probe(_):
            observed.append(clock[0])
            return 'Connection unavailable' if len(observed) < 5 else None
        def sleep(seconds):
            pauses.append(seconds)
            clock[0] += seconds
        invocation = research_host.research_invocation
        with patch.object(self.host, 'file_access', side_effect=probe), \
                patch.object(invocation.time, 'time', side_effect=lambda: clock[0]), \
                patch.object(invocation.time, 'sleep', side_effect=sleep):
            self.assertEqual(self.host.episode(root)['status'], 'feedback_ready')
        self.assertEqual(pauses, [30, 30, 30, 30])
        self.assertEqual(observed[:5], [1000, 1030, 1060, 1090, 1120])
        self.assertEqual(self.calls, ['numerical', 'comparison', 'lattice'])

    def test_committed_delivery_does_not_depend_on_remote_availability(self):
        root = self.prepare()
        self.assertEqual(self.host.episode(root)['status'], 'feedback_ready')
        self.host.runtime['remote'] = {'workspace': '/shared/example/science'}
        with patch.object(self.host, 'file_access', side_effect=AssertionError('Delivery needs no remote login')):
            self.assertEqual(self.host._files_role(root, 'numerical', [], '')['status'], 'delivered')

    def test_pause_note_representation_does_not_block_resumed_report_delivery(self):
        for index, note in enumerate([json.dumps({'reason': {'observation': 'Original job completed',
                                                'next_action': 'Verify retained output'}, 'review_at': 1}), '{']):
            with self.subTest(note=note):
                root = self.prepare(name=f'pause-note-{index}')
                host = research_host.Host({**self.runtime, 'review_interval_seconds': .01}, launch=self.launch)
                original = host.launch
                visits = []
                def launch(program, task, run, **options):
                    visits.append(run.name)
                    if len(visits) == 1:
                        run.mkdir()
                        (run/'pending.json').write_text(note)
                        return 0
                    if note == '{':
                        self.assertIn('record a new pause', options['prompt'])
                    else:
                        self.assertIn('Verify retained output', options['prompt'])
                    return original(program, task, run, **options)
                host.launch = launch
                with research_host.research_invocation.exclusive(root):
                    result = research_host.research_invocation.supervise(
                        lambda: host._files_role(root, 'numerical', list((root/'input').iterdir()),
                                                'Review original research.'),
                        root/'continuation.json')
                self.assertEqual(result['status'], 'delivered')
                self.assertEqual(visits, ['numerical-0001', 'numerical-0002'])
                self.assertEqual((root/'hosts/numerical-0001/pending.json').read_text(), note)

    def test_concurrent_reentry_does_not_launch_a_second_agent(self):
        root = self.prepare()
        entered, release = threading.Event(), threading.Event()
        original = self.host.launch
        def launch(*args, **kwargs):
            entered.set()
            self.assertTrue(release.wait(5))
            return original(*args, **kwargs)
        self.host.launch = launch
        results = []
        thread = threading.Thread(target=lambda: results.append(self.host.episode(root)))
        thread.start()
        try:
            self.assertTrue(entered.wait(5))
            other = research_host.Host(self.runtime, launch=lambda *a, **k: self.fail('Concurrent inference'))
            self.assertEqual(other.episode(root)['status'], 'host_active')
        finally:
            release.set(); thread.join(10)
        self.assertEqual(results[0]['status'], 'feedback_ready')
        self.assertEqual(self.calls, ['numerical', 'comparison', 'lattice'])

    def test_native_preflight_failure_can_retry_without_a_host_directory(self):
        for failed_role in ('numerical', 'comparison', 'lattice'):
            with self.subTest(role=failed_role):
                self.calls.clear()
                root = self.prepare('preflight-' + failed_role)
                native = research_host.Host(self.runtime)
                def launch(program, task, run, **options):
                    role = 'lattice' if program == 'lattice-proposal' else run.name.split('-')[0]
                    if role == failed_role:
                        with patch.dict(os.environ, {'AUTOTQFT_DSH_BIN': str(self.root/'missing-dsh')}):
                            return native.launch_native(program, task, run, **options)
                    return self.launch(program, task, run, **options)
                self.host.launch = launch
                name = 'feedback' if failed_role == 'lattice' else failed_role
                log = root/'hosts'/(name+'-0001.log')
                for attempt in range(2):
                    result = self.host.episode(root)
                    self.assertEqual(result['status'], 'stage_incomplete', result)
                    self.assertFalse((root/'hosts'/(name+'-0001')).exists())
                    self.assertEqual(log.read_text().count('dsh executable not found'), attempt+1)
                self.host.launch = self.launch
                self.assertEqual(self.host.episode(root)['status'], 'feedback_ready')
                self.assertEqual(self.calls, ['numerical', 'comparison', 'lattice'])

    def test_unstarted_host_does_not_replace_changed_file_grants(self):
        root = self.prepare()
        self.host.launch = lambda *args, **kwargs: 2
        self.assertEqual(self.host.episode(root)['status'], 'stage_incomplete')
        grants = root/'numerical-0001-grants.json'
        changed = json.loads(grants.read_bytes())
        changed['read_paths'].append(str(self.category))
        grants.write_text(json.dumps(changed))
        self.host.launch = self.launch
        with self.assertRaisesRegex(ValueError, 'original file grants'):
            self.host.episode(root)
        self.assertEqual(self.calls, [])
        self.assertEqual(json.loads(grants.read_bytes()), changed)

    def test_retiring_an_earlier_attempt_does_not_collide_with_a_retained_attempt(self):
        for role in ('numerical', 'comparison', 'feedback'):
            with self.subTest(role=role):
                root = self.prepare('retired-prefix-' + role)
                # Only a failed later attempt remains; its directory is not
                # scientific data and must not determine an ordinal by count.
                retained = root/'hosts'/(role+'-0002')
                retained.mkdir(parents=True)
                (retained/'startup.log').write_text('retained startup diagnostic')
                def launch(program, task, run, **options):
                    if run.name.startswith(role+'-'):
                        self.assertEqual(run.name, role+'-0003')
                    return self.launch(program, task, run, **options)
                self.host.launch = launch
                self.assertEqual(self.host.episode(root)['status'], 'feedback_ready')
                self.assertEqual((retained/'startup.log').read_text(), 'retained startup diagnostic')

    def test_delivered_report_is_usable_after_launcher_failure(self):
        root = self.prepare()
        original = self.host.launch
        def failing_exit(*args, **kwargs):
            original(*args, **kwargs)
            return 17
        self.host.launch = failing_exit
        self.assertEqual(self.host.episode(root)['status'], 'feedback_ready')
        self.assertEqual(self.calls, ['numerical', 'comparison', 'lattice'])

    def test_interruption_after_each_delivery_stops_dispatch_and_reuses_the_original(self):
        for role in ('numerical', 'comparison', 'lattice'):
            with self.subTest(role=role):
                self.calls.clear()
                root = self.prepare('interrupted-'+role)
                def launch(program, task, run, **options):
                    self.launch(program, task, run, **options)
                    current = 'lattice' if program == 'lattice-proposal' else run.name.split('-')[0]
                    return 130 if current == role else 0
                self.host.launch = launch
                result = self.host.episode(root, follow=False)
                self.assertEqual(result['status'], 'host_interrupted', result)
                self.assertTrue(result['delivery_available'])
                count = ('numerical', 'comparison', 'lattice').index(role)+1
                self.assertEqual(self.calls, ['numerical', 'comparison', 'lattice'][:count])
                self.host.launch = self.launch
                self.assertEqual(self.host.episode(root)['status'], 'feedback_ready')
                self.assertEqual(self.calls, ['numerical', 'comparison', 'lattice'])

    def test_interrupted_feedback_never_starts_another_numerical_episode(self):
        self.stop = False
        def launch(program, task, run, **options):
            self.launch(program, task, run, **options)
            return 130 if program == 'lattice-proposal' else 0
        self.host.launch = launch
        def study(root, candidate, question, checks, *, lattice_context):
            self.host.prepare(root, candidate, question, self.category, checks=checks,
                              lattice_context=lattice_context)
            return self.host.episode(root, follow=False)
        selected = {'proposal_run': str(self.author.run_root), 'revision': 'r0001',
                    'candidate_reference': self.candidate['reference'], 'checks': [str(self.check)]}
        result = research_loop.run_lattice_research(self.root/'halted-loop', launch=launch,
            candidate=selected, category_root=self.category, study=study, max_studies=2)
        self.assertEqual(result['status'], 'host_interrupted', result)
        self.assertEqual(len(result['studies']), 1)
        self.assertEqual(self.calls, ['numerical', 'comparison', 'lattice'])
        run = result['pending_episode']['feedback_run']
        self.assertEqual(study_handoff.read_lattice_decision(run)['action'], 'study')

    def test_initial_decision_survives_failure_but_respects_interruption(self):
        config = self.root/'runtime.json'
        config.write_text(json.dumps(self.runtime))
        for code in (17, 130):
            with self.subTest(code=code):
                output = self.root/('initial-'+str(code))
                def launch(program, task, run, **options):
                    worker = Worker(run, program, lattice_task=task)
                    self.addCleanup(worker.close)
                    worker.dispatch('lattice-proposal.decide', {
                        'action': 'stop', 'stop_kind': 'complete_episode',
                        'reason': 'The scoped research inquiry is concluded.',
                        'sources': ['inputs/brief.md']})
                    worker.checkpoint()
                    return code
                args = ['research-host', '--proposal-task', str(self.root/'task'),
                    '--category-root', str(self.category), '--runtime', str(config),
                    '--output', str(output), '--max-studies', '0']
                with patch('sys.argv', args), patch('builtins.print') as printed, \
                     patch.object(research_host.Host, 'launch_native', side_effect=launch):
                    status = research_host.main()
                result = json.loads(printed.call_args.args[0])
                self.assertEqual(result['status'], 'research_episode_completed' if code == 17 else 'host_interrupted')
                self.assertEqual(status, 0 if code == 17 else 1)
                receiving = json.loads((output/'proposal-run/continuation.json').read_bytes())
                self.assertEqual(study_handoff.read_lattice_decision(receiving['host'])['stop_kind'], 'complete_episode')

    def test_feedback_startup_failure_does_not_repeat_completed_roles(self):
        root = self.prepare()
        self.fail_role = 'lattice'
        result = self.host.episode(root)
        self.assertEqual(result['status'], 'stage_incomplete')
        self.fail_role = None
        self.assertEqual(self.host.episode(root)['status'], 'feedback_ready')
        self.assertEqual(self.calls, ['numerical', 'comparison', 'lattice', 'lattice'])

    def test_initial_and_feedback_worker_context_survives_failed_retry_startup(self):
        self.host = research_host.Host({**self.runtime, 'review_interval_seconds': .001}, launch=self.launch)
        for feedback in (False, True):
            with self.subTest(feedback=feedback):
                self.calls.clear()
                root = self.prepare('feedback-recovery') if feedback else self.root/'initial-recovery'
                attempts, original = [], {}
                def launch(program, task, run, **options):
                    if program != 'lattice-proposal':
                        return self.launch(program, task, run, **options)
                    attempts.append(run)
                    if len(attempts) in (2, 3):
                        run.mkdir(parents=True)
                        return 17
                    worker = Worker(run, program, lattice_task=task, lattice_context=options.get('resume'))
                    self.addCleanup(worker.close)
                    if len(attempts) == 1:
                        worker.dispatch('lattice-proposal.write', {'name': 'notes.md', 'text': 'Original unresolved question.'})
                        worker.checkpoint()
                        original['ledger'] = (run/'worker/ledger.json').read_bytes()
                        research_host.store(run/'turn.json', {'kind': 'error', 'code': 'TRANSPORT', 'retryable': True})
                        return 1
                    self.assertEqual(options.get('resume'), attempts[0])
                    restored = worker.dispatch('lattice-proposal.read', {'resource': 'drafts/notes.md'})
                    self.assertEqual(restored['text'], 'Original unresolved question.')
                    sources = worker.dispatch('lattice-proposal.describe', {})['decision_guidance']['required_sources']
                    worker.dispatch('lattice-proposal.decide', {'action': 'stop', 'stop_kind': 'complete_episode',
                        'reason': 'Receive the retained research without another scientific round.',
                        'sources': sources or ['inputs/brief.md']})
                    worker.checkpoint()
                    return 0
                def enter():
                    host = research_host.Host(self.host.runtime, launch=launch)
                    if feedback:
                        return host.episode(root)
                    return host.receive('lattice-proposal', self.root/'task', root,
                        lambda run: study_handoff.read_lattice_decision(run, task=self.root/'task'))[1]
                for count in (2, 3):
                    self.assertEqual(enter()['status'], 'stage_incomplete')
                    self.assertEqual(len(attempts), count)
                result = enter()
                self.assertEqual(result['status'], 'feedback_ready' if feedback else 'delivered', result)
                self.assertEqual(result['feedback_run' if feedback else 'host'], str(attempts[-1]))
                self.assertEqual((attempts[0]/'worker/ledger.json').read_bytes(), original['ledger'])
                self.assertEqual(len(attempts), 4)
                self.assertEqual(self.calls, ['numerical', 'comparison'] if feedback else [])

    def test_missing_file_context_is_not_replaced_with_an_older_conversation(self):
        root = self.prepare('lost-file-context')
        previous = root/'hosts/numerical-0001'
        research_host.store(previous/'native-session.json', {'session_id': 'older-context'})
        current = root/'hosts/numerical-0002'
        # turn/end is separate evidence that this invocation reached inference.
        research_host.store(current/'turn.json', {'kind': 'error', 'code': 'AUTH'})
        (root/'hosts/numerical-0003').mkdir()
        calls = []
        def launch(program, task, run, **options):
            calls.append(options.get('resume'))
            # The real adapter owns session validation; it cannot reconstruct
            # this missing receipt by choosing an older conversation.
            (options['resume']/'native-session.json').read_bytes()
            self.fail('The lost context must not start another model.')
        host = research_host.Host(self.runtime, launch=launch)
        self.assertEqual(host.episode(root, follow=False)['status'], 'stage_incomplete')
        self.assertEqual(calls, [current])

    def test_startup_only_attempt_does_not_override_a_saved_research_pause(self):
        root = self.prepare('paused-before-startup-failure')
        original = root/'hosts/numerical-0001'
        deadline = time.time() + 3600
        research_host.store(original/'native-session.json', {'session_id': 'original-context'})
        research_host.store(original/'pending.json', {'review_at': deadline, 'reason': 'Review the original job later.'})
        (root/'hosts/numerical-0002').mkdir()
        self.host.launch = lambda *a, **k: self.fail('A startup directory cannot shorten a research pause.')
        result = self.host._files_role(root, 'numerical', [], 'Continue the same research.')
        self.assertEqual(result['status'], 'research_pending')
        self.assertEqual(result['review_at'], deadline)
        self.assertEqual(result['host'], str(original))

    def test_pre_session_signal_does_not_displace_the_original_file_context(self):
        root = self.prepare('interrupted-startup')
        original = root/'hosts/numerical-0001'
        research_host.store(original/'native-session.json', {'session_id': 'original-context'})
        research_host.store(root/'hosts/numerical-0002/turn.json', {'kind': 'interrupted'})
        def launch(program, task, run, **options):
            self.assertEqual(options.get('resume'), original)
            return self.launch(program, task, run, **options)
        self.host.launch = launch
        result = self.host._files_role(root, 'numerical', list((root/'input').iterdir()), 'Continue original research.')
        self.assertEqual(result['status'], 'delivered')

    def test_changed_original_is_rejected_at_continuation(self):
        root = self.prepare()
        self.fail_role = 'comparison'
        self.host.episode(root)
        (root/'numerical/record.json').write_text('{"changed":true}')
        with self.assertRaisesRegex(ValueError, 'Changed research artifact'):
            self.host.episode(root)
        self.assertEqual(self.calls, ['numerical', 'comparison'])

    def test_mutable_progress_is_not_silently_promoted_to_completed_evidence(self):
        root = self.prepare()
        self.fail_role = 'comparison'
        self.host.episode(root)
        (root/'numerical/progress.json').write_text('{"running":true}')
        self.fail_role = None
        self.assertEqual(self.host.episode(root)['status'], 'feedback_ready')
        _, files, _ = lattice_task.read_task(root/'feedback-input')
        observations = json.loads(files['numerical-feedback.json'])['observations']
        self.assertEqual(set(observations), {'record.json'})

    def test_new_question_uses_original_blind_history_without_target_feedback(self):
        old = self.prepare()
        self.host.episode(old)
        new = self.prepare('second', history=[old])
        self.host.episode(new)
        grants = json.loads((new/'numerical-0001-grants.json').read_bytes())
        self.assertIn(str(old/'numerical'), grants['read_paths'])
        self.assertFalse(any('/comparison' in p or '/feedback' in p for p in grants['read_paths']))
        self.assertFalse((new/'numerical/state-copy.npz').exists())

    def test_comparison_can_read_original_history_without_copying_or_exposing_it_as_writable(self):
        old = self.prepare()
        self.host.episode(old)
        new = self.prepare('second', history=[old])
        self.host.episode(new)
        (self.root/'pool').mkdir()
        original = old/'numerical/record.json'
        before = original.read_bytes()

        def call(role, operation, **arguments):
            return subprocess.run([sys.executable, '-B', str(REPO/'integrations/dsh/research_files.py'),
                str(new/(role+'-0001-grants.json'))],
                input=json.dumps({'operation': operation, 'arguments': arguments}),
                text=True, capture_output=True, check=False)

        result = call('comparison', 'read', path=str(original))
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertEqual(json.loads(result.stdout)['result']['text'], before.decode())
        result = call('comparison', 'write', path=str(original), text='replacement')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('outside the selected file grants', result.stdout)
        self.assertEqual(original.read_bytes(), before)
        result = call('numerical', 'read', path=str(old/'comparison/assessment.md'))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('outside the selected file grants', result.stdout)
        self.assertFalse((new/'comparison/record-copy.json').exists())

    def test_comparison_inquiry_guidance_reaches_ordinary_role_without_numerical_exposure(self):
        for separate in (False, True):
            with self.subTest(separate_comparison_runtime=separate):
                prompts = {}
                def launch(program, task, run, **options):
                    if program == 'research-files':
                        prompts[run.name.split('-')[0]] = options['prompt']
                    return self.launch(program, task, run, **options)
                self.host = research_host.Host(self.runtime, launch=launch,
                    comparison_runtime=self.runtime if separate else None)
                root = self.prepare('inquiry-' + str(separate))
                self.assertEqual(self.host.episode(root)['status'], 'feedback_ready')
                guidance = study_handoff.COMPARISON_INQUIRY_GUIDANCE
                self.assertEqual(prompts['comparison'].count(guidance), 1)
                self.assertNotIn(guidance, prompts['numerical'])
                # Program-specific Worker instructions must not be substituted
                # for the ordinary-file role's own tools and report delivery.
                self.assertNotIn(study_handoff.COMPARISON_BRIEF, prompts['comparison'])
                self.assertEqual(set(prompts), {'numerical', 'comparison'})
                before = list(self.calls)
                self.host.episode(root)
                self.assertEqual(self.calls, before)

    def test_selected_owner_scope_reaches_real_episode_comparison_and_feedback(self):
        from autotqft.realization import research_investment, research_scope, research_catalogue
        from autotqft.lattice import catalogue
        from autotqft.realization.research_investment_test import SCOPE
        manifest, files, _ = lattice_task.read_task(self.root/'task')
        owner_task = self.root/'owner-lattice-task'
        lattice_task.freeze_task(owner_task, role='lattice_proposer', files={
            e['name']: (e['kind'], b'OWNER_SCOPE_ONLY: original selected research.\n'
                        if e['kind'] == 'brief' else files.selected(e['name']))
            for e in manifest['files']})
        prior = research_catalogue.document(b'HANDOFF_TARGET_ONLY: a different task interpretation.',
            kind='assessment', title='Selected prior result', source='prior-task', resource='report.txt',
            scope={'question':'original finite inquiry'}, authority='author_interpretation')
        db = self.root/'knowledge.sqlite'
        catalogue.ingest(db, [prior], coverage={'selection':'one prior report'})
        snapshot = self.root/'handoff.json'
        snapshot.write_text(catalogue.encoded(catalogue.snapshot(db)))
        owner = research_scope.prepare(self.root/'owner-input', lattice_task=owner_task,
            handoffs=[{'purpose':'HANDOFF_TARGET_ONLY: inspect prior applicability.', 'catalogue':snapshot}])
        program = research_investment.Program.create(self.root/'control', owner='owner', purpose='Research.')
        episode = self.prepare('owner-bound-episode')
        selected = program.request('numerical-episode', episode, purpose='Original finite question.',
                                   owner_task=owner.root)
        program.accept([selected['request']], scope=SCOPE, reason='Explicit original inquiry.')
        prompts = {}
        def launch(program_name, task, run, **options):
            if program_name == 'research-files':
                prompts[run.name.split('-')[0]] = options['prompt']
                grants = json.loads(task.read_bytes())
                self.assertNotIn('HANDOFF_TARGET_ONLY', options['prompt'])
                self.assertNotIn(str(snapshot), grants['read_paths'])
                self.assertNotIn(str(owner.root), grants['read_paths'])
            return self.launch(program_name, task, run, **options)
        host = research_host.Host(self.runtime, launch=launch)
        self.assertEqual(program.dispatch(selected['request'], host)['status'], 'feedback_ready')
        self.assertNotIn('OWNER_SCOPE_ONLY', prompts['numerical'])
        self.assertIn('OWNER_SCOPE_ONLY', prompts['comparison'])
        self.assertEqual(self.calls, ['numerical', 'comparison', 'lattice'])
        original = (episode/'numerical-report.json').read_bytes()
        cold = research_host.Host(self.runtime, launch=launch)
        self.assertEqual(cold.episode(episode)['status'], 'feedback_ready')
        self.assertEqual(cold.owner_input.manifest.raw, owner.manifest.raw)
        self.assertEqual(self.calls, ['numerical', 'comparison', 'lattice'])
        self.assertEqual((episode/'numerical-report.json').read_bytes(), original)

    def test_supplied_target_reaches_comparison_and_feedback_after_host_restart(self):
        from autotqft.realization import research_scope
        target = self.root/'physical.json'
        raw = json.dumps({'target': 'TARGET_CONTEXT spin theory', 'source': 'Independent hypothesis',
            'physical_scope': {'type': 'fermionic_super_modular'},
            'predictions': {'torus_ground_space': {'genus': 1, 'spin_convention': '00 is NS-NS',
                'sectors': {'00': {'dimensions': {'even': 2}}}}}}).encode()
        target.write_bytes(raw)
        task = self.root/'physical-task'
        lattice_task.prepare_lattice_task(task, target=target, brief=self.root/'brief.md')
        owner = research_scope.prepare(self.root/'owner', lattice_task=task)
        author = Worker(self.root/'physical-author', 'lattice-proposal', task)
        self.addCleanup(author.close)
        self.propose_fermion_model(author)
        proposal = study_handoff.reopen_proposal(author.run_root, 'r0001', target)
        self.host.owner_input = owner
        episode = self.host.prepare(self.root/'episode', proposal, None, target)

        def launch(program, task, run, **options):
            if program == 'research-files':
                paths = [Path(p) for p in json.loads(task.read_bytes())['read_paths']]
                has_target = any(p.is_file() and p.read_bytes() == raw for p in paths)
                self.assertEqual(has_target, run.name.startswith('comparison-'))
                if run.name.startswith('numerical-'):
                    for private in (target, owner.root, author.run_root):
                        self.assertFalse(any(private.is_relative_to(p) for p in paths))
            else:
                _, files, _ = lattice_task.read_task(task)
                self.assertEqual(files['target.json'], raw)
                self.assertNotIn('category.json', files)
            return self.launch(program, task, run, **options)

        cold = research_host.Host(self.runtime, launch=launch)
        cold.owner_input = research_scope.read(owner.root, expected=owner.reference)
        self.assertEqual(cold.episode(episode)['status'], 'feedback_ready')
        self.assertEqual(self.calls, ['numerical', 'comparison', 'lattice'])

    def test_conflicting_bound_owner_target_is_rejected_before_numerical_launch(self):
        from autotqft.realization import research_investment, research_scope
        from autotqft.realization.research_investment_test import SCOPE
        other = self.root/'different-owner-target'
        lattice_task.freeze_task(other, role='lattice_proposer', files={
            'brief.md': ('brief', b'A different target.\n'),
            'category.json': ('category', b'{"fixture":"different original; no proof claim"}')})
        owner = research_scope.prepare(self.root/'different-owner', lattice_task=other)
        program = research_investment.Program.create(self.root/'control', owner='owner', purpose='Research.')
        episode = self.prepare('mismatched-episode')
        selected = program.request('numerical-episode', episode, purpose='Original finite question.',
                                   owner_task=owner.root)
        program.accept([selected['request']], scope=SCOPE, reason='Transport mismatch control.')
        with self.assertRaisesRegex(ValueError, 'owner-selected original target'):
            program.dispatch(selected['request'], self.host, follow=False)
        self.assertEqual(self.calls, [])
        self.assertFalse((episode/'hosts').exists())

    def test_same_decision_loop_consumes_scientific_feedback_and_stops(self):
        selected = {'proposal_run': str(self.author.run_root), 'revision': 'r0001',
                    'candidate_reference': self.candidate['reference'], 'checks': [str(self.check)]}
        def study(root, candidate, question, checks, *, lattice_context):
            self.host.prepare(root, candidate, question, self.category, checks=checks,
                              lattice_context=lattice_context)
            return self.host.episode(root)
        result = research_loop.run_lattice_research(self.root/'routing', launch=self.launch,
            candidate=selected, category_root=self.category, study=study, max_studies=1)
        self.assertEqual(result['status'], 'stopped_by_proposer', result)
        self.assertEqual(len(result['studies']), 1)
        self.assertEqual(self.calls, ['numerical', 'comparison', 'lattice'])

    def test_current_lattice_context_cross_the_episode_without_entering_numerics(self):
        settings = {'access.json': ('research_policy', b'{"literature_access":"disabled"}'),
                    'preference.txt': ('research_preference', b'microscopic')}
        original = self.candidate['physical']
        task = self.root/'current-task'
        lattice_task.freeze_task(task, role='lattice_proposer', files=study_handoff.candidate_inputs(
            candidate=self.candidate, checks=[self.check], context=settings))
        author = Worker(self.root/'current-author', 'lattice-proposal', task)
        self.addCleanup(author.close)
        description = author.dispatch('lattice-proposal.describe', {})
        author.dispatch('lattice-proposal.decide', {'action': 'study', 'candidate': candidate_ref(author, 'previous'),
            'reason': 'Study the same physical model under the current research settings.',
            'sources': description['decision_guidance']['required_sources']})
        author.checkpoint()

        def launch(program, task, run, **options):
            if program == 'lattice-proposal':
                manifest, files, _ = lattice_task.read_task(task)
                self.assertEqual(lattice_task.research_policy(manifest, files), {'literature_access': 'disabled'})
                self.assertEqual(lattice_task.research_preference(manifest, files), 'microscopic')
            else:
                grants = json.loads(task.read_bytes())
                self.assertFalse(any(Path(p).name in settings for p in grants['read_paths']))
                if run.name.startswith('numerical'):
                    self.assertFalse(any('lattice-context' in Path(p).parts for p in grants['read_paths']))
            return self.launch(program, task, run, **options)

        def study(root, candidate, question, checks, *, lattice_context):
            expected = {'category.json': self.candidate['context']['category.json'], **settings}
            self.assertEqual({name: (kind, materials.data(raw)) for name, (kind, raw) in lattice_context.items()}, expected)
            self.host.prepare(root, candidate, question, self.category, checks=checks,
                              lattice_context=lattice_context)
            selection = json.loads((root/'episode.json').read_bytes())
            for name, ref in selection['lattice_context'].items():
                self.assertEqual(research_host.checked_file(ref).read_bytes(), expected[name][1])
                self.assertEqual(Path(ref['file']).parent, root/'lattice-context')
            # A fresh host consumes only the episode's bound settings.
            cold = research_host.Host(json.loads((root/'runtime.json').read_bytes()), launch=launch)
            return cold.episode(root)

        result = research_loop.run_lattice_research(self.root/'settings-loop', launch=launch,
            research_run=author.run_root, category_root=self.category, study=study, max_studies=1,
            candidate={'proposal_run': str(self.author.run_root), 'revision': 'r0001',
                       'candidate_reference': self.candidate['reference'], 'checks': [str(self.check)]})
        self.assertEqual(result['status'], 'stopped_by_proposer', result)
        self.assertEqual(self.calls, ['numerical', 'comparison', 'lattice'])
        episode = self.root/'settings-loop/study-0001'
        self.assertEqual(json.loads((episode/'input/model.json').read_bytes()), original)
        self.assertEqual(sorted(p.name for p in (episode/'input').iterdir()),
                         ['model.json', 'physical_conditions.json', 'question.json'])

    def test_current_interpretation_and_catalogue_survive_unchanged_candidate_study(self):
        from autotqft.lattice import catalogue
        from autotqft.realization import research_catalogue
        prediction = lattice_task.json_text({**self.old_interpretation,
            'profile': 'fixture-current-profile', 'status': 'unresolved'}).encode()
        row = research_catalogue.document(b'An earlier failed route is not a no-go.',
            kind='research', title='Independent research material', source='transport-control',
            resource='note.txt', scope={'claim': 'transport only'}, authority='author_hypothesis')
        db = self.root/'research.sqlite'
        catalogue.ingest(db, [row], coverage={'selection': 'one independent record'})
        name, kind, raw = research_catalogue.task_resource(catalogue.snapshot(db))
        context = {'interpretation.json': ('physical_interpretation', prediction), name: (kind, raw)}
        files = study_handoff.candidate_inputs(candidate=self.candidate, checks=[self.check], context=context)
        task = self.root/'current-scientific-task'
        lattice_task.freeze_task(task, role='lattice_proposer', files=files)
        author = Worker(self.root/'current-scientific-author', 'lattice-proposal', task)
        self.addCleanup(author.close)
        sources = author.dispatch('lattice-proposal.describe', {})['decision_guidance']['required_sources']
        author.dispatch('lattice-proposal.decide', {'action': 'study',
            'candidate': candidate_ref(author, 'previous'), 'sources': sources,
            'reason': 'Use selected current context without changing the physical candidate.'})
        author.checkpoint()
        observed = []

        def launch(program, task, run, **options):
            if program == 'research-files':
                exposed = [Path(p) for p in json.loads(task.read_bytes())['read_paths']]
                contents = [p.read_bytes() for p in exposed if p.is_file()]
                if run.name.startswith('numerical'):
                    self.assertNotIn(prediction, contents)
                    self.assertNotIn(raw, contents)
                else:
                    self.assertIn(prediction, contents)
                    self.assertNotIn(lattice_task.json_text(self.old_interpretation).encode(), contents)
                    self.assertNotIn(raw, contents)
                    observed.append('comparison')
            else:
                manifest, inputs, _ = lattice_task.read_task(task)
                active = {e['name']: e['kind'] for e in manifest['files']}
                self.assertEqual(inputs['interpretation.json'], prediction)
                self.assertEqual(active[name], 'research_catalogue')
                self.assertEqual(inputs[name], raw)
                self.assertIn(lattice_task.json_text(self.old_interpretation).encode(),
                              [inputs[n] for n,k in active.items() if k == 'reference'])
                worker = Worker(self.root/'catalogue-feedback-control', 'lattice-proposal', task)
                query = worker.dispatch('lattice-proposal.catalogue',
                                        {'resource': 'inputs/'+name, 'query': 'failed'})
                self.assertEqual(query['total'], 1)
                worker.close()
                observed.append('feedback')
            return self.launch(program, task, run, **options)

        def study(root, candidate, question, checks, *, lattice_context):
            self.host.prepare(root, candidate, question, self.category, checks=checks,
                              lattice_context=lattice_context)
            cold = research_host.Host(json.loads((root/'runtime.json').read_bytes()), launch=launch)
            return cold.episode(root)

        result = research_loop.run_lattice_research(self.root/'current-scientific-loop',
            launch=launch, research_run=author.run_root, category_root=self.category,
            study=study, max_studies=1,
            candidate={'proposal_run': str(self.author.run_root), 'revision': 'r0001',
                       'candidate_reference': self.candidate['reference'], 'checks': [str(self.check)]})
        self.assertEqual(result['status'], 'stopped_by_proposer', result)
        self.assertEqual(observed, ['comparison', 'feedback'])
        episode = self.root/'current-scientific-loop/study-0001'
        self.assertEqual(json.loads((episode/'episode.json').read_bytes())['candidate'], self.candidate['reference'])
        self.assertEqual(json.loads((episode/'input/model.json').read_bytes()), self.candidate['physical'])

    def test_context_rejects_changed_category_or_interpretation_subject_before_preparation(self):
        bad_prediction = {**self.old_interpretation,
                          'retained_result_reference': {'sha256': '3'*64, 'byte_count': 1}}
        for name, context in [
            ('category', {'category.json': ('category', b'{"different":"target"}')}),
            ('interpretation', {'interpretation.json': ('physical_interpretation', lattice_task.json_text(bad_prediction).encode())}),
            ('presentation', {'interpretation.json': ('physical_interpretation', lattice_task.json_text({
                **self.old_interpretation, 'complete_presentation_reference': {'sha256': '4'*64, 'byte_count': 1}}).encode())}),
            ('role', {'note.txt': ('numerical_evidence', b'not standing research context')})]:
            with self.subTest(name=name), self.assertRaises(ValueError):
                self.prepare('rejected-'+name, lattice_context=context)
            self.assertFalse((self.root/('rejected-'+name)).exists())
        self.assertEqual(self.calls, [])

    def test_retained_settings_only_episode_keeps_its_original_target_context(self):
        root = self.prepare(lattice_context={
            'policy.json': ('research_policy', b'{"literature_access":"disabled"}')})
        path = root/'episode.json'
        selection = json.loads(path.read_bytes())
        selection['lattice_settings'] = selection.pop('lattice_context')
        path.write_text(lattice_task.json_text(selection))
        self.assertEqual(self.host.episode(root)['status'], 'feedback_ready')
        manifest, inputs, _ = lattice_task.read_task(root/'feedback-input')
        self.assertEqual(json.loads(inputs['interpretation.json']), self.old_interpretation)
        self.assertEqual(lattice_task.research_policy(manifest, inputs), {'literature_access': 'disabled'})

    def test_episode_settings_preserve_defaults_and_detect_changed_originals(self):
        for name, settings in [('default', {}), ('inherited', None),
                               ('changed', {'policy.json': ('research_policy', b'{"literature_access":"disabled"}')})]:
            with self.subTest(name=name):
                root = self.prepare(name, lattice_context=settings)
                if name == 'changed':
                    (root/'lattice-context/policy.json').write_text('{"literature_access":"enabled"}')
                    with self.assertRaisesRegex(ValueError, 'Changed research artifact'):
                        self.host.episode(root)
                    self.assertFalse((root/'feedback-input').exists())
                else:
                    self.assertEqual(json.loads((root/'episode.json').read_bytes())['lattice_context'], settings)
                    self.assertEqual(self.host.episode(root)['status'], 'feedback_ready')
    def test_failed_preparation_retains_diagnostics_and_reenters_original_episode(self):
        self.stop = False
        first = self.prepare('completed-original')
        received = self.host.episode(first)
        original = {p: p.read_bytes() for p in first.rglob('*') if p.is_file()}
        selected = {'candidate_root': str(first/'candidate'), 'revision': 'r0001',
                    'candidate_reference': self.candidate['reference'], 'checks': [str(self.check)]}
        # Research workspaces may exceed the Unix socket address-length limit.
        workspace = self.root/('long-workspace-' + 'x' * 108)
        for mode in ('connection_refused', 'command_failed', 'reply_lost'):
            with self.subTest(mode=mode):
                destination = workspace/mode
                prepared, attempts = [], []
                def study(root, candidate, question, checks, *, lattice_context):
                    prepared.append(self.host.prepare(root, candidate, question, self.category,
                                                     checks=checks, history=[first],
                                                     lattice_context=lattice_context))
                    attempts.append(1)
                    if mode == 'connection_refused':
                        # A real refused local connection, independent of network/firewall policy.
                        command = [sys.executable, '-c',
                            'import socket;endpoint=socket.socket(socket.AF_UNIX);'
                            'endpoint.bind("refused.sock");'
                            'socket.socket(socket.AF_UNIX).connect("refused.sock")']
                        subprocess.run(command, cwd=root, capture_output=True, check=True)
                    elif mode == 'command_failed':
                        subprocess.run([sys.executable, '-c',
                            "import sys;sys.stderr.write('preparation destination is read-only');sys.exit(17)"],
                            capture_output=True, check=True)
                    else:
                        # The original effect exists even though the caller loses its reply.
                        subprocess.run([sys.executable, '-c',
                            "from pathlib import Path;import sys,time;"
                            "Path(sys.argv[1]).write_text('accepted once');time.sleep(10)",
                            str(root/'accepted-operation')], capture_output=True, check=True, timeout=1)
                    self.fail('The actual failed command must return through receiving.')
                before_calls = list(self.calls)
                result = research_loop.run_lattice_research(destination, launch=self.launch,
                    research_run=received['feedback_run'], candidate=selected, category_root=self.category,
                    study=study, max_studies=1)
                self.assertEqual(result['status'], 'stage_incomplete', result)
                self.assertEqual(result['stage'], 'numerical_episode')
                self.assertEqual(result['decision']['action'], 'study')
                self.assertEqual(result['studies'], [])
                self.assertEqual(attempts, [1])
                self.assertEqual(self.calls, before_calls)
                if mode == 'reply_lost':
                    self.assertEqual(result['error_type'], 'TimeoutExpired')
                    self.assertEqual(result['timeout_seconds'], 1)
                    self.assertIn('unknown', result['error_message'])
                    self.assertEqual((prepared[0]/'accepted-operation').read_text(), 'accepted once')
                else:
                    self.assertEqual(result['exit_code'], 17 if mode == 'command_failed' else 1)
                    self.assertIn('read-only' if mode == 'command_failed' else 'ConnectionRefusedError',
                                  result['error_message'])
                # Explicitly inspect and reuse the prepared unit; do not call study() again.
                pending = json.loads((prepared[0]/'episode.json').read_bytes())
                self.assertEqual(pending['history'], [str(first)])
                self.assertEqual(self.host.episode(prepared[0])['status'], 'feedback_ready')
                self.assertEqual(self.calls[len(before_calls):], ['numerical', 'comparison', 'lattice'])
                self.assertEqual(attempts, [1])
                self.assertEqual({p: p.read_bytes() for p in original}, original)

    def test_file_host_cli_keeps_the_decision_when_no_study_is_allocated(self):
        self.author.dispatch('lattice-proposal.decide', {
            'action': 'study', 'candidate': candidate_ref(self.author, 'r0001'),
            'reason': 'A finite physical question, independent of this invocation allocation.',
            'sources': ['inputs/brief.md']})
        self.author.checkpoint()
        config = self.root/'runtime.json'
        config.write_text(json.dumps(self.runtime))
        args = ['research_loop', '--research-run', str(self.author.run_root),
                '--category-root', str(self.category), '--runtime', str(config),
                '--output', str(self.root/'default'), '--max-studies', '0']
        with patch('sys.argv', args), patch('builtins.print'), \
             patch.object(research_host.Host, 'launch_native', side_effect=AssertionError('No allocation')):
            self.assertEqual(research_host.main(), 0)
        result = json.loads((self.root/'default/research/result.json').read_bytes())
        self.assertEqual(result['status'], 'study_limit_reached')
        self.assertEqual(result['decision']['action'], 'study')

    def test_continuation_decision_at_limit_is_preserved_without_new_solve(self):
        self.stop = False
        root = self.prepare()
        result = self.host.episode(root)
        selected = {'candidate_root': str(root/'candidate'), 'revision': 'r0001',
                    'candidate_reference': self.candidate['reference'], 'checks': [str(self.check)]}
        with patch.object(study_handoff, 'reopen_proposal', side_effect=AssertionError('No producer reconstruction')):
            routed = research_loop.run_lattice_research(self.root/'continued', launch=self.launch,
                research_run=result['feedback_run'], candidate=selected, category_root=self.category,
                study=lambda *_: self.fail('Study allocation exhausted'), max_studies=0)
        self.assertEqual(routed['status'], 'study_limit_reached', routed)
        self.assertEqual(routed['decision']['action'], 'study')
        self.assertEqual(self.calls, ['numerical', 'comparison', 'lattice'])

    def test_cli_continuation_preserves_earlier_blind_observations(self):
        first = self.prepare('first')
        self.host.episode(first)
        second = self.prepare('second', history=[first])
        self.stop = False
        self.host.episode(second)
        config = self.root/'runtime.json'
        config.write_text(json.dumps(self.runtime))
        output = self.root/'continued'
        args = ['research_loop', '--continue-episode', str(second),
                '--category-root', str(self.category), '--runtime', str(config),
                '--output', str(output), '--max-studies', '1']
        self.stop = True
        with patch('sys.argv', args), patch('builtins.print'), \
             patch.object(research_host.Host, 'launch_native', side_effect=self.launch):
            self.assertEqual(research_host.main(), 0)
        third = output/'research/study-0001'
        selected = json.loads((third/'episode.json').read_bytes())
        self.assertEqual(selected['history'], [str(first), str(second)])
        reads = json.loads((third/'numerical-0001-grants.json').read_bytes())['read_paths']
        self.assertIn(str(first/'numerical'), reads)
        self.assertIn(str(second/'numerical'), reads)
        self.assertFalse(any('/comparison' in p or '/feedback' in p for p in reads))
        self.assertEqual(self.calls, ['numerical', 'comparison', 'lattice'] * 3)

    def test_cli_continues_capped_decision_with_history_and_no_repeated_study(self):
        first = self.prepare('first')
        self.stop = False
        dispatch = Worker.dispatch
        def sparse_question(worker, operation, arguments):
            if operation == 'lattice-proposal.decide' and arguments['action'] == 'study':
                arguments = dict(arguments)
                if self.calls.count('lattice') == 1:
                    arguments['numerical_research'] = {
                        'question': 'Resolve a distinct finite-size uncertainty.',
                        'resources': {'scope.txt': {'kind': 'reference',
                            'text': 'Keep the same finite physical question; no target answer.'}},
                        'target_answers': 'not_supplied'}
                else:
                    arguments.pop('numerical_research', None)
            return dispatch(worker, operation, arguments)
        def launch(*args, **kwargs):
            with patch.object(Worker, 'dispatch', sparse_question):
                return self.launch(*args, **kwargs)
        self.host.launch = launch
        self.host.episode(first)
        config = self.root/'runtime.json'
        config.write_text(json.dumps(self.runtime))
        common = ['--category-root', str(self.category), '--runtime', str(config)]
        capped = self.root/'capped'
        args = ['research-host', '--continue-episode', str(first), *common,
                '--output', str(capped), '--max-studies', '1']
        with patch('sys.argv', args), patch('builtins.print'), \
             patch.object(research_host.Host, 'launch_native', side_effect=launch):
            self.assertEqual(research_host.main(), 0)
        second = capped/'research/study-0001'
        result = json.loads((capped/'research/result.json').read_bytes())
        self.assertEqual(result['status'], 'study_limit_reached')
        question = json.loads((second/'input/question.json').read_bytes())
        self.assertEqual(question['question'], 'Resolve a distinct finite-size uncertainty.')
        self.assertIn('scope.txt', question['resources'])
        self.assertIsNone(result['decision'].get('numerical_research'))
        self.assertEqual(result['numerical_research'], question)
        subject = study_handoff.numerical_subject(self.candidate['record'])
        self.assertEqual(result['numerical_research_subject'], subject)
        # Existing pre-merge output can recover the scope from the original
        # bound episode even though its latest decision omits the question.
        retained = self.root/'retained-caller'
        (retained/'research').mkdir(parents=True)
        older = dict(result); older.pop('numerical_research_subject')
        (retained/'research/result.json').write_text(json.dumps(older))
        shutil.copyfile(capped/'request.json', retained/'request.json')
        restored = research_host.continue_research(retained)
        self.assertEqual(restored['question'], question)
        self.assertEqual(restored['question_subject'], subject)
        older['numerical_research'] = {**question, 'question': 'An unbound question from another inquiry.'}
        (retained/'research/result.json').write_text(json.dumps(older))
        with self.assertRaisesRegex(ValueError, 'no physical-subject binding'):
            research_host.continue_research(retained)
        original = {p: p.read_bytes() for p in [capped/'research/result.json',
                    first/'numerical-report.json', second/'numerical-report.json']}
        # A zero-work re-entry preserves the same decision and history; it does
        # not reset the inquiry or authorize another calculation.
        waiting = self.root/'waiting'
        args = ['research-host', '--continue-research', str(capped), *common,
                '--output', str(waiting), '--max-studies', '0']
        with patch('sys.argv', args), patch('builtins.print'), \
             patch.object(research_host.Host, 'launch_native', side_effect=launch):
            self.assertEqual(research_host.main(), 0)
        self.assertEqual(self.calls, ['numerical', 'comparison', 'lattice'] * 2)
        self.assertEqual(json.loads((waiting/'research/result.json').read_bytes())['numerical_research'],
                         question)
        self.stop = True
        resumed = self.root/'resumed'
        args = ['research-host', '--continue-research', str(waiting), *common,
                '--output', str(resumed), '--max-studies', '1']
        with patch('sys.argv', args), patch('builtins.print'), \
             patch.object(research_host.Host, 'launch_native', side_effect=launch):
            self.assertEqual(research_host.main(), 0)
        third = resumed/'research/study-0001'
        self.assertEqual(json.loads((third/'input/question.json').read_bytes()), question)
        self.assertEqual(json.loads((third/'episode.json').read_bytes())['history'],
                         [str(first), str(second)])
        self.assertEqual(self.calls, ['numerical', 'comparison', 'lattice'] * 3)
        self.assertEqual({p: p.read_bytes() for p in original}, original)
        reads = json.loads((third/'numerical-0001-grants.json').read_bytes())['read_paths']
        self.assertTrue(all(str(p/'numerical') in reads for p in (first, second)))
        self.assertFalse(any('/comparison' in p or '/feedback' in p for p in reads))
        self.assertEqual(json.loads((resumed/'research/result.json').read_bytes())['status'],
                         'stopped_by_proposer')

    def test_episode_continuation_keeps_question_when_feedback_omits_it(self):
        general = {'question': 'Resolve this retained finite-size uncertainty.',
                   'resources': {'scope.txt': {'kind': 'reference', 'text': 'Original finite scope.'}},
                   'selection_context': 'target_aware_lattice_proposer', 'target_answers': 'not_supplied'}
        directed = {**general, 'question': 'Qualify finite DMRG against matched small ED, then '
                                          'prepare, refine and measure informative MPS states.'}
        dispatch = Worker.dispatch
        def without_question(worker, operation, arguments):
            if operation == 'lattice-proposal.decide':
                arguments = {k: v for k, v in arguments.items() if k != 'numerical_research'}
            return dispatch(worker, operation, arguments)
        config = self.root/'runtime.json'; config.write_text(json.dumps(self.runtime))
        for name, supplied in [('default', None), ('general', general), ('directed', directed)]:
            with self.subTest(name=name):
                self.calls = []
                first = self.host.prepare(self.root/name, self.candidate, supplied,
                                          self.category, checks=[self.check])
                question = json.loads((first/'input/question.json').read_bytes())
                self.assertEqual(question, research_host.QUESTION if supplied is None else supplied)
                received = []
                def launch(program, task, run, **options):
                    if program == 'research-files' and run.name.startswith('numerical-'):
                        grants = json.loads(task.read_bytes())
                        path = next(Path(p) for p in grants['read_paths'] if Path(p).name == 'question.json')
                        received.append(json.loads(path.read_bytes()))
                    return self.launch(program, task, run, **options)
                self.host.launch = launch
                self.stop = False
                output = self.root/('continued-' + name)
                args = ['research-host', '--continue-episode', str(first), '--category-root', str(self.category),
                        '--runtime', str(config), '--output', str(output), '--max-studies', '1']
                with patch.object(Worker, 'dispatch', without_question):
                    self.host.episode(first)
                    self.stop = True
                    # A new default never rewrites a retained inquiry's conditions.
                    with patch.object(research_host, 'QUESTION', {**general, 'question': 'Changed default.'}), \
                         patch('sys.argv', args), patch('builtins.print'), \
                         patch.object(research_host.Host, 'launch_native', side_effect=launch):
                        self.assertEqual(research_host.main(), 0)
                self.assertEqual(json.loads((output/'research/study-0001/input/question.json').read_bytes()), question)
                self.assertEqual(received, [question, question])
                self.assertEqual(self.calls, ['numerical', 'comparison', 'lattice'] * 2)

    def test_retained_question_yields_to_explicit_choice_and_changed_physical_subject(self):
        question = {'question': 'The earlier selected uncertainty.', 'resources': {},
                    'target_answers': 'not_supplied'}
        subject = study_handoff.numerical_subject(self.candidate['record'])
        first = self.prepare('question-source'); self.stop = False
        self.host.episode(first)
        selected = {'candidate_root': str(first/'candidate'), 'candidate_reference': self.candidate['reference'],
                    'revision': 'r0001', 'checks': [str(self.check)]}
        received = []
        def study(_directory, _candidate, current, _checks, **_options):
            received.append(current)
            return {'status': 'research_pending'}
        no_launch = lambda *_: self.fail('Reuse selected evidence without another research/check launch.')
        result = research_loop.run_lattice_research(self.root/'replacement', launch=no_launch,
            research_run=first/'hosts/feedback-0001', candidate=selected, category_root=self.category,
            question=question, question_subject=subject, study=study, max_studies=1)
        self.assertEqual(result['status'], 'research_pending')
        self.assertEqual(received[-1]['question'], 'Resolve a distinct finite-size uncertainty.')

        for name in ('hamiltonian', 'conditions', 'unspecified-conditions'):
            with self.subTest(changed=name):
                model = json.loads((REPO/'harness/contracts/examples/lattice-v2/square-fermion.json').read_text())
                if name == 'hamiltonian': model['terms'] = []
                self.author.dispatch('lattice-proposal.write', {'name': name+'.json', 'text': json.dumps(model)})
                self.author.dispatch('lattice-proposal.write', {'name': 'changed-conditions.json',
                    'text': json.dumps({'charges': [{'sum': {'F': 'n'}, 'value': 3 if name == 'conditions' else 2}]})})
                choice = {'model': name+'.json', 'source': 'source.md',
                          'assembly_notes': ['Changed physical subject; transport control only.']}
                if name != 'unspecified-conditions': choice['physical_conditions'] = 'changed-conditions.json'
                record = self.author.dispatch('lattice-proposal.propose', choice)
                self.assertEqual(record['status'], 'definition_valid_proposal')
                self.author.checkpoint()
                report = json.loads(self.check.read_text())
                report['subject'] = {key: record[key] for key in ('model_binding', 'source_binding')}
                check = self.root/(name+'-check.json'); check.write_text(json.dumps(report))
                selected = {'proposal_run': str(self.author.run_root), 'revision': record['revision'],
                    'candidate_reference': {'resource': 'revisions/'+record['revision']+'/record.json',
                        **lattice_task.binding(self.author.lattice_session.resources[
                            'revisions/'+record['revision']+'/record.json'])}, 'checks': [str(check)]}
                result = research_loop.run_lattice_research(self.root/('changed-'+name), launch=no_launch,
                    candidate=selected, category_root=self.category, question=question,
                    question_subject=subject, study=study, max_studies=1)
                self.assertEqual(result['status'], 'research_pending', result)
                self.assertIsNone(received[-1])

    def test_initial_candidate_handoff_keeps_question_without_launching_a_study(self):
        question = {'question': 'Retain the selected question while the caller obtains category input.',
                    'resources': {}, 'target_answers': 'not_supplied'}
        self.author.dispatch('lattice-proposal.decide', {
            'action': 'study', 'candidate': candidate_ref(self.author, 'r0001'),
            'reason': 'Explicit study intent; no physical result.', 'numerical_research': question,
            'sources': ['inputs/brief.md', *self.author.dispatch('lattice-proposal.describe', {})[
                'decision_guidance']['required_sources']]})
        self.author.checkpoint()
        result = research_loop.run_lattice_research(self.root/'initial-handoff',
            candidate={'proposal_run': str(self.author.run_root), 'revision': 'r0001'},
            launch=lambda *_: self.fail('No study is authorized by this partial handoff.'))
        self.assertEqual(result['status'], 'candidate_response')
        self.assertEqual(result['numerical_research']['question'], question['question'])
        self.assertEqual(result['numerical_research_subject'], study_handoff.numerical_subject(self.candidate['record']))

    def test_caller_continuation_refuses_pending_work_and_changed_target(self):
        root = self.root/'routing'
        (root/'research').mkdir(parents=True)
        (root/'request.json').write_text(json.dumps({'history': [], 'category_root': str(self.category)}))
        outcome = {'status': 'research_pending', 'research_run': str(self.author.run_root),
                   'candidate': None, 'studies': []}
        (root/'research/result.json').write_text(json.dumps(outcome))
        with self.assertRaisesRegex(ValueError, 'original episode'):
            research_host.continue_research(root)
        outcome['status'] = 'study_limit_reached'
        (root/'research/result.json').write_text(json.dumps(outcome))
        config = self.root/'runtime.json'
        config.write_text(json.dumps(self.runtime))
        other = self.root/'other-category'
        other.mkdir()
        args = ['research-host', '--continue-research', str(root),
                '--category-root', str(other), '--runtime', str(config),
                '--output', str(self.root/'refused'), '--max-studies', '1']
        with patch('sys.argv', args), self.assertRaisesRegex(ValueError, 'original target'):
            research_host.main()
        self.assertEqual(self.calls, [])

    def test_cli_requires_explicit_reentry_after_inference_retry_exhaustion(self):
        root = self.prepare()
        failures = []
        def unavailable(program, task, run, **options):
            run.mkdir()
            (run/'turn.json').write_text(json.dumps(
                {'kind': 'error', 'code': 'SERVER', 'retryable': True}))
            failures.append(run)
            return 1
        self.host.launch = unavailable
        self.host.review_seconds = .001
        stopped = self.host.episode(root)
        self.assertEqual(stopped['status'], 'host_unavailable')
        self.assertEqual(len(failures), 6)
        config = self.root/'runtime.json'
        config.write_text(json.dumps(self.runtime))
        for reset in [False, True]:
            output = self.root/('continued-'+str(reset))
            args = ['research-host', '--continue-episode', str(root),
                    '--category-root', str(self.category), '--runtime', str(config),
                    '--output', str(output), '--max-studies', '0']
            if reset:
                args.append('--retry-inference')
            with patch('sys.argv', args), patch('builtins.print'), \
                 patch.object(research_host.Host, 'launch_native', side_effect=self.launch):
                self.assertEqual(research_host.main(), 0 if reset else 1)
            self.assertEqual(self.calls, ['numerical', 'comparison', 'lattice'] if reset else [])
        self.assertEqual(len(failures), 6)

    def test_feedback_question_returns_to_numerics_in_the_same_loop(self):
        history = []
        def launch(program, task, run, **options):
            if program == 'lattice-proposal':
                self.stop = self.calls.count('numerical') == 2
            return self.launch(program, task, run, **options)
        self.host.launch = launch
        def study(root, candidate, question, checks, *, lattice_context):
            self.host.prepare(root, candidate, question, self.category, checks=checks, history=history,
                              lattice_context=lattice_context)
            result = self.host.episode(root)
            history.append(root)
            return result
        selected = {'proposal_run': str(self.author.run_root), 'revision': 'r0001',
                    'candidate_reference': self.candidate['reference'], 'checks': [str(self.check)]}
        result = research_loop.run_lattice_research(self.root/'two', launch=launch,
            candidate=selected, category_root=self.category, study=study, max_studies=2)
        self.assertEqual(result['status'], 'stopped_by_proposer', result)
        self.assertEqual(len(result['studies']), 2)
        question = json.loads((history[1]/'input/question.json').read_bytes())
        self.assertEqual(question['question'], 'Resolve a distinct finite-size uncertainty.')
        self.assertEqual(question['selection_context'], 'target_aware_lattice_proposer')
        self.assertEqual(self.calls, ['numerical', 'comparison', 'lattice'] * 2)

    def test_explicit_growth_and_refinement_reach_host_and_scoped_feedback(self):
        # Scripted decisions qualify request/history/report transport, not an
        # agent's scientific choices or the feasibility of the requested solve.
        for name, question in (
                ('growth', 'Increase both torus circumferences at the declared filling and '
                 'assess finite-size dependence; choose suitable numerical methods.'),
                ('refinement', 'Keep the retained geometry and physical conditions. Improve '
                 'state accuracy and assess low-energy coverage before interpreting its levels.')):
            with self.subTest(request=name):
                self.calls.clear()
                self.followup_question = question
                original_assessment = self.numerical_assessment = 'Original finite observation; transport fixture only.\n'
                deferred = ('Requested follow-up unresolved: the available qualified representation '
                            'cannot establish the requested accuracy/coverage. Retain the original '
                            'finite observation; no phase refutation. Transport fixture only.\n')
                history = []
                def launch(program, task, run, **options):
                    if program == 'research-files' and run.name.startswith('numerical-') and history:
                        grants = json.loads(task.read_bytes())
                        exposed = [Path(p) for p in grants['read_paths']]
                        current = next(p for p in exposed if p == run.parents[1]/'input/question.json')
                        self.assertEqual(json.loads(current.read_bytes()), {
                            'question': question, 'resources': {}, 'target_answers': 'not_supplied',
                            'selection_context': 'target_aware_lattice_proposer'})
                        self.assertIn(history[0]/'numerical', exposed)
                        self.assertTrue((history[0]/'numerical/state.npz').is_file())
                        self.assertFalse(any('/comparison' in str(p) or '/feedback' in str(p) for p in exposed))
                        self.numerical_assessment = deferred
                    if program == 'lattice-proposal':
                        self.stop = self.calls.count('numerical') == 2
                    return self.launch(program, task, run, **options)
                self.host.launch = launch
                def study(root, candidate, question, checks, *, lattice_context):
                    self.host.prepare(root, candidate, question, self.category, checks=checks,
                                      history=history, lattice_context=lattice_context)
                    result = self.host.episode(root)
                    history.append(root)
                    return result
                selected = {'proposal_run': str(self.author.run_root), 'revision': 'r0001',
                            'candidate_reference': self.candidate['reference'], 'checks': [str(self.check)]}
                result = research_loop.run_lattice_research(self.root/name, launch=launch,
                    candidate=selected, category_root=self.category, study=study, max_studies=2)
                self.assertEqual(result['status'], 'stopped_by_proposer', result)
                self.assertEqual(self.calls, ['numerical', 'comparison', 'lattice'] * 2)
                self.assertEqual((history[0]/'numerical/assessment.md').read_text(), original_assessment)
                grants = json.loads((history[1]/'comparison-0001-grants.json').read_bytes())
                self.assertIn(str(history[1]/'numerical'), grants['read_paths'])
                _, inputs, _ = lattice_task.read_task(history[1]/'feedback-input')
                index = json.loads(inputs['numerical-feedback.json'])
                assessment = inputs[index['assessment']['resource'].removeprefix('inputs/')]
                returned_question = inputs[index['question']['resource'].removeprefix('inputs/')]
                self.assertEqual(assessment.decode(), deferred)
                self.assertEqual(json.loads(returned_question)['question'], question)
                self.assertEqual(study_handoff.read_lattice_decision(result['research_run'])['action'], 'stop')

    def test_explicit_followup_does_not_authorize_target_answer_exposure(self):
        question = {'question': 'Improve accuracy and coverage at the retained physical size.',
                    'resources': {}, 'target_answers': 'not_supplied'}
        packets = [{**question, 'target_answers': 'supplied'}]
        packets.extend({**question, 'resources': {'target.json': {
            'kind': kind, 'text': '{"expected_rank":2}'}}}
            for kind in ('category', 'physical_interpretation', 'target_aware_analysis'))
        for i, packet in enumerate(packets):
            with self.subTest(packet=i), self.assertRaises(ValueError):
                self.host.prepare(self.root/('informed-'+str(i)), self.candidate, packet, self.category)
        self.assertEqual(self.calls, [])


if __name__ == '__main__':
    unittest.main()
