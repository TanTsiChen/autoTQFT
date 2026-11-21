"""Owner-selected research investment through the existing Host entries.

Researchers produce tasks and decisions; this protected caller retains requests
and enforces the consumption owner's selections. It does not judge physical
equivalence, infer novelty or schedule jobs. It retains the files explicitly
selected for owner decisions; role products keep their existing owners. A work
can contain several explicitly selected necessary entries. Numerical methods
inside an entry need no further investment decision. A delivered proposer
decision is returned to the owner, never automatically dispatched as a successor.
"""

from contextlib import contextmanager
import hashlib
import json
from pathlib import Path
import shutil
import sqlite3
import time
import uuid

from autotqft.execution import investment
from autotqft.lattice import materials
from autotqft.realization import research_host, research_invocation, study_handoff, research_receiving, research_scope
from autotqft.realization.lattice_task import read_task, task_context


ROLES = {'lattice-proposal': 'lattice_proposer', 'proposal-check': 'proposal_check'}
SCOPE = {'question', 'purpose', 'conditions', 'freedom', 'return_boundary'}


def _json(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False,
                      separators=(',', ':'))


def _text(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError('Retain a substantive owner decision and its scope.')
    return value


class Program:
    """Trusted owner API. Never expose this object or its database to a role.

Authority remains at the protected Host/File entry. A remote-file proxy holds
admission through its submission call and requires original-only receiving at
the remote owner after withdrawal; it never copies the database. Other programs
and trusted operator actions remain outside this program's guarantee.
"""

    def __init__(self, root):
        self.root = Path(root).resolve(strict=True)
        self.database = self.root / 'investment.sqlite'
        with investment.transaction(self.database) as db:
            self.owner = db.execute('SELECT owner FROM investment_program').fetchone()['owner']

    @classmethod
    def create(cls, root, *, owner, purpose):
        root = Path(root).resolve()
        _text(owner); _text(purpose)
        root.mkdir(mode=0o700, parents=True, exist_ok=False)
        db = sqlite3.connect(root / 'investment.sqlite')
        try:
            db.executescript('''
                CREATE TABLE investment_program(owner TEXT NOT NULL, purpose TEXT NOT NULL);
                CREATE TABLE investment_request(
                    id TEXT PRIMARY KEY, entry TEXT NOT NULL, purpose TEXT NOT NULL,
                    materials TEXT NOT NULL, requested_at REAL NOT NULL);
                CREATE TABLE investment_subject(
                    request TEXT NOT NULL REFERENCES investment_request(id), binding TEXT NOT NULL,
                    PRIMARY KEY(request, binding));
                CREATE INDEX investment_subject_binding ON investment_subject(binding);
                CREATE TABLE investment_work(
                    id TEXT PRIMARY KEY, scope TEXT NOT NULL, status TEXT NOT NULL,
                    active INTEGER NOT NULL CHECK(active IN (0,1)), accepted_at REAL NOT NULL);
                CREATE TABLE investment_association(
                    request TEXT PRIMARY KEY REFERENCES investment_request(id),
                    work TEXT NOT NULL REFERENCES investment_work(id),
                    original TEXT NOT NULL REFERENCES investment_request(id));
                CREATE TABLE investment_surface(
                    work TEXT NOT NULL REFERENCES investment_work(id), workspace TEXT NOT NULL,
                    PRIMARY KEY(work, workspace));
                CREATE TABLE investment_decision(
                    ordinal INTEGER PRIMARY KEY, work TEXT NOT NULL REFERENCES investment_work(id),
                    disposition TEXT NOT NULL, reason TEXT NOT NULL, evidence TEXT NOT NULL,
                    decided_at REAL NOT NULL);
                CREATE TABLE investment_entry(
                    request TEXT PRIMARY KEY REFERENCES investment_request(id),
                    root TEXT NOT NULL UNIQUE, entered_at REAL NOT NULL);
            ''')
            db.execute('INSERT INTO investment_program VALUES (?,?)', (owner, purpose))
            db.commit()
        finally:
            db.close()
        return cls(root)

    def request(self, program, task, *, purpose, materials=(), owner_task=None):
        """Retain selected original inputs once; a new request grants no work.

        Exact task bytes and purpose deduplicate copied/renamed requests. They
        do not prove physical equivalence. The owner explicitly associates a
        differently expressed request with a known original when appropriate.
        """
        _text(purpose)
        task = Path(task).resolve(strict=True)
        owner_input = None if owner_task is None else research_scope.read(owner_task)
        if program in ROLES:
            manifest, files, raw = read_task(task, role=ROLES[program])
            if program == 'lattice-proposal' and owner_input is not None:
                owner_input.check_target(task_context(manifest, files))
            source = research_host.selected_file(task / 'inputs.json')
            subjects = [e for e in manifest['files'] if e['kind'] in {'check_subject', 'predecessor'}]
        elif program == 'numerical-episode':
            source = research_host.selected_file(task / 'episode.json')
            raw = (task / 'episode.json').read_bytes()
            for ref in json.loads(raw)['inputs'].values():
                research_host.checked_file(ref)
            subjects = [ref for name, ref in json.loads(raw)['inputs'].items() if name != 'question.json']
        else:
            raise ValueError('Select a prepared proposer, independent check or numerical episode.')
        selected = [research_host.selected_file(p) for p in materials]
        # Context and original evidence stay with their owners; retain references.
        identity = {'program': program, 'input': {k: source[k] for k in ('sha256', 'byte_count')},
                    'purpose': purpose, 'materials': [{k: r[k] for k in ('sha256', 'byte_count')} for r in selected]}
        owner_ref = None if owner_input is None else owner_input.reference
        if owner_ref is not None:
            identity['owner_input'] = {k: owner_ref[k] for k in ('sha256', 'byte_count')}
        identifier = hashlib.sha256(_json(identity).encode()).hexdigest()
        entry = {'program': program, 'task': str(task), 'source': source}
        if owner_ref is not None:
            entry['owner_input'] = owner_ref
        with investment.transaction(self.database) as db:
            if db.execute('SELECT 1 FROM investment_request WHERE id=?', (identifier,)).fetchone() is None:
                if program == 'numerical-episode' and (task / 'hosts').exists():
                    raise ValueError('Receive running original work explicitly; do not adopt it as a fresh inquiry.')
                db.execute('INSERT INTO investment_request VALUES (?,?,?,?,?)',
                           (identifier, _json(entry), purpose, _json(selected), time.time()))
                db.executemany('INSERT OR IGNORE INTO investment_subject VALUES (?,?)',
                               [(identifier, _json({k: r[k] for k in ('sha256', 'byte_count')})) for r in subjects])
        return self.inspect(identifier)

    def owner_input(self, request):
        """Read this original's selection, never the owner's later current task."""
        selected = self.inspect(request)
        original = self.inspect(selected.get('original_request', request))
        ref = original['entry'].get('owner_input')
        return (None if ref is None else
                research_scope.read(Path(ref['file']).parent, expected=ref))

    def inspect(self, request):
        """Owner-facing request/decision context; never a blind numerical input."""
        with investment.transaction(self.database) as db:
            row = db.execute('SELECT * FROM investment_request WHERE id=?', (request,)).fetchone()
            if row is None:
                raise ValueError('Unknown original investment request.')
            result = {'request': request, 'owner': self.owner, 'requested_at': row['requested_at'],
                      'purpose': row['purpose'], 'entry': json.loads(row['entry']),
                      'materials': json.loads(row['materials']), 'status': 'investment_pending'}
            # Selected same-subject history is attached by this owner, not by a
            # researcher's assertion that they already searched it. Shared bytes
            # are a lead; they never automatically confer physical equivalence.
            related = db.execute('''SELECT DISTINCT r.id, r.purpose, w.status, e.root,
                    (SELECT reason FROM investment_decision d WHERE d.work=a.work
                     ORDER BY ordinal DESC LIMIT 1) AS reason
                FROM investment_subject s JOIN investment_subject t ON s.binding=t.binding
                JOIN investment_request r ON r.id=t.request
                LEFT JOIN investment_association a ON a.request=r.id
                LEFT JOIN investment_work w ON w.id=a.work
                LEFT JOIN investment_entry e ON e.request=a.original
                WHERE s.request=? AND r.id!=? ORDER BY r.id''', (request, request)).fetchall()
            result['related_originals'] = [dict(r) for r in related]
            link = db.execute('SELECT * FROM investment_association WHERE request=?', (request,)).fetchone()
            if link is not None:
                work = db.execute('SELECT * FROM investment_work WHERE id=?', (link['work'],)).fetchone()
                original = db.execute('SELECT * FROM investment_entry WHERE request=?', (link['original'],)).fetchone()
                decisions = db.execute('SELECT * FROM investment_decision WHERE work=? ORDER BY ordinal',
                                       (link['work'],)).fetchall()
                result.update(work=link['work'], original_request=link['original'], status=work['status'],
                              scope=json.loads(work['scope']), accepted_at=work['accepted_at'],
                              decisions=[{**dict(d), 'evidence': json.loads(d['evidence'])} for d in decisions])
                if original is not None:
                    result.update(original_root=original['root'], entered_at=original['entered_at'])
            return result

    def read_episode_reports(self, request):
        """Receive committed reports with their canonical inquiry association.

        A prepared input directory alone does not identify the reports' owner.
        Read existing Program/Host bindings; never dispatch, adopt or renew work.
        Unstarted inquiries can still describe their inputs and owner decisions.
        Return the checked manifest with the reports for reuse by this receiver.
        """
        selected = self.inspect(request)
        original = self.inspect(selected.get('original_request', request))
        entry = original['entry']
        if entry['program'] != 'numerical-episode':
            raise ValueError('Select an ordinary-file inquiry; use lattice_run for Worker products.')
        root = Path(entry['task']).resolve(strict=True)
        manifest = materials.select(root, 'episode.json', entry['source'])
        receipts = {role: root / (role+'-report.json') for role in ('numerical', 'comparison')}
        receipts = {role: path for role, path in receipts.items() if path.exists() or path.is_symlink()}
        if receipts:
            reserved = original.get('original_root')
            if reserved is None or Path(reserved).resolve(strict=True) != root:
                raise ValueError('Select role reports belonging to this original inquiry.')
            research_host.read_investment(root, expected=(self.binding(original['work']), root),
                                          owner_input=entry.get('owner_input'))
        return original, manifest, {role: research_host.read_file_report(path)[1] for role, path in receipts.items()}

    def accept(self, requests, *, scope, reason):
        """Accept one question and its selected necessary entries, atomically."""
        if not isinstance(requests, (list, tuple)) or not requests or len(set(requests)) != len(requests):
            raise ValueError('Select distinct original requests for this inquiry.')
        if not isinstance(scope, dict) or set(scope) != SCOPE:
            raise ValueError('Specify the question, purpose, conditions, freedom and return_boundary.')
        for value in scope.values():
            _text(value)
        _text(reason)
        with investment.transaction(self.database) as db:
            for request in requests:
                if db.execute('SELECT 1 FROM investment_request WHERE id=?', (request,)).fetchone() is None:
                    raise ValueError('Accept an original pending request.')
            links = [db.execute('SELECT work FROM investment_association WHERE request=?', (r,)).fetchone()
                     for r in requests]
            if any(links):
                if not all(links) or len({r['work'] for r in links}) != 1:
                    raise ValueError('Do not replace an existing work association.')
                work = db.execute('SELECT * FROM investment_work WHERE id=?', (links[0]['work'],)).fetchone()
                if work['scope'] != _json(scope):
                    raise ValueError('An accepted inquiry cannot acquire a different purpose by re-entry.')
                return work['id']  # An old accept call never reactivates ended work.
            work = str(uuid.uuid4())
            now = time.time()
            db.execute('INSERT INTO investment_work VALUES (?,?,?,?,?)',
                       (work, _json(scope), 'accepted', 1, now))
            db.executemany('INSERT INTO investment_association VALUES (?,?,?)',
                           [(r, work, r) for r in requests])
            db.execute('INSERT INTO investment_decision(work,disposition,reason,evidence,decided_at) VALUES (?,?,?,?,?)',
                       (work, 'accepted', reason, '[]', now))
        return work

    def associate(self, request, original, *, reason):
        """Owner-accepted same-work relation; labels/families do not create it."""
        _text(reason)
        with investment.transaction(self.database) as db:
            prior = db.execute('SELECT * FROM investment_association WHERE request=?', (original,)).fetchone()
            if prior is None:
                raise ValueError('Select an original accepted work association.')
            existing = db.execute('SELECT * FROM investment_association WHERE request=?', (request,)).fetchone()
            if existing is not None:
                if (existing['work'], existing['original']) != (prior['work'], prior['original']):
                    raise ValueError('The request already belongs to another work.')
                return
            db.execute('INSERT INTO investment_association VALUES (?,?,?)',
                       (request, prior['work'], prior['original']))
            db.execute('INSERT INTO investment_decision(work,disposition,reason,evidence,decided_at) VALUES (?,?,?,?,?)',
                       (prior['work'], 'association', reason, _json([{'request': request, 'original': original}]), time.time()))

    @contextmanager
    def _decision_evidence(self, evidence):
        """Own the selected file versions before committing a decision.

        Working notes may change afterwards. Keep one file's bytes at a time;
        clean up failed writes only when their decision is known not committed.
        Prepared inputs and original role products keep their existing owners.
        """
        directory = None
        references = []
        try:
            for index, selected in enumerate(evidence):
                path = Path(selected).resolve(strict=True)
                raw = path.read_bytes()
                if directory is None:
                    directory = self.root / ('decision-evidence-' + str(uuid.uuid4()))
                retained = materials.retain(directory, str(index)+'-'+path.name, raw)
                references.append({'file': str(retained.path), **research_host.binding(raw)})
                del raw, retained
            yield references
        except BaseException:
            if directory is not None:
                # A commit may succeed even if its acknowledgement is lost.
                # Remove only files known not to be referenced by a decision;
                # leave uncertain storage for original recovery.
                try:
                    committed = None
                    if references:
                        with investment.transaction(self.database) as db:
                            committed = db.execute('SELECT 1 FROM investment_decision WHERE evidence=? LIMIT 1',
                                                   (_json(references),)).fetchone()
                    if committed is None:
                        shutil.rmtree(directory, ignore_errors=True)
                except Exception:
                    pass
            raise

    def dispose(self, work, status, *, reason, evidence=()):
        """End/pause investment independently of physics; retain old evidence."""
        if status not in {'paused', 'ended', 'answered'}:
            raise ValueError('Select a scoped investment disposition, not a physical verdict.')
        _text(reason)
        with self._decision_evidence(evidence) as references, investment.transaction(self.database) as db:
            previous = db.execute('SELECT status FROM investment_work WHERE id=?', (work,)).fetchone()
            if previous is None:
                raise ValueError('Unknown accepted inquiry.')
            if previous['status'] in {'ended', 'answered'} and status == 'paused':
                raise ValueError('Closed investment cannot be paused; a new purpose needs a new accepted request.')
            db.execute('UPDATE investment_work SET status=?, active=0 WHERE id=?', (status, work))
            db.execute('INSERT INTO investment_decision(work,disposition,reason,evidence,decided_at) VALUES (?,?,?,?,?)',
                       (work, status, reason, _json(references), time.time()))

    def renew(self, work, *, reason, evidence):
        """Explicit owner renewal of the same paused question, never a successor."""
        _text(reason)
        with self._decision_evidence(evidence) as references, investment.transaction(self.database) as db:
            if not references:
                raise ValueError('Renewal needs its selected new basis; waiting is not approval.')
            row = db.execute('SELECT status FROM investment_work WHERE id=?', (work,)).fetchone()
            if row is None or row['status'] != 'paused':
                raise ValueError('Only a paused original can renew; a new purpose needs a new accepted request.')
            db.execute("UPDATE investment_work SET status='accepted',active=1 WHERE id=?", (work,))
            db.execute('INSERT INTO investment_decision(work,disposition,reason,evidence,decided_at) VALUES (?,?,?,?,?)',
                       (work, 'renewed', reason, _json(references), time.time()))

    def binding(self, work):
        return investment.selection({'database': str(self.database), 'work': work})

    def configure_receiving(self, *, command=None):
        research_receiving.configure(self, command)

    def return_receipt(self, request):
        """Read the current observation ID before explicit adoption or recovery.

        Capture this before making an external observation or reviewing an old
        product. returned(expected_receipt=...) checks it again under the lock.
        """
        original = self.inspect(request).get('original_request')
        receipt = None if original is None else research_receiving.retained_return(self, original)
        return None if receipt is None else receipt['id']

    def returned(self, request, outcome, *, notify=False,
                 expected_receipt=research_receiving.UNSPECIFIED):
        """Receive a saved observation without making its arrival time freshness.

        Repeated observations reuse their publication receipt. Replacing an
        existing different observation requires the caller's checked current
        receipt ID; this also permits explicit recovery of an older product.
        Neither path enters Host or authorizes new work.
        """
        original = self.inspect(request).get('original_request')
        if original is None:
            return
        observed = outcome.get('owner_receiving_receipt', research_receiving.UNSPECIFIED)
        outcome = research_receiving.bound_outcome(self, original, outcome)
        if observed is None:
            return  # A contended dispatch made no original observation.
        root = self.root / 'return-receiving' / original
        with research_invocation.exclusive(root, within=self.root, blocking=True):
            current = research_receiving.retained_return(self, original)
            current_id = None if current is None else current['id']
            if expected_receipt is research_receiving.UNSPECIFIED:
                if current is not None and research_receiving.return_identity(outcome) == research_receiving.return_identity(
                        research_receiving.bound_outcome(self, original, current['outcome'])):
                    self._publish_return(request, current['outcome'], receipt=current_id, notify=notify)
                    return
                if current is not None or observed is not research_receiving.UNSPECIFIED:
                    raise ValueError('Saved return differs from the current original observation; '
                                     're-enter the original or explicitly check expected_receipt.')
            elif expected_receipt != current_id:
                raise ValueError('The original observation changed after expected_receipt was checked.')
            # First receive an older retained observation. A later cold dispatch
            # cannot resurrect that failure after this explicit adoption.
            pending = research_receiving.unpublished_return(self, original)
            if pending is not None:
                research_receiving.publish(self, request, pending['outcome'], receipt=pending['id'])
            retained = research_receiving.retain_return(self, original, outcome)
            self._publish_return(request, outcome, receipt=retained['id'], notify=notify)

    def _publish_return(self, request, outcome, *, receipt, notify=False):
        research_receiving.publish(self, request, outcome, receipt=receipt)
        if notify:
            self.notify_returns()

    def pending_returns(self):
        return research_receiving.pending(self)

    def receive_return(self, request, token):
        research_receiving.received(self, request, token)

    def notify_returns(self, *, retry=False, expected_command=None, deliver=None):
        return research_receiving.notify(self, retry=retry,
            expected_command=expected_command, deliver=deliver)

    def dispatch(self, request, host, *, follow=True, notify_owner=False, retry_inference=False):
        selected = self.inspect(request)
        if 'original_request' not in selected:
            return selected
        original = research_receiving.original_identifier(selected['original_request'])
        # Keep the observed Host return and its publication in the same original
        # order. Independent inquiries have distinct locks and remain concurrent.
        root = self.root / 'return-receiving' / original
        with research_invocation.exclusive(root, within=self.root) as lock:
            if lock is None:
                return {'status': 'host_active', 'investment_request': request,
                        'original_request': original, 'consumption_owner': self.owner,
                        'owner_receiving_receipt': None}
            return self._dispatch_return(request, host, follow=follow, notify_owner=notify_owner,
                                         retry_inference=retry_inference)

    def _dispatch_return(self, request, host, *, follow, notify_owner, retry_inference):
        """Observe and publish under dispatch's original receiving lock."""
        original = self.inspect(request)['original_request']
        receipt = research_receiving.unpublished_return(self, original)
        if receipt is None:
            try:
                outcome = self._dispatch(request, host, follow=follow, retry_inference=retry_inference)
            except Exception as exc:
                # Preserve the actual caller exception and its receiving duty.
                # Recovery of publication must not retry this failed role.
                receipt = research_receiving.retain_return(self, original,
                    {'status': 'stage_incomplete', **research_invocation.failure_details(exc)})
                try:
                    self._publish_return(request, receipt['outcome'], receipt=receipt['id'], notify=notify_owner)
                except Exception:
                    pass  # The retained return remains due; raise the Host error.
                raise
            receipt = research_receiving.retain_return(self, original, outcome)
        outcome = {**research_receiving.original_outcome(receipt['outcome']),
                   'owner_receiving_receipt': receipt['id']}
        try:
            self._publish_return(request, outcome, receipt=receipt['id'], notify=notify_owner)
        except Exception as exc:
            return {**outcome, 'owner_receiving_error': research_invocation.failure_details(exc)}
        return outcome

    def _dispatch(self, request, host, *, follow=True, retry_inference=False):
        """Execute/re-enter only the original Host entry selected by this owner.

        No output root, Host/runtime selection or successor action is accepted
        from the researcher. The canonical association commits before launch;
        Host locks and original readers own concurrent entry and interruptions.
        """
        selected = self.inspect(request)
        if selected['status'] == 'investment_pending':
            return selected
        original = self.inspect(selected['original_request'])
        entry = original['entry']
        research_host.checked_file(entry['source'])
        for ref in original['materials']:
            research_host.checked_file(ref)
        for decision in original['decisions']:
            for ref in decision['evidence']:
                if 'file' in ref:
                    research_host.checked_file(ref)
        if selected['status'] != 'accepted' and 'original_root' not in selected:
            # A return is the original work's disposition, not its mutable
            # inspection view. Related requests/associations stay in inspect().
            return {'status': original['status'], 'work': original['work'],
                    'decisions': [d for d in original['decisions'] if d['disposition'] != 'association'],
                    'inference_attempted': False, 'investment_request': original['request'],
                    'original_request': original['request'], 'consumption_owner': self.owner}
        task = Path(entry['task'])
        owner_input = self.owner_input(request)
        if entry['program'] in ROLES:
            manifest, files, _ = read_task(task, role=ROLES[entry['program']])
            if entry['program'] == 'lattice-proposal' and owner_input is not None:
                owner_input.check_target(task_context(manifest, files))
            root = self.root / 'calls' / selected['original_request']
        else:
            root = task
        grant = self.binding(selected['work'])
        with investment.transaction(self.database) as db:
            # Bind before entering Host, including a crash before any native
            # directory or a crash after submission but before reply publication.
            db.execute('INSERT OR IGNORE INTO investment_entry VALUES (?,?,?)',
                       (selected['original_request'], str(root), time.time()))
            for workspace in (root, root / 'numerical', root / 'comparison'):
                db.execute('INSERT OR IGNORE INTO investment_surface VALUES (?,?)',
                           (selected['work'], str(workspace)))
        with _host_investment(host, grant, root, owner_input=owner_input):
            # A terminal owner decision cannot renew. Host, under its original
            # lock, decides whether this reservation ever became retained work.
            closure = ({'closed_original': selected}
                       if selected['status'] in {'ended', 'answered'} else {})
            if entry['program'] == 'numerical-episode':
                outcome = host.episode(root, follow=follow, retry_inference=retry_inference, **closure)
            else:
                if entry['program'] == 'lattice-proposal':
                    read = lambda run: study_handoff.read_lattice_decision(run, checkpoint=True, task=task)
                else:
                    from autotqft.lattice import materials
                    from autotqft.realization import proposal_check_program
                    def read(run):
                        ref = json.loads(materials.read(run, 'worker/ledger.json'))['proposal_check']['report']
                        return None if ref is None else proposal_check_program.read_check_product(
                            Path(run) / 'checks', task, report=ref)
                _, outcome = host.receive(entry['program'], task, root, read, follow=follow,
                                          retry_inference=retry_inference, **closure)
        return {**outcome, 'investment_request': request, 'original_request': selected['original_request'],
                'consumption_owner': self.owner}


@contextmanager
def _host_investment(host, grant, root, *, owner_input=None):
    previous = host.investment, host.investment_root
    previous_input = host.owner_input
    if previous[0] is not None and previous != (grant, root):
        raise ValueError('A controlled Host cannot switch its accepted inquiry.')
    if previous[0] is not None and previous_input is not None and (
            owner_input is None or previous_input.manifest.raw != owner_input.manifest.raw):
        raise ValueError('A controlled Host cannot switch its owner input selection.')
    host.investment, host.investment_root = grant, root
    host.owner_input = owner_input
    try:
        yield
    finally:
        host.investment, host.investment_root = previous
        host.owner_input = previous_input


def main():
    """Trusted operator entry; never install it as a research-role shell tool."""
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', required=True, help='Protected program control directory.')
    commands = parser.add_subparsers(dest='operation', required=True)
    create = commands.add_parser('create')
    create.add_argument('--owner', required=True)
    create.add_argument('--purpose', required=True)
    request = commands.add_parser('request')
    request.add_argument('--program', choices=[*ROLES, 'numerical-episode'], required=True)
    request.add_argument('--task', required=True)
    request.add_argument('--purpose', required=True)
    request.add_argument('--material', action='append', default=[])
    request.add_argument('--owner-task', help='Prepared current owner input; frozen with this original inquiry.')
    inspect = commands.add_parser('inspect'); inspect.add_argument('request')
    receiver = commands.add_parser('configure-receiving')
    mode = receiver.add_mutually_exclusive_group(required=True)
    mode.add_argument('--human', action='store_true')
    mode.add_argument('--command-json', help='Local JSON argv; the final argument is attention text.')
    commands.add_parser('returns')
    notify = commands.add_parser('notify-returns')
    notify.add_argument('--retry', action='store_true', help='Retry only after reconciling the original host queue/context.')
    received = commands.add_parser('received'); received.add_argument('request')
    received.add_argument('--token', required=True)
    receipt = commands.add_parser('return-receipt')
    receipt.add_argument('request')
    returned = commands.add_parser('returned')
    returned.add_argument('request')
    returned.add_argument('--outcome', required=True, help='Actual saved original caller outcome JSON; never an intermediate role report.')
    returned.add_argument('--observation', help='return-receipt JSON captured before observing or reviewing this original.')
    returned.add_argument('--notify-owner', action='store_true', help='Execute the configured receiver only from the trusted external host.')
    accept = commands.add_parser('accept')
    accept.add_argument('requests', nargs='+')
    accept.add_argument('--scope', required=True, help='Owner-selected JSON question/purpose/conditions/freedom/return_boundary.')
    accept.add_argument('--reason', required=True)
    associate = commands.add_parser('associate')
    associate.add_argument('request'); associate.add_argument('original')
    associate.add_argument('--reason', required=True)
    for name in ('dispose', 'renew'):
        command = commands.add_parser(name)
        command.add_argument('work'); command.add_argument('--reason', required=True)
        command.add_argument('--evidence', action='append', default=[])
        if name == 'dispose':
            command.add_argument('status', choices=['paused', 'ended', 'answered'])
    dispatch = commands.add_parser('dispatch')
    dispatch.add_argument('request')
    dispatch.add_argument('--runtime', help='Original numerical runtime, only for an episode.')
    dispatch.add_argument('--comparison-runtime')
    dispatch.add_argument('--time-allocation', help='Explicit Host allocation JSON; re-entry inherits the original unless its deadline history is explicitly extended.')
    dispatch.add_argument('--retry-inference', action='store_true',
        help='Explicitly renew the original Host inference retry allowance after inspecting its failure; does not renew investment or time allocation.')
    dispatch.add_argument('--once', action='store_true')
    args = parser.parse_args()
    if args.operation == 'create':
        program = Program.create(args.root, owner=args.owner, purpose=args.purpose)
        result = {'status': 'created', 'owner': program.owner}
    else:
        program = Program(args.root)
        if args.operation == 'request':
            result = program.request(args.program, args.task, purpose=args.purpose,
                                     materials=args.material, owner_task=args.owner_task)
        elif args.operation == 'inspect':
            result = program.inspect(args.request)
        elif args.operation == 'configure-receiving':
            command = None if args.human else json.loads(Path(args.command_json).read_bytes())
            program.configure_receiving(command=command)
            result = {'status': 'receiving_configured', 'owner': program.owner,
                      'receiver': 'human' if command is None else 'operator_command'}
        elif args.operation == 'returns':
            result = {'owner': program.owner, 'pending': program.pending_returns()}
        elif args.operation == 'notify-returns':
            result = {'owner': program.owner, 'pending': program.notify_returns(retry=args.retry)}
        elif args.operation == 'received':
            program.receive_return(args.request, args.token)
            result = {'status': 'received', 'request': args.request, 'token': args.token}
        elif args.operation in {'return-receipt', 'returned'}:
            original = program.inspect(args.request).get('original_request')
            if original is None:
                raise ValueError('Select an associated original inquiry for return receiving.')
            if args.operation == 'returned':
                keywords = {}
                if args.observation is not None:
                    checked = json.loads(Path(args.observation).read_bytes())
                    if checked['original_request'] != original:
                        raise ValueError('The captured observation belongs to another original inquiry.')
                    keywords['expected_receipt'] = checked['receipt']
                program.returned(args.request, json.loads(Path(args.outcome).read_bytes()),
                                 notify=args.notify_owner, **keywords)
            result = {'original_request': original, 'receipt': program.return_receipt(original)}
        elif args.operation == 'accept':
            result = {'work': program.accept(args.requests, scope=json.loads(Path(args.scope).read_bytes()), reason=args.reason)}
        elif args.operation == 'associate':
            program.associate(args.request, args.original, reason=args.reason)
            result = program.inspect(args.request)
        elif args.operation in {'dispose', 'renew'}:
            keywords = dict(reason=args.reason, evidence=args.evidence)
            if args.operation == 'dispose':
                program.dispose(args.work, args.status, **keywords)
            else:
                program.renew(args.work, **keywords)
            result = {'status': args.operation, 'work': args.work}
        else:
            runtime = None if args.runtime is None else json.loads(Path(args.runtime).read_bytes())
            comparison = None if args.comparison_runtime is None else json.loads(Path(args.comparison_runtime).read_bytes())
            allocation = None if args.time_allocation is None else json.loads(Path(args.time_allocation).read_bytes())
            host = research_host.Host(runtime, comparison_runtime=comparison, time_allocation=allocation)
            result = program.dispatch(args.request, host, follow=not args.once,
                                      retry_inference=args.retry_inference)
    print(json.dumps(result, ensure_ascii=False, allow_nan=False, indent=2))


if __name__ == '__main__':
    main()
