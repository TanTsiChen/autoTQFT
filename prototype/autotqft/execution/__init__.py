"""Process execution, independent of scientific operations and data formats."""

import math
from pathlib import PurePath
import re

from . import process_usage


def _nonnegative(value):
    return value if type(value) in (int, float) and math.isfinite(value) and value >= 0 else None


def _duration(value):
    if not isinstance(value, str) or not re.fullmatch(r'\d+:[0-5]\d:[0-5]\d', value):
        return None
    hours, minutes, seconds = map(int, value.split(':'))
    return hours*3600 + minutes*60 + seconds


def command_cost(observation, *, backend):
    """Interpret one executor observation, without judging or authorizing work.

    Backend inspections attach this same result for direct and hosted callers.
    Command completion, scheduler release and final cost are separate facts.
    """
    measured = observation.get('usage', {})
    receipt = observation.get('command_exit', {})
    terminal = bool(receipt) or observation.get('status') in {'completed', 'failed', 'stopped'}
    elapsed, complete, executor_cpu, scheduler_cpu = None, False, None, None
    scope, cpu_scope = 'Execution cost unavailable.', 'CPU accounting unavailable.'
    if backend == 'local':
        elapsed = _nonnegative(measured.get('elapsed_seconds'))
        complete = terminal
        scope = 'Local foreground-command monotonic elapsed time.'
        parts = [_nonnegative(measured.get(k)) for k in ('user_cpu_seconds', 'system_cpu_seconds')]
        if all(value is not None for value in parts):
            executor_cpu = _nonnegative(sum(parts))
        cpu_scope = ('Local waited-child accounting is unqualified for whole-command CPU coverage; '
                     'executor_cpu_seconds may omit confined payloads or descendants not waited for '
                     'and must not calibrate their cost.')
    elif backend == 'pbs':
        elapsed = _duration(measured.get('walltime'))
        complete = observation.get('native_state') in {'F', 'X'}
        scope = 'Observed native PBS running walltime; excludes queue time.'
        if elapsed is None or not complete:
            start, end = (_nonnegative(receipt.get(k)) for k in ('started_at', 'finished_at'))
            duration = _nonnegative(end-start) if start is not None and end is not None else None
            if duration is not None:
                elapsed, complete = duration, True
                scope = 'Retained command timestamps, one-second resolution; not measured CPU use.'
        scheduler_cpu = _duration(measured.get('cput'))
        cpu_scope = ('Native PBS accounting is unqualified for whole-command CPU coverage; '
                     'scheduler_cpu_seconds may omit the confined payload and must not calibrate its cost.')
    threads = _nonnegative(observation.get('request', {}).get('threads'))
    try:
        sampled = process_usage.validate(observation.get('process_usage', {}))
    except (ValueError, RecursionError):
        sampled = {}
    return {'name': observation.get('name', PurePath(observation.get('directory', observation.get('job', ''))).name),
            'status': observation.get('status'), 'command_finished': terminal,
            'elapsed_seconds': elapsed, 'elapsed_complete': complete and elapsed is not None, 'elapsed_scope': scope,
            'declared_threads': threads,
            'cpu_slot_seconds': None if elapsed is None or threads is None else elapsed*threads,
            'measured_cpu_seconds': None, 'executor_cpu_seconds': executor_cpu,
            'scheduler_cpu_seconds': scheduler_cpu,
            'cpu_measurement_scope': cpu_scope,
            'sampled_cpu_seconds': _nonnegative(sampled.get('sampled_cpu_seconds')),
            'sampled_peak_rss_bytes': _nonnegative(sampled.get('sampled_peak_rss_bytes')),
            'process_observation': sampled or None}


def usage(observations):
    """Summarize the supplied original jobs; no second ledger or expenditure cap."""
    records = [fact.get('cost') or command_cost(fact, backend=None) for fact in observations]
    incomplete = [row['name'] for row in records if row['cpu_slot_seconds'] is None
                  or not row['command_finished'] or not row['elapsed_complete']]
    return {'status': 'partial' if incomplete else 'complete',
            'jobs': records, 'incomplete_jobs': incomplete,
            'known_cpu_slot_seconds': sum(row['cpu_slot_seconds'] for row in records
                                         if row['cpu_slot_seconds'] is not None),
            'scope': 'Observation of currently retained workspace jobs, not a lifetime total, scientific outcome or expenditure limit. '
                     'Completeness concerns retained CPU-slot observations, not payload CPU or RSS coverage. '
                     'Retain this observation before retiring job records. '
                     'Repeated observations replace the same job observation; do not add their totals.'}
