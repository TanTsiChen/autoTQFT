"""Selected Program returns awaiting their original consumption owner.

This is receiving in the existing protected Program, not a scheduler. A local
operator command may queue attention in the owner's existing host. Queueing is
not acknowledgement, a scientific decision, or authority to start more work.
"""
import hashlib
import json
import os
import re
import shlex
import subprocess
import time
import uuid

from autotqft.execution import investment
from autotqft.realization import research_invocation


QUIET = {'research_pending', 'host_active', 'investment_pending'}
UNSPECIFIED = object()
NOTICE_RECEIVING_CHECK = (
    'Check the current pending returns first. If this request has no pending return, '
    'this notice is stale: end its receiving action without rereading evidence, '
    'acknowledging again or repeating a disposition. Preserve any separately '
    'outstanding investment decision; acknowledgement alone does not answer it. ')


def encoded(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False,
                      separators=(',', ':'))


def original_outcome(value):
    """Separate Program's receiving metadata from the observed return.

    Only these reserved top-level fields belong to receiving. Other fields and
    nested scientific evidence remain opaque, including their diagnostics.
    """
    value = dict(value)
    value.pop('owner_receiving_error', None)
    value.pop('owner_receiving_receipt', None)
    return value


def bound_outcome(program, original, outcome):
    """Validate ownership before retention, then canonicalize alias bindings."""
    original_identifier(original)
    if (outcome.get('original_request', original) != original or
            outcome.get('consumption_owner', program.owner) != program.owner):
        raise ValueError('Receive the selected original and its existing owner.')
    return {**original_outcome(outcome), 'investment_request': original,
            'original_request': original, 'consumption_owner': program.owner}


def return_identity(value):
    # Older saved observations can include the caller's receiving diagnostic.
    # Compare their original result without rewriting receipts or attempt state.
    value = original_outcome(value)
    if value.get('status') in {'delivered', 'feedback_ready'}:
        # Cold receiving reads the already committed product without launching
        # a process, so Host legitimately omits the earlier success exit code.
        value.pop('launch_returncode', None)
    return encoded(value)


def configured(program):
    with investment.transaction(program.database) as db:
        return db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='investment_receiver'").fetchone() is not None


def original_identifier(value):
    """An original request is an opaque identifier, never a filesystem path."""
    if not isinstance(value, str) or re.fullmatch('[0-9a-f]{64}', value) is None:
        raise ValueError('Use the original Program request identifier.')
    return value


def configure(program, command):
    """Explicitly select human receiving (None) or an operator-owned argv.

    Each return retains its selected command; later configuration does not
    redirect a pending original. The final argv element is the attention text.
    The external host owns queueing, active turns, credentials and cancellation.
    """
    if command is not None and (not isinstance(command, list) or not command or
            any(not isinstance(v, str) or not v or '\0' in v for v in command)):
        raise ValueError('Select an operator argv list, or explicit human receiving.')
    with investment.transaction(program.database) as db:
        db.execute('CREATE TABLE IF NOT EXISTS investment_receiver (id INTEGER PRIMARY KEY CHECK(id=1), command TEXT NOT NULL)')
        db.execute('''CREATE TABLE IF NOT EXISTS investment_return (
            ordinal INTEGER PRIMARY KEY, request TEXT NOT NULL, token TEXT NOT NULL,
            outcome TEXT NOT NULL, command TEXT NOT NULL, returned_at REAL NOT NULL,
            attempted_at REAL, notified_at REAL, notification_error TEXT, received_at REAL,
            UNIQUE(request, token))''')
        db.execute('INSERT OR REPLACE INTO investment_receiver VALUES (1,?)', (encoded(command),))


def retain_return(program, original, outcome):
    """Retain one observed caller return before attempting database publication.

    Called under Program's original lock. This small operational receipt holds
    the return and its evidence locators, never a second scientific workspace.
    It also survives a database outage. A publication marker in that database
    is committed with Search/outbox changes, so recovery after either side of
    commit cannot turn an old receipt into a newly selected scientific attempt.
    """
    path = program.root / 'return-receiving' / original_identifier(original) / 'return.json'
    # Validate now; canonical identity is for publication/comparison. Keep the
    # caller's selected alias in its observed return, as dispatch did before.
    bound_outcome(program, original, outcome)
    receipt = {'id': uuid.uuid4().hex, 'outcome': original_outcome(outcome)}
    temporary = path.with_suffix('.tmp')
    with temporary.open('w') as stream:
        stream.write(encoded(receipt)+'\n')
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, path)
    return receipt


def retained_return(program, original):
    """Read the atomically retained observation, including a published one."""
    path = program.root / 'return-receiving' / original_identifier(original) / 'return.json'
    if not path.exists():
        return None
    return json.loads(path.read_bytes())


def unpublished_return(program, original):
    """Read an outstanding publication, without invoking Host or inspecting jobs."""
    from autotqft.realization import research_search
    receipt = retained_return(program, original)
    if receipt is None:
        return None
    with investment.transaction(program.database) as db:
        if db.execute("SELECT 1 FROM sqlite_master WHERE name='investment_publication'").fetchone():
            row = db.execute('SELECT receipt FROM investment_publication WHERE request=?', (original,)).fetchone()
            if (row is not None and row['receipt'] == receipt['id'] and
                    not research_search.initial_return_missing(db, original)):
                return None
    return receipt


def publish(program, request, outcome, *, receipt=None):
    """Retain an actual caller return; never manufacture delivery or dispatch.

    A trusted existing caller may publish its original saved return at an
    explicit adoption boundary. Scientific roles cannot use this owner API.
    """
    from autotqft.realization import research_search
    selected = program.inspect(request)
    if 'original_request' not in selected:
        return
    original = original_identifier(selected['original_request'])
    # Alias dispatches refer to the same return, not another attention event.
    value = bound_outcome(program, original, outcome)
    raw = encoded(value)
    with investment.transaction(program.database) as db:
        if receipt is not None:
            db.execute('CREATE TABLE IF NOT EXISTS investment_publication (request TEXT PRIMARY KEY, receipt TEXT NOT NULL)')
            prior = db.execute('SELECT receipt FROM investment_publication WHERE request=?', (original,)).fetchone()
            if prior is not None and prior['receipt'] == receipt:
                # Program publication may precede this selected Search entry.
                # Receive it once, preserving the existing notice and receipt;
                # a ready retry still retains its previous outcome and is not
                # initial receiving.
                if research_search.initial_return_missing(db, original):
                    _publish_return(db, original, value, raw, initial=True)
                return
        # Search, outbox and publication confirmation share one transaction.
        # Failure leaves the retained caller return due, not another Host call.
        _publish_return(db, original, value, raw)
        if receipt is not None:
            db.execute('INSERT OR REPLACE INTO investment_publication VALUES (?,?)', (original, receipt))


def _publish_return(db, original, value, raw, *, initial=False):
    from autotqft.realization import research_search
    receiver = db.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name='investment_receiver'").fetchone()
    latest = None if receiver is None else db.execute(
        'SELECT ordinal,outcome,token FROM investment_return WHERE request=? ORDER BY ordinal DESC LIMIT 1',
        (original,)).fetchone()
    reuse = (initial and latest is not None and
             return_identity(json.loads(latest['outcome'])) == return_identity(value))
    search_token = research_search.record_return(db, original, value,
        existing_token=latest['token'] if reuse else None)
    if receiver is None or reuse:
        return
    if latest is not None:
        previous = json.loads(latest['outcome'])
        if (search_token is None and return_identity(previous) == return_identity(value) or
                previous.get('status') in QUIET and value.get('status') in QUIET):
            return
    # Quiet progress is retained once, without attention. A changed-away-and-
    # back return and an explicit Search retry are distinct from cold rereads.
    token = search_token or hashlib.sha256(
        (raw+'\0'+str(0 if latest is None else latest['ordinal'])).encode()).hexdigest()
    command = db.execute('SELECT command FROM investment_receiver WHERE id=1').fetchone()['command']
    db.execute('''INSERT INTO investment_return
        (request,token,outcome,command,returned_at) VALUES (?,?,?,?,?)''',
               (original, token, raw, command, time.time()))


def pending(program):
    """Current unreceived returns; superseded operational results stay historical."""
    if not configured(program):
        return []
    with investment.transaction(program.database) as db:
        rows = db.execute('''SELECT * FROM investment_return r WHERE received_at IS NULL
            AND ordinal=(SELECT MAX(ordinal) FROM investment_return WHERE request=r.request)
            ORDER BY ordinal''').fetchall()
    return [{k: json.loads(v) if k == 'outcome' else v for k, v in dict(row).items()
             if k != 'command'} for row in rows if json.loads(row['outcome']).get('status') not in QUIET]


def received(program, request, token):
    """Acknowledge reading this return, independently of the investment decision."""
    original = program.inspect(request).get('original_request')
    if not configured(program) or original is None:
        raise ValueError('Select an original pending return.')
    with investment.transaction(program.database) as db:
        row = db.execute('SELECT * FROM investment_return WHERE request=? ORDER BY ordinal DESC LIMIT 1',
                         (original,)).fetchone()
        if row is None or row['token'] != token:
            raise ValueError('Receive the current original return, not a superseded result.')
        db.execute('UPDATE investment_return SET received_at=COALESCE(received_at,?) WHERE ordinal=?',
                   (time.time(), row['ordinal']))


def attention(program, row):
    root, request, token = (shlex.quote(str(v)) for v in
                            (program.root, row['request'], row['token']))
    return (
        f'An original inquiry has returned to consumption owner {program.owner}. '
        f'Request {row["request"]}; return {row["token"]}; '
        f'status {row["outcome"]["status"]}. '
        'Receive its original scientific/operational evidence in this SAME owner context. '
        f'Read: python -m autotqft.realization.research_investment --root {root} returns. '
        f'{NOTICE_RECEIVING_CHECK}'
        'After reading the referenced originals, acknowledge this exact return with '
        f'python -m autotqft.realization.research_investment --root {root} received '
        f'{request} --token {token}. '
        'Record the consequential decision separately through the existing Program. '
        'This notice does not renew investment, authorize a successor or replacement, '
        'change an allocation, or declare a scientific result. Preserve jobs and context. '
        'If this return was superseded, receive the current one instead. '
        'No other-owner progress scan is needed.')


def obsolete_notices(program, messages):
    """Identify exact queued notices already received or superseded here.

    This is a read of the selected Program, not acknowledgement or disposition.
    Unknown/edited messages remain with the native owner. Accept the original
    notice wording too: those messages can already be queued during adoption.
    """
    obsolete = []
    if not configured(program):
        return obsolete
    with investment.transaction(program.database) as db:
        for identifier, message in messages.items():
            match = re.match(
                r'An original inquiry has returned to consumption owner .*?\. '
                r'Request ([0-9a-f]{64}); return ([0-9a-f]{64}); status ', message)
            if match is None:
                continue
            row = db.execute('SELECT * FROM investment_return WHERE request=? AND token=?',
                             match.groups()).fetchone()
            if row is None:
                continue
            expected = attention(program, {**dict(row), 'outcome': json.loads(row['outcome'])})
            if message not in (expected, expected.replace(NOTICE_RECEIVING_CHECK, '', 1)):
                continue
            latest = db.execute('SELECT MAX(ordinal) FROM investment_return WHERE request=?',
                                (row['request'],)).fetchone()[0]
            if row['received_at'] is not None or row['ordinal'] < latest:
                obsolete.append(identifier)
    return obsolete


def notify(program, *, retry=False, expected_command=None, deliver=None):
    """Queue each pending return once, without waiting for inference.

    Commit attempted_at before the external call. After a lost acknowledgement,
    retain the visible uncertain delivery; never blindly enqueue another model
    turn. An operator may retry after checking the original host's queue/context.
    A successful command only establishes notification, not owner receiving.
    """
    if not configured(program):
        return []
    lock_root = program.root / 'owner-receiving'
    with research_invocation.exclusive(lock_root, within=program.root) as lock:
        if lock is None:
            return pending(program)
        for row in pending(program):
            # No path is derived from a mutable return row in this external host.
            try:
                original_identifier(row['request'])
                original = program.inspect(row['request'])
                if original.get('original_request') != row['request']:
                    raise ValueError('Notify the original Program request, not an alias.')
            except ValueError as exc:
                with investment.transaction(program.database) as db:
                    db.execute('UPDATE investment_return SET notification_error=? WHERE ordinal=?',
                               (str(exc), row['ordinal']))
                continue
            notify_one(program, row, retry=retry, expected_command=expected_command,
                       deliver=deliver or send_notice)
    return pending(program)


def notify_one(program, row, *, retry, expected_command, deliver):
    """Called under the selected Program's notification lock."""
    with investment.transaction(program.database) as db:
        current = db.execute('SELECT * FROM investment_return WHERE request=? ORDER BY ordinal DESC LIMIT 1',
                             (row['request'],)).fetchone()
        if current['ordinal'] != row['ordinal']:
            return
        if current['received_at'] is not None or current['notified_at'] is not None:
            return
        from autotqft.realization import research_search
        if not research_search.return_committed(db, row['request'], json.loads(current['outcome'])):
            return
        command = json.loads(current['command'])
        if command is None or (current['attempted_at'] is not None and not retry):
            return
        if expected_command is not None and command != expected_command:
            db.execute('UPDATE investment_return SET notification_error=? WHERE ordinal=?',
                       ('Receiver command differs from the external host selection.', row['ordinal']))
            return
        if expected_command is not None:
            command = expected_command  # Execute the host's pinned argv, never mutable research configuration.
        db.execute('UPDATE investment_return SET attempted_at=?,notification_error=NULL WHERE ordinal=?',
                   (time.time(), row['ordinal']))
    error = deliver(command, attention(program, row))
    with investment.transaction(program.database) as db:
        db.execute('UPDATE investment_return SET notified_at=?,notification_error=? WHERE ordinal=?',
                   (time.time() if error is None else None, error, row['ordinal']))


def send_notice(command, message):
    """Run an operator-selected receiver; success is not owner acknowledgement."""
    try:
        result = subprocess.run([*command, message],
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
            timeout=30, text=True)
        if result.returncode:
            return f'Receiver command exited {result.returncode}: {result.stderr[-4000:]}'
    except (OSError, subprocess.TimeoutExpired) as exc:
        return f'{type(exc).__name__}: {exc}'
