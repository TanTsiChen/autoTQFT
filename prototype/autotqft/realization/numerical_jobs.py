"""The numerical role's fixed first-round connection to a persistent C job.

Only trusted preparation chooses the shared pool and allocation. Model tools
cannot supply code, paths, stage argv, another job or a different physical task.
The compute producer stays immutable; collection supplies the same attempts
to a fresh blind analysis context.
"""

from __future__ import annotations

import argparse
from copy import deepcopy
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import uuid

from autotqft.realization.numerical_execution import LocalExecution, first_round_sources, default_threads, TERMINAL


STAGES = [{"id": "study", "argv": ["python", "-B", "-m", "autotqft.realization.first_round",
                                   "--task", "../input", "--output", "study", "--compute-only"],
           "required_outputs": ["study/worker/ledger.json", "study/numerical/computation.json"]}]


def preview(task, pool, *, threads=None, memory_bytes, wall_seconds=None, review_after_seconds=None):
    """Propose a resource-bounded policy for a fresh task, without submission.

    Explicit caller limits and numeric compute-host observations supply the
    budget. Keep the original requested sizes and all preflight refusals.
    Time is an optional cost estimate; no uncalibrated runtime forecast is inferred.
    Report unavailable allocations without silently reducing threads or memory.
    """
    from autotqft.realization import first_round
    from autotqft.realization.numerical_program import task_inputs, binding, validate_policy
    if ((threads is not None and (type(threads) is not int or threads <= 0)) or
            type(memory_bytes) is not int or memory_bytes <= 0 or
            any(value is not None and (type(value) not in (int, float) or
                not math.isfinite(value) or value <= 0) for value in (wall_seconds, review_after_seconds))):
        raise ValueError("Positive local allocations and optional positive time estimates/review intervals are required.")
    inputs = task_inputs(task)
    policy = json.loads(inputs["policy.json"])
    if "first_round" not in policy:
        raise ValueError("Resource planning requires the existing first-round policy.")
    resources = LocalExecution(pool).resources()
    memory = memory_bytes
    allocation = {"threads": default_threads(resources) if threads is None else threads,
                  "memory_bytes": memory, "wall_seconds": wall_seconds}
    if review_after_seconds is not None:
        allocation["review_after_seconds"] = review_after_seconds
    report = {"input_bindings": {name: binding(raw) for name, raw in inputs.items()},
              "requested_limits": {"threads": threads, "memory_bytes": memory_bytes, "wall_seconds": wall_seconds},
              "resources": resources, "allocation": allocation,
              "scope": "numerical preflight only; no reservation, eigensolve, runtime forecast or scaling-adequacy claim"}
    host = resources["host_observation"]
    capacity = min(resources["pool_capacity"]["threads"], host.get("usable_logical_threads", host["threads"]))
    if (not allocation["threads"] or allocation["threads"] > capacity or
            memory > resources["pool_capacity"]["memory_bytes"]):
        return {**report, "status": "resources_unavailable", "policy": None,
                "requested_sizes": first_round.size_plan(json.loads(inputs["model.json"]), policy)}
    admission = ("ready" if allocation["threads"] <= resources["available"]["threads"] and
                 memory <= resources["available"]["memory_bytes"] else "waiting_for_resources")
    if max(policy.get("memory_bytes", 0), policy.get("low_energy", {}).get("memory_bytes", 0)) > memory:
        raise ValueError("The numerical solver allocation exceeds the granted job memory.")
    policy.setdefault("memory_bytes", memory)
    validate_policy(policy)
    schedule = first_round.instance_schedule(json.loads(inputs["model.json"]), policy)
    return {**report, "status": "planned" if any(row["availability"] == "ready" for row in schedule)
            else "no_ready_instances", "admission": admission, "policy": policy, "instance_schedule": schedule}


def prepare(task, pool, output, *, threads=None, memory_bytes, wall_seconds=None, review_after_seconds=None, after=()):
    """Freeze one allocation before inference; the returned local receipt permits reconnection."""
    from autotqft.realization.numerical_program import task_inputs, encoded
    inputs = task_inputs(task)
    if "first_round" not in json.loads(inputs["policy.json"]):
        raise ValueError("Persistent execution requires the declared first-round study policy.")
    policy = json.loads(inputs["policy.json"])
    if max(policy.get("memory_bytes", 0), policy.get("low_energy", {}).get("memory_bytes", 0)) > memory_bytes:
        raise ValueError("The numerical solver allocation exceeds the granted job memory.")
    output = Path(output)
    if output.exists() or output.resolve().is_relative_to(Path(task).resolve()):
        raise ValueError("Use a fresh local execution receipt outside the physical task.")
    executor = LocalExecution(pool)
    checkout = Path(__file__).resolve().parents[3]
    request = executor.prepare(source_root=checkout, source_paths=first_round_sources(checkout),
                               inputs=inputs, stages=deepcopy(STAGES), threads=threads,
                               memory_bytes=memory_bytes, wall_seconds=wall_seconds,
                               review_after_seconds=review_after_seconds, after=after)
    receipt = {"pool": str(executor.root), **request}
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("xb") as stream:
        stream.write(encoded(receipt))
    return request


class StudyJob:
    def __init__(self, receipt, inputs):
        from autotqft.realization.study_handoff import read_file
        path = Path(receipt)
        config = json.loads(read_file(path.parent, path.name))
        if set(config) not in ({"pool", "job", "request"}, {"pool", "job", "request", "review"}):
            raise ValueError("Unexpected local numerical execution configuration.")
        self.pool = LocalExecution(config["pool"])
        prepared = self.pool.prepared(config["job"])
        if (prepared["request"] != config["request"] or prepared["inputs"] != inputs or
                prepared["specification"]["stages"] != STAGES):
            raise ValueError("The numerical job differs from this physical task or fixed consumer.")
        policy = json.loads(inputs["policy.json"])
        if max(policy.get("memory_bytes", 0), policy.get("low_energy", {}).get("memory_bytes", 0)) > prepared["specification"]["memory_bytes"]:
            raise ValueError("The numerical solver allocation exceeds the granted job memory.")
        self.job = prepared["job"]
        # C writes canonical JSON. Collection verifies these bytes against the
        # original request binding before retaining them outside the catalogue.
        self.request_bytes = (json.dumps(prepared["specification"], sort_keys=True, allow_nan=False) + "\n").encode()
        self.ledger = {"job": self.job, "request": prepared["request"],
                       "state": "PREPARED", "collection": None}
        self.collected = False
        self.review = deepcopy(config.get("review"))
        self.review_pages = []
        self.review_observed = False
        self.review_completed = False
        if self.review is not None:
            if (set(self.review) != {"id", "snapshot", "previous_review"} or
                    not re.fullmatch(r"[0-9a-f]{32}", self.review["id"]) or
                    self.review["snapshot"]["request"] != config["request"]):
                raise ValueError("Invalid scheduled numerical review.")
            snapshot = self.review["snapshot"]
            if set(snapshot["offsets"]) != set(snapshot["ends"]):
                raise ValueError("Invalid review log bounds.")
            for key, end in snapshot["ends"].items():
                start = snapshot["offsets"][key]
                if (not re.fullmatch(r"[0-9]+", key) or int(key) >= len(STAGES) or
                        type(start) is not int or type(end) is not int or not 0 <= start <= end):
                    raise ValueError("Invalid review log bounds.")
            self.review_cursors = dict(snapshot["offsets"])
            self.ledger["review"] = {"id": self.review["id"], "read_pages": self.review_pages,
                                     "completed": False}

    def inspect(self):
        from autotqft.realization.numerical_program import progress_event
        view = self.pool.reconcile(self.job)
        self.ledger["state"] = view["last_observation"]["state"]
        self.review_observed = True
        fields = {"state", "stage", "completed_stages", "total_stages", "observed_at",
                  "elapsed_seconds", "sampled_rss_bytes", "sampled_peak_rss_bytes", "reason",
                  "allocated_threads", "sampled_stage_cpu_seconds", "sampled_stage_cpu_cores",
                  "sampled_stage_peak_cpu_cores", "sampled_stage_process_threads", "sampled_cpu_seconds",
                  "cpu_observation_status", "incomplete_cpu_samples", "memory_observation_status",
                  "incomplete_memory_samples", "budget_exceeded", "observation_write_failures"}
        controls = [{"control": c["control"], "action": c["request"]["action"]
                     if c["request"]["action"] in {"stop", "cancel", "review"} else "unsupported",
                     "observed_at": c["request"]["observed_at"], "result": c["result"],
                     **({"review_notes": c["request"]["review_notes"]} if c["request"].get("review_notes") else {})}
                    for c in view["controls"]]
        # Current producer progress is a closed set of finite-reference stage
        # lines. Native raw logs remain available to operators through C, but
        # paths/tracebacks from those logs are not a model resource.
        progress = [line for line in view["log_tail"].splitlines()
                    if re.fullmatch(r"numerical p[0-9]+: (?:starting finite reference|starting matrix-free low-energy|"
                                    r"first-round spectral/local/entanglement diagnostics|computed|"
                                    r"unavailable|physical_check_failed|quality_failed|implementation_failure)", line)]
        solver_progress = []
        for line in view["log_tail"].splitlines():
            if not line.startswith("numerical-progress "):
                continue
            try:
                event = json.loads(line.removeprefix("numerical-progress "))
                clean = progress_event(event)
                if clean is not None and isinstance(event.get("plan"), str) and re.fullmatch(r"p[0-9]+", event["plan"]):
                    solver_progress.append({"plan": event["plan"], **clean})
            except (ValueError, TypeError):
                continue
        return {"job": self.job, "request": deepcopy(self.ledger["request"]),
                "last_observation": {k: v for k, v in view["last_observation"].items() if k in fields},
                **{k: view[k] for k in ("observation", "backend", "allocation", "budget_policy", "review", "startup", "logs",
                                      "capabilities", "reservation_held")},
                "controls": controls, "progress": progress, "solver_progress": solver_progress,
                "computation_collected": self.collected,
                "review_agent": self.pool.review_service(self.job),
                "scope": "Operational observation, not convergence, numerical quality or a phase verdict."}

    def guide(self):
        view = self.inspect()
        state = self.ledger["state"]
        if self.review is not None:
            pending = [(int(stage), self.review_cursors[stage])
                       for stage, end in self.review["snapshot"]["ends"].items()
                       if self.review_cursors[stage] < end]
            action = None if self.review_completed else (
                {"verb": "progress", "arguments": {"stage": pending[0][0], "offset": pending[0][1]}}
                if pending else {"verb": "control", "arguments": {
                    "action": "review", "observed_at": view["last_observation"]["observed_at"]}})
            review_view = {"id": self.review["id"], "previous_review": self.review["previous_review"],
                           "snapshot": {k: self.review["snapshot"][k]
                                        for k in ("offsets", "ends", "terminal")}}
            return {"execution": view, "review_only": True, "review": review_view,
                    "review_completed": self.review_completed, "next": action,
                    "scope": "Read every pending numerical log page, interpret initialization, residuals, "
                             "counts, stages and resource use, then supply review_notes and the next interval. "
                             "Empty or silent logs leave numerical progress uncertain. Report needed "
                             "interventions in the notes. This review cannot submit, cancel, collect or freeze science."}
        if self.ledger["collection"] is not None:
            action = None
        elif state == "PREPARED":
            action = {"verb": "submit", "arguments": {}}
        elif state in TERMINAL and not view["reservation_held"]:
            action = {"verb": "collect", "arguments": {}}
        else:
            action = {"verb": "inspect", "arguments": {}}
        return {"execution": view, "next": action,
                "scope": "The accepted deterministic study runs without inference or a live agent. "
                         "A session may end pending and reconnect with the same local receipt. "
                         "Review startup using producer progress and allocation observations; "
                         "acknowledge review with the next interval after inspecting. "
                         "Periodic sampling continues without an agent. "
                         "Collect before analysis; observation loss never requests a replacement job."}

    def submit(self):
        if self.review is not None:
            raise ValueError("A scheduled reviewer cannot submit computation.")
        self.pool.submit(self.job)
        return self.inspect()

    def progress(self, *, stage=0, offset=0):
        """Page every registered numerical event; unknown raw lines stay private."""
        from autotqft.realization.numerical_program import progress_event
        bounds = {}
        if self.review is not None:
            key = str(stage)
            repeated = next((p for p in self.review_pages if p["stage"] == stage and p["offset"] == offset), None)
            if key not in self.review_cursors or (offset != self.review_cursors[key] and repeated is None):
                raise ValueError("Read the next scheduled log page without skipping new output.")
            bounds["end_offset"] = self.review["snapshot"]["ends"][key]
        page = self.pool.log_page(self.job, stage=stage, offset=offset, **bounds)
        if self.review is not None:
            record = {k: page[k] for k in ("stage", "offset", "next_offset", "sha256") if k in page}
            if repeated is not None:
                if record != repeated:
                    raise ValueError("An already observed numerical log page changed.")
            else:
                self.review_cursors[str(stage)] = page["next_offset"]
                self.review_pages.append(record)
        events, messages, unparsed = [], [], 0
        for line in page.pop("text").splitlines():
            if line.startswith("numerical-progress "):
                try:
                    event = json.loads(line.removeprefix("numerical-progress "))
                    clean = progress_event(event)
                    if clean is not None and isinstance(event.get("plan"), str) and re.fullmatch(r"p[0-9]+", event["plan"]):
                        events.append({"plan": event["plan"], **clean})
                        continue
                except (ValueError, TypeError):
                    pass
            if re.fullmatch(r"numerical p[0-9]+: (?:starting finite reference|starting matrix-free low-energy|"
                            r"first-round spectral/local/entanglement diagnostics|computed|"
                            r"unavailable|failed|low_energy_computed|implementation_failure|physical_check_failed|quality_failed)", line):
                messages.append(line)
            else:
                unparsed += 1
        return {**page, "events": events, "messages": messages, "unparsed_line_count": unparsed,
                "scope": "Live numerical diagnostics, not independently checked results. Native raw logs remain available to the operator."}

    def control(self, action, observed_at, review_after_seconds=None, review_notes=None):
        if action not in {"stop", "cancel", "review"}:
            raise ValueError("Only the declared review, stop and cancel controls are supported.")
        # A retry of the same intervention/observation has the same identity.
        identity = [self.job, action, observed_at]
        if review_after_seconds is not None:
            identity.append(review_after_seconds)
        if review_notes is not None:
            identity.append(review_notes)
        key = hashlib.sha256(json.dumps(identity).encode()).hexdigest()[:32]
        evidence = None
        if self.review is not None:
            if action != "review":
                raise ValueError("Scheduled review has no stop/cancel authority; record intervention needs in review_notes.")
            if not self.review_observed or any(self.review_cursors[k] != end
                    for k, end in self.review["snapshot"]["ends"].items()):
                raise ValueError("Inspect the job and read all scheduled numerical log pages before acknowledging review.")
            key = self.review["id"]
            evidence = {"review": key, "snapshot": self.review["snapshot"],
                        "pages": deepcopy(self.review_pages), "next_offsets": dict(self.review_cursors)}
        result = self.pool.control(self.job, control_id=key, action=action,
                                 expected_request=self.ledger["request"], observed_at=observed_at,
                                 review_after_seconds=review_after_seconds, review_notes=review_notes,
                                 review_evidence=evidence)
        if self.review is not None and result["result"]["outcome"] == "applied":
            self.review_completed = self.ledger["review"]["completed"] = True
        return result

    def collect(self, session):
        if self.review is not None:
            raise ValueError("A scheduled reviewer does not collect or freeze a scientific analysis.")
        from autotqft.realization.numerical_program import encoded, binding
        from autotqft.realization.study_handoff import read_file, reopen_numerical
        collected = self.pool.collect(self.job)
        result = collected["result"]
        result_raw = (json.dumps(result, sort_keys=True, allow_nan=False) + "\n").encode()
        if binding(result_raw) != collected["result_binding"]:
            raise ValueError("The collected operational result changed its original bytes.")
        request_raw = self.request_bytes
        if (binding(request_raw) != result["request"] or result["request"] != self.ledger["request"] or
                collected["job"] != self.job or json.loads(request_raw)["job"] != self.job):
            raise ValueError("The collected result belongs to a different numerical job.")
        self.ledger["state"] = result["state"]
        if result["state"] != "SUCCEEDED":
            self.ledger["collection"] = binding(result_raw)
            return {"state": result["state"], "computation_collected": False,
                    "result_binding": binding(result_raw),
                    "scope": "Operational nonresult retained; no scientific analysis is manufactured."}
        source = collected["output_root"] / "study"
        if any(not name.startswith("study/") for name in result["outputs"]):
            raise ValueError("Unexpected output outside the fixed numerical study.")
        reopened = reopen_numerical(source, session.document, stage="computation")
        if {k: v for k, v in reopened["input_bindings"].items() if k != "first-round.json"} != \
                {k: v for k, v in session.ledger["input_bindings"].items() if k != "first-round.json"}:
            raise ValueError("Collected computation does not match this numerical task.")
        if self.collected:
            return {"state": result["state"], "computation_collected": True,
                    "source_computation": session.ledger["source_computation"]}
        # Copy the complete original producer output, not selected arrays or
        # reconstructed records. C's closed output remains unchanged. Publication
        # of this local copy is atomic; a lost collector can use a fresh context.
        temporary = Path(tempfile.mkdtemp(prefix=".collect-", dir=session.root))
        try:
            shutil.copytree(source, temporary / "study")
            with (temporary / "study/execution-result.json").open("xb") as stream:
                stream.write(result_raw)
            with (temporary / "study/execution-request.json").open("xb") as stream:
                stream.write(request_raw)
            (temporary / "study").rename(session.root / "computation")
        finally:
            shutil.rmtree(temporary)
        original = json.loads(read_file(source, "worker/ledger.json"))["numerical_study"]
        session.ledger.update({k: deepcopy(original[k]) for k in ("input_bindings", "plans", "runs")})
        session.runs = {r["plan"]: deepcopy(r) for r in original["runs"]}
        session.resources.update(reopened["files"])
        for ref in original["plans"]:
            request = json.loads(reopened["files"][ref["resource"]])
            document = json.loads(reopened["files"][request["model"]["resource"]])
            session.plans[request["plan"]] = (document, request)
        rules = json.loads(reopened["files"]["inputs/first-round.json"])
        session.first_round_schedule = rules["instance_schedule"]
        provenance = {"ledger_binding": reopened["ledger_binding"],
                      "completion_binding": reopened["computation"],
                      "execution_result_binding": binding(result_raw),
                      "execution_request_binding": binding(request_raw)}
        session.ledger["source_computation"] = session.store("source-computation.json", encoded(provenance))
        self.ledger["collection"] = binding(result_raw)
        self.collected = True
        return {"state": result["state"], "computation_collected": True,
                "attempts": reopened["attempts"], "source_computation": session.ledger["source_computation"],
                "scope": "Original computation reopened; freeze the separate blind analysis after inspection."}


def _review_json(path):
    path = Path(path)
    if path.is_symlink() or not path.is_file() or path.stat().st_nlink != 1:
        raise ValueError("Review records must be private regular files.")
    return json.loads(path.read_bytes())


def _review_write(path, value):
    """Atomic operational state, separate from immutable scientific output."""
    path = Path(path)
    raw = (json.dumps(value, sort_keys=True, allow_nan=False) + "\n").encode()
    fd, name = tempfile.mkstemp(prefix=".review-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)


class ReviewMonitor:
    """Durable, per-job numerical reviews through the existing DSH role.

    A single tmux service serializes reviews of its one job. Independent jobs
    have independent services. Inference is never inside the compute driver;
    a failed reviewing session only schedules another review, never a solve.
    """

    def __init__(self, root):
        self.root = Path(root).resolve()
        self.config = _review_json(self.root / "monitor.json")
        self.receipt = _review_json(self.root / "execution.json")
        self.pool = LocalExecution(self.receipt["pool"])
        self.job = self.receipt["job"]

    @classmethod
    def create(cls, receipt, output, *, launcher, node=None, route=None, model=None,
               effort=None, patch=None, retry_seconds=30):
        """Trusted setup; routes/paths never become numerical-agent inputs.

        The caller selects a qualified immutable launcher checkout for long
        use. The small monitoring implementation itself is copied here so
        later development cannot hot-patch the running service.
        """
        config = _review_json(receipt)
        if set(config) != {"pool", "job", "request"}:
            raise ValueError("Register the original numerical execution receipt.")
        pool = LocalExecution(config["pool"])
        prepared = pool.prepared(config["job"])
        if prepared["request"] != config["request"] or prepared["specification"]["stages"] != STAGES:
            raise ValueError("The monitor requires the registered numerical-study consumer.")
        if type(retry_seconds) not in (int, float) or not math.isfinite(retry_seconds) or retry_seconds <= 0:
            raise ValueError("A positive inference-retry interval is required.")
        launcher = Path(launcher).resolve(strict=True)
        node = shutil.which("node") if node is None else str(Path(node).resolve(strict=True))
        if node is None:
            raise ValueError("The numerical reviewing launcher requires Node.")
        root = Path(output).absolute()
        root.mkdir(parents=True, exist_ok=False)
        (root / "task").mkdir()
        (root / "attempts").mkdir()
        for name, raw in prepared["inputs"].items():
            (root / "task" / name).write_bytes(raw)
        _review_write(root / "execution.json", config)
        package = root / "source/prototype/autotqft/realization"
        package.mkdir(parents=True)
        for name in ("numerical_execution.py", "numerical_jobs.py"):
            target = package / name
            target.write_bytes((Path(__file__).parent / name).read_bytes())
            target.chmod(0o444)
        _review_write(root / "monitor.json", {
            "launcher": str(launcher), "node": node, "route": route, "model": model,
            "effort": effort, "patch": None if patch is None else str(Path(patch).resolve(strict=True)),
            "retry_seconds": retry_seconds, "python": pool.config["python"],
            "session": "nreview-" + config["job"].removeprefix("nexec-")})
        _review_write(root / "state.json", {"phase": "waiting", "offsets": {}, "previous_review": None,
            "active_review": None, "failures": 0, "next_attempt_at": 0., "finished": False,
            "completed_reviews": 0, "observed_at": time.time()})
        pool.register_review(config["job"], root)
        return cls(root)

    def start(self):
        """Start/reconnect only this reviewing service, independently of compute."""
        # tmux owns the complete reviewing client, not only a submitting shell.
        self.pool.register_review(self.job, self.root)
        # Pass launcher locations explicitly; a previously running tmux server
        # need not share this client's PATH. Credentials remain in the selected
        # provider's existing local credential store, never in process arguments.
        environment = {"PYTHONPATH": str(self.root / "source/prototype"),
                       **{k: os.environ[k] for k in ("PATH", "AUTOTQFT_DSH_BIN", "CODEX_HOME") if k in os.environ}}
        argv = [self.pool.config["tmux"], "new-session", "-d", "-s", self.config["session"],
                "-n", "review", "-c", str(self.root),
                *[v for k, value in environment.items() for v in ("-e", k+"="+value)],
                self.config["python"], "-B", "-m", "autotqft.realization.numerical_jobs",
                "_monitor", str(self.root)]
        outcome = subprocess.run(argv, capture_output=True, text=True, timeout=5)
        if outcome.returncode:
            existing = subprocess.run([self.pool.config["tmux"], "has-session", "-t", "=" + self.config["session"]],
                                      capture_output=True, timeout=5)
            if existing.returncode:
                raise ValueError("The numerical review service could not be started.")
        return {"session": self.config["session"], "state": _review_json(self.root / "state.json")}

    def _accepted(self, view, state):
        active = state["active_review"]
        row = next((c for c in view["controls"] if c["control"] == active and
                    c["result"] is not None and c["result"]["outcome"] == "applied"), None)
        if row is None:
            return False
        evidence = row["request"].get("review_evidence")
        if evidence is None or evidence["review"] != active:
            raise ValueError("A scheduled review lacks its numerical log evidence.")
        state.update(offsets=evidence["next_offsets"], active_review=None, failures=0,
                     completed_reviews=state["completed_reviews"]+1,
                     previous_review={"notes": row["request"]["review_notes"],
                                      "observed_at": row["result"]["observed_at"]},
                     finished=evidence["snapshot"]["terminal"], phase="waiting")
        return True

    def _retire_completed_client(self, attempt, identity, process):
        """Release only an accounted, disposed review client, never a solve."""
        import psutil
        manifest = attempt / "run/autotqft-dsh-run.json"
        if not manifest.exists():
            return False
        body = _review_json(manifest)["body"]
        bound = body.get("numerical_study", {}).get("execution", {})
        if not (body["terminal"]["written_last"] and bound.get("job") == self.job
                and bound.get("review", {}).get("id") == identity):
            return False
        if any("autotqft.dshworker" in child.cmdline() for child in process.children(recursive=True)
               if child.is_running()):
            return False
        if os.getpgid(process.pid) != process.pid:
            return False  # Never signal a parent/shared process group.
        os.killpg(process.pid, signal.SIGTERM)
        try:
            code = process.wait(timeout=5)
        except psutil.TimeoutExpired:
            os.killpg(process.pid, signal.SIGKILL)
            code = process.wait(timeout=5)
        return {"cleanup_after_terminal": True, "returncode": code}

    def step(self):
        """Perform at most one due review. The service lock owns this operation."""
        state = _review_json(self.root / "state.json")
        view = self.pool.reconcile(self.job)
        if state["active_review"]:
            # Recover a reviewing client without launching a concurrent copy.
            # A launch interrupted before its process marker is ambiguous; an
            # operator must reconcile that review, while science continues.
            import psutil
            attempt = self.root / "attempts" / state["active_review"]
            if not (attempt / "process.json").exists():
                if self._accepted(view, state):
                    _review_write(self.root / "state.json", state)
                    return state
                return {**state, "phase": "review_submission_unknown"}
            marker = _review_json(attempt / "process.json")
            try:
                process = psutil.Process(marker["pid"])
                if process.create_time() == marker["created_at"] and process.status() != psutil.STATUS_ZOMBIE:
                    if not self._retire_completed_client(attempt, state["active_review"], process):
                        return state
            except psutil.NoSuchProcess:
                pass
            except psutil.AccessDenied:
                return {**state, "phase": "review_observation_unavailable"}
            if self._accepted(view, state):
                _review_write(self.root / "state.json", state)
                return state
            state.update(active_review=None, phase="review_unavailable", failures=state["failures"]+1,
                         next_attempt_at=time.time()+self.config["retry_seconds"])
            _review_write(self.root / "state.json", state)
        if state["finished"] or time.time() < state["next_attempt_at"]:
            return state
        terminal = view["last_observation"]["state"] in TERMINAL
        if not terminal and not view["review"]["due"]:
            return state
        snapshot = self.pool.review_snapshot(self.job, offsets=state["offsets"])
        identity = uuid.uuid4().hex
        attempt = self.root / "attempts" / identity
        attempt.mkdir()
        ticket = {**self.receipt, "review": {"id": identity, "snapshot": snapshot,
                                             "previous_review": state["previous_review"]}}
        _review_write(attempt / "execution.json", ticket)
        state.update(active_review=identity, phase="reviewing", observed_at=time.time())
        _review_write(self.root / "state.json", state)
        command = [self.config["node"], self.config["launcher"], "--program", "numerical-study",
                   "--numerical-task", str(self.root / "task"), "--run-root", str(attempt / "run"), "--keep-home"]
        for key in ("route", "model", "effort"):
            if self.config[key] is not None:
                command += ["--"+key, self.config[key]]
        if self.config["patch"] is not None:
            command += ["--dsh-patch", self.config["patch"]]
        if not os.environ.get("TMUX"):
            # Bounded direct step calls are useful integration controls. The
            # unattended public start always puts the whole service in tmux.
            command.append("--no-tmux-check")
        env = {**os.environ, "AUTOTQFT_NUMERICAL_EXECUTION": str(attempt / "execution.json"),
               "AUTOTQFT_PYTHON": self.config["python"], "AUTOTQFT_WORK": str(self.root)}
        started = time.monotonic()
        with (attempt / "reviewer.log").open("xb") as log:
            try:
                import psutil
                process = subprocess.Popen(command, env=env, cwd=attempt, stdout=log, stderr=subprocess.STDOUT,
                                           start_new_session=True)
                try:
                    created_at = psutil.Process(process.pid).create_time()
                except psutil.NoSuchProcess:
                    created_at = None
                _review_write(attempt / "process.json", {"pid": process.pid, "created_at": created_at})
                terminal_cleanup = None
                while process.poll() is None:
                    try:
                        terminal_cleanup = self._retire_completed_client(attempt, identity, psutil.Process(process.pid))
                        if terminal_cleanup:
                            break
                    except (OSError, ValueError, KeyError, psutil.Error):
                        pass
                    time.sleep(.2)
                outcome = terminal_cleanup or {"returncode": process.wait(), "cleanup_after_terminal": False}
            except OSError as exc:
                outcome = {"launch_error": type(exc).__name__}
        _review_write(attempt / "result.json", {**outcome, "seconds": time.monotonic()-started})
        view = self.pool.reconcile(self.job)
        if not self._accepted(view, state):
            state.update(phase="review_unavailable", active_review=None, failures=state["failures"]+1)
            state["next_attempt_at"] = time.time() + self.config["retry_seconds"]
        else:
            state["next_attempt_at"] = 0.
        state["observed_at"] = time.time()
        _review_write(self.root / "state.json", state)
        return state

    def run(self):
        # One owner per job, including accidental duplicate monitor roots.
        path = self.pool.root / "jobs" / self.job / "review-agent.lock"
        with path.open("ab") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            previous = None
            while True:
                try:
                    state = self.step()
                    current = {k: state[k] for k in ("phase", "completed_reviews", "failures", "finished")}
                    if state["finished"]:
                        print(json.dumps(current), flush=True)
                        return
                except (ValueError, OSError, subprocess.SubprocessError) as exc:
                    # Monitoring failure has no execution-control side effect.
                    current = {"phase": "observation_unavailable", "error": type(exc).__name__}
                _review_write(self.root / "observation.json", {**current, "observed_at": time.time()})
                if current != previous:
                    print(json.dumps(current), flush=True)
                    previous = current
                time.sleep(1)


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "_monitor":
        ReviewMonitor(sys.argv[2]).run()
        return
    if len(sys.argv) > 1 and sys.argv[1] == "review":
        parser = argparse.ArgumentParser(description="Start or reconnect automatic numerical reviews; never submit computation.")
        parser.add_argument("--root", required=True)
        parser.add_argument("--receipt", help="Required only when creating a fresh review service.")
        parser.add_argument("--launcher")
        for name in ("node", "route", "model", "effort", "patch"):
            parser.add_argument("--"+name)
        parser.add_argument("--retry-seconds", type=float, default=30.)
        args = vars(parser.parse_args(sys.argv[2:]))
        root, receipt = args.pop("root"), args.pop("receipt")
        if receipt is not None:
            if not args["launcher"]:
                parser.error("--launcher is required for a fresh service")
            monitor = ReviewMonitor.create(receipt, root, **args)
        else:
            monitor = ReviewMonitor(root)
        print(json.dumps(monitor.start()))
        return
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", required=True)
    parser.add_argument("--pool", required=True)
    parser.add_argument("--output", help="Fresh machine-local reconnection receipt, outside the task.")
    parser.add_argument("--preview", action="store_true", help="Print a resource-informed policy and all size preflights without preparing or submitting a job.")
    parser.add_argument("--threads", type=int,
                        help="Optional CPU ceiling; defaults to the available shared execution-pool budget.")
    parser.add_argument("--memory-bytes", required=True, type=int)
    parser.add_argument("--wall-seconds", type=float, help="Optional elapsed-time estimate, never a termination threshold.")
    parser.add_argument("--review-after-seconds", type=float, help="Routine review interval (default 300 seconds), independent of wall-time estimates. Startup review is immediate.")
    parser.add_argument("--after", action="append", default=[], help="Previously prepared job in this pool that must succeed and release before dispatch; repeat for multiple prerequisites.")
    args = parser.parse_args()
    if args.preview:
        if args.after:
            parser.error("Dependency binding belongs to preparation; omit --after for a read-only preview")
        if args.output:
            parser.error("--preview writes JSON to stdout; omit --output")
        print(json.dumps(preview(args.task, args.pool, threads=args.threads,
                                memory_bytes=args.memory_bytes, wall_seconds=args.wall_seconds,
                                review_after_seconds=args.review_after_seconds)))
    else:
        if not args.output:
            parser.error("--output is required for job preparation")
        values = vars(args)
        values.pop("preview")
        print(json.dumps(prepare(**values)))


if __name__ == "__main__":
    main()
