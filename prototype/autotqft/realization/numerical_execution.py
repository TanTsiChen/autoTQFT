"""Local tmux execution of frozen, caller-reviewed numerical Python stages.

This is a trusted-side operational API, not an arbitrary-code tool for a model.
One pool reserves explicit threads and estimated peak memory for its own jobs. The ordered
stages run without the submitting client, a model provider or a log reader.
Scientific producers and readers retain their existing formats and authority.
There is no cross-job scheduler or inference service. A deferred request needs
an explicit later submission. There is no automatic retry, solver resume,
live parameter edit or reboot recovery.
"""

from __future__ import annotations

import argparse
from contextlib import contextmanager
import fcntl
import hashlib
import importlib.metadata
import json
import math
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import uuid


THREAD_ENV = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
              "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS")
# TIMEOUT and MEMORY_LIMIT remain readable for historical frozen drivers.
# Current execution never emits them merely because a cost estimate is exceeded.
TERMINAL = {"SUCCEEDED", "FAILED", "OUTPUT_INVALID", "STOPPED", "CANCELLED",
            "TIMEOUT", "MEMORY_LIMIT", "RESOURCE_REFUSED", "INPUT_INVALID", "DEPENDENCY_UNAVAILABLE"}
SAMPLE_SECONDS = 0.2
# An attention cadence, independent of the algorithm's unknown completion time.
# Callers may select another interval; submission always requests an early review.
DEFAULT_REVIEW_SECONDS = 300.0
WORKER_MEMORY_SECONDS = 5.0


def _encoded(value):
    return (json.dumps(value, sort_keys=True, allow_nan=False) + "\n").encode()


def _read(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError("Missing or linked execution record.")
    return json.loads(path.read_bytes())


def _write(path, value, *, replace=False):
    # The admission/driver lock (or fresh job directory) owns each destination.
    # Publish complete bytes in one rename so unlocked observers never see a
    # partially written record, including its first publication.
    raw = _encoded(value)
    if not replace and path.exists():
        raise FileExistsError(path)
    descriptor, temporary = tempfile.mkstemp(dir=path.parent, prefix=".record-")
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
    descriptor = os.open(path.parent, os.O_RDONLY)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def _binding(path):
    if path.is_symlink() or not path.is_file() or path.stat().st_nlink != 1:
        raise ValueError("Execution files must be private regular files.")
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return {"sha256": digest.hexdigest(), "byte_count": path.stat().st_size}


def _relative(value):
    if (not isinstance(value, str) or not value or "\\" in value or
            PurePosixPath(value).is_absolute() or PurePosixPath(value).as_posix() != value or
            any(p in (".", "..") for p in value.split("/"))):
        raise ValueError("Expected a normalized relative file path.")
    return value


def _inventory(root):
    if root.is_symlink() or not root.is_dir():
        raise ValueError("Missing or linked execution directory.")
    records = {}
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            raise ValueError("Linked execution directories or outputs are forbidden.")
        if path.is_file():
            records[path.relative_to(root).as_posix()] = _binding(path)
        elif not path.is_dir():
            raise ValueError("Special execution files are forbidden.")
    return records


@contextmanager
def _lock(path, *, blocking=True):
    with path.open("a+b") as stream:
        fcntl.flock(stream, fcntl.LOCK_EX | (0 if blocking else fcntl.LOCK_NB))
        try:
            yield
        finally:
            fcntl.flock(stream, fcntl.LOCK_UN)


def _busy(path):
    try:
        with _lock(path, blocking=False):
            return False
    except BlockingIOError:
        return True


def _runtime():
    packages = {}
    for distribution in importlib.metadata.distributions():
        name = distribution.metadata["Name"]
        packages[name] = {"version": distribution.version,
                          "record_sha256": hashlib.sha256(
                              (distribution.read_text("RECORD") or "").encode()).hexdigest()}
    return {"python": sys.version, "executable": _binding(Path(sys.executable).resolve()), "packages": packages}


def _processes():
    result = subprocess.run(["/bin/ps", "-axo", "pid=,pgid=,rss=,stat="],
                            capture_output=True, text=True, check=True, timeout=5)
    rows = []
    for line in result.stdout.splitlines():
        pid, group, rss, state = line.split()
        if not state.startswith("Z"):
            rows.append((int(pid), int(group), int(rss) * 1024))
    return rows


def _cpu_sample(groups, *, processes=None):
    """Read CPU times for owned processes; process identifiers stay private."""
    import psutil
    if not groups:
        return {}
    rows = {}
    for pid, group, _ in (_processes() if processes is None else processes):
        if group not in groups:
            continue
        try:
            process = psutil.Process(pid)
            with process.oneshot():
                times = process.cpu_times()
                rows[(pid, process.create_time())] = (times.user + times.system, process.num_threads())
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return rows


def stop_requested():
    """An explicit C stop accepted by the driver, for cooperating workers.

    The worker chooses a valid completion point and retains its output. Missing
    observations, elapsed time and memory estimates never set this signal.
    Outside a C stage there is no request.
    """
    path = os.environ.get("AUTOTQFT_EXECUTION_STOP_REQUEST")
    try:
        return path is not None and Path(path).is_file()
    except OSError:
        return False  # An unreadable optional signal is not a stop decision.


@contextmanager
def observe_worker_memory():
    """Optional compute-side telemetry where cross-process USS is restricted.

    The reviewed Python stage opts in at its entrypoint. Outside C, this is a
    no-op. Observations have no authority over numerical execution or results.
    """
    directory = os.environ.get("AUTOTQFT_EXECUTION_OBSERVATIONS")
    if directory is None:
        yield
        return
    stop = threading.Event()

    def sample():
        while not stop.is_set():
            try:
                import psutil
                process = psutil.Process()
                memory = process.memory_full_info()
                _write(Path(directory) / (str(process.pid) + ".json"), {
                    "pid": process.pid, "created_at": process.create_time(),
                    "process_group": os.getpgrp(), "rss_bytes": memory.rss,
                    "uss_bytes": memory.uss, "sampled_monotonic": time.monotonic(),
                    "observed_at": time.time()}, replace=True)
            except Exception:
                # Missing telemetry only removes a possible admission credit.
                pass
            stop.wait(WORKER_MEMORY_SECONDS)

    thread = threading.Thread(target=sample, name="numerical-memory-observer", daemon=True)
    try:
        thread.start()
    except Exception:
        yield
        return
    try:
        yield
    finally:
        stop.set()
        thread.join(timeout=1.0)


def _worker_private_memory(directory, pid, group, rss):
    """Read a recent self-observation of this same live process; never use RSS as USS."""
    import psutil
    if directory is None:
        raise ValueError("No compute-side memory observation.")
    record = _read(Path(directory) / (str(pid) + ".json"))
    age = time.monotonic() - record["sampled_monotonic"]
    if (record["pid"] != pid or record["process_group"] != group or
            record["created_at"] != psutil.Process(pid).create_time() or
            not 0 <= age <= 2 * WORKER_MEMORY_SECONDS or
            any(type(record[k]) is not int or record[k] < 0 for k in ("rss_bytes", "uss_bytes")) or
            record["uss_bytes"] > record["rss_bytes"]):
        raise ValueError("Stale or invalid compute-side memory observation.")
    # Account conservatively for RSS that has already left since the sample.
    # Shared RSS is never added to the private-page credit.
    return max(0, record["uss_bytes"] - max(0, record["rss_bytes"] - rss))


def _available_memory(capacity, charged, headroom):
    private = min(charged, headroom.get("owned_private_memory_bytes", 0))
    return max(0, min(capacity-charged, headroom["available_memory_bytes"]-(charged-private)))


def host_headroom(*, owned_groups=(), observation_dirs=None):
    """Fresh compute-host observation; neither a reservation nor an OS quota.

    Use standard OS telemetry, including a real CPU sampling interval. Discount
    this pool's measured work before estimating competing CPU use: reservations
    already charge our jobs. Core placement and heterogeneous cores belong to
    the OS. Configured pool/job ceilings still bound every allocation.
    """
    import psutil
    before, started = _cpu_sample(owned_groups), time.monotonic()
    percentages = psutil.cpu_percent(interval=0.1, percpu=True)
    after = _cpu_sample(owned_groups)
    elapsed = time.monotonic()-started
    allowed = list(range(len(percentages)))
    if hasattr(psutil.Process(), 'cpu_affinity'):
        allowed = psutil.Process().cpu_affinity()
    if (not allowed or any(type(i) is not int or not 0 <= i < len(percentages) for i in allowed)
            or any(not math.isfinite(value) or not 0 <= value <= 100 for value in percentages)):
        raise ValueError("CPU capacity observation is unavailable or invalid.")
    busy = sum(percentages[i] for i in allowed)/100
    owned = sum(max(0., value[0]-before[key][0]) for key, value in after.items() if key in before)/elapsed
    external = max(0., busy-owned)
    # Available RAM already excludes our resident private pages. Credit only
    # observed unique resident memory, never summed RSS (which shares pages)
    # or a previous peak. The rest of every reservation still covers growth.
    private, missing, self_samples = 0, 0, 0
    if owned_groups:
        for pid, group, rss in _processes():
            if group not in owned_groups:
                continue
            try:
                value = psutil.Process(pid).memory_full_info().uss
                if type(value) is not int or value < 0:
                    raise ValueError("Invalid unique resident memory observation.")
                private += value
            except (psutil.NoSuchProcess, psutil.AccessDenied, AttributeError):
                try:
                    private += _worker_private_memory((observation_dirs or {}).get(group), pid, group, rss)
                    self_samples += 1
                except (OSError, ValueError, KeyError, TypeError, psutil.Error):
                    missing += 1
    memory = psutil.virtual_memory()
    return {"threads": max(0, math.floor(len(allowed)-external)),
            "logical_threads": len(percentages), "usable_logical_threads": len(allowed),
            "sampled_busy_cpu_cores": busy, "sampled_owned_cpu_cores": owned,
            "sampled_external_cpu_cores": external, "cpu_sample_seconds": elapsed,
            "total_memory_bytes": memory.total, "available_memory_bytes": memory.available,
            "owned_private_memory_bytes": private, "incomplete_private_memory_samples": missing,
            "compute_side_private_memory_samples": self_samples,
            "observed_at": time.time(),
            "cpu_scope": "sampled planning headroom after competing work; no core affinity, enforcement or idle guarantee"}


def _backend(job, tmux):
    result = subprocess.run([tmux, "list-panes", "-t", "=" + job.name,
                             "-F", "#{pane_dead}"], capture_output=True, text=True, timeout=5)
    if result.returncode == 1:
        return "absent"
    result.check_returncode()
    states = result.stdout.splitlines()
    if not states or any(s not in {"0", "1"} for s in states):
        raise ValueError("Unrecognized tmux observation.")
    return "dead" if all(s == "1" for s in states) else "running"


def _environment(job, threads, memory_bytes):
    """Build a child-only environment from the recorded allocation.

    Never mutate the caller's environment or infer this job's grant from it.
    Pass this mapping at process creation, before numerical libraries load.
    """
    return {"PATH": os.defpath, "LC_ALL": "C", "PYTHONNOUSERSITE": "1",
            "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUNBUFFERED": "1",
            "PYTHONPATH": str(job / "source" / "prototype"),
            "TMPDIR": str(job / "tmp"), "AUTOTQFT_EXECUTION_THREADS": str(threads),
            "AUTOTQFT_EXECUTION_MEMORY_BYTES": str(memory_bytes),
            "AUTOTQFT_EXECUTION_OBSERVATIONS": str(job / "observations"),
            "AUTOTQFT_EXECUTION_STOP_REQUEST": str(job / "controls" / "stop.requested"),
            **{name: str(threads) for name in THREAD_ENV}}


def _estimate_exceeded(request, elapsed, peak):
    """Cost diagnostics only. They have no authority to stop or alter a solve."""
    return {"memory_bytes": None if peak is None else peak > request["memory_bytes"],
            "wall_seconds": None if request["wall_seconds"] is None else elapsed > request["wall_seconds"]}


class LocalExecution:
    """A shared, explicit local allocation. Operations return without waiting for science."""

    def __init__(self, root):
        self.root = Path(root).absolute()
        if self.root.is_symlink():
            raise ValueError("The execution pool must not be linked.")
        self.root = self.root.resolve()
        _read(self.root / "pool.json")

    @property
    def config(self):
        """Current pool settings; dispatched allocations belong to each reservation."""
        return _read(self.root / "pool.json")

    @classmethod
    def create(cls, root, *, threads, memory_bytes):
        if any(type(v) is not int or v <= 0 for v in (threads, memory_bytes)):
            raise ValueError("Positive thread and memory allocations are required.")
        tmux = shutil.which("tmux")
        if tmux is None:
            raise ValueError("The selected tmux backend is unavailable.")
        root = Path(root).absolute()
        root.mkdir(parents=True, exist_ok=False)
        (root / "jobs").mkdir()
        _write(root / "pool.json", {"threads": threads, "memory_bytes": memory_bytes, "tmux": tmux})
        return cls(root)

    def _job(self, job_id):
        if not isinstance(job_id, str) or not re.fullmatch(r"nexec-[0-9a-f]{32}", job_id):
            raise ValueError("Invalid execution job identity.")
        job = self.root / "jobs" / job_id
        if job.is_symlink() or not job.is_dir():
            raise ValueError("Unknown execution job.")
        return job

    def resources(self):
        """Read numeric capacity for planning; do not admit work or release reservations.

        Match the existing conservative admission rule: all outstanding
        reservations remain charged, including jobs with unavailable status.
        This observation is not a reservation or a future capacity guarantee.
        """
        with _lock(self.root / "admission.lock"):
            reserved, charged_memory = self._reserved()
            headroom = self._host_headroom()
            capacity = {key: self.config[key] for key in reserved}
            # The allocation is fixed before dispatch. Sampled CPU utilization
            # checks backend configuration; it cannot rewrite reservations.
            charged_threads = reserved['threads']
            available = {
                "threads": max(0, min(capacity["threads"],
                    headroom.get('usable_logical_threads', headroom['threads'])) - charged_threads),
                "memory_bytes": _available_memory(capacity["memory_bytes"], charged_memory, headroom)}
            return {"pool_capacity": capacity, "reserved": reserved, "charged_threads": charged_threads,
                    "charged_memory_bytes": charged_memory,
                    "admissible_threads": max(0, min(capacity['threads'],
                        headroom.get('usable_logical_threads', headroom['threads']))-charged_threads),
                    "host_observation": headroom,
                    "available": available,
                    "scope": "full pool reservations; host headroom credits only owned private resident pages, with future growth still reserved; read-only, not an allocation"}

    def _reserved(self):
        """Account for estimation errors before admitting more work, never kill it.

        Small current working sets grant no extra capacity: later stages may
        still use the full allocation. A measured excess is retained as an
        additional planning charge until the existing job is released. Frozen
        allocation bytes are not rewritten to disguise an incorrect estimate.
        """
        reserved = {"threads": 0, "memory_bytes": 0}
        charged_memory = 0
        for job in (self.root / "jobs").iterdir():
            if not (job / "reservation.json").exists() or (job / "released.json").exists():
                continue
            row = _read(job / "reservation.json")
            for key in reserved:
                reserved[key] += row[key]
            peak = _read(job / "state.json").get("sampled_peak_rss_bytes")
            charged_memory += max(row["memory_bytes"], peak or 0)
        return reserved, charged_memory

    def _host_headroom(self):
        observations = {}
        for job in (self.root/'jobs').iterdir():
            if not (job/'reservation.json').exists() or (job/'released.json').exists() or not _busy(job/'driver.lock'):
                continue
            state = _read(job/'state.json')
            if state.get('stage_process_group') is not None:
                observations[state['stage_process_group']] = job / 'observations'
        return host_headroom(owned_groups=set(observations), observation_dirs=observations)

    def prepare(self, *, source_root, source_paths, inputs, stages, threads=None,
                memory_bytes, memory_capacity_bytes=None, wall_seconds=None, review_after_seconds=None, request_id=None):
        """Freeze reviewed code/input bytes before admission; no shell or model code intake.

        Each stage has an id, an argv beginning with `python`, and the complete
        required_outputs relative to work/. Stages are sequential prerequisites.
        Scientific policy inside a stage remains owned by that numerical driver.
        Threads retain an explicit requirement or remain omitted until admission.
        Preparation needs no live host observation. The eventual reservation
        supplies every compute process's environment; caller variables do not.
        Memory is an estimated peak reservation; wall time is an optional cost
        estimate. Neither is a deadline, process limit or convergence criterion.
        A supplied memory_capacity_bytes is the caller's ceiling. Omission
        leaves only the pool's current capacity to be checked at admission.
        """
        if ((threads is not None and (type(threads) is not int or threads <= 0)) or
                type(memory_bytes) is not int or memory_bytes <= 0 or
                any(value is not None and (type(value) not in (int, float) or
                    not math.isfinite(value) or value <= 0)
                    for value in (wall_seconds, review_after_seconds))):
            raise ValueError("Positive thread/memory allocations and optional positive time estimates/review intervals are required.")
        if memory_capacity_bytes is not None and (type(memory_capacity_bytes) is not int or memory_capacity_bytes <= 0):
            raise ValueError('An explicit execution ceiling must be a positive integer.')
        if review_after_seconds is None:
            review_after_seconds = DEFAULT_REVIEW_SECONDS
        if not isinstance(stages, list) or not stages:
            raise ValueError("A finite nonempty stage list is required.")
        names = set()
        for stage in stages:
            if (set(stage) != {"id", "argv", "required_outputs"} or
                    not re.fullmatch(r"[a-z][a-z0-9_-]*", stage["id"]) or stage["id"] in names or
                    not isinstance(stage["argv"], list) or len(stage["argv"]) < 2 or
                    stage["argv"][0] != "python" or
                    any(not isinstance(a, str) or not a or "\0" in a for a in stage["argv"]) or
                    not isinstance(stage["required_outputs"], list) or not stage["required_outputs"]):
                raise ValueError("Invalid reviewed Python stage.")
            names.add(stage["id"])
            for name in stage["required_outputs"]:
                _relative(name)
        job_id = request_id or "nexec-" + uuid.uuid4().hex
        if not re.fullmatch(r"nexec-[0-9a-f]{32}", job_id):
            raise ValueError("Invalid submission request identity.")
        destination = self.root / "jobs" / job_id
        if destination.exists():
            raise FileExistsError(destination)
        # Publish only a complete prepared request. An interrupted input/runtime
        # preparation must not occupy the deterministic request identifier.
        with tempfile.TemporaryDirectory(prefix=".prepare-", dir=self.root) as temporary:
            job = Path(temporary) / job_id
            job.mkdir()
            for directory in ("source", "input", "work", "logs", "controls", "tmp", "observations"):
                (job / directory).mkdir()
            files = {"source/driver.py": Path(__file__).read_bytes()}
            source_root = Path(source_root)
            for name in source_paths:
                _relative(name)
                if name == "driver.py":
                    raise ValueError("The frozen execution driver is reserved.")
                source = source_root / name
                _binding(source)
                files["source/" + name] = source.read_bytes()
            for name, raw in inputs.items():
                _relative(name)
                if not isinstance(raw, (bytes, Path)):
                    raise ValueError("Freeze exact input bytes or a retained private file before preparing execution.")
                if isinstance(raw, Path) and (raw.is_symlink() or not raw.is_file() or raw.stat().st_nlink != 1):
                    raise ValueError("Retained inputs must be private regular files.")
                files["input/" + name] = raw
            for name, raw in files.items():
                path = job / name
                path.parent.mkdir(parents=True, exist_ok=True)
                if isinstance(raw, Path):
                    from autotqft.realization.resource_read import copy_file
                    copy_file(raw, path)
                else:
                    with path.open("xb") as stream:
                        stream.write(raw)
                        stream.flush()
                        os.fsync(stream.fileno())
                path.chmod(0o444)
            request = {"job": job_id, "created_at": time.time(), "stages": stages,
                       "threads": threads,
                       "memory_bytes": memory_bytes, "wall_seconds": wall_seconds,
                       "memory_capacity_bytes": memory_capacity_bytes,
                       "estimate_policy": "requirements_only",
                       "review_after_seconds": review_after_seconds,
                       "files": {name: _binding(job / name) for name in sorted(files)},
                       "python": os.path.abspath(sys.executable), "runtime": _runtime()}
            _write(job / "request.json", request)
            (job / "request.json").chmod(0o444)
            _write(job / "state.json", {"state": "PREPARED", "observed_at": time.time(),
                                        "completed_stages": 0, "total_stages": len(stages)})
            with _lock(self.root / "admission.lock"):
                if destination.exists():
                    raise FileExistsError(destination)
                job.rename(destination)
        return {"job": job_id, "request": _binding(destination / "request.json")}

    def _frozen(self, job, *, environment=True):
        request = _read(job / "request.json")
        # Old prepared attempts retain their original driver's pool contract.
        # New jobs pin their interpreter and allocation, not mutable pool capacity.
        if environment and (request["runtime"] != _runtime() or
                            ("pool" in request and request["pool"] != _binding(self.root / "pool.json"))):
            raise ValueError("The execution environment changed after preparation.")
        actual = {prefix + "/" + name: ref for prefix in ("input", "source")
                  for name, ref in _inventory(job / prefix).items()}
        if actual != request["files"]:
            raise ValueError("Frozen numerical source or inputs changed.")
        return request

    def prepared(self, job_id, *, load_inputs=True):
        """Trusted consumer view of bound input bytes and the fixed stage request.

        This does not admit work or require the old installed runtime when
        inspecting completed inputs. Submission still checks that runtime.
        """
        job = self._job(job_id)
        specification = self._frozen(job, environment=False)
        return {"job": job_id, "request": _binding(job / "request.json"),
                "specification": specification,
                "inputs": {name.removeprefix("input/"): ((job / name).read_bytes() if load_inputs else job / name)
                           for name in specification["files"] if name.startswith("input/")}}

    def _release_finished(self):
        """Under the pool lock: release only durable terminals with stopped owned processes."""
        for job in sorted((self.root / "jobs").iterdir()):
            if not (job / "reservation.json").exists() or (job / "released.json").exists():
                continue
            if not (job / "result.json").exists() or _busy(job / "driver.lock"):
                continue
            result = _read(job / "result.json")
            try:
                if (_backend(job, self.config["tmux"]) == "running" or
                        any(group in result["groups"] for _, group, _ in _processes())):
                    continue
            except (OSError, ValueError, subprocess.SubprocessError):
                continue
            _write(job / "released.json", {"observed_at": time.time(),
                                           "processes_stopped": True,
                                           "result": _binding(job / "result.json")})

    def reconcile(self, job_id, *, authorization=None):
        """Reconcile durable/backend evidence; absence alone never authorizes redispatch."""
        job = self._job(job_id)
        with _lock(self.root / "admission.lock"):
            self._release_finished()
            if (job / "result.json").exists():
                for request_path in sorted((job / "controls").glob("*.request.json")):
                    reply = request_path.with_name(request_path.name.replace(".request.", ".result."))
                    if not reply.exists():
                        _write(reply, {"outcome": "not_applied", "reason": "job_terminal",
                                       "request": _binding(request_path), "observed_at": time.time()})
        return self.inspect(job_id, authorization=authorization)

    def _authorization(self, request, update):
        """One effective ceiling for admission and observation, never a grant."""
        update = update or {}
        memory = update.get('memory_bytes', request.get('memory_capacity_bytes'))
        threads = update.get('threads')
        return {'limits': {'memory_bytes': memory, 'threads': threads},
                'explicit_update': bool(update), 'reason': update.get('reason')}

    def submit(self, job_id, *, memory_bytes=None, authorization=None):
        """Admit one job now, or leave its unchanged request prepared.

        Repeated calls cannot duplicate a dispatched or ambiguously reserved
        job. Temporary pressure creates no queue, daemon or terminal failure.
        """
        job = self._job(job_id)
        if memory_bytes is not None and (type(memory_bytes) is not int or memory_bytes <= 0):
            raise ValueError('A revised memory estimate must be a positive integer.')
        if authorization is not None and (set(authorization) != {'memory_bytes', 'threads', 'reason'} or
                any(authorization[key] is not None and (type(authorization[key]) is not int or authorization[key] <= 0)
                    for key in ('memory_bytes', 'threads')) or
                not isinstance(authorization['reason'], str) or not authorization['reason'].strip()):
            raise ValueError('An explicit authorization requires an optional positive ceiling and a reason.')
        with _lock(self.root / "admission.lock"):
            if any((job / name).exists() for name in ("reservation.json", "dispatch.json", "result.json", "queue.json")):
                # An older queue keeps its original owner. A reservation alone
                # can also mean an interrupted launch; do not redispatch it.
                if memory_bytes is not None:
                    raise ValueError('Revise estimates only before dispatch; the scientific request remains frozen.')
            else:
                request = self._frozen(job)
                state = _read(job / 'state.json')
                if authorization is not None:
                    state = {**state, 'authorization': authorization}
                    _write(job / 'state.json', state, replace=True)
                authority = self._authorization(request, state.get('authorization'))
                ceiling = authority['limits']['memory_bytes']
                thread_ceiling = min(self.config['threads'], authority['limits']['threads'] or self.config['threads'])
                estimate = state.get('memory_estimate_bytes', request['memory_bytes'])
                if memory_bytes is not None and memory_bytes != estimate:
                    revisions = state.get('memory_estimate_revisions', []) + [
                        {'previous_bytes': estimate, 'estimated_bytes': memory_bytes, 'observed_at': time.time()}]
                    state = {**state, 'memory_estimate_bytes': memory_bytes, 'memory_estimate_revisions': revisions}
                    _write(job / 'state.json', state, replace=True)
                    estimate = memory_bytes
                # Only execution metadata changes. Original source, science and
                # request binding are retained, including the initial estimate.
                request = {**request, 'memory_bytes': estimate}
                if request.get("dependencies"):
                    raise ValueError("Use the original backend for this dependent request; C does not schedule cross-job dependencies.")
                self._release_finished()
                reserved, charged_memory = self._reserved()
                if request['threads'] is not None and request['threads'] > thread_ceiling:
                    _write(job / 'state.json', {**state, 'state': 'PREPARED', 'observed_at': time.time(),
                        'reason': 'thread_requirements_need_review'}, replace=True)
                elif estimate > min(self.config['memory_bytes'], ceiling or self.config['memory_bytes']):
                    _write(job / 'state.json', {**state, 'state': 'PREPARED', 'observed_at': time.time(),
                        'reason': 'memory_requirements_need_review'}, replace=True)
                else:
                    try:
                        headroom = self._host_headroom()
                    except (OSError, ValueError, subprocess.SubprocessError):
                        headroom = None
                    # Resolve an omitted request only at actual admission, using
                    # the same observation and reservations as the capacity check.
                    # The original request stays unchanged; the concrete grant
                    # belongs to reservation.json for the job's whole lifetime.
                    capacity = (min(self.config['threads'], headroom.get('usable_logical_threads', headroom['threads']))
                                if headroom is not None else 0)
                    threads = request['threads'] if request['threads'] is not None else max(0, min(thread_ceiling, capacity-reserved['threads']))
                    committed_threads = reserved["threads"] + threads
                    fits = (headroom is not None
                            and threads > 0 and committed_threads <= capacity
                            and request["memory_bytes"] <= _available_memory(self.config["memory_bytes"], charged_memory, headroom))
                    if not fits:
                        state = _read(job / "state.json")
                        _write(job / "state.json", {**state, "state": "PREPARED", "observed_at": time.time(),
                            "reason": "host_observation_unavailable" if headroom is None else "waiting_for_resources"}, replace=True)
                    else:
                        request = {**request, 'threads': threads}
                        _write(job / "reservation.json", {k: request[k] for k in ("threads", "memory_bytes")})
                        _write(job / "dispatch.json", {"request": _binding(job / "request.json"),
                            "submitted_at": time.time(), "resource_observation": headroom,
                            "memory_estimate_revisions": state.get('memory_estimate_revisions', []),
                            "authorization": state.get('authorization'),
                            "cpu_contention_observed": committed_threads > headroom['threads'],
                            "charged_memory_bytes_before_request": charged_memory,
                            "charged_threads_before_request": reserved['threads']})
                        env = _environment(job, request["threads"], request["memory_bytes"])
                        argv = [self.config["tmux"], "new-session", "-d", "-s", job_id, "-n", "compute",
                                "-c", str(job), "/usr/bin/env", "-i", *[k + "=" + v for k, v in env.items()],
                                request.get("python") or self.config["python"], "-B", str(job / "source" / "driver.py"),
                                "_drive", str(self.root), job_id]
                        try:
                            dispatched = subprocess.run(argv, stdin=subprocess.DEVNULL, capture_output=True, timeout=5)
                            _write(job / "dispatch-observation.json", {"returncode": dispatched.returncode, "observed_at": time.time()})
                        except (OSError, subprocess.SubprocessError):
                            pass  # Backend evidence may arrive after a lost acknowledgement.
        return self.reconcile(job_id)

    def _not_started(self, job, state, reason):
        result = {"state": state, "reason": reason, "observed_at": time.time(),
                  "request": _binding(job / "request.json"), "processes_stopped": True,
                  "groups": [], "stages": [], "outputs": {}}
        _write(job / "result.json", result)
        _write(job / "state.json", result, replace=True)

    def inspect(self, job_id, *, log_bytes=4096, authorization=None):
        """Read-only, bounded observation; unavailable polling retains its last timestamp."""
        if type(log_bytes) is not int or not 0 <= log_bytes <= 65536:
            raise ValueError("Select an explicit bounded log page up to 65536 bytes.")
        job = self._job(job_id)
        try:
            backend = _backend(job, self.config["tmux"])
            observation = "available"
        except (OSError, ValueError, subprocess.SubprocessError):
            backend, observation = "unknown", "unavailable"
        logs = sorted((job / "logs").glob("*.log"))
        tail = ""
        if logs and log_bytes:
            with logs[-1].open("rb") as stream:
                stream.seek(max(0, logs[-1].stat().st_size - log_bytes))
                tail = stream.read(log_bytes).decode("utf-8", "replace")
        controls = []
        for path in sorted((job / "controls").glob("*.request.json")):
            reply = path.with_name(path.name.replace(".request.", ".result."))
            accepted = path.with_name(path.name.replace(".request.", ".accepted."))
            controls.append({"control": path.name.split(".")[0], "request": _read(path),
                             "acceptance": _read(accepted) if accepted.exists() else None,
                             "result": _read(reply) if reply.exists() else None})
        # Backend polling and log reads can span the PREPARED -> RUNNING
        # transition. Read the atomic driver observation afterwards so a fresh
        # stage diagnostic does not carry the pre-dispatch observation.
        state = _read(job / "state.json")
        if (job / "reservation.json").exists() and not (job / "dispatch.json").exists() and state["state"] not in TERMINAL:
            state = {**state, "state": "SUBMISSION_UNKNOWN", "reason": "reservation_without_dispatch_observation"}
        elif (job / "dispatch.json").exists() and state["state"] in {"PREPARED", "QUEUED"}:
            state = {**state, "state": "SUBMISSION_UNKNOWN"}
        elif state["state"] == "RUNNING" and backend in {"dead", "absent"}:
            state = {**state, "state": "EXECUTION_UNRESOLVED"}
        request = _read(job / "request.json")
        reservation = _read(job / 'reservation.json') if (job / 'reservation.json').exists() else {}
        dispatch = _read(job / 'dispatch.json') if (job / 'dispatch.json').exists() else None
        frozen = any((job / name).exists() for name in ('reservation.json', 'dispatch.json', 'result.json', 'queue.json'))
        # The trusted connection may change a pending request's ceiling.
        # Inspection previews that same authority without changing C state.
        # After dispatch, the original grant/authorization remains historical.
        update = (dispatch.get('authorization') if dispatch is not None else
                  state.get('authorization') if frozen or authorization is None else authorization)
        authority = self._authorization(request, update)
        authority['scope'] = ('completed_execution' if state['state'] in TERMINAL else
                              'dispatched_execution' if frozen else 'pending_execution')
        estimate = reservation.get('memory_bytes', state.get('memory_estimate_bytes', request['memory_bytes']))
        review_at, review_kind = None, None
        review_interval = request.get('review_after_seconds') or DEFAULT_REVIEW_SECONDS
        if state["state"] not in TERMINAL:
            # A review is an attention request. No agent heartbeat, acknowledgement
            # or decision is required for deterministic stages to keep running.
            dispatched_at = dispatch.get('submitted_at', request['created_at']) if dispatch is not None else None
            review_at = request['created_at'] if dispatched_at is None else dispatched_at
            review_kind = state.get('reason', 'prepared') if dispatched_at is None else 'startup'
            reviewed = [c for c in controls
                        if c["request"]["action"] == "review" and c["result"] is not None
                        and c["result"].get("outcome") == "applied"
                        and (dispatched_at is None or c['result']['observed_at'] >= dispatched_at)]
            if reviewed:
                latest = max(reviewed, key=lambda c: c['result']['observed_at'])
                review_at = latest['result']['next_review_at']
                review_interval = latest['request']['review_after_seconds']
                if dispatched_at is not None:
                    review_kind = 'periodic'
        startup = {"driver_started": (job / "started.json").exists(),
                   "stage_started": state.get("stage_process_group") is not None or bool(state.get("stages"))}
        return {"job": job_id, "request": _binding(job / "request.json"), "last_observation": state,
                "observation": observation, "backend": backend,
                "allocation": {"threads": reservation.get('threads', request['threads']),
                               "wall_seconds": request['wall_seconds'], 'memory_bytes': estimate},
                "memory_capacity_bytes": authority['limits']['memory_bytes'],
                "initial_memory_capacity_bytes": request.get('memory_capacity_bytes'),
                "execution_authorization": authority,
                "initial_memory_estimate_bytes": request['memory_bytes'],
                "estimate_policy": request.get('estimate_policy', request.get('budget_policy', 'legacy_termination_thresholds')),
                "review": {"due": review_at is not None and time.time() >= review_at,
                           "kind": review_kind, "next_review_at": review_at,
                           "interval_seconds": review_interval},
                "startup": startup,
                "logs": [{"stage": int(path.stem), "byte_count": path.stat().st_size} for path in logs],
                "capabilities": {"stop": "completed_stage_boundary", "cancel": "owned_process_group",
                                 "review": "acknowledge_and_schedule_observation_only",
                                 "resume": False, "live_parameter_changes": False},
                "reservation_held": (job / "reservation.json").exists() and not (job / "released.json").exists(),
                "controls": controls, "log_tail": tail,
                "scientific_authority": "none; inspect the numerical producer records"}

    def log_page(self, job_id, *, stage=0, offset=0):
        """Read complete log lines with a byte cursor, including earlier stages.

        This trusted operator API returns raw logs. Blind consumers must project
        registered numerical events rather than expose native paths/tracebacks.
        Live partial lines are retried at the same offset, never silently lost.
        """
        job = self._job(job_id)
        request = _read(job / "request.json")
        if (type(stage) is not int or not 0 <= stage < len(request["stages"]) or
                type(offset) is not int or offset < 0):
            raise ValueError("Select a declared stage and nonnegative byte cursor.")
        path = job / "logs" / f"{stage:04d}.log"
        if path.is_symlink() or path.parent.is_symlink():
            raise ValueError("Linked log files cannot be read.")
        if not path.exists():
            if offset:
                raise ValueError("Offset exceeds the current log.")
            return {"available": False, "stage": stage, "offset": 0, "next_offset": 0,
                    "at_eof": True, "awaiting_line": False, "text": ""}
        if not path.is_file() or path.stat().st_nlink != 1:
            raise ValueError("Logs must be private regular files.")
        size = path.stat().st_size
        if offset > size:
            raise ValueError("Offset exceeds the current log.")
        raw, awaiting = bytearray(), False
        state = _read(job / "state.json")
        stage_finished = state["state"] in TERMINAL or stage < state.get("completed_stages", 0)
        with path.open("rb") as stream:
            if offset and offset != size:
                stream.seek(offset-1)
                if stream.read(1) != b"\n":
                    raise ValueError("Use a complete-line cursor returned as next_offset for this job and stage, "
                                     "or restart at offset=0. The log byte_count is not a reading cursor.")
            else:
                stream.seek(offset)
            while stream.tell() < size and len(raw) < 32768:
                line = stream.readline(min(1024**2+1, size-stream.tell()))
                if len(line) > 1024**2:
                    raise ValueError("An oversized log line requires operator inspection; raw bytes remain retained.")
                if not line.endswith(b"\n") and not stage_finished:
                    awaiting = True
                    break
                raw.extend(line)
        return {"available": True, "stage": stage, "offset": offset, "next_offset": offset+len(raw),
                "at_eof": offset+len(raw) == size, "awaiting_line": awaiting,
                "sha256": hashlib.sha256(raw).hexdigest(), "text": raw.decode("utf-8", "replace")}

    def control(self, job_id, *, control_id, action, expected_request, observed_at,
                review_after_seconds=None, review_notes=None):
        """Record a review, request a stage-boundary stop, or explicitly cancel.

        Review acknowledgement schedules the next inspection; it never changes
        a scientific parameter or grants/revokes permission to keep computing.
        """
        if not re.fullmatch(r"[0-9a-f]{32}", control_id):
            raise ValueError("A distinct hexadecimal control request identity is required.")
        job = self._job(job_id)
        if expected_request != _binding(job / "request.json"):
            raise ValueError("Control refers to a different frozen job configuration.")
        if type(observed_at) not in (int, float) or not math.isfinite(observed_at):
            raise ValueError("Bind the observation that motivated the intervention.")
        if action == "review" or review_notes is not None:
            if not isinstance(review_notes, str) or not review_notes.strip() or len(review_notes) > 8192:
                raise ValueError("Control notes record inspected evidence and the reason for the decision.")
        if action == "review":
            if review_after_seconds is None:
                review_after_seconds = _read(job / "request.json").get("review_after_seconds") or DEFAULT_REVIEW_SECONDS
            if (type(review_after_seconds) not in (int, float) or
                    not math.isfinite(review_after_seconds) or review_after_seconds <= 0):
                raise ValueError("A review schedules an explicit positive next observation interval.")
        elif review_after_seconds is not None:
            raise ValueError("Only a review can schedule the next observation.")
        body = {"action": action, "request": expected_request, "observed_at": observed_at}
        if review_notes is not None:
            body["review_notes"] = review_notes
        if action == "review":
            body["review_after_seconds"] = review_after_seconds
        path = job / "controls" / (control_id + ".request.json")
        reply = job / "controls" / (control_id + ".result.json")
        with _lock(self.root / "admission.lock"):
            if path.exists():
                if _read(path) != body:
                    raise ValueError("Control identity already binds a different request.")
            else:
                _write(path, body)
                if action not in ("stop", "cancel", "review") or ((job / "result.json").exists() and action != "review"):
                    _write(reply, {"outcome": "rejected", "reason": "unsupported_action_or_terminal_job",
                                   "request": _binding(path), "observed_at": time.time()})
                elif action == "review":
                    now = time.time()
                    _write(reply, {"outcome": "applied", "reason": "observation_reviewed",
                                   "request": _binding(path), "observed_at": now,
                                   "next_review_at": None if (job / "result.json").exists() else now + review_after_seconds})
                elif not (job / "reservation.json").exists() and not (job / "dispatch.json").exists():
                    self._not_started(job, "CANCELLED" if action == "cancel" else "STOPPED", "explicit_control_before_dispatch")
                    _write(reply, {"outcome": "applied", "reason": "job_not_started",
                                   "request": _binding(path), "observed_at": time.time()})
            if action == "cancel" and not reply.exists() and self._cancel_stopped(job):
                _write(reply, {"outcome": "applied", "reason": "cancelled_after_driver_exit",
                               "request": _binding(path), "observed_at": time.time()})
        return {"control": control_id, "result": _read(reply) if reply.exists() else {"outcome": "requested"}}

    def _cancel_stopped(self, job):
        """Finish explicit cancellation after a lost driver and its one known stage.

        Absence alone never restarts work or supplies a successful result. The
        one-use started claim and driver lock exclude another execution owner;
        both the backend and the stage must have stopped. A multi-stage driver
        might have started another group after its last durable observation.
        """
        if not (job / 'started.json').exists() or (job / 'result.json').exists():
            return False
        if len(_read(job / 'request.json')['stages']) != 1:
            return False
        try:
            with _lock(job / 'driver.lock', blocking=False):
                if _backend(job, self.config['tmux']) not in {'dead', 'absent'}:
                    return False
                state = _read(job / 'state.json')
                driver = _read(job / 'started.json')['pid']
                stage = state.get('stage_process_group')
                if state.get('driver_pid') != driver or type(stage) is not int or stage <= 0:
                    return False  # A never-observed stage has no complete process accounting.
                groups = sorted({driver, stage})
                if any(pid in groups or group in groups for pid, group, _ in _processes()):
                    return False
                result = {**state, 'state': 'CANCELLED', 'reason': 'explicit_cancel_after_driver_exit',
                          'observed_at': time.time(), 'request': _binding(job / 'request.json'),
                          'processes_stopped': True, 'groups': groups, 'stages': [],
                          'outputs': _inventory(job / 'work')}
                _write(job / 'result.json', result)
                _write(job / 'state.json', result, replace=True)
                return True
        except (OSError, subprocess.SubprocessError):
            return False  # Unknown process observations keep the original reservation.

    def collect(self, job_id):
        """Reopen the complete output inventory; never rerun a stage or infer numerical quality."""
        view = self.reconcile(job_id)
        job = self._job(job_id)
        if not (job / "result.json").exists() or view["reservation_held"]:
            raise ValueError("Execution is unresolved or owned processes have not stopped.")
        result = _read(job / "result.json")
        if result["request"] != _binding(job / "request.json"):
            raise ValueError("Collected result does not bind this frozen request.")
        self._frozen(job, environment=False)  # Completed reads do not requalify the installed runtime.
        if ((job / "released.json").exists() and
                _read(job / "released.json")["result"] != _binding(job / "result.json")):
            raise ValueError("Released result bytes changed.")
        if result["outputs"] != _inventory(job / "work"):
            raise ValueError("Retained output inventory is incomplete or changed.")
        return {"job": job_id, "result": result, "result_binding": _binding(job / "result.json"),
                "output_root": job / "work",
                "scientific_authority": "none; existing numerical readers assess the retained attempts"}


def _pending(job):
    requests = []
    for path in sorted((job / "controls").glob("*.request.json")):
        if not path.with_name(path.name.replace(".request.", ".result.")).exists():
            control = _read(path)
            if control["request"] != _binding(job / "request.json"):
                raise ValueError("Control does not bind the active configuration.")
            if control["action"] in ("stop", "cancel"):
                accepted = path.with_name(path.name.replace(".request.", ".accepted."))
                if not accepted.exists():
                    _write(accepted, {"outcome": "accepted", "request": _binding(path),
                                      "configuration": control["request"], "observed_at": time.time()})
                if control["action"] == "stop":
                    try:
                        if not (job / "controls" / "stop.requested").exists():
                            _write(job / "controls" / "stop.requested", True)
                    except OSError:
                        # Retry cooperation on the next poll. The accepted
                        # whole-stage stop still applies if this signal fails.
                        pass
            requests.append((path, control))
    return requests


def _terminate(process):
    """Stop this reviewed stage's process group; detached descendants are unsupported."""
    for sig, grace in ((signal.SIGTERM, 1.0), (signal.SIGKILL, 4.0)):
        try:
            os.killpg(process.pid, sig)
        except ProcessLookupError:
            pass
        deadline = time.monotonic() + grace
        while time.monotonic() < deadline:
            process.poll()
            if not any(group == process.pid for _, group, _ in _processes()):
                return
            time.sleep(SAMPLE_SECONDS)
    raise RuntimeError("Owned processes did not confirm termination.")


def _drive(root, job_id):
    executor = LocalExecution(root)
    job = executor._job(job_id)
    # A durable one-use claim and a held driver lock forbid a duplicate backend launch.
    with _lock(job / "driver.lock", blocking=False):
        _write(job / "started.json", {"pid": os.getpid(), "started_at": time.time()})
        start = time.monotonic()
        state, stages, groups, process = "FAILED", [], [os.getpgrp()], None
        peak = None
        request = allocation = None
        observation_write_failures = 0
        reason = "driver_failure"
        stopped = True
        try:
            request = executor._frozen(job)
            if _read(job / "dispatch.json")["request"] != _binding(job / "request.json"):
                raise ValueError("Dispatch does not bind this frozen request.")
            reservation = _read(job / 'reservation.json')
            allocation = {key: reservation[key] for key in ('threads', 'memory_bytes')}
            request = {**request, **allocation}
            for ordinal, stage in enumerate(request["stages"]):
                pending = _pending(job)
                if any(r["action"] in ("stop", "cancel") for _, r in pending):
                    state = "CANCELLED" if any(r["action"] == "cancel" for _, r in pending) else "STOPPED"
                    reason = "explicit_control_at_stage_boundary"
                    break
                if ordinal:
                    executor._frozen(job)
                begun = time.monotonic()
                cpu_samples, cpu_total, cpu_peak, sampled_at = {}, 0., 0., begun
                cpu_incomplete_samples, cpu_last_complete = 0, 0.
                memory_incomplete_samples = 0
                log = job / "logs" / (f"{ordinal:04d}.log")
                with log.open("xb") as stream:
                    process = subprocess.Popen([request.get("python") or executor.config["python"], *stage["argv"][1:]],
                                               cwd=job / "work", env=_environment(job, request["threads"], request["memory_bytes"]),
                                               stdin=subprocess.DEVNULL, stdout=stream, stderr=stream,
                                               start_new_session=True)
                    groups.append(process.pid)
                    interrupted = None
                    while True:
                        try:
                            rows = _processes()
                            rss = sum(r for pid, group, r in rows if group == process.pid or pid == os.getpid())
                            peak = max(peak or 0, rss)
                        except Exception:
                            # Resource telemetry must not become a kill switch.
                            # Process ownership is checked again before release.
                            rows, rss = None, None
                            memory_incomplete_samples += 1
                        try:
                            if rows is None:
                                raise OSError("Process sample unavailable")
                            sample = _cpu_sample({process.pid}, processes=rows)
                            expected = {pid for pid, group, _ in rows if group == process.pid}
                            cpu_status = ('sampled' if expected <= {key[0] for key in sample}
                                          else 'partial')
                        except Exception:
                            # CPU utilization is diagnostic. Losing this optional
                            # observer must not abort a scientifically valid stage.
                            # Explicit control checks still run.
                            sample, cpu_status = {}, 'unavailable'
                        cpu_incomplete_samples += cpu_status != 'sampled'
                        cpu_samples.update({key: value[0] for key, value in sample.items()})
                        now, total_cpu = time.monotonic(), sum(cpu_samples.values())
                        cpu_total, cpu_cores = total_cpu, None
                        if cpu_status == 'sampled':
                            cpu_cores = max(0., total_cpu-cpu_last_complete)/max(now-sampled_at, 1e-9)
                            cpu_last_complete, sampled_at = total_cpu, now
                            cpu_peak = max(cpu_peak, cpu_cores)
                        elapsed = time.monotonic() - start
                        observation = {"state": "RUNNING", "stage": stage["id"],
                               "driver_pid": os.getpid(), "stage_process_group": process.pid,
                               "completed_stages": len(stages), "total_stages": len(request["stages"]),
                               "observed_at": time.time(), "elapsed_seconds": elapsed,
                               "sampled_rss_bytes": rss, "sampled_peak_rss_bytes": peak,
                               "memory_observation_status": "sampled" if rss is not None else "unavailable",
                               "incomplete_memory_samples": memory_incomplete_samples,
                               "estimate_exceeded": _estimate_exceeded(request, elapsed, peak),
                               "observation_write_failures": observation_write_failures,
                               "sampled_stage_cpu_seconds": cpu_total, "sampled_stage_cpu_cores": cpu_cores,
                               "sampled_stage_peak_cpu_cores": cpu_peak,
                               "sampled_stage_process_threads": (sum(value[1] for value in sample.values())
                                                                 if cpu_status != 'unavailable' else None),
                               "cpu_observation_status": cpu_status,
                               "incomplete_cpu_samples": cpu_incomplete_samples,
                               "allocated_threads": request['threads']}
                        try:
                            _write(job / "state.json", observation, replace=True)
                        except OSError:
                            observation_write_failures += 1
                        pending = _pending(job)
                        if any(r["action"] == "cancel" for _, r in pending):
                            interrupted = "CANCELLED"
                        if interrupted:
                            _terminate(process)
                            break
                        if process.poll() is not None:
                            try:
                                descendants = any(group == process.pid for _, group, _ in _processes())
                            except (OSError, ValueError, subprocess.SubprocessError):
                                descendants, stopped = False, None
                            if descendants:
                                _terminate(process)
                                interrupted = "FAILED"
                            break
                        time.sleep(SAMPLE_SECONDS)
                    code = process.wait(timeout=5)
                stages.append({"id": stage["id"], "returncode": code,
                               "elapsed_seconds": time.monotonic() - begun,
                               "sampled_cpu_seconds": cpu_total, "sampled_peak_cpu_cores": cpu_peak,
                               "incomplete_memory_samples": memory_incomplete_samples,
                               "incomplete_cpu_samples": cpu_incomplete_samples})
                process = None
                if interrupted or code:
                    state, reason = interrupted or "FAILED", "stage_interrupted_or_failed"
                    break
                try:
                    for name in stage["required_outputs"]:
                        path = job / "work" / name
                        if any(p.is_symlink() for p in (path, *path.parents)):
                            raise ValueError("Linked required output.")
                        _binding(path)
                except (OSError, ValueError):
                    state, reason = "OUTPUT_INVALID", "missing_or_linked_required_output"
                    break
            else:
                state, reason = "SUCCEEDED", "all_declared_stages_returned_and_required_files_present"
            executor._frozen(job)
        except (Exception, KeyboardInterrupt) as error:
            reason = "driver_" + type(error).__name__
            state = "FAILED"
        finally:
            if process is not None:
                try:
                    _terminate(process)
                    process.wait(timeout=5)
                except (Exception, KeyboardInterrupt):
                    stopped = False
            try:
                outputs = _inventory(job / "work")
            except (OSError, ValueError):
                outputs, state, reason = {}, "OUTPUT_INVALID", "unsafe_output_inventory"
            result = {"state": state, "reason": reason, "observed_at": time.time(),
                      "request": _binding(job / "request.json"),
                      "allocation": allocation,
                      "elapsed_seconds": time.monotonic() - start, "sampled_peak_rss_bytes": peak,
                      "estimate_exceeded": (_estimate_exceeded(request, time.monotonic() - start, peak)
                                          if request is not None else None),
                      "observation_write_failures": observation_write_failures,
                      "sampled_cpu_seconds": sum(stage.get('sampled_cpu_seconds', 0.) for stage in stages),
                      "stages": stages, "outputs": outputs, "groups": groups, "processes_stopped": stopped}
            with _lock(executor.root / "admission.lock"):
                for path, control in _pending(job):
                    # Finishing the last stage also fulfils a boundary stop.
                    # Only the producer can say whether it returned early at
                    # an internal checkpoint; C does not infer that claim.
                    boundary_stop = control["action"] == "stop" and state in {"STOPPED", "SUCCEEDED"}
                    applied = (control["action"] == "cancel" and state == "CANCELLED" or
                               boundary_stop)
                    _write(path.with_name(path.name.replace(".request.", ".result.")),
                           {"outcome": "applied" if applied else "not_applied", "request": _binding(path),
                            "reason": reason, "safe_point": "stage_boundary" if boundary_stop else None,
                            "observed_at": time.time()})
                _write(job / "result.json", result)
                _write(job / "state.json", result, replace=True)


def numerical_sources(checkout):
    """The numerical execution closure excludes category data, lattice proposal and credentials."""
    root = Path(checkout)
    paths = ["prototype/autotqft/dshworker.py", "prototype/autotqft/search/programs/__init__.py",
             "integrations/dsh/contracts/autotqft-program.v1.schema.json",
             "integrations/dsh/programs/numerical-study/program.json"]
    paths += ["prototype/autotqft/realization/" + name + ".py" for name in
              ("numerical_program", "numerical_input", "numerical_precision", "product_indices", "numerical_execution", "numerical_storage", "resource_read", "dense_reference", "mps", "mps_observables", "observables", "topological_observables", "finite_size",
               "low_energy", "matrix_free", "conserved_sectors", "translation_sectors", "low_energy_run", "slepc_solver", "pauli_count", "pauli_reference", "pauli_block_counts", "majorana_reference", "spectral_window", "spectral_guard")]
    paths += [p.relative_to(root).as_posix() for p in (root / "prototype/autotqft/lattice").glob("*.py")
              if not p.name.endswith("_test.py") and p.name not in
              {"hu_worker_conformance.py"}]
    # Preserve explicit package initializers when the checkout supplies them.
    for directory in ("prototype/autotqft", "prototype/autotqft/search", "prototype/autotqft/realization"):
        if (root / directory / "__init__.py").exists():
            paths.append(directory + "/__init__.py")
    return sorted(set(paths))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="verb", required=True)
    for verb in ("submit", "inspect", "collect", "reconcile", "_drive"):
        command = sub.add_parser(verb)
        command.add_argument("pool")
        command.add_argument("job")
    args = parser.parse_args()
    if args.verb == "_drive":
        _drive(args.pool, args.job)
    else:
        print(json.dumps(getattr(LocalExecution(args.pool), args.verb)(args.job), default=str))


if __name__ == "__main__":
    main()
