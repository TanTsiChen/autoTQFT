"""Local tmux execution of frozen, caller-reviewed numerical Python stages.

This is a trusted-side operational API, not an arbitrary-code tool for a model.
One pool reserves threads and sampled RSS budgets for its own jobs. The ordered
stages run without the submitting client, a model provider or a log reader.
Scientific producers and readers retain their existing formats and authority.
There is no automatic retry, solver resume, live parameter edit or reboot recovery.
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
import time
import uuid


THREAD_ENV = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
              "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS")
TERMINAL = {"SUCCEEDED", "FAILED", "OUTPUT_INVALID", "STOPPED", "CANCELLED",
            "TIMEOUT", "MEMORY_LIMIT", "RESOURCE_REFUSED", "INPUT_INVALID"}
SAMPLE_SECONDS = 0.2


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


def host_headroom():
    """Current local capacity hint, separate from this pool's reservations.

    The qualified backend is macOS. Free plus inactive pages is a conservative
    planning observation, not an allocation or an operating-system memory cap.
    """
    raw = subprocess.run(["/usr/bin/vm_stat"], capture_output=True, text=True,
                         check=True, timeout=5).stdout
    page = int(re.search(r"page size of (\d+) bytes", raw).group(1))
    pages = {key: int(value) for key, value in re.findall(r"^(Pages [^:]+):\s+(\d+)\.", raw, re.M)}
    return {"threads": os.cpu_count(), "available_memory_bytes": page * (
        pages["Pages free"] + pages["Pages inactive"]), "observed_at": time.time()}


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


def _environment(job, threads):
    return {"PATH": os.defpath, "LC_ALL": "C", "PYTHONNOUSERSITE": "1",
            "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUNBUFFERED": "1",
            "PYTHONPATH": str(job / "source" / "prototype"),
            "TMPDIR": str(job / "tmp"), **{name: str(threads) for name in THREAD_ENV}}


class LocalExecution:
    """A shared, explicit local allocation. Operations return without waiting for science."""

    def __init__(self, root):
        self.root = Path(root).absolute()
        if self.root.is_symlink():
            raise ValueError("The execution pool must not be linked.")
        self.root = self.root.resolve()
        self.config = _read(self.root / "pool.json")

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
        _write(root / "pool.json", {"threads": threads, "memory_bytes": memory_bytes,
                                   "tmux": tmux, "python": os.path.abspath(sys.executable)})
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
            reservations = [_read(p / "reservation.json") for p in (self.root / "jobs").iterdir()
                            if (p / "reservation.json").exists() and not (p / "released.json").exists()]
            headroom = host_headroom()
            reserved = {key: sum(row[key] for row in reservations) for key in ("threads", "memory_bytes")}
            capacity = {key: self.config[key] for key in reserved}
            available = {
                "threads": max(0, min(capacity["threads"], headroom["threads"]) - reserved["threads"]),
                "memory_bytes": max(0, min(capacity["memory_bytes"], headroom["available_memory_bytes"])
                                    - reserved["memory_bytes"])}
            return {"pool_capacity": capacity, "reserved": reserved, "host_observation": headroom,
                    "available": available,
                    "scope": "conservative C admission estimate with full outstanding reservations charged; read-only, not an allocation"}

    def prepare(self, *, source_root, source_paths, inputs, stages, threads,
                memory_bytes, wall_seconds, request_id=None):
        """Freeze reviewed code/input bytes before admission; no shell or model code intake.

        Each stage has an id, an argv beginning with `python`, and the complete
        required_outputs relative to work/. Stages are sequential prerequisites.
        Scientific policy inside a stage remains owned by that numerical driver.
        """
        if (any(type(v) is not int or v <= 0 for v in (threads, memory_bytes)) or
                type(wall_seconds) not in (int, float) or not math.isfinite(wall_seconds) or wall_seconds <= 0):
            raise ValueError("Explicit positive operational resource limits are required.")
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
        job = self.root / "jobs" / job_id
        job.mkdir()
        for directory in ("source", "input", "work", "logs", "controls", "tmp"):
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
            if not isinstance(raw, bytes):
                raise ValueError("Freeze exact input bytes before preparing execution.")
            files["input/" + name] = raw
        for name, raw in files.items():
            path = job / name
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as stream:
                stream.write(raw)
                stream.flush()
                os.fsync(stream.fileno())
            path.chmod(0o444)
        request = {"job": job_id, "created_at": time.time(), "stages": stages,
                   "threads": threads, "memory_bytes": memory_bytes, "wall_seconds": wall_seconds,
                   "files": {name: _binding(job / name) for name in sorted(files)},
                   "pool": _binding(self.root / "pool.json"), "runtime": _runtime()}
        _write(job / "request.json", request)
        (job / "request.json").chmod(0o444)
        _write(job / "state.json", {"state": "PREPARED", "observed_at": time.time(),
                                    "completed_stages": 0, "total_stages": len(stages)})
        return {"job": job_id, "request": _binding(job / "request.json")}

    def _frozen(self, job, *, environment=True):
        request = _read(job / "request.json")
        if environment and (request["pool"] != _binding(self.root / "pool.json") or request["runtime"] != _runtime()):
            raise ValueError("The execution environment changed after preparation.")
        actual = {prefix + "/" + name: ref for prefix in ("input", "source")
                  for name, ref in _inventory(job / prefix).items()}
        if actual != request["files"]:
            raise ValueError("Frozen numerical source or inputs changed.")
        return request

    def prepared(self, job_id):
        """Trusted consumer view of bound input bytes and the fixed stage request.

        This does not admit work or require the old installed runtime when
        inspecting completed inputs. Submission still checks that runtime.
        """
        job = self._job(job_id)
        specification = self._frozen(job, environment=False)
        return {"job": job_id, "request": _binding(job / "request.json"),
                "specification": specification,
                "inputs": {name: (job / "input" / name).read_bytes()
                           for name in _inventory(job / "input")}}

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
                        not result["processes_stopped"] or
                        any(group in result["groups"] for _, group, _ in _processes())):
                    continue
            except (OSError, ValueError, subprocess.SubprocessError):
                continue
            _write(job / "released.json", {"observed_at": time.time(),
                                           "result": _binding(job / "result.json")})

    def reconcile(self, job_id):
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
        return self.inspect(job_id)

    def submit(self, job_id):
        job = self._job(job_id)
        with _lock(self.root / "admission.lock"):
            if (job / "dispatch.json").exists() or (job / "result.json").exists():
                pass  # Repeated requests reconcile; they can never execute a second launch.
            else:
                request = self._frozen(job)
                self._release_finished()
                reservations = [_read(p / "reservation.json") for p in (self.root / "jobs").iterdir()
                                if (p / "reservation.json").exists() and not (p / "released.json").exists()]
                headroom = host_headroom()
                committed_memory = sum(r["memory_bytes"] for r in reservations) + request["memory_bytes"]
                committed_threads = sum(r["threads"] for r in reservations) + request["threads"]
                fits = (committed_threads <= self.config["threads"]
                        and committed_memory <= self.config["memory_bytes"]
                        and committed_threads <= headroom["threads"]
                        # Conservatively charge existing reservations in full: their
                        # currently unused memory may be needed before the next poll.
                        and committed_memory <= headroom["available_memory_bytes"])
                if not fits:
                    result = {"state": "RESOURCE_REFUSED", "observed_at": time.time(),
                              "request": _binding(job / "request.json"),
                              "reason": "pool_capacity_or_host_headroom", "processes_stopped": True,
                              "groups": [], "stages": [], "outputs": {}, "headroom": headroom}
                    _write(job / "result.json", result)
                    _write(job / "state.json", result, replace=True)
                else:
                    _write(job / "reservation.json", {k: request[k] for k in ("threads", "memory_bytes")})
                    # This durable marker precedes dispatch. An interrupted client leaves an
                    # unresolved request, never an invitation to launch again.
                    _write(job / "dispatch.json", {"request": _binding(job / "request.json"),
                                                  "submitted_at": time.time()})
                    env = _environment(job, request["threads"])
                    argv = [self.config["tmux"], "new-session", "-d", "-s", job_id, "-n", "compute",
                            "-c", str(job), "/usr/bin/env", "-i", *[k + "=" + v for k, v in env.items()],
                            self.config["python"], "-B", str(job / "source" / "driver.py"),
                            "_drive", str(self.root), job_id]
                    try:
                        dispatched = subprocess.run(argv, stdin=subprocess.DEVNULL, capture_output=True, timeout=5)
                        _write(job / "dispatch-observation.json", {"returncode": dispatched.returncode,
                                                                  "observed_at": time.time()})
                    except (OSError, subprocess.SubprocessError):
                        pass  # Backend evidence may arrive after a lost acknowledgement.
        return self.reconcile(job_id)

    def inspect(self, job_id, *, log_bytes=4096):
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
        if (job / "dispatch.json").exists() and state["state"] == "PREPARED":
            state = {**state, "state": "SUBMISSION_UNKNOWN"}
        elif state["state"] == "RUNNING" and backend in {"dead", "absent"}:
            state = {**state, "state": "EXECUTION_UNRESOLVED"}
        request = _read(job / "request.json")
        return {"job": job_id, "request": _binding(job / "request.json"), "last_observation": state,
                "observation": observation, "backend": backend,
                "allocation": {k: request[k] for k in ("threads", "memory_bytes", "wall_seconds")},
                "capabilities": {"stop": "completed_stage_boundary", "cancel": "owned_process_group",
                                 "resume": False, "live_parameter_changes": False},
                "reservation_held": (job / "reservation.json").exists() and not (job / "released.json").exists(),
                "controls": controls, "log_tail": tail,
                "scientific_authority": "none; inspect the numerical producer records"}

    def control(self, job_id, *, control_id, action, expected_request, observed_at):
        """Request stage-boundary stop or explicit cancellation, with idempotent acknowledgement."""
        if not re.fullmatch(r"[0-9a-f]{32}", control_id):
            raise ValueError("A distinct hexadecimal control request identity is required.")
        job = self._job(job_id)
        if expected_request != _binding(job / "request.json"):
            raise ValueError("Control refers to a different frozen job configuration.")
        if type(observed_at) not in (int, float) or not math.isfinite(observed_at):
            raise ValueError("Bind the observation that motivated the intervention.")
        body = {"action": action, "request": expected_request, "observed_at": observed_at}
        path = job / "controls" / (control_id + ".request.json")
        reply = job / "controls" / (control_id + ".result.json")
        with _lock(self.root / "admission.lock"):
            if path.exists():
                if _read(path) != body:
                    raise ValueError("Control identity already binds a different request.")
            else:
                _write(path, body)
                if action not in ("stop", "cancel") or (job / "result.json").exists():
                    _write(reply, {"outcome": "rejected", "reason": "unsupported_action_or_terminal_job",
                                   "request": _binding(path), "observed_at": time.time()})
        return {"control": control_id, "result": _read(reply) if reply.exists() else {"outcome": "requested"}}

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
        peak = 0
        reason = "driver_failure"
        stopped = True
        try:
            request = executor._frozen(job)
            if _read(job / "dispatch.json")["request"] != _binding(job / "request.json"):
                raise ValueError("Dispatch does not bind this frozen request.")
            for ordinal, stage in enumerate(request["stages"]):
                pending = _pending(job)
                if any(r["action"] in ("stop", "cancel") for _, r in pending):
                    state = "CANCELLED" if any(r["action"] == "cancel" for _, r in pending) else "STOPPED"
                    reason = "explicit_control_at_stage_boundary"
                    break
                executor._frozen(job)
                if time.monotonic() - start >= request["wall_seconds"]:
                    state, reason = "TIMEOUT", "wall_budget_exhausted_before_stage"
                    break
                begun = time.monotonic()
                log = job / "logs" / (f"{ordinal:04d}.log")
                with log.open("xb") as stream:
                    process = subprocess.Popen([executor.config["python"], *stage["argv"][1:]],
                                               cwd=job / "work", env=_environment(job, request["threads"]),
                                               stdin=subprocess.DEVNULL, stdout=stream, stderr=stream,
                                               start_new_session=True)
                    groups.append(process.pid)
                    interrupted = None
                    while True:
                        rows = _processes()
                        rss = sum(r for pid, group, r in rows if group == process.pid or pid == os.getpid())
                        peak = max(peak, rss)
                        elapsed = time.monotonic() - start
                        _write(job / "state.json", {"state": "RUNNING", "stage": stage["id"],
                               "driver_pid": os.getpid(), "stage_process_group": process.pid,
                               "completed_stages": len(stages), "total_stages": len(request["stages"]),
                               "observed_at": time.time(), "elapsed_seconds": elapsed,
                               "sampled_rss_bytes": rss, "sampled_peak_rss_bytes": peak}, replace=True)
                        pending = _pending(job)
                        if any(r["action"] == "cancel" for _, r in pending):
                            interrupted = "CANCELLED"
                        elif elapsed > request["wall_seconds"]:
                            interrupted = "TIMEOUT"
                        elif rss > request["memory_bytes"]:
                            interrupted = "MEMORY_LIMIT"
                        if interrupted:
                            _terminate(process)
                            break
                        if process.poll() is not None:
                            if any(group == process.pid for _, group, _ in _processes()):
                                _terminate(process)
                                interrupted = "FAILED"
                            break
                        time.sleep(SAMPLE_SECONDS)
                    code = process.wait(timeout=5)
                stages.append({"id": stage["id"], "returncode": code,
                               "elapsed_seconds": time.monotonic() - begun})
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
                      "elapsed_seconds": time.monotonic() - start, "sampled_peak_rss_bytes": peak,
                      "stages": stages, "outputs": outputs, "groups": groups, "processes_stopped": stopped}
            with _lock(executor.root / "admission.lock"):
                for path, control in _pending(job):
                    applied = (control["action"] == "cancel" and state == "CANCELLED" or
                               control["action"] == "stop" and state == "STOPPED")
                    _write(path.with_name(path.name.replace(".request.", ".result.")),
                           {"outcome": "applied" if applied else "not_applied", "request": _binding(path),
                            "reason": reason, "safe_point": "stage_boundary" if state == "STOPPED" else None,
                            "observed_at": time.time()})
                _write(job / "result.json", result)
                _write(job / "state.json", result, replace=True)


def first_round_sources(checkout):
    """The first-round closure excludes category data, lattice proposal and credentials."""
    root = Path(checkout)
    paths = ["prototype/autotqft/dshworker.py", "prototype/autotqft/search/programs/__init__.py",
             "integrations/dsh/contracts/autotqft-program.v1.schema.json",
             "integrations/dsh/programs/numerical-study/program.json"]
    paths += ["prototype/autotqft/realization/" + name + ".py" for name in
              ("numerical_program", "numerical_input", "numerical_precision", "dense_reference", "first_round", "first_round_observables", "finite_size",
               "low_energy", "matrix_free", "low_energy_run", "block_ritz", "pauli_count", "pauli_reference", "pauli_block_counts", "majorana_reference", "spectral_window", "spectral_guard")]
    paths += [p.relative_to(root).as_posix() for p in (root / "prototype/autotqft/lattice").glob("*.py")
              if not p.name.endswith("_test.py") and p.name not in
              {"hu_worker_conformance.py", "target_handoff_example.py"}]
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
