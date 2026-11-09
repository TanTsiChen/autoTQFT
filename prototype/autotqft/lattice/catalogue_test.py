"""Research data semantics and atomic shared indexing; fixtures assert no physics."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from copy import deepcopy
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

from autotqft.lattice import catalogue
from autotqft.realization.research_catalogue import record


def item(title='Unknown construction', source='research-a', kind='model', **changes):
    value = record(kind, title, raw=b'original fixture', source=source, resource='record.json',
        scope={'domain': 'transport fixture, no phase claim'}, data={'mechanism': 'unfamiliar mechanism'},
        authority='unqualified_fixture')
    value.update(changes)
    return value


class CatalogueTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.db = Path(self.temp.name)/'research.sqlite'

    def put(self, rows, **coverage):
        return catalogue.ingest(self.db, rows, coverage=coverage or {'selection': 'test fixtures only'})

    def test_unknown_identity_and_failed_idea_are_first_class_records(self):
        self.put([item(), item('Failed mediator idea', kind='research',
                              data={'attempt': 'No Hamiltonian formed; obstruction at one expansion order.'})])
        value = catalogue.read_snapshot(catalogue.snapshot(self.db))
        self.assertEqual(catalogue.search(value)['total'], 2)
        self.assertEqual(catalogue.query(self.db, query='mediator')['matches'][0]['kind'], 'research')
        self.assertTrue(all(not row['statements'] for row in value['records']))
        self.assertTrue(all('order_id' not in row['data'] for row in value['records']))

    def test_scoped_existence_identity_target_and_novelty_do_not_collapse(self):
        model = item()
        mid = catalogue.identifier(model)
        evidence = item('Synthetic observations', kind='evidence', relations=[{'relation': 'studies', 'record': mid}])
        eid = catalogue.identifier(evidence)
        def statement(aspect, status, region):
            return {'aspect': aspect, 'status': status, 'subject': mid,
                    'scope': {'parameter_region': region, 'qualification': 'synthetic transport control'},
                    'reasoning': 'Fixture statement, no scientific assertion.', 'evidence': [eid]}
        positive = item('Partial identification', kind='assessment', statements=[
            statement('existence', 'supported', 'A'), statement('identity', 'unresolved', 'A'),
            statement('target_match', 'unresolved', 'A'), statement('novelty', 'unassessed', 'A')])
        adverse = item('Other parameter region', kind='assessment', statements=[statement('existence', 'undermined', 'B')])
        self.put([model, evidence, positive, adverse])
        self.assertEqual(catalogue.query(self.db, aspect='existence', status='supported')['total'], 1)
        self.assertEqual(catalogue.query(self.db, aspect='identity', status='unresolved')['total'], 1)
        self.assertEqual(catalogue.query(self.db, aspect='existence', status='undermined')['matches'][0]
                         ['statements'][0]['scope']['parameter_region'], 'B')
        self.assertEqual(catalogue.query(self.db, kind='model')['matches'][0]['statements'], [])
        with self.assertRaises(ValueError):
            catalogue.query(self.db, status='supported')

    def test_closure_export_and_corrections_keep_original_evidence(self):
        model = item()
        old = item('Earlier scoped claim', kind='assessment', relations=[{'relation': 'subject', 'record': catalogue.identifier(model)}])
        corrected = item('Corrected interpretation', kind='assessment',
            relations=[{'relation': 'corrects', 'record': catalogue.identifier(old)}],
            data={'reason': 'Correction is not deletion or a fresh independent measurement.'})
        self.put([model, old, corrected])
        exported = catalogue.read_snapshot(catalogue.snapshot(self.db, selected=[catalogue.identifier(corrected)]))
        self.assertEqual(catalogue.snapshot(self.db, selected=iter([catalogue.identifier(corrected)])), exported)
        self.assertEqual(exported['selection'], [catalogue.identifier(corrected)])
        self.assertEqual({r['id'] for r in exported['records']}, {catalogue.identifier(r) for r in (model, old, corrected)})
        self.assertEqual(catalogue.query(self.db, kind='assessment')['total'], 2)
        corrupted = deepcopy(exported)
        corrupted['records'][0]['title'] += ' changed'
        with self.assertRaises(ValueError):
            catalogue.read_snapshot(corrupted)

    def test_distinct_origins_are_not_physical_distinctness_or_new_evidence(self):
        a, b = item(source='line-a'), item(source='line-b')
        self.assertEqual(a['origin']['binding'], b['origin']['binding'])
        first = self.put([a,b])
        second = self.put([b,a])
        self.assertEqual((first['added'], second['added']), (2,0))
        self.assertEqual(first['import_id'], second['import_id'])
        self.assertEqual(len(catalogue.snapshot(self.db)['coverage']), 1)
        self.assertTrue(all(not r['statements'] for r in catalogue.snapshot(self.db)['records']))

    def test_receive_from_old_subject_without_following_shared_dependencies(self):
        paper = item('Shared paper', kind='evidence')
        pid = catalogue.identifier(paper)
        model = item(relations=[{'relation': 'described_in', 'record': pid}])
        mid = catalogue.identifier(model)
        old = item('Earlier interpretation', kind='assessment', statements=[{
            'aspect': 'identity', 'status': 'unresolved', 'subject': mid,
            'scope': {'geometry': 'narrow'}, 'reasoning': 'Limited original evidence.', 'evidence': []}])
        self.put([paper, model, old])
        frozen = catalogue.snapshot(self.db, selected=[mid], related=[])
        old_bytes = catalogue.encoded(frozen)
        later = item('Wider geometry', kind='evidence',
                     relations=[{'relation': 'studies', 'record': mid}])
        corrected = item('Correction', kind='assessment', relations=[
            {'relation': 'corrects', 'record': catalogue.identifier(old)},
            {'relation': 'based_on', 'record': catalogue.identifier(later)}])
        conflict = item('Conflicting interpretation', kind='assessment', statements=[{
            'aspect': 'identity', 'status': 'disputed', 'subject': mid,
            'scope': {'geometry': 'narrow'}, 'reasoning': 'Unresolved conflict.', 'evidence': []}])
        unrelated = item('Different physical model', source='other-inquiry',
                         relations=[{'relation': 'described_in', 'record': pid}])
        peer = item('Available context is not a result', kind='research',
                    relations=[{'relation': 'available_research_context', 'record': mid}])
        additions = [later, corrected, conflict, unrelated, peer]
        self.put(additions)
        self.assertEqual(self.put(additions)['added'], 0)
        received = catalogue.read_snapshot(catalogue.snapshot(
            self.db, selected=[mid], related=['studies', 'corrects']))
        self.assertEqual(received['selection'], [mid])
        self.assertEqual({r['id'] for r in received['records']},
                         {catalogue.identifier(r) for r in (paper, model, old, later, corrected, conflict)})
        self.assertEqual(catalogue.encoded(frozen), old_bytes)
        self.assertEqual({r['id'] for r in catalogue.snapshot(self.db, selected=[mid])['records']}, {mid, pid})
        # The new correction can itself be an explicit root; no latest-wins rule.
        self.assertEqual({r['id'] for r in catalogue.snapshot(
            self.db, selected=[catalogue.identifier(old)], related=['corrects'])['records']},
            {catalogue.identifier(r) for r in (paper, model, old, later, corrected)})

    def test_related_receiving_is_explicit_and_accepts_producer_relation_names(self):
        model = item()
        mid = catalogue.identifier(model)
        note = item('New relation vocabulary', kind='research', relations=[
            {'relation': 'investigates_new_mechanism', 'record': mid}])
        self.put([model, note])
        received = catalogue.snapshot(self.db, selected=iter([mid]),
                                      related=iter(['investigates_new_mechanism']))
        self.assertEqual(len(received['records']), 2)
        for selected, related in [(None, []), ([], ['studies']), ([mid], 'studies'),
                                  ([mid], 1), ([mid], [[]]), (['r'+'0'*64], [])]:
            with self.subTest(selected=selected, related=related), self.assertRaises(ValueError):
                catalogue.snapshot(self.db, selected=selected, related=related)
        for changes in ({'related':'studies'}, {'selection':[]}, {'selection':['r'+'0'*64]}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                catalogue.read_snapshot({**received, **changes})

    def test_unindexed_related_receiving_is_read_only_and_scales_linearly(self):
        original_connection = catalogue._connection
        for absent in (('links_target',), ('statements_subject',),
                       ('links_target', 'statements_subject')):
            costs = []
            for count in (256, 512):
                path = Path(self.temp.name)/('-'.join(absent)+str(count)+'.sqlite')
                rows = [item('Root')]
                for index in range(1, count):
                    subject = catalogue.identifier(rows[-1])
                    rows.append(item(str(index), relations=[{'relation': 'corrects', 'record': subject}],
                        statements=[{'aspect': 'identity', 'status': 'unresolved', 'subject': subject,
                                     'scope': {'fixture': 'chain'}, 'reasoning': 'Transport control.',
                                     'evidence': []}]))
                catalogue.ingest(path, rows, coverage={'selection': 'chain'})
                selected = [catalogue.identifier(rows[0])]
                expected = catalogue.snapshot(path, selected=selected, related=['corrects'])
                with sqlite3.connect(path) as db:
                    for index in absent:
                        db.execute('DROP INDEX '+index)
                before = path.read_bytes()
                steps = []
                @contextmanager
                def counted(*args, **kwargs):
                    with original_connection(*args, **kwargs) as db:
                        db.set_progress_handler(lambda: steps.append(None), 100)
                        yield db
                with patch.object(catalogue, '_connection', counted):
                    actual = catalogue.snapshot(path, selected=selected, related=['corrects'])
                self.assertEqual(actual, expected)
                self.assertEqual(path.read_bytes(), before)
                costs.append(len(steps))
            # SQLite instruction counts measure scaling without a wall-clock
            # deadline. Doubling this closure must not quadruple table scans.
            with self.subTest(absent=absent):
                self.assertLess(costs[1], 3*costs[0], costs)

    def test_concurrent_writers_keep_all_origins_without_duplicate_imports(self):
        shared = item('Shared historical input')
        def write(i):
            return self.put([shared, item(source='line-'+str(i))], selection='line-'+str(i))
        with ThreadPoolExecutor(max_workers=4) as pool:
            results = list(pool.map(write, list(range(12))*2))
        self.assertEqual(catalogue.query(self.db)['total'], 13)
        self.assertEqual(len(catalogue.snapshot(self.db)['coverage']), 12)
        self.assertEqual(sum(result['added'] for result in results), 13)

    def test_interrupted_transaction_keeps_previous_complete_view(self):
        self.put([item('Original')])
        before = catalogue.snapshot(self.db)
        with sqlite3.connect(self.db) as db:
            db.execute("CREATE TRIGGER fail_insert BEFORE INSERT ON records WHEN NEW.title='Reject' BEGIN SELECT RAISE(ABORT,'failure control'); END")
        with self.assertRaises(sqlite3.IntegrityError):
            self.put([item('Would be partial'), item('Reject')], selection='failed batch')
        self.assertEqual(catalogue.snapshot(self.db), before)
        with self.assertRaises(ValueError):
            self.put([item(relations=[{'relation':'subject','record':'r'+'0'*64}])])
        self.assertEqual(catalogue.snapshot(self.db), before)

    def test_live_and_snapshot_query_keep_pagination_and_scoped_claims(self):
        self.put([item('Mixed CASE '+str(i), source=str(i)) for i in range(7)])
        value = catalogue.read_snapshot(catalogue.snapshot(self.db))
        ids = []
        offset = 0
        while True:
            stored = catalogue.query(self.db, query='mixed case', offset=offset, count=2)
            frozen = catalogue.search(value, query='mixed case', offset=offset, count=2)
            self.assertEqual([r['id'] for r in stored['matches']], [r['id'] for r in frozen['matches']])
            self.assertEqual(stored['next_offset'], frozen['next_offset'])
            ids.extend(r['id'] for r in frozen['matches'])
            if frozen['next_offset'] is None:
                break
            offset = frozen['next_offset']
        self.assertEqual(len(set(ids)), 7)
        self.assertEqual(catalogue.query(self.db, query="%' OR 1=1")['total'], 0)
        for term in ('"id"', value['records'][0]['id'], 'unknown term'):
            self.assertEqual(catalogue.query(self.db, query=term)['total'],
                             catalogue.search(value, query=term)['total'])

    def test_nonfinite_records_and_unrelated_database_are_refused(self):
        with self.assertRaises(ValueError):
            self.put([item(data={'invalid': float('nan')})])
        with sqlite3.connect(self.db) as db:
            db.execute('CREATE TABLE other(value TEXT)')
        with self.assertRaises(ValueError):
            self.put([item()])
        with sqlite3.connect(self.db) as db:
            self.assertEqual(db.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall(), [('other',)])

    def test_selected_receiving_does_not_decode_unrelated_records_or_coverage(self):
        evidence = item('Selected original evidence', kind='evidence')
        subject = item('Selected subject', relations=[
            {'relation': 'based_on', 'record': catalogue.identifier(evidence)}])
        coverage = {'selection': 'selected inquiry', 'omitted': ['Uncommitted calculations.']}
        self.put([subject, evidence], **coverage)
        expected = catalogue.snapshot(self.db, selected=[catalogue.identifier(subject)])
        self.put([item('Unrelated inquiry', source='other', data={'text': 'UNSELECTED_BODY'})],
                 selection='UNSELECTED_COVERAGE')
        original = json.loads
        def selected_only(value, *args, **kwargs):
            self.assertNotIn('UNSELECTED_', value)
            return original(value, *args, **kwargs)
        for indexed in (True, False):
            if not indexed:
                with sqlite3.connect(self.db) as db:
                    db.execute('DROP INDEX links_target')
                    db.execute('DROP INDEX statements_subject')
            with patch.object(catalogue.json, 'loads', side_effect=selected_only):
                actual = catalogue.snapshot(self.db, selected=[catalogue.identifier(subject)], related=[])
                page = catalogue.query(self.db, query='Selected subject', count=1)
            self.assertEqual(actual['records'], expected['records'])
            self.assertEqual(actual['coverage'], [coverage])
            self.assertEqual((page['total'], page['coverage']), (1, [coverage]))
        self.assertEqual(catalogue.query(self.db, query='absent term')['coverage'], [])
        self.assertEqual(catalogue.snapshot(self.db, selected=[])['coverage'], [])
        self.assertEqual(len(catalogue.snapshot(self.db)['coverage']), 2)

    def test_shared_import_keeps_its_original_coverage_and_omissions(self):
        first, second = item('One selected observation'), item('Another observation')
        coverage = {'selection': 'one original two-record import',
                    'omitted': ['The rest of the original experiment was not indexed.']}
        self.put([first, second], **coverage)
        selected = catalogue.snapshot(self.db, selected=[catalogue.identifier(first)])
        self.assertEqual(len(selected['records']), 1)
        self.assertEqual(selected['coverage'], [coverage])

    def test_optional_descriptions_do_not_restrict_scientific_records(self):
        row = item(data={'sites': 24, 'gap': 0.03, 'method': {'extension': 'preserved'}})
        row.pop('scope')
        row['origin'].pop('authority')
        original_id = catalogue.identifier(row)
        self.put([row])
        value = catalogue.snapshot(self.db)
        value.pop('scope')
        self.assertIs(catalogue.read_snapshot(value), value)
        self.assertEqual(catalogue.search(value)['matches'][0]['id'], original_id)
        self.assertNotIn('scope', catalogue.search(value)['matches'][0])
        self.assertEqual(catalogue.query(self.db)['matches'][0]['origin'], row['origin'])
        self.assertEqual({k: v for k, v in value['records'][0].items() if k != 'id'}, row)
        empty = deepcopy(row)
        empty['scope'] = {}
        empty['origin']['authority'] = ''
        self.put([empty])
        bad = deepcopy(row)
        bad['origin'].pop('binding')
        with self.assertRaises(ValueError):
            self.put([bad])
        corrupted = deepcopy(value)
        corrupted['records'][0]['data']['sites'] = 25
        with self.assertRaises(ValueError):
            catalogue.read_snapshot(corrupted)


if __name__ == '__main__':
    unittest.main()
