"""Continuing-search receiving for the trusted consumption owner.

An optional position in an existing Program, not investment authority, a research
planner or a scheduler. Owner decisions select already accepted originals. Host
owns their execution, waiting and recovery; a returned inquiry leaves an explicit
owner decision instead of completing the search.
"""
from contextlib import contextmanager
import hashlib
import json
import math
from pathlib import Path
import time

from autotqft.execution import investment
from autotqft.realization import research_host, research_invocation, research_receiving
from autotqft.realization.research_investment import Program


# Program returns either a received Worker product or a completed episode's
# feedback. A product retained during interruption is not yet either return.
DELIVERED = frozenset({'delivered', 'feedback_ready'})


def encoded(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)


class StaleDecision(ValueError):
    """The owner must receive the newer original result before deciding again."""


def retained_position(db):
    """Read an explicitly created Search in an existing Program transaction."""
    if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='continuing_search'").fetchone() is None:
        return None
    row = db.execute('SELECT state FROM continuing_search WHERE id=1').fetchone()
    return None if row is None else json.loads(row['state'])


def initial_return_missing(db, request):
    """A selected entry has never received an outcome, unlike a ready retry."""
    state = retained_position(db)
    return (state is not None and state['disposition'] != 'complete' and
            request in state['entries'] and state['entries'][request]['outcome'] is None)


def record_return(db, request, outcome, *, existing_token=None):
    """Commit a selected observation and return its new receiving token, if any.

    Explicit reselection makes the original ready again. An identical failure
    after that boundary is a new return; cold rereading an unchanged position is
    not. Count substantive returns per original, not global owner decisions or
    polls, so an old acknowledgement cannot receive a later identical failure.
    A completed Search keeps its final position; Program receives later returns.
    First adoption can share an already published Program token without creating
    a second notice or changing its acknowledgement/uncertain-send state.
    """
    state = retained_position(db)
    if state is None or state['disposition'] == 'complete' or request not in state['entries']:
        return
    entry = state['entries'][request]
    auto_receive = outcome.get('status') in {'research_pending', 'host_active'}
    if (entry['outcome'] is not None and entry['ready'] == auto_receive and
            research_receiving.return_identity(entry['outcome']) == research_receiving.return_identity(outcome)):
        return
    token = None
    if not auto_receive:
        entry['return_serial'] = entry.get('return_serial', 0) + 1
        token = existing_token or hashlib.sha256(encoded([request, entry['return_serial'],
            research_receiving.return_identity(outcome)]).encode()).hexdigest()
    entry.update(outcome=outcome, ready=auto_receive, review=token)
    db.execute('UPDATE continuing_search SET state=? WHERE id=1', (encoded(state),))
    return token


def return_committed(db, request, outcome):
    """Require a matching live Search position; completed Searches stay closed.

    A later Program return still has its own notification and acknowledgement,
    without creating a decision in the completed Search or reopening it.
    """
    state = retained_position(db)
    if state is None or state['disposition'] == 'complete' or request not in state['entries']:
        return True
    saved = state['entries'][request]['outcome']
    return saved is not None and research_receiving.return_identity(saved) == research_receiving.return_identity(outcome)


class Search:
    """Owner-only continuing search associated with one protected Program.

    State uses the same protected database, but never grants or renews investment.
    Other Program consumers remain unchanged. Calls may progress concurrently for
    different selected originals; the existing caller handles each original.
    """
    def __init__(self, program):
        self.program = program
        self.status()  # Refuse an uninitialized search; never silently adopt work.

    @classmethod
    def create(cls, program):
        state = {'revision': 0, 'disposition': 'active', 'entries': {},
                 'reason': 'Receive an explicit owner selection.', 'review_at': None}
        with investment.transaction(program.database) as db:
            db.execute('CREATE TABLE IF NOT EXISTS continuing_search (id INTEGER PRIMARY KEY CHECK(id=1), state TEXT NOT NULL)')
            db.execute('CREATE TABLE IF NOT EXISTS continuing_search_decision (revision INTEGER PRIMARY KEY, decision TEXT NOT NULL, decided_at REAL NOT NULL)')
            if db.execute('SELECT 1 FROM continuing_search').fetchone():
                raise ValueError('Reopen the existing search; do not reset its decisions.')
            db.execute('INSERT INTO continuing_search VALUES (1,?)', (encoded(state),))
        return cls(program)

    @contextmanager
    def state(self):
        with investment.transaction(self.program.database) as db:
            row = db.execute('SELECT state FROM continuing_search WHERE id=1').fetchone()
            if row is None:
                raise ValueError('Create the owner-selected search explicitly.')
            value = json.loads(row['state'])
            yield db, value

    def status(self):
        with self.state() as (_, state):
            return self.view(state)

    @staticmethod
    def view(state):
        entries = state['entries']
        ready = [r for r, e in entries.items() if e['ready']]
        reviews = [{'request': r, 'return': e['review'], 'outcome': e['outcome']}
                   for r, e in entries.items() if e['review'] is not None]
        mode = state['disposition']
        if mode == 'complete':
            status = 'search_complete'
        elif mode == 'paused':
            status = 'search_paused'
        elif mode == 'waiting' and time.time() < state['review_at']:
            status = 'search_waiting'
        elif mode == 'waiting' or reviews or not ready:
            status = 'search_decision_required'
        else:
            status = 'search_active'
        return {**state, 'status': status, 'ready': ready, 'returns': reviews}

    def decide(self, *, revision, reason, requests=(), received=(),
               disposition='active', review_at=None, evidence=()):
        """Persist owner selection before dispatch, or an explicit search pause.

        New requests are accepted Program originals. Reselecting an existing
        entry receives that original or its changed disposition; it never renews
        investment. received contains exact return tokens from status(); a
        changed selected result invalidates that stale decision. No return token
        is required to admit a useful independent parallel inquiry. The revision
        serializes owner decisions, not unrelated background observations.
        """
        if not isinstance(reason, str) or not reason.strip():
            raise ValueError('Explain the consequential owner decision.')
        if not isinstance(disposition, str) or disposition not in {'active', 'waiting', 'paused', 'complete'}:
            raise ValueError('Select the overall search disposition.')
        if isinstance(revision, bool) or not isinstance(revision, int) or revision < 0:
            raise ValueError('Use the original integer search revision.')
        if any(not isinstance(values, (list, tuple)) or any(not isinstance(v, str) for v in values)
               for values in (requests, received)):
            raise ValueError('Select original request and return identifiers as lists.')
        if requests and disposition != 'active':
            raise ValueError('Only an active search selects new dispatches.')
        if disposition == 'waiting':
            if (isinstance(review_at, bool) or not isinstance(review_at, (int, float))
                    or not math.isfinite(review_at) or review_at <= time.time()):
                raise ValueError('A wait needs a finite future owner review time.')
        elif review_at is not None:
            raise ValueError('Only waiting carries an owner review time.')
        selected = []
        originals = {}
        for request in requests:
            original = self.program.inspect(request)
            if 'original_request' not in original:
                raise ValueError('Select already accepted work; search continuation grants no authority.')
            selected.append(original['original_request'])
            originals[original['original_request']] = original
        if len(set(selected)) != len(selected) or len(set(received)) != len(received):
            raise ValueError('Select distinct originals and original returns.')
        references = [research_host.selected_file(p) for p in evidence]
        with self.state() as (db, state):
            if revision != state['revision']:
                raise StaleDecision('Receive the current search position before making this decision.')
            if state['disposition'] == 'complete':
                raise ValueError('A completed search cannot silently restart.')
            current = {e['review'] for e in state['entries'].values() if e['review'] is not None}
            if not set(received).issubset(current):
                raise StaleDecision('Receive the exact original return, not a superseded decision.')
            returns = {r: e['outcome'] for r, e in state['entries'].items() if e['review'] in received}
            for entry in state['entries'].values():
                if entry['review'] in received:
                    entry['review'] = None
            for request in selected:
                entry = state['entries'].get(request)
                if entry is None and originals[request]['status'] != 'accepted':
                    raise ValueError('Select already accepted work; search continuation grants no authority.')
                if entry and entry['review'] is not None:
                    raise ValueError('Receive the original return before resuming it.')
                if entry and (entry['outcome'] or {}).get('status') in DELIVERED:
                    raise ValueError('Receive the completed original; a different inquiry needs its own acceptance.')
                if entry is None:
                    entry = {'outcome': None, 'review': None, 'ready': True, 'dispatch_intent_at': None}
                    state['entries'][request] = entry
                entry['ready'] = True
            if disposition == 'complete' and any(
                    e['ready'] or e['review'] or
                    (e['outcome'] or {}).get('status') not in DELIVERED | {'ended', 'answered'}
                    for e in state['entries'].values()):
                raise ValueError('Receive selected originals and outstanding decisions before completing the search.')
            state.update(disposition=disposition, reason=reason, review_at=review_at,
                         revision=state['revision'] + 1)
            decision = {'reason': reason, 'requests': selected, 'received': list(received),
                        'returns': returns, 'disposition': disposition,
                        'review_at': review_at, 'evidence': references}
            db.execute('INSERT INTO continuing_search_decision VALUES (?,?,?)',
                       (state['revision'], encoded(decision), time.time()))
            db.execute('UPDATE continuing_search SET state=? WHERE id=1', (encoded(state),))
            return self.view(state)

    def run(self, request, host, *, follow=True, **options):
        """Run/re-enter one selected original; return the whole search position.

        Selection survives a crash before entry. After an uncertain entry or lost
        receiving publication, Program republishes its retained return before
        another Host entry. No owner decision
        is inferred from elapsed time, a role's stop, or operational recovery.
        """
        selected = self.program.inspect(request)
        if 'original_request' not in selected:
            raise ValueError('Receive an accepted original before dispatch.')
        original = selected['original_request']
        lock_root = self.program.root / 'search-receiving' / original
        with research_invocation.exclusive(lock_root, within=self.program.root) as lock:
            if lock is None:
                return {**self.status(), 'receiving_active': original}
            with self.state() as (db, state):
                entry = state['entries'].get(original)
                if entry is None:
                    raise ValueError('Receive an explicit owner selection before dispatch.')
                if not entry['ready']:
                    return self.view(state)
                # Commit selection-to-dispatch before releasing the decision lock.
                # A later pause preserves this admitted original, not a new one.
                if state['disposition'] != 'active' and entry['dispatch_intent_at'] is None:
                    if 'original_root' not in selected:
                        return self.view(state)
                if entry['dispatch_intent_at'] is None:
                    entry['dispatch_intent_at'] = time.time()
                    db.execute('UPDATE continuing_search SET state=? WHERE id=1', (encoded(state),))
            outcome = self.program.dispatch(original, host, follow=follow, notify_owner=False, **options)
            if 'owner_receiving_error' in outcome:
                # Program retained the observed return before publication;
                # this selected entry remains ready to receive that return.
                return {**self.status(), 'owner_receiving_error': outcome['owner_receiving_error']}
            return self.status()

    def advance(self, host_for, *, decision=None, follow=False, **options):
        """Execute an owner's selected entries, or resume the persisted selection.

        host_for is trusted operator setup for each original, not a research
        planner. No owner callback, model invocation or new question is inferred.
        Use run() concurrently for independently selected entries when useful;
        this convenience entry submits no parallelism or resource policy.
        """
        snapshot = self.status() if decision is None else self.decide(**decision)
        errors = {}
        for request in snapshot['ready']:
            entry = snapshot['entries'][request]
            if (snapshot['disposition'] != 'active' and entry['dispatch_intent_at'] is None
                    and 'original_root' not in self.program.inspect(request)):
                continue
            result = self.run(request, host_for(request), follow=follow, **options)
            if 'owner_receiving_error' in result:
                errors[request] = result['owner_receiving_error']
        return {**self.status(), **({'owner_receiving_errors': errors} if errors else {})}

    def record(self, request, outcome, *, expected_receipt=research_receiving.UNSPECIFIED):
        """Publish a trusted original observation with its Program return."""
        if request not in self.status()['entries']:
            raise ValueError('Receive an explicitly selected original.')
        self.program.returned(request, outcome, expected_receipt=expected_receipt)


def main():
    """Trusted owner entry, kept outside all scientific-role grants."""
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', required=True, help='Existing protected Program root.')
    commands = parser.add_subparsers(dest='operation', required=True)
    commands.add_parser('create')
    commands.add_parser('status')
    choose = commands.add_parser('decide')
    choose.add_argument('--revision', type=int, required=True)
    choose.add_argument('--reason', required=True)
    choose.add_argument('--request', action='append', default=[])
    choose.add_argument('--received', action='append', default=[])
    choose.add_argument('--disposition', default='active', choices=['active', 'waiting', 'paused', 'complete'])
    choose.add_argument('--review-at', type=float)
    choose.add_argument('--evidence', action='append', default=[])
    run = commands.add_parser('run')
    run.add_argument('request', nargs='?', help='Omit to advance all explicitly selected entries.')
    run.add_argument('--runtime')
    run.add_argument('--comparison-runtime')
    run.add_argument('--time-allocation')
    run.add_argument('--once', action='store_true')
    args = parser.parse_args()
    program = Program(args.root)
    if args.operation == 'create':
        result = Search.create(program).status()
    else:
        search = Search(program)
        if args.operation == 'status':
            result = search.status()
        elif args.operation == 'decide':
            result = search.decide(revision=args.revision, reason=args.reason, requests=args.request,
                                   received=args.received, disposition=args.disposition,
                                   review_at=args.review_at, evidence=args.evidence)
        else:
            def read(path):
                return None if path is None else json.loads(Path(path).read_bytes())
            def host_for(request):
                return research_host.Host(read(args.runtime), comparison_runtime=read(args.comparison_runtime),
                                          time_allocation=read(args.time_allocation))
            result = (search.run(args.request, host_for(args.request), follow=not args.once)
                      if args.request else search.advance(host_for, follow=not args.once))
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
