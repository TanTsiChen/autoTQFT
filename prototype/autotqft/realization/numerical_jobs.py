"""Connect selected numerical experiments or an explicit batch to existing C jobs.

Trusted preparation chooses the shared pool and research allocation. Model tools
select known plans and numeric per-experiment grants, without supplying code,
paths, stage argv, another task's job or a different physical definition.
The compute producer stays immutable; collection supplies the same attempts
to a fresh blind analysis context.
"""

from __future__ import annotations

import argparse
from copy import deepcopy
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
import tempfile
import uuid
import fcntl

from autotqft.realization.numerical_execution import LocalExecution, numerical_sources, default_threads, TERMINAL


STAGES = [{"id": "study", "argv": ["python", "-B", "-m", "autotqft.realization.first_round",
                                   "--task", "../input", "--output", "study", "--compute-only"],
           "required_outputs": ["study/worker/ledger.json", "study/numerical/computation.json"]}]
PLAN_STAGES = [{"id": "experiment", "argv": ["python", "-B", "-m", "autotqft.realization.numerical_program",
    "execute", "--task", "../input/task", "--plan", "../input/experiment.json", "--output", "study"],
    "required_outputs": ["study/worker/ledger.json", "study/numerical/computation.json"]}]


def preview(task, pool, *, threads=None, memory_bytes, wall_seconds=None, review_after_seconds=None):
    """Propose a resource-bounded policy for a fresh task, without submission.

    Explicit caller limits and numeric compute-host observations supply the
    budget. Keep the original requested sizes and all preflight refusals.
    Time is an optional cost estimate; no uncalibrated runtime forecast is inferred.
    Report unavailable allocations without silently reducing threads or memory.
    """
    from autotqft.realization import first_round
    from autotqft.realization.numerical_program import task_inputs, binding, validate_policy, method_request
    if ((threads is not None and (type(threads) is not int or threads <= 0)) or
            type(memory_bytes) is not int or memory_bytes <= 0 or
            any(value is not None and (type(value) not in (int, float) or
                not math.isfinite(value) or value <= 0) for value in (wall_seconds, review_after_seconds))):
        raise ValueError("Positive local allocations and optional positive time estimates/review intervals are required.")
    inputs = task_inputs(task)
    policy = json.loads(inputs["policy.json"])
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
                "requested_sizes": first_round.size_plan(json.loads(inputs["model.json"]), policy)
                    if "first_round" in policy else []}
    admission = ("ready" if allocation["threads"] <= resources["available"]["threads"] and
                 memory <= resources["available"]["memory_bytes"] else "waiting_for_resources")
    if max(policy.get("memory_bytes", 0), policy.get("low_energy", {}).get("memory_bytes", 0)) > memory:
        raise ValueError("The numerical solver allocation exceeds the granted job memory.")
    policy.setdefault("memory_bytes", memory)
    validate_policy(policy)
    if "first_round" not in policy:
        return {**report, "status": "planned", "admission": admission, "policy": policy,
                "supplied_instance_preflight": method_request(json.loads(inputs["model.json"]), policy)}
    schedule = first_round.instance_schedule(json.loads(inputs["model.json"]), policy)
    return {**report, "status": "planned" if any(row["availability"] == "ready" for row in schedule)
            else "no_ready_instances", "admission": admission, "policy": policy, "instance_schedule": schedule}


def prepare(task, pool, output, *, threads=None, memory_bytes, wall_seconds=None, review_after_seconds=None):
    """Connect a research task to C; an explicit legacy batch can be prepared at once."""
    from autotqft.realization.numerical_program import task_inputs, encoded, binding
    inputs = task_inputs(task)
    policy = json.loads(inputs["policy.json"])
    if max(policy.get("memory_bytes", 0), policy.get("low_energy", {}).get("memory_bytes", 0)) > memory_bytes:
        raise ValueError("The numerical solver allocation exceeds the granted job memory.")
    output = Path(output)
    if output.exists() or output.resolve().is_relative_to(Path(task).resolve()):
        raise ValueError("Use a fresh local execution receipt outside the physical task.")
    executor = LocalExecution(pool)
    if "first_round" not in policy:
        preview(task, pool, threads=threads, memory_bytes=memory_bytes, wall_seconds=wall_seconds,
                review_after_seconds=review_after_seconds)
        receipt = {"pool": str(executor.root), "session_id": uuid.uuid4().hex,
                   "input_bindings": {name: binding(raw) for name, raw in inputs.items()},
                   "allocation": {"threads": threads, "memory_bytes": memory_bytes,
                                  "wall_seconds": wall_seconds, "review_after_seconds": review_after_seconds}, "jobs": {}}
        output.parent.mkdir(parents=True, exist_ok=True)
        with output.open("xb") as stream:
            stream.write(encoded(receipt))
        return {"status": "research_execution_connected", "input_bindings": receipt["input_bindings"],
                "allocation": receipt["allocation"], "scope": "No experiment selected, prepared or submitted."}
    checkout = Path(__file__).resolve().parents[3]
    request = executor.prepare(source_root=checkout, source_paths=numerical_sources(checkout),
                               inputs=inputs, stages=deepcopy(STAGES), threads=threads,
                               memory_bytes=memory_bytes, wall_seconds=wall_seconds,
                               review_after_seconds=review_after_seconds)
    receipt = {"pool": str(executor.root), **request}
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("xb") as stream:
        stream.write(encoded(receipt))
    return request


def connect(session, receipt, inputs):
    """Reconnect submitted experiments by their original C identities."""
    from autotqft.realization.numerical_program import binding, install_plan
    from autotqft.realization.study_handoff import read_file
    path = Path(receipt)
    config = json.loads(read_file(path.parent, path.name))
    if set(config) == {"pool", "job", "request"}:
        session.execution = StudyJob(config, inputs)
        session.ledger["execution"] = session.execution.ledger
        return
    if (set(config) != {"pool", "session_id", "input_bindings", "allocation", "jobs"} or
            config["input_bindings"] != {name: binding(raw) for name, raw in inputs.items()} or
            "first_round" in session.policy):
        raise ValueError("Research execution configuration differs from this numerical task.")
    session.executor = {"path": path, "inputs": inputs, "config": config}
    session.ledger["jobs"] = {}
    for key, request in config["jobs"].items():
        job = StudyJob({"pool": config["pool"], **request}, inputs)
        if job.plan != key:
            raise ValueError("A recorded numerical job changed its selected plan.")
        install_plan(session, **job.experiment)
        session.jobs[key] = job
        session.ledger["jobs"][key] = job.ledger


def submit_plan(session, key, allocation):
    """Bind one agent-selected experiment before launch; retries reuse that job."""
    from autotqft.realization.numerical_program import encoded
    if session.executor is None or key not in session.plans:
        raise ValueError("A connected execution pool and a frozen numerical plan are required.")
    if key in session.jobs:
        if allocation:
            raise ValueError("A prepared job's allocation is immutable.")
        return session.jobs[key].submit()
    if key in session.runs:
        raise ValueError("The selected plan has already run.")
    if len(set(session.runs) | set(session.jobs)) >= session.policy["max_runs"]:
        raise ValueError("The declared experiment count is exhausted.")
    document, request = session.plans[key]
    experiment = {"document": document, "request": request}
    path = session.executor["path"]
    # The local index contains only accepted request identities. It neither
    # schedules jobs nor stores numerical judgments. Lock only submission.
    with path.with_suffix(path.suffix + ".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        config = json.loads(path.read_bytes())
        if key in config["jobs"]:
            job = StudyJob({"pool": config["pool"], **config["jobs"][key]}, session.executor["inputs"])
            if job.experiment != experiment:
                raise ValueError("Another session bound this plan identifier to a different experiment.")
        else:
            grant = {**config["allocation"], **allocation}
            if (grant["memory_bytes"] > config["allocation"]["memory_bytes"] or
                    request.get("solver_options", {}).get("memory_bytes", 0) > grant["memory_bytes"]):
                raise ValueError("The experiment and job must fit the declared research memory allocation.")
            pool = LocalExecution(config["pool"])
            inputs = {"task/" + name: raw for name, raw in session.executor["inputs"].items()}
            inputs["experiment.json"] = encoded(experiment)
            job_id = "nexec-" + hashlib.sha256(config["session_id"].encode() + inputs["experiment.json"]).hexdigest()[:32]
            checkout = Path(__file__).resolve().parents[3]
            if (pool.root / "jobs" / job_id / "request.json").exists():
                prepared = pool.prepared(job_id)
                if prepared["inputs"] != inputs:
                    raise ValueError("A previous preparation differs from this experiment.")
                identity = {"job": job_id, "request": prepared["request"]}
            else:
                identity = pool.prepare(source_root=checkout, source_paths=numerical_sources(checkout),
                    inputs=inputs, stages=deepcopy(PLAN_STAGES), request_id=job_id, **grant)
                identity = {k: identity[k] for k in ("job", "request")}
            config["jobs"][key] = identity
            temporary = path.with_suffix(path.suffix + ".pending")
            temporary.write_bytes(encoded(config))
            temporary.replace(path)
            job = StudyJob({"pool": config["pool"], **identity}, session.executor["inputs"])
    session.jobs[key] = job
    session.ledger["jobs"][key] = job.ledger
    return job.submit()


class StudyJob:
    def __init__(self, receipt, inputs):
        from autotqft.realization.study_handoff import read_file
        if isinstance(receipt, dict):
            config = receipt
        else:
            path = Path(receipt)
            config = json.loads(read_file(path.parent, path.name))
        if set(config) != {"pool", "job", "request"}:
            raise ValueError("Unexpected local numerical execution configuration.")
        self.pool = LocalExecution(config["pool"])
        prepared = self.pool.prepared(config["job"])
        self.plan, self.experiment = None, None
        expected = inputs
        if prepared["specification"]["stages"] == PLAN_STAGES:
            raw = prepared["inputs"].get("experiment.json")
            self.experiment = json.loads(raw)
            self.plan = self.experiment["request"]["plan"]
            expected = {"task/" + name: value for name, value in inputs.items()}
            expected["experiment.json"] = raw
        if (prepared["request"] != config["request"] or prepared["inputs"] != expected or
                prepared["specification"]["stages"] not in (STAGES, PLAN_STAGES)):
            raise ValueError("The numerical job differs from this physical task or fixed consumer.")
        policy = json.loads(inputs["policy.json"])
        required = (max(policy.get("memory_bytes", 0), policy.get("low_energy", {}).get("memory_bytes", 0))
                    if self.plan is None else self.experiment["request"].get("solver_options", {}).get("memory_bytes", 0))
        if required > prepared["specification"]["memory_bytes"]:
            raise ValueError("The numerical solver allocation exceeds the granted job memory.")
        self.job = prepared["job"]
        # C writes canonical JSON. Collection verifies these bytes against the
        # original request binding before retaining them outside the catalogue.
        self.request_bytes = (json.dumps(prepared["specification"], sort_keys=True, allow_nan=False) + "\n").encode()
        self.ledger = {"job": self.job, "request": prepared["request"],
                       "state": "PREPARED", "collection": None}
        self.collected = False

    def inspect(self):
        from autotqft.realization.numerical_program import progress_event
        view = self.pool.reconcile(self.job)
        self.ledger["state"] = view["last_observation"]["state"]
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
                "scope": "Operational observation, not convergence, numerical quality or a phase verdict."}

    def guide(self):
        view = self.inspect()
        state = self.ledger["state"]
        if self.ledger["collection"] is not None:
            action = None
        elif state == "PREPARED" and view["last_observation"].get("reason") in {
                "waiting_for_resources", "host_observation_unavailable"}:
            action = None  # A fresh observation/explicit submit may revisit this unchanged request.
        elif state == "PREPARED":
            action = {"verb": "submit", "arguments": {}}
        elif state in TERMINAL and not view["reservation_held"]:
            action = {"verb": "collect", "arguments": {}}
        else:
            action = {"verb": "inspect", "arguments": {}}
        return {"execution": view, "next": action,
                "scope": "The accepted deterministic study runs without inference or a live agent. "
                         "A session may end pending and reconnect with the same local receipt. "
                         "A prepared request deferred for resources is not queued; submit it explicitly later. "
                         "Review startup using producer progress and allocation observations; "
                         "acknowledge review with the next interval after inspecting. "
                         "Periodic sampling continues without an agent. "
                         "Collect before analysis; observation loss never requests a replacement job."}

    def submit(self):
        self.pool.submit(self.job)
        return self.inspect()

    def progress(self, *, stage=0, offset=0):
        """Page every registered numerical event; unknown raw lines stay private."""
        from autotqft.realization.numerical_program import progress_event
        page = self.pool.log_page(self.job, stage=stage, offset=offset)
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
        return self.pool.control(self.job, control_id=key, action=action,
                                 expected_request=self.ledger["request"], observed_at=observed_at,
                                 review_after_seconds=review_after_seconds, review_notes=review_notes)

    def collect(self, session):
        if self.plan is not None:
            return self.collect_plan(session)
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
        if "inputs/first-round.json" in reopened["files"]:
            rules = json.loads(reopened["files"]["inputs/first-round.json"])
            session.first_round_schedule = rules["instance_schedule"]
        for field in ("measurements", "size_analyses"):
            if field in original:
                session.ledger[field] = deepcopy(original[field])
                for ref in original[field]:
                    session.store(ref["resource"], reopened["files"][ref["resource"]])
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

    def collect_plan(self, session):
        """Retain the complete producer and import exactly its one planned outcome."""
        from autotqft.realization.numerical_program import encoded, binding
        from autotqft.realization.study_handoff import reopen_numerical
        if self.collected:
            return {"plan": self.plan, "computation_collected": True, "state": self.ledger["state"]}
        collected = self.pool.collect(self.job)
        result = collected["result"]
        raw = (json.dumps(result, sort_keys=True, allow_nan=False) + "\n").encode()
        if (binding(raw) != collected["result_binding"] or result["request"] != self.ledger["request"] or
                binding(self.request_bytes) != result["request"] or json.loads(self.request_bytes)["job"] != self.job):
            raise ValueError("Collected experiment differs from its original C request.")
        self.ledger.update(state=result["state"], collection=binding(raw))
        if result["state"] != "SUCCEEDED":
            # Keep the actual operational record; it does not provide states.
            target = session.root / "executions" / self.plan
            target.parent.mkdir(exist_ok=True)
            temporary = Path(tempfile.mkdtemp(prefix=".collect-", dir=target.parent))
            try:
                retained = temporary / "collected"
                shutil.copytree(collected["output_root"], retained / "work")
                (retained / "execution-result.json").write_bytes(raw)
                (retained / "execution-request.json").write_bytes(self.request_bytes)
                retained.rename(target)
            finally:
                shutil.rmtree(temporary)
            ref = session.store("jobs/" + self.plan + ".json", encoded({
                "execution_result_binding": binding(raw), "execution_request_binding": binding(self.request_bytes)}))
            self.ledger["source"] = ref
            record = {"plan": self.plan, "model": session.plans[self.plan][1]["model"], "arrays": None,
                      "status": "unavailable", "reason": "execution_" + result["state"].lower()}
            run_ref = session.store("runs/" + self.plan + "/record.json", encoded(record))
            session.runs[self.plan] = {**record, **run_ref}
            session.ledger["runs"].append(session.runs[self.plan])
            self.collected = True
            return {"plan": self.plan, "state": result["state"], "computation_collected": True, "status": "unavailable"}
        source = collected["output_root"] / "study"
        reopened = reopen_numerical(source, session.document, stage="computation")
        original = json.loads((source / "worker/ledger.json").read_bytes())["numerical_study"]
        if (reopened["input_bindings"] != session.ledger["input_bindings"] or
                len(original["runs"]) != 1 or original["runs"][0]["plan"] != self.plan or
                json.loads(reopened["files"][original["plans"][0]["resource"]]) != self.experiment["request"]):
            raise ValueError("The worker did not compute this exact selected experiment.")
        target = session.root / "executions" / self.plan
        target.parent.mkdir(exist_ok=True)
        temporary = Path(tempfile.mkdtemp(prefix=".collect-", dir=target.parent))
        try:
            shutil.copytree(source, temporary / "study")
            (temporary / "study/execution-result.json").write_bytes(raw)
            (temporary / "study/execution-request.json").write_bytes(self.request_bytes)
            (temporary / "study").rename(target)
        finally:
            shutil.rmtree(temporary)
        provenance = {"ledger_binding": reopened["ledger_binding"], "completion_binding": reopened["computation"],
                      "execution_result_binding": binding(raw), "execution_request_binding": binding(self.request_bytes)}
        self.ledger["source"] = session.store("jobs/" + self.plan + ".json", encoded(provenance))
        record = deepcopy(original["runs"][0])
        session.runs[self.plan] = record
        session.ledger["runs"].append(record)
        for name, value in reopened["files"].items():
            if name.startswith(("plans/", "runs/")):
                session.resources[name] = value
        self.collected = True
        return {"plan": self.plan, "state": result["state"], "computation_collected": True,
                "status": record["status"], "source": self.ledger["source"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", required=True)
    parser.add_argument("--pool", required=True)
    parser.add_argument("--output", help="Fresh machine-local reconnection receipt, outside the task.")
    parser.add_argument("--preview", action="store_true", help="Print a resource-informed policy and all size preflights without preparing or submitting a job.")
    parser.add_argument("--threads", type=int,
                        help="Per-job thread allocation; defaults to the available shared execution-pool budget, independent of caller thread environment variables.")
    parser.add_argument("--memory-bytes", required=True, type=int)
    parser.add_argument("--wall-seconds", type=float, help="Optional elapsed-time estimate, never a termination threshold.")
    parser.add_argument("--review-after-seconds", type=float, help="Routine review interval (default 300 seconds), independent of wall-time estimates. Startup review is immediate.")
    args = parser.parse_args()
    if args.preview:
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
