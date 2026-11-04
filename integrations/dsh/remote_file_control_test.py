"""Real JSON subprocess controls, without numerical work or an SSH fixture."""
import hashlib
import errno
import io
import json
import os
from pathlib import Path
import subprocess
import sqlite3
import sys
import tempfile
import time
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

from research_files import RemoteControlUnavailable, remote_call
from autotqft.execution.placement_test_support import profile as placement_profile


class RemoteFileControlTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.remote = self.root/'remote'
        self.receive = self.root/'receive'
        self.remote.mkdir(); self.receive.mkdir()
        grants = self.root/'remote-config.json'
        grants.write_text(json.dumps({'workspace': str(self.remote), 'read_paths': [],
            'runtime_paths': [], 'python': sys.executable, 'pool': str(self.root/'unused-pool')}))
        self.config = {'workspace': str(self.receive), 'remote': {
            'workspace': str(self.remote), 'read_paths': [],
            'command': [sys.executable, '-B', str(Path(__file__).with_name('research_files.py')), str(grants)]}}

    def call(self, operation, **arguments):
        return remote_call(self.config, operation, arguments)

    def test_read_and_write_stay_at_the_remote_owner(self):
        self.call('write', path='code.py', text='print("ordinary file")\n')
        self.assertEqual(self.call('read', path='code.py')['text'], 'print("ordinary file")\n')
        self.assertEqual(list(self.receive.iterdir()), [])

    def test_directory_probe_is_read_only_and_needs_no_execution_pool(self):
        before = list(self.remote.iterdir())
        self.assertEqual(self.call('read', path='.', length=1), {'entries': [], 'next_offset': None})
        self.assertEqual(list(self.remote.iterdir()), before)
        self.assertFalse((self.root/'unused-pool').exists())

    def test_selected_pause_survives_disconnected_remote_without_contacting_it(self):
        self.config['remote']['command'] = [sys.executable, '-c',
                                           'raise AssertionError("Pause contacted owner")']
        value = self.call('pause', reason='Receive a selected result',
                          review_after_seconds=600, review_jobs=['original'])
        self.assertEqual(value['review_jobs'], ['original'])
        self.assertGreater(value['review_at'], time.time()+590)
        self.assertFalse((self.root/'unused-pool').exists())

    def test_no_reply_is_distinct_from_an_owner_operation_error(self):
        with self.assertRaises(RuntimeError) as caught:
            self.call('read', path='absent.txt')
        self.assertNotIsInstance(caught.exception, RemoteControlUnavailable)
        for stdout in ('', '{"result":'):
            self.config['remote']['command'] = [sys.executable, '-B', '-c',
                f'import sys;sys.stdout.write({stdout!r});sys.stderr.write("Connection lost");sys.exit(255)']
            with self.subTest(stdout=stdout), self.assertRaises(RemoteControlUnavailable):
                self.call('read', path='.', length=1)

    def test_lost_write_reply_is_never_replayed_automatically(self):
        original = self.config['remote']['command']
        self.config['remote']['command'] = [sys.executable, '-B', '-c',
            'import subprocess,sys; '
            f'subprocess.run({original!r},input=sys.stdin.read(),text=True,capture_output=True,check=True); '
            'sys.stderr.write("Connection lost after request");sys.exit(255)']
        with self.assertRaises(RemoteControlUnavailable):
            self.call('write', path='original.txt', text='created exactly once')
        self.assertEqual((self.remote/'original.txt').read_text(), 'created exactly once')
        self.config['remote']['command'] = original
        self.assertEqual(self.call('read', path='.', length=1)['entries'], ['original.txt'])
        self.assertEqual(self.call('read', path='original.txt')['text'], 'created exactly once')

    def test_lost_submission_reply_keeps_one_original_command(self):
        from research_pbs_test import fixture
        profile = fixture(self.root)
        owner = Path(self.config['remote']['command'][-1])
        owner.write_text(json.dumps({'workspace': str(self.remote), 'read_paths': [],
            'runtime_paths': [sys.prefix, sys.base_prefix], 'python': sys.executable, 'pbs': profile,
            'environment': {'PATH': '/usr/bin:/bin'}}))
        (self.remote/'command.py').write_text('from pathlib import Path\n'
                                             'with Path("executions.txt").open("a") as out: out.write("once\\n")\n')
        original = self.config['remote']['command']
        self.config['remote']['command'] = [sys.executable, '-B', '-c',
            'import subprocess,sys; '
            f'subprocess.run({original!r},input=sys.stdin.read(),text=True,capture_output=True,check=True); '
            'sys.stderr.write("Connection lost after submission");sys.exit(255)']
        with self.assertRaises(RemoteControlUnavailable):
            self.call('run', name='original', script='command.py', memory_bytes=128*1024**2, threads=1)
        self.config['remote']['command'] = original
        deadline = time.monotonic()+15
        while time.monotonic() < deadline:
            observed = self.call('job', name='original')
            if observed['status']=='completed':
                break
            time.sleep(.05)
        else:
            self.call('job', name='original', stop=True)
            self.fail('Original command did not complete.')
        self.assertEqual((self.remote/'executions.txt').read_text(), 'once\n')
        requests = [json.loads(line) for line in (self.root/'calls.jsonl').read_text().splitlines()]
        self.assertEqual(sum(row[0]=='qsub' for row in requests), 1)
        self.assertFalse(any(row[0] in ('qdel', 'qalter') for row in requests))

    def test_remote_workspace_alias_preserves_final_original_identity(self):
        alias = self.root/'workspace-alias'
        alias.symlink_to(self.remote, target_is_directory=True)
        grants = Path(self.config['remote']['command'][-1])
        value = json.loads(grants.read_text())
        value['workspace'] = str(alias)
        grants.write_text(json.dumps(value))
        self.config['remote']['workspace'] = str(alias)
        self.call('write', path='report.md', text='original scientific scope')
        self.assertEqual(self.call('read', path='report.md')['text'], 'original scientific scope')
        result = self.call('finish', report='report.md')
        self.assertEqual(Path(result['file']).read_text(), 'original scientific scope')
        self.assertEqual(result['remote_originals']['workspace'], str(self.remote))
        self.assertEqual(result['remote_originals']['file'], str(self.remote/'report.md'))
        self.assertEqual(self.call('finish', report='report.md'), result)

    def test_final_text_preserves_multibyte_pages_and_origin(self):
        text = 'Measurement αβγ\n'*10000
        (self.remote/'report.md').write_text(text)
        (self.remote/'observation.json').write_text('{"value": 2}\n')
        (self.remote/'state.npz').write_bytes(b'large arrays are not transferred')
        result = self.call('finish', report='report.md', files=['observation.json'])
        self.assertEqual(Path(result['file']).read_text(), text)
        self.assertEqual(result['sha256'], hashlib.sha256(text.encode()).hexdigest())
        self.assertEqual(result['remote_originals']['file'], str(self.remote/'report.md'))
        self.assertFalse((self.receive/'state.npz').exists())
        self.assertEqual(self.call('finish', report='report.md', files=['observation.json']), result)

    def test_cleanup_failure_preserves_checked_delivery_without_execution(self):
        (self.remote/'report.md').write_text('Original scoped report.\n')
        (self.remote/'observation.json').write_text('{"measured": true}\n')
        originals = {name: (self.remote/name).read_bytes() for name in ('report.md', 'observation.json')}
        warning = io.StringIO()
        with patch.object(Path, 'unlink', side_effect=OSError(errno.EIO, 'Cleanup failed')), \
             patch.object(sys, 'stderr', warning):
            result = self.call('finish', report='report.md', files=['observation.json'])
        self.assertIn('staging cleanup failed', warning.getvalue())
        self.assertNotIn(str(self.root), warning.getvalue())
        self.assertEqual(self.call('finish', report='report.md', files=['observation.json']), result)
        for name, raw in originals.items():
            self.assertEqual((self.remote/name).read_bytes(), raw)
            self.assertEqual((self.receive/name).read_bytes(), raw)
        self.assertFalse((self.root/'unused-pool').exists())

    def test_invalid_report_is_rejected_before_fresh_or_reused_receiving(self):
        source, target = self.remote/'report.md', self.receive/'report.md'
        run = subprocess.run
        def no_read(*args, **kwargs):
            self.assertNotIn(json.loads(kwargs['input'])['operation'], {'read', 'read_pages'})
            return run(*args, **kwargs)
        for invalid in ('Final scoped assessment.'.encode('utf-16'), b'a'*64000+b'\xe2\x82'):
            for cached in (False, True):
                for selected in ([], ['report.md']):
                    with self.subTest(cached=cached, selected=selected, byte_count=len(invalid)):
                        source.write_bytes(invalid)
                        target.unlink(missing_ok=True)
                        if cached:
                            target.write_bytes(invalid)
                        with patch('research_files.subprocess.run', side_effect=no_read), \
                             patch('research_files.tempfile.NamedTemporaryFile', side_effect=AssertionError('no staging')):
                            with self.assertRaisesRegex(RuntimeError, 'utf-8'):
                                self.call('finish', report='report.md', files=selected)
                        self.assertEqual(source.read_bytes(), invalid)
                        self.assertEqual(list(self.receive.iterdir()), [target] if cached else [])
                        if cached:
                            self.assertEqual(target.read_bytes(), invalid)
        self.assertFalse((self.root/'unused-pool').exists())

    def test_completed_tabular_text_receives_unchanged_and_reuses_without_execution(self):
        originals = {
            'report.md': b'Finite observations; no additional scientific claim.\n',
            'occupancy.tsv': b'site\tn\r\n0\t0.5\r\n1\t0.75\r\n',
            'correlations.dat': b'i j C\n0 1 0.25\n',
            'notes': 'Coordinate convention: αβ.\n'.encode(),
            'observations.json': b'{"occupation":[0.5,0.75]}\n',
            'measurement.py': b'# Original measurement script.\n',
        }
        for name, raw in originals.items():
            (self.remote/name).write_bytes(raw)
        state = self.remote/'state.npy'
        state.write_bytes(b'\x93NUMPY\x01\x00')
        selected = list(originals)
        with self.assertRaisesRegex(RuntimeError, 'state.npy.*UTF-8'):
            self.call('finish', report='report.md', files=[*selected, state.name])
        self.assertEqual(list(self.receive.iterdir()), [])
        result = self.call('finish', report='report.md', files=selected)
        self.assertEqual(set(result['files']), set(selected))
        self.assertEqual({p.name for p in self.receive.iterdir()}, set(originals))
        for name, raw in originals.items():
            ref = result['files'][name]
            self.assertEqual(Path(ref['file']).read_bytes(), raw)
            self.assertEqual(ref['sha256'], hashlib.sha256(raw).hexdigest())
            self.assertEqual(ref['byte_count'], len(raw))
            self.assertEqual((self.remote/name).read_bytes(), raw)
        rows = (self.receive/'occupancy.tsv').read_text().splitlines()
        self.assertEqual([float(row.split('\t')[1]) for row in rows[1:]], [0.5, 0.75])
        self.assertEqual(state.read_bytes(), b'\x93NUMPY\x01\x00')
        with patch('research_files.tempfile.NamedTemporaryFile', side_effect=AssertionError('already received')):
            self.assertEqual(self.call('finish', report='report.md', files=selected), result)
        self.assertFalse((self.root/'unused-pool').exists())

    def test_remote_invalid_entry_names_missing_directory_and_external_alias(self):
        (self.remote/'report.md').write_text('Original assessment.\n')
        (self.remote/'folder').mkdir()
        (self.root/'outside.txt').write_text('Not authorized for delivery.\n')
        (self.remote/'alias.tsv').symlink_to(self.root/'outside.txt')
        for name in ('missing.tsv', 'folder', 'alias.tsv', '../outside.txt'):
            with self.subTest(name=name), self.assertRaises(RuntimeError) as caught:
                self.call('finish', report='report.md', files=[name])
            self.assertIn(repr(name), str(caught.exception))
            self.assertEqual(list(self.receive.iterdir()), [])
        self.assertEqual((self.remote/'report.md').read_text(), 'Original assessment.\n')
        self.assertEqual((self.root/'outside.txt').read_text(), 'Not authorized for delivery.\n')

    def test_retry_transfers_only_unreceived_selected_text(self):
        originals = {
            'report.md': ('Partial exact result; no complete category claim. αβ\n'*1800).encode(),
            'observations.json': (json.dumps({'exact_integer': 2**70+1,
                'complete_category': False, 'coordinates': list(range(300000))})+'\n').encode(),
        }
        for name, raw in originals.items():
            (self.remote/name).write_bytes(raw)
        (self.remote/'not-selected.json').write_text('not a delivery')
        run = subprocess.run
        reads = []
        def interrupted(*args, **kwargs):
            request = json.loads(kwargs['input'])
            if request['operation'] == 'read_pages':
                selected = request['arguments']['pages']
                reads.extend((Path(page['path']).name, page['offset']) for page in selected)
                if selected[0]['offset'] > 0:
                    return subprocess.CompletedProcess(args[0], 255, '', 'Controlled connection loss')
            return run(*args, **kwargs)

        with patch('research_files.subprocess.run', side_effect=interrupted):
            with self.assertRaises(RemoteControlUnavailable):
                self.call('finish', report='report.md', files=['report.md', 'observations.json'])
        self.assertEqual(list(self.receive.iterdir()), [self.receive/'report.md'])
        self.assertEqual((self.receive/'report.md').read_bytes(), originals['report.md'])
        self.assertEqual(sum(name == 'report.md' and offset == 0 for name, offset in reads), 1)

        reads.clear()
        def observed(*args, **kwargs):
            request = json.loads(kwargs['input'])
            if request['operation'] == 'read_pages':
                reads.extend((Path(page['path']).name, page['offset'])
                             for page in request['arguments']['pages'])
            return run(*args, **kwargs)
        with patch('research_files.subprocess.run', side_effect=observed):
            result = self.call('finish', report='report.md', files=['report.md', 'observations.json'])
            self.assertTrue(reads)
            self.assertEqual({name for name, _ in reads}, {'observations.json'})
            reads.clear()
            with patch('research_files.tempfile.NamedTemporaryFile', side_effect=AssertionError('no staging needed')):
                self.assertEqual(self.call('finish', report='report.md',
                    files=['report.md', 'observations.json']), result)
            self.assertEqual(reads, [])
        self.assertEqual({p.name for p in self.receive.iterdir()}, set(originals))
        for name, raw in originals.items():
            self.assertEqual((self.receive/name).read_bytes(), raw)
            self.assertEqual((self.remote/name).read_bytes(), raw)
        self.assertFalse((self.root/'unused-pool').exists())

    def test_existing_text_is_checked_before_any_transfer(self):
        (self.remote/'report.md').write_bytes(b'original')
        target = self.receive/'report.md'
        run = subprocess.run
        def no_read(*args, **kwargs):
            self.assertNotIn(json.loads(kwargs['input'])['operation'], {'read', 'read_pages'})
            return run(*args, **kwargs)
        for old in (b'altered!', b'short'):
            with self.subTest(original=old):
                target.write_bytes(old)
                with patch('research_files.subprocess.run', side_effect=no_read), \
                     patch('research_files.tempfile.NamedTemporaryFile', side_effect=AssertionError('no staging needed')):
                    with self.assertRaisesRegex(ValueError, 'earlier received'):
                        self.call('finish', report='report.md')
                self.assertEqual(target.read_bytes(), old)
                self.assertEqual(list(self.receive.iterdir()), [target])

    def test_concurrent_publication_reuses_only_matching_original(self):
        source = self.remote/'report.md'; source.write_bytes(b'original')
        target = self.receive/'report.md'
        link = os.link
        for concurrent in (b'original', b'different'):
            with self.subTest(concurrent=concurrent):
                def published(staging, destination):
                    target.write_bytes(concurrent)
                    return link(staging, destination)
                with patch('research_files.os.link', side_effect=published):
                    if concurrent == b'original':
                        result = self.call('finish', report='report.md')
                        self.assertEqual(Path(result['file']), target)
                    else:
                        with self.assertRaisesRegex(ValueError, 'earlier received'):
                            self.call('finish', report='report.md')
                self.assertEqual(target.read_bytes(), concurrent)
                self.assertEqual(list(self.receive.iterdir()), [target])
                self.assertEqual(source.read_bytes(), b'original')
                target.unlink()

    def test_cleanup_cannot_hide_corruption_or_overwrite_errors(self):
        (self.remote/'report.md').write_text('new')
        target = self.receive/'report.md'
        for boundary in ('corrupt', 'existing'):
            with self.subTest(boundary=boundary):
                if boundary == 'existing': target.write_text('original')
                run = subprocess.run
                def changed(*args, **kwargs):
                    result = run(*args, **kwargs)
                    if boundary == 'corrupt' and json.loads(kwargs['input'])['operation'] == 'read_pages':
                        body = json.loads(result.stdout)
                        body['result']['pages'][0]['text'] = 'corrupted'
                        result.stdout = json.dumps(body)
                    return result
                with patch.object(Path, 'unlink', side_effect=OSError(errno.EIO, 'Cleanup failed')), \
                     patch.object(sys, 'stderr', io.StringIO()), patch('research_files.subprocess.run', side_effect=changed):
                    with self.assertRaisesRegex(ValueError, 'changed during receiving' if boundary == 'corrupt' else 'earlier received'):
                        self.call('finish', report='report.md')
                if boundary == 'corrupt': self.assertFalse(target.exists())
                else: self.assertEqual(target.read_text(), 'original')

    def test_remote_scientific_grants_still_apply(self):
        outside = self.root/'target.json'; outside.write_text('UNEXPOSED')
        with self.assertRaisesRegex(RuntimeError, 'outside'):
            self.call('read', path=str(outside))
        with self.assertRaisesRegex(RuntimeError, 'outside'):
            self.call('read_pages', pages=[{'path': str(outside), 'offset': 0}])
        self.assertFalse(any(self.receive.iterdir()))

    def test_remote_configuration_cannot_be_owned_by_the_research_workspace(self):
        original = Path(self.config['remote']['command'][-1])
        exposed = self.remote/'owner-grants.json'
        exposed.write_bytes(original.read_bytes())
        self.config['remote']['command'][-1] = str(exposed)
        operations = {
            'read': {'path': 'owner-grants.json'},
            'read_pages': {'pages': [{'path': 'owner-grants.json', 'offset': 0}]},
            'write': {'path': 'new.txt', 'text': 'must not be written'},
            'run': {'name': 'must-not-submit', 'script': 'new.py', 'memory_bytes': 1, 'threads': 1},
            'job': {},
            'finish': {'report': 'owner-grants.json'},
        }
        for operation, arguments in operations.items():
            with self.subTest(operation=operation), self.assertRaisesRegex(RuntimeError, 'configuration.*separate'):
                self.call(operation, **arguments)
        self.assertEqual(list(self.remote.iterdir()), [exposed])
        self.assertFalse(any(self.receive.iterdir()))

    def test_many_completed_records_use_bounded_transport_batches(self):
        # A real JSON owner process receives a shape like a numerical delivery:
        # small scripts/reports and several multi-page optimizer observations.
        originals = {'report.md': b'Finite assessment.\n' * 900}
        for index in range(43):
            text = ('Observation αβγ\n' * (22000 if index < 8 else 500)).encode()
            originals[f'observation-{index}.txt'] = text
        for name, raw in originals.items():
            (self.remote/name).write_bytes(raw)
        run, requests = subprocess.run, []

        def observed(*args, **kwargs):
            requests.append(json.loads(kwargs['input']))
            return run(*args, **kwargs)

        with patch('research_files.subprocess.run', side_effect=observed):
            result = self.call('finish', report='report.md', files=list(originals))
        self.assertEqual(requests[0]['operation'], 'finish')
        batches = [r for r in requests if r['operation'] == 'read_pages']
        total = sum(map(len, originals.values()))
        self.assertEqual(len(batches), (total + 1024**2 - 1) // 1024**2)
        self.assertNotIn('read', [r['operation'] for r in requests])
        self.assertEqual(len(result['files']), len(originals))
        for name, raw in originals.items():
            self.assertEqual((self.receive/name).read_bytes(), raw)
            self.assertEqual((self.remote/name).read_bytes(), raw)
        self.assertFalse((self.root/'unused-pool').exists())

    def test_machine_batch_keeps_interactive_limits_and_utf8_boundaries(self):
        raw = b'a' * (1024**2 - 1) + '🧪 tail'.encode()
        (self.remote/'report.md').write_bytes(raw)
        (self.remote/'next.txt').write_text('next')
        with self.assertRaisesRegex(RuntimeError, '64000'):
            self.call('read', path='report.md', length=1024**2)
        batch = self.call('read_pages', pages=[{'path': 'report.md', 'offset': 0},
                                              {'path': 'next.txt', 'offset': 0}])
        self.assertEqual(len(batch['pages']), 1)
        page = batch['pages'][0]
        prefix = page['text'].encode()
        self.assertEqual(len(prefix), 1024**2 + 3)
        self.assertEqual(prefix, raw[:len(prefix)])
        self.assertEqual(page['next_offset'], len(prefix))
        result = self.call('finish', report='report.md', files=['next.txt'])
        self.assertEqual(Path(result['file']).read_bytes(), raw)
        self.assertEqual((self.receive/'next.txt').read_text(), 'next')

    def test_more_than_one_file_batch_and_empty_text_complete(self):
        names = [f'item-{i}.txt' for i in range(66)]
        for i, name in enumerate(names):
            (self.remote/name).write_text('' if i % 2 else str(i))
        run, batches = subprocess.run, []

        def observed(*args, **kwargs):
            request = json.loads(kwargs['input'])
            if request['operation'] == 'read_pages':
                batches.append(request['arguments']['pages'])
            return run(*args, **kwargs)

        with patch('research_files.subprocess.run', side_effect=observed):
            self.call('finish', report=names[0], files=names)
        self.assertEqual([len(batch) for batch in batches], [64, 2])
        self.assertEqual({p.name for p in self.receive.iterdir()}, set(names))
        for name in names:
            self.assertEqual((self.receive/name).read_bytes(), (self.remote/name).read_bytes())

    def test_malformed_machine_pages_do_not_expand_read_authority(self):
        (self.remote/'report.md').write_text('original')
        for pages in ([], [{'path': 'report.md', 'offset': 0}] * 65,
                      [{'path': 'report.md', 'offset': -1}],
                      [{'path': 'report.md', 'offset': True}],
                      [{'path': 'report.md', 'offset': 0, 'length': 10}],
                      [{'path': '.', 'offset': 0}]):
            with self.subTest(pages=pages[:1]), self.assertRaises(RuntimeError):
                self.call('read_pages', pages=pages)
        self.assertFalse(any(self.receive.iterdir()))

    def test_configuration_aliases_cannot_pass_through_writable_research_paths(self):
        original = Path(self.config['remote']['command'][-1])
        exposed = self.remote/'owner-grants.json'
        exposed.write_bytes(original.read_bytes())
        incoming = self.root/'incoming.json'; incoming.symlink_to(exposed)
        outgoing = self.remote/'outgoing.json'; outgoing.symlink_to(original)
        indirect = self.root/'indirect.json'; indirect.symlink_to(outgoing)
        directory = self.root/'workspace-alias'; directory.symlink_to(self.remote, target_is_directory=True)
        traversed = self.receive/'..'/self.remote.name/outgoing.name
        for index, path in enumerate((incoming, outgoing, indirect, directory/exposed.name, traversed)):
            self.config['remote']['command'][-1] = str(path)
            with self.subTest(path=path.name), self.assertRaisesRegex(RuntimeError, 'configuration.*separate'):
                self.call('write', path=f'must-not-write-{index}.txt', text='not admitted')
        self.assertEqual(list(self.remote.glob('must-not-write-*')), [])
        safe = self.root/'operator-alias.json'; safe.symlink_to(original)
        self.config['remote']['command'][-1] = str(safe)
        self.call('write', path='valid.txt', text='unchanged ordinary authoring')
        self.assertEqual(self.call('read', path='valid.txt')['text'], 'unchanged ordinary authoring')

    def test_confined_research_cannot_change_external_operator_configuration(self):
        from autotqft.execution import local
        path = Path(self.config['remote']['command'][-1])
        grants = json.loads(path.read_bytes())
        grants.update(runtime_paths=[sys.prefix, sys.base_prefix],
            pool=str(local.configure(self.root/'execution', memory_bytes=256*1024**2, threads=1)),
            environment={'PATH': '/usr/bin:/bin', 'PYTHONPATH': ''})
        original = json.dumps(grants).encode()
        path.write_bytes(original)
        alias = self.remote/'operator-alias.json'; alias.symlink_to(path)
        # A private filesystem may permit a same-named sandbox-local file.
        # Isolation is checked against the host's original bytes after exit.
        script = ('from pathlib import Path\n'
            f'for name in {list(map(str, [path, alias]))!r}:\n'
            '    try:\n        Path(name).write_text("changed")\n'
            '    except OSError:\n        pass\n'
            'Path("result.txt").write_text("Research writes succeed; operator grants remain protected.")\n')
        self.call('write', path='check.py', text=script)
        self.call('run', name='configuration-control', script='check.py', memory_bytes=128*1024**2, threads=1)
        deadline = time.monotonic()+20
        while time.monotonic() < deadline:
            result = self.call('job', name='configuration-control')
            if result['status'] in local.TERMINAL:
                break
            time.sleep(.05)
        else:
            self.call('job', name='configuration-control', stop=True)
            self.fail('Filesystem control did not complete.')
        self.assertEqual(result['status'], 'completed', result)
        self.assertEqual(path.read_bytes(), original)
        self.assertIn('remain protected', self.call('read', path='result.txt')['text'])

    def test_pause_does_not_copy_or_deliver_science(self):
        result = self.call('pause', reason='Review the original job later.', review_after_seconds=30)
        self.assertIn('review_at', result)
        self.assertFalse(any(self.receive.iterdir()))

    def test_transport_refusal_keeps_diagnostic_but_does_not_prevent_local_pause(self):
        calls = self.root/'transport-calls'
        self.config['remote']['command'] = [sys.executable, '-B', '-c',
            'from pathlib import Path; import sys; '
            f'Path({str(calls)!r}).open("a").write("x"); '
            'sys.stderr.write("x"*5000+"Permission denied starting file owner\\n"); sys.exit(255)',
            'operator-argv-must-not-be-exposed']
        with self.assertRaises(RuntimeError) as caught:
            self.call('job')
        diagnostic = str(caught.exception)
        self.assertIn('exit 255', diagnostic)
        self.assertIn('Permission denied starting file owner', diagnostic)
        self.assertNotIn('operator-argv-must-not-be-exposed', diagnostic)
        self.assertLess(len(diagnostic), 4300)
        self.config['review_interval_seconds'] = 43
        now = time.time()
        for delay in (None, 90):
            arguments = {} if delay is None else {'review_after_seconds': delay}
            result = self.call('pause', reason='Restore access, then inspect the original job.', **arguments)
            self.assertAlmostEqual(result['review_at']-now, 43 if delay is None else delay, delta=2)
        for arguments in ({'reason': ''}, {'reason': 'review', 'review_after_seconds': 0},
                          {'reason': 'review', 'review_after_seconds': True},
                          {'reason': 'review', 'review_after_seconds': float('inf')}):
            with self.subTest(arguments=arguments), self.assertRaises(ValueError):
                self.call('pause', **arguments)
        self.assertEqual(calls.read_text(), 'x')
        self.assertFalse(any(self.receive.iterdir()))
        self.assertFalse(any(self.remote.iterdir()))

    def test_corruption_during_receiving_does_not_publish(self):
        source = self.remote/'report.md'; source.write_text('original')
        run = subprocess.run
        def changed(*args, **kwargs):
            result = run(*args, **kwargs)
            if json.loads(kwargs['input'])['operation'] == 'finish':
                source.write_text('changed')
            return result
        with patch('research_files.subprocess.run', side_effect=changed):
            with self.assertRaisesRegex(ValueError, 'changed during receiving'):
                self.call('finish', report='report.md')
        self.assertFalse(any(self.receive.iterdir()))

    def test_existing_different_text_is_not_overwritten(self):
        (self.remote/'report.md').write_text('new')
        (self.receive/'report.md').write_text('old')
        with self.assertRaisesRegex(ValueError, 'earlier received'):
            self.call('finish', report='report.md')
        self.assertEqual((self.receive/'report.md').read_text(), 'old')

    def test_local_symlink_cannot_redirect_receiving(self):
        (self.remote/'report.md').write_text('science')
        outside = self.root/'protected'; outside.write_text('unchanged')
        (self.receive/'report.md').symlink_to(outside)
        with self.assertRaisesRegex(ValueError, 'receiving directory'):
            self.call('finish', report='report.md')
        self.assertEqual(outside.read_text(), 'unchanged')

    def test_control_interruption_is_not_a_scientific_delivery(self):
        self.config['remote']['command'] = [sys.executable, '-B', '-c',
            'import os, signal; os.kill(os.getpid(), signal.SIGTERM)']
        with self.assertRaisesRegex(RuntimeError, 'control unavailable'):
            self.call('job', name='existing-job')
        self.assertFalse(any(self.receive.iterdir()))

    def test_remote_owner_can_finish_scheduler_timeouts_and_composed_observations(self):
        """Real 30-second PBS timeouts, plus three successful 11-second queries.

        Only scheduler commands are synthetic. The actual subprocess protocol,
        PBS timeout, original-receipt reader and occupancy probe are exercised.
        These independent observations run concurrently, taking about 33 seconds.
        """
        jobs = self.root/'jobs'
        job = jobs/'kept'
        job.mkdir(parents=True)
        originals = {
            'request.json': json.dumps({'command': ['python', 'already-run.py'],
                'cwd': str(self.remote), 'memory_bytes': 1024, 'threads': 1,
                'walltime_seconds': 60, 'compute_host': 'compute.example.invalid'}),
            'job_id': '42.server.example.invalid',
            'exit.json': json.dumps({'job_id': '42.server.example.invalid',
                                     'exit_code': 0, 'finished_at': 1}),
            'output.log': 'original completed output\n',
        }
        for name, text in originals.items():
            (job/name).write_text(text)
        observation = placement_profile(self.root, {'default': 'compute.example.invalid'})
        configurations = {}
        for mode in ('stalled', 'slow-success'):
            binaries = self.root/mode
            binaries.mkdir()
            body = ('import json, sys, time\n'
                + ('time.sleep(31)\n' if mode == 'stalled' else 'time.sleep(11)\n')
                + 'if "-Bf" in sys.argv:\n'
                  ' print(json.dumps({"Server":{"server.example.invalid":{"default_queue":"example"}}}))\n'
                  'elif "-Qf" in sys.argv:\n'
                  ' print(json.dumps({"Queue":{"example":{"enabled":True}}}))\n'
                  'else: print(json.dumps({"nodes":{}}))\n')
            for name in ('qstat', 'pbsnodes'):
                executable = binaries/name
                executable.write_text('#!'+sys.executable+'\n'+body)
                executable.chmod(0o700)
            grants = self.root/(mode+'.json')
            grants.write_text(json.dumps({'workspace': str(self.remote), 'read_paths': [],
                'runtime_paths': [], 'python': sys.executable,
                'pbs': {'work_root': str(jobs), 'compute_host': 'compute.example.invalid',
                    'login_hosts': ['login.example.invalid'], 'pbs_bin': str(binaries),
                    **observation}}))
            configurations[mode] = {**self.config, 'remote': {**self.config['remote'],
                'command': [*self.config['remote']['command'][:-1], str(grants)]}}
        with ThreadPoolExecutor(max_workers=3) as pool:
            job_result = pool.submit(remote_call, configurations['stalled'], 'job', {'name': 'kept'})
            failed_site = pool.submit(remote_call, configurations['stalled'], 'site', {'destination': 'default'})
            slow_site = pool.submit(remote_call, configurations['slow-success'], 'site', {'destination': 'default'})
        result = job_result.result()
        self.assertEqual(result['status'], 'observation_unavailable')
        self.assertEqual(result['command_exit']['exit_code'], 0)
        self.assertEqual(result['output_tail'], originals['output.log'])
        result = failed_site.result()
        self.assertEqual(result['status'], 'observation_unavailable')
        self.assertEqual(result['physical_occupancy']['observation']['hostname'], 'compute.example.invalid')
        self.assertTrue(all(result['physical_occupancy']['observation']['coverage'].values()))
        result = slow_site.result()
        self.assertEqual(result['queue'], 'example')
        self.assertEqual(result['physical_occupancy']['observation']['hostname'], 'compute.example.invalid')
        self.assertTrue(all(result['physical_occupancy']['observation']['coverage'].values()))
        for name, text in originals.items():
            self.assertEqual((job/name).read_text(), text)
        self.assertFalse(any(self.receive.iterdir()))

    def test_failed_control_does_not_expose_operator_command(self):
        result = subprocess.CompletedProcess(['operator-argv-must-not-be-exposed'], 255, '',
                                             'Permission denied starting file owner')
        with patch('research_files.subprocess.run', return_value=result):
            with self.assertRaisesRegex(RuntimeError, 'control unavailable') as caught:
                self.call('job', name='existing-job')
        self.assertIn('Permission denied starting file owner', str(caught.exception))
        self.assertNotIn('operator-argv-must-not-be-exposed', str(caught.exception))


class ControlledRemoteFileTest(unittest.TestCase):
    """Actual proxy/owner subprocesses; only the PBS scheduler is substituted."""

    def setUp(self):
        import research_files_test
        research_files_test.InvestmentFileTest.setUp(self)
        from autotqft.execution import investment
        self.receive = self.root/'receive'; self.receive.mkdir()
        with investment.transaction(self.program.database) as db:
            db.execute('INSERT INTO investment_surface VALUES (?,?)', (self.work, str(self.receive)))
        # The remote owner has no authority copy. Its existing grants and C
        # own the workspace, confinement, command identity and recovery.
        self.owner = self.root/'remote-owner.json'
        self.owner.write_text(json.dumps({k: v for k, v in self.config.items() if k != 'investment'}))
        self.endpoint = [sys.executable, '-B', str(Path(__file__).with_name('research_files.py')), str(self.owner)]
        self.proxy = {'workspace': str(self.receive), 'read_paths': [], 'runtime_paths': [],
                      'investment': self.config['investment'], 'remote': {'command': self.endpoint}}
        self.arguments = dict(name='original', script='work.py', memory_bytes=64*1024**2, threads=1)
        self.files.write('work.py', 'from pathlib import Path\n'
                         'with Path("executions.txt").open("a") as out: out.write("once\\n")\n')

    def call(self, operation, **arguments):
        return remote_call(self.proxy, operation, arguments)

    def wait(self, name):
        import research_files_test
        return research_files_test.FileResearchTest.wait(self, name)

    def test_lost_reply_withdrawal_and_unavailable_authority_keep_one_original(self):
        self.proxy['remote']['command'] = [sys.executable, '-B', '-c',
            'import subprocess,sys; '
            f'subprocess.run({self.endpoint!r},input=sys.stdin.read(),text=True,capture_output=True,check=True); '
            'sys.stderr.write("Lost reply after admission");sys.exit(255)']
        with self.assertRaises(RemoteControlUnavailable):
            self.call('run', **self.arguments)
        self.wait('original')
        self.proxy['remote']['command'] = self.endpoint
        self.program.dispose(self.work, 'answered', reason='Receive original result before any independent successor.')
        original = self.call('run', **self.arguments)
        self.assertEqual(original['status'], 'completed')
        refused = self.call('run', **{**self.arguments, 'name': 'successor', 'original_only': False})
        self.assertEqual(refused['status'], 'investment_required')
        self.files.write('different.py', 'print("a different command")\n')
        with self.assertRaisesRegex(RuntimeError, 'different command'):
            self.call('run', **{**self.arguments, 'script': 'different.py'})
        self.program.database.rename(self.root/'unavailable.sqlite')
        self.assertEqual(self.call('run', **self.arguments)['name'], original['name'])
        unavailable = self.call('run', **{**self.arguments, 'name': 'new-without-authority'})
        self.assertEqual(unavailable['status'], 'observation_unavailable')
        self.assertNotIn(str(self.program.database), json.dumps(unavailable))
        self.assertEqual(self.call('job', name=original['name'])['status'], 'completed')
        self.assertEqual(self.call('read', path='executions.txt')['text'], 'once\n')
        self.assertTrue(self.call('finish', report='executions.txt')['sha256'])
        self.assertEqual((self.receive/'executions.txt').read_text(), 'once\n')
        self.assertEqual(len(self.call('job')['jobs']), 1)
        self.assertNotIn('investment', json.loads(self.owner.read_bytes()))

    def test_pbs_dispatch_holds_authority_until_reply_and_remote_owner_refuses_new_work(self):
        from research_files import Files
        from research_pbs_test import fixture, PBSFilesTest
        scheduler = self.root/'scheduler'; scheduler.mkdir()
        config = {**json.loads(self.owner.read_bytes()), 'pbs': fixture(scheduler)}
        config.pop('pool')
        self.owner.write_text(json.dumps(config))
        self.config = config
        self.files = Files(config)
        original_run = subprocess.run
        submitted, release = threading.Event(), threading.Event()

        def hold_reply(command, **options):
            result = original_run(command, **options)
            submitted.set()
            if not release.wait(15):
                raise AssertionError('Submission reply was not released.')
            return result

        with ThreadPoolExecutor(max_workers=1) as executor:
            with patch('research_files.subprocess.run', side_effect=hold_reply):
                pending = executor.submit(self.call, 'run', **self.arguments)
                try:
                    self.assertTrue(submitted.wait(15))
                    with sqlite3.connect(self.program.database, timeout=0) as competing:
                        with self.assertRaisesRegex(sqlite3.OperationalError, 'locked'):
                            competing.execute('BEGIN IMMEDIATE')
                finally:
                    release.set()
                first = pending.result(timeout=15)
        self.assertEqual(PBSFilesTest.wait(self, first['name'])['status'], 'completed')
        self.program.dispose(self.work, 'paused', reason='Receive admitted command.')
        self.assertEqual(self.call('run', **self.arguments)['name'], first['name'])
        self.assertEqual(self.call('run', **{**self.arguments, 'name': 'later'})['status'], 'investment_required')
        self.assertEqual((self.workspace/'executions.txt').read_text(), 'once\n')
        submissions = [json.loads(line) for line in (scheduler/'calls.jsonl').read_text().splitlines()
                       if json.loads(line)[0] == 'qsub']
        self.assertEqual(len(submissions), 1)

    def test_changed_binding_and_visible_authority_cannot_admit_a_remote_command(self):
        import uuid
        original = self.proxy['investment']
        self.proxy['investment'] = {**original, 'work': str(uuid.uuid4())}
        self.assertEqual(self.call('run', **self.arguments)['status'], 'investment_required')
        self.proxy['investment'] = original
        self.proxy['workspace'] = str(self.root)
        with self.assertRaisesRegex(ValueError, 'authority must be outside'):
            self.call('run', **self.arguments)
        self.assertEqual(list((self.pool/'jobs').iterdir()), [])

    def test_older_owner_without_original_only_support_fails_before_submission(self):
        self.proxy['remote']['command'] = [sys.executable, '-B', '-c',
            'import json,sys\n'
            'args=json.load(sys.stdin)["arguments"]\n'
            'def run(name,script,memory_bytes,threads):\n raise AssertionError("OLD_OWNER_ENTERED")\n'
            'run(**args)']
        with self.assertRaises(RemoteControlUnavailable) as caught:
            self.call('run', **self.arguments)
        self.assertIn('unexpected keyword argument', str(caught.exception))
        self.assertNotIn('AssertionError: OLD_OWNER_ENTERED', str(caught.exception))
        self.assertEqual(list((self.pool/'jobs').iterdir()), [])


if __name__ == '__main__':
    unittest.main()
