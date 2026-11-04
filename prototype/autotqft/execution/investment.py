"""Protected admission for an externally selected inquiry, not scientific policy.

The owner supplies this binding through protected host configuration. Research
tools never accept a database or work identifier from their arguments. The
database stays outside every research read/write/runtime grant. It contains no
job lifecycle: original commands and their recovery still belong to C.
"""

from contextlib import ExitStack, contextmanager
from pathlib import Path
import sqlite3
import uuid


class InvestmentRequired(PermissionError):
    def __init__(self):
        super().__init__('This inquiry does not admit additional work. Receive original results '
                         'and return the investment request to its consumption owner.')


class InvestmentUnavailable(RuntimeError):
    def __init__(self):
        super().__init__('Investment authority is unavailable. No new work was admitted; '
                         'receive original results and ask the consumption owner to restore control.')


def selection(value):
    if value is None:
        return None
    if not isinstance(value, dict) or set(value) != {'database', 'work'}:
        raise ValueError('Use the owner-selected investment binding.')
    path = value['database']
    if not isinstance(path, str) or not Path(path).is_absolute():
        raise ValueError('Investment authority needs an absolute owner path.')
    try:
        identifier = str(uuid.UUID(value['work']))
    except (ValueError, TypeError, AttributeError):
        raise ValueError('Use the original opaque investment identifier.') from None
    if identifier != value['work']:
        raise ValueError('Use the original opaque investment identifier.')
    return {'database': str(Path(path).resolve()), 'work': identifier}


@contextmanager
def transaction(database):
    """Serialize admission with owner disposition, without creating authority."""
    path = Path(database).resolve(strict=True)
    connection = sqlite3.connect(path.as_uri() + '?mode=rw', uri=True,
                                 isolation_level=None, timeout=30)
    connection.row_factory = sqlite3.Row
    try:
        connection.execute('PRAGMA foreign_keys=ON')
        connection.execute('BEGIN IMMEDIATE')
        yield connection
        connection.commit()
    except BaseException:
        connection.rollback()
        raise
    finally:
        connection.close()


def require_private(value, *, workspace, reads=(), runtime=()):
    """No scientific process can read the authority, replace it or its aliases."""
    grant = selection(value)
    if grant is None:
        return
    original = Path(value['database']).absolute()
    authority = Path(grant['database'])
    workspace = Path(workspace).resolve()
    visible = [workspace, *(Path(p).resolve() for p in [*reads, *runtime])]
    for path in (authority, authority.parent):
        if any(path == root or root in path.parents for root in visible):
            raise ValueError('Investment authority must be outside research file and runtime grants.')
    # A mutable alias can redirect the next owner invocation even when its
    # present target lies outside the workspace.
    pending, checked = [original], set()
    while pending:
        path = pending.pop()
        if path in checked:
            continue
        checked.add(path)
        located = path.parent.resolve() / path.name
        if located == workspace or workspace in located.parents:
            raise ValueError('Investment authority must not use research-writable aliases.')
        pending.extend(path.parents)
        if path.is_symlink():
            pending.append(path.parent / path.readlink())


@contextmanager
def admit(value, workspace, *, original=False):
    """Check at the actual owner, holding acceptance through a new submission.

Original lookup precedes this check. Re-entry may receive an original command
after withdrawal; it cannot select another workspace or admit a new command.
Withdrawal becomes effective when its owner transaction commits. A submission
already admitted under this lock remains an original, including a lost reply.
"""
    grant = selection(value)
    if grant is None:
        yield
        return
    with ExitStack() as control:
        try:
            db = control.enter_context(transaction(grant['database']))
            row = db.execute('SELECT active FROM investment_work WHERE id=?',
                             (grant['work'],)).fetchone()
            surface = db.execute('SELECT 1 FROM investment_surface WHERE work=? AND workspace=?',
                                 (grant['work'], str(Path(workspace).resolve()))).fetchone()
        except (OSError, sqlite3.Error):
            # No authority path or owner decision enters a blind role's reply.
            # Do not relabel a failure of the subsequently admitted command.
            raise InvestmentUnavailable() from None
        if row is None or surface is None or (not original and row['active'] != 1):
            raise InvestmentRequired()
        yield


def active(value, workspace):
    try:
        with admit(value, workspace):
            return True
    except InvestmentRequired:
        return False
