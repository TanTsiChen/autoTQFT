"""Read-only Linux command-process observations, with explicit sampling limits.

This module uses only the standard library so PBS can retain it in its existing
launcher. It reads no command arguments or scientific files, and neither signals
processes nor controls resource admission or the command's lifetime.
"""

import json
import math
import os
from pathlib import Path
import threading
import time


class ProcessUsage:
    """Follow a command and previously observed descendants across reparenting.

    CPU is the sum of the largest observed *self* counters per process identity,
    never self plus child counters (which would double count waited children).
    RSS is summed within each non-atomic sweep, not across historical peaks.
    Short-lived children and between-sample peaks can be missed. Neither metric
    establishes complete CPU accounting or an exact simultaneous memory peak.
    """

    def __init__(self, pid, *, proc=Path('/proc'), interval=.2, parent_pid=None):
        self.proc = Path(proc)
        self.pid = pid
        self.parent_pid = parent_pid
        self.interval = interval
        self.active = {}
        self.retired_cpu_ticks = 0
        self.seen_count = 0
        self.samples = 0
        self.errors = 0
        self.peak_rss = None
        self.max_sweep_seconds = 0
        self.started = time.monotonic()
        self.ticks = os.sysconf('SC_CLK_TCK')
        self.page = os.sysconf('SC_PAGE_SIZE')
        self.root_identity = None

    def _stat(self, pid):
        raw = (self.proc/str(pid)/'stat').read_text()
        fields = raw[raw.rindex(')')+2:].split()
        # Fields 3, 4, 14, 15, 22, 24 in proc_pid_stat(5).
        return (int(fields[19]), int(fields[1]),
                int(fields[11])+int(fields[12]), max(0, int(fields[21]))*self.page)

    def sample(self):
        began = time.monotonic()
        pending = [(pid, identity, None) for pid, (identity, _) in self.active.items()]
        if self.root_identity is None:
            pending.append((self.pid, None, None))
        visited, present, rss = set(), {}, 0
        while pending:
            pid, expected_identity, parent = pending.pop()
            if pid in visited:
                continue
            visited.add(pid)
            try:
                identity, ppid, cpu, memory = self._stat(pid)
                if expected_identity is not None and identity != expected_identity:
                    continue  # Reused PID is not part of this original command.
                if parent is not None and ppid != parent:
                    continue  # Do not attribute a stale children entry to a peer.
                if pid == self.pid and self.root_identity is None:
                    if self.parent_pid is not None and ppid != self.parent_pid:
                        continue
                    self.root_identity = identity
                previous = self.active.get(pid)
                if previous is None or previous[0] != identity:
                    self.seen_count += 1
                present[pid] = (identity, max(cpu, previous[1] if previous and previous[0] == identity else 0))
                rss += memory
                # A child may be created by any thread, not just the leader.
                for task in (self.proc/str(pid)/'task').iterdir():
                    try:
                        children = (task/'children').read_text().split()
                        pending.extend((int(child), None, pid) for child in children)
                    except FileNotFoundError:
                        pass  # A thread can exit during this sweep.
            except (FileNotFoundError, ProcessLookupError):
                pass
            except (OSError, ValueError, IndexError):
                self.errors += 1
                # An unreadable observation is not disappearance. Retain its
                # identity/counter until a later read or confirmed disappearance.
                if pid in self.active:
                    present[pid] = self.active[pid]
        for pid, value in self.active.items():
            if pid not in present or present[pid][0] != value[0]:
                self.retired_cpu_ticks += value[1]
        self.active = present
        if present:
            self.peak_rss = max(self.peak_rss or 0, rss)
        self.samples += 1
        self.max_sweep_seconds = max(self.max_sweep_seconds, time.monotonic()-began)

    def result(self, *, finished=False):
        cpu = self.retired_cpu_ticks+sum(row[1] for row in self.active.values())
        return dict(sampled_cpu_seconds=cpu/self.ticks if self.seen_count else None,
                    sampled_peak_rss_bytes=self.peak_rss,
                    observed_processes=self.seen_count, samples=self.samples,
                    read_errors=self.errors, sample_interval_seconds=self.interval,
                    max_sweep_seconds=self.max_sweep_seconds,
                    observation_elapsed_seconds=time.monotonic()-self.started,
                    command_finished=finished,
                    scope='Observed command/descendant self CPU and RSS sums per non-atomic procfs sweep; '
                          'excludes the observer and unrelated jobs. CPU is a sampled lower bound; '
                          'RSS may miss peaks and counts shared pages in each process. '
                          'Unseen short-lived/reparented children and inaccessible processes may be omitted. '
                          'Neither complete CPU nor an exact concurrent memory peak.')


class ObserveProcess:
    """One optional observation thread in the existing command owner.

    Measurement errors never stop or change the command. A missing or damaged
    observation stays unavailable, independently of command completion.
    """

    def __init__(self, pid, path, *, job_id=None):
        self.path = Path(path)
        self.job_id = job_id
        self.stop = threading.Event()
        self.sampler = ProcessUsage(pid, parent_pid=os.getpid())
        self.thread = threading.Thread(target=self._observe, daemon=True)

    def _write(self, finished=False):
        value = dict(self.sampler.result(finished=finished), job_id=self.job_id)
        temporary = self.path.with_name(self.path.name+'.tmp')
        try:
            temporary.write_text(json.dumps(value)+'\n')
            temporary.replace(self.path)
        except OSError:
            pass

    def _observe(self):
        written = 0
        while not self.stop.is_set():
            try:
                self.sampler.sample()
            except Exception:
                self.sampler.errors += 1
                self._write()
                return
            if time.monotonic()-written >= 5:
                self._write()
                written = time.monotonic()
            self.stop.wait(self.sampler.interval)

    def __enter__(self):
        try:
            self.thread.start()
        except (RuntimeError, OSError):
            self.sampler.errors += 1
        return self

    def __exit__(self, *error):
        self.stop.set()
        if self.thread.ident is not None:
            self.thread.join()
        try:
            self.sampler.sample()
        except Exception:
            self.sampler.errors += 1
        self._write(finished=not any(error))


def validate(value):
    """Check the entire optional observation before any JSON consumer receives it."""
    if not isinstance(value, dict):
        raise ValueError('Expected a process observation object.')

    def finite_numbers(item):
        if isinstance(item, dict):
            for child in item.values():
                finite_numbers(child)
        elif isinstance(item, list):
            for child in item:
                finite_numbers(child)
        elif type(item) in (int, float):
            try:
                if math.isfinite(item):
                    return
            except OverflowError:
                pass
            raise ValueError('Process observation contains a non-finite number.')

    # Unknown metadata also crosses the hosted JSON boundary. Checking only
    # the projected counters would leave NaN/Infinity in the retained object.
    finite_numbers(value)
    for key in ('sampled_cpu_seconds', 'sampled_peak_rss_bytes'):
        counter = value.get(key)
        if counter is not None and (type(counter) not in (int, float) or counter < 0):
            raise ValueError('Invalid sampled process counter: '+key)
    return value


def decode(raw, *, job_id=None):
    value = validate(json.loads(raw))
    if value.get('job_id') != job_id:
        raise ValueError('Process observation belongs to another command.')
    return value


def read(path, *, job_id=None):
    """Optional telemetry must not invalidate a healthy original-job record."""
    try:
        return decode(Path(path).read_text(), job_id=job_id)
    except FileNotFoundError:
        return None
