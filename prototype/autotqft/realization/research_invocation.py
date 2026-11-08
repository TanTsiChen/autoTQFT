"""Invocation lifetime only: one caller, an explicit return, and the next review.

No scientific state or C job is owned here. Callers supply a step that reads the
original workspace/jobs and returns operational status. Run the calling host in
tmux (or another persistent service); restarting it reads the retained review.
"""

from contextlib import ExitStack, contextmanager
import fcntl
import json
import logging
import math
import os
from pathlib import Path
import subprocess
import tempfile
import time

from autotqft.execution.grants import time_allocation as checked_allocation, time_continuation


# Operational outcomes that do not authorize another scientific dispatch.
# The caller revisits research_pending at its review or read-only observation time.
INCOMPLETE = frozenset({'stage_incomplete', 'host_interrupted', 'host_unavailable',
                        'host_active', 'research_pending', 'research_allocation_expired',
                        'investment_required'})

# Access is an operational precondition, not an agent-selected review interval.
# Keep a fixed short cadence; inference failures have their own bounded policy.
ACCESS_RETRY_SECONDS = 30
JOB_OBSERVATION_SECONDS = 30
JOB_OBSERVATION_TIMEOUT_SECONDS = 15


def access_wait(error):
    """Schedule a read-only access observation, never a replay of an operation."""
    return {'status': 'research_pending', 'wait_for': 'remote_access',
            'review_at': time.time() + ACCESS_RETRY_SECONDS,
            'reason': 'Remote file access is unavailable. Waiting without inference; '
                      'on recovery inspect original jobs/files before new work.',
            'control_error': error}


def failure_details(error):
    """Bounded diagnosis for private receiving records, without argv/env/stdout.

    Native stderr and validation messages may contain private operational facts;
    publication still requires a reviewed summary. These facts neither classify
    retryability nor determine whether an uncertain remote action took effect.
    """
    result = {'error_type': type(error).__name__}
    detail = getattr(error, 'stderr', None)
    if isinstance(error, subprocess.CalledProcessError):
        result['exit_code'] = error.returncode
        fallback = 'Command failed; inspect the original operation and its retained output.'
    elif isinstance(error, subprocess.TimeoutExpired):
        result['timeout_seconds'] = error.timeout
        fallback = 'Operation timed out; its remote effects may be unknown. Inspect original work before re-entry.'
    elif isinstance(error, OSError):
        if error.errno is not None:
            result['errno'] = error.errno
        fallback = error.strerror or type(error).__name__
    else:
        fallback = str(error) or type(error).__name__
    if isinstance(detail, bytes):
        detail = detail[-16000:].decode('utf-8', errors='replace')
    result['error_message'] = (detail if isinstance(detail, str) and detail.strip() else fallback)[-4000:]
    return result


def check_invocation_root(run_root, *, context, extra_outputs=()):
    """Keep recovery outputs outside the original invocation and its parents."""
    source = Path(context).resolve()
    for target in (run_root, *extra_outputs):
        destination = Path(target).resolve()
        if destination == source or source in destination.parents or destination in source.parents:
            raise ValueError('A resumed research invocation needs a separate output root.')


@contextmanager
def exclusive(root, *, within=None, blocking=False):
    """Hold one caller through waiting and invocation; children retain this FD.

    Never unlink the lock: another process may already have opened its inode.
    The descriptor is passed to the inference process, never to C commands.
    Pure return publication may wait for ordering; Host admission stays nonblocking.
    """
    # External receiving operates on a selected Program containing mutable
    # research data. Open its lock components relative to the selected directory
    # without following links, including a link substituted between checks.
    with ExitStack() as stack:
        if within is None:
            stream = stack.enter_context((Path(root) / '.research-host.lock').open('a'))
        else:
            parts = Path(root).relative_to(within).parts
            if any(part in {'', '.', '..'} for part in parts):
                raise ValueError('Keep the receiving lock inside its selected Program.')
            flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
            directory = os.open(within, flags)
            stack.callback(os.close, directory)
            for part in parts:
                try:
                    os.mkdir(part, mode=0o700, dir_fd=directory)
                except FileExistsError:
                    pass
                directory = os.open(part, flags, dir_fd=directory)
                stack.callback(os.close, directory)
            descriptor = os.open('.research-host.lock', os.O_WRONLY | os.O_APPEND |
                                 os.O_CREAT | os.O_NOFOLLOW, 0o600, dir_fd=directory)
            stream = stack.enter_context(os.fdopen(descriptor, 'a'))
        try:
            fcntl.flock(stream, fcntl.LOCK_EX | (0 if blocking else fcntl.LOCK_NB))
        except BlockingIOError:
            yield None
            return
        # Do not explicitly LOCK_UN: a surviving inference child must continue
        # holding the same open-file-description lock if its caller is killed.
        yield stream.fileno()


def inherit_allocation(previous, selected):
    """Recover the original window unless its history is explicitly extended."""
    previous, selected = checked_allocation(previous), checked_allocation(selected)
    selected = previous if selected is None else selected
    if not time_continuation(previous, selected):
        raise ValueError('Preserve the original time allocation or explicitly extend its deadline history.')
    return selected


def bind_allocation(root, selected):
    """Retain caller allocation state, including stages refused before inference.

    Call with the existing caller lock, or while preparing a fresh caller root.
    This record never creates an invocation or rewrites scientific evidence and
    historical invocation grants retain every actual selection separately.
    """
    path = Path(root) / 'time-allocation.json'
    previous = checked_allocation(json.loads(path.read_bytes())) if path.exists() else None
    selected = inherit_allocation(previous, selected)
    if selected != previous:
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=path.parent,
                                         prefix='.time-allocation-', delete=False) as stream:
            temporary = Path(stream.name)
            try:
                stream.write(json.dumps(selected, ensure_ascii=False, sort_keys=True,
                                        indent=2, allow_nan=False) + '\n')
                stream.flush()
                os.fsync(stream.fileno())
                stream.close()
                os.replace(temporary, path)
            finally:
                temporary.unlink(missing_ok=True)
    return selected


def interval(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
        raise ValueError('The review interval must be a finite positive number of seconds.')
    return float(value)


def read_pause(path, review_seconds=300):
    """Read attention timing and render advisory notes without changing them.

    A malformed attention record needs another agent review, not abandoned
    research. This fallback does not accept a product or touch numerical jobs.
    """
    path = Path(path)
    try:
        pending = json.loads(path.read_bytes())
        review_at = interval(pending['review_at'])
        reason = pending.get('reason')
        if not isinstance(reason, str):
            reason = json.dumps(reason, ensure_ascii=False) if reason is not None else ''
        result = {'review_at': review_at, 'reason': reason.strip() or
                  'Review the original jobs and output; no handoff note was supplied.'}
        jobs = pending.get('review_jobs', [])
        if (not isinstance(jobs, list) or any(not isinstance(name, str) or
                name in {'', '.', '..'} or '/' in name or '\0' in name for name in jobs)):
            raise ValueError('Select original command names for early result review.')
        if jobs:
            result.update(review_jobs=list(dict.fromkeys(jobs)), observe_at=time.time())
        return result
    except (OSError, ValueError, KeyError, TypeError) as exc:
        error = f'{type(exc).__name__}: {exc}'
        return {'review_at': time.time() + interval(review_seconds),
                'reason': f'Invalid attention record {path}: {error}. Review original jobs and output; '
                          'record a new pause with a valid interval if later attention is needed.',
                'attention_error': error}


def invoke(run, launch, read, review_seconds=300):
    """Invoke once, receive a selected product, then decide continuation.

    The supplied reader owns input/evidence validation and may return None
    when no delivery was made. A reader failure is never a scientific verdict.
    There are no retries or product writes here. Explicit later reuse calls the
    product reader directly; it does not replay an old interruption.
    """
    launch_error = None
    try:
        code = launch()
    except KeyboardInterrupt:
        code = 130
    except OSError as exc:
        code, launch_error = None, failure_details(exc)
    error = None
    try:
        delivery = read()
    except (OSError, ValueError, KeyError) as exc:
        delivery, error = None, failure_details(exc)
    outcome = returned(run, code, review_seconds, delivered=delivery is not None)
    if error is not None:
        outcome = {'status': 'host_interrupted' if outcome['status'] == 'host_interrupted'
                   else 'stage_incomplete', 'host': str(run), 'launch_returncode': code,
                   **error}
    if launch_error is not None:
        outcome.update(('launch_' + key, value) for key, value in launch_error.items())
    if code != 0 or error is not None:
        logging.getLogger(__name__).warning(
            'Research invocation %s: returncode=%s, delivery_available=%s, disposition=%s',
            Path(run).name, code, delivery is not None, outcome['status'])
    return delivery, {**outcome, 'delivery_available': delivery is not None}


def returned(run, code, review_seconds=300, *, delivered=False):
    """Read invocation intent; only a checked delivery can authorize progress."""
    run = Path(run)
    result = {'status': 'stage_incomplete', 'host': str(run), 'launch_returncode': code}
    if type(code) is int and (code < 0 or code in (130, 143)):
        return {**result, 'status': 'host_interrupted'}
    terminal = run / 'turn.json'
    turn = json.loads(terminal.read_bytes()) if terminal.is_file() else {}
    # The ordinary-file adapter records turn.json; the Worker adapter retains
    # the same terminal fact in its existing invocation manifest.
    manifest = run / 'autotqft-dsh-run.json'
    if not turn and manifest.is_file():
        body = json.loads(manifest.read_bytes())['body']
        session = body.get('session', {})
        turn = {**session.get('inference_failure', {}), 'kind': session.get('turn_end_kind')}
        if body.get('terminal', {}).get('state') == 'interrupted':
            turn = {'kind': 'interrupted'}
    if turn.get('kind') in ('interrupted', 'aborted'):
        return {**result, 'status': 'host_interrupted'}
    if delivered:
        return {**result, 'status': 'delivered'}
    access = run / 'access-failure.json'
    if access.is_file():
        # The adapter records an operational failure, not research_pause. The
        # caller chooses the next probe time; no model-provided delay is read.
        return {**result, **access_wait(json.loads(access.read_bytes()))}
    if (run / 'pending.json').is_file():
        return {'status': 'research_pending', 'host': str(run),
                **read_pause(run / 'pending.json', review_seconds)}
    if turn.get('kind') == 'blocked':
        return {**result, 'status': 'host_unavailable',
                'next_action': 'Resolve the host permission/input requirement, then resume this same research.'}
    if turn.get('kind') == 'error':
        result['failure'] = turn
        # Retryability describes the failure class; an exhausted Worker has
        # already withdrawn automatic re-entry through its recovery disposition.
        if not turn.get('retryable', False) or turn.get('recovery') == 'operator_action_required':
            return {**result, 'status': 'host_unavailable',
                    'next_action': 'Correct the inference/runtime failure, then resume this same research.'}
        delay = max(interval(review_seconds), float(turn.get('retry_after_ms', 0)) / 1000)
        return {**result, 'status': 'research_pending', 'review_at': time.time() + delay,
                'retry_delay_seconds': delay,
                'reason': 'Retry the transient inference failure; inspect original jobs before new work.'}
    if manifest.is_file() and turn.get('kind') == 'completed':
        # The native Worker session can resume failed/interrupted invocations,
        # not a completed turn that never selected a scientific delivery.
        return {**result, 'next_action': 'Select the retained research for a new inquiry; '
                'the completed invocation supplied no decision for automatic routing.'}
    if code == 0 or turn.get('kind') == 'max-tokens':
        return {**result, 'status': 'research_pending',
                'review_at': time.time() + interval(review_seconds),
                'reason': 'The invocation returned without a final delivery; review existing research.'}
    # A startup/configuration failure or unknown process error is actionable,
    # not evidence of failed science and not an invented network retry.
    return {**result, 'next_action': 'Inspect this invocation failure and resume the existing workspace.'}


def inference_backoff(result, previous, *, max_retries, max_delay_seconds):
    """Pace failed inference invocations without changing research attention.

    The adapter owns retryability. Retain the failure and its deadline in the
    caller checkpoint, so a restarted caller cannot create a fresh retry budget.
    Different transient error codes share the same consecutive allowance.
    An access-only observation is neither an inference failure nor a successful
    research turn; the same caller retains its streak and deadline unchanged.
    """
    if result.get('status') != 'research_pending':
        return result
    prior = previous.get('inference_retry', {})
    if previous.get('stage') != result.get('stage'):
        prior = {}
    if result.get('inference_attempted') is False:
        if prior:
            return {**result, 'inference_retry': prior,
                    'review_at': max(result['review_at'], previous['review_at'])}
        return result
    if not result.get('failure', {}).get('retryable'):
        return result
    failures = prior.get('failures', 0) + 1
    now = time.time()
    base = interval(result['retry_delay_seconds'])
    backoff = min(max_delay_seconds, max(base, prior.get('backoff_seconds', 0) * 2))
    retry = {'failures': failures, 'first_failed_at': prior.get('first_failed_at', now),
             'backoff_seconds': backoff}
    result = {**result, 'inference_retry': retry}
    if failures > max_retries:
        result.pop('review_at', None)
        return {**result, 'status': 'host_unavailable',
                'next_action': 'Automatic inference retries exhausted. Inspect the retained failure '
                               'and original jobs; explicitly retry this same research after repair.'}
    # A provider's longer Retry-After remains binding even above our backoff cap.
    result['review_at'] = max(result['review_at'], now + backoff)
    result['reason'] = 'Waiting after consecutive inference failures; inspect original jobs before new work.'
    return result


def supervise(step, state_path, *, follow=True, max_inference_retries=5,
              max_retry_seconds=1800, retry_inference=False, admit_before=None):
    """Revisit at a saved review or read-only observation time.

    The caller holds exclusive ownership. A one-step/manual caller receives the
    same pending status and deadline; it must arrange re-entry itself. Signals
    interrupt this host, not accepted commands. No job is submitted here.
    admit_before wakes an allocated caller for expiry/receiving and stops
    automatic pending followups. The step owns refusing new work while it
    receives accepted work. Original provider retry timing remains binding.
    """
    if type(max_inference_retries) is not int or max_inference_retries < 0:
        raise ValueError('The inference retry allowance must be a nonnegative integer.')
    max_retry_seconds = interval(max_retry_seconds)
    if admit_before is not None:
        admit_before = interval(admit_before)
    path = Path(state_path)
    previous = json.loads(path.read_bytes()) if path.is_file() else {}
    if previous.get('status') == 'research_allocation_expired' and previous.get('pending'):
        # Expiry never consumes or shortens the original retry allowance/wait.
        previous = previous['pending']
    if previous.get('status') == 'host_unavailable' and (
            previous.get('inference_retry') or
            previous.get('failure', {}).get('recovery') == 'operator_action_required'):
        if not retry_inference:
            return previous
        # Only explicit operator re-entry may renew this caller's allowance or
        # a stop received from the Worker's own bounded inference loop.
        # This flag does not shorten a pending backoff or scientific pause.
        previous = {}
    while True:
        expired_wait = None
        if previous.get('status') == 'research_pending':
            review_at = previous['review_at']
            wake_at = review_at
            if not previous.get('inference_retry') and previous.get('wait_for') != 'remote_access':
                wake_at = min(wake_at, previous.get('observe_at', wake_at))
            if admit_before is not None:
                wake_at = min(wake_at, admit_before)
            delay = wake_at - time.time()
            if delay > 0:
                if follow:
                    # Relative sleeps may exclude system suspend. Recheck the
                    # retained wall-clock deadline after bounded local waits;
                    # this does not poll remote jobs or invoke the researcher.
                    while delay > 0:
                        time.sleep(min(delay, 30.))
                        delay = wake_at - time.time()
                elif previous.get('inference_retry'):
                    return previous
            if admit_before is not None and time.time() >= admit_before:
                # A scientific pause may be revisited to receive accepted
                # work. A provider Retry-After cannot be bypassed for closeout.
                if previous.get('inference_retry') and time.time() < review_at:
                    expired_wait = previous
        result = None
        try:
            result = expired_wait or inference_backoff(step(), previous,
                max_retries=max_inference_retries, max_delay_seconds=max_retry_seconds)
            if (result.get('status') == 'research_allocation_expired'
                    and result.get('inference_attempted') is False
                    and previous.get('status') == 'research_pending'
                    and result.get('stage') == previous.get('stage')):
                # A due step may read an existing delivery before refusing
                # inference. That refusal neither resets nor consumes the
                # same stage's retry history; renewal restores its pending state.
                result = {**previous, **result, 'pending': previous}
            elif (result.get('status') == 'research_pending' and admit_before is not None
                    and time.time() >= admit_before):
                # Retain the caller's episode/stage locators at the receiving
                # boundary as well as its complete pending recovery snapshot.
                result = {**result, 'status': 'research_allocation_expired',
                          'pending': result, 'submit_before': admit_before,
                          'reason': 'No additional work is allocated; retain originals and explicitly review continuation.'}
        except Exception as exc:
            # Preserve the original exception for diagnosis. A failed caller
            # is not still waiting, and no automatic scientific retry follows.
            result = {'status': 'stage_incomplete', **failure_details(exc),
                      'next_action': 'Inspect the caller failure, then resume original research.'}
            raise
        finally:
            if result is not None:
                temporary = path.with_suffix(path.suffix + '.tmp')
                temporary.write_text(json.dumps(result, indent=2) + '\n')
                os.replace(temporary, path)
        if not follow or result.get('status') != 'research_pending':
            return result
        previous = result
