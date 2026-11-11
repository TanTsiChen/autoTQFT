"""Original ordinary-file products -> shared records -> another selected task.

Role replies are scripted transport evidence, not physical or agent qualification.
"""
import io
import json
from pathlib import Path
import struct
import subprocess
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import patch

from autotqft.dshworker import Worker
from autotqft.lattice import catalogue
from autotqft.realization import research_catalogue, research_host, research_investment, research_scope, resource_read
from autotqft.realization.lattice_task import freeze_task
from autotqft.realization.research_investment_test import SCOPE


class ScientificHandoffTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.db = self.root/'research.sqlite'

    def inquiry(self, *, start=True, accepted=True, include_model=True, report_bytes=None, detail_bytes=None):
        root = self.root/'original'
        root.mkdir()
        (root/'model.json').write_text('{"fixture":"finite physical operator"}')
        (root/'question.json').write_text('{"question":"Inspect finite levels.","target_answers":"not_supplied"}')
        research_host.store(root/'episode.json', {'inputs': {
            name: research_host.selected_file(root/name) for name in
            (('model.json', 'question.json') if include_model else ('question.json',))}})
        runtime = {'python': sys.executable, 'read_paths': [], 'runtime_paths': [],
                   'pool': str(self.root/'pool'), 'environment': {}}
        research_host.store(root/'runtime.json', runtime)
        brief = self.root/'old-task.txt'
        brief.write_text('TARGET_A_ONLY: examine the first construction.')
        owner = research_scope.prepare(self.root/'owner-a', brief=brief)
        program = research_investment.Program.create(self.root/'control', owner='owner', purpose='Research.')
        request = program.request('numerical-episode', root, purpose='A finite original inquiry.',
                                  owner_task=owner.root)['request']
        work = (program.accept([request], scope=SCOPE, reason='Investigate the original finite question.')
                if accepted else None)
        alias = program.request('numerical-episode', root, purpose='Receive an explicit alias.')['request']
        if accepted:
            program.associate(alias, request, reason='Same original inquiry.')
        calls = []

        class OrdinaryHost(research_host.Host):
            def _episode(host, episode):
                for role in ('numerical', 'comparison'):
                    answer = host._files_role(episode, role, [episode/'model.json', episode/'question.json'],
                                              'Answer the selected finite question.')
                    if answer['status'] != 'delivered':
                        return answer
                return answer

        def launch(program_name, task, run, **options):
            self.assertEqual(program_name, 'research-files')
            role = run.name.split('-')[0]
            grants = json.loads(task.read_bytes())
            calls.append((role, options, grants))
            run.mkdir(parents=True)
            (run/'native-private.txt').write_text('PRIVATE_CONVERSATION_NOT_SHARED')
            workspace = Path(grants['workspace'])
            report = workspace/'report.json'
            report.write_bytes(report_bytes if report_bytes is not None else json.dumps({
                'observation': 'finite-level transport fixture',
                'role': role, 'limitations': 'No physical conclusion.'}).encode())
            detail = workspace/'detail.json'
            detail.write_bytes(detail_bytes if detail_bytes is not None else
                               b'{"levels":[0.0,0.03,0.4],"scope":"fixture only"}')
            (workspace/'scratch.txt').write_text('UNCOMMITTED_SCRATCH_NOT_SHARED')
            delivery = json.loads(subprocess.check_output([
                sys.executable, '-B', str(research_host.REPO/'integrations/dsh/research_files.py'), str(task)],
                input=json.dumps({'operation':'finish', 'arguments':{
                    'report':'report.json', 'files':['detail.json']}}), text=True))['result']
            research_host.store(run/'delivered.json', delivery)
            return 0

        host = OrdinaryHost(runtime, launch=launch)
        if start:
            self.assertEqual(program.dispatch(request, host)['status'], 'delivered')
        return program, request, alias, work, root, host, calls, owner

    def test_public_import_selected_handoff_and_new_worker_do_not_share_conversation(self):
        program, request, alias, work, root, host, calls, owner = self.inquiry()
        note = self.root/'selected-owner-decision.txt'
        rationale = ('The competing-state control remains unresolved. End this finite inquiry; '
                     'this is not phase exclusion or a decision about other constructions.')
        note.write_text(rationale)
        (self.root/'unselected-owner-notes.txt').write_text('PRIVATE_OWNER_NOTE_NOT_SHARED')
        program.dispose(work, 'answered', reason='Finite question answered; phase remains unassessed.',
                        evidence=[note])
        note.write_text(rationale+'\nLATER_UNSELECTED_WORKING_NOTE')
        rows, coverage = research_catalogue.inquiry_records(program, request, source='inquiry-a')
        self.assertEqual(research_catalogue.inquiry_records(program, alias, source='inquiry-a'), (rows, coverage))
        serialized = catalogue.encoded(rows)
        for marker in ('PRIVATE_CONVERSATION', 'UNCOMMITTED_SCRATCH', 'PRIVATE_OWNER_NOTE',
                       'TARGET_A_ONLY', 'LATER_UNSELECTED_WORKING_NOTE', str(root), str(note)):
            self.assertNotIn(marker, serialized)
        self.assertFalse(any(row['statements'] for row in rows))
        self.assertEqual({row['kind'] for row in rows}, catalogue.KINDS)
        numerical = next(row for row in rows if row['origin']['resource']=='numerical/report')
        comparison = next(row for row in rows if row['origin']['resource']=='comparison/report')
        self.assertEqual(numerical['data']['json']['limitations'], 'No physical conclusion.')
        self.assertIn({'relation':'interprets', 'record':catalogue.identifier(numerical)}, comparison['relations'])
        manifest = self.root/'import.json'
        manifest.write_text(json.dumps({'sources':[{'kind':'inquiry', 'program':str(program.root),
                                                   'request':alias, 'source':'inquiry-a'}]}))
        command = [sys.executable, '-m', 'autotqft.realization.research_catalogue',
                   '--database', str(self.db), 'import', '--manifest', str(manifest)]
        first = json.loads(subprocess.check_output(command, text=True))
        self.assertEqual(first['added'], len(rows))
        self.assertEqual(json.loads(subprocess.check_output(command, text=True))['added'], 0)
        question = next(row for row in rows if row['origin']['resource']=='episode.json#question')
        value = catalogue.snapshot(self.db, selected=[catalogue.identifier(question)],
                                   related=['answers', 'concerns', 'corrects'])
        self.assertTrue(any(row['data'].get('disposition')=='answered' for row in value['records']))
        snapshot = self.root/'selected-evidence.json'
        snapshot.write_text(catalogue.encoded(value))
        task_b = self.root/'task-b.txt'
        task_b.write_text('TARGET_B_ONLY: investigate another mechanism using the selected finite evidence.')
        prepared = json.loads(subprocess.check_output([
            sys.executable, '-m', 'autotqft.realization.research_scope', 'prepare',
            '--output', str(self.root/'owner-b'), '--brief', str(task_b), '--handoff',
            'Assess whether the finite observation transfers under different conditions.', str(snapshot)], text=True))
        selected = research_scope.read(prepared['task'])
        prompt = selected.prompt()
        self.assertIn('TARGET_B_ONLY', prompt)
        self.assertNotIn('TARGET_A_ONLY', prompt)
        self.assertIn('different conditions', prompt)
        self.assertEqual(program.owner_input(request).manifest.raw, owner.manifest.raw)
        self.assertEqual(program.inspect(request)['status'], 'answered')
        self.assertEqual(program.dispatch(alias, host)['status'], 'delivered')

        # A selected snapshot remains usable without opening the live DB or any
        # old native conversation. The new Worker receives it as research data.
        self.db.unlink()
        note.unlink()
        native = root/'hosts/numerical-0001/native-private.txt'
        native.unlink()
        resource, kind, raw = research_catalogue.task_resource(json.loads(selected.handoffs[0][1].raw))
        task = self.root/'new-proposer-input'
        freeze_task(task, role='lattice_proposer', files={
            'brief.md': ('brief', task_b.read_bytes()),
            'category.json': ('category', b'{"fixture":"new target, not a proof"}'), resource:(kind, raw)})
        worker = Worker(self.root/'new-worker', 'lattice-proposal', task)
        self.addCleanup(worker.close)
        located = worker.dispatch('lattice-proposal.catalogue',
                                  {'resource':'inputs/'+resource, 'query':'finite-level'})
        self.assertGreater(located['total'], 0)
        evidence = worker.dispatch('lattice-proposal.read',
                                   {'resource':'inputs/'+resource, 'json_path':located['matches'][0]['json_path']})
        self.assertIn('No physical conclusion.', evidence['text'])
        selected_decision = worker.dispatch('lattice-proposal.catalogue',
                                           {'resource':'inputs/'+resource, 'query':'competing-state'})
        self.assertEqual(selected_decision['total'], 1)
        received = worker.dispatch('lattice-proposal.read', {
            'resource':'inputs/'+resource, 'json_path':selected_decision['matches'][0]['json_path']})
        self.assertIn(rationale, received['text'])
        worker.dispatch('lattice-proposal.decide', {
            'action':'research', 'reason':'Test transfer of the finite evidence; no phase or novelty is established.',
            'sources':['inputs/'+resource]})
        worker.checkpoint()
        outputs, _ = research_catalogue.lattice_records(worker.run_root, source='inquiry-b')
        self.assertEqual(len(outputs), 1)
        self.assertIn('Test transfer', catalogue.encoded(outputs))
        self.assertEqual(len(calls), 2)
        for role, options, grants in calls:
            self.assertEqual('TARGET_A_ONLY' in options['prompt'], role=='comparison')
            self.assertNotIn('TARGET_B_ONLY', options['prompt'])
            self.assertFalse(any(str(snapshot)==path for path in grants['read_paths']))

    def test_owner_json_and_binary_evidence_keep_scope_and_explicit_omissions(self):
        program, request, alias, work, _, _, calls, _ = self.inquiry(start=False)
        note = self.root/'owner.json'
        note.write_text('{"reason":"unresolved control","size":18,"gap":0.02}')
        binary = self.root/'states.bin'
        binary.write_bytes(b'\xff\x00binary-control')
        program.dispose(work, 'paused', reason='Defer this original question.', evidence=[note, binary])
        rows, coverage = research_catalogue.inquiry_records(program, alias, source='original')
        decision = next(row for row in rows if row['data'].get('disposition')=='paused')
        by_id = {catalogue.identifier(row):row for row in rows}
        cited = [by_id[link['record']] for link in decision['relations'] if link['relation']=='cites']
        self.assertEqual(len(cited), 2)
        self.assertEqual(cited[0]['data']['json'], {'reason':'unresolved control','size':18,'gap':0.02})
        for row in cited:
            self.assertEqual(row['kind'], 'evidence')
            self.assertEqual(row['scope'], decision['scope'])
            self.assertEqual(row['statements'], [])
        self.assertIn('original owner', cited[1]['data']['description'])
        self.assertEqual(cited[1]['origin']['binding'], research_host.binding(binary.read_bytes()))
        self.assertTrue(any(cited[1]['origin']['resource'] in item for item in coverage['omitted']))
        self.assertEqual(calls, [])
        self.assertEqual(program.inspect(request)['status'], 'paused')

    def test_decodable_binary_owner_evidence_is_not_copied_into_selected_handoff(self):
        program, request, alias, work, _, _, calls, _ = self.inquiry(start=False)
        archive = io.BytesIO()
        with tarfile.open(fileobj=archive, mode='w', format=tarfile.USTAR_FORMAT) as stream:
            entry = tarfile.TarInfo('report.txt')
            payload = b'Original report retained inside an archive.'
            entry.size = len(payload)
            stream.addfile(entry, io.BytesIO(payload))
        binaries = {
            'zeros.bin': bytes(65536),
            'states.dat': struct.pack('<128d', *([2.0] * 128)),
            'reports.tar': archive.getvalue(),
            'ascii-states.bin': b'A' * 4096,
            'control-data': bytes([1]) * 256,
        }
        texts = {
            'owner.json': '{"reason":"finite question answered","label":"\\u0000"}',
            'notes.md': 'A useful finite observation; no bulk exclusion.\n',
            'formula.tex': r'An explicit hypothesis: $H=J\sum_i S_i^z S_{i+1}^z$.',
            'extensionless': 'Unicode note: λ = 0.7.\n\tRetain its scope.',
        }
        evidence = []
        for name, raw in binaries.items():
            raw.decode('utf-8')  # Every binary control bypassed the old fallback.
            path = self.root/name
            path.write_bytes(raw); evidence.append(path)
        for name, text in texts.items():
            path = self.root/name
            path.write_text(text); evidence.append(path)
        program.dispose(work, 'paused', reason='Receive evidence without another calculation.',
                        evidence=evidence)
        before = program.inspect(request)
        rows, coverage = research_catalogue.inquiry_records(program, alias, source='original')
        catalogue.ingest(self.db, rows, coverage=coverage)
        question = next(catalogue.identifier(row) for row in rows
                        if row['origin']['resource']=='episode.json#question')
        selected = catalogue.snapshot(self.db, selected=[question], related=['concerns'])
        decision = next(row for row in selected['records'] if row['data'].get('disposition')=='paused')
        by_id = {row['id']:row for row in selected['records']}
        cited = [by_id[link['record']] for link in decision['relations'] if link['relation']=='cites']
        self.assertEqual(len(cited), len(evidence))
        for row, (name, raw) in zip(cited, binaries.items()):
            self.assertEqual(set(row['data']), {'description'}, name)
            self.assertEqual(row['origin']['binding'], research_host.binding(raw))
            self.assertTrue(any(row['origin']['resource'] in item for item in coverage['omitted']))
        self.assertEqual(cited[len(binaries)]['data']['json']['label'], '\x00')
        for row, text in zip(cited[len(binaries)+1:], list(texts.values())[1:]):
            self.assertEqual(row['data']['text'], text)
        self.assertLess(len(catalogue.encoded(selected).encode()), 20000)
        self.assertEqual(before, program.inspect(request))
        self.assertEqual(calls, [])

    def test_unstarted_stopped_inquiry_preserves_absence_without_launch_or_phase_claim(self):
        program, request, alias, work, root, host, calls, _ = self.inquiry(start=False)
        program.dispose(work, 'ended', reason='End this question without a calculation; no no-go.')
        rows, coverage = research_catalogue.inquiry_records(program, alias, source='stopped-inquiry')
        self.assertEqual(calls, [])
        self.assertEqual(coverage['missing_role_deliveries'], ['numerical', 'comparison'])
        self.assertEqual({row['kind'] for row in rows}, {'model', 'research'})
        self.assertEqual(program.inspect(request)['status'], 'ended')
        self.assertFalse(any(row['statements'] for row in rows))

    def test_invalid_original_prevents_partial_import_without_modifying_prior_index(self):
        program, request, _, _, root, _, calls, _ = self.inquiry()
        manifest = {'sources':[{'kind':'inquiry', 'program':str(program.root),
                                'request':request, 'source':'original'}]}
        research_catalogue.import_manifest(self.db, manifest)
        before = catalogue.snapshot(self.db)
        (root/'comparison/detail.json').write_text('Changed original evidence.')
        with self.assertRaises(ValueError):
            research_catalogue.import_manifest(self.db, manifest)
        self.assertEqual(catalogue.snapshot(self.db), before)
        self.assertEqual(len(calls), 2)

    def test_question_without_selected_hamiltonian_is_not_indexed_as_a_model(self):
        program, request, _, _, _, _, calls, _ = self.inquiry(start=False, include_model=False)
        rows, coverage = research_catalogue.inquiry_records(program, request, source='open-question')
        self.assertEqual({row['kind'] for row in rows}, {'research'})
        self.assertEqual(coverage['missing_role_deliveries'], ['numerical', 'comparison'])
        self.assertEqual(calls, [])

    def test_reports_cannot_be_attributed_to_another_inquiry(self):
        program, request, alias, _, root, host, calls, _ = self.inquiry(start=False)
        second = program.request('numerical-episode', root, purpose='A different inquiry.')['request']
        program.accept([second], scope={**SCOPE, 'question':'Another scientific question.'},
                       reason='Accept another inquiry, not an alias.')
        pending = program.request('numerical-episode', root, purpose='Unaccepted inquiry.')['request']
        other = research_investment.Program.create(self.root/'other-control', owner='other', purpose='Research.')
        foreign = other.request('numerical-episode', root, purpose='Another Program inquiry.')['request']
        other.accept([foreign], scope=SCOPE, reason='Select another Program inquiry.')
        self.assertEqual(program.dispatch(request, host)['status'], 'delivered')
        records, coverage = research_catalogue.inquiry_records(program, request, source='original')
        catalogue.ingest(self.db, records, coverage=coverage)
        before = catalogue.snapshot(self.db)
        for selected, item in ((program, second), (program, pending), (other, foreign)):
            with self.subTest(request=item):
                with self.assertRaisesRegex(ValueError, 'original inquiry'):
                    research_catalogue.import_manifest(self.db, {'sources':[{
                        'kind':'inquiry', 'program':str(selected.root), 'request':item, 'source':'wrong-inquiry'}]})
                self.assertEqual(catalogue.snapshot(self.db), before)
        with self.assertRaisesRegex(ValueError, 'original investment authority'):
            program.dispatch(second, host)
        # A different Program can reserve the same path in its own database,
        # but Host ownership must still reject both execution and importing.
        with self.assertRaisesRegex(ValueError, 'original investment authority'):
            other.dispatch(foreign, host)
        self.assertIn('original_root', other.inspect(foreign))
        with self.assertRaisesRegex(ValueError, 'original investment authority'):
            research_catalogue.inquiry_records(other, foreign, source='wrong-program')
        self.assertEqual(records, research_catalogue.inquiry_records(program, alias, source='original')[0])
        self.assertEqual(len(calls), 2)

    def test_receiving_requires_retained_host_binding_without_creating_one(self):
        program, request, _, _, root, _, calls, _ = self.inquiry()
        path = root/'investment.json'
        raw = path.read_bytes()
        path.unlink()
        with self.assertRaises(FileNotFoundError):
            research_catalogue.inquiry_records(program, request, source='original')
        self.assertFalse(path.exists())
        original = json.loads(raw)
        for change, expected in (({'binding':{**original['binding'], 'work':'00000000-0000-4000-8000-000000000001'}},
                                  'original investment authority'),
                                 ({'root':str(self.root)}, 'original investment authority'),
                                 ({'owner_input':None}, 'original owner input selection')):
            with self.subTest(change=change):
                changed = json.dumps({**original, **change}).encode()
                path.write_bytes(changed)
                with self.assertRaisesRegex(ValueError, expected):
                    research_catalogue.inquiry_records(program, request, source='original')
                self.assertEqual(path.read_bytes(), changed)
        path.write_bytes(raw)
        self.assertEqual(research_catalogue.inquiry_records(program, request, source='original')[1]
                         ['missing_role_deliveries'], [])
        self.assertEqual(len(calls), 2)

    def test_partial_reports_remain_readable_after_withdrawal(self):
        program, request, alias, work, root, _, calls, _ = self.inquiry()
        # A committed native comparison may still need its original caller to
        # receive it. Indexing must neither enter that caller nor resume work.
        (root/'comparison-report.json').unlink()
        original_binding = (root/'investment.json').read_bytes()
        for status in ('paused', 'ended', 'answered'):
            with self.subTest(status=status):
                program.dispose(work, status, reason='Retain the scoped original finding.')
                records, coverage = research_catalogue.inquiry_records(program, alias, source='original')
                self.assertEqual(coverage['missing_role_deliveries'], ['comparison'])
                self.assertTrue(any(r['origin']['resource']=='numerical/report' for r in records))
                self.assertTrue(any(r['data'].get('disposition')==status for r in records))
                self.assertFalse((root/'comparison-report.json').exists())
                self.assertEqual((root/'investment.json').read_bytes(), original_binding)
                self.assertEqual(len(calls), 2)

    def test_ambiguous_reports_and_attachments_keep_their_original_text(self):
        parent = self.root
        cases = (
            ('duplicate', b'{"finding":"contrary","finding":"supporting"}', True),
            ('nested', b'{"evidence":[{"finding":"contrary","finding":"supporting"}]}', True),
            ('escaped', b'{"finding":"contrary","\\u0066inding":"supporting"}', True),
            ('unique', b'{"finding":"contrary","other":"supporting"}', False),
            ('plain', b'contrary and supporting both remain in the original text.', True),
            ('nonfinite', b'{"finding":"contrary","value":NaN}', True),
        )
        for name, raw, opaque in cases:
            with self.subTest(case=name):
                self.root = parent/name
                self.root.mkdir()
                program, request, _, _, root, _, calls, _ = self.inquiry(report_bytes=raw, detail_bytes=raw)
                records, coverage = research_catalogue.inquiry_records(program, request, source=name)
                for row in records:
                    if 'role' in row['scope']:
                        self.assertEqual(row['data'], {'text':raw.decode()} if opaque else {'json':json.loads(raw)})
                if opaque:
                    with self.assertRaises(ValueError):
                        resource_read.text_page(raw, {'json_path':[]}, default_characters=1000, max_characters=1000)
                db = self.root/'index.sqlite'
                catalogue.ingest(db, records, coverage=coverage)
                self.assertEqual(catalogue.query(db, query='contrary')['total'], 4)
                self.assertIn('contrary', catalogue.encoded(catalogue.snapshot(db)))
                self.assertEqual((root/'numerical/report.json').read_bytes(), raw)
                self.assertEqual((root/'numerical/detail.json').read_bytes(), raw)
                self.assertEqual(len(calls), 2)

    def test_handoff_needs_purpose_and_preserves_selected_original(self):
        program, request, _, _, _, _, _, _ = self.inquiry()
        rows, coverage = research_catalogue.inquiry_records(program, request, source='original')
        catalogue.ingest(self.db, rows, coverage=coverage)
        snapshot = self.root/'snapshot.json'
        snapshot.write_text(catalogue.encoded(catalogue.snapshot(self.db)))
        brief = self.root/'brief.txt'
        brief.write_text('A separate question.')
        with self.assertRaisesRegex(ValueError, 'receiving purpose'):
            research_scope.prepare(self.root/'bad-owner', brief=brief,
                                   handoffs=[{'purpose':'', 'catalogue':snapshot}])
        self.assertFalse((self.root/'bad-owner').exists())
        with patch.object(catalogue, 'read_snapshot', wraps=catalogue.read_snapshot) as checked:
            selected = research_scope.prepare(self.root/'owner', brief=brief,
                handoffs=[{'purpose':'Inspect the scoped finite result.', 'catalogue':snapshot}])
            self.assertEqual(checked.call_count, 1)
        before = selected.prompt()
        self.db.unlink()
        self.assertEqual(research_scope.read(selected.root).prompt(), before)
        snapshot.write_text('{}')
        with self.assertRaises(ValueError):
            research_scope.read(selected.root)
        # No catalogue is a supported independent path.
        self.assertFalse(research_scope.prepare(self.root/'independent', brief=brief).handoffs)

    def test_report_views_use_ordinary_floats_and_keep_unencodable_json_as_text(self):
        parent = self.root
        for name, raw, opaque in (
            ('numerical', b'{"size":24,"energy":-1.23456789012345,"gap":0.03}', False),
            ('rounding', b'{"value":1.0000000000000001,"small":1e-400}', False),
            ('escaped_text', b'{"label":"\\ud800"}', True),
            ('unicode', b'{"label":"\\ud834\\udd1e"}', False),
        ):
            with self.subTest(case=name):
                self.root = parent/name
                self.root.mkdir()
                program, request, _, _, root, _, calls, _ = self.inquiry(report_bytes=raw, detail_bytes=raw)
                rows, coverage = research_catalogue.inquiry_records(program, request, source=name)
                expected = {'text':raw.decode()} if opaque else {'json':json.loads(raw)}
                self.assertEqual([r['data'] for r in rows if 'role' in r['scope']], [expected]*4)
                db = self.root/'index.sqlite'
                catalogue.ingest(db, rows, coverage=coverage)
                snapshot = catalogue.read_snapshot(catalogue.snapshot(db))
                catalogue.encoded(snapshot).encode('utf-8')
                self.assertEqual((root/'numerical/report.json').read_bytes(), raw)
                self.assertEqual(len(calls), 2)

    def test_pending_question_root_receives_reports_and_decisions_after_acceptance(self):
        program, request, alias, _, root, host, calls, _ = self.inquiry(start=False, accepted=False)
        manifest = {'sources':[{'kind':'inquiry', 'program':str(program.root),
                                'request':request, 'source':'original'}]}
        research_catalogue.import_manifest(self.db, manifest)
        frozen = catalogue.snapshot(self.db)
        frozen_bytes = catalogue.encoded(frozen)
        roots = {r['origin']['resource']:r['id'] for r in frozen['records']}
        self.assertEqual(set(roots), {'episode.json', 'episode.json#question'})
        work = program.accept([request], scope=SCOPE, reason='Study this unchanged question.')
        program.associate(alias, request, reason='Receive the same original inquiry.')
        research_catalogue.import_manifest(self.db, manifest)
        self.assertEqual(program.dispatch(request, host)['status'], 'delivered')
        program.dispose(work, 'answered', reason='Finite result received.')
        research_catalogue.import_manifest(self.db, manifest)
        self.assertEqual(research_catalogue.import_manifest(self.db, manifest)['added'], 0)
        rows, coverage = research_catalogue.inquiry_records(program, request, source='original')
        self.assertEqual(research_catalogue.inquiry_records(program, alias, source='original'), (rows, coverage))
        self.assertEqual({r['origin']['resource']:catalogue.identifier(r) for r in rows
                          if r['origin']['resource'] in roots}, roots)
        received = catalogue.snapshot(self.db, selected=[roots['episode.json#question']],
                                      related=['answers', 'concerns', 'corrects'])
        reports = [r for r in received['records'] if r['origin']['resource'].endswith('/report')]
        self.assertEqual({r['origin']['resource'] for r in reports}, {'numerical/report', 'comparison/report'})
        decisions = [r for r in received['records'] if r['origin']['resource'].startswith('investment/')]
        self.assertEqual({r['data']['disposition'] for r in decisions}, {'accepted', 'answered'})
        self.assertTrue(all(r['scope']['inquiry'] == SCOPE for r in reports+decisions))
        self.assertEqual(catalogue.encoded(frozen), frozen_bytes)
        self.assertEqual(len(calls), 2)


if __name__ == '__main__':
    unittest.main()
