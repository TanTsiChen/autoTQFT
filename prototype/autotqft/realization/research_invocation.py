"""Invocation lifetime only: one caller, an explicit return, and the next review.

No scientific state or C job is owned here. Callers supply a step that reads the
original workspace/jobs and returns operational status. Run the calling host in
tmux (or another persistent service); restarting it reads the retained review.
"""

from contextlib import contextmanager
import fcntl
import json
import math
import os
from pathlib import Path
import time


@contextmanager
def exclusive(root):
    """Hold one caller through waiting and invocation; children retain this FD.

    Never unlink the lock: another process may already have opened its inode.
    The descriptor is passed to the inference process, never to C commands.
    """
    with (Path(root) / '.research-host.lock').open('a') as stream:
        try:
            fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            yield None
            return
        # Do not explicitly LOCK_UN: a surviving inference child must continue
        # holding the same open-file-description lock if its caller is killed.
        yield stream.fileno()


def interval(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
        raise ValueError('The review interval must be a finite positive number of seconds.')
    return float(value)


def returned(run, code, review_seconds=300):
    """Read explicit return intent or the current native terminal event only."""
    run = Path(run)
    result = {'status': 'stage_incomplete', 'host': str(run), 'launch_returncode': code}
    terminal = run / 'turn.json'
    turn = json.loads(terminal.read_bytes()) if terminal.is_file() else {}
    if code < 0 or code in (130, 143) or turn.get('kind') in ('interrupted', 'aborted'):
        return {**result, 'status': 'host_interrupted'}
    if (run / 'delivered.json').is_file():
        return {'status': 'delivered', 'host': str(run)}
    if (run / 'pending.json').is_file():
        pending = json.loads((run / 'pending.json').read_bytes())
        review_at = interval(pending['review_at'])
        if not isinstance(pending['reason'], str) or not pending['reason'].strip():
            raise ValueError('A pending invocation needs its reason and next action.')
        return {'status': 'research_pending', 'host': str(run),
                'review_at': review_at, 'reason': pending['reason']}
    if turn.get('kind') == 'blocked':
        return {**result, 'status': 'host_unavailable',
                'next_action': 'Resolve the host permission/input requirement, then resume this same research.'}
    if turn.get('kind') == 'error':
        result['failure'] = turn
        if not turn.get('retryable', False):
            return {**result, 'status': 'host_unavailable',
                    'next_action': 'Correct the inference/runtime failure, then resume this same research.'}
        delay = max(interval(review_seconds), float(turn.get('retry_after_ms', 0)) / 1000)
        return {**result, 'status': 'research_pending', 'review_at': time.time() + delay,
                'reason': 'Retry the transient inference failure; inspect original jobs before new work.'}
    if code == 0 or turn.get('kind') == 'max-tokens':
        return {**result, 'status': 'research_pending',
                'review_at': time.time() + interval(review_seconds),
                'reason': 'The invocation returned without a final delivery; review existing research.'}
    # A startup/configuration failure or unknown process error is actionable,
    # not evidence of failed science and not an invented network retry.
    return {**result, 'next_action': 'Inspect this invocation failure and resume the existing workspace.'}


def supervise(step, state_path, *, follow=True):
    """Call again at the saved attention time, independent of output movement.

    The caller holds exclusive ownership. A one-step/manual caller receives the
    same pending status and deadline; it must arrange re-entry itself. Signals
    interrupt this host, not accepted commands. No job is submitted here.
    """
    path = Path(state_path)
    previous = json.loads(path.read_bytes()) if path.is_file() else {}
    while True:
        if follow and previous.get('status') == 'research_pending':
            delay = previous['review_at'] - time.time()
            if delay > 0:
                time.sleep(delay)
        result = step()
        temporary = path.with_suffix(path.suffix + '.tmp')
        temporary.write_text(json.dumps(result, indent=2) + '\n')
        os.replace(temporary, path)
        if not follow or result.get('status') != 'research_pending':
            return result
        previous = result
