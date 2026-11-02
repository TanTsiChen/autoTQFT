"""Operator file grants, explicit time allocations and transport continuity."""

import math
import time


def _timestamp(value):
    try:
        return type(value) in (int, float) and math.isfinite(value) and value >= 0
    except OverflowError:
        return False


def time_allocation(value):
    """Validate a caller-selected admission window, independent of phase criteria.

    The original start and ordered previous deadlines survive explicit renewal.
    Related calls share the same absolute window; neither parallel commands nor
    recovery start independent clocks. An absent selection adds no time policy.
    """
    if value is None:
        return None
    if not isinstance(value, dict) or set(value) != {'started_at', 'deadline', 'previous_deadlines'}:
        raise ValueError('A time allocation needs started_at, deadline and previous_deadlines.')
    prior = value['previous_deadlines']
    if not isinstance(prior, list):
        raise ValueError('Previous allocation deadlines must be an ordered list.')
    times = [value['started_at'], *prior, value['deadline']]
    if not all(_timestamp(x) for x in times):
        raise ValueError('Allocation times must be finite nonnegative Unix timestamps.')
    if any(a >= b for a, b in zip(times, times[1:])):
        raise ValueError('Allocation deadlines must increase after the original start.')
    return {**value, 'previous_deadlines': list(prior)}


def time_continuation(previous, current):
    """An explicit selection may bound old work or extend its original window."""
    before, after = time_allocation(previous), time_allocation(current)
    if before is None:
        return True
    if after is None or after['started_at'] != before['started_at']:
        return False
    old = [*before['previous_deadlines'], before['deadline']]
    new = [*after['previous_deadlines'], after['deadline']]
    return new[:len(old)] == old


class AdmissionExpired(ValueError):
    """The supplied deadline refuses new work without revoking original access."""
    def __init__(self, deadline):
        self.deadline = deadline
        super().__init__('The time allocation expired; inspect original work or explicitly renew it.')


def submission_deadline(value):
    if value is not None and not _timestamp(value):
        raise ValueError('Submission deadline must be a finite nonnegative Unix timestamp.')
    return value


def require_submission_time(deadline):
    deadline = submission_deadline(deadline)
    if deadline is not None and time.time() >= deadline:
        raise AdmissionExpired(deadline)


def _command(value):
    return (isinstance(value, list) and bool(value)
            and all(isinstance(part, str) and part and '\0' not in part for part in value)
            and value[0].startswith('/'))


def _same(left, right):
    """Compare JSON permissions without treating a Boolean as a numeric grant."""
    if type(left) is not type(right):
        return False
    if isinstance(left, dict):
        return left.keys() == right.keys() and all(_same(value, right[key]) for key, value in left.items())
    if isinstance(left, list):
        return len(left) == len(right) and all(_same(a, b) for a, b in zip(left, right))
    return left == right


def continuation(previous, current):
    """Keep permissions fixed; an operator may explicitly replace their route.

    This does not move files or jobs or establish their identity/availability.
    The operator must qualify the same file owner, or finish an explicit idle
    owner handoff, before authorizing a new transport. Historical grants stay
    immutable. Origins may include earlier transports for episode-level checks.
    """
    if not isinstance(previous, dict) or not isinstance(current, dict):
        return False
    if not time_continuation(previous.get('time_allocation'), current.get('time_allocation')):
        return False
    previous = {key: value for key, value in previous.items() if key != 'time_allocation'}
    current = {key: value for key, value in current.items() if key != 'time_allocation'}
    if _same(previous, current):
        return True
    before, after = previous.get('remote'), current.get('remote')
    if not isinstance(before, dict) or not isinstance(after, dict):
        return False
    origins = after.get('previous_commands')
    if (not _command(before.get('command')) or not _command(after.get('command'))
            or not isinstance(origins, list) or not origins
            or not all(_command(command) for command in origins)
            or before['command'] not in origins):
        return False

    def permissions(grants):
        return {**grants, 'remote': {key: value for key, value in grants['remote'].items()
                                   if key not in ('command', 'previous_commands')}}
    return _same(permissions(previous), permissions(current))


if __name__ == '__main__':
    import json
    import sys
    before, after = json.load(sys.stdin)
    print(json.dumps(continuation(before, after)))
