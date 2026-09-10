"""The numerical role's fixed first-round connection to a persistent C job.

Only trusted preparation chooses the shared pool and allocation. Model tools
cannot supply code, paths, stage argv, another job or a different physical task.
The compute producer stays immutable; collection supplies the same attempts
to a fresh blind analysis context.
"""

from __future__ import annotations

import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import re
import shutil
import tempfile

from autotqft.realization.numerical_execution import LocalExecution, first_round_sources, TERMINAL


STAGES = [{"id": "study", "argv": ["python", "-B", "-m", "autotqft.realization.first_round",
                                   "--task", "../input", "--output", "study", "--compute-only"],
           "required_outputs": ["study/worker/ledger.json", "study/numerical/computation.json"]}]


def prepare(task, pool, output, *, threads, memory_bytes, wall_seconds):
    """Freeze one allocation before inference; the returned local receipt permits reconnection."""
    from autotqft.realization.numerical_program import task_inputs, encoded
    inputs = task_inputs(task)
    if "first_round" not in json.loads(inputs["policy.json"]):
        raise ValueError("Persistent execution requires the declared first-round study policy.")
    if json.loads(inputs["policy.json"]).get("low_energy", {}).get("memory_bytes", 0) > memory_bytes:
        raise ValueError("The numerical solver allocation exceeds the granted job memory.")
    output = Path(output)
    if output.exists() or output.resolve().is_relative_to(Path(task).resolve()):
        raise ValueError("Use a fresh local execution receipt outside the physical task.")
    executor = LocalExecution(pool)
    checkout = Path(__file__).resolve().parents[3]
    request = executor.prepare(source_root=checkout, source_paths=first_round_sources(checkout),
                               inputs=inputs, stages=deepcopy(STAGES), threads=threads,
                               memory_bytes=memory_bytes, wall_seconds=wall_seconds)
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
        if set(config) != {"pool", "job", "request"}:
            raise ValueError("Unexpected local numerical execution configuration.")
        self.pool = LocalExecution(config["pool"])
        prepared = self.pool.prepared(config["job"])
        if (prepared["request"] != config["request"] or prepared["inputs"] != inputs or
                prepared["specification"]["stages"] != STAGES):
            raise ValueError("The numerical job differs from this physical task or fixed consumer.")
        if json.loads(inputs["policy.json"]).get("low_energy", {}).get("memory_bytes", 0) > prepared["specification"]["memory_bytes"]:
            raise ValueError("The numerical solver allocation exceeds the granted job memory.")
        self.job = prepared["job"]
        self.ledger = {"job": self.job, "request": prepared["request"],
                       "state": "PREPARED", "collection": None}
        self.collected = False

    def inspect(self):
        from autotqft.realization.numerical_program import progress_event
        view = self.pool.reconcile(self.job)
        self.ledger["state"] = view["last_observation"]["state"]
        fields = {"state", "stage", "completed_stages", "total_stages", "observed_at",
                  "elapsed_seconds", "sampled_rss_bytes", "sampled_peak_rss_bytes", "reason"}
        controls = [{"control": c["control"], "action": c["request"]["action"]
                     if c["request"]["action"] in {"stop", "cancel"} else "unsupported",
                     "observed_at": c["request"]["observed_at"], "result": c["result"]}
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
                **{k: view[k] for k in ("observation", "backend", "allocation", "capabilities", "reservation_held")},
                "controls": controls, "progress": progress, "solver_progress": solver_progress,
                "computation_collected": self.collected,
                "scope": "Operational observation, not convergence, numerical quality or a phase verdict."}

    def guide(self):
        view = self.inspect()
        state = self.ledger["state"]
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
                         "Collect before analysis; observation loss never requests a replacement job."}

    def submit(self):
        self.pool.submit(self.job)
        return self.inspect()

    def control(self, action, observed_at):
        if action not in {"stop", "cancel"}:
            raise ValueError("Only the declared stop and cancel controls are supported.")
        # A retry of the same intervention/observation has the same identity.
        key = hashlib.sha256(json.dumps([self.job, action, observed_at]).encode()).hexdigest()[:32]
        return self.pool.control(self.job, control_id=key, action=action,
                                 expected_request=self.ledger["request"], observed_at=observed_at)

    def collect(self, session):
        from autotqft.realization.numerical_program import encoded, binding
        from autotqft.realization.study_handoff import read_file, reopen_numerical
        collected = self.pool.collect(self.job)
        result = collected["result"]
        result_raw = (json.dumps(result, sort_keys=True, allow_nan=False) + "\n").encode()
        if binding(result_raw) != collected["result_binding"]:
            raise ValueError("The collected operational result changed its original bytes.")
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
                      "execution_result_binding": binding(result_raw)}
        session.ledger["source_computation"] = session.store("source-computation.json", encoded(provenance))
        self.ledger["collection"] = binding(result_raw)
        self.collected = True
        return {"state": result["state"], "computation_collected": True,
                "attempts": reopened["attempts"], "source_computation": session.ledger["source_computation"],
                "scope": "Original computation reopened; freeze the separate blind analysis after inspection."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", required=True)
    parser.add_argument("--pool", required=True)
    parser.add_argument("--output", required=True, help="Fresh machine-local reconnection receipt, outside the task.")
    parser.add_argument("--threads", required=True, type=int)
    parser.add_argument("--memory-bytes", required=True, type=int)
    parser.add_argument("--wall-seconds", required=True, type=float)
    args = parser.parse_args()
    print(json.dumps(prepare(**vars(args))))


if __name__ == "__main__":
    main()
