"""A research record catalogue: immutable descriptions, scoped claims and links.

SQLite owns indexing and transactions, not physical identity or scientific
acceptance. Producers retain original scientific artifacts. Adapters describe
them using the same four record kinds; readers may export a consistent snapshot.
"""
from __future__ import annotations

from contextlib import contextmanager
import hashlib
import json
from pathlib import Path
import re
import sqlite3


FORMAT = 'lattice-research-catalogue@1'
KINDS = {'model', 'research', 'evidence', 'assessment'}
ID = re.compile(r'r[0-9a-f]{64}\Z')
SCOPE = 'Original-source descriptions and scoped assertions. Indexing is not scientific verification, identity, novelty or an admission verdict.'


def encoded(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(',', ':'), allow_nan=False)


def identifier(record):
    """Identity of a recorded description, never equivalence of physical models."""
    return 'r' + hashlib.sha256(encoded(record).encode()).hexdigest()


def _text(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError('Expected nonempty text.')


def validate(record):
    """Validate record shape and references; do not grade any assertion."""
    return _checked_record(record)[0]


def _checked_record(record):
    """Return the checked description's ID and storage text in one pass."""
    if (not isinstance(record, dict) or set(record) - {'scope'} != {
            'kind', 'title', 'origin', 'data', 'relations', 'statements'} or
            record['kind'] not in KINDS):
        raise ValueError('A research record needs its kind, origin, data, relations and statements.')
    _text(record['title'])
    origin = record['origin']
    if (not isinstance(origin, dict) or set(origin) - {'authority'} != {'kind', 'source', 'resource', 'binding'} or
            not isinstance(origin['binding'], dict) or
            set(origin['binding']) != {'sha256', 'byte_count'} or
            not re.fullmatch(r'[0-9a-f]{64}', str(origin['binding']['sha256'])) or
            type(origin['binding']['byte_count']) is not int or origin['binding']['byte_count'] < 0):
        raise ValueError('An origin needs its source and exact byte binding.')
    for name in ('kind', 'source', 'resource'):
        _text(origin[name])
    if 'authority' in origin and not isinstance(origin['authority'], str):
        raise ValueError('A supplied origin authority description must be text.')
    if (not isinstance(record.get('scope', {}), dict) or
            not isinstance(record['data'], dict) or
            not isinstance(record['relations'], list) or not isinstance(record['statements'], list)):
        raise ValueError('Keep structured data and separate relations/statements; supplied scope is a dictionary.')
    for link in record['relations']:
        if not isinstance(link, dict) or set(link) != {'relation', 'record'}:
            raise ValueError('A relation names its meaning and exact record.')
        _text(link['relation'])
        if not isinstance(link['record'], str) or not ID.fullmatch(link['record']):
            raise ValueError('Invalid related record identifier.')
    for claim in record['statements']:
        if (not isinstance(claim, dict) or set(claim) != {
                'aspect', 'status', 'subject', 'scope', 'reasoning', 'evidence'} or
                not isinstance(claim['scope'], dict) or not claim['scope'] or
                not isinstance(claim['evidence'], list)):
            raise ValueError('A statement needs its subject, scope, reasoning and evidence references.')
        for name in ('aspect', 'status', 'reasoning'):
            _text(claim[name])
        for ref in [claim['subject'], *claim['evidence']]:
            if not isinstance(ref, str) or not ID.fullmatch(ref):
                raise ValueError('A statement must name exact subject/evidence records.')
    body = encoded(record)
    return 'r' + hashlib.sha256(body.encode()).hexdigest(), body


def dependencies(record):
    return {link['record'] for link in record['relations']} | {
        ref for claim in record['statements'] for ref in [claim['subject'], *claim['evidence']]}


DDL = '''
CREATE TABLE IF NOT EXISTS records(
    id TEXT PRIMARY KEY, kind TEXT NOT NULL, title TEXT NOT NULL,
    origin_kind TEXT NOT NULL, origin_source TEXT NOT NULL,
    body TEXT NOT NULL, search_text TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS links(
    owner TEXT NOT NULL REFERENCES records, relation TEXT NOT NULL,
    target TEXT NOT NULL REFERENCES records, PRIMARY KEY(owner,relation,target));
CREATE TABLE IF NOT EXISTS statements(
    owner TEXT NOT NULL REFERENCES records, ordinal INTEGER NOT NULL,
    aspect TEXT NOT NULL, status TEXT NOT NULL, subject TEXT NOT NULL REFERENCES records,
    body TEXT NOT NULL, PRIMARY KEY(owner,ordinal));
CREATE TABLE IF NOT EXISTS imports(
    id TEXT PRIMARY KEY, coverage TEXT NOT NULL, record_ids TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS metadata(key TEXT PRIMARY KEY,value TEXT NOT NULL);
'''


@contextmanager
def _connection(path, *, write=False):
    path = Path(path)
    if write:
        path.parent.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(path, timeout=30)
    else:
        db = sqlite3.connect(path.resolve().as_uri() + '?mode=ro', uri=True, timeout=30)
    try:
        db.execute('PRAGMA foreign_keys=ON')
        db.execute('BEGIN IMMEDIATE' if write else 'BEGIN')
        if write:
            tables = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            if tables and ('metadata' not in tables or
                    db.execute("SELECT value FROM metadata WHERE key='format'").fetchone() != (FORMAT,)):
                raise ValueError('Do not write a research catalogue into an unrelated database.')
            if not tables:
                # Initialization belongs to the same transaction as the first
                # import. executescript() would commit the lock prematurely.
                for statement in DDL.split(';'):
                    if statement.strip():
                        db.execute(statement)
                db.execute('INSERT INTO metadata VALUES (?,?)', ('format', FORMAT))
        if db.execute("SELECT value FROM metadata WHERE key='format'").fetchone() != (FORMAT,):
            raise ValueError('Select a lattice research catalogue.')
        if write:
            db.execute('CREATE INDEX IF NOT EXISTS links_target ON links(target)')
            db.execute('CREATE INDEX IF NOT EXISTS statements_subject ON statements(subject)')
        yield db
        db.commit()
    except BaseException:
        db.rollback()
        raise
    finally:
        db.close()


def ingest(path, records, *, coverage):
    """Atomically index one explicit source selection; retries are idempotent.

    Validation and producer reads precede this call. Coverage describes the
    selected input set, not an assertion about all historical research.
    Distinct origins remain distinct even if their physical bytes coincide.
    """
    rows = {}
    for record in records:
        key, body = _checked_record(record)
        rows[key] = (record, body)
    if not isinstance(coverage, dict) or not coverage:
        raise ValueError('Describe the selected coverage, including any omissions.')
    coverage_text = encoded(coverage)
    record_ids = sorted(rows)
    import_id = hashlib.sha256(encoded([coverage, record_ids]).encode()).hexdigest()
    with _connection(path, write=True) as db:
        known = {row[0] for row in db.execute('SELECT id FROM records')} | rows.keys()
        if any(dependencies(record) - known for record, _ in rows.values()):
            raise ValueError('Import the referenced subjects/evidence with their original records.')
        before = db.execute('SELECT count(*) FROM records').fetchone()[0]
        for key, (record, body) in rows.items():
            db.execute('INSERT OR IGNORE INTO records VALUES (?,?,?,?,?,?,?)',
                       (key, record['kind'], record['title'], record['origin']['kind'],
                        record['origin']['source'], body, encoded({'id': key, **record}).casefold()))
        for key, (record, _) in rows.items():
            for link in record['relations']:
                db.execute('INSERT OR IGNORE INTO links VALUES (?,?,?)', (key, link['relation'], link['record']))
            for ordinal, claim in enumerate(record['statements']):
                db.execute('INSERT OR IGNORE INTO statements VALUES (?,?,?,?,?,?)',
                           (key, ordinal, claim['aspect'], claim['status'], claim['subject'], encoded(claim)))
        db.execute('INSERT OR IGNORE INTO imports VALUES (?,?,?)',
                   (import_id, coverage_text, encoded(record_ids)))
        total = db.execute('SELECT count(*) FROM records').fetchone()[0]
        return {'import_id': import_id, 'selected': len(rows), 'added': total-before, 'total': total}


def _coverage(db, record_ids=None):
    """Receive original import context only for the selected records.

    An import can cover several records: its declaration stays intact rather
    than inventing narrower coverage or dropping shared omissions. Scan only
    membership IDs before opening matching coverage; never decode other bodies.
    """
    if record_ids is None:
        return [json.loads(value) for value, in db.execute('SELECT coverage FROM imports ORDER BY id')]
    if not record_ids:
        return []
    selected = [key for key, members in db.execute('SELECT id,record_ids FROM imports ORDER BY id')
                if record_ids.intersection(json.loads(members))]
    return [json.loads(db.execute('SELECT coverage FROM imports WHERE id=?', (key,)).fetchone()[0])
            for key in selected]


def _incoming_reader(db, related):
    """Use indexes where available; scan legacy relationship metadata once.

    Export never upgrades the source database. These temporary maps contain
    only incoming record IDs, not unselected record bodies or coverage.
    """
    indexes = {name for name, in db.execute("SELECT name FROM sqlite_master WHERE type='index'")}
    statements, links = None, None
    if 'statements_subject' not in indexes:
        statements = {}
        for owner, subject in db.execute('SELECT owner,subject FROM statements'):
            statements.setdefault(subject, set()).add(owner)
    related = set(related)
    if related and 'links_target' not in indexes:
        links = {}
        for owner, relation, target in db.execute('SELECT owner,relation,target FROM links'):
            if relation in related:
                links.setdefault(target, set()).add(owner)

    def read(subject):
        if statements is None:
            yield from (key for key, in db.execute('SELECT owner FROM statements WHERE subject=?', (subject,)))
        else:
            yield from statements.get(subject, ())
        if related:
            if links is None:
                yield from (key for key, relation in db.execute(
                    'SELECT owner,relation FROM links WHERE target=?', (subject,)) if relation in related)
            else:
                yield from links.get(subject, ())
    return read


def snapshot(path, *, selected=None, related=None):
    """Export a selection, optionally receiving incoming scientific descriptions.

    ``related`` names incoming relations to follow from the selected roots,
    alongside statements about those subjects. None preserves dependency-only
    export; an explicit empty iterable receives subject statements alone.
    Dependencies are added afterwards, so a shared paper or comparison model
    does not pull unrelated inquiries into the selected receiving scope.
    No relation establishes physical equivalence or supersedes a claim.
    """
    if selected is not None:
        selected = sorted(set(selected))
    if related is not None:
        if not selected or isinstance(related, str):
            raise ValueError('Related receiving needs selected subjects and a list of relation names.')
        try:
            related = list(related)
        except TypeError as exc:
            raise ValueError('Use an iterable of incoming relation names.') from exc
        for relation in related:
            _text(relation)
        related = sorted(set(related))
    with _connection(path) as db:
        if selected is None:
            rows = {key: json.loads(body) for key, body in db.execute('SELECT id,body FROM records ORDER BY id')}
        else:
            wanted = set(selected)
            if related is not None:
                incoming = _incoming_reader(db, related)
                pending = list(wanted)
                while pending:
                    subject = pending.pop()
                    additions = set(incoming(subject)) - wanted
                    wanted.update(additions)
                    pending.extend(additions)
            # Follow outgoing dependencies only after the requested incoming
            # closure; a shared paper must not import unrelated inquiries.
            rows = {}
            pending = list(wanted)
            while pending:
                key = pending.pop()
                stored = db.execute('SELECT body FROM records WHERE id=?', (key,)).fetchone()
                if stored is None:
                    raise ValueError('Unknown catalogue record.')
                rows[key] = json.loads(stored[0])
                additions = dependencies(rows[key]) - wanted
                wanted.update(additions)
                pending.extend(additions)
        coverage = _coverage(db, set(rows) if selected is not None else None)
    return {'format': FORMAT, 'records': [{'id': key, **rows[key]} for key in sorted(rows)],
            'coverage': coverage, 'selection': selected,
            **({'related': related} if related is not None else {}),
            'scope': SCOPE}


def read_snapshot(value):
    if not isinstance(value, dict) or value.get('format') != FORMAT:
        raise ValueError('Expected a lattice research catalogue snapshot.')
    if not isinstance(value.get('coverage'), list) or not isinstance(value.get('records'), list):
        raise ValueError('A snapshot must declare records and indexed coverage.')
    # Coverage and other envelope metadata cross the same strict JSON boundary
    # as records. Reject non-finite values before returning a query response.
    encoded({key: item for key, item in value.items() if key != 'records'})
    if 'scope' in value and not isinstance(value['scope'], str):
        raise ValueError('A supplied snapshot scope description must be text.')
    ids = set()
    for row in value['records']:
        record = {key: item for key, item in row.items() if key != 'id'}
        if row.get('id') != validate(record) or row['id'] in ids:
            raise ValueError('Changed or duplicated research record.')
        ids.add(row['id'])
    if any(dependencies(row) - ids for row in value['records']):
        raise ValueError('Snapshot omits selected research dependencies.')
    if 'related' in value:
        if (not isinstance(value['related'], list) or
                not isinstance(value.get('selection'), list) or not value['selection'] or
                any(not isinstance(key, str) or key not in ids for key in value['selection'])):
            raise ValueError('Related receiving must retain its selected subjects and relation names.')
        for relation in value['related']:
            _text(relation)
    return value


def query(path, *, query='', kind=None, origin=None, aspect=None, status=None, offset=0, count=20):
    """Query SQLite directly, preserving one consistent page/count/coverage view."""
    _query_parameters(query, kind, aspect, status, offset, count)
    where, args = [], []
    for column, value in (('kind', kind), ('origin_kind', origin)):
        if value is not None:
            where.append(column+'=?')
            args.append(value)
    for term in query.casefold().split():
        where.append('instr(search_text,?)>0')
        args.append(term)
    if aspect is not None:
        where.append('EXISTS(SELECT 1 FROM statements s WHERE s.owner=r.id AND s.aspect=?'+
                     (' AND s.status=?' if status is not None else '')+')')
        args.append(aspect)
        if status is not None:
            args.append(status)
    clause = (' WHERE '+' AND '.join(where)) if where else ''
    with _connection(path) as db:
        total = db.execute('SELECT count(*) FROM records r'+clause, args).fetchone()[0]
        if offset > total:
            raise ValueError('Offset exceeds the matching record count.')
        rows = db.execute('SELECT id,body FROM records r'+clause+' ORDER BY id LIMIT ? OFFSET ?',
                          [*args, count, offset]).fetchall()
        coverage = _coverage(db, {key for key, _ in rows})
    end = min(offset+count, total)
    return {'matches': [{'id': key, **{name: value for name, value in json.loads(body).items()
                                     if name != 'data'}} for key, body in rows],
            'total': total, 'offset': offset, 'next_offset': end if end < total else None,
            'coverage': coverage, 'scope': 'Coverage describes imports contributing to this page. A full export retains whole-catalogue coverage; no scientific or novelty verdict.'}


def _query_parameters(query, kind, aspect, status, offset, count):
    if (not isinstance(query, str) or type(offset) is not int or offset < 0 or
            type(count) is not int or count < 1):
        raise ValueError('Use a text query, nonnegative offset and positive page size.')
    if kind is not None and kind not in KINDS:
        raise ValueError('Unknown research record kind.')
    if status is not None and aspect is None:
        raise ValueError('A statement status needs its aspect; statuses are not global verdicts.')


def search(value, *, query='', kind=None, origin=None, aspect=None, status=None, offset=0, count=20):
    """Search a checked snapshot with literal terms and complete pagination.

    All whitespace-separated terms must occur somewhere in the full record.
    No relevance, truth or novelty ranking, and no automatic exclusion of
    failures, unresolved identities, unfamiliar constructions or controls.
    """
    _query_parameters(query, kind, aspect, status, offset, count)
    terms = query.casefold().split()
    matches = []
    for ordinal, row in enumerate(value['records']):
        if kind is not None and row['kind'] != kind:
            continue
        if origin is not None and row['origin']['kind'] != origin:
            continue
        if aspect is not None and not any(claim['aspect'] == aspect and
                (status is None or claim['status'] == status) for claim in row['statements']):
            continue
        body = encoded(row).casefold() if terms else ''
        if all(term in body for term in terms):
            matches.append({**{key: row[key] for key in
                               ('id', 'kind', 'title', 'origin', 'scope', 'statements', 'relations') if key in row},
                            'json_path': ['records', ordinal]})
    if offset > len(matches):
        raise ValueError('Offset exceeds the matching record count.')
    end = min(offset+count, len(matches))
    return {'matches': matches[offset:end], 'total': len(matches), 'offset': offset,
            'next_offset': end if end < len(matches) else None,
            'coverage': value['coverage'], 'selection': value.get('selection'),
            **({'related': value['related']} if 'related' in value else {}),
            'scope': value.get('scope', SCOPE)}
