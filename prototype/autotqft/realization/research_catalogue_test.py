"""Actual record/Worker consumers with synthetic decisions; no new science claims."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from autotqft.realization.lattice_program_test import read_feedback
from autotqft.dshworker import Worker, WorkerRefused
from autotqft.lattice import catalogue, materials, products
from autotqft.lattice.checks import binding
from autotqft.lattice.expressions import loads
from autotqft.lattice.numerical_input import prepare_numerical_study
from autotqft.realization import research_catalogue as receiving, research_host, research_loop, study_handoff
from autotqft.realization.lattice_task import freeze_task, inherited_context, read_task
from autotqft.realization.research_question import validate_research


REPO = Path(__file__).resolve().parents[3]
EXAMPLE = REPO/'harness/contracts/examples/lattice-v2/square-fermion.json'


class ResearchCatalogueTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.db = self.root/'research.sqlite'

    def initial(self):
        row = receiving.document(b'An unsuccessful mechanism under one constraint; no unrestricted no-go.',
            kind='research', title='Unknown-family precursor', source='unfamiliar-history', resource='notes.txt',
            scope={'constraint':'fixture boundary'}, authority='author_hypothesis')
        catalogue.ingest(self.db, [row], coverage={'selection':'one research record, no testset requirement'})
        return catalogue.snapshot(self.db)

    def worker(self, name, value):
        resource, kind, raw = receiving.task_resource(value)
        task = self.root/(name+'-task')
        freeze_task(task, role='lattice_proposer', files={
            'category.json': ('category', b'{"fixture":"transport only; not a verified category"}'),
            'brief.md': ('brief', b'Explore the supplied physical question; no fixed mechanism.'),
            'notes.json': ('reference', b'A text reference can have a JSON-looking filename.'),
            resource: (kind, raw)})
        worker = Worker(self.root/name, 'lattice-proposal', task)
        self.addCleanup(worker.close)
        return worker, task, resource

    def test_literature_and_unfamiliar_research_use_the_same_record_path(self):
        raw = (REPO/'harness/benchmarks/numerical/literature-assets/catalogue.json').read_bytes()
        rows = receiving.literature_records(raw, source='reviewed-testsets')
        catalogue.ingest(self.db, rows, coverage={'selection':'reviewed five-set inventory'})
        self.initial()
        value = catalogue.read_snapshot(catalogue.snapshot(self.db))
        models = [r for r in value['records'] if r['kind']=='model']
        self.assertEqual(len(models), 22)
        self.assertEqual(sum(r['data']['literature_model']['initial_asset'] for r in models), 20)
        self.assertEqual(catalogue.query(self.db, query='unknown-family')['total'], 1)
        study = next(r for r in value['records'] if r['origin']['resource'].endswith('case-501-study-02-gap'))
        self.assertIsNone(study['data']['literature_study']['instances'][0]['sites'])
        self.assertTrue(study['relations'])
        with tempfile.TemporaryDirectory() as td:
            imported = catalogue.ingest(Path(td)/'copy.sqlite',
                [{k:v for k,v in r.items() if k!='id'} for r in value['records']], coverage={'selection':'exported snapshot'})
            self.assertEqual(imported['added'], len(value['records']))

    def test_worker_receives_optional_description_fields_without_new_authority(self):
        original_note = self.root/'original.txt'
        original_note.write_text('An unfinished mechanism; applicability has not been assessed.')
        manifest = self.root/'import.json'
        manifest.write_text(json.dumps({'sources': [{'kind': 'document', 'source': 'research-note',
            'path': str(original_note), 'resource': 'original.txt', 'record_kind': 'research',
            'title': 'An unfinished mechanism'}]}))
        subprocess.run([sys.executable, '-m', 'autotqft.realization.research_catalogue',
                        '--database', str(self.db), 'import', '--manifest', str(manifest)],
                       check=True, capture_output=True, text=True)
        value = catalogue.snapshot(self.db)
        record_id = value['records'][0]['id']
        self.assertEqual(value['records'][0]['data']['text'], original_note.read_text())
        value.pop('scope')
        worker, _, resource = self.worker('optional-description', value)
        received = worker.dispatch('lattice-proposal.catalogue', {'resource': 'inputs/'+resource})
        self.assertEqual(received['matches'][0]['id'], record_id)
        self.assertNotIn('scope', received['matches'][0])
        self.assertNotIn('authority', received['matches'][0]['origin'])
        original = worker.dispatch('lattice-proposal.read', {
            'resource': 'inputs/'+resource, 'json_path': received['matches'][0]['json_path']})
        self.assertEqual(json.loads(original['text']), value['records'][0])
        worker.dispatch('lattice-proposal.decide', {
            'action': 'research', 'reason': 'Inspect applicability; no phase or novelty verdict.',
            'sources': ['inputs/'+resource]})
        worker.checkpoint()

    def test_imported_literature_reopens_inputs_at_its_declared_revision(self):
        raw = (REPO/'harness/benchmarks/numerical/literature-assets/catalogue.json').read_bytes()
        original = json.loads(raw)
        producer = self.root/'literature.json'
        producer.write_bytes(raw)
        receiving.import_manifest(self.db, {'sources': [
            {'kind':'literature', 'source':'reviewed-literature', 'path':str(producer)}]})
        models = [r for r in catalogue.snapshot(self.db)['records'] if r['kind']=='model']
        self.assertEqual(len(models), len(original['models']))
        for model in models:
            self.assertEqual(model['data']['physical_input_source_commit'], original['source_commit'])
            self.assertEqual(model['data']['scientific_status'], 'source_claims_only')
            self.assertEqual(model['data']['novelty_assessment'], 'not_assessed')
        selected = next(r for r in models if r['scope']['case_alias']=='case-503')
        value = catalogue.snapshot(self.db, selected=[selected['id']])
        producer.unlink()
        self.db.unlink()
        worker, _, resource = self.worker('literature-source', value)
        found = worker.dispatch('lattice-proposal.catalogue',
            {'resource':'inputs/'+resource, 'kind':'model', 'query':'case-503'})
        self.assertEqual(found['total'], 1)
        read = worker.dispatch('lattice-proposal.read',
            {'resource':'inputs/'+resource, 'json_path':found['matches'][0]['json_path']})
        received = json.loads(read['text'])
        self.assertEqual(received, selected)
        revision = received['data']['physical_input_source_commit']
        for name in ('model', 'physical_conditions'):
            physical = received['data']['literature_model']['input'][name]
            reopened = subprocess.check_output(['git', 'show', revision+':'+physical['path']], cwd=REPO)
            self.assertEqual(binding(reopened)['sha256'], physical['sha256'])

    def test_actual_worker_queries_proposes_cold_reopens_and_writes_back(self):
        value = self.initial()
        worker, task, resource = self.worker('first', value)
        call = lambda verb, **args: worker.dispatch('lattice-proposal.'+verb, args)
        described = call('describe')
        self.assertEqual(described['research_catalogues'][0]['resource'], 'inputs/'+resource)
        selected = call('catalogue', resource='inputs/'+resource, query='unsuccessful')
        self.assertEqual(selected['total'], 1)
        self.assertEqual(selected['matches'][0]['scope'], {'constraint':'fixture boundary'})
        read = call('read', resource='inputs/'+resource, json_path=selected['matches'][0]['json_path'])
        self.assertIn('no unrestricted no-go', read['text'])
        call('write', name='model.json', text=EXAMPLE.read_text())
        call('write', name='source.md', text='New project attempt of a fixture Hamiltonian; novelty unassessed.')
        result = call('propose', model='model.json', source='source.md', assembly_notes=['Transport control, no phase claim.'])
        self.assertEqual(result['status'], 'definition_valid_proposal')
        worker.checkpoint()
        rows, coverage = receiving.lattice_records(worker.run_root, source='first-research-origin')
        imported = catalogue.ingest(self.db, rows, coverage=coverage)
        self.assertEqual(imported['added'], 1)
        model = next(r for r in rows if r['kind']=='model')
        self.assertEqual(rows, [model])  # Available index records are not new research products.
        self.assertEqual(model['relations'], [])
        self.assertEqual(model['data']['novelty_assessment'], 'not_assessed')
        name = 'revisions/r0001/record.json'
        raw = materials.read(worker.run_root/'lattice', name)
        selected = products.read_selection({'resource':name, **binding(raw)},
            read=lambda ref: materials.read(worker.run_root/'lattice', ref['resource'], ref))
        self.assertEqual(selected['context'][resource][0], 'research_catalogue')
        # Exercise the actual Host handoff, with only the category proof reader
        # substituted. Supplied catalogue context must not become numerical input.
        category_root = self.root/'category'
        category_root.mkdir()
        target = json.loads(selected['context']['category.json'][1])
        with patch.object(study_handoff, 'export_category_input', return_value=target):
            candidate = study_handoff.reopen_proposal(worker.run_root, 'r0001', category_root)
            host = research_host.Host({'python':sys.executable, 'read_paths':[], 'runtime_paths':[],
                                       'pool':str(self.root/'unused-pool'), 'environment':{}})
            episode = host.prepare(self.root/'episode', candidate, None, category_root)
            with patch.object(host, '_files_role', return_value={'status':'stage_incomplete'}) as receiver:
                host.episode(episode, follow=False)
            self.assertEqual(receiver.call_args.args[1], 'numerical')
            exposed = receiver.call_args.args[2]
            self.assertEqual({p.name for p in exposed}, {'model.json', 'question.json'})
            self.assertTrue(all(catalogue.FORMAT not in p.read_text() and 'Unknown-family' not in p.read_text()
                                for p in exposed))
        self.db.unlink()
        files = inherited_context(selected['context'])
        files['brief.md'] = ('brief', b'A cold continuation can choose another construction.')
        cold_task = self.root/'cold-task'
        freeze_task(cold_task, role='lattice_proposer', files=files)
        cold = Worker(self.root/'cold', 'lattice-proposal', cold_task)
        self.addCleanup(cold.close)
        self.assertEqual(cold.dispatch('lattice-proposal.catalogue', {'resource':'inputs/'+resource})['total'], 1)
        catalogue.ingest(self.db, rows, coverage=coverage)
        self.assertEqual(catalogue.query(self.db)['total'], 1)
        second, _, second_resource = self.worker('second', catalogue.snapshot(self.db))
        received = second.dispatch('lattice-proposal.catalogue', {'resource':'inputs/'+second_resource, 'kind':'model'})
        self.assertEqual(received['total'], 1)
        self.assertEqual(received['matches'][0]['origin']['source'], 'first-research-origin')

    def test_pre_candidate_continuation_preserves_catalogue_access(self):
        value = self.initial()
        self.db.unlink()  # Continuation needs only the selected frozen resource.
        for invalid_candidate in (False, True):
            for cite in (False, True):
                with self.subTest(invalid_candidate=invalid_candidate, cite=cite):
                    name = 'continue-%s-%s' % (invalid_candidate, cite)
                    worker, task, resource = self.worker(name, value)
                    key = 'inputs/' + resource
                    original = materials.select(worker.run_root/'lattice', key)
                    described = worker.dispatch('lattice-proposal.describe', {})['research_catalogues']
                    self.assertEqual(worker.dispatch('lattice-proposal.catalogue',
                        {'resource':key, 'query':'unsuccessful'})['total'], 1)
                    choice = {'action':'research', 'reason':'Investigate another mechanism before a valid model.',
                              'sources':['inputs/brief.md'] + ([key] if cite else [])}
                    if invalid_candidate:
                        worker.dispatch('lattice-proposal.write', {'name':'model.json', 'text':'{}'})
                        worker.dispatch('lattice-proposal.write', {'name':'source.md', 'text':'Incomplete definition.'})
                        proposed = worker.dispatch('lattice-proposal.propose', {'model':'model.json',
                            'source':'source.md', 'assembly_notes':['Retain an unsuccessful attempt.']})
                        self.assertEqual(proposed['status'], 'definition_invalid')
                        candidates = worker.dispatch('lattice-proposal.describe', {})['decision_guidance']['candidates']
                        choice['candidate'] = next(iter(candidates))
                    worker.dispatch('lattice-proposal.decide', choice)
                    worker.checkpoint()
                    visits = []

                    def launch(program, next_task, run):
                        self.assertEqual(program, 'lattice-proposal')
                        next_worker = Worker(run, program, next_task)
                        self.addCleanup(next_worker.close)
                        description = next_worker.dispatch('lattice-proposal.describe', {})
                        manifest, inputs, _ = read_task(next_task)
                        visits.append((description['research_catalogues'], manifest, inputs, next_worker))
                        next_worker.dispatch('lattice-proposal.decide', {
                            'action':'research' if len(visits) == 1 else 'stop',
                            **({} if len(visits) == 1 else {'stop_kind':'complete_episode'}),
                            'reason':'Retain the available context without requiring catalogue use.',
                            'sources':['inputs/brief.md'] + description['decision_guidance']['required_sources']})
                        next_worker.checkpoint()
                        return 0

                    result = research_loop.run_lattice_research(self.root/(name+'-loop'),
                        research_run=worker.run_root, max_rounds=2, launch=launch)
                    self.assertEqual(result['status'], 'research_episode_completed', result)
                    self.assertEqual(result['rounds_completed'], 2)
                    self.assertIsNone(result['candidate'])
                    for catalogues, manifest, inputs, next_worker in visits:
                        self.assertEqual(catalogues, described)
                        entry = next(e for e in manifest['files'] if e['name'] == resource)
                        self.assertEqual(entry['kind'], 'research_catalogue')
                        self.assertEqual({k:entry[k] for k in ('sha256','byte_count')}, binding(original.raw))
                        self.assertEqual(inputs.selected(resource).path, original.path)
                        selected = next_worker.dispatch('lattice-proposal.catalogue', {'resource':key, 'query':'unsuccessful'})
                        self.assertEqual(selected['total'], 1)
                        read = next_worker.dispatch('lattice-proposal.read',
                            {'resource':key, 'json_path':selected['matches'][0]['json_path']})
                        self.assertIn('no unrestricted no-go', read['text'])
                    if cite:
                        feedback = read_feedback(visits[0][3])
                        cited = next(r for r in feedback['materials'] if r['original_resource'] == key)
                        self.assertEqual(cited['sha256'], binding(original.raw)['sha256'])

    def test_pre_candidate_continuation_keeps_optional_index_failures_local(self):
        for label, index in [('absent', None), ('unreadable', b'{"records":null}')]:
            with self.subTest(index=label):
                files = {'category.json':('category',b'{"fixture":"transport only"}'),
                         'brief.md':('brief',b'Research the physical question.'),
                         'idea.md':('reference',b'An unindexed construction remains usable.')}
                if index is not None:
                    files['index.json'] = ('research_catalogue', index)
                task = self.root/(label+'-task')
                freeze_task(task, role='lattice_proposer', files=files)
                worker = Worker(self.root/label, 'lattice-proposal', task)
                self.addCleanup(worker.close)
                worker.dispatch('lattice-proposal.decide', {'action':'research',
                    'reason':'Continue using original material.', 'sources':['inputs/idea.md']})
                worker.checkpoint()
                received = []

                def launch(program, next_task, run):
                    next_worker = Worker(run, program, next_task)
                    self.addCleanup(next_worker.close)
                    call = lambda verb, **args: next_worker.dispatch('lattice-proposal.'+verb, args)
                    description = call('describe')
                    received.append(description['research_catalogues'])
                    if index is not None:
                        with self.assertRaises(WorkerRefused):
                            call('catalogue', resource='inputs/index.json')
                    material = next(r for r in read_feedback(next_worker)['materials']
                                    if r['original_resource'] == 'inputs/idea.md')
                    self.assertIn('unindexed construction', call('read', resource=material['resource'])['text'])
                    call('write', name='model.json', text=EXAMPLE.read_text())
                    call('write', name='source.md', text='A construction without a usable index; fixture only.')
                    proposal = call('propose', model='model.json', source='source.md', assembly_notes=['No DB prerequisite.'])
                    self.assertEqual(proposal['status'], 'definition_valid_proposal')
                    call('decide', action='stop', stop_kind='complete_episode', reason='Finish the transport control.',
                         sources=['inputs/brief.md'] + description['decision_guidance']['required_sources'])
                    next_worker.checkpoint()
                    return 0

                result = research_loop.run_lattice_research(self.root/(label+'-loop'),
                    research_run=worker.run_root, max_rounds=1, launch=launch)
                self.assertEqual(result['status'], 'research_episode_completed', result)
                self.assertEqual(len(received), 1)
                self.assertEqual([row['resource'] for row in received[0]],
                                 [] if index is None else ['inputs/index.json'])

    def test_failed_submissions_and_withdrawn_ideas_retain_scope(self):
        worker, _, _ = self.worker('attempts', self.initial())
        call = lambda verb, **args: worker.dispatch('lattice-proposal.'+verb, args)
        call('write', name='model.json', text='{}')
        call('write', name='source.md', text='Incomplete authoring attempt, not a physical exclusion.')
        call('propose', model='model.json', source='source.md', assembly_notes=['Incomplete definition.'])
        call('write', name='note.md', text='The leading-order mediator has an unwanted term; other mechanisms remain open.')
        first = call('principle', title='Mediator obstruction', note='note.md', decision='propose',
            claims=[{'id':'one','statement':'Scope-limited attempt.','assumptions':['fixture'], 'scope':'leading order only'}],
            reason='Record this route.', sources=['inputs/brief.md'], feedback=[])
        call('principle', title='Withdraw this leading-order choice', note='note.md', decision='withdraw',
            predecessor=first['resource'], claims=[{'id':'one','statement':'Unwanted term.',
            'assumptions':['fixture'], 'scope':'leading order only'}],
            reason='Continue with another mechanism, not a no-go.', sources=[first['resource']], feedback=[])
        worker.checkpoint()
        rows, coverage = receiving.lattice_records(worker.run_root, source='failed-research')
        catalogue.ingest(self.db, rows, coverage=coverage)
        result = catalogue.query(self.db, query='withdraw')
        self.assertGreater(result['total'], 0)
        self.assertEqual(catalogue.query(self.db, kind='model')['total'], 0)
        failed = next(r for r in rows if r['data'].get('submission',{}).get('status')=='definition_invalid')
        self.assertEqual(failed['kind'], 'research')
        self.assertTrue(all(not r['statements'] for r in rows))

    def test_unindexed_research_continues_with_absent_empty_or_unreadable_index(self):
        empty = catalogue.encoded({'format':catalogue.FORMAT, 'records':[], 'coverage':[],
                                   'selection':None, 'scope':'No records selected.'}).encode()
        nonfinite = json.loads(empty)
        nonfinite['coverage'] = [{'counter': float('nan')}]
        for label, index, error in [('absent', None, None), ('empty', empty, None),
                ('unreadable', b'{"format":"lattice-research-catalogue@1","records":null}', 'indexed coverage'),
                ('nonfinite', json.dumps(nonfinite).encode(), 'Out of range float values')]:
            with self.subTest(index=label):
                original = b'Unindexed mechanism and an unresolved objection; no model or phase classification yet.'
                files = {'category.json':('category',b'{"fixture":"transport only"}'),
                         'brief.md':('brief',b'Research the physical question.'),
                         'idea.md':('reference',original)}
                if index is not None:
                    files['index.json'] = 'research_catalogue', index
                task = self.root/(label+'-task')
                freeze_task(task,role='lattice_proposer',files=files)
                worker = Worker(self.root/label,'lattice-proposal',task)
                self.addCleanup(worker.close)
                call = lambda verb, **args: worker.dispatch('lattice-proposal.'+verb,args)
                call('describe')  # No eager parsing of optional indexes.
                if error is not None:
                    with self.assertRaisesRegex(WorkerRefused,error):
                        call('catalogue',resource='inputs/index.json')
                elif label == 'empty':
                    self.assertEqual(call('catalogue',resource='inputs/index.json',query='mechanism')['total'],0)
                self.assertIn('Unindexed mechanism',call('read',resource='inputs/idea.md')['text'])
                call('write',name='model.json',text=EXAMPLE.read_text())
                call('write',name='source.md',text='An unindexed construction; fixture only.')
                proposal = call('propose',model='model.json',source='source.md',assembly_notes=['No DB membership requirement.'])
                self.assertEqual(proposal['status'],'definition_valid_proposal')
                worker.checkpoint()
                rows, coverage = receiving.lattice_records(worker.run_root,source=label)
                self.assertEqual(len(rows),1)
                catalogue.ingest(self.root/(label+'.sqlite'),rows,coverage=coverage)
                self.assertEqual(materials.read(worker.run_root/'lattice','inputs/idea.md'),original)

    def test_catalogue_is_excluded_from_blind_numerical_inputs(self):
        value = self.initial()
        raw = catalogue.encoded(value)
        question = {'question':'Study this Hamiltonian.', 'target_answers':'not_supplied', 'resources':{}}
        validate_research(question, for_research=True)
        for payload in (value, {'schema':'testset-literature-asset@1'}, {'schema':'testset-literature-assets@1'}):
            contaminated = deepcopy(question)
            contaminated['resources']['history.json'] = {'kind':'reference', 'text':json.dumps(payload)}
            with self.assertRaisesRegex(ValueError, 'catalogues'):
                validate_research(contaminated, for_research=True)
            validate_research(contaminated, for_research=False)
        physical = prepare_numerical_study(loads(EXAMPLE.read_text()), {'charges':[]})
        self.assertNotIn('Unknown-family', json.dumps(physical))
        self.assertNotIn(catalogue.FORMAT, json.dumps(physical))

    def test_changed_original_aborts_whole_multi_source_import(self):
        self.initial()
        before = catalogue.snapshot(self.db)
        file = self.root/'original.txt'
        file.write_text('Original scientific note.')
        entry = {'kind':'document', 'source':'a', 'path':str(file), 'resource':'note.txt',
                 'record_kind':'research', 'title':'A selected note', 'scope':{'domain':'fixture'},
                 'authority':'original_note', 'binding':binding(file.read_bytes())}
        bad = deepcopy(entry)
        bad['source'] = 'b'
        bad['binding']['sha256'] = '0'*64
        with self.assertRaises(ValueError):
            receiving.import_manifest(self.db, {'sources':[entry,bad]})
        self.assertEqual(catalogue.snapshot(self.db), before)

    def test_incremental_export_shares_report_and_successor_context(self):
        old = self.initial()
        subject = old['records'][0]['id']
        before = self.root/'before.json'
        before.write_bytes(receiving.task_resource(old)[2])
        original_bytes = before.read_bytes()
        original_worker, _, old_resource = self.worker('original-view', old)
        report = self.root/'completed-question.txt'
        report.write_text('Completed question: compare two geometries. Observable q means leakage probability; '
                          'it is dimensionless. Wider geometry remains unconverged. See measurements.json.')
        attachment = self.root/'measurements.json'
        attachment.write_text('{"q_definition":"leakage probability","geometry":"wider","converged":false}')
        entry = {'kind':'document', 'source':'later-physical-study', 'path':str(report),
                 'resource':report.name, 'record_kind':'evidence', 'title':'Completed geometry comparison',
                 'scope':{'geometry':'wider', 'attachment':{'resource':attachment.name, **binding(attachment.read_bytes())}},
                 'authority':'original_numerical_report', 'binding':binding(report.read_bytes()),
                 'relations':[{'relation':'studies', 'record':subject}]}
        first = receiving.import_manifest(self.db, {'sources':[entry]})
        self.assertEqual(receiving.import_manifest(self.db, {'sources':[entry]})['added'], 0)
        self.assertEqual(first['added'], 1)
        after = self.root/'after.json'
        command = [sys.executable, '-B', '-m', 'autotqft.realization.research_catalogue',
                   '--database', str(self.db), 'export', '--record', subject,
                   '--related', 'studies', 'corrects', '--previous', str(before), '--output', str(after)]
        receipt = json.loads(subprocess.check_output(command))
        self.assertEqual(len(receipt['added_records']), 1)
        self.assertEqual(receipt['omitted_records'], [])
        self.assertEqual(receipt['previous'], binding(original_bytes))
        self.assertEqual(before.read_bytes(), original_bytes)
        narrowed = self.root/'narrowed.json'
        narrowed_receipt = json.loads(subprocess.check_output([
            sys.executable, '-B', '-m', 'autotqft.realization.research_catalogue',
            '--database', str(self.db), 'export', '--record', subject,
            '--previous', str(after), '--output', str(narrowed)]))
        self.assertEqual(narrowed_receipt['omitted_records'], receipt['added_records'])
        self.assertEqual(narrowed_receipt['added_records'], [])
        with self.assertRaises(subprocess.CalledProcessError):
            subprocess.check_output(command, stderr=subprocess.DEVNULL)
        self.assertEqual(before.read_bytes(), original_bytes)
        # Reports read this exact snapshot, not a separately maintained judgment.
        current = catalogue.read_snapshot(json.loads(after.read_bytes()))
        name, kind, raw = receiving.task_resource(current)
        self.assertEqual(raw, after.read_bytes())
        old_files = {'category.json':('category',b'{"fixture":"transport only; not a verified category"}'),
                     old_resource:('research_catalogue', original_bytes)}
        files = inherited_context(old_files, current={name:(kind,raw)})
        files['brief.md'] = ('brief', b'Reuse the completed comparison; consider genuinely changed conditions.')
        hit = catalogue.search(current, query='completed geometry')['matches'][0]
        # Selection opens bound originals through the existing material owner.
        origin = hit['origin']
        files[origin['resource']] = ('reference', materials.select(self.root, origin['resource'], origin['binding']))
        ref = hit['scope']['attachment']
        files[ref['resource']] = ('reference', materials.select(self.root, ref['resource'], ref))
        task = self.root/'successor-task'
        freeze_task(task, role='lattice_proposer', files=files)
        self.db.unlink()  # Both consumers use the received snapshot, not a live DB.
        successor = Worker(self.root/'successor', 'lattice-proposal', task)
        self.addCleanup(successor.close)
        call = lambda verb, **args: successor.dispatch('lattice-proposal.'+verb,args)
        found = call('catalogue', resource='inputs/'+name, query='completed geometry')
        row = json.loads(call('read', resource='inputs/'+name,
                             json_path=found['matches'][0]['json_path'])['text'])
        self.assertEqual(row, next(r for r in current['records'] if r['id']==hit['id']))
        for resource in (report.name, attachment.name):
            read = call('read', resource='inputs/'+resource)
            self.assertIn('leakage probability', read['text'])
        self.assertEqual(original_worker.dispatch('lattice-proposal.catalogue',
            {'resource':'inputs/'+old_resource, 'query':'completed geometry'})['total'], 0)
        historical = next(n for n,(k,v) in files.items() if k=='reference' and materials.data(v)==original_bytes)
        self.assertEqual(materials.read(successor.run_root/'lattice','inputs/'+historical), original_bytes)
        # A cold selection refuses bad originals. The running Worker keeps its
        # already checked immutable bytes, never substitutes catalogue prose.
        report.write_text('Changed evidence')
        with self.assertRaises(ValueError):
            materials.select(self.root, origin['resource'], origin['binding'])
        with self.assertRaises(ValueError):
            Worker(self.root/'changed-original', 'lattice-proposal', task)
        self.assertEqual(call('read',resource='inputs/'+report.name)['sha256'], origin['binding']['sha256'])
        self.assertIn('leakage probability',call('read',resource='inputs/'+attachment.name)['text'])
        attachment.unlink()
        with self.assertRaises(ValueError):
            materials.select(self.root,ref['resource'],ref)
        self.assertEqual(call('catalogue',resource='inputs/'+name)['total'], 2)


if __name__ == '__main__':
    unittest.main()
