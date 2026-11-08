"""Original ordinary-file products -> shared records -> another selected task.

Role replies are scripted transport evidence, not physical or agent qualification.
"""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from autotqft.dshworker import Worker
from autotqft.lattice import catalogue
from autotqft.realization import research_catalogue, research_host, research_investment, research_scope
from autotqft.realization.lattice_task import freeze_task
from autotqft.realization.research_investment_test import SCOPE


class ScientificHandoffTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.db = self.root/'research.sqlite'

    def inquiry(self, *, start=True, include_model=True):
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
        work = program.accept([request], scope=SCOPE, reason='Investigate the original finite question.')
        alias = program.request('numerical-episode', root, purpose='Receive an explicit alias.')['request']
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
            report.write_text(json.dumps({'observation': 'finite-level transport fixture',
                                         'role': role, 'limitations': 'No physical conclusion.'}))
            detail = workspace/'detail.json'
            detail.write_text('{"levels":[0.0,0.03,0.4],"scope":"fixture only"}')
            (workspace/'scratch.txt').write_text('UNCOMMITTED_SCRATCH_NOT_SHARED')
            reference = research_host.selected_file(report)
            research_host.store(run/'delivered.json', {
                'file': reference['file'], 'sha256': reference['sha256'], 'bytes': reference['byte_count'],
                'files': {'detail.json': research_host.selected_file(detail)}})
            return 0

        host = OrdinaryHost(runtime, launch=launch)
        if start:
            self.assertEqual(program.dispatch(request, host)['status'], 'delivered')
        return program, request, alias, work, root, host, calls, owner

    def test_public_import_selected_handoff_and_new_worker_do_not_share_conversation(self):
        program, request, alias, work, root, host, calls, owner = self.inquiry()
        program.dispose(work, 'answered', reason='Finite question answered; phase remains unassessed.')
        rows, coverage = research_catalogue.inquiry_records(program, request, source='inquiry-a')
        self.assertEqual(research_catalogue.inquiry_records(program, alias, source='inquiry-a'), (rows, coverage))
        serialized = catalogue.encoded(rows)
        for marker in ('PRIVATE_CONVERSATION', 'UNCOMMITTED_SCRATCH', 'TARGET_A_ONLY', str(root)):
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

        # A selected snapshot remains usable without opening the live DB or any
        # old native conversation. The new Worker receives it as research data.
        self.db.unlink()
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
        worker.dispatch('lattice-proposal.decide', {
            'action':'research', 'reason':'Test transfer of the finite evidence; no phase or novelty is established.',
            'sources':['inputs/'+resource]})
        worker.checkpoint()
        outputs, _ = research_catalogue.lattice_records(worker.run_root, source='inquiry-b')
        self.assertEqual(len(outputs), 1)
        self.assertIn('Test transfer', catalogue.encoded(outputs))
        self.assertEqual(program.inspect(request)['status'], 'answered')
        self.assertEqual(program.dispatch(alias, host)['status'], 'delivered')
        self.assertEqual(len(calls), 2)
        for role, options, grants in calls:
            self.assertEqual('TARGET_A_ONLY' in options['prompt'], role=='comparison')
            self.assertNotIn('TARGET_B_ONLY', options['prompt'])
            self.assertFalse(any(str(snapshot)==path for path in grants['read_paths']))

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
        selected = research_scope.prepare(self.root/'owner', brief=brief,
            handoffs=[{'purpose':'Inspect the scoped finite result.', 'catalogue':snapshot}])
        before = selected.prompt()
        self.db.unlink()
        self.assertEqual(research_scope.read(selected.root).prompt(), before)
        snapshot.write_text('{}')
        with self.assertRaises(ValueError):
            research_scope.read(selected.root)
        # No catalogue is a supported independent path.
        self.assertFalse(research_scope.prepare(self.root/'independent', brief=brief).handoffs)


if __name__ == '__main__':
    unittest.main()
